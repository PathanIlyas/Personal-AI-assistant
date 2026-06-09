import speech_recognition as sr
from typing import Optional, Iterable, List
from utils.logger import get_logger

logger = get_logger("speech_to_text")
DEFAULT_RECOGNITION_LANGUAGES = ("en-IN", "hi-IN", "en-US")

class SpeechToText:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        # Adjust recognizer settings for ambient noise and speech detection
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
        
    def transcribe_audio(
        self,
        timeout: int = 5,
        phrase_time_limit: int = 8,
        languages: Iterable[str] = DEFAULT_RECOGNITION_LANGUAGES
    ) -> Optional[str]:
        """Listens to the microphone and transcribes speech using Google Web Speech API.
        
        Returns the transcribed text or None if speech was not understood or failed.
        """
        try:
            logger.info("Accessing microphone...")
            with sr.Microphone() as source:
                logger.info("Adjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.8)
                
                logger.info("Listening for speech...")
                audio = self.recognizer.listen(
                    source, 
                    timeout=timeout, 
                    phrase_time_limit=phrase_time_limit
                )
                
                logger.info("Transcribing audio...")
                text = self.recognize_audio(audio, languages=languages)
                if not text:
                    raise sr.UnknownValueError()
                logger.info(f"Transcription successful: '{text}'")
                return text
                
        except sr.WaitTimeoutError:
            logger.warning("Listening timed out: No speech detected.")
            return None
        except sr.UnknownValueError:
            logger.warning("Google Speech Recognition could not understand audio.")
            return None
        except sr.RequestError as e:
            logger.error(f"Could not request results from Google Speech Recognition service: {e}")
            return None
        except OSError as e:
            logger.error(f"Microphone access error (Is a mic connected/configured?): {e}")
            return None
        except Exception as e:
            logger.exception(f"Unexpected error during speech-to-text conversion: {e}")
            return None

    def recognize_audio(
        self,
        audio: sr.AudioData,
        languages: Iterable[str] = DEFAULT_RECOGNITION_LANGUAGES
    ) -> Optional[str]:
        candidates = self.recognize_audio_candidates(audio, languages=languages)
        return candidates[0] if candidates else None

    def recognize_audio_candidates(
        self,
        audio: sr.AudioData,
        languages: Iterable[str] = DEFAULT_RECOGNITION_LANGUAGES
    ) -> List[str]:
        """Returns unique transcriptions across language hints."""
        results: List[str] = []
        request_error: Optional[sr.RequestError] = None

        for language in languages:
            try:
                text = self.recognizer.recognize_google(audio, language=language)
                normalized = text.strip()
                if normalized and normalized not in results:
                    logger.debug(f"Speech recognition candidate [{language}]: '{normalized}'")
                    results.append(normalized)
            except sr.UnknownValueError:
                logger.debug(f"Speech recognition did not understand audio for language '{language}'.")
            except sr.RequestError as e:
                request_error = e
                logger.error(f"Google Speech Recognition request failed for language '{language}': {e}")

        if request_error and not results:
            raise request_error

        return results

# Global Instance
stt_engine = SpeechToText()
