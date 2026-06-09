from typing import Callable, Optional
from core.voice.speech_to_text import stt_engine
from core.voice.text_to_speech import tts_worker
from core.voice.wake_word import WakeWordDetector
from utils.logger import get_logger

logger = get_logger("voice_manager")

class VoiceManager:
    def __init__(self):
        self._wake_detector: Optional[WakeWordDetector] = None
        self._state_callback: Optional[Callable[[str], None]] = None
        self.state = "idle" # "idle", "listening", "processing", "speaking"

    def set_state_callback(self, callback: Callable[[str], None]):
        """Sets a callback to update UI widgets when voice state changes."""
        self._state_callback = callback

    def update_state(self, new_state: str):
        self.state = new_state
        logger.info(f"Voice state updated: {new_state}")
        if self._state_callback:
            try:
                self._state_callback(new_state)
            except Exception as e:
                logger.error(f"Failed to execute voice state callback: {e}")

    def speak(self, text: str, wait: bool = False, timeout: Optional[float] = None):
        """Synthesizes speech and sets voice state to speaking."""
        self.update_state("speaking")
        tts_worker.speak(text)
        if wait:
            tts_worker.wait_until_done(timeout=timeout)
            self.update_state("idle")
        # We start a small polling loop or rely on pyttsx3 completion, 
        # but for simplicity, we transition back to idle after speaking finishes.
        # Inside the QThread/worker, we can toggle status, but here we push text.

    def stop_speaking(self):
        """Interrupts speech synthesis."""
        tts_worker.stop_speaking()
        self.update_state("idle")

    def listen(self, timeout: int = 5, phrase_time_limit: int = 8) -> Optional[str]:
        """Toggles state to listening and listens for user speech."""
        self.update_state("listening")
        try:
            text = stt_engine.transcribe_audio(timeout, phrase_time_limit)
            if text:
                self.update_state("processing")
            else:
                self.update_state("idle")
            return text
        except Exception as e:
            logger.error(f"Error during listening operation: {e}")
            self.update_state("idle")
            return None

    def start_wake_word_detection(self, wake_word: str, callback: Callable[[], None]):
        """Starts background thread to detect wake word."""
        self.stop_wake_word_detection()
        
        # Wrapped callback to update voice state when wake word fires
        def on_wake():
            logger.info("Wake word callback fired.")
            self.stop_wake_word_detection()
            self.update_state("listening")
            callback()

        self._wake_detector = WakeWordDetector(wake_word=wake_word, callback=on_wake)
        self._wake_detector.start_listening()

    def stop_wake_word_detection(self):
        """Halts the background wake word thread."""
        if self._wake_detector:
            self._wake_detector.stop_listening()
            self._wake_detector = None

    def update_voice_config(self, rate: int, volume: float, gender: str):
        """Applies TTS properties to the speaking worker."""
        tts_worker.set_parameters(rate, volume, gender)

# Global Instance
voice_manager = VoiceManager()
