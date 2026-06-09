import os
from pathlib import Path
from typing import Tuple, List, Dict
from utils.validators import is_safe_path
from utils.logger import get_logger

logger = get_logger("automation_files")

def create_folder(folder_path: str) -> Tuple[bool, str]:
    """Creates a new folder at the given path."""
    try:
        resolved_path = Path(folder_path).resolve()
        # Enforce basic safety checks (don't write to System32, etc.)
        if not is_safe_path(str(resolved_path)):
            return False, "Access denied: Path target is not in a safe directory."

        if resolved_path.exists():
            return True, f"Folder already exists at: {resolved_path}"

        logger.info(f"Creating directory: {resolved_path}")
        resolved_path.mkdir(parents=True, exist_ok=True)
        return True, f"Successfully created folder: {resolved_path}"
    except Exception as e:
        logger.exception(f"Failed to create folder: {folder_path}")
        return False, f"Error creating folder: {str(e)}"

def write_text_file(file_path: str, content: str = "") -> Tuple[bool, str]:
    """Writes content to a text file, creating parent folders if necessary."""
    try:
        resolved_path = Path(file_path).resolve()
        if not is_safe_path(str(resolved_path)):
            return False, "Access denied: Path target is not in a safe directory."

        # Create parents
        resolved_path.parent.mkdir(parents=True, exist_ok=True)

        logger.info(f"Writing to file: {resolved_path}")
        with open(resolved_path, "w", encoding="utf-8") as f:
            f.write(content)
        return True, f"Successfully wrote file: {resolved_path}"
    except Exception as e:
        logger.exception(f"Failed to write file: {file_path}")
        return False, f"Error writing file: {str(e)}"

def read_text_file(file_path: str) -> Tuple[bool, str]:
    """Reads content from a text file."""
    try:
        resolved_path = Path(file_path).resolve()
        if not resolved_path.exists():
            return False, f"File does not exist: {file_path}"
        
        if not resolved_path.is_file():
            return False, f"Path is not a file: {file_path}"

        logger.info(f"Reading file: {resolved_path}")
        with open(resolved_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return True, content
    except Exception as e:
        logger.exception(f"Failed to read file: {file_path}")
        return False, f"Error reading file: {str(e)}"

def list_folder_contents(folder_path: str) -> Tuple[bool, List[Dict[str, str]]]:
    """Lists files and subdirectories inside a directory."""
    try:
        resolved_path = Path(folder_path).resolve()
        if not resolved_path.exists():
            return False, f"Directory does not exist: {folder_path}"
        
        if not resolved_path.is_dir():
            return False, f"Path is not a directory: {folder_path}"

        logger.info(f"Listing directory: {resolved_path}")
        items = []
        for entry in os.scandir(resolved_path):
            stat = entry.stat()
            items.append({
                "name": entry.name,
                "path": entry.path,
                "type": "directory" if entry.is_dir() else "file",
                "size": stat.st_size if entry.is_file() else 0
            })
        return True, items
    except Exception as e:
        logger.exception(f"Failed to list directory: {folder_path}")
        return False, []
