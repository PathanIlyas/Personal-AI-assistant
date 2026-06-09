import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

class Settings(BaseSettings):
    # App Settings
    APP_NAME: str = "MJ"
    ENV: str = "development"
    DEBUG: bool = True

    # FastAPI Settings
    API_HOST: str = "127.0.0.1"
    API_PORT: int = 8000
    API_SECRET_KEY: str = "maze_secret_key_change_me_in_production"

    # Database Settings
    DATABASE_URL: str = "sqlite:///./maze.db"

    # AI Providers
    DEFAULT_AI_PROVIDER: str = "gemini"
    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    OLLAMA_API_URL: str = "http://localhost:11434"

    # Voice Settings
    WAKE_WORD: str = "hey mj"
    TTS_RATE: int = 180
    TTS_VOLUME: float = 1.0
    TTS_VOICE_INDEX: int = 1

    # Automation Whitelist
    COMMAND_WHITELIST: str = "dir,echo,ping,ipconfig,systeminfo"
    ALLOWED_WEBSITES: str = "google.com,github.com,stackoverflow.com,youtube.com,whatsapp.com"

    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parent.parent / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def parsed_command_whitelist(self) -> List[str]:
        return [cmd.strip() for cmd in self.COMMAND_WHITELIST.split(",") if cmd.strip()]

    @property
    def parsed_allowed_websites(self) -> List[str]:
        return [site.strip() for site in self.ALLOWED_WEBSITES.split(",") if site.strip()]

# Global Settings Instance
settings = Settings()
