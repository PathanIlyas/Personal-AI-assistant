import json
import pyttsx3
import queue
import subprocess
import threading
import time
from typing import Optional
from utils.logger import get_logger

logger = get_logger("text_to_speech")

class TTSWorker(threading.Thread):
    def __init__(self):
        super().__init__()
        self.daemon = True
        self._queue = queue.Queue()
        self._running = True
        self._engine = None
        self._fallback_process = None
        self._speaking = False
        
        # Lock to protect internal parameters during runtime
        self._param_lock = threading.Lock()
        self._rate = 180
        self._volume = 1.0
        self._gender = "female"

    def set_parameters(self, rate: int, volume: float, gender: str):
        with self._param_lock:
            self._rate = rate
            self._volume = volume
            self._gender = gender.lower()

    def speak(self, text: str):
        """Pushes a speech request onto the queue."""
        if text and text.strip():
            self._queue.put(text)

    def wait_until_done(self, timeout: Optional[float] = None) -> bool:
        """Waits until queued speech has finished or a timeout expires."""
        deadline = time.monotonic() + timeout if timeout is not None else None
        while True:
            if self._queue.unfinished_tasks == 0 and not self._speaking:
                return True
            if deadline is not None and time.monotonic() >= deadline:
                return False
            time.sleep(0.05)

    def stop_speaking(self):
        """Interrupts the current speech and clears the queue."""
        logger.info("Stopping speech engine...")
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
                self._queue.task_done()
            except queue.Empty:
                break
        
        if self._engine and self._speaking:
            try:
                self._engine.stop()
            except Exception as e:
                logger.error(f"Error calling engine.stop(): {e}")

        if self._fallback_process and self._speaking:
            try:
                self._fallback_process.terminate()
            except Exception as e:
                logger.error(f"Error stopping Windows speech fallback: {e}")

    def run(self):
        """Initializes the engine and processes queue tasks in a single thread."""
        logger.info("Initializing pyttsx3 engine in worker thread...")
        try:
            # We initialize pyttsx3 inside the thread to avoid COM apartment issues on Windows
            self._engine = pyttsx3.init()
        except Exception as e:
            logger.exception("Failed to initialize pyttsx3 engine. Using Windows speech fallback.")
            self._engine = None

        while self._running:
            try:
                # Wait for speech text
                text = self._queue.get(timeout=0.5)
                self._speaking = True
                
                # Apply current parameters safely
                with self._param_lock:
                    rate = self._rate
                    volume = self._volume
                    gender = self._gender
                
                try:
                    logger.info(f"Speaking: '{text[:40]}...'")
                    if self._engine:
                        self._speak_with_pyttsx3(text, rate, volume, gender)
                    else:
                        self._speak_with_windows_fallback(text, rate, volume, gender)
                except Exception as e:
                    logger.error(f"Error during text-to-speech playback: {e}")
                finally:
                    self._speaking = False
                    self._queue.task_done()
                    
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Exception in TTS thread run loop: {e}")
                time.sleep(0.5)

    def terminate_thread(self):
        self._running = False
        self.stop_speaking()

    def _speak_with_pyttsx3(self, text: str, rate: int, volume: float, gender: str):
        self._engine.setProperty("rate", rate)
        self._engine.setProperty("volume", volume)

        # Try to find a matching voice gender.
        voices = self._engine.getProperty("voices")
        selected_voice = None
        for voice in voices:
            voice_name = voice.name.lower()
            if gender in voice_name or (gender == "female" and "zira" in voice_name) or (gender == "male" and "david" in voice_name):
                selected_voice = voice.id
                break

        if selected_voice:
            self._engine.setProperty("voice", selected_voice)
        elif voices:
            self._engine.setProperty("voice", voices[0].id)

        self._engine.say(text)
        self._engine.runAndWait()

    def _speak_with_windows_fallback(self, text: str, rate: int, volume: float, gender: str):
        voice_hint = "David" if gender == "male" else "Zira"
        payload = {
            "text": text,
            "rate": max(-10, min(10, int((rate - 180) / 20))),
            "volume": max(0, min(100, int(volume * 100))),
            "voice_hint": voice_hint,
        }
        script = r"""
$payload = [Console]::In.ReadToEnd() | ConvertFrom-Json
Add-Type -AssemblyName System.Speech
$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
$speaker.Rate = [int]$payload.rate
$speaker.Volume = [int]$payload.volume
$voice = $speaker.GetInstalledVoices() |
    Where-Object { $_.VoiceInfo.Name -like "*$($payload.voice_hint)*" } |
    Select-Object -First 1
if ($voice) {
    $speaker.SelectVoice($voice.VoiceInfo.Name)
}
$speaker.Speak([string]$payload.text)
$speaker.Dispose()
"""
        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self._fallback_process = subprocess.Popen(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=creation_flags,
        )
        try:
            _, stderr = self._fallback_process.communicate(
                json.dumps(payload),
                timeout=max(15, min(120, len(text) * 0.12 + 10)),
            )
            if self._fallback_process.returncode != 0:
                logger.error(f"Windows speech fallback failed: {stderr.strip()}")
        except subprocess.TimeoutExpired:
            self._fallback_process.kill()
            logger.error("Windows speech fallback timed out.")
        finally:
            self._fallback_process = None

# Global Worker Singleton
tts_worker = TTSWorker()
tts_worker.start()
