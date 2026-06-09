from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from services.memory_service import memory_service
from api.schemas.memory import (
    NoteCreateSchema, NoteResponseSchema,
    ReminderCreateSchema, ReminderResponseSchema
)
from database.session import get_db
from utils.logger import get_logger

router = APIRouter(prefix="/memory", tags=["Memory"])
logger = get_logger("api_memory")

# --- Notes Endpoints ---

@router.post("/notes", response_model=NoteResponseSchema)
def create_note(payload: NoteCreateSchema):
    """Creates a user note."""
    note_id = memory_service.add_note(payload.title, payload.content, payload.tags)
    if not note_id:
        raise HTTPException(status_code=500, detail="Failed to create note.")
    
    with get_db().__next__() as db:
        from database.models.memory import Note
        return db.query(Note).filter(Note.id == note_id).first()

@router.get("/notes", response_model=List[NoteResponseSchema])
def list_notes():
    """Lists all user notes."""
    with get_db().__next__() as db:
        from database.models.memory import Note
        return db.query(Note).order_by(Note.updated_at.desc()).all()

@router.put("/notes/{note_id}", response_model=NoteResponseSchema)
def update_note(note_id: int, payload: NoteCreateSchema):
    """Updates an existing note."""
    success = memory_service.edit_note(note_id, payload.title, payload.content, payload.tags)
    if not success:
        raise HTTPException(status_code=404, detail="Note not found or update failed.")
    
    with get_db().__next__() as db:
        from database.models.memory import Note
        return db.query(Note).filter(Note.id == note_id).first()

@router.delete("/notes/{note_id}")
def delete_note(note_id: int):
    """Deletes a note."""
    success = memory_service.remove_note(note_id)
    if not success:
        raise HTTPException(status_code=404, detail="Note not found.")
    return {"message": f"Successfully deleted note {note_id}"}


# --- Reminders Endpoints ---

@router.post("/reminders", response_model=ReminderResponseSchema)
def create_reminder(payload: ReminderCreateSchema):
    """Creates a task reminder."""
    reminder_id = memory_service.add_reminder(payload.title, payload.description, payload.due_date)
    if not reminder_id:
        raise HTTPException(status_code=500, detail="Failed to create reminder.")
    
    with get_db().__next__() as db:
        from database.models.memory import Reminder
        return db.query(Reminder).filter(Reminder.id == reminder_id).first()

@router.get("/reminders", response_model=List[ReminderResponseSchema])
def list_reminders(include_completed: bool = Query(default=True)):
    """Lists reminders."""
    with get_db().__next__() as db:
        from database.models.memory import Reminder
        query = db.query(Reminder)
        if not include_completed:
            query = query.filter(Reminder.is_completed == False)
        return query.order_by(Reminder.due_date.asc().nullslast()).all()

@router.put("/reminders/{reminder_id}/complete", response_model=ReminderResponseSchema)
def complete_reminder(reminder_id: int, is_completed: bool = Query(default=True)):
    """Marks a reminder as completed or pending."""
    success = memory_service.complete_reminder(reminder_id, is_completed)
    if not success:
        raise HTTPException(status_code=404, detail="Reminder not found.")
    
    with get_db().__next__() as db:
        from database.models.memory import Reminder
        return db.query(Reminder).filter(Reminder.id == reminder_id).first()

@router.delete("/reminders/{reminder_id}")
def delete_reminder(reminder_id: int):
    """Deletes a reminder."""
    success = memory_service.remove_reminder(reminder_id)
    if not success:
        raise HTTPException(status_code=404, detail="Reminder not found.")
    return {"message": f"Successfully deleted reminder {reminder_id}"}
