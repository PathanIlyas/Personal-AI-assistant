from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from database.database import Base

class AutomationTask(Base):
    __tablename__ = "automation_tasks"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    action_type = Column(String(50), nullable=False) # 'system_command', 'open_website', 'file_operation', etc.
    details = Column(Text, nullable=True) # Description or actual command run
    status = Column(String(20), default="pending") # 'success', 'failed', 'pending'
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
