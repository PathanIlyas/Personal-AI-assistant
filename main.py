import sys
import os
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

from database.database import init_db
from api.server import start_server, stop_server
from ui.main_window import MainWindow
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from utils.logger import get_logger

logger = get_logger("main")

def main():
    logger.info("Initializing Maze application...")
    
    # 1. Initialize SQLite Database schemas
    try:
        init_db()
    except Exception as e:
        logger.critical(f"Database initialization failed: {e}")
        sys.exit(1)

    # 2. Start internal FastAPI server in the background
    try:
        start_server()
    except Exception as e:
        logger.error(f"Failed to start background API server: {e}")

    # 3. Start PyQt6 GUI Application
    app = QApplication(sys.argv)
    
    # Ensure high DPI display scaling works cleanly
    app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True) if hasattr(Qt.ApplicationAttribute, "AA_UseHighDpiPixmaps") else None

    window = MainWindow()
    window.show()

    logger.info("Maze window loaded. Starting QApplication main loop...")
    
    try:
        sys.exit(app.exec())
    except SystemExit:
        logger.info("QApplication loop exited.")
    finally:
        # Clean shutdown of background threads
        stop_server()
        logger.info("Maze application shutdown sequence complete.")

if __name__ == "__main__":
    main()
