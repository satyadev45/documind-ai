import React, { useState, useRef } from 'react';
import axios from 'axios';
import './DocumentUpload.css';
import { FiUpload, FiLoader } from 'react-icons/fi';

interface DocumentUploadProps {
  onUploadSuccess: () => void;
}

const DocumentUpload: React.FC<DocumentUploadProps> = ({ onUploadSuccess }) => {
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  // This can be set via REACT_APP_API_URL env var for prod
  const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  const handleFileSelect = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    // Quick validation before upload
    if (file.type !== 'application/pdf') {
      setMessage({ type: 'error', text: 'Only PDFs allowed' });
      return;
    }

    if (file.size > 50 * 1024 * 1024) {
      setMessage({ type: 'error', text: 'File is too big (max 50MB)' });
      return;
    }

    await uploadFile(file);
  };

  const uploadFile = async (file: File) => {
    setLoading(true);
    setMessage(null);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      setMessage({
        type: 'success',
        text: `✅ ${response.data.message} (${response.data.chunks_count} chunks created)`,
      });

      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }

      onUploadSuccess();
    } catch (error) {
      const errorMessage = axios.isAxiosError(error)
        ? error.response?.data?.detail || error.message
        : 'Upload failed';

      setMessage({ type: 'error', text: `❌ Error: ${errorMessage}` });
    } finally {
      setLoading(false);
    }
  };

  const handleDragOver = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.currentTarget.classList.add('drag-over');
  };

  const handleDragLeave = (e: React.DragEvent<HTMLDivElement>) => {
    e.currentTarget.classList.remove('drag-over');
  };

  const handleDrop = async (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.currentTarget.classList.remove('drag-over');

    const file = e.dataTransfer.files?.[0];
    if (file && file.type === 'application/pdf') {
      await uploadFile(file);
    } else {
      setMessage({ type: 'error', text: 'Please drop a PDF file' });
    }
  };

  return (
    <div className="document-upload">
      <h2>Upload PDF Documents</h2>
      <div
        className="upload-area"
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf"
          onChange={handleFileSelect}
          disabled={loading}
          style={{ display: 'none' }}
        />

        {loading ? (
          <>
            <FiLoader className="upload-icon spinner" />
            <p>Uploading and processing PDF...</p>
          </>
        ) : (
          <>
            <FiUpload className="upload-icon" />
            <p className="upload-title">Drag and drop your PDF here</p>
            <p className="upload-subtitle">or click to select a file</p>
            <p className="upload-hint">Max 50MB | Supported: PDF</p>
          </>
        )}
      </div>

      {message && (
        <div className={`message ${message.type}`}>
          {message.text}
        </div>
      )}

      <div className="upload-info">
        <h3>Supported Features</h3>
        <ul>
          <li>✅ Regular PDF documents</li>
          <li>✅ Scanned PDFs (OCR)</li>
          <li>✅ Multi-page documents</li>
          <li>✅ Text extraction with page numbers</li>
          <li>✅ Automatic chunking and embedding</li>
        </ul>
      </div>
    </div>
  );
};

export default DocumentUpload;
