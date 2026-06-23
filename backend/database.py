import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()

# Setup DB engine (SQLite for dev, changeable for prod)
engine = create_engine(
    settings.DATABASE_URL,
    # SQLite needs this, other DBs don't care
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for ORM models
Base = declarative_base()

def init_db():
    """Create all tables defined in models."""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("DB initialized")
    except Exception as e:
        logger.error(f"DB init failed: {str(e)}")
        raise

def get_db():
    """Get DB session (dependency injection for endpoints)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
