import React, { useState, useRef, useEffect } from 'react';
import './App.css';
import ChatInterface from './components/ChatInterface';
import DocumentUpload from './components/DocumentUpload';
import DocumentList from './components/DocumentList';

interface Document {
  document_id: string;
  document_name: string;
  upload_date: string;
  chunks_count: number;
}

const App: React.FC = () => {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [activeTab, setActiveTab] = useState<'chat' | 'documents'>('chat');
  // Trigger refetch when docs upload/delete
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const handleDocumentUploaded = () => {
    // Force child components to refetch
    setRefreshTrigger(prev => prev + 1);
  };

  const handleDocumentDeleted = () => {
    setRefreshTrigger(prev => prev + 1);
  };

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <div className="logo-section">
            <div className="logo">📚</div>
            <div>
              <h1>DocuMind AI</h1>
              <p className="subtitle">Ask questions about your PDF documents</p>
            </div>
          </div>
        </div>
      </header>

      <div className="app-container">
        <nav className="sidebar">
          <button
            className={`nav-button ${activeTab === 'chat' ? 'active' : ''}`}
            onClick={() => setActiveTab('chat')}
          >
            💬 Chat
          </button>
          <button
            className={`nav-button ${activeTab === 'documents' ? 'active' : ''}`}
            onClick={() => setActiveTab('documents')}
          >
            📄 Documents
          </button>
        </nav>

        <main className="main-content">
          {activeTab === 'chat' && (
            <ChatInterface documentsCount={documents.length} />
          )}
          {activeTab === 'documents' && (
            <div className="documents-section">
              <DocumentUpload onUploadSuccess={handleDocumentUploaded} />
              <DocumentList refreshTrigger={refreshTrigger} onDelete={handleDocumentDeleted} />
            </div>
          )}
        </main>
      </div>

      <footer className="app-footer">
        <p>© 2024 DocuMind AI. All rights reserved.</p>
      </footer>
    </div>
  );
};

export default App;
