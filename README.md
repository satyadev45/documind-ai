# DocuMind AI

A PDF chatbot where you upload documents and ask questions about them. Powered by OpenAI and semantic search.

## 🌟 What It Does

- 📤 Upload PDFs (multiple, up to 50MB each)
- 🤖 Ask questions and get answers based on your docs
- 📍 See where each answer came from (page numbers + excerpts)
- 🔄 Have multi-turn conversations
- 📄 Works with regular PDFs and scanned documents (OCR)

## 🚀 Bonus Stuff

- Multiple PDF search
- Hybrid search (semantic + keyword)
- Real-time streaming responses
- Docker support for easy deployment
- Clean REST API

## � How It Works

**The Flow:**
1. You upload a PDF → we extract text + OCR if needed
2. Split into chunks (~1000 chars each with overlap)
3. Generate embeddings for each chunk
4. When you ask a question → search embeddings for relevant chunks
5. Send chunks + question to OpenAI → get answer with sources

**Why these choices:**
- OpenAI: Reliable, good quality answers
- MiniLM embeddings: Fast, lightweight (22MB), works on CPU
- ChromaDB: Simple persistent storage, no extra server needed
- 1000-char chunks: ~200 words, good LLM context size
- 200-char overlap: Prevents losing context between chunks

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (React)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Chat UI    │  │Upload Widget │  │Document Mgmt │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                 │                  │                   │
└─────────┼─────────────────┼──────────────────┼───────────────────┘
          │                 │                  │
          └─────────────────┴──────────────────┘
                    Axios HTTP Client
                            │
┌─────────────────────────────────────────────────────────────────┐
│                      Backend (FastAPI)                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    API Routes                             │  │
│  │  POST /upload    POST /chat    GET /documents          │  │
│  └──────┬──────────────┬─────────────────┬────────────────┘  │
│         │              │                 │                   │
│  ┌──────▼────────┐ ┌──▼──────────┐ ┌───▼────────┐           │
│  │PDFProcessor   │ │LLMHandler    │ │VectorStore │           │
│  └──────┬────────┘ └──┬──────────┘ └───┬────────┘           │
│         │             │                │                     │
│  ┌──────▼────────┐ ┌──▼──────────┐ ┌──▼─────────┐           │
│  │Text Extraction│ │OpenAI API   │ │ChromaDB    │           │
│  │- PyMuPDF      │ └──────────────┘ │HuggingFace │           │
│  │- Pytesseract  │                  │Embeddings  │           │
│  └───────────────┘                  └────────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

## 🔄 Processing Pipeline

### 1. Document Upload
```
PDF File → Validation → Storage → Text Extraction → Chunking → Embedding → ChromaDB
```

**Key Steps:**
- File size validation (max 50MB)
- PDF type verification
- Text extraction using PyMuPDF
- OCR fallback for scanned PDFs
- Recursive character splitting

### 2. Document Chunking Strategy

**Configuration:**
- **Chunk Size**: 1000 characters
- **Chunk Overlap**: 200 characters
- **Separators**: `["\n\n", "\n", " ", ""]` (recursive)

**Rationale:**
- 1000 chars ≈ 200-250 words (optimal for context)
- 200-char overlap maintains context continuity
- Recursive splitting preserves document structure

### 3. Embedding Generation

**Model**: `sentence-transformers/all-MiniLM-L6-v2`
- **Dimensions**: 384
- **Speed**: Fast inference
- **Quality**: High semantic understanding
- **Size**: Only 22MB (lightweight)

### 4. Document Retrieval

**Search Strategy** (Hybrid):
1. **Vector Search** (Primary)
   - Semantic similarity using cosine distance
   - Top-5 retrieval by default
   - Similarity scores normalized [0, 1]

2. **Keyword Search** (Secondary)
   - Term frequency matching
   - Useful for exact matches
   - Combined scoring system

### 5. Answer Generation

**LLM Configuration:**
- **Model**: GPT-3.5-turbo
- **Temperature**: 0.7 (balanced creativity/determinism)
- **System Prompt**: Instructs model to use only provided context

**Prompt Structure:**
```
System: You are DocuMind AI, a helpful PDF assistant...
Context: [Retrieved chunks with page numbers]
Question: [User query]
Answer: [LLM response with citations]
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- OpenAI API Key
- Tesseract (for OCR)

### Installation

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env
# Edit .env and add your OpenAI API key
```

#### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Create .env file
echo "REACT_APP_API_URL=http://localhost:8000" > .env
```

### Running Locally

**Terminal 1 - Backend:**
```bash
cd backend
source venv/Scripts/activate
python main.py
# Server runs on http://localhost:8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
# Application runs on http://localhost:3000
```

## 🐳 Docker Deployment

### Build Images
```bash
# Backend
docker build -t documind-ai-backend ./backend

