import threading
from typing import Optional, Callable
from core.voice.voice_manager import voice_manager
from core.agent.executor import agent_executor
from database.session import get_db_session
from database.models.user import UserSettings
from config.settings import settings as env_settings
from utils.logger import get_logger

logger = get_logger("voice_service")

VOICE_SYSTEM_PROMPT = """You are MJ, the user's voice assistant.
Keep spoken replies short, natural, and easy to say aloud.
Reply in the same language style as the user:
- If the user speaks English, reply in English.
- If the user speaks Hindi or Hinglish, reply in natural Hindi/Hinglish using Roman Hindi where it sounds better for text-to-speech.
- If the user mixes Hindi and English, reply in the same mixed Hinglish style.
If the user's request is ambiguous, risky, or missing details, give one short suggestion about what is correct or what detail is needed.
When work is done, do not add a separate completion phrase yourself; the app will speak it after your reply.
"""

STOP_PHRASES = {
    "bas",
    "bus",
    "stop",
    "exit",
    "quit",
    "no",
    "nope",
    "nahi",
    "nahin",
    "bas boss",
    "bus boss",
    "nahi boss",
    "nahin boss",
    "stop boss",
    "nothing",
    "kuch nahi",
    "aur kuch nahi",
    "that's all",
}

class VoiceService:
    def __init__(self):
        self._running = False
        self._ui_callback: Optional[Callable[[str, str], None]] = None # callback(user_text, assistant_text)
        self.wake_word = env_settings.WAKE_WORD or "hey mj"

    @property
    def is_running(self) -> bool:
        return self._running
        
    def start_voice_assistant(self, ui_callback: Optional[Callable[[str, str], None]] = None):
        """Initializes voice triggers, loads settings, and runs the wake word listener."""
        if ui_callback is not None:
            self._ui_callback = ui_callback

        if self._running:
            logger.warning("Voice assistant already active.")
            return

        self._running = True

        # Load voice settings from db
        self.reload_settings()

        # Start wake word thread
        voice_manager.start_wake_word_detection(self.wake_word, self._on_wake_word_detected)
        logger.info("Voice Assistant Service started successfully.")

    def stop_voice_assistant(self):
        """Halts the voice triggers and synthesis."""
        self._running = False
        voice_manager.stop_wake_word_detection()
        voice_manager.stop_speaking()
        logger.info("Voice Assistant Service stopped.")

    def pause_wake_word_detection(self):
        """Temporarily pauses wake listening while another mic capture is active."""
        voice_manager.stop_wake_word_detection()

    def resume_wake_word_detection(self):
        """Restarts wake listening if the voice assistant service is enabled."""
        if self._running:
            voice_manager.start_wake_word_detection(self.wake_word, self._on_wake_word_detected)

    def reload_settings(self):
        """Queries the database to fetch voice config rate, volume, gender, and wake word."""
        try:
            with get_db_session() as db:
                # Get settings for user ID 1 (default user profile)
                settings = db.query(UserSettings).filter(UserSettings.user_id == 1).first()
                if settings:
                    self.wake_word = getattr(settings, "wake_word", None) or env_settings.WAKE_WORD or "hey mj"
                    voice_manager.update_voice_config(
                        rate=settings.voice_rate,
                        volume=settings.voice_volume,
                        gender=settings.voice_gender
                    )
                    logger.info(f"Voice configurations reloaded. Wake word: '{self.wake_word}'.")
        except Exception as e:
            logger.error(f"Failed to load user settings for voice: {e}")

    def _on_wake_word_detected(self, initial_query: Optional[str] = None):
        """Executed in background when user triggers the MJ wake word."""
        if not self._running:
            return
            
        logger.info("Wake word triggered. Handling activation sequence...")

        try:
            # Acknowledge trigger before opening the mic for the user's command.
            voice_manager.speak("Yes boss, boliye.", wait=True, timeout=5)
            pending_query = initial_query
            missed_inputs = 0

            while self._running:
                if pending_query:
                    user_query = pending_query
                    pending_query = None
                    logger.info(f"Using command captured with wake word: '{user_query}'")
                else:
                    # Record user query
                    user_query = voice_manager.listen(timeout=8, phrase_time_limit=12)

                if not user_query:
                    missed_inputs += 1
                    logger.info("No speech detected after activation.")
                    if missed_inputs >= 3:
                        voice_manager.speak("Theek hai boss, main standby me hoon.", wait=True, timeout=8)
                        return

                    voice_manager.speak("Main sun raha hoon boss, dobara boliye.", wait=True, timeout=10)
                    continue

                missed_inputs = 0

                if self._is_stop_phrase(user_query):
                    logger.info("Voice session stop phrase received.")
                    voice_manager.speak("Theek hai boss, main standby me hoon.", wait=True, timeout=8)
                    return

                if self._is_wake_phrase(user_query):
                    voice_manager.speak("Yes boss, boliye.", wait=True, timeout=5)
                    continue

                response_text = self._process_voice_command(user_query)
                if response_text:
                    voice_manager.speak(response_text, wait=True, timeout=90)

                if self._command_failed(response_text):
                    voice_manager.speak("Sorry boss, kaam complete nahi ho paya. Aur kuch, boss?", wait=True, timeout=12)
                else:
                    voice_manager.speak("Kaam finished boss. Aur kuch, boss?", wait=True, timeout=12)
            
        except Exception as e:
            logger.exception("Error processing voice prompt response")
            voice_manager.speak("Sorry boss, mujhe issue aa gaya.", wait=True, timeout=10)
        finally:
            # Resume wake word detection
            if self._running:
                voice_manager.start_wake_word_detection(self.wake_word, self._on_wake_word_detected)

    def _process_voice_command(self, user_query: str) -> str:
        self._notify_ui(user_query, "...")
        voice_manager.update_state("processing")

        provider = "gemini"
        gemini_key, openai_key, ollama_url = "", "", ""

        with get_db_session() as db:
            user_sets = db.query(UserSettings).filter(UserSettings.user_id == 1).first()
            if user_sets:
                provider = user_sets.ai_provider
                gemini_key = user_sets.gemini_api_key
                openai_key = user_sets.openai_api_key
                ollama_url = user_sets.ollama_api_url

        logger.info("Running voice command through agent executor...")
        response_text = "".join(
            agent_executor.run_agent_stream(
                prompt=user_query,
                provider_name=provider,
                gemini_key=gemini_key,
                openai_key=openai_key,
                ollama_url=ollama_url,
                extra_system_prompt=VOICE_SYSTEM_PROMPT,
                include_tool_traces=False
            )
        ).strip()

        self._notify_ui(user_query, response_text)
        return response_text

    def _is_stop_phrase(self, text: str) -> bool:
        normalized = " ".join(text.lower().strip().split())
        return normalized in STOP_PHRASES

    def _is_wake_phrase(self, text: str) -> bool:
        normalized = " ".join(text.lower().strip().split())
        return normalized in {"mj", "m j", "amj", "em jay", "emjay", "hey mj", "hi mj", "ok mj"}

    @staticmethod
    def _command_failed(response_text: str) -> bool:
        normalized = (response_text or "").lower()
        return "error:" in normalized or "[error:" in normalized or "[agent error:" in normalized or "failed:" in normalized

    def _notify_ui(self, user_text: str, assistant_text: str):
        if not self._ui_callback:
            return

        try:
            self._ui_callback(user_text, assistant_text)
        except Exception:
            logger.exception("Voice UI callback failed.")

# Global Instance
voice_service = VoiceService()
