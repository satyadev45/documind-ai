import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import './ChatInterface.css';
import { FiSend, FiLoader } from 'react-icons/fi';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  sources?: Source[];  // Where the answer came from
  timestamp: Date;
}

interface Source {
  document_name: string;
  page_numbers: number[];
  excerpt: string;
}

interface ChatInterfaceProps {
  documentsCount: number;  // Disable input if no docs uploaded
}

const ChatInterface: React.FC<ChatInterfaceProps> = ({ documentsCount }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  // Connect to backend (can be localhost or deployed)
  const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  // Auto-scroll to latest message
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!input.trim()) return;
    
    if (documentsCount === 0) {
      setError('Please upload a PDF document first');
      return;
    }

    // Add user message
    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setError(null);
    setLoading(true);

    try {
      // Prepare chat history
      const chatHistory = messages.map(msg => ({
        role: msg.role,
        content: msg.content,
      }));

      // Call API
      const response = await axios.post(`${API_BASE_URL}/chat`, {
        question: input,
        chat_history: chatHistory,
        top_k: 5,
      });

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.data.answer,
        sources: response.data.sources,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (err) {
      const errorMessage = axios.isAxiosError(err)
        ? err.response?.data?.detail || err.message
        : 'An error occurred while generating the response';
      
      setError(errorMessage);
      
      // Add error message to chat
      const errorAssistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `Error: ${errorMessage}`,
        timestamp: new Date(),
      };
      
      setMessages(prev => [...prev, errorAssistantMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleClearChat = () => {
    setMessages([]);
    setError(null);
  };

  return (
    <div className="chat-interface">
      {messages.length === 0 ? (
        <div className="chat-welcome">
          <div className="welcome-icon">💬</div>
          <h2>Welcome to DocuMind AI</h2>
          <p>Upload a PDF document and ask questions about its contents.</p>
          {documentsCount === 0 ? (
            <p className="warning">📄 Please upload a PDF document to get started</p>
          ) : (
            <p className="info">✅ Ready to answer questions about your {documentsCount} document(s)</p>
          )}
        </div>
      ) : (
        <div className="messages-container">
          {messages.map(message => (
            <div key={message.id} className={`message ${message.role}`}>
              <div className="message-avatar">
                {message.role === 'user' ? '👤' : '🤖'}
              </div>
              <div className="message-content">
                <div className="message-text">{message.content}</div>
                {message.sources && message.sources.length > 0 && (
                  <div className="message-sources">
                    <div className="sources-label">📚 Sources:</div>
                    {message.sources.map((source, idx) => (
                      <div key={idx} className="source-item">
                        <strong>{source.document_name}</strong>
                        <span className="page-info">Page(s): {source.page_numbers.join(', ')}</span>
                        <p className="excerpt">"{source.excerpt.substring(0, 150)}..."</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
          {loading && (
            <div className="message assistant loading">
              <div className="message-avatar">🤖</div>
              <div className="message-content">
                <div className="loading-dots">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      )}

      {error && (
        <div className="error-banner">
          <span>⚠️ {error}</span>
          <button onClick={() => setError(null)}>✕</button>
        </div>
      )}

      <form className="chat-input-form" onSubmit={handleSendMessage}>
        <input
          type="text"
          value={input}
          onChange={e => setInput(e.target.value)}
          placeholder={documentsCount === 0 ? 'Upload a PDF first...' : 'Ask a question about your PDF...'}
          disabled={loading || documentsCount === 0}
          className="chat-input"
        />
        <button
          type="submit"
          disabled={loading || !input.trim() || documentsCount === 0}
          className="send-button"
        >
          {loading ? <FiLoader className="spinner" /> : <FiSend />}
        </button>
        {messages.length > 0 && (
          <button
            type="button"
            onClick={handleClearChat}
            className="clear-button"
            title="Clear chat history"
          >
            🗑️
          </button>
        )}
      </form>
    </div>
  );
};

export default ChatInterface;
