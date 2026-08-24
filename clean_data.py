import pandas as pd
import os

base_dir = os.path.dirname(os.path.abspath(__file__))

file_names = [
    'dataset_biology.csv',
    'dataset_chemistry.csv',
    'dataset_dstt.csv',
    'dataset_economics.csv',
    'dataset_math.csv',
    'dataset_physics.csv',
    'dataset_cntt.csv'
]

#tìm toàn bộ dự án
def find_all_files_in_project(filename, root_dir):
    found_paths = []
    for dirpath, _, filenames in os.walk(root_dir):
        if '.venv' in dirpath or '.git' in dirpath:
            continue
        if filename in filenames:
            found_paths.append(os.path.join(dirpath, filename))
    return found_paths

def clean_and_merge_datasets(names_list, root_dir):
    print(f"[*] Đang tìm vị trí dữ liệu trong toàn bộ {root_dir}...")
    df_list = []
    
    #gắn predix và phân loại tag
    for name in names_list:
        file_paths = find_all_files_in_project(name, root_dir)
        if file_paths:
            for path in file_paths: #duyệt qua tất cả các folder
                try:
                    df = pd.read_csv(path)
                    
                    if 'lecture_to_dataset' in path:
                        prefix = "tóm tắt bài giảng: "
                        tag = "Lecture"
                    elif 'pdf_to_dataset' in path:
                        prefix = "tóm tắt tài liệu: "
                        tag = "PDF"
                    else:
                        prefix = "tóm tắt giáo trình: "
                        tag = "General"

                    # Gắn prefix trực tiếp vào source_text của từng file 
                    df['source_text'] = prefix + df['source_text'].astype(str)
                    
                    # Thêm cột nhãn để phân biệt luật filter 
                    df['source_type'] = tag
                    
                    df_list.append(df)
                    print(f"    [+] Đã gom: {name} ({tag}) - {len(df)} dòng")
                except Exception as e:
                    print(f"    [!] Lỗi khi đọc file {path}: {e}")

    if not df_list:
        return

    print("\n[*] Đang gộp và làm sạch dữ liệu...")
    master_df = pd.concat(df_list, ignore_index=True) #gộp lại

    master_df = master_df.dropna(subset=['source_text', 'target_text']) # Loại bỏ các dòng thiếu source_text, target_text
    master_df = master_df.drop_duplicates(subset=['source_text']) #xóa trùng lặp

    # Lọc bỏ các câu quá ngắn <20 từ
    master_df['word_count'] = master_df['source_text'].apply(lambda x: len(str(x).split()))
    master_df = master_df[master_df['word_count'] >= 20]

    # Giữ lại thêm cột source_type
    master_df = master_df[['source_text', 'target_text', 'source_type']]

    # Chuẩn hóa khoảng trắng
    master_df['source_text'] = master_df['source_text'].apply(lambda x: " ".join(str(x).split()))
    master_df['target_text'] = master_df['target_text'].apply(lambda x: " ".join(str(x).split()))

    # Trộn dữ liệu
    master_df = master_df.sample(frac=1, random_state=42).reset_index(drop=True)

    output_file = os.path.join(base_dir, 'dataset.csv')
    master_df.to_csv(output_file, index=False, encoding='utf-8')
    
    print(f"\n[+] Số dòng sau khi làm sạch: {len(master_df)}")
    print(f"[✔] HOÀN THÀNH! File đã sẵn sàng tại: {output_file}")

if __name__ == "__main__":
    clean_and_merge_datasets(file_names, base_dir)