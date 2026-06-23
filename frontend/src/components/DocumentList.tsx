import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './DocumentList.css';
import { FiTrash2, FiLoader } from 'react-icons/fi';

interface Document {
  document_id: string;
  document_name: string;
  upload_date: string;
  chunks_count: number;
}

interface DocumentListProps {
  refreshTrigger: number;  // When this changes, refetch the list
  onDelete: () => void;
}

const DocumentList: React.FC<DocumentListProps> = ({ refreshTrigger, onDelete }) => {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [deleting, setDeleting] = useState<string | null>(null);
  const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  // Refetch when parent tells us to
  useEffect(() => {
    fetchDocuments();
  }, [refreshTrigger]);

  const fetchDocuments = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await axios.get(`${API_BASE_URL}/documents`);
      setDocuments(response.data.documents);
    } catch (err) {
      // Handle axios errors more gracefully
      const errorMessage = axios.isAxiosError(err)
        ? err.response?.data?.detail || err.message
        : 'Failed to load documents';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (docId: string) => {
    if (!window.confirm('Are you sure you want to delete this document?')) {
      return;
    }

    setDeleting(docId);

    try {
      await axios.delete(`${API_BASE_URL}/documents/${docId}`);
      setDocuments(prev => prev.filter(doc => doc.document_id !== docId));
      onDelete();
    } catch (err) {
      const errorMessage = axios.isAxiosError(err)
        ? err.response?.data?.detail || err.message
        : 'Failed to delete document';
      setError(errorMessage);
    } finally {
      setDeleting(null);
    }
  };

  if (loading) {
    return (
      <div className="document-list loading-state">
        <FiLoader className="spinner" />
        <p>Loading documents...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="document-list error-state">
        <p className="error-message">⚠️ {error}</p>
        <button onClick={fetchDocuments} className="retry-button">
          Retry
        </button>
      </div>
    );
  }

  if (documents.length === 0) {
    return (
      <div className="document-list empty-state">
        <div className="empty-icon">📭</div>
        <p className="empty-title">No documents uploaded yet</p>
        <p className="empty-subtitle">Go to the Documents tab to upload your first PDF</p>
      </div>
    );
  }

  return (
    <div className="document-list">
      <h2>Uploaded Documents ({documents.length})</h2>
      <div className="documents-grid">
        {documents.map(doc => (
          <div key={doc.document_id} className="document-card">
            <div className="document-icon">📄</div>
            <div className="document-info">
              <h3 className="document-name">{doc.document_name}</h3>
              <p className="document-meta">
                <span className="chunks-badge">{doc.chunks_count} chunks</span>
                <span className="date-badge">
                  {new Date(doc.upload_date).toLocaleDateString()}
                </span>
              </p>
            </div>
            <button
              className="delete-button"
              onClick={() => handleDelete(doc.document_id)}
              disabled={deleting === doc.document_id}
              title="Delete document"
            >
              {deleting === doc.document_id ? (
                <FiLoader className="spinner" />
              ) : (
                <FiTrash2 />
              )}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

export default DocumentList;
