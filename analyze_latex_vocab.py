#python analyze_latex_vocab.py --csv dataset_passed.csv --columns source_text,target_text
import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

LATEX_CMD_RE = re.compile(
    r"\\begin\{[a-zA-Z*]+\}"       # \begin{...}
    r"|\\end\{[a-zA-Z*]+\}"        # \end{...}
    r"|\\[a-zA-Z]+\*?"             # \frac, \alpha, \rightarrow, \begin*
    r"|\\[^a-zA-Z]"                # \{, \}, \%, \\, \_, \^ ...
)

STRUCTURAL_RE = re.compile(r"\^\{|\_\{|\^|\_|\{|\}")


def detect_text_columns(header, forced_columns=None, use_all=False):
    """Trả về DANH SÁCH cột sẽ được quét (không còn giới hạn 1 cột)."""
    if use_all:
        return list(header)

    if forced_columns:
        cols = [c.strip() for c in forced_columns.split(",") if c.strip()]
        missing = [c for c in cols if c not in header]
        if missing:
            sys.exit(f"[LỖI] Không tìm thấy cột {missing} trong CSV. "
                      f"Các cột có sẵn: {header}")
        return cols

    candidates = ["text", "content", "latex", "formula", "question",
                  "answer", "input", "output", "prompt", "completion",
                  "sentence", "sample", "source_text", "target_text",
                  "source", "target", "label", "correction", "raw",
                  "clean", "review"]
    lower_map = {h.lower(): h for h in header}
    matched = [lower_map[c] for c in candidates if c in lower_map]
    if matched:
        return matched

    return None


def pick_longest_text_column(rows, header):
    """Nếu không đoán được cột theo tên, chọn cột có tổng độ dài ký tự lớn nhất
    trong 200 dòng đầu (thường là cột nội dung chính)."""
    sample = rows[:200]
    lengths = {h: 0 for h in header}
    for row in sample:
        for h in header:
            val = row.get(h, "") or ""
            lengths[h] += len(val)
    best = max(lengths, key=lengths.get)
    return best


