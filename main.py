import os
import re
import subprocess
import whisper
import fitz
import pymupdf4llm
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from transformers import AutoTokenizer, T5ForConditionalGeneration
import torch

#  Khởi tạo app
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


#  Load models khi khởi động
print("Đang tải mô hình Whisper...")
whisper_model = whisper.load_model("medium")
print("Whisper đã sẵn sàng!")

print("Đang tải mô hình ViT5 finetuned...")
VIT5_PATH = os.path.join(os.path.dirname(__file__), "vit5_model")
vit5_tokenizer = AutoTokenizer.from_pretrained(VIT5_PATH, use_fast=True, legacy=False)
vit5_model = T5ForConditionalGeneration.from_pretrained(VIT5_PATH, use_safetensors=True)
vit5_model.eval()
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
vit5_model.to(DEVICE)
print(f"ViT5 đã sẵn sàng! (device: {DEVICE})")

#  Hằng số
CHUNK_SIZE_PDF   = 700
CHUNK_SIZE_VIDEO = 1000  # Đã trả về 1000 theo chuẩn ban đầu
CHUNK_OVERLAP    = 50
MAX_INPUT_TOKENS = 1024
MAX_OUTPUT_TOKENS= 256
VIDEO_EXTENSIONS = {".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv", ".wmv"}
PROMPT_VIDEO     = "tóm tắt bài giảng: "
PROMPT_PDF       = "tóm tắt tài liệu: "


#  Xử lý PDF
def clean_text(text: str) -> str:
    """Làm sạch văn bản: xóa mọi dạng rác ảnh, ký tự điều khiển, dòng trống thừa."""
    if not text:
        return ""
    text = re.sub(r'\*\*-{3,} Start of picture text -{3,}\*\*.*?\*\*-{3,} End of picture text -{3,}\*\*', '', text, flags=re.DOTALL)
    text = re.sub(r'\*\*==>.*?<==\*\*', '', text)
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)
    text = re.sub(r'<br\s*/?>', ' ', text)
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
    text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = text.encode('utf-8', 'ignore').decode('utf-8')
    return text.strip()


def extract_chunks_from_pdf(pdf_path: str) -> list[dict]:
    """
    Bóc tách PDF → list chunk sạch.
    Mỗi chunk: {"context": "<vị trí header>", "content": "<nội dung>"}
    """
    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    doc.close()
    print(f"[PDF] Tài liệu có {total_pages} trang. Đang bóc tách...")

    full_md = ""
    for i in range(0, total_pages, 10):
        pages = list(range(i, min(i + 10, total_pages)))
        batch = pymupdf4llm.to_markdown(pdf_path, pages=pages)
        full_md += (batch if isinstance(batch, str) else "\n".join(batch)) + "\n\n"

    full_md = clean_text(full_md)

    headers_to_split_on = [("#", "H1"), ("##", "H2"), ("###", "H3")]
    md_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
    splits = md_splitter.split_text(full_md)

    char_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE_PDF, chunk_overlap=CHUNK_OVERLAP
    )

    final_chunks = []
    for split in splits:
        context = " > ".join(split.metadata.values()) if split.metadata else "Nội dung chung"
        content = clean_text(split.page_content)

        if len(content) < 100:   # bỏ qua đoạn quá ngắn
            continue

        for sub in char_splitter.split_text(content):
            sub = clean_text(sub)
            if len(sub) >= 100:
                final_chunks.append({"context": context, "content": sub})

    return final_chunks


#  Tóm tắt bằng ViT5
def summarize_chunk(text: str, prompt: str) -> str:
    inputs = vit5_tokenizer(
        prompt + text,
        return_tensors="pt",
        max_length=MAX_INPUT_TOKENS,
        truncation=True
    ).to(DEVICE)

    with torch.no_grad():
        output_ids = vit5_model.generate(
            input_ids=inputs["input_ids"],
            attention_mask=inputs["attention_mask"],
            max_new_tokens=MAX_OUTPUT_TOKENS,
            num_beams=4,
            early_stopping=True,
            repetition_penalty=1.3,
            no_repeat_ngram_size=3
        )
    return vit5_tokenizer.decode(output_ids[0], skip_special_tokens=True)


def summarize_all(chunks: list[dict], file_type: str) -> str:
    prompt = PROMPT_VIDEO if file_type == "video" else PROMPT_PDF

    if len(chunks) == 1:
        return summarize_chunk(chunks[0]["content"], prompt)

    partials = []
    for i, chunk in enumerate(chunks):
        print(f"  → Tóm tắt chunk {i+1}/{len(chunks)}...")
        summary_text = summarize_chunk(chunk["content"], prompt)
        
        # Lọc an toàn: Chỉ xóa "Đoạn này..." nếu nó nằm ngay đầu câu
        if summary_text.lower().startswith("đoạn này"):
            summary_text = re.sub(r"^[Đđ]oạn này (giới thiệu|mô tả|giải thích|nói về|đề cập đến|tập trung vào).*?:?\s*", "", summary_text)
            if len(summary_text) > 0:
                summary_text = summary_text[0].upper() + summary_text[1:]

        # Định dạng xuống dòng, hiển thị mốc thời gian hoặc gạch đầu dòng
        if file_type == "video" and "context" in chunk and chunk["context"].startswith("["):
            partials.append(f"**{chunk['context']}** {summary_text}")
        else:
            partials.append(f"- {summary_text}")

    # Ghép bằng 2 dấu xuống dòng để tạo độ thoáng cho các ý
    return "\n\n".join(partials)


