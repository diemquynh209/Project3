import os
import re
import json
import time
import requests
from fileservice import clean_json_string
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv()) 
api_keys_env = os.getenv("GEMINI_API_KEYS", "")
API_KEYS = [k.strip() for k in api_keys_env.split(',') if k.strip()] #tách các key thành list

current_key_index = 0
MODEL_ID = 'gemini-2.5-flash-lite' 

# Xoay vòng API
def rotate_api_key():
    global current_key_index
    if not API_KEYS:
        return
    current_key_index = (current_key_index + 1) % len(API_KEYS)
    print(f"\n Key hiện tại đã hết hoặc lỗi, đang chuyển sang API thứ {current_key_index + 1}")

# Giao tiếp với gemini
def process_with_gemini(text, prompt_template):
    prompt = prompt_template.replace("{text}", text)
    attempts = 0 
    max_retries = len(API_KEYS) * 2 if API_KEYS else 1
    
    while attempts < max_retries:
        try:
            if not API_KEYS:
                print("[-] Lỗi: Không tìm thấy API_KEYS trong file .env.")
                return None

            api_key = API_KEYS[current_key_index]
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_ID}:generateContent?key={api_key}"
            headers = {'Content-Type': 'application/json'} #báo dữ liệu là json
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"}
            }      
            response = requests.post(url, headers=headers, json=payload, timeout=120)
            
            # XỬ LÝ THÀNH CÔNG
            if response.status_code == 200: 
                data = response.json() #chuyển chuỗi json thành dict
                
                try:
                    #kiểm tra xem prompt và nội dung hợp lệ
                    candidate = data.get('candidates', [{}])[0]
                    finish_reason = candidate.get('finishReason', 'UNKNOWN') 
                    if finish_reason not in ['STOP', 'UNKNOWN']:
                        print(f"[-] Gemini từ chối trả lời (Lý do: {finish_reason}).")
                        return None
                        
                    response_text = candidate['content']['parts'][0]['text'] #lấy text
                    clean_text = clean_json_string(response_text)
                    result = json.loads(clean_text)

                    if isinstance(result, dict):    
                        for value in result.values(): 
                            if isinstance(value, list):
                                return value
                        return [result] 
                    elif isinstance(result, list):
                        return result
                    else:
                        print("[-] Định dạng JSON trả về không phải là mảng (Array).")
                        return None
                        
                except (KeyError, IndexError):
                    print("[-] Lỗi: Dữ liệu API trả về bị thiếu Key hoặc phần tử. Đang thử lại...")
                    attempts += 1
                    time.sleep(2)
                    continue
                    
                except json.JSONDecodeError:
                    print("[-] Lỗi: Gemini trả về JSON bị đứt đoạn.")
                    attempts += 1
                    time.sleep(2)
                    continue

            else:
                error_msg = response.text.lower()
                if "429" in error_msg or "exhausted" in error_msg or "quota" in error_msg:
                    attempts += 1 
                    rotate_api_key()
                    if attempts % len(API_KEYS) == 0:
                        print(f" Quá tải hệ thống API. Đang chờ 60 giây...")
                        time.sleep(60)
                    else:
                        time.sleep(2)
                elif response.status_code == 503 or "high demand" in error_msg:
                    print(f" Server Google API đang kẹt (Error 503). Tạm nghỉ 30 giây trước khi thử lại...")
                    time.sleep(30)
                else:
                    print(f" Lỗi từ máy chủ Google API: {response.status_code} - {response.text}")
                    attempts += 1
                    time.sleep(5)
                    
        except requests.exceptions.Timeout:
            print("[-] Phản hồi quá chậm (Timeout). Đang thử lại...")
            attempts += 1
        except Exception as e:
            print(f"[-] Lỗi kết nối hoặc API: {e}")
            attempts += 1
            time.sleep(5)
                
    print(f"[-] BỎ QUA: Đã thử xoay vòng hết các Key nhưng vẫn thất bại.")
    return None