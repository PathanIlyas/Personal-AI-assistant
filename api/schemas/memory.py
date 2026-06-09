from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class NoteCreateSchema(BaseModel):
    title: str
    content: str
    tags: Optional[str] = None

class NoteResponseSchema(BaseModel):
    id: int
    title: str
    content: str
    tags: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ReminderCreateSchema(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[datetime] = None

class ReminderResponseSchema(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    is_completed: bool
    created_at: datetime

    class Config:
        from_attributes = True
