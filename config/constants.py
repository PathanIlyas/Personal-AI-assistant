import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
LOGS_DIR = BASE_DIR / "logs"

# Ensure directories exist
os.makedirs(LOGS_DIR, exist_ok=True)
os.makedirs(ASSETS_DIR / "images", exist_ok=True)
os.makedirs(ASSETS_DIR / "icons", exist_ok=True)
os.makedirs(ASSETS_DIR / "sounds", exist_ok=True)
os.makedirs(ASSETS_DIR / "animations", exist_ok=True)

# Application Info
APP_NAME = "MJ"
APP_VERSION = "1.0.0"

# UI Settings
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 750
THEME_DARK = "dark"
THEME_LIGHT = "light"

# Colors (Futuristic glassmorphism theme)
COLOR_PRIMARY = "#00F0FF"      # Cyan accent
COLOR_SECONDARY = "#FF007F"    # Neon pink / magenta
COLOR_BG_DARK = "#0D0F12"      # Deep void background
COLOR_CARD_DARK = "rgba(20, 24, 33, 0.7)" # Translucent gray card
COLOR_TEXT_PRIMARY = "#FFFFFF" # White text
COLOR_TEXT_SECONDARY = "#8F9CAE" # Slate text

# AI Assistant Config
DEFAULT_SYSTEM_PROMPT = """You are MJ, a highly advanced, futuristic desktop AI assistant designed for developers, students, and professionals. 
You possess capabilities to execute desktop actions, analyze files, remember long-term interactions, and assist with complex reasoning and coding tasks.
Keep your responses helpful, clear, and structured. Use Markdown format where appropriate.
Reply in the user's language style. Use English for English, Hindi/Hinglish for Hindi, and mixed Hinglish when the user mixes Hindi and English.
If the user asks you to perform a system action (like creating a file, searching Google, etc.), you can do so by calling your internal tools.
"""

# Voice
WAKE_WORD_DEFAULT = "hey mj"
TTS_DEFAULT_RATE = 180
TTS_DEFAULT_VOLUME = 1.0
