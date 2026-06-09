from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from database.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=True)
    password_hash = Column(String(128), nullable=False)
    salt = Column(String(32), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    settings = relationship("UserSettings", back_populates="user", uselist=False, cascade="all, delete-orphan")

class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    
    # UI Customizations
    theme = Column(String(20), default="dark")
    
    # AI Selection
    ai_provider = Column(String(25), default="gemini")
    gemini_api_key = Column(String(100), nullable=True)
    openai_api_key = Column(String(100), nullable=True)
    ollama_api_url = Column(String(100), default="http://localhost:11434")
    
    # Voice controls
    voice_enabled = Column(Boolean, default=True)
    wake_word_enabled = Column(Boolean, default=True)
    voice_gender = Column(String(10), default="female") # male or female
    voice_rate = Column(Integer, default=180)
    voice_volume = Column(Float, default=1.0)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="settings")
