const express = require('express');
const multer = require('multer');
const axios = require('axios');
const FormData = require('form-data');
const cors = require('cors');
const fs = require('fs');

const app = express();
app.use(cors());

const ALLOWED_MIMETYPES = new Set([
    'video/mp4', 'video/x-matroska', 'video/avi', 'video/quicktime',
    'video/webm', 'video/x-flv', 'video/x-ms-wmv',
    'application/pdf'
]);

const upload = multer({
    dest: 'uploads/',
    fileFilter: (req, file, cb) => {
        if (ALLOWED_MIMETYPES.has(file.mimetype)) {
            cb(null, true);
        } else {
            cb(new Error(`Định dạng "${file.mimetype}" không được hỗ trợ. Chỉ chấp nhận video hoặc PDF.`));
        }
    }
});

app.post('/upload', upload.single('file'), async (req, res) => {
    if (!req.file) {
        return res.status(400).json({ error: 'Không tìm thấy file tải lên.' });
    }

    try {
        const formData = new FormData();
        formData.append('file', fs.createReadStream(req.file.path), req.file.originalname);

        console.log(`Đang chuyển file "${req.file.originalname}" sang AI Service...`);

        const response = await axios.post('http://127.0.0.1:8000/api/process', formData, {
            headers: formData.getHeaders(),
            maxContentLength: Infinity,
            maxBodyLength: Infinity,
            timeout: 0
        });

        fs.unlinkSync(req.file.path);
        res.json(response.data);

    } catch (error) {
        if (req.file && fs.existsSync(req.file.path)) fs.unlinkSync(req.file.path);
        console.error("Lỗi:", error.message);
        res.status(500).json({ error: 'Hệ thống AI xử lý quá thời gian hoặc gặp lỗi.' });
    }
});

app.use(express.json());

app.post('/upload-raw-text', async (req, res) => {
    const { text } = req.body;
    if (!text || text.trim().length < 20) {
        return res.status(400).json({ error: 'Văn bản quá ngắn hoặc trống.' });
    }

    try {
        const formData = new FormData();
        formData.append('text', text);

        console.log('Đang gửi văn bản thô sang AI Service...');

        const response = await axios.post('http://127.0.0.1:8000/api/process-raw-text', formData, {
            headers: formData.getHeaders(),
            timeout: 0
        });

        res.json(response.data);

    } catch (error) {
        console.error("Lỗi:", error.message);
        res.status(500).json({ error: 'Hệ thống AI xử lý quá thời gian hoặc gặp lỗi.' });
    }
});

app.use((err, req, res, next) => {
    if (req.file && fs.existsSync(req.file.path)) fs.unlinkSync(req.file.path);
    res.status(415).json({ error: err.message });
});

app.listen(5000, () => console.log('Backend Node.js đang chạy ở port 5000'));