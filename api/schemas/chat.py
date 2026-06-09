from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class MessageCreateSchema(BaseModel):
    content: str

class MessageResponseSchema(BaseModel):
    role: str
    content: str
    timestamp: Optional[datetime] = None

    class Config:
        from_attributes = True

class SessionCreateSchema(BaseModel):
    title: Optional[str] = "New Chat Session"

class SessionResponseSchema(BaseModel):
    id: int
    title: str
    created_at: datetime

    class Config:
        from_attributes = True
