import hashlib
import secrets
import base64
from utils.logger import get_logger

logger = get_logger("security")

def hash_password(password: str, salt: str = None) -> tuple[str, str]:
    """Hashes a password with PBKDF2. Returns (hashed_hex, salt_hex)."""
    if salt is None:
        salt = secrets.token_hex(16)
    
    dk = hashlib.pbkdf2_hmac(
        'sha256', 
        password.encode('utf-8'), 
        salt.encode('utf-8'), 
        100000
    )
    return dk.hex(), salt

def verify_password(password: str, hashed: str, salt: str) -> bool:
    """Verifies a password against its hash and salt."""
    new_hash, _ = hash_password(password, salt)
    return secrets.compare_digest(new_hash, hashed)

def generate_api_key() -> str:
    """Generates a secure random API key for authentication with internal API."""
    return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8')
