import requests
import json
from typing import Generator, List, Dict, Optional
from utils.logger import get_logger

logger = get_logger("ollama_provider")

class OllamaProvider:
    def __init__(self, api_url: str):
        self.api_url = api_url.rstrip("/")
        self.model_name = "llama3" # Default model

    def generate_response(
        self, 
        prompt: str, 
        history: Optional[List[Dict[str, str]]] = None, 
        system_prompt: Optional[str] = None
    ) -> str:
        """Generates a complete response for a given prompt and context using Ollama."""
        try:
            url = f"{self.api_url}/api/chat"
            messages = self._build_messages(prompt, history, system_prompt)
            payload = {
                "model": self.model_name,
                "messages": messages,
                "stream": False
            }

            logger.info(f"Sending request to Ollama: {url} | Model: {self.model_name}")
            response = requests.post(url, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                return data.get("message", {}).get("content", "")
            else:
                return f"Error: Ollama returned status code {response.status_code}. Response: {response.text}"
        except requests.exceptions.ConnectionError:
            logger.error("Failed to connect to local Ollama server.")
            return "Error: Cannot connect to Ollama. Make sure the Ollama desktop app is running and your model is pulled."
        except Exception as e:
            logger.exception("Error during Ollama generation")
            return f"Error: {str(e)}"

    def generate_stream(
        self, 
        prompt: str, 
        history: Optional[List[Dict[str, str]]] = None, 
        system_prompt: Optional[str] = None
    ) -> Generator[str, None, None]:
        """Streams the response for real-time output from Ollama."""
        try:
            url = f"{self.api_url}/api/chat"
            messages = self._build_messages(prompt, history, system_prompt)
            payload = {
                "model": self.model_name,
                "messages": messages,
                "stream": True
            }

            logger.info(f"Streaming request to Ollama: {url} | Model: {self.model_name}")
            response = requests.post(url, json=payload, stream=True, timeout=30)
            
            if response.status_code == 200:
                for line in response.iter_lines():
                    if line:
                        chunk = json.loads(line.decode("utf-8"))
                        content = chunk.get("message", {}).get("content", "")
                        if content:
                            yield content
            else:
                yield f"Error: Ollama returned status code {response.status_code}."
        except requests.exceptions.ConnectionError:
            logger.error("Failed to connect to local Ollama server during streaming.")
            yield "Error: Cannot connect to Ollama. Verify Ollama is running."
        except Exception as e:
            logger.exception("Error during Ollama streaming")
            yield f"\n[Error: {str(e)}]"

    def _build_messages(
        self, 
        prompt: str, 
        history: Optional[List[Dict[str, str]]], 
        system_prompt: Optional[str]
    ) -> List[Dict[str, str]]:
        """Constructs the message payload for the Ollama chat endpoint."""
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
