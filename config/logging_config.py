import os
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

def setup_logging(logs_dir: Path, debug: bool = True) -> None:
    """Configures application-wide logging, creating a console handler and a rolling file handler."""
    os.makedirs(logs_dir, exist_ok=True)
    log_file = logs_dir / "maze.log"

    log_level = logging.DEBUG if debug else logging.INFO

    # Define standard format
    log_format = logging.Formatter(
        "[%(asctime)s] %(levelname)s [%(name)s:%(filename)s:%(lineno)d] - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Root Logger Config
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Clean existing handlers to avoid duplicates
    if root_logger.hasHandlers():
        root_logger.handlers.clear()

    # Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(log_format)
    root_logger.addHandler(console_handler)

    # File Handler
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024, # 10MB
        backupCount=5,
        encoding="utf-8"
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(log_format)
    root_logger.addHandler(file_handler)

    logging.info(f"Logging initialized. Log file: {log_file} | Level: {logging.getLevelName(log_level)}")
