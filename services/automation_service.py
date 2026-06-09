from typing import Tuple, List, Dict, Any
from datetime import datetime
from database.session import get_db_session
from database.models.task import AutomationTask
from core.automation import browser, files, apps, system
from utils.logger import get_logger

logger = get_logger("automation_service")

class AutomationService:
    def log_activity(
        self, 
        name: str, 
        action_type: str, 
        details: str, 
        status: str, 
        error: str = None
    ):
        """Creates a record of the executed command/task in the database."""
        try:
            with get_db_session() as db:
                task = AutomationTask(
                    name=name,
                    action_type=action_type,
                    details=details,
                    status=status,
                    error_message=error
                )
                db.add(task)
            logger.debug(f"Logged automation task: {name} | Status: {status}")
        except Exception as e:
            logger.error(f"Failed to log automation activity: {e}")

    def get_recent_activities(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Retrieves historical activities for the dashboard log."""
        try:
            with get_db_session() as db:
                tasks = db.query(AutomationTask).order_by(AutomationTask.created_at.desc()).limit(limit).all()
                return [
                    {
                        "id": t.id,
                        "name": t.name,
                        "action_type": t.action_type,
                        "details": t.details,
                        "status": t.status,
                        "error": t.error_message,
                        "created_at": t.created_at.isoformat()
                    }
                    for t in tasks
                ]
        except Exception as e:
            logger.error(f"Failed to get recent activities: {e}")
            return []

    # --- Actions ---
    def open_url(self, url: str) -> Tuple[bool, str]:
        success, msg = browser.open_website(url)
        self.log_activity("Open Website", "browser", url, "success" if success else "failed", None if success else msg)
        return success, msg

    def search_web(self, query: str) -> Tuple[bool, str]:
        success, msg = browser.search_google(query)
        self.log_activity("Google Search", "browser", query, "success" if success else "failed", None if success else msg)
        return success, msg

    def launch_app(self, app_name: str) -> Tuple[bool, str]:
        success, msg = apps.launch_application(app_name)
        self.log_activity("Launch Application", "app", app_name, "success" if success else "failed", None if success else msg)
        return success, msg

    def create_folder(self, path: str) -> Tuple[bool, str]:
        success, msg = files.create_folder(path)
        self.log_activity("Create Folder", "file_system", path, "success" if success else "failed", None if success else msg)
        return success, msg

    def create_file(self, path: str, content: str = "") -> Tuple[bool, str]:
        success, msg = files.write_text_file(path, content)
        self.log_activity("Create File", "file_system", f"Path: {path} | Size: {len(content)} chars", "success" if success else "failed", None if success else msg)
        return success, msg

    def read_file(self, path: str) -> Tuple[bool, str]:
        success, msg = files.read_text_file(path)
        detail = f"Read: {path}"
        self.log_activity("Read File", "file_system", detail, "success" if success else "failed", None if success else msg[:100])
        return success, msg

    def list_folder(self, path: str) -> Tuple[bool, Any]:
        success, result = files.list_folder_contents(path)
        detail = f"List contents of: {path}"
        # Result is List[dict] if success, else string error
        status = "success" if success else "failed"
        err = None if success else str(result)
        self.log_activity("List Folder", "file_system", detail, status, err)
        return success, result

    def run_command(self, command: str) -> Tuple[bool, str]:
        success, msg = system.execute_whitelisted_command(command)
        self.log_activity("Run Shell Command", "system", command, "success" if success else "failed", None if success else msg)
        return success, msg

    def get_system_usage(self) -> Dict[str, Any]:
        return system.get_system_stats()

# Global Instance
automation_service = AutomationService()
