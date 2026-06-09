from typing import Generator, List, Dict, Optional
from core.ai.gemini_provider import GeminiProvider
from core.ai.openai_provider import OpenAIProvider
from core.ai.ollama_provider import OllamaProvider
from config.settings import settings as env_settings
from utils.logger import get_logger

logger = get_logger("ai_manager")

class AIManager:
    def __init__(self):
        self._gemini_provider: Optional[GeminiProvider] = None
        self._openai_provider: Optional[OpenAIProvider] = None
        self._ollama_provider: Optional[OllamaProvider] = None

    def get_provider(
        self, 
        provider_name: str, 
        gemini_key: Optional[str] = None, 
        openai_key: Optional[str] = None, 
        ollama_url: Optional[str] = None
    ):
        """Retrieves or instantiates the requested AI provider with provided credentials."""
        name = provider_name.lower().strip()
        
        # Use database-provided credentials, falling back to environment settings
        g_key = gemini_key or env_settings.GEMINI_API_KEY
        o_key = openai_key or env_settings.OPENAI_API_KEY
        ol_url = ollama_url or env_settings.OLLAMA_API_URL

        if name == "gemini":
            if not self._gemini_provider or self._gemini_provider.api_key != g_key:
                self._gemini_provider = GeminiProvider(api_key=g_key)
            return self._gemini_provider
            
        elif name == "openai":
            if not self._openai_provider or self._openai_provider.api_key != o_key:
                self._openai_provider = OpenAIProvider(api_key=o_key)
            return self._openai_provider
            
        elif name == "ollama":
            if not self._ollama_provider or self._ollama_provider.api_url != ol_url:
                self._ollama_provider = OllamaProvider(api_url=ol_url)
            return self._ollama_provider
            
        else:
            logger.error(f"Unknown AI provider specified: {provider_name}. Defaulting to Gemini.")
            if not self._gemini_provider or self._gemini_provider.api_key != g_key:
                self._gemini_provider = GeminiProvider(api_key=g_key)
            return self._gemini_provider

    def generate_response(
        self,
        prompt: str,
        history: Optional[List[Dict[str, str]]] = None,
        system_prompt: Optional[str] = None,
        provider_name: Optional[str] = None,
        gemini_key: Optional[str] = None,
        openai_key: Optional[str] = None,
        ollama_url: Optional[str] = None
    ) -> str:
        """Helper to generate a response from the current active provider."""
        prov = provider_name or env_settings.DEFAULT_AI_PROVIDER
        provider = self.get_provider(prov, gemini_key, openai_key, ollama_url)
        return provider.generate_response(prompt, history, system_prompt)

    def generate_stream(
        self,
        prompt: str,
        history: Optional[List[Dict[str, str]]] = None,
        system_prompt: Optional[str] = None,
        provider_name: Optional[str] = None,
        gemini_key: Optional[str] = None,
        openai_key: Optional[str] = None,
        ollama_url: Optional[str] = None
    ) -> Generator[str, None, None]:
        """Helper to stream the response from the current active provider."""
        prov = provider_name or env_settings.DEFAULT_AI_PROVIDER
        provider = self.get_provider(prov, gemini_key, openai_key, ollama_url)
        return provider.generate_stream(prompt, history, system_prompt)

# Global Instance
ai_manager = AIManager()