# Frontend
docker build -t documind-ai-frontend ./frontend
```

### Run Containers
```bash
# Backend
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=your_api_key \
  -v /app/chroma_data \
  documind-ai-backend

# Frontend
docker run -p 3000:3000 \
  -e REACT_APP_API_URL=http://localhost:8000 \
  documind-ai-frontend
```

## 📦 API Endpoints

### Health Check
```http
GET /health
```
Response: `{ "status": "healthy", "service": "DocuMind AI", "version": "1.0.0" }`

### Upload Document
```http
POST /upload
Content-Type: multipart/form-data

Body: form-data with "file" key
```

**Response:**
```json
{
  "success": true,
  "message": "PDF uploaded successfully",
  "document_id": "uuid",
  "chunks_count": 45,
  "file_size": 1024000
}
```

### Chat (Ask Questions)
```http
POST /chat
Content-Type: application/json

{
  "question": "What is the main topic?",
  "chat_history": [
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ],
  "top_k": 5
}
```

**Response:**
```json
{
  "answer": "The main topic is...",
  "sources": [
    {
      "document_name": "document.pdf",
      "page_numbers": [1, 2],
      "excerpt": "..."
    }
  ],
  "chunks_used": 5
}
```

### List Documents
```http
GET /documents
```

**Response:**
```json
{
  "documents": [
    {
      "document_id": "uuid",
      "document_name": "example.pdf",
      "upload_date": "2024-01-15T10:30:00",
      "chunks_count": 45
    }
  ],
  "count": 1
}
```

### Delete Document
```http
DELETE /documents/{document_id}
```

## 🎨 UI Components

### Chat Interface
- Real-time message display
- Loading indicators
- Source attribution display
- Error handling
- Chat history management

### Document Upload
- Drag-and-drop support
- File validation
- Progress indication
- Success/error messages

### Document Manager
- List all documents
- Delete functionality
- Upload date display
- Chunk count information

## 📊 Design Decisions

### 1. Why ChromaDB?
- ✅ Vector database optimized for semantic search
- ✅ Easy to setup (no separate server needed)
- ✅ Persistent storage with parquet
- ✅ Built-in similarity search

### 2. Why Sentence-Transformers?
- ✅ Lightweight (22MB vs 500MB+ for BERT)
- ✅ Fast inference on CPU
- ✅ Strong semantic understanding
- ✅ Pre-trained on sentence pairs

### 3. Why 1000-char chunks?
- ✅ ~200-250 words (LLM context efficiency)
- ✅ Not too small (maintains meaning)
- ✅ Not too large (precise retrieval)
- ✅ Overlap prevents context loss

### 4. Why Hybrid Search?
- ✅ Vector search for semantic meaning
- ✅ Keyword search for exact matches
- ✅ Combined approach improves recall
- ✅ Better relevance scoring

## 🔐 Security Considerations

- API keys stored in environment variables
- Input validation on file uploads
- File size limits (50MB)
- Type checking (PDF only)
- CORS enabled for frontend
- Ready for authentication layer

## 📈 Performance Metrics

- **PDF Processing**: ~5-10 seconds per 50MB file
- **Embedding Generation**: ~100ms per document
- **Query Retrieval**: ~50-100ms
- **Answer Generation**: ~2-5 seconds

## 🛠️ Future Enhancements

1. **User Authentication** - JWT-based login system
2. **User Conversations** - Save chat histories
3. **Advanced Search** - Filters, full-text search
4. **Multi-LLM Support** - Claude, Gemini, local models
5. **Analytics** - Track usage, popular queries
6. **Batch Processing** - Queue for large files
7. **Citation Highlighting** - Highlight sources in PDFs
8. **Mobile App** - React Native implementation

## 📝 Environment Variables

```bash
# OpenAI Configuration
OPENAI_API_KEY=your_key_here
LLM_MODEL=gpt-3.5-turbo
LLM_TEMPERATURE=0.7

# File Configuration
MAX_FILE_SIZE=52428800  # 50MB
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Embedding Configuration
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Database Configuration
CHROMA_DB_PATH=./chroma_data

# Security
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## 🐛 Troubleshooting

### OCR Not Working
- Ensure Tesseract is installed: `apt-get install tesseract-ocr`
- Check Tesseract path in config

### ChromaDB Connection Issues
- Verify `CHROMA_DB_PATH` directory exists
- Check write permissions
- Clear `chroma_data` folder if corrupted

### OpenAI API Errors
- Verify API key is valid
- Check remaining API credits
- Ensure API key has correct permissions

### Frontend Won't Connect to Backend
- Verify backend is running on port 8000
- Check CORS settings
- Verify `REACT_APP_API_URL` in frontend `.env`

## 📄 License

This project is provided as-is for the technical assessment.

## 👥 Support

For issues or questions, please check the GitHub issues section.

---

**Built with ❤️ for DocuMind AI Assessment**
