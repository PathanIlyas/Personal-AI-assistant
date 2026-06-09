from pydantic import BaseModel, Field
from typing import Optional

class SettingsSchema(BaseModel):
    theme: str = Field(default="dark", description="Visual theme (dark, light)")
    ai_provider: str = Field(default="gemini", description="Active AI LLM Provider")
    gemini_api_key: Optional[str] = Field(default=None, description="Google Gemini API Key")
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API Key")
    ollama_api_url: str = Field(default="http://localhost:11434", description="Ollama API base URL")
    
    voice_enabled: bool = Field(default=True, description="Enable voice synthesis and playback")
    wake_word_enabled: bool = Field(default=True, description="Enable background wake-word triggers")
    voice_gender: str = Field(default="female", description="Voice gender (male, female)")
    voice_rate: int = Field(default=180, description="Speech speaking rate (words per minute)")
    voice_volume: float = Field(default=1.0, description="Speech playback volume (0.0 to 1.0)")

class SettingsUpdateSchema(BaseModel):
    theme: Optional[str] = None
    ai_provider: Optional[str] = None
    gemini_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    ollama_api_url: Optional[str] = None
    
    voice_enabled: Optional[bool] = None
    wake_word_enabled: Optional[bool] = None
    voice_gender: Optional[str] = None
    voice_rate: Optional[int] = None
    voice_volume: Optional[float] = None