@app.post("/api/process")
async def process_file(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename or "")[-1].lower()

    if ext not in VIDEO_EXTENSIONS and ext != ".pdf":
        raise HTTPException(
            status_code=415,
            detail=f"Định dạng '{ext}' không được hỗ trợ. Chỉ chấp nhận video hoặc PDF."
        )

    temp_input = f"temp_{file.filename}"
    temp_audio = temp_input + ".wav"

    with open(temp_input, "wb") as f:
        f.write(await file.read())

    try:
        #Luồng VIDEO 
        if ext in VIDEO_EXTENSIONS:
            command = (
                f'ffmpeg -y -i "{temp_input}" '
                f'-vn -acodec pcm_s16le -ar 16000 -ac 1 "{temp_audio}"'
            )
            subprocess.run(command, shell=True, check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            print("[Video] Whisper đang bóc băng...")
            # Lấy toàn bộ result để có object chứa segments dò thời gian
            result = whisper_model.transcribe(temp_audio, language="vi")
            raw_text = clean_text(result["text"])
            segments = result.get("segments", [])

            if len(raw_text) > CHUNK_SIZE_VIDEO:
                splitter = RecursiveCharacterTextSplitter(
                    chunk_size=CHUNK_SIZE_VIDEO, chunk_overlap=CHUNK_OVERLAP
                )
                split_texts = splitter.split_text(raw_text)
                
                chunks = []
                for c_text in split_texts:
                    chunk_start_time = 0.0
                    
                    # Thuật toán tra cứu ngược (Reverse Lookup) dò thời gian
                    search_str = re.sub(r'[^\w\s]', '', c_text[:30].lower())
                    for seg in segments:
                        seg_clean = re.sub(r'[^\w\s]', '', seg["text"].lower())
                        if search_str in seg_clean or seg_clean in search_str:
                            chunk_start_time = seg["start"]
                            break
                    
                    start_mins = int(chunk_start_time // 60)
                    start_secs = int(chunk_start_time % 60)
                    time_str = f"[{start_mins:02d}:{start_secs:02d}]"
                    
                    chunks.append({
                        "context": time_str,
                        "content": c_text
                    })
            else:
                chunks = [{"context": "[00:00]", "content": raw_text}]

            print(f"[Video] Tóm tắt {len(chunks)} chunk(s)...")
            summary = summarize_all(chunks, "video")

            return {
                "file_type": "video",
                "raw_transcript": raw_text,
                "chunks": chunks,
                "chunk_count": len(chunks),
                "summary": summary,
            }

        # Luồng PDF 
        else:
            chunks = extract_chunks_from_pdf(temp_input)
            raw_text = "\n\n".join(c["content"] for c in chunks)

            print(f"[PDF] Tóm tắt {len(chunks)} chunk(s)...")
            summary = summarize_all(chunks, "pdf")

            return {
                "file_type": "pdf",
                "raw_transcript": raw_text,
                "chunks": chunks,
                "chunk_count": len(chunks),
                "summary": summary,
            }

    except subprocess.CalledProcessError:
        raise HTTPException(status_code=500, detail="FFmpeg xử lý thất bại.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if os.path.exists(temp_input): os.remove(temp_input)
        if os.path.exists(temp_audio): os.remove(temp_audio)

async def transcribe_video_legacy(file: UploadFile = File(...)):
    return await process_file(file)


@app.post("/api/process-raw-text")
async def process_raw_text(text: str = Form(...)):
    if not text or len(text.strip()) < 20:
        raise HTTPException(status_code=400, detail="Văn bản quá ngắn hoặc trống.")

    raw_text = clean_text(text.strip())

    headers_to_split_on = [("#", "H1"), ("##", "H2"), ("###", "H3")]
    md_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
    splits = md_splitter.split_text(raw_text)

    char_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE_PDF, chunk_overlap=CHUNK_OVERLAP
    )

    chunks = []
    for split in splits:
        context = " > ".join(split.metadata.values()) if split.metadata else "Nội dung chung"
        content = clean_text(split.page_content)

        if len(content) < 100:
            continue

        for sub in char_splitter.split_text(content):
            sub = clean_text(sub)
            if len(sub) >= 100:
                chunks.append({"context": context, "content": sub})

    if not chunks:
        if len(raw_text) > CHUNK_SIZE_PDF:
            for i, c in enumerate(char_splitter.split_text(raw_text)):
                chunks.append({"context": f"Đoạn {i+1}", "content": c})
        else:
            chunks = [{"context": "Toàn bộ văn bản", "content": raw_text}]

    print(f"[RawText] Tóm tắt {len(chunks)} chunk(s)...")
    summary = summarize_all(chunks, "pdf") 

    return {
        "file_type": "raw_text",
        "raw_transcript": raw_text,
        "chunks": chunks,
        "chunk_count": len(chunks),
        "summary": summary,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)