import os
import csv
import time
import json
import traceback
import argparse

from prompts import PROMPTS
from fileservice import get_structured_chunks_from_pdf
from geminiservice import process_with_gemini

def main():
    parser = argparse.ArgumentParser() 
    parser.add_argument(
    '--domain', 
    type=str, 
    default='math', 
    choices=['math', 'dstt', 'physics', 'chemistry', 'biology', 'economics', 'cntt']
    )
    args = parser.parse_args() #đọc lệnh trên terminal 
    domain = args.domain

    current_prompt = PROMPTS.get(domain, PROMPTS["math"]) #lấy prompt tương ứng

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) 
    input_dir = os.path.join(base_dir, 'data', 'input', domain)
    output_file = os.path.join(base_dir, 'data', 'output', f'dataset_{domain}.csv')

    os.makedirs(os.path.dirname(output_file), exist_ok=True)  #Kiểm tra và tạo thư mục đầu ra nếu chưa có

    if not os.path.exists(input_dir):
        print(f"[-] LỖI: Không tìm thấy thư mục '{input_dir}'")
        print(f"    Vui lòng tạo thư mục 'data/input/{domain}' và cho các file PDF vào đó.")
        return

    #lấy những file pdf trong folder
    pdf_files = [f for f in os.listdir(input_dir) if f.lower().endswith('.pdf')]
    if not pdf_files:
        print(f"[-] Thư mục 'data/input/{domain}' đang trống. Hãy thêm file PDF vào nhé!")
        return
    print(f"[*] Đã tìm thấy {len(pdf_files)} file PDF trong thư mục {domain}.")

    #lưu tiến độ chạy
    progress_file = os.path.join(os.path.dirname(output_file), f'progress_{domain}.json')
    progress_data = {}
    if os.path.exists(progress_file):
        try:
            with open(progress_file, 'r', encoding='utf-8') as f:
                progress_data = json.load(f)
        except:
            progress_data = {}
    #kiểm tra file tồn tại chưa để ghi tiếp 'a' (append)
    file_exists = os.path.isfile(output_file)
    with open(output_file, 'a', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        if not file_exists:
            writer.writerow(['source_file', 'context', 'source_text', 'target_text'])

        for pdf_name in pdf_files:
            print(f"[>] BẮT ĐẦU XỬ LÝ FILE: {pdf_name}")
            
            pdf_path = os.path.join(input_dir, pdf_name)
            all_chunks = get_structured_chunks_from_pdf(pdf_path) #trả về các khối văn bản chia nhỏ
            
            if not all_chunks: 
                continue

            chunks_already_done = progress_data.get(pdf_name, 0) #lưu trữ vị trí cuối cùng hoàn thành
            if chunks_already_done > 0:
                print(f"[*] Cơ chế Resume: Bỏ qua {chunks_already_done} khối đã xử lý của file này.")

            for block_idx, chunk_data in enumerate(all_chunks):
                if block_idx < chunks_already_done:
                    continue

                print(f"    -> Đang gửi API khối {block_idx + 1}/{len(all_chunks)} (Độ dài: {len(chunk_data['content'])} ký tự)...")
                
                chunks_data_result = process_with_gemini(chunk_data, current_prompt)
                
                if chunks_data_result:
                    success_count = 0
                    for chunk_obj in chunks_data_result:
                        if isinstance(chunk_obj, dict):
                            source_text = chunk_obj.get("source_text", "").strip()
                            target_text = chunk_obj.get("target_text", "").strip()
                            if source_text and target_text:
                                writer.writerow([pdf_name, chunk_data['context'], source_text, target_text])
                                success_count += 1
                    
                    csvfile.flush() #lưu lập tức
                    if success_count > 0:
                        print(f"       [✔] Đã lưu thành công {success_count} cặp.")
                        
                        # Ghi nhớ tiến độ
                        progress_data[pdf_name] = block_idx + 1
                        with open(progress_file, 'w', encoding='utf-8') as pf:
                            json.dump(progress_data, pf)
                
                time.sleep(10)

    print(f"\n[+] HOÀN THÀNH TOÀN BỘ THƯ MỤC! Dữ liệu nằm ở: {output_file}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[!] Bạn đã dừng chương trình. Lần sau chạy lại nó sẽ tự động chạy tiếp từ chỗ dừng!")
    except Exception as e:
        print(f"\n[!] Chương trình bị lỗi: {e}")
        traceback.print_exc()