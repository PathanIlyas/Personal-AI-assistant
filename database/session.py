from contextlib import contextmanager
from typing import Generator
from sqlalchemy.orm import Session
from database.database import SessionLocal
from utils.logger import get_logger

logger = get_logger("db_session")

@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """Provide a transactional scope around a series of operations."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Database transaction error, rolling back: {e}")
        raise e
    finally:
        db.close()

def get_db() -> Generator[Session, None, None]:
    """FastAPI Dependency to obtain database sessions."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
