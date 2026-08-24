import os
import csv
import time
import argparse
from prompts import PROMPTS

from fileservice import get_full_pdf_text, split_text_safely
from geminiservice import process_with_gemini, API_KEYS

# xây dựng bản đồ đường dẫn
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    # định tuyến đường dẫn dữ liệu dựa trên domain
    parser = argparse.ArgumentParser
    parser.add_argument(
        '--domain', 
        type=str, 
        required=True, 
        choices=['dstt', 'math', 'physics', 'chemistry', 'economics', 'biology'],
        help="Chọn lĩnh vực (ngành học) để load cấu hình Prompt và File tương ứng."
    )
    args = parser.parse_args() #quét các từ trong lệnh terminal tương ứng 
    domain = args.domain
    input_file = os.path.join(BASE_DIR, 'data', 'input', f'urls_{domain}.txt')
    output_file = os.path.join(BASE_DIR, 'data', 'output', f'dataset_{domain}.csv')

    current_prompt = PROMPTS[domain] #lấy mẫu prompt tương ứng

    if not os.path.exists(input_file):
        print(f"Lỗi: Không tìm thấy tệp {input_file}.")
        return

    #kiểm tra xem đã xử lý pdf nào
    processed_pdfs = set()
    if os.path.exists(output_file):
        with open(output_file, 'r', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile) # Nâng cấp lặp String sang lặp List
            try:
                next(reader) 
                for row in reader:
                    if len(row) > 0: 
                        processed_pdfs.add(row[0]) #lấy cột đầu (url) đánh dấu hoàn thành
            except StopIteration:
                pass 

    with open(input_file, 'r', encoding='utf-8') as f: #chuyển đường dẫn thành thành file object để truy cập
        all_pdf_urls = [line.strip() for line in f if line.strip()]

    print(f"Tổng số link PDF cần quét: {len(all_pdf_urls)}")
    print(f"Hệ thống đã nạp thành công {len(API_KEYS)} API Keys.\nBắt đầu vận hành cho domain: [{domain.upper()}]\n")

    file_exists = os.path.isfile(output_file)
    with open(output_file, 'a', newline='', encoding='utf-8') as csvfile: #ghi tiếp dữ liệu
        writer = csv.writer(csvfile) #nâng cấp list thành dòng csv chuẩn
        
        if not file_exists:
            writer.writerow(['pdf_name', 'chunk_index', 'source_text', 'target_text'])

        for pdf_url in all_pdf_urls:
            pdf_name = pdf_url.split('/')[-1] #lấy tên file
            
            if pdf_name in processed_pdfs:
                print(f"[*] BỎ QUA: File {pdf_name} đã được xử lý từ trước.")
                continue

            print(f"[*] Đang tải: {pdf_name}...")
            full_text = get_full_pdf_text(pdf_url)
            
            if not full_text:
                continue
            
            text_blocks = split_text_safely(full_text, max_chars=10000)
            print(f"   -> Văn bản dài {len(full_text)} ký tự, được cắt thô thành {len(text_blocks)} phần.")
            
            global_chunk_index = 0 

            for block_idx, block_text in enumerate(text_blocks):
                print(f"   [>] Đang gửi phần {block_idx + 1}/{len(text_blocks)} cho Gemini...")
                
                chunks_data = process_with_gemini(block_text, current_prompt)
                
                if not chunks_data:
                    print(f"   [-] Xử lý thất bại cho phần {block_idx + 1} của: {pdf_name}")
                    continue 

                print(f"   -> Gemini đã chia thành công {len(chunks_data)} chunk(s). Đang lưu dữ liệu...")
                
                for chunk_obj in chunks_data:
                    source_text = chunk_obj.get("source_text", "")
                    target_text = chunk_obj.get("target_text", "")
                    
                    writer.writerow([pdf_name, global_chunk_index, source_text, target_text])
                    global_chunk_index += 1
                
                csvfile.flush() #ghi ngay dữ liệu
                time.sleep(3)
                
            processed_pdfs.add(pdf_name)
            print(f"[+] Hoàn tất xử lý TOÀN BỘ PDF: {pdf_name}!\n")
            
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n Bạn đã dừng chương trình thủ công")
        print("[v] Tiến trình trước đó đều đã được lưu an toàn trong file CSV!")
    except Exception as e:
        print(f"\nChương trình dừng đột ngột do lỗi: {e}")