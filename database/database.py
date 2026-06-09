from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from config.settings import settings
from utils.logger import get_logger

logger = get_logger("database")

# Create engine configurations
# For SQLite, we enforce check_same_thread=False since FastAPI runs in multiple threads
connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

try:
    logger.info(f"Initializing database engine with URL: {settings.DATABASE_URL.split('@')[-1]}")
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args=connect_args,
        pool_pre_ping=True
    )
except Exception as e:
    logger.exception("Failed to create database engine.")
    # Fallback to local SQLite if URL fails
    logger.warning("Falling back to local SQLite database: sqlite:///maze.db")
    engine = create_engine(
        "sqlite:///./maze.db",
        connect_args={"check_same_thread": False}
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def init_db() -> None:
    """Creates all database tables defined in ORM models. In production, Alembic migrations should be used."""
    try:
        logger.info("Creating all database tables...")
        # Import models so SQLAlchemy registers them
        import database.models.user
        import database.models.memory
        import database.models.task
        import database.models.chat
        
        Base.metadata.create_all(bind=engine)
        logger.info("Database initialized successfully.")
    except Exception as e:
        logger.exception("Failed to initialize database tables.")
        raise e
