from typing import List, Dict, Optional, Any
from datetime import datetime
from database.session import get_db_session
from database.models.memory import Note
from utils.logger import get_logger

logger = get_logger("notes_manager")

class NotesManager:
    def create_note(self, title: str, content: str, tags: Optional[str] = None) -> Optional[int]:
        """Creates a new user note."""
        try:
            with get_db_session() as db:
                note = Note(
                    title=title.strip(),
                    content=content.strip(),
                    tags=tags.strip() if tags else None
                )
                db.add(note)
                db.flush() # Populate ID
                note_id = note.id
                logger.info(f"Created note '{title}' with ID {note_id}")
                return note_id
        except Exception as e:
            logger.error(f"Failed to create note: {e}")
            return None

    def get_notes(self) -> List[Dict[str, Any]]:
        """Retrieves all notes sorted by update date descending."""
        try:
            with get_db_session() as db:
                notes = db.query(Note).order_by(Note.updated_at.desc()).all()
                return [
                    {
                        "id": n.id,
                        "title": n.title,
                        "content": n.content,
                        "tags": n.tags,
                        "created_at": n.created_at.isoformat(),
                        "updated_at": n.updated_at.isoformat()
                    }
                    for n in notes
                ]
        except Exception as e:
            logger.error(f"Failed to get notes: {e}")
            return []

    def update_note(self, note_id: int, title: str, content: str, tags: Optional[str] = None) -> bool:
        """Updates an existing note."""
        try:
            with get_db_session() as db:
                note = db.query(Note).filter(Note.id == note_id).first()
                if note:
                    note.title = title.strip()
                    note.content = content.strip()
                    note.tags = tags.strip() if tags else None
                    note.updated_at = datetime.utcnow()
                    logger.info(f"Updated note ID {note_id}")
                    return True
            return False
        except Exception as e:
            logger.error(f"Failed to update note ID {note_id}: {e}")
            return False

    def delete_note(self, note_id: int) -> bool:
        """Deletes a note by its ID."""
        try:
            with get_db_session() as db:
                note = db.query(Note).filter(Note.id == note_id).first()
                if note:
                    db.delete(note)
                    logger.info(f"Deleted note ID {note_id}")
                    return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete note ID {note_id}: {e}")
            return False

# Global Instance
notes_manager = NotesManager()
