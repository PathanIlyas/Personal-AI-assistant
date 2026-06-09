from typing import Generator, List, Dict, Optional, Any
from database.session import get_db_session
from database.models.chat import ChatSession, ChatMessage
from core.agent.executor import agent_executor
from utils.logger import get_logger

logger = get_logger("chat_service")

class ChatService:
    def create_session(self, title: str = "New Chat") -> int:
        """Creates a new conversation session."""
        try:
            with get_db_session() as db:
                session = ChatSession(title=title.strip())
                db.add(session)
                db.flush()
                session_id = session.id
                logger.info(f"Created chat session ID {session_id}")
                return session_id
        except Exception as e:
            logger.error(f"Failed to create chat session: {e}")
            return -1

    def get_sessions(self) -> List[Dict[str, Any]]:
        """Retrieves all chat sessions sorted by creation date descending."""
        try:
            with get_db_session() as db:
                sessions = db.query(ChatSession).order_by(ChatSession.created_at.desc()).all()
                return [
                    {
                        "id": s.id,
                        "title": s.title,
                        "created_at": s.created_at.isoformat()
                    }
                    for s in sessions
                ]
        except Exception as e:
            logger.error(f"Failed to get chat sessions: {e}")
            return []

    def get_session_history(self, session_id: int) -> List[Dict[str, str]]:
        """Retrieves the list of messages in a session for LLM context."""
        try:
            with get_db_session() as db:
                messages = db.query(ChatMessage).filter(
                    ChatMessage.session_id == session_id
                ).order_by(ChatMessage.timestamp.asc()).all()
                return [
                    {"role": m.role, "content": m.content}
                    for m in messages
                ]
        except Exception as e:
            logger.error(f"Failed to load chat history for session {session_id}: {e}")
            return []

    def save_message(self, session_id: int, role: str, content: str) -> bool:
        """Saves a single message entry into the database."""
        try:
            with get_db_session() as db:
                msg = ChatMessage(session_id=session_id, role=role, content=content)
                db.add(msg)
                
                # Auto-update session title if it is default
                session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
                if session and session.title == "New Chat Session" and role == "user":
                    session.title = content[:30] + ("..." if len(content) > 30 else "")
            return True
        except Exception as e:
            logger.error(f"Failed to save chat message: {e}")
            return False

    def delete_session(self, session_id: int) -> bool:
        """Deletes a chat session and all its messages."""
        try:
            with get_db_session() as db:
                session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
                if session:
                    db.delete(session)
                    logger.info(f"Deleted chat session ID {session_id}")
                    return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete chat session {session_id}: {e}")
            return False

    def stream_response(
        self,
        session_id: int,
        user_message: str,
        provider_name: str,
        gemini_key: Optional[str] = None,
        openai_key: Optional[str] = None,
        ollama_url: Optional[str] = None
    ) -> Generator[str, None, None]:
        """Saves the user message, streams the agent response, and commits the response to the DB."""
        # 1. Save user message
        self.save_message(session_id, "user", user_message)
        
        # 2. Get history
        history = self.get_session_history(session_id)[:-1] # Exclude the user message we just saved to avoid duplicates
        
        # 3. Stream agent output
        full_response = ""
        try:
            stream = agent_executor.run_agent_stream(
                prompt=user_message,
                history=history,
                provider_name=provider_name,
                gemini_key=gemini_key,
                openai_key=openai_key,
                ollama_url=ollama_url
            )
            for chunk in stream:
                full_response += chunk
                yield chunk
        finally:
            # 4. Save agent message
            if full_response:
                self.save_message(session_id, "assistant", full_response)

# Global Instance
chat_service = ChatService()
