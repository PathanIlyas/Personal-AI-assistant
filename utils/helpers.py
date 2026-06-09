import subprocess
import os
import sys
from typing import Tuple, Optional
from utils.logger import get_logger

logger = get_logger("helpers")

def format_bytes(size_bytes: int) -> str:
    """Formats raw bytes to a human-readable string (KB, MB, GB)."""
    if size_bytes == 0:
        return "0 B"
    size_name = ("B", "KB", "MB", "GB", "TB")
    i = 0
    while size_bytes >= 1024 and i < len(size_name) - 1:
        size_bytes /= 1024.0
        i += 1
    return f"{size_bytes:.2f} {size_name[i]}"

def run_system_command(command: str) -> Tuple[bool, str]:
    """Executes a system command and returns (success, output_or_error)."""
    try:
        logger.info(f"Executing system command: {command}")
        # Run process safely in windows or unix
        shell_val = True if sys.platform == "win32" else False
        
        result = subprocess.run(
            command,
            shell=shell_val,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=15
        )
        
        if result.returncode == 0:
            return True, result.stdout
        else:
            return False, result.stderr or f"Command exited with code {result.returncode}"
    except subprocess.TimeoutExpired:
        logger.warning(f"Command execution timed out: {command}")
        return False, "Command timed out after 15 seconds."
    except Exception as e:
        logger.exception(f"Failed to execute command: {command}")
        return False, str(e)
