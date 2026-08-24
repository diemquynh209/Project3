import pandas as pd
import os
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from tqdm import tqdm

# Lấy thư mục gốc
base_dir = os.path.dirname(os.path.abspath(__file__))
input_csv = os.path.join(base_dir, 'dataset.csv')
passed_csv = os.path.join(base_dir, 'dataset_passed.csv')
review_csv = os.path.join(base_dir, 'dataset_review.csv')

def filter_dataset():
    if not os.path.exists(input_csv):
        print(f"[-] Không tìm thấy file {input_csv}")
        return

    print("[*] Đang tải dữ liệu...")
    df = pd.read_csv(input_csv)
    
    # LỌC HEURISTIC 
    print("[*] Áp dụng màng lọc Heuristic...")
    df['src_len'] = df['source_text'].apply(lambda x: len(str(x).split()))
    df['tgt_len'] = df['target_text'].apply(lambda x: len(str(x).split()))
    
    # Tỷ lệ nén: Bản tóm tắt / Bản gốc
    df['compression_ratio'] = df['tgt_len'] / df['src_len']
    
    # Lọc theo điều kiện tuỳ vào nguồn gốc file (Lecture hay PDF)
    cond_lecture = (df['source_type'] == 'Lecture') & (df['compression_ratio'] >= 0.1) & (df['compression_ratio'] <= 0.6)
    
    # Đối với PDF, mở rộng giới hạn trên lên 200% (2.0) do tính chất của công thức
    cond_pdf = (df['source_type'] == 'PDF') & (df['compression_ratio'] >= 0.1) & (df['compression_ratio'] <= 2.0)
    
    # Các nhãn khác hoặc bị thiếu nhãn 
    cond_general = (df['source_type'] == 'General') & (df['compression_ratio'] >= 0.1) & (df['compression_ratio'] <= 2.0)
    cond_missing = df['source_type'].isna() & (df['compression_ratio'] >= 0.1) & (df['compression_ratio'] <= 0.6)

    # Gộp tất cả luật lại và yêu cầu câu tóm tắt phải tối thiểu 15 từ
    final_cond = (cond_lecture | cond_pdf | cond_general | cond_missing) & (df['tgt_len'] >= 15)

    heuristic_passed = df[final_cond].copy()
    heuristic_failed = df.drop(heuristic_passed.index)
    
    print(f"    [+] Qua vòng Heuristic: {len(heuristic_passed)} mẫu.")
    print(f"    [-] Rớt vòng Heuristic (quá dài/quá ngắn): {len(heuristic_failed)} mẫu.")

    print("\n[*] Đang tải mô hình Sentence-Transformer")
    # Sử dụng model đa ngôn ngữ
    model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')

    print("[*] Đang tính toán Cosine Similarity...")
    similarities = []

    sources = heuristic_passed['source_text'].tolist()
    targets = heuristic_passed['target_text'].tolist()
    
    # Chia batch nhỏ để RAM không bị tràn
    batch_size = 128
    for i in tqdm(range(0, len(sources), batch_size)):
        src_batch = sources[i:i+batch_size]
        tgt_batch = targets[i:i+batch_size]
        
        # Biến text thành ma trận vector
        src_embeddings = model.encode(src_batch)
        tgt_embeddings = model.encode(tgt_batch)
        
        # Tính cos cho từng cặp vector
        for j in range(len(src_batch)):
            sim = cosine_similarity([src_embeddings[j]], [tgt_embeddings[j]])[0][0]
            similarities.append(sim)
            
    heuristic_passed['similarity'] = similarities

    # Ngưỡng Similarity (Ngưỡng an toàn: > 0.45 và < 0.95)
    final_passed = heuristic_passed[
        (heuristic_passed['similarity'] >= 0.45) & 
        (heuristic_passed['similarity'] <= 0.95)
    ]
    
    similarity_failed = heuristic_passed.drop(final_passed.index)

    final_passed[['source_text', 'target_text']].to_csv(passed_csv, index=False, encoding='utf-8')
    
    # File xám (Gồm Heuristic fail + Similarity fail)
    review_df = pd.concat([heuristic_failed, similarity_failed], ignore_index=True)
    review_df.to_csv(review_csv, index=False, encoding='utf-8')

    print("\n[+] BÁO CÁO NGHIỆM THU DỮ LIỆU:")
    print(f"    - Tổng số mẫu đầu vào: {len(df)}")
    print(f"    - SỐ MẪU SẠCH (Pass 100%): {len(final_passed)} -> Đã lưu vào: {passed_csv}")
    print(f"    - SỐ MẪU VÙNG XÁM (Cần Review): {len(review_df)} -> Đã lưu vào: {review_csv}")

if __name__ == "__main__":
    filter_dataset()