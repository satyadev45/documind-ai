# API Reference

REST API for uploading PDFs and asking questions.

**Base URL**: `http://localhost:8000` (dev) or your deployed URL

All responses are JSON.

## No Authentication Yet

API is open for now. Auth coming in v1.1.

---

## Endpoints

### GET /health

Is it running?

**Response:**
```json
{
  "status": "healthy",
  "service": "DocuMind AI",
  "version": "1.0.0"
}
```

---

### GET /

API info and what endpoints exist.

**Response:**
```json
{
  "name": "DocuMind AI",
  "description": "PDF-Based AI Chatbot",
  "version": "1.0.0",
  "docs": "/docs",
  "endpoints": {
    "health": "/health",
    "upload": "POST /upload",
    "chat": "POST /chat",
    "documents": "GET /documents",
    "delete": "DELETE /documents/{doc_id}"
  }
}
```

---

### 3. Upload PDF Document

Upload and process a PDF document.

**Request:**
```http
POST /upload
Content-Type: multipart/form-data

file: <binary PDF data>
```

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| file | file | Yes | PDF file (max 50MB) |

**Response (200 OK):**
```json
{
  "success": true,
  "message": "PDF 'example.pdf' uploaded and processed successfully",
  "document_id": "550e8400-e29b-41d4-a716-446655440000",
  "chunks_count": 45,
  "file_size": 1048576
}
```

**Error Response (400):**
```json
{
  "detail": "Only PDF files are supported"
}
```

**Error Response (413):**
```json
{
  "detail": "File size exceeds maximum allowed size of 52428800 bytes"
}
```

**Example cURL:**
```bash
curl -X POST http://localhost:8000/upload \
  -F "file=@document.pdf"
```

---

### 4. Chat - Ask Questions

Ask a question about uploaded PDF documents.

**Request:**
```http
POST /chat
Content-Type: application/json

{
  "question": "What is the main topic of the document?",
  "chat_history": [
    {
      "role": "user",
      "content": "Previous question",
      "timestamp": "2024-01-15T10:30:00Z"
    },
    {
      "role": "assistant",
      "content": "Previous answer",
      "timestamp": "2024-01-15T10:30:05Z"
    }
  ],
  "top_k": 5
}
```

**Request Body:**
| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| question | string | Yes | - | Question about PDF content |
| chat_history | array | No | [] | Previous messages for context |
| top_k | integer | No | 5 | Number of chunks to retrieve (1-10) |

**Response (200 OK):**
```json
{
  "answer": "The document discusses artificial intelligence and machine learning...",
  "sources": [
    {
      "document_name": "example.pdf",
      "page_numbers": [1, 2],
      "excerpt": "Artificial Intelligence refers to the simulation of human..."
    },
    {
      "document_name": "example.pdf",
      "page_numbers": [5],
      "excerpt": "Machine Learning is a subset of AI that enables..."
    }
  ],
  "chunks_used": 5
}
```

**Response Fields:**
| Field | Type | Description |
|-------|------|-------------|
| answer | string | AI-generated answer to the question |
| sources | array | List of source citations with document names, page numbers, and excerpts |
| chunks_used | integer | Number of document chunks used for the answer |

**Error Response (500):**
```json
{
  "detail": "Error generating answer: OpenAI API error"
}
```

**Example cURL:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is AI?",
    "chat_history": [],
    "top_k": 5
  }'
