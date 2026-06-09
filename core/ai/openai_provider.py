from openai import OpenAI
from typing import Generator, List, Dict, Optional
from utils.logger import get_logger

logger = get_logger("openai_provider")

class OpenAIProvider:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.model_name = "gpt-4o"
        self._initialized = False
        
        if api_key:
            try:
                self.client = OpenAI(api_key=api_key)
                self._initialized = True
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")

    def generate_response(
        self, 
        prompt: str, 
        history: Optional[List[Dict[str, str]]] = None, 
        system_prompt: Optional[str] = None
    ) -> str:
        """Generates a complete response for a given prompt and context."""
        if not self._initialized or not self.api_key:
            return "Error: OpenAI API Key is not set. Please configure it in Settings."

        try:
            self.client = OpenAI(api_key=self.api_key) # Re-init if key changed
            messages = self._build_messages(prompt, history, system_prompt)
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=0.7
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.exception("Error during OpenAI generation")
            return f"Error: {str(e)}"

    def generate_stream(
        self, 
        prompt: str, 
        history: Optional[List[Dict[str, str]]] = None, 
        system_prompt: Optional[str] = None
    ) -> Generator[str, None, None]:
        """Streams the response for real-time output."""
        if not self._initialized or not self.api_key:
            yield "Error: OpenAI API Key is not set. Please configure it in Settings."
            return

        try:
            self.client = OpenAI(api_key=self.api_key)
            messages = self._build_messages(prompt, history, system_prompt)
            
            stream = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=0.7,
                stream=True
            )
            
            for chunk in stream:
                content = chunk.choices[0].delta.content
                if content:
                    yield content
        except Exception as e:
            logger.exception("Error during OpenAI streaming")
            yield f"\n[Error: {str(e)}]"

    def _build_messages(
        self, 
        prompt: str, 
        history: Optional[List[Dict[str, str]]], 
        system_prompt: Optional[str]
    ) -> List[Dict[str, str]]:
        """Constructs a list of message objects for the Chat Completion API."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
            
        if history:
            for msg in history:
                messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", "")
                })
                
        messages.append({"role": "user", "content": prompt})
        return messages
