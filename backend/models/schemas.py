from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class ChunkMetadata(BaseModel):
    """Metadata attached to each chunk for attribution"""
    document_name: str
    page_number: int
    chunk_index: int
    source_text: str  # First 200 chars for preview

class RetrievedChunk(BaseModel):
    """A chunk that came back from the vector DB search"""
    content: str
    metadata: ChunkMetadata
    similarity_score: float  # 0-1, higher = more relevant

class Source(BaseModel):
    """Where the answer came from in the PDFs"""
    document_name: str
    page_numbers: List[int]
    excerpt: str  # Relevant text from the source

class ChatMessage(BaseModel):
    """A single message in the chat"""
    role: str = Field(..., description="user or assistant")
    content: str
    timestamp: Optional[datetime] = None

class ChatRequest(BaseModel):
    """What the client sends to ask a question"""
    question: str = Field(..., description="What the user wants to know")
    chat_history: Optional[List[ChatMessage]] = Field(default=[], description="Previous messages for context")
    top_k: Optional[int] = Field(default=5, description="How many chunks to search for")

class ChatResponse(BaseModel):
    """What we send back after answering"""
    answer: str  # The LLM's response
    sources: List[Source]  # Where it came from
    chunks_used: int  # How many document chunks we used

class UploadResponse(BaseModel):
    """Response from upload endpoint"""
    success: bool
    message: str
    document_id: str
    chunks_count: int
    file_size: int

class DocumentInfo(BaseModel):
    """Information about an uploaded document"""
    document_id: str
    document_name: str
    upload_date: datetime
    chunks_count: int
    file_size: int
