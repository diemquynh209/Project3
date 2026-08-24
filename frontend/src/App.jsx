import React, { useState } from 'react';
import axios from 'axios';

function App() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [rawTextMode, setRawTextMode] = useState(false);
  const [rawText, setRawText] = useState('');

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
    setResult(null);
    setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) return alert('Vui lòng chọn file video hoặc PDF!');

    setLoading(true);
    setResult(null);
    setError('');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post('http://localhost:5000/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      if (response.data.error) {
        setError(response.data.error);
      } else {
        setResult(response.data);
      }
    } catch (err) {
      setError('Lỗi kết nối hệ thống: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRawTextSubmit = async (e) => {
    e.preventDefault();
    if (!rawText || rawText.trim().length < 20) {
      return alert('Vui lòng nhập văn bản dài hơn (ít nhất 20 ký tự)!');
    }

    setLoading(true);
    setResult(null);
    setError('');

    try {
      const response = await axios.post(
        'http://localhost:5000/upload-raw-text',
        { text: rawText },
        { headers: { 'Content-Type': 'application/json' } }
      );

      if (response.data.error) {
        setError(response.data.error);
      } else {
        setResult(response.data);
      }
    } catch (err) {
      setError('Lỗi kết nối hệ thống: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const isVideo = file && file.type.startsWith('video/');
  const isPDF   = file && file.type === 'application/pdf';

  return (
    <div style={{ padding: '30px', maxWidth: '860px', margin: '0 auto', fontFamily: 'sans-serif' }}>
      <h2>Hệ thống Trích xuất & Tóm tắt Bài giảng (AI Pipeline v1)</h2>

      {/* Toggle chế độ */}
      <div style={{ marginBottom: '15px' }}>
        <button
          onClick={() => { setRawTextMode(false); setResult(null); setError(''); }}
          style={{
            padding: '6px 16px', marginRight: '8px', cursor: 'pointer',
            background: !rawTextMode ? '#2980b9' : '#eee',
            color: !rawTextMode ? '#fff' : '#333',
            border: 'none', borderRadius: '4px'
          }}
        >
          📁 Upload File
        </button>
        <button
          onClick={() => { setRawTextMode(true); setResult(null); setError(''); }}
          style={{
            padding: '6px 16px', cursor: 'pointer',
            background: rawTextMode ? '#2980b9' : '#eee',
            color: rawTextMode ? '#fff' : '#333',
            border: 'none', borderRadius: '4px'
          }}
        >
          ✍️ Nhập văn bản thô (debug)
        </button>
      </div>

      {/* Upload form */}
      {!rawTextMode && (
      <div style={{ margin: '20px 0', padding: '20px', border: '1px dashed #ccc', borderRadius: '6px' }}>
        <label style={{ display: 'block', marginBottom: '10px' }}>
          Chọn file <strong>Video</strong> (.mp4, .mkv...) hoặc <strong>PDF</strong>:
        </label>
        <input
          type="file"
          accept="video/*,.pdf"
          onChange={handleFileChange}
          disabled={loading}
        />
        <button
          onClick={handleSubmit}
          disabled={loading || !file}
          style={{ marginLeft: '15px', padding: '6px 20px', cursor: 'pointer' }}
        >
          {loading ? 'AI Đang Xử Lý...' : 'Bắt đầu xử lý'}
        </button>

        {file && (
          <p style={{ marginTop: '8px', color: '#555', fontSize: '13px' }}>
            File đã chọn: <strong>{file.name}</strong> —{' '}
            {isVideo ? '🎬 Video' : isPDF ? '📄 PDF' : '❓ Không rõ định dạng'}
          </p>
        )}
      </div>
      )}

      {/* Khung nhập văn bản thô */}
      {rawTextMode && (
      <div style={{ margin: '20px 0', padding: '20px', border: '1px dashed #2980b9', borderRadius: '6px', background: '#f7fbfd' }}>
        <label style={{ display: 'block', marginBottom: '10px', fontWeight: 'bold' }}>
          Dán văn bản thô (có thể chứa LaTeX chuẩn $...$ hoặc $$...$$) để kiểm tra ViT5 trực tiếp, bỏ qua bước bóc tách PDF/Video:
        </label>
        <textarea
          value={rawText}
          onChange={(e) => setRawText(e.target.value)}
          disabled={loading}
          placeholder="Dán nội dung văn bản học thuật vào đây, ví dụ: Định nghĩa hàm số chẵn... $f(-x) = f(x)$..."
          rows={10}
          style={{
            width: '100%', padding: '10px', fontFamily: 'monospace', fontSize: '13px',
            border: '1px solid #ccc', borderRadius: '4px', resize: 'vertical', boxSizing: 'border-box'
          }}
        />
        <div style={{ marginTop: '10px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span style={{ color: '#888', fontSize: '12px' }}>{rawText.length} ký tự</span>
          <button
            onClick={handleRawTextSubmit}
            disabled={loading || rawText.trim().length < 20}
            style={{ padding: '6px 20px', cursor: 'pointer' }}
          >
            {loading ? 'AI Đang Xử Lý...' : 'Tóm tắt văn bản này'}
          </button>
        </div>
      </div>
      )}

      {/* Loading */}
      {loading && (
        <div style={{ padding: '15px', background: '#fff3cd', color: '#856404', borderRadius: '4px' }}>
          <strong>Hệ thống đang chạy ngầm:</strong>{' '}
          {isVideo
            ? 'FFmpeg đang cắt âm thanh → Whisper đang chuyển giọng nói thành văn bản...'
            : 'Đang bóc tách nội dung PDF theo cấu trúc...'}
          {' '}Vui lòng giữ nguyên trình duyệt, quá trình này mất 1–3 phút.
        </div>
      )}

      {/* Lỗi */}
      {error && (
        <div style={{ padding: '15px', background: '#f8d7da', color: '#721c24', borderRadius: '4px', marginTop: '15px' }}>
          ⚠️ {error}
        </div>
      )}

      {/* Kết quả */}
      {!loading && result && (
        <div style={{ marginTop: '20px' }}>

          {/* Thông tin tổng quan */}
          <p style={{ color: '#555', fontSize: '13px' }}>
            Loại file: <strong>
              {result.file_type === 'video' ? '🎬 Video' :
               result.file_type === 'pdf' ? '📄 PDF' : '✍️ Văn bản thô (debug)'}
            </strong>
            {' | '}Số chunk: <strong>{result.chunk_count}</strong>
          </p>

          {/* Văn bản thô */}
          <h3 style={{ color: '#2c3e50' }}>1. Văn bản thô trích xuất được:</h3>
          <div style={{
            background: '#f8f9fa', padding: '15px', borderRadius: '4px',
            border: '1px solid #eee', maxHeight: '250px', overflowY: 'auto', whiteSpace: 'pre-wrap',
            fontSize: '13px'
          }}>
            {result.raw_transcript || '(Không có nội dung)'}
          </div>

          {/* Chunks (hiển thị khi có nhiều hơn 1) */}
          {result.chunk_count > 1 && (
            <>
              <h3 style={{ color: '#6c3483', marginTop: '25px' }}>
                2. Các đoạn sau khi chia chunk ({result.chunk_count} đoạn):
              </h3>
              <div style={{ maxHeight: '300px', overflowY: 'auto' }}>
                {result.chunks.map((chunk, i) => (
                  <div key={i} style={{
                    background: '#f4ecf7', padding: '10px', borderRadius: '4px',
                    border: '1px solid #d7bde2', marginBottom: '8px', fontSize: '13px'
                  }}>
                    <strong style={{ color: '#6c3483' }}>
                      [{i + 1}] {chunk.context}
                    </strong>
                    <p style={{ margin: '6px 0 0', whiteSpace: 'pre-wrap' }}>{chunk.content}</p>
                  </div>
                ))}
              </div>
            </>
          )}

          {/* Tóm tắt */}
          <h3 style={{ color: '#2980b9', marginTop: '25px' }}>
            {result.chunk_count > 1 ? '3' : '2'}. Nội dung tóm tắt (Khu vực tích hợp ViT5):
          </h3>
          <div style={{
            background: '#e8f4f8', padding: '15px', borderRadius: '4px',
            border: '1px solid #d4e6f1', color: '#2471a3', fontStyle: 'italic'
          }}>
            {result.summary}
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
