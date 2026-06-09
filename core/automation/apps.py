import os
import shutil
import subprocess
import sys
from typing import Tuple
from utils.logger import get_logger

logger = get_logger("automation_apps")

# Map of common app names to their Windows executable commands
WINDOWS_APP_MAP = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "cmd": "cmd.exe",
    "command prompt": "cmd.exe",
    "paint": "mspaint.exe",
    "mspaint": "mspaint.exe",
    "explorer": "explorer.exe",
    "file explorer": "explorer.exe",
    "task manager": "taskmgr.exe",
    "taskmgr": "taskmgr.exe",
    "chrome": "chrome.exe",
    "google chrome": "chrome.exe",
    "browser": "chrome.exe"
}

WINDOWS_APP_PATHS = {
    "chrome.exe": [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    ]
}

def launch_application(app_name: str) -> Tuple[bool, str]:
    """Launches an application based on its name or specific path."""
    try:
        app_name_lower = app_name.strip().lower()
        
        if sys.platform == "win32":
            # Check map
            exec_name = WINDOWS_APP_MAP.get(app_name_lower, app_name)
            logger.info(f"Attempting to launch Windows app: {exec_name}")

            resolved_path = _resolve_windows_executable(exec_name)
            if resolved_path:
                subprocess.Popen([resolved_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return True, f"Successfully launched {app_name}"
            
            # Use os.startfile for Windows (best way to open system tools and files)
            # If exec_name is a short command like calc.exe, startfile will run it
            try:
                os.startfile(exec_name)
                return True, f"Successfully launched {app_name}"
            except FileNotFoundError:
                # Try subprocess fallback
                subprocess.Popen(exec_name, shell=True)
                return True, f"Launched {app_name} via subprocess shell"
        else:
            # Unix-like system fallbacks
            logger.info(f"Attempting to launch Unix app: {app_name_lower}")
            if app_name_lower in ["calculator", "calc"]:
                cmd = "gnome-calculator" if os.path.exists("/usr/bin/gnome-calculator") else "open -a Calculator"
            elif app_name_lower in ["notepad", "editor"]:
                cmd = "gedit" if os.path.exists("/usr/bin/gedit") else "open -a TextEdit"
            else:
                cmd = app_name_lower
            
            subprocess.Popen(cmd.split(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True, f"Successfully launched {app_name}"
            
    except Exception as e:
        logger.exception(f"Failed to launch application: {app_name}")
        return False, f"Failed to open {app_name}: {str(e)}"

def _resolve_windows_executable(exec_name: str) -> str | None:
    found = shutil.which(exec_name)
    if found:
        return found

    for path in WINDOWS_APP_PATHS.get(exec_name.lower(), []):
        expanded_path = os.path.expandvars(path)
        if os.path.exists(expanded_path):
            return expanded_path

    return None
