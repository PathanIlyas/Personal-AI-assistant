from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
from database.session import get_db
from database.models.user import UserSettings
from services.chat_service import chat_service
from api.schemas.chat import (
    SessionCreateSchema, 
    SessionResponseSchema, 
    MessageCreateSchema, 
    MessageResponseSchema
)
from utils.logger import get_logger

router = APIRouter(prefix="/chat", tags=["Chat"])
logger = get_logger("api_chat")

@router.post("/sessions", response_model=SessionResponseSchema)
def create_session(payload: SessionCreateSchema):
    """Creates a new conversation chat session."""
    session_id = chat_service.create_session(title=payload.title or "New Chat")
    if session_id == -1:
        raise HTTPException(status_code=500, detail="Failed to create session.")
    
    with get_db().__next__() as db:
        from database.models.chat import ChatSession
        sess = db.query(ChatSession).filter(ChatSession.id == session_id).first()
        return sess

@router.get("/sessions", response_model=List[SessionResponseSchema])
def list_sessions():
    """Lists all active chat sessions."""
    sessions_data = chat_service.get_sessions()
    # Build ORM-like response
    with get_db().__next__() as db:
        from database.models.chat import ChatSession
        ids = [s["id"] for s in sessions_data]
        sessions = db.query(ChatSession).filter(ChatSession.id.in_(ids)).order_by(ChatSession.created_at.desc()).all() if ids else []
        return sessions

@router.get("/sessions/{session_id}/history", response_model=List[MessageResponseSchema])
def get_session_history(session_id: int):
    """Fetches full dialogue history for a session."""
    with get_db().__next__() as db:
        from database.models.chat import ChatMessage
        messages = db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(ChatMessage.timestamp.asc()).all()
        return messages

@router.post("/sessions/{session_id}/message")
def send_message(session_id: int, payload: MessageCreateSchema, db: Session = Depends(get_db)):
    """Sends a message to the assistant and streams the generated response."""
    # Find settings for active AI provider
    settings = db.query(UserSettings).filter(UserSettings.user_id == 1).first()
    if not settings:
        settings = UserSettings(user_id=1)
        db.add(settings)
        db.commit()
        db.refresh(settings)

    def event_generator():
        try:
            stream = chat_service.stream_response(
                session_id=session_id,
                user_message=payload.content,
                provider_name=settings.ai_provider,
                gemini_key=settings.gemini_api_key,
                openai_key=settings.openai_api_key,
                ollama_url=settings.ollama_api_url
            )
            for chunk in stream:
                yield chunk
        except Exception as e:
            logger.error(f"Error during API stream: {e}")
            yield f"[API Error: {str(e)}]"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
