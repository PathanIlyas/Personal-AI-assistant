import logging
from config.constants import LOGS_DIR
from config.settings import settings
from config.logging_config import setup_logging

# Initialize logging when this utility is imported
setup_logging(LOGS_DIR, debug=settings.DEBUG)

def get_logger(name: str) -> logging.Logger:
    """Retrieves a named logger configured with the application handlers."""
    return logging.getLogger(name)
