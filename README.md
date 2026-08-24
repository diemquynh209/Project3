# 🎓 AI-Powered Lecture & Document Summarization System

Hệ thống trích xuất và tóm tắt video bài giảng / tài liệu học thuật tiếng Việt tự động, xây dựng trên kiến trúc **React - Node.js Express - Python FastAPI** kết hợp mô hình **OpenAI Whisper** và **ViT5-base Fine-tuned**.

> 📄 **Báo cáo chi tiết:** Xem file `Project3.docx` đính kèm trong repository.

---

## 📌 Tính năng chính

- 🎙️ **Speech-to-Text:** Tự động tách âm thanh (FFmpeg) và bóc băng video bài giảng qua Whisper.
- 📑 **Xử lý PDF & LaTeX:** Bóc tách cấu trúc Markdown, chia chunk thông minh giữ nguyên công thức toán học.
- 🤖 **Lõi AI ViT5:** Mô hình Seq2Seq tinh chỉnh trên ~24k mẫu học thuật (_ROUGE-1: 65.37%, ROUGE-L: 42.79%_).
- 🛡️ **Data QA:** Lọc dữ liệu qua Cosine Similarity để loại bỏ lỗi ảo giác (hallucination).

---

## 🧠 Model Weights (Google Drive)

Do giới hạn dung lượng GitHub, trọng số mô hình đã huấn luyện hoàn chỉnh được lưu tại:

- 🔗 **Google Drive:** [Tải model vit5_finetuned_fixed tại đây](https://drive.google.com/drive/folders/19JjIjy1pQupDVugoHyDcCK5wrkHWZjZx?usp=sharing)

_Sau khi tải về, giải nén và đặt thư mục vào thư mục gốc dự án với tên `vit5_model/`._

---

## 🚀 Hướng dẫn Chạy Hệ thống

### 1. Cài đặt môi trường

```bash
# Python (AI Service)
pip install -r requirements.txt

# Node.js (Gateway & Frontend)
npm install
cd frontend && npm install && cd ..
```
