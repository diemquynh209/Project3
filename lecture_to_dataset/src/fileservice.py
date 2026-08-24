import requests
from io import BytesIO
from pypdf import PdfReader

# Tải pdf và trích xuất thành string
def get_full_pdf_text(pdf_url):
    try:
        response = requests.get(pdf_url, timeout=60)
        response.raise_for_status()     
        pdf_file = BytesIO(response.content) # tạo tệp ảo
        reader = PdfReader(pdf_file)  
        full_text = ""
        for page in reader.pages:
            text = page.extract_text() # chuyển mã bit thành string
            if text:
                full_text += text + " "   
        return full_text.strip()
    except Exception as e:
        print(f" Không thể tải hoặc đọc PDF: {pdf_url}. Lỗi: {e}")
        return None

# Cắt văn bản dài thành các khối nhỏ tối đa 10000 ký tự
def split_text_safely(text, max_chars=10000):
    paragraphs = text.split('\n') # cắt thành các đoạn
    blocks = []
    current_block = ""

    for para in paragraphs:
        if len(current_block) + len(para) < max_chars:
            current_block += para + "\n"
        else:
            if current_block.strip():
                blocks.append(current_block.strip())
            current_block = para + "\n"
            
    if current_block.strip():   # đặt current cuối vào
        blocks.append(current_block.strip())
    return blocks
# Dọn dẹp chuỗi JSON 
def clean_json_string(raw_response):
    res = raw_response.strip()
    if res.startswith("```json"):
        res = res[7:]
    elif res.startswith("```"):
        res = res[3:]
    if res.endswith("```"):
        res = res[:-3]
    return res.strip()