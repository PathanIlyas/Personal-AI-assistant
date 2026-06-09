import inspect
import threading
import time
import re
import audioop
from difflib import SequenceMatcher
import speech_recognition as sr
from typing import Callable, Optional
from core.voice.speech_to_text import stt_engine
from utils.logger import get_logger

logger = get_logger("wake_word")

class WakeWordDetector(threading.Thread):
    def __init__(self, wake_word: str = "hey mj", callback: Optional[Callable[..., None]] = None):
        super().__init__()
        self.daemon = True
        self.wake_word = wake_word.lower().strip()
        self.callback = callback
        self._running = False
        self._microphone = None
        self._stop_listening_fn = None

    def start_listening(self):
        """Starts the background listening loop."""
        if self._running:
            logger.warning("Wake word detector is already running.")
            return
            
        self._running = True
        self.start()
        logger.info("Wake word detector thread started.")

    def stop_listening(self):
        """Stops the background listening loop."""
        self._running = False
        if self._stop_listening_fn:
            try:
                self._stop_listening_fn(wait_for_stop=False)
                logger.info("SpeechRecognition background listener stopped.")
            except Exception as e:
                logger.error(f"Error stopping SpeechRecognition background listener: {e}")

    def run(self):
        """Standard thread run loop utilizing SpeechRecognition's listen_in_background."""
        try:
            r = stt_engine.recognizer
            self._microphone = sr.Microphone()
            
            with self._microphone as source:
                r.adjust_for_ambient_noise(source, duration=0.8)
            
            logger.info(f"Wake word detector active. Listening for '{self.wake_word}'...")
            
            # Start background listener
            self._stop_listening_fn = r.listen_in_background(
                self._microphone, 
                self._on_audio_received, 
                phrase_time_limit=3
            )
            
            # Keep thread alive
            while self._running:
                time.sleep(0.5)
                
        except OSError as e:
            logger.error(f"Microphone unavailable for wake word detection: {e}")
        except Exception as e:
            logger.exception(f"Exception in wake word detector run loop: {e}")
            self._running = False

    def _on_audio_received(self, recognizer: sr.Recognizer, audio: sr.AudioData):
        """Callback executed by SpeechRecognition's background thread when audio is captured."""
        if not self._running:
            return
            
        try:
            logger.debug("Wake word detector captured audio, transcribing...")
            texts = stt_engine.recognize_audio_candidates(audio)
            if not texts:
                if self._should_trigger_short_wake_fallback(audio):
                    logger.info("Short MJ-like wake audio detected without transcription.")
                    self._running = False
                    if self.callback:
                        threading.Thread(target=self._run_callback, args=(None,), daemon=True).start()
                    return
                raise sr.UnknownValueError()
            
            for text in texts:
                logger.debug(f"Wake word background transcription: '{text.lower().strip()}'")
            
            if any(self._is_wake_word_match(text) for text in texts):
                logger.info(f"Wake word '{self.wake_word}' detected!")
                self._running = False
                initial_query = self._extract_command_after_wake_word(texts)
                if self.callback:
                    # Execute callback in a new thread to avoid blocking the audio callback thread
                    threading.Thread(target=self._run_callback, args=(initial_query,), daemon=True).start()
        except sr.UnknownValueError:
            # Silence is golden, normal occurrence when no intelligible words spoken
            logger.debug("Wake word audio was not understood.")
        except sr.RequestError as e:
            logger.warning(f"Google Speech Recognition service unavailable during wake word check: {e}")
        except Exception as e:
            logger.error(f"Error during wake word audio processing: {e}")

    def _is_wake_word_match(self, text: str) -> bool:
        normalized_text = self._normalize_phrase(text)
        normalized_wake_word = self._normalize_phrase(self.wake_word)
        variants = {
            normalized_wake_word,
            "hey mj",
            "hi mj",
            "ok mj",
            "mj",
            "m j",
            "em jay",
            "emjay",
            "hey m j",
            "hey em jay",
            "hi em jay",
            "hey maze",
            "hey maize",
            "hey mase",
            "hey mays",
            "hey may",
            "hey main",
            "hey mahesh",
            "hi maze",
            "hi mahesh",
            "ok maze",
            "maze",
            "mahesh",
            "mays",
            "maize",
            "mase",
            "mej",
        }

        if any(variant and variant in normalized_text for variant in variants):
            return True

        words = normalized_text.split()
        for idx in range(len(words) - 1):
            phrase = f"{words[idx]} {words[idx + 1]}"
            if SequenceMatcher(None, phrase, normalized_wake_word).ratio() >= 0.78:
                return True

        return False

    def _should_trigger_short_wake_fallback(self, audio: sr.AudioData) -> bool:
        normalized_wake_word = self._normalize_phrase(self.wake_word)
        if normalized_wake_word not in {"mj", "hey mj", "m j", "em jay"}:
            return False

        duration = len(audio.frame_data) / (audio.sample_rate * audio.sample_width)
        rms = audioop.rms(audio.frame_data, audio.sample_width)
        logger.debug(f"Wake fallback audio check: duration={duration:.2f}s rms={rms}")
        return 0.25 <= duration <= 1.8 and rms >= 450

    def _run_callback(self, initial_query: Optional[str]):
        if not self.callback:
            return

        try:
            signature = inspect.signature(self.callback)
            if len(signature.parameters) == 0:
                self.callback()
            else:
                self.callback(initial_query)
        except Exception as e:
            logger.error(f"Wake word callback failed: {e}")

    def _extract_command_after_wake_word(self, texts: list[str]) -> Optional[str]:
        wake_terms = sorted(
            {
                self._normalize_phrase(self.wake_word),
                "hey mj",
                "hi mj",
                "ok mj",
                "mj",
                "m j",
                "em jay",
                "emjay",
                "hey m j",
                "hey em jay",
                "hi em jay",
                "hey maze",
                "hi maze",
                "maze",
                "mahesh",
            },
            key=len,
            reverse=True,
        )

        for text in texts:
            normalized = self._normalize_phrase(text)
            for term in wake_terms:
                if normalized == term:
                    return None
                if normalized.startswith(f"{term} "):
                    command = normalized[len(term):].strip()
                    return command or None

        return None

    @staticmethod
    def _normalize_phrase(text: str) -> str:
        text = re.sub(r"[^a-z0-9\s]+", " ", text.lower())
        return re.sub(r"\s+", " ", text).strip()
