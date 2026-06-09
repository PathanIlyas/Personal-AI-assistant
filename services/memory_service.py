from typing import List, Dict, Optional, Any
from datetime import datetime
from core.memory.memory_engine import memory_engine
from core.memory.notes import notes_manager
from core.memory.reminders import reminders_manager
from utils.logger import get_logger

logger = get_logger("memory_service")

class MemoryService:
    # --- Semantic memory ---
    def store_memory(self, key: str, value: str, category: str = "general") -> bool:
        return memory_engine.store_memory(key, value, category)

    def retrieve_memory(self, key: str) -> Optional[str]:
        return memory_engine.retrieve_memory(key)

    def list_memories(self) -> List[Dict[str, str]]:
        return memory_engine.get_all_memories()

    def delete_memory(self, key: str) -> bool:
        return memory_engine.delete_memory(key)

    # --- Notes ---
    def add_note(self, title: str, content: str, tags: Optional[str] = None) -> Optional[int]:
        return notes_manager.create_note(title, content, tags)

    def list_notes(self) -> List[Dict[str, Any]]:
        return notes_manager.get_notes()

    def edit_note(self, note_id: int, title: str, content: str, tags: Optional[str] = None) -> bool:
        return notes_manager.update_note(note_id, title, content, tags)

    def remove_note(self, note_id: int) -> bool:
        return notes_manager.delete_note(note_id)

    # --- Reminders ---
    def add_reminder(
        self, 
        title: str, 
        description: Optional[str] = None, 
        due_date: Optional[datetime] = None
    ) -> Optional[int]:
        return reminders_manager.create_reminder(title, description, due_date)

    def list_reminders(self, include_completed: bool = True) -> List[Dict[str, Any]]:
        return reminders_manager.get_reminders(include_completed)

    def complete_reminder(self, reminder_id: int, is_completed: bool = True) -> bool:
        return reminders_manager.set_completed(reminder_id, is_completed)

    def remove_reminder(self, reminder_id: int) -> bool:
        return reminders_manager.delete_reminder(reminder_id)

    def check_past_due(self) -> List[Dict[str, Any]]:
        return reminders_manager.check_past_due_reminders()

# Global Instance
memory_service = MemoryService()
