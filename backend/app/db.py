import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from backend.app.models import Base

# Place DB in root of the project workspace
DATABASE_URL = "sqlite:///" + os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "scansafe.db")
)

# Connect args needed for SQLite thread compatibility
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Create database tables if they do not exist."""
    Base.metadata.create_all(bind=engine)

def get_db():
    """Dependency for obtaining a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
