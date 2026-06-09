from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.session import get_db
from database.models.user import UserSettings
from api.schemas.settings import SettingsSchema, SettingsUpdateSchema
from utils.logger import get_logger

router = APIRouter(prefix="/settings", tags=["Settings"])
logger = get_logger("api_settings")

@router.get("", response_model=SettingsSchema)
def get_user_settings(db: Session = Depends(get_db)):
    """Retrieves settings for the primary user profile."""
    settings = db.query(UserSettings).filter(UserSettings.user_id == 1).first()
    if not settings:
        # Create default settings if not exists
        settings = UserSettings(user_id=1)
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings

@router.put("", response_model=SettingsSchema)
def update_user_settings(payload: SettingsUpdateSchema, db: Session = Depends(get_db)):
    """Updates one or more settings for the primary user."""
    settings = db.query(UserSettings).filter(UserSettings.user_id == 1).first()
    if not settings:
        settings = UserSettings(user_id=1)
        db.add(settings)
        db.commit()
        db.refresh(settings)
        
    # Apply updates
    update_data = payload.model_dump(exclude_unset=True)
    for key, val in update_data.items():
        setattr(settings, key, val)
        
    db.commit()
    db.refresh(settings)
    logger.info("User settings updated via REST API.")
    
    # Reload voice configurations in background service
    try:
        from services.voice_service import voice_service
        voice_service.reload_settings()
    except Exception as e:
        logger.warning(f"Failed to trigger voice config hot-reload: {e}")
        
    return settings
