from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any, List
from services.automation_service import automation_service
from utils.logger import get_logger

router = APIRouter(prefix="/automation", tags=["Automation"])
logger = get_logger("api_automation")

@router.get("/stats", response_model=Dict[str, Any])
def get_system_stats():
    """Retrieves current CPU, RAM, and storage utilization."""
    return automation_service.get_system_usage()

@router.get("/activities", response_model=List[Dict[str, Any]])
def get_recent_activities(limit: int = Query(default=10, le=50)):
    """Retrieves recent system/automation actions logged in the DB."""
    return automation_service.get_recent_activities(limit=limit)

@router.post("/run")
def execute_system_command(command: str):
    """Runs a whitelisted shell command on the host machine."""
    success, output = automation_service.run_command(command)
    if not success:
        raise HTTPException(status_code=400, detail=output)
    return {"status": "success", "output": output}