```

---

### 5. List Documents

Get all uploaded documents.

**Request:**
```http
GET /documents
```

**Response (200 OK):**
```json
{
  "documents": [
    {
      "document_id": "550e8400-e29b-41d4-a716-446655440000",
      "document_name": "example.pdf",
      "upload_date": "2024-01-15T10:30:00Z",
      "chunks_count": 45
    },
    {
      "document_id": "660e8400-e29b-41d4-a716-446655440000",
      "document_name": "another-doc.pdf",
      "upload_date": "2024-01-15T11:00:00Z",
      "chunks_count": 32
    }
  ],
  "count": 2
}
```

**Response Fields:**
| Field | Type | Description |
|-------|------|-------------|
| documents | array | List of document objects |
| count | integer | Total number of documents |

**Example cURL:**
```bash
curl http://localhost:8000/documents
```

---

### 6. Delete Document

Delete a specific document from the system.

**Request:**
```http
DELETE /documents/{document_id}
```

**Path Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| document_id | string (UUID) | Yes | ID of document to delete |

**Response (200 OK):**
```json
{
  "message": "Document deleted successfully"
}
```

**Error Response (404):**
```json
{
  "detail": "Document not found"
}
```

**Example cURL:**
```bash
curl -X DELETE http://localhost:8000/documents/550e8400-e29b-41d4-a716-446655440000
```

---

## Data Models

### ChatMessage
```json
{
  "role": "user | assistant",
  "content": "string",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Source
```json
{
  "document_name": "string",
  "page_numbers": [1, 2, 3],
  "excerpt": "string"
}
```

### Document
```json
{
  "document_id": "uuid",
  "document_name": "string",
  "upload_date": "2024-01-15T10:30:00Z",
  "chunks_count": 45
}
```

---

## Error Handling

The API uses standard HTTP status codes:

| Status Code | Meaning | Example |
|-------------|---------|---------|
| 200 | Success | Request completed successfully |
| 400 | Bad Request | Invalid file type or format |
| 404 | Not Found | Document does not exist |
| 413 | Payload Too Large | File size exceeds limit |
| 500 | Internal Server Error | OpenAI API error or processing failure |

**Error Response Format:**
```json
{
  "detail": "Error description"
}
```

---

## Rate Limiting

Currently no rate limiting is implemented. Production deployments should add rate limiting.

---

## CORS

The API allows requests from configured origins:
- `http://localhost:3000`
- `http://localhost:8000`

For production, update CORS settings in `config.py`.

---

## API Client Examples

### JavaScript/TypeScript
```typescript
import axios from 'axios';

const API_URL = 'http://localhost:8000';

// Upload PDF
async function uploadPDF(file: File) {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await axios.post(`${API_URL}/upload`, formData);
  return response.data;
}

// Ask question
async function askQuestion(question: string, chatHistory: any[]) {
  const response = await axios.post(`${API_URL}/chat`, {
    question,
    chat_history: chatHistory,
    top_k: 5
  });
  return response.data;
}

// Get documents
async function getDocuments() {
  const response = await axios.get(`${API_URL}/documents`);
  return response.data.documents;
}

// Delete document
async function deleteDocument(docId: string) {
  await axios.delete(`${API_URL}/documents/${docId}`);
}
```

### Python
```python
import requests

API_URL = "http://localhost:8000"

def upload_pdf(file_path):
    with open(file_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(f"{API_URL}/upload", files=files)
    return response.json()

def ask_question(question, chat_history=[]):
    payload = {
        "question": question,
        "chat_history": chat_history,
        "top_k": 5
    }
    response = requests.post(f"{API_URL}/chat", json=payload)
    return response.json()

def get_documents():
    response = requests.get(f"{API_URL}/documents")
    return response.json()["documents"]

def delete_document(doc_id):
    requests.delete(f"{API_URL}/documents/{doc_id}")
```

### cURL
```bash
# Health check
curl http://localhost:8000/health

# Upload PDF
curl -X POST http://localhost:8000/upload \
  -F "file=@document.pdf"

# Ask question
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the main topic?",
    "chat_history": [],
    "top_k": 5
  }'

# Get documents
curl http://localhost:8000/documents

# Delete document
curl -X DELETE http://localhost:8000/documents/550e8400-e29b-41d4-a716-446655440000
```

---

## Best Practices

1. **Error Handling**: Always handle error responses appropriately
2. **Chat History**: Include relevant chat history for better context
3. **File Size**: Check file size before uploading to provide better UX
4. **Rate Limiting**: Implement client-side rate limiting
5. **Caching**: Cache API responses when appropriate
6. **Timeouts**: Set appropriate request timeouts

---

## Swagger Documentation

Interactive API documentation is available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Changelog

### Version 1.0.0 (2024-01-15)
- Initial release
- PDF upload and processing
- Chat with AI
- Document management
- Source attribution
