from typing import List, Dict, Optional, Any
from datetime import datetime
from database.session import get_db_session
from database.models.memory import Reminder
from utils.logger import get_logger

logger = get_logger("reminders_manager")

class RemindersManager:
    def create_reminder(
        self, 
        title: str, 
        description: Optional[str] = None, 
        due_date: Optional[datetime] = None
    ) -> Optional[int]:
        """Creates a new user reminder."""
        try:
            with get_db_session() as db:
                reminder = Reminder(
                    title=title.strip(),
                    description=description.strip() if description else None,
                    due_date=due_date,
                    is_completed=False
                )
                db.add(reminder)
                db.flush()
                reminder_id = reminder.id
                logger.info(f"Created reminder '{title}' with ID {reminder_id} due at {due_date}")
                return reminder_id
        except Exception as e:
            logger.error(f"Failed to create reminder: {e}")
            return None

    def get_reminders(self, include_completed: bool = True) -> List[Dict[str, Any]]:
        """Retrieves reminders, optionally filtering out completed ones."""
        try:
            with get_db_session() as db:
                query = db.query(Reminder)
                if not include_completed:
                    query = query.filter(Reminder.is_completed == False)
                reminders = query.order_by(Reminder.due_date.asc().nullslast()).all()
                return [
                    {
                        "id": r.id,
                        "title": r.title,
                        "description": r.description,
                        "due_date": r.due_date.isoformat() if r.due_date else None,
                        "is_completed": r.is_completed,
                        "created_at": r.created_at.isoformat()
                    }
                    for r in reminders
                ]
        except Exception as e:
            logger.error(f"Failed to retrieve reminders: {e}")
            return []

    def set_completed(self, reminder_id: int, is_completed: bool = True) -> bool:
        """Marks a reminder as completed or pending."""
        try:
            with get_db_session() as db:
                reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
                if reminder:
                    reminder.is_completed = is_completed
                    logger.info(f"Updated completed state of reminder ID {reminder_id} to {is_completed}")
                    return True
            return False
        except Exception as e:
            logger.error(f"Failed to update completion state for reminder ID {reminder_id}: {e}")
            return False

    def delete_reminder(self, reminder_id: int) -> bool:
        """Deletes a reminder entry."""
        try:
            with get_db_session() as db:
                reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
                if reminder:
                    db.delete(reminder)
                    logger.info(f"Deleted reminder ID {reminder_id}")
                    return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete reminder ID {reminder_id}: {e}")
            return False

    def check_past_due_reminders(self) -> List[Dict[str, Any]]:
        """Retrieves pending reminders whose due dates are in the past relative to now."""
        try:
            now = datetime.utcnow()
            with get_db_session() as db:
                past_due = db.query(Reminder).filter(
                    Reminder.is_completed == False,
                    Reminder.due_date <= now
                ).all()
                return [
                    {
                        "id": r.id,
                        "title": r.title,
                        "due_date": r.due_date.isoformat()
                    }
                    for r in past_due
                ]
        except Exception as e:
            logger.error(f"Failed to check past due reminders: {e}")
            return []

# Global Instance
reminders_manager = RemindersManager()
