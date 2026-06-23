import os
from dotenv import load_dotenv
from functools import lru_cache

load_dotenv()

class Settings:
    """Config loaded from .env - edit .env in prod, not here"""
    
    # OpenAI stuff
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))  # 0.7 = creative but not hallucinating
    
    # File upload limits
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "52428800"))  # 50 MB in bytes
    ALLOWED_FILE_TYPES: list = ["pdf"]  # Could add .txt later
    UPLOAD_FOLDER: str = "./uploads"
    
    # Text chunking - these are tuned from experimentation
    # 1000 chars ≈ 200 words, works well with LLM context window
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "200"))  # Prevents losing context between chunks
    
    # Embedding model - MiniLM is small and fast, good tradeoff
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    
    # Vector DB
    CHROMA_DB_PATH: str = os.getenv("CHROMA_DB_PATH", "./chroma_data")
    
    # Database (for future auth feature)
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./test.db")
    
    # Security stuff
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here-change-in-production")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    
    # CORS - localhost only for dev, change in prod
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:8000"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list = ["*"]
    CORS_ALLOW_HEADERS: list = ["*"]

@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
