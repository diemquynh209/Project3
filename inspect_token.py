
import argparse
import csv
import re
import sys

LATEX_CMD_RE = re.compile(
    r"\\begin\{[a-zA-Z*]+\}"
    r"|\\end\{[a-zA-Z*]+\}"
    r"|\\[a-zA-Z]+\*?"
    r"|\\[^a-zA-Z]"
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default="dataset_passed.csv")
    parser.add_argument("--token", default=None,
                         help='Token cần tra, ví dụ "\\frac". LƯU Ý: trên Windows/PowerShell, '
                              'backslash đứng ngay trước dấu " đóng chuỗi sẽ bị parse sai. '
                              'Với token chỉ có 1 backslash trơ trọi, dùng --special bare-backslash thay vì --token.')
    parser.add_argument("--special", default=None, choices=["newline", "bare-backslash"],
                         help="Lối tắt để tránh lỗi quoting Windows: "
                              "'newline' = tra token \\n, 'bare-backslash' = tra 1 backslash đứng lẻ")
    parser.add_argument("--columns", default=None,
                         help="Danh sách cột cách nhau bởi dấu phẩy. Bỏ trống = quét tất cả cột.")
    parser.add_argument("--limit", type=int, default=8, help="Số dòng mẫu muốn xem")
    parser.add_argument("--context", type=int, default=60,
                         help="Số ký tự hiển thị quanh vị trí token xuất hiện")
    args = parser.parse_args()

    if args.special == "newline":
        target_token = "\\n"
    elif args.special == "bare-backslash":
        target_token = None  # xử lý riêng bên dưới: khớp backslash + whitespace/control char
    elif args.token:
        target_token = args.token
    else:
        sys.exit("[LỖI] Phải truyền --token hoặc --special")

    with open(args.csv, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames
        columns = [c.strip() for c in args.columns.split(",")] if args.columns else header

        shown = 0
        for i, row in enumerate(reader):
            if shown >= args.limit:
                break
            for col in columns:
                text = row.get(col, "") or ""
                # Chỉ khớp token CHÍNH XÁC (dùng cùng regex với script phân tích chính),
                # tránh bị lẫn với các token dài hơn có cùng tiền tố (vd \n vs \nu)
                match = None
                if args.special == "bare-backslash":
                    for m in LATEX_CMD_RE.finditer(text):
                        g = m.group(0)
                        # backslash + đúng 1 ký tự, và ký tự đó là khoảng trắng/xuống dòng/control char
                        if len(g) == 2 and g[0] == "\\" and (g[1].isspace() or ord(g[1]) < 32):
                            match = m
                            break
                else:
                    for m in LATEX_CMD_RE.finditer(text):
                        if m.group(0) == target_token:
                            match = m
                            break
                if match:
                    idx = match.start()
                    start = max(0, idx - args.context)
                    end = min(len(text), match.end() + args.context)
                    snippet = text[start:end].replace("\r", "").replace("\n", "⏎")
                    print(f"[dòng {i}] cột='{col}'")
                    print(f"    ...{snippet}...")
                    print()
                    shown += 1
                    break

        display_name = "\\<khoảng trắng/xuống dòng>" if args.special == "bare-backslash" else target_token
        if shown == 0:
            print(f"Không tìm thấy token CHÍNH XÁC '{display_name}' trong các cột {columns}")
        else:
            print(f"Đã hiển thị {shown} dòng mẫu chứa chính xác token '{display_name}'")


if __name__ == "__main__":
    main()