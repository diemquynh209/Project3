import os
import time
import json
import requests
import re
from dotenv import load_dotenv, find_dotenv
from fileservice import deep_clean, clean_json_string

load_dotenv(find_dotenv()) 
api_keys_env = os.getenv("GEMINI_API_KEYS", "")
API_KEYS = [k.strip() for k in api_keys_env.split(',') if k.strip()] #tách key thành list

current_key_index = 0
MODEL_ID = 'gemini-3.1-flash-lite-preview' 

#xoay vòng api
def rotate_api_key():
    global current_key_index
    if not API_KEYS:
        return
    current_key_index = (current_key_index + 1) % len(API_KEYS)
    print(f"\n Đang chuyển sang API Key thứ {current_key_index + 1}...")

#giao tiếp với gemini
def process_with_gemini(chunk_data, prompt_template):
    context = chunk_data['context'] #lấy thông tin ngữ cảnh
    content = chunk_data['content'] #lấy nội dung
    prompt = prompt_template.replace("{context}", context).replace("{content}", content) #lắp vào prompt

    attempts = 0
    max_retries = len(API_KEYS) * 2 
    has_deep_cleaned = False
    
    while attempts < max_retries:
        try:
            if not API_KEYS:
                print(" Lỗi: Bạn chưa cung cấp API_KEYS trong file .env")
                return None

            api_key = API_KEYS[current_key_index]
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_ID}:generateContent?key={api_key}"
            headers = {'Content-Type': 'application/json'}
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"} 
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=120)
            
            if response.status_code == 200:
                data = response.json()
                try:
                    candidate = data.get('candidates', [{}])[0]
                    finish_reason = candidate.get('finishReason', 'UNKNOWN')                  
                    if finish_reason not in ['STOP', 'UNKNOWN']:
                        print(f"[-] Gemini từ chối trả lời (Lý do: {finish_reason}).")
                        return None 

                    response_text = candidate['content']['parts'][0]['text']

                    clean_text = clean_json_string(response_text)
                    result = json.loads(clean_text, strict=False) # false: bỏ qua ký tự điều khiển chưa được escape chuẩn json
                    
                    if isinstance(result, dict):    
                        for value in result.values(): 
                            if isinstance(value, list):
                                return value
                        return [result]
                    elif isinstance(result, list):
                        return result
                    else:
                        print("[-] Định dạng JSON trả về không hợp lệ (Không phải List hay Dict).")
                        return None
                    
                except (KeyError, IndexError, json.JSONDecodeError) as e:
                    print(f"       [!] Lỗi xử lý dữ liệu từ Gemini ({type(e).__name__}): {e}")
                    attempts += 1
                    time.sleep(3)
                    continue

            elif response.status_code == 400:
                print(f"[!] Lời nhắn của Google về lỗi 400: {response.text}")
                if not has_deep_cleaned:
                    print(f"    LỖI 400. Dữ liệu rác, đang kích hoạt Deep Clean và thử lại...")
                    content = deep_clean(content)
                    prompt = prompt_template.replace("{context}", context).replace("{content}", content)
                    has_deep_cleaned = True
                    time.sleep(3)
                    continue
                else:
                    print(f"    LỖI 400. Dữ liệu quá xấu, Google từ chối sau khi Deep Clean.")
                    return None 

            elif response.status_code == 429:
                print(f"[-] LỖI 429 [!] Lời nhắn từ Google: {response.text}")
                attempts += 1
                rotate_api_key()
                if attempts > 0 and attempts % len(API_KEYS) == 0:
                    print(f" Toàn bộ dàn Key đều bị giới hạn. Nghỉ 60 giây...")
                    time.sleep(60)
                else:
                    time.sleep(2)
                continue
    
            elif response.status_code == 503:
                print(f"    LỖI 503. Server Google đang kẹt. Đang đợi 30 giây ...")
                attempts += 1
                time.sleep(30)
                continue
            
            else:
                print(f"[-] LỖI KHÔNG XÁC ĐỊNH ({response.status_code}): {response.text}")
                rotate_api_key()
                attempts +=1
                time.sleep(3)
                continue
            
        except Exception as e:
            print(f"[-]Lỗi mạng: {e}")
            attempts += 1
            time.sleep(5)
            
    print("Đã thử hết các Key nhưng vẫn thất bại, bỏ qua khối này.")
    return None