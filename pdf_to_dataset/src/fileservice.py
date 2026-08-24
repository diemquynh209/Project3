import os
import re
import fitz  
import pymupdf4llm
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

#Tiền xử lý
def sanitize_text(text):
    if not text: return ""
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text) #xóa các liên kết ảnh rác
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text) #xóa các kí tự điều khiển tàng hình
    text = text.encode('utf-8', 'ignore').decode('utf-8') #chuẩn chuỗi utf8
    return text.strip()

def deep_clean(text): #khi gặp lỗi 400
    text = re.sub(r'[^\w\s.,;:!?()\[\]{}+\-*/=<>$\\\'"\n#@%^&|~`]', ' ', text) 
    return text.strip()

#Hậu xử lý
def escape_fixer(match):
    slashes = match.group(1) 
    char = match.group(2)
    
    if len(slashes) % 2 != 0:
        if not char: 
            return slashes + '\\'
            
        if char not in '"\\/bfnrtu':
            return slashes + '\\' + char
        
        if char == 'u': #kiểm tra xem là mã hex không
            hex_part = match.string[match.end():match.end()+4]
            if not re.fullmatch(r'[0-9a-fA-F]{4}', hex_part):
                return slashes + '\\' + char
    return match.group(0)

def clean_json_string(raw_response):
    res = raw_response.strip()

    if res.startswith("```json"):
        res = res[7:]
    elif res.startswith("```"):
        res = res[3:]
    if res.endswith("```"):
        res = res[:-3]
        
    res = res.strip()
    res = re.sub(r'(\\+)(.?)', escape_fixer, res)
    return res

def get_structured_chunks_from_pdf(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        total_pages = len(doc)
        doc.close()
        print(f"[*] Tài liệu {os.path.basename(pdf_path)} có {total_pages} trang. Đang bóc tách...")

        batch_size = 10 #mỗi lượt đọc 10 trang
        full_md_text = ""
        
        for i in range(0, total_pages, batch_size):
            pages_to_extract = list(range(i, min(i + batch_size, total_pages))) 
            batch_md = pymupdf4llm.to_markdown(pdf_path, pages=pages_to_extract) #chuyển pdf thành markdown
            full_md_text += batch_md + "\n\n"

        #cắt theo header
        headers_to_split_on = [("#", "Header 1"), ("##", "Header 2"), ("###", "Header 3")] 
        md_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on) #cấu hình quy tắc cắt header 
        splits = md_splitter.split_text(full_md_text)

        #cắt khối thành các chunk 
        char_splitter = RecursiveCharacterTextSplitter(chunk_size=3000, chunk_overlap=200)

        final_chunks = []
        for split in splits:
            context = " > ".join([val for val in split.metadata.values()]) if split.metadata else "Nội dung chung" ##"định danh vị trí" cho đoạn văn bản
            context = sanitize_text(context)
            content = sanitize_text(split.page_content)
            
            if len(content) > 100:
                safe_sub_chunks = char_splitter.split_text(content)
                for sub_chunk in safe_sub_chunks:
                    final_chunks.append({"context": context, "content": sub_chunk})
        
        return final_chunks
    except Exception as e:
        print(f"[-] Lỗi bóc tách PDF: {e}")
        return []