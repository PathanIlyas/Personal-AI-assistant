import google.generativeai as genai
from google.api_core.exceptions import NotFound
from typing import Generator, List, Dict, Any, Optional
from utils.logger import get_logger

logger = get_logger("gemini_provider")

class GeminiProvider:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.model_name = "gemini-2.5-flash"
        self.fallback_model_names = ["gemini-2.0-flash", "gemini-1.5-flash"]
        self._initialized = False
        
        if api_key:
            try:
                genai.configure(api_key=api_key)
                self._initialized = True
            except Exception as e:
                logger.error(f"Failed to configure Gemini: {e}")

    def generate_response(
        self, 
        prompt: str, 
        history: Optional[List[Dict[str, str]]] = None, 
        system_prompt: Optional[str] = None
    ) -> str:
        """Generates a complete response for a given prompt and context."""
        if not self._initialized:
            return "Error: Gemini API Key is not set or configuration failed. Please update it in Settings."

        try:
            # Re-initialize configuration if api_key changed
            genai.configure(api_key=self.api_key)

            last_error = None
            for model_name in self._model_candidates():
                try:
                    model = genai.GenerativeModel(
                        model_name=model_name,
                        system_instruction=system_prompt
                    )

                    if history:
                        chat = model.start_chat(history=self._convert_history(history))
                        response = chat.send_message(prompt)
                    else:
                        response = model.generate_content(prompt)

                    self.model_name = model_name
                    return response.text
                except NotFound as e:
                    last_error = e
                    logger.warning(f"Gemini model '{model_name}' unavailable, trying fallback.")
                    continue

            return f"Error: {str(last_error)}"
        except Exception as e:
            logger.exception("Error during Gemini generation")
            return f"Error: {str(e)}"

    def generate_stream(
        self, 
        prompt: str, 
        history: Optional[List[Dict[str, str]]] = None, 
        system_prompt: Optional[str] = None
    ) -> Generator[str, None, None]:
        """Streams the response for real-time output."""
        if not self._initialized:
            yield "Error: Gemini API Key is not set. Please update it in Settings."
            return

        try:
            genai.configure(api_key=self.api_key)

            last_error = None
            for model_name in self._model_candidates():
                try:
                    model = genai.GenerativeModel(
                        model_name=model_name,
                        system_instruction=system_prompt
                    )

                    if history:
                        chat = model.start_chat(history=self._convert_history(history))
                        response_stream = chat.send_message(prompt, stream=True)
                    else:
                        response_stream = model.generate_content(prompt, stream=True)

                    self.model_name = model_name
                    for chunk in response_stream:
                        if chunk.text:
                            yield chunk.text
                    return
                except NotFound as e:
                    last_error = e
                    logger.warning(f"Gemini model '{model_name}' unavailable, trying fallback.")
                    continue

            yield f"\n[Error: {str(last_error)}]"
        except Exception as e:
            logger.exception("Error during Gemini streaming")
            yield f"\n[Error: {str(e)}]"

    def _model_candidates(self) -> List[str]:
        candidates = [self.model_name, *self.fallback_model_names]
        return list(dict.fromkeys(candidates))

    def _convert_history(self, history: List[Dict[str, str]]) -> List[Any]:
        """Converts local message history schema to Gemini Chat format."""
        formatted_history = []
        for msg in history:
            role = msg.get("role")
            content = msg.get("content")
            
            # Gemini roles: 'user' or 'model'
            gemini_role = "user" if role == "user" else "model"
            
            formatted_history.append({
                "role": gemini_role,
                "parts": [content]
            })
        return formatted_history
