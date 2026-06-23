import os
import logging
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import traceback

from config import get_settings
from utils.pdf_processor import PDFProcessor
from utils.vector_store import VectorStore
from utils.llm_handler import LLMHandler
from models.schemas import ChatMessage, ChatRequest, UploadResponse, ChatResponse
from database import init_db

# Setup logging for debugging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize core components
settings = get_settings()
pdf_processor = PDFProcessor(settings)
vector_store = VectorStore(settings)
llm_handler = LLMHandler(settings)  # Handles OpenAI API calls

@asynccontextmanager
async def lifespan(app: FastAPI):
    """App startup and shutdown."""
    logger.info("Booting up DocuMind...")
    # Ensure required directories exist
    os.makedirs(settings.UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(settings.CHROMA_DB_PATH, exist_ok=True)
    # Connect to vector DB
    vector_store.initialize()
    yield
    logger.info("Shutting down...")

# Create FastAPI app
app = FastAPI(
    title="DocuMind AI",
    description="PDF-Based AI Chatbot",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# Routes
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "DocuMind AI Chatbot",
        "version": "1.0.0"
    }

@app.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    """Upload a PDF to be indexed and searchable."""
    try:
        # Quick file type check (could spoof but catches most mistakes)
        if file.content_type != "application/pdf":
            raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
        # Load file into memory to check size
        content = await file.read()
        if len(content) > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Max is {settings.MAX_FILE_SIZE / 1024 / 1024:.0f}MB"
            )
        
        # Save to disk
        file_path = os.path.join(settings.UPLOAD_FOLDER, file.filename)
        os.makedirs(settings.UPLOAD_FOLDER, exist_ok=True)
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Process the PDF (extract + chunk + embed)
        chunks = pdf_processor.process_pdf(file_path)
        if not chunks:
            os.remove(file_path)  # Clean up if processing failed
            raise HTTPException(status_code=400, detail="Couldn't extract text from PDF")
        
        # Index everything in ChromaDB
        doc_id = vector_store.add_documents(chunks, file.filename)
        
        logger.info(f"Upload done: {file.filename} -> {len(chunks)} chunks")
        return UploadResponse(
            success=True,
            message=f"Indexed '{file.filename}'",
            document_id=doc_id,
            chunks_count=len(chunks),
            file_size=len(content)
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload error: {str(e)[:100]}")

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Ask a question about the PDFs."""
    try:
        # Search for relevant chunks (semantic search via embeddings)
        retrieved_chunks = vector_store.retrieve(request.question, top_k=5)
        
        if not retrieved_chunks:
            return ChatResponse(
                answer="No matching information in the documents. Try a different question?",
                sources=[],
                chunks_used=0
            )
        
        # Pass to OpenAI with context
        answer, sources = llm_handler.generate_answer(
            question=request.question,
            retrieved_chunks=retrieved_chunks,
            chat_history=request.chat_history
        )
        
        logger.debug(f"Q: {request.question[:40]}... -> {len(sources)} sources")
        return ChatResponse(
            answer=answer,
            sources=sources,
            chunks_used=len(retrieved_chunks)
        )
    
    except Exception as e:
        logger.error(f"Chat failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Error processing question")

@app.get("/documents")
async def list_documents():
    """Get list of all uploaded PDFs."""
    try:
        documents = vector_store.list_documents()
        return {
            "documents": documents,
            "count": len(documents)
        }
    except Exception as e:
        logger.error(f"Failed to list documents: {str(e)}")
        raise HTTPException(status_code=500, detail="Error listing documents")

@app.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    """Delete a document and all its embeddings."""
    try:
        success = vector_store.delete_document(doc_id)
        if not success:
            raise HTTPException(status_code=404, detail="Document not found")
        logger.info(f"Deleted document: {doc_id}")
        return {"message": "Document deleted"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Error deleting document")

@app.get("/")
async def root():
    """API info"""
    return {
        "app": "DocuMind AI",
        "version": "1.0.0",
        "docs_url": "/docs",
        "endpoints": {
            "health": "GET /health",
            "upload": "POST /upload",
            "chat": "POST /chat",
            "list_docs": "GET /documents",
            "delete_doc": "DELETE /documents/{id}"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
