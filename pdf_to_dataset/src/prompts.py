BASE_PROMPT = r"""Bạn là một chuyên gia Kỹ thuật Dữ liệu AI và Giảng viên {domain}. 
Nhiệm vụ của bạn là tạo cặp dữ liệu (source_text, target_text) để huấn luyện mô hình ViT5 chuyên tóm tắt giáo trình thành "Sổ tay ôn tập".

Ngữ cảnh của đoạn văn bản: {context}

Văn bản gốc cần xử lý:
---
{content}
---

RÀNG BUỘC KỶ LUẬT THÉP CHO CẢ 2 CỘT DỮ LIỆU:
- XỬ LÝ CÔNG THỨC (QUAN TRỌNG NHẤT): TẤT CẢ công thức, biến số (x, y, ma trận A, lim, H2O, DNA...) BẮT BUỘC định dạng bằng chuẩn LaTeX.
- Bọc công thức nội tuyến bằng CẶP DẤU DOLLAR $...$ (Ví dụ: $f(x) = x^2$). Bọc khối công thức bằng $$...$$.
- TUYỆT ĐỐI KHÔNG bọc công thức bằng nháy đơn ('), nháy kép (") hay dấu backtick (`). Viết `f(x)` là SAI, phải viết $f(x)$.
- XỬ LÝ MÃ NGUỒN (NẾU CÓ): Nếu văn bản chứa mã code (C++, Python, Java, SQL...), BẮT BUỘC giữ nguyên thụt lề và bọc trong khối Markdown (```ngôn_ngữ ... ```). Không dùng LaTeX cho mã code.

THỰC HIỆN TẠO DỮ LIỆU THEO YÊU CẦU SAU:

1. Cột "source_text" (Văn bản gốc đã chuẩn hóa):
- Giữ nguyên 100% cấu trúc, câu chữ và kiến thức của bản gốc.
- Nếu phát hiện lỗi đánh máy/OCR hiển nhiên, BẮT BUỘC tự động sửa lại cho đúng logic khoa học.

2. Cột "target_text" (Bản tóm tắt/Sổ tay ôn tập):
- TRỰC TIẾP VÀO VẤN ĐỀ: Không lời chào, không câu dẫn dắt.
- BÁM SÁT CỐT LÕI: Trích xuất CHÍNH XÁC {focus_points}. Mạnh tay LOẠI BỎ các ví dụ rườm rà.
- TRÌNH BÀY MARKDOWN: Dùng ### cho tiêu đề chính. Dùng gạch đầu dòng (- hoặc *) để liệt kê.

ĐỊNH DẠNG ĐẦU RA BẮT BUỘC (Chỉ xuất JSON Array):
[
    {
        "source_text": "<Văn bản gốc đã làm sạch OCR và chuẩn hóa LaTeX>",
        "target_text": "<Bản tóm tắt dạng Sổ tay ôn tập, dùng Markdown và LaTeX chuẩn>"
    }
]
"""

PROMPTS = {
    "math": BASE_PROMPT.replace("{domain}", "Toán học (Giải tích, Đại số)").replace("{focus_points}", "Định nghĩa, Định lý, Hệ quả, và Công thức Toán học"),
    "dstt": BASE_PROMPT.replace("{domain}", "Đại số tuyến tính (Linear Algebra)").replace("{focus_points}", "Định nghĩa Không gian vector, Ma trận, Định lý, và Thuật toán biến đổi"),
    "physics": BASE_PROMPT.replace("{domain}", "Vật lý học").replace("{focus_points}", "Các quy luật vật lý, Định luật, Công thức vật lý, và Hằng số"),
    "chemistry": BASE_PROMPT.replace("{domain}", "Hóa học").replace("{focus_points}", "Khái niệm hóa học, Phương trình phản ứng, Cấu trúc phân tử, và Điều kiện phản ứng"),
    "biology": BASE_PROMPT.replace("{domain}", "Sinh học").replace("{focus_points}", "Cơ chế sinh học, Khái niệm di truyền/tế bào, và Các quá trình sinh hóa cốt lõi"),
    "economics": BASE_PROMPT.replace("{domain}", "Kinh tế học").replace("{focus_points}", "Khái niệm kinh tế, Các mô hình, Công thức tính toán, và Quy luật cung cầu"),
    "cntt": BASE_PROMPT.replace("{domain}", "Công nghệ thông tin (IT & Khoa học máy tính)").replace("{focus_points}", "Định nghĩa cốt lõi, Cấu trúc dữ liệu, Thuật toán, Kiến trúc hệ thống, và Mẫu thiết kế mã (Design Patterns)")
}