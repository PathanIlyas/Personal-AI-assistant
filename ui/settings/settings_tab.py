from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QComboBox, QCheckBox, QSpinBox, QPushButton, QFrame, QDoubleSpinBox
)
from PyQt6.QtCore import Qt
from database.session import get_db_session
from database.models.user import UserSettings
from services.voice_service import voice_service
from utils.logger import get_logger

logger = get_logger("ui_settings")

class SettingsTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.load_settings()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # Header
        title = QLabel("Application Settings")
        title.setObjectName("title_lbl")
        subtitle = QLabel("Manage AI credentials, user settings, and voice configurations")
        subtitle.setObjectName("subtitle_lbl")
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Settings Card Frame
        card = QFrame()
        card.setObjectName("glass_card")
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(12)
        card_layout.setContentsMargins(20, 20, 20, 20)

        # --- AI PROVIDERS ---
        lbl_ai = QLabel("AI Configuration")
        lbl_ai.setStyleSheet("font-size: 14px; font-weight: bold; color: #00F0FF; margin-top: 5px;")
        card_layout.addWidget(lbl_ai)

        # Provider Selector
        row_provider = QHBoxLayout()
        row_provider.addWidget(QLabel("Active AI Provider:"))
        self.cmb_provider = QComboBox()
        self.cmb_provider.addItems(["Gemini", "OpenAI", "Ollama"])
        self.cmb_provider.currentTextChanged.connect(self.toggle_provider_fields)
        row_provider.addWidget(self.cmb_provider)
        card_layout.addLayout(row_provider)

        # Gemini Key
        self.row_gemini = QHBoxLayout()
        self.row_gemini.addWidget(QLabel("Gemini API Key:"))
        self.txt_gemini_key = QLineEdit()
        self.txt_gemini_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.txt_gemini_key.setPlaceholderText("AIzaSy...")
        self.row_gemini.addWidget(self.txt_gemini_key)
        card_layout.addLayout(self.row_gemini)

        # OpenAI Key
        self.row_openai = QHBoxLayout()
        self.row_openai.addWidget(QLabel("OpenAI API Key:"))
        self.txt_openai_key = QLineEdit()
        self.txt_openai_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.txt_openai_key.setPlaceholderText("sk-proj-...")
        self.row_openai.addWidget(self.txt_openai_key)
        card_layout.addLayout(self.row_openai)

        # Ollama URL
        self.row_ollama = QHBoxLayout()
        self.row_ollama.addWidget(QLabel("Ollama Server URL:"))
        self.txt_ollama_url = QLineEdit()
        self.txt_ollama_url.setPlaceholderText("http://localhost:11434")
        self.row_ollama.addWidget(self.txt_ollama_url)
        card_layout.addLayout(self.row_ollama)

        # --- VOICE ASSISTANT ---
        lbl_voice = QLabel("Voice Assistant Configuration")
        lbl_voice.setStyleSheet("font-size: 14px; font-weight: bold; color: #00F0FF; margin-top: 15px;")
        card_layout.addWidget(lbl_voice)

        # Enabled checkboxes
        row_checks = QHBoxLayout()
        self.chk_voice = QCheckBox("Enable Voice Synthesis (TTS)")
        self.chk_wake = QCheckBox("Enable Wake Word ('Hey MJ')")
        row_checks.addWidget(self.chk_voice)
        row_checks.addWidget(self.chk_wake)
        card_layout.addLayout(row_checks)

        # Voice Customizations (Gender, Rate, Volume)
        row_voice_props = QHBoxLayout()
        
        row_voice_props.addWidget(QLabel("Voice Gender:"))
        self.cmb_gender = QComboBox()
        self.cmb_gender.addItems(["Female", "Male"])
        row_voice_props.addWidget(self.cmb_gender)

        row_voice_props.addWidget(QLabel("Speaking Rate:"))
        self.spin_rate = QSpinBox()
        self.spin_rate.setRange(100, 300)
        self.spin_rate.setValue(180)
        row_voice_props.addWidget(self.spin_rate)

        row_voice_props.addWidget(QLabel("Volume:"))
        self.spin_volume = QDoubleSpinBox()
        self.spin_volume.setRange(0.1, 1.0)
        self.spin_volume.setSingleStep(0.1)
        self.spin_volume.setValue(1.0)
        row_voice_props.addWidget(self.spin_volume)
        
        card_layout.addLayout(row_voice_props)

        # Save Action
        save_layout = QHBoxLayout()
        save_layout.addStretch()
        
        btn_save = QPushButton("Save Config")
        btn_save.setObjectName("primary_btn")
        btn_save.setMinimumWidth(120)
        btn_save.clicked.connect(self.save_settings)
        
        save_layout.addWidget(btn_save)
        card_layout.addLayout(save_layout)

        main_layout.addWidget(card)
        main_layout.addStretch()

    def toggle_provider_fields(self, provider: str):
        """Shows/Hides API key fields based on the selected LLM provider."""
        p_lower = provider.lower()
        
        # Helper to toggle layout widgets
        def set_layout_visible(layout: QHBoxLayout, visible: bool):
            for i in range(layout.count()):
                widget = layout.itemAt(i).widget()
                if widget:
                    widget.setVisible(visible)

        set_layout_visible(self.row_gemini, p_lower == "gemini")
        set_layout_visible(self.row_openai, p_lower == "openai")
        set_layout_visible(self.row_ollama, p_lower == "ollama")

    def load_settings(self):
        """Fetches Settings record for User 1 and loads them into controls."""
        try:
            with get_db_session() as db:
                settings = db.query(UserSettings).filter(UserSettings.user_id == 1).first()
                if not settings:
                    settings = UserSettings(user_id=1)
                    db.add(settings)
                    db.commit()
                    db.refresh(settings)

                # Set values on form fields
                idx = self.cmb_provider.findText(settings.ai_provider.capitalize())
                if idx != -1:
                    self.cmb_provider.setCurrentIndex(idx)
                    
                self.txt_gemini_key.setText(settings.gemini_api_key or "")
                self.txt_openai_key.setText(settings.openai_api_key or "")
                self.txt_ollama_url.setText(settings.ollama_api_url or "http://localhost:11434")
                
                self.chk_voice.setChecked(settings.voice_enabled)
                self.chk_wake.setChecked(settings.wake_word_enabled)
                
                g_idx = self.cmb_gender.findText(settings.voice_gender.capitalize())
                if g_idx != -1:
                    self.cmb_gender.setCurrentIndex(g_idx)
                    
                self.spin_rate.setValue(settings.voice_rate or 180)
                self.spin_volume.setValue(settings.voice_volume or 1.0)
                
                self.toggle_provider_fields(self.cmb_provider.currentText())
                logger.info("Settings loaded into UI fields successfully.")
        except Exception as e:
            logger.exception("Failed to load settings in settings tab.")

    def save_settings(self):
        """Collects field details and persists them to SQLite."""
        try:
            voice_enabled = self.chk_voice.isChecked()
            wake_word_enabled = self.chk_wake.isChecked()

            with get_db_session() as db:
                settings = db.query(UserSettings).filter(UserSettings.user_id == 1).first()
                if not settings:
                    settings = UserSettings(user_id=1)
                    db.add(settings)

                # Assign field values
                settings.ai_provider = self.cmb_provider.currentText().lower()
                settings.gemini_api_key = self.txt_gemini_key.text().strip()
                settings.openai_api_key = self.txt_openai_key.text().strip()
                settings.ollama_api_url = self.txt_ollama_url.text().strip()
                
                settings.voice_enabled = voice_enabled
                settings.wake_word_enabled = wake_word_enabled
                
                settings.voice_gender = self.cmb_gender.currentText().lower()
                settings.voice_rate = self.spin_rate.value()
                settings.voice_volume = self.spin_volume.value()

            logger.info("Configuration settings successfully saved to database.")

            # Trigger service reload to hot-apply voice options
            voice_service.reload_settings()
            
            # Restart or stop voice triggers depending on state
            if wake_word_enabled and voice_enabled:
                voice_service.start_voice_assistant()
            else:
                voice_service.stop_voice_assistant()

        except Exception as e:
            logger.exception("Error saving configuration settings.")
