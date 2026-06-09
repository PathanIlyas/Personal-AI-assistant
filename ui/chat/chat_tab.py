from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QSplitter,
    QLineEdit, QListWidget, QListWidgetItem, QFrame, QLabel, QScrollArea
)
from PyQt6.QtCore import QThread, pyqtSignal, Qt
import threading
from ui.widgets.markdown_renderer import MarkdownRenderer
from ui.widgets.orb import AnimatedOrb
from services.chat_service import chat_service
from services.voice_service import voice_service
from core.voice.voice_manager import voice_manager
from database.session import get_db_session
from database.models.user import UserSettings
from utils.logger import get_logger

logger = get_logger("ui_chat")

class ChatStreamWorker(QThread):
    """Worker thread to handle AI streaming responses without locking the PyQt6 main thread."""
    new_token_sig = pyqtSignal(str)
    finished_sig = pyqtSignal(str)

    def __init__(self, session_id: int, prompt: str):
        super().__init__()
        self.session_id = session_id
        self.prompt = prompt
        
    def run(self):
        try:
            # Query active credentials from DB
            provider = "gemini"
            gemini_key, openai_key, ollama_url = "", "", ""
            
            with get_db_session() as db:
                settings = db.query(UserSettings).filter(UserSettings.user_id == 1).first()
                if settings:
                    provider = settings.ai_provider
                    gemini_key = settings.gemini_api_key
                    openai_key = settings.openai_api_key
                    ollama_url = settings.ollama_api_url

            logger.info(f"Stream worker started: Provider: {provider} | Session: {self.session_id}")
            
            full_response = ""
            stream = chat_service.stream_response(
                session_id=self.session_id,
                user_message=self.prompt,
                provider_name=provider,
                gemini_key=gemini_key,
                openai_key=openai_key,
                ollama_url=ollama_url
            )
            
            for chunk in stream:
                full_response += chunk
                self.new_token_sig.emit(chunk)
                
            self.finished_sig.emit(full_response)
        except Exception as e:
            logger.exception("Error in ChatStreamWorker thread run")
            self.new_token_sig.emit(f"\n[Worker Error: {str(e)}]")
            self.finished_sig.emit("")

class ChatTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.active_session_id = -1
        self.current_stream_response = ""
        self.speak_response_after_stream = False
        self.stream_worker = None
        self.init_ui()
        self.load_sessions()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # Splitter to allow resizing of left panel
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left Session Drawer Panel
        session_panel = QFrame()
        session_panel.setObjectName("glass_card")
        session_panel.setMaximumWidth(280)
        session_panel.setMinimumWidth(180)
        drawer_layout = QVBoxLayout(session_panel)
        
        lbl_history = QLabel("Conversations")
        lbl_history.setStyleSheet("font-size: 14px; font-weight: bold; color: #FFFFFF; padding: 5px;")
        
        self.session_list = QListWidget()
        self.session_list.itemClicked.connect(self.on_session_selected)
        
        btn_new_chat = QPushButton("New Chat")
        btn_new_chat.setObjectName("primary_btn")
        btn_new_chat.clicked.connect(self.create_new_session)

        btn_delete_chat = QPushButton("Delete Conversation")
        btn_delete_chat.setObjectName("secondary_btn")
        btn_delete_chat.clicked.connect(self.delete_current_session)

        drawer_layout.addWidget(lbl_history)
        drawer_layout.addWidget(btn_new_chat)
        drawer_layout.addWidget(self.session_list)
        drawer_layout.addWidget(btn_delete_chat)
        splitter.addWidget(session_panel)

        # Right Chat Area Panel
        chat_panel = QFrame()
        chat_panel.setObjectName("glass_card")
        chat_layout = QVBoxLayout(chat_panel)
        
        # Header showing current session title
        self.lbl_session_title = QLabel("Select or create a conversation to start")
        self.lbl_session_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #00F0FF; padding: 5px; border-bottom: 1px solid rgba(255, 255, 255, 0.05);")
        chat_layout.addWidget(self.lbl_session_title)

        # Chat Text browser (rendered markdown)
        self.chat_renderer = MarkdownRenderer()
        chat_layout.addWidget(self.chat_renderer)

        # Typing Input Row
        input_container = QFrame()
        input_container.setStyleSheet("background-color: rgba(10, 13, 20, 0.4); border-top: 1px solid rgba(255, 255, 255, 0.05);")
        input_layout = QHBoxLayout(input_container)
        input_layout.setContentsMargins(5, 10, 5, 5)

        self.txt_prompt = QLineEdit()
        self.txt_prompt.setPlaceholderText("Ask MJ something... (e.g. 'How is my system CPU usage?' or 'Create folder projects')")
        self.txt_prompt.returnPressed.connect(self.submit_prompt)

        btn_send = QPushButton("Ask")
        btn_send.setObjectName("primary_btn")
        btn_send.clicked.connect(self.submit_prompt)

        self.btn_mic = QPushButton("🎙")
        self.btn_mic.setFixedSize(36, 36)
        self.btn_mic.setStyleSheet("font-size: 16px; border-radius: 18px; background-color: rgba(255, 255, 255, 0.05); border: 1px solid rgba(255, 255, 255, 0.1); color: #FFFFFF;")
        self.btn_mic.clicked.connect(self.trigger_voice_record)

        input_layout.addWidget(self.txt_prompt)
        input_layout.addWidget(self.btn_mic)
        input_layout.addWidget(btn_send)
        chat_layout.addWidget(input_container)

        splitter.addWidget(chat_panel)
        main_layout.addWidget(splitter)

        # Store a callback reference for voice agent events
        voice_manager.set_state_callback(self.on_voice_state_changed)

    def load_sessions(self):
        """Loads sessions list from DB."""
        self.session_list.clear()
        sessions = chat_service.get_sessions()
        
        for sess in sessions:
            item = QListWidgetItem(sess["title"])
            item.setData(Qt.ItemDataRole.UserRole, sess["id"])
            self.session_list.addItem(item)
            
            # Select first session automatically if none selected
            if self.active_session_id == -1:
                self.active_session_id = sess["id"]
                self.session_list.setCurrentItem(item)
                self.lbl_session_title.setText(sess["title"])
                self.load_session_history(sess["id"])

        if not sessions:
            self.lbl_session_title.setText("Create a new conversation to start")
            self.chat_renderer.set_markdown("# Welcome to MJ\n\nI am your local AI assistant. Type a message below or click **New Chat** to begin.")

    def create_new_session(self):
        """Creates session and sets it active."""
        sess_id = chat_service.create_session("New Conversation")
        if sess_id != -1:
            self.active_session_id = sess_id
            self.load_sessions()
            self.load_session_history(sess_id)

    def delete_current_session(self):
        if self.active_session_id != -1:
            chat_service.delete_session(self.active_session_id)
            self.active_session_id = -1
            self.load_sessions()

    def on_session_selected(self, item: QListWidgetItem):
        sess_id = item.data(Qt.ItemDataRole.UserRole)
        self.active_session_id = sess_id
        self.lbl_session_title.setText(item.text())
        self.load_session_history(sess_id)

    def load_session_history(self, session_id: int):
        """Loads messages from session and displays them in the markdown renderer."""
        history = chat_service.get_session_history(session_id)
        if not history:
            self.chat_renderer.set_markdown("# Conversation Started\nAsk me anything...")
            return

        markdown_doc = ""
        for msg in history:
            role_header = "**You**" if msg["role"] == "user" else "**MJ**"
            markdown_doc += f"### {role_header}\n{msg['content']}\n\n---\n\n"
        self.chat_renderer.set_markdown(markdown_doc)

    def submit_prompt(self):
        prompt = self.txt_prompt.text().strip()
        if not prompt:
            return

        if self.active_session_id == -1:
            self.create_new_session()

        if self.active_session_id == -1:
            return

        # Disable input while processing
        self.txt_prompt.clear()
        self.txt_prompt.setEnabled(False)

        # Setup display before starting thread
        history = chat_service.get_session_history(self.active_session_id)
        markdown_doc = ""
        for msg in history:
            role_header = "**You**" if msg["role"] == "user" else "**MJ**"
            markdown_doc += f"### {role_header}\n{msg['content']}\n\n---\n\n"
        
        # Append User question
        markdown_doc += f"### **You**\n{prompt}\n\n---\n\n"
        markdown_doc += f"### **MJ**\n"
        self.chat_renderer.set_markdown(markdown_doc)
        self.current_stream_response = ""

        # Update orb state in parent or voice triggers
        try:
            self.window().findChild(AnimatedOrb).set_state("processing")
        except Exception:
            pass

        # Run thread
        self.stream_worker = ChatStreamWorker(self.active_session_id, prompt)
        self.stream_worker.new_token_sig.connect(self.on_stream_token)
        self.stream_worker.finished_sig.connect(self.on_stream_finished)
        self.stream_worker.start()

    def on_stream_token(self, token: str):
        self.current_stream_response += token
        
        # Render markdown with the current active token response appended
        history = chat_service.get_session_history(self.active_session_id)
        markdown_doc = ""
        for msg in history:
            role_header = "**You**" if msg["role"] == "user" else "**MJ**"
            markdown_doc += f"### {role_header}\n{msg['content']}\n\n---\n\n"
        
        # Append the ongoing text chunk
        # Note: the message hasn't been saved in DB yet, it is saved in service when stream finishes
        user_prompt = self.stream_worker.prompt
        markdown_doc += f"### **You**\n{user_prompt}\n\n---\n\n"
        markdown_doc += f"### **MJ**\n{self.current_stream_response} ▌"
        self.chat_renderer.set_markdown(markdown_doc)

    def on_stream_finished(self, full_response: str):
        self.txt_prompt.setEnabled(True)
        self.txt_prompt.setFocus()
        should_speak = self.speak_response_after_stream
        self.speak_response_after_stream = False
        
        try:
            self.window().findChild(AnimatedOrb).set_state("idle")
        except Exception:
            pass
            
        # Refresh session names to sync title renames if applicable
        self.load_sessions()
        self.load_session_history(self.active_session_id)

        if should_speak and full_response and self._voice_synthesis_enabled():
            threading.Thread(target=self._speak_response, args=(full_response,), daemon=True).start()

    def trigger_voice_record(self):
        """Starts a background thread to listen to the mic and inserts transcription into prompt line."""
        self.btn_mic.setEnabled(False)
        self.btn_mic.setText("🔴")
        
        try:
            self.window().findChild(AnimatedOrb).set_state("listening")
        except Exception:
            pass

        def record_thread():
            logger.info("Microphone record thread triggered.")
            should_resume_wake = voice_service.is_running
            if should_resume_wake:
                voice_service.pause_wake_word_detection()

            try:
                text = voice_manager.listen(timeout=4, phrase_time_limit=6)
            finally:
                if should_resume_wake:
                    voice_service.resume_wake_word_detection()
            
            # Update GUI safely in main thread (though calling functions directly is generally fine, we update UI elements)
            def update_ui():
                self.btn_mic.setEnabled(True)
                self.btn_mic.setText("🎙")
                try:
                    self.window().findChild(AnimatedOrb).set_state("idle")
                except Exception:
                    pass
                if text:
                    self.txt_prompt.setText(text)
                    self.submit_prompt() # Auto-submit if recorded successfully!
            
            # Standard python scheduling back to main thread or simple execution
            from PyQt6.QtCore import QMetaObject, Q_ARG
            QMetaObject.invokeMethod(self, "on_voice_record_finished", Qt.ConnectionType.QueuedConnection, Q_ARG(str, text or ""))

        threading.Thread(target=record_thread, daemon=True).start()

    # PyQt slots for cross-thread calls
    from PyQt6.QtCore import pyqtSlot
    @pyqtSlot(str)
    def on_voice_record_finished(self, text: str):
        self.btn_mic.setEnabled(True)
        self.btn_mic.setText("🎙")
        try:
            self.window().findChild(AnimatedOrb).set_state("idle")
        except Exception:
            pass
        if text:
            self.speak_response_after_stream = True
            self.txt_prompt.setText(text)
            self.submit_prompt()

    def on_voice_state_changed(self, voice_state: str):
        """Updates main window's Orb indicator based on vocal assistant events."""
        try:
            orb = self.window().findChild(AnimatedOrb)
            if orb:
                orb.set_state(voice_state)
        except Exception as e:
            logger.warning(f"Failed to propagate voice state change to Orb: {e}")

    def _voice_synthesis_enabled(self) -> bool:
        try:
            with get_db_session() as db:
                settings = db.query(UserSettings).filter(UserSettings.user_id == 1).first()
                return bool(settings and settings.voice_enabled)
        except Exception as e:
            logger.warning(f"Failed to read voice synthesis setting: {e}")
            return False

    def _speak_response(self, text: str):
        should_resume_wake = voice_service.is_running
        if should_resume_wake:
            voice_service.pause_wake_word_detection()

        try:
            voice_manager.speak(text, wait=True, timeout=90)
        finally:
            if should_resume_wake:
                voice_service.resume_wake_word_detection()
