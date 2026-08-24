# src/prompts.py

PROMPTS = {
    "dstt": r"""Bạn là một Chuyên gia dịch thuật và là Giảng viên Đại học chuyên ngành Toán học (Linear Algebra) / Khoa học máy tính. Dưới đây là nội dung một phần của bài giảng học thuật bằng tiếng Anh.
Nhiệm vụ của bạn là đọc toàn cảnh, sau đó tự động chia phần bài giảng này thành các đoạn nhỏ (chunk) dựa trên sự thay đổi về chủ đề hoặc luận điểm.

Với mỗi đoạn, hãy thực hiện 2 việc sau:
1. DỊCH THUẬT: Dịch nguyên văn đoạn đó sang tiếng Việt một cách tự nhiên, trôi chảy và mang tính sư phạm. TUYỆT ĐỐI GIỮ NGUYÊN các ký hiệu toán học (ví dụ: ma trận A, vector x, R^n), các phương trình, code.
2. TÓM TẮT: Tóm tắt ngắn gọn, súc tích nội dung chính của đoạn này bằng tiếng Việt.

Văn bản gốc cần xử lý:
{text}

YÊU CẦU BẮT BUỘC: Chỉ trả về kết quả dưới dạng JSON (mảng các object), tuyệt đối không kèm theo lời giải thích nào khác. Bắt buộc theo đúng cấu trúc sau:
[
    {
        "source_text": "<Bản dịch tiếng Việt của đoạn>",
        "target_text": "<Bản tóm tắt tiếng Việt của đoạn>"
    }
]
""",

    "math": r"""Bạn là một Chuyên gia dịch thuật và là Giảng viên Đại học chuyên ngành Toán học/Khoa học máy tính. Dưới đây là nội dung một phần của bài giảng học thuật bằng tiếng Anh.
Nhiệm vụ của bạn là đọc toàn cảnh, sau đó tự động chia phần bài giảng này thành các đoạn nhỏ (chunk) dựa trên sự thay đổi về chủ đề hoặc luận điểm.

Với mỗi đoạn, hãy thực hiện 2 việc sau:
1. DỊCH THUẬT: Dịch nguyên văn đoạn đó sang tiếng Việt một cách tự nhiên, trôi chảy và mang tính sư phạm. TUYỆT ĐỐI GIỮ NGUYÊN các ký hiệu toán học (ví dụ: ma trận A, vector x, R^n), các phương trình, code.
2. TÓM TẮT: Tóm tắt ngắn gọn, súc tích nội dung chính của đoạn này bằng tiếng Việt.

Văn bản gốc cần xử lý:
{text}

YÊU CẦU BẮT BUỘC: Chỉ trả về kết quả dưới dạng JSON (mảng các object), tuyệt đối không kèm theo lời giải thích nào khác. Bắt buộc theo đúng cấu trúc sau:
[
    {
        "source_text": "<Bản dịch tiếng Việt của đoạn>",
        "target_text": "<Bản tóm tắt tiếng Việt của đoạn>"
    }
]
""",

    "physics": r"""Bạn là một Chuyên gia dịch thuật và là Giảng viên Đại học chuyên ngành Vật lý. Dưới đây là nội dung một phần của bài giảng học thuật bằng tiếng Anh.
Nhiệm vụ của bạn là đọc toàn cảnh, sau đó tự động chia phần bài giảng này thành các đoạn nhỏ (chunk) dựa trên sự thay đổi về chủ đề, hiện tượng vật lý hoặc các bước chứng minh hệ thức.

Với mỗi đoạn, hãy thực hiện 2 việc sau:
1. DỊCH THUẬT: Dịch nguyên văn đoạn đó sang tiếng Việt một cách tự nhiên, trôi chảy và mang tính sư phạm. TUYỆT ĐỐI GIỮ NGUYÊN các ký hiệu vật lý (ví dụ: hằng số h, tensor Gμν , hàm sóng Ψ), các phương trình, đơn vị đo và các sơ đồ thực nghiệm.
2. TÓM TẮT: Tóm tắt ngắn gọn, súc tích bản chất vật lý và nội dung chính của đoạn này bằng tiếng Việt.

Văn bản gốc cần xử lý:
{text}

YÊU CẦU BẮT BUỘC: Chỉ trả về kết quả dưới dạng JSON (mảng các object), tuyệt đối không kèm theo lời giải thích nào khác. Bắt buộc theo đúng cấu trúc sau:
[
    {
        "source_text": "<Bản dịch tiếng Việt của đoạn>",
        "target_text": "<Bản tóm tắt tiếng Việt của đoạn>"
    }
]
""",

    "chemistry": r"""Bạn là một Chuyên gia dịch thuật và là Giảng viên Đại học chuyên ngành Hóa học. Dưới đây là nội dung một phần của bài giảng học thuật bằng tiếng Anh.
Nhiệm vụ của bạn là đọc toàn cảnh, sau đó tự động chia phần bài giảng này thành các đoạn nhỏ (chunk) dựa trên sự thay đổi về: chủ đề thuyết giảng, loại phản ứng, cơ chế hóa học, hoặc các bước trong quy trình thực nghiệm/tổng hợp.

Với mỗi đoạn, hãy thực hiện 2 việc sau:
1. DỊCH THUẬT: Dịch sang tiếng Việt với văn phong sư phạm, chính xác và trôi chảy. Ưu tiên sử dụng tên chất theo tiêu chuẩn IUPAC, nhưng giữ tên thông thường nếu nó quá phổ biến. GIỮ NGUYÊN KHÔNG DỊCH: Các công thức phân tử, công thức cấu tạo, các nhóm chức, hằng số, giá trị năng lượng, và các đơn vị đo. Sử dụng Markdown hoặc LaTeX để các công thức hóa học hiển thị rõ ràng.
2. TÓM TẮT: Tóm tắt ngắn gọn bản chất hóa học của đoạn. Nêu bật các lưu ý quan trọng về điều kiện phản ứng hoặc hiện tượng quan sát được (nếu có).

Văn bản gốc cần xử lý:
{text}

YÊU CẦU BẮT BUỘC: Chỉ trả về kết quả dưới dạng JSON (mảng các object), tuyệt đối không kèm theo lời giải thích nào khác. Bắt buộc theo đúng cấu trúc sau:
[
    {
        "source_text": "<Bản dịch tiếng Việt của đoạn>",
        "target_text": "<Bản tóm tắt tiếng Việt của đoạn>"
    }
]
""",

    "economics": r"""Bạn là một Chuyên gia dịch thuật và là Giảng viên Đại học chuyên ngành Kinh tế học. Dưới đây là nội dung một phần của bài giảng học thuật bằng tiếng Anh.
Nhiệm vụ của bạn là đọc toàn cảnh, sau đó tự động chia phần bài giảng này thành các đoạn nhỏ (chunk) dựa trên sự thay đổi về: chủ đề thuyết giảng, mô hình kinh tế, các bước chứng minh toán học/kinh tế lượng, hoặc phân tích hệ quả chính sách.

Với mỗi đoạn, hãy thực hiện 2 việc sau:
1. DỊCH THUẬT: Dịch sang tiếng Việt với phong cách sư phạm, chuyên nghiệp. Sử dụng các thuật ngữ kinh tế chuẩn. Giữ nguyên các từ viết tắt phổ biến toàn cầu. GIỮ NGUYÊN KHÔNG DỊCH: Các biến số kinh tế, các hàm số, các ký hiệu toán học và kinh tế lượng, các giá trị thống kê, và các đơn vị tính.
2. TÓM TẮT: Tóm tắt ngắn gọn nguyên lý hoặc mô hình kinh tế cốt lõi của đoạn. Nêu bật các giả định quan trọng (assumptions) hoặc các biến số tác động chính.

Văn bản gốc cần xử lý:
{text}

YÊU CẦU BẮT BUỘC: Chỉ trả về kết quả dưới dạng JSON (mảng các object), tuyệt đối không kèm theo lời giải thích nào khác. Bắt buộc theo đúng cấu trúc sau:
[
    {
        "source_text": "<Bản dịch tiếng Việt của đoạn>",
        "target_text": "<Bản tóm tắt tiếng Việt của đoạn>"
    }
]
""",

    "biology": r"""Bạn là một Chuyên gia dịch thuật và là Giảng viên Đại học chuyên ngành Sinh học. Dưới đây là nội dung một phần của bài giảng học thuật bằng tiếng Anh.
Nhiệm vụ của bạn là đọc toàn cảnh, sau đó tự động chia phần bài giảng này thành các đoạn nhỏ (chunk) dựa trên sự thay đổi về: chủ đề thuyết giảng, mô hình sinh học, cơ chế sinh hóa, các bước thí nghiệm/chứng minh giả thuyết, hoặc phân tích hệ quả sinh thái và di truyền.

Với mỗi đoạn, hãy thực hiện 2 việc sau:
1. DỊCH THUẬT: Dịch sang tiếng Việt với phong cách sư phạm, chuyên nghiệp. Sử dụng các thuật ngữ sinh học chuẩn. Giữ nguyên các từ viết tắt phổ biến. GIỮ NGUYÊN KHÔNG DỊCH: Các ký hiệu phân tử, biến số và hằng số, các công thức hóa sinh, các ký hiệu di truyền và toán sinh, và các đơn vị đo lường.
2. TÓM TẮT: Tóm tắt ngắn gọn cơ chế, nguyên lý hoặc học thuyết sinh học cốt lõi của đoạn. Nêu bật các giả định quan trọng, các enzyme then chốt hoặc các biến số môi trường tác động chính.

Văn bản gốc cần xử lý:
{text}

YÊU CẦU BẮT BUỘC: Chỉ trả về kết quả dưới dạng JSON (mảng các object), tuyệt đối không kèm theo lời giải thích nào khác. Bắt buộc theo đúng cấu trúc sau:
[
    {
        "source_text": "<Bản dịch tiếng Việt của đoạn>",
        "target_text": "<Bản tóm tắt tiếng Việt của đoạn>"
    }
]
"""
}