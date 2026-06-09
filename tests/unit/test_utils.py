import pytest
from utils.security import hash_password, verify_password
from utils.helpers import format_bytes
from utils.validators import is_valid_url, is_safe_path

def test_password_security():
    password = "SuperSecurePassword123!"
    hashed, salt = hash_password(password)
    
    assert hashed != password
    assert len(salt) == 32
    assert verify_password(password, hashed, salt) is True
    assert verify_password("wrong_password", hashed, salt) is False

def test_byte_formatter():
    assert format_bytes(0) == "0 B"
    assert format_bytes(1024) == "1.00 KB"
    assert format_bytes(1048576) == "1.00 MB"
    assert format_bytes(1073741824) == "1.00 GB"

def test_url_validator():
    assert is_valid_url("https://google.com") is True
    assert is_valid_url("http://localhost:8000/api") is True
    assert is_valid_url("not-a-valid-url") is False

def test_path_safety():
    # Relative path checks or safe directory structures
    assert is_safe_path("C:/Windows/System32/cmd.exe", base_dir="C:/SafeDir") is False
    assert is_safe_path("d:/maze-ai/core", base_dir="d:/maze-ai") is True
