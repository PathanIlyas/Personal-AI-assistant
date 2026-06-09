import psutil
from typing import Tuple, Dict, Any
from config.settings import settings
from utils.helpers import run_system_command, format_bytes
from utils.logger import get_logger

logger = get_logger("automation_system")

def get_system_stats() -> Dict[str, Any]:
    """Retrieves current CPU, RAM, and Storage utilization details."""
    try:
        cpu_percent = psutil.cpu_percent(interval=None)
        
        # RAM
        virtual_mem = psutil.virtual_memory()
        ram_percent = virtual_mem.percent
        ram_used = virtual_mem.used
        ram_total = virtual_mem.total
        
        # Storage (Base drive '/')
        disk = psutil.disk_usage('/')
        disk_percent = disk.percent
        disk_used = disk.used
        disk_total = disk.total
        
        return {
            "cpu": {
                "percent": cpu_percent
            },
            "ram": {
                "percent": ram_percent,
                "used": format_bytes(ram_used),
                "total": format_bytes(ram_total)
            },
            "storage": {
                "percent": disk_percent,
                "used": format_bytes(disk_used),
                "total": format_bytes(disk_total)
            }
        }
    except Exception as e:
        logger.exception("Failed to collect system metrics")
        return {
            "cpu": {"percent": 0.0},
            "ram": {"percent": 0.0, "used": "N/A", "total": "N/A"},
            "storage": {"percent": 0.0, "used": "N/A", "total": "N/A"}
        }

def execute_whitelisted_command(command: str) -> Tuple[bool, str]:
    """Executes a system shell command if the base program is whitelisted in configurations."""
    try:
        cmd_parts = command.strip().split()
        if not cmd_parts:
            return False, "Empty command."

        base_cmd = cmd_parts[0].lower().replace(".exe", "")
        whitelist = settings.parsed_command_whitelist
        
        if base_cmd not in whitelist:
            return False, f"Command '{base_cmd}' is blocked. Allowed commands: {', '.join(whitelist)}"
        
        return run_system_command(command)
    except Exception as e:
        logger.exception(f"Whitelisted command run failed: {command}")
        return False, str(e)

def write_to_clipboard(text: str) -> Tuple[bool, str]:
    """Copies text to the system clipboard using PyQt6's clipboard service if available."""
    try:
        from PyQt6.QtWidgets import QApplication
        
        # Access application clipboard
        clipboard = QApplication.clipboard()
        if clipboard:
            clipboard.setText(text)
            return True, "Successfully copied text to clipboard."
        return False, "Clipboard service not available (QApplication instance not running)."
    except Exception as e:
        logger.error(f"Clipboard write failed: {e}")
        return False, str(e)

def read_from_clipboard() -> Tuple[bool, str]:
    """Reads text from the system clipboard using PyQt6's clipboard service."""
    try:
        from PyQt6.QtWidgets import QApplication
        
        clipboard = QApplication.clipboard()
        if clipboard:
            text = clipboard.text()
            return True, text
        return False, "Clipboard service not available."
    except Exception as e:
        logger.error(f"Clipboard read failed: {e}")
        return False, str(e)