def main():
    parser = argparse.ArgumentParser(description="Phân tích tần suất LaTeX token trong dataset")
    parser.add_argument("--csv", default="dataset_passed.csv", help="Đường dẫn file CSV")
    parser.add_argument("--column", default=None,
                         help="(Tương thích cũ) 1 cột duy nhất. Nên dùng --columns thay thế.")
    parser.add_argument("--columns", default=None,
                         help="Danh sách cột cần quét, cách nhau bởi dấu phẩy. "
                              "VD: --columns source_text,target_text")
    parser.add_argument("--all-columns", action="store_true",
                         help="Quét TẤT CẢ các cột trong file CSV")
    parser.add_argument("--top", type=int, default=50, help="Số token hiển thị trong console (mặc định 50)")
    parser.add_argument("--min-freq", type=int, default=10,
                         help="Ngưỡng tần suất tối thiểu để đề xuất thêm vào vocab (mặc định 10)")
    parser.add_argument("--min-row-pct", type=float, default=0.5,
                         help="Ngưỡng %% số dòng chứa token tối thiểu để đề xuất (mặc định 0.5%%)")
    parser.add_argument("--include-structural", action="store_true",
                         help="Đếm thêm các ký hiệu cấu trúc { } ^ _ (mặc định tắt)")
    parser.add_argument("--out-dir", default=".", help="Thư mục xuất file kết quả")
    args = parser.parse_args()

    csv_path = Path(args.csv)
    if not csv_path.exists():
        sys.exit(f"[LỖI] Không tìm thấy file: {csv_path}")

    with open(csv_path, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames
        if not header:
            sys.exit("[LỖI] File CSV không có header.")
        rows = list(reader)

    if not rows:
        sys.exit("[LỖI] File CSV không có dữ liệu.")

    columns_arg = args.columns or args.column  # tương thích cờ cũ --column
    columns = detect_text_columns(header, forced_columns=columns_arg, use_all=args.all_columns)
    if columns is None:
        columns = [pick_longest_text_column(rows, header)]
        print(f"[INFO] Không đoán được cột theo tên -> tự chọn cột dài nhất: {columns}")
    else:
        print(f"[INFO] Các cột được quét: {columns}")

    total_rows = len(rows)
    token_counter = Counter()
    token_row_counter = Counter()       # số DÒNG (không phải lần) chứa mỗi token, tính trên toàn bộ cột đã gộp
    token_counter_by_col = {c: Counter() for c in columns}   # tần suất riêng theo từng cột
    rows_with_latex = 0

    for row in rows:
        found_in_row = set()
        for col in columns:
            text = row.get(col, "") or ""
            cmds = LATEX_CMD_RE.findall(text)
            if args.include_structural:
                cmds += STRUCTURAL_RE.findall(text)
            if cmds:
                token_counter.update(cmds)
                token_counter_by_col[col].update(cmds)
                found_in_row.update(cmds)

        if found_in_row:
            rows_with_latex += 1
            token_row_counter.update(found_in_row)

    pct_rows_with_latex = 100.0 * rows_with_latex / total_rows

    print("\n" + "=" * 60)
    print(f"Tổng số dòng          : {total_rows}")
    print(f"Số dòng có LaTeX       : {rows_with_latex} ({pct_rows_with_latex:.1f}%)")
    print(f"Số token LaTeX khác nhau: {len(token_counter)}")
    print("=" * 60)

    print("\nSo sánh mật độ LaTeX theo từng cột:\n")
    print(f"{'Cột':<20}{'Tổng lượt xuất hiện':<22}{'Token khác nhau':<18}")
    print("-" * 60)
    for col in columns:
        c = token_counter_by_col[col]
        total_hits = sum(c.values())
        print(f"{col:<20}{total_hits:<22}{len(c):<18}")
    print()

    if not token_counter:
        print("[CẢNH BÁO] Không tìm thấy token LaTeX nào. Kiểm tra lại tên cột "
              "(--column) hoặc định dạng dữ liệu.")
        return

    print(f"\nTop {args.top} token LaTeX theo tần suất xuất hiện:\n")
    print(f"{'Token':<25}{'Số lần xuất hiện':<20}{'% dòng chứa':<15}")
    print("-" * 60)
    for token, count in token_counter.most_common(args.top):
        row_pct = 100.0 * token_row_counter[token] / total_rows
        print(f"{token:<25}{count:<20}{row_pct:<15.2f}")

    # Xuất toàn bộ ra CSV
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    freq_csv_path = out_dir / "latex_token_freq.csv"
    with open(freq_csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["token", "count", "row_count", "row_pct"])
        for token, count in token_counter.most_common():
            row_pct = 100.0 * token_row_counter[token] / total_rows
            writer.writerow([token, count, token_row_counter[token], f"{row_pct:.2f}"])

    # Đề xuất vocab: token phải đạt CẢ hai điều kiện min-freq và min-row-pct
    # (tránh trường hợp 1 dòng lặp lại token 500 lần làm sai lệch thống kê)
    suggested = [
        token for token, count in token_counter.most_common()
        if count >= args.min_freq
        and (100.0 * token_row_counter[token] / total_rows) >= args.min_row_pct
    ]

    vocab_txt_path = out_dir / "latex_vocab_suggested.txt"
    with open(vocab_txt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(suggested))

    print("\n" + "=" * 60)
    print(f"Đã lưu bảng tần suất đầy đủ -> {freq_csv_path}")
    print(f"Đã lưu danh sách token đề xuất thêm vào vocab -> {vocab_txt_path}")
    print(f"  (điều kiện: xuất hiện >= {args.min_freq} lần VÀ có mặt trong >= "
          f"{args.min_row_pct}% số dòng)")
    print(f"  Số token được đề xuất: {len(suggested)} / {len(token_counter)} token tìm thấy")
    print("=" * 60)


if __name__ == "__main__":
    main()