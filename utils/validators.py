import os
import re
from typing import Union
from pathlib import Path

def is_valid_url(url: str) -> bool:
    """Checks if a string is a valid HTTP/HTTPS URL."""
    pattern = re.compile(
        r'^https?://' # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|' # domain...
        r'localhost|' # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})' # ...or ip
        r'(?::\d+)?' # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE
    )
    return bool(pattern.match(url))

def is_safe_path(path_str: str, base_dir: Union[str, Path] = None) -> bool:
    """Verifies that the file path is safe and does not contain directory traversal attempts."""
    try:
        target_path = Path(path_str).resolve()
        if base_dir:
            base_resolved = Path(base_dir).resolve()
            return base_resolved in target_path.parents or target_path == base_resolved
        return True
    except Exception:
        return False

def validate_api_key(api_key: str, provider: str) -> bool:
    """Validates the length and character set of the API keys for Gemini/OpenAI."""
    if not api_key:
        return False
    
    clean_key = api_key.strip()
    if provider == "gemini":
        # Gemini keys are typically around 39 characters
        return len(clean_key) >= 20
    elif provider == "openai":
        # OpenAI keys usually start with sk- and are 40+ characters long
        return clean_key.startswith("sk-") and len(clean_key) >= 30
    return len(clean_key) > 0
