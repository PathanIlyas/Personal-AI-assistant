from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QStackedWidget, QFrame, QLabel
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from ui.dashboard.dashboard_tab import DashboardTab
from ui.chat.chat_tab import ChatTab
from ui.settings.settings_tab import SettingsTab
from ui.widgets.orb import AnimatedOrb
from ui.themes.dark import get_dark_qss
from services.voice_service import voice_service
from services.chat_service import chat_service
from database.session import get_db_session
from database.models.user import UserSettings
from utils.logger import get_logger

logger = get_logger("ui_main_window")

class MainWindow(QMainWindow):
    voice_interaction_sig = pyqtSignal(str, str)

    def __init__(self):
        super().__init__()
        self.voice_interaction_sig.connect(self.on_voice_interaction)
        self.setWindowTitle("MJ - Desktop AI Assistant")
        self.resize(1100, 750)
        
        # Apply dark theme stylesheet globally
        self.setStyleSheet(get_dark_qss())
        
        self.init_ui()
        self.start_background_services()

    def init_ui(self):
        # Central Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar QFrame
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)
        sidebar_layout.setSpacing(10)
        sidebar.setFixedWidth(220)

        # Brand Title
        brand_lbl = QLabel("MJ AI")
        brand_lbl.setStyleSheet("font-size: 20px; font-weight: bold; color: #00F0FF; letter-spacing: 2px; padding: 10px; margin-bottom: 20px;")
        brand_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(brand_lbl)

        # Sidebar Buttons
        self.btn_dashboard = QPushButton("  Dashboard")
        self.btn_dashboard.setObjectName("sidebar_btn")
        self.btn_dashboard.setCheckable(True)
        self.btn_dashboard.setChecked(True)
        self.btn_dashboard.clicked.connect(lambda: self.switch_tab(0))

        self.btn_chat = QPushButton("  AI Assistant")
        self.btn_chat.setObjectName("sidebar_btn")
        self.btn_chat.setCheckable(True)
        self.btn_chat.clicked.connect(lambda: self.switch_tab(1))

        self.btn_settings = QPushButton("  Settings")
        self.btn_settings.setObjectName("sidebar_btn")
        self.btn_settings.setCheckable(True)
        self.btn_settings.clicked.connect(lambda: self.switch_tab(2))

        sidebar_layout.addWidget(self.btn_dashboard)
        sidebar_layout.addWidget(self.btn_chat)
        sidebar_layout.addWidget(self.btn_settings)

        # Sidebar Spacer
        sidebar_layout.addStretch()

        # Place Animated Orb in Sidebar for futuristic aesthetics
        self.orb = AnimatedOrb()
        self.orb.setObjectName("animated_orb")
        sidebar_layout.addWidget(self.orb)
        sidebar_layout.setAlignment(self.orb, Qt.AlignmentFlag.AlignCenter)

        # Status text
        self.lbl_status = QLabel("System Ready")
        self.lbl_status.setStyleSheet("font-size: 11px; color: #8F9CAE; padding: 5px;")
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(self.lbl_status)

        main_layout.addWidget(sidebar)

        # Right Stacked Widget for Page Navigation
        self.stacked_widget = QStackedWidget()
        
        # Tabs
        self.dashboard_tab = DashboardTab()
        self.chat_tab = ChatTab()
        self.settings_tab = SettingsTab()

        self.stacked_widget.addWidget(self.dashboard_tab)
        self.stacked_widget.addWidget(self.chat_tab)
        self.stacked_widget.addWidget(self.settings_tab)

        main_layout.addWidget(self.stacked_widget)

    def switch_tab(self, index: int):
        """Changes the stacked widget page index and syncs sidebar toggle button checks."""
        self.stacked_widget.setCurrentIndex(index)
        
        # Sync checks
        self.btn_dashboard.setChecked(index == 0)
        self.btn_chat.setChecked(index == 1)
        self.btn_settings.setChecked(index == 2)
        
        logger.info(f"UI Tab index switched to: {index}")

    def start_background_services(self):
        """Checks configurations to see if the voice assistant should run on startup."""
        try:
            logger.info("Initializing background assistant configurations...")
            voice_enabled = False
            wake_word_enabled = False
            
            # Read database settings
            with get_db_session() as db:
                settings = db.query(UserSettings).filter(UserSettings.user_id == 1).first()
                if not settings:
                    settings = UserSettings(user_id=1)
                    db.add(settings)
                    db.commit()
                    db.refresh(settings)
                voice_enabled = bool(settings.voice_enabled)
                wake_word_enabled = bool(settings.wake_word_enabled)

            # Start Voice assistant service if enabled
            if voice_enabled and wake_word_enabled:
                self.lbl_status.setText("Wake Word active")
                # Bind ui feedback callback
                voice_service.start_voice_assistant(ui_callback=self.voice_interaction_sig.emit)
                logger.info("Voice assistant wake word triggers successfully activated on startup.")
            else:
                self.lbl_status.setText("Voice assistant disabled")
        except Exception as e:
            logger.exception("Failed to start voice services on launch")

    def on_voice_interaction(self, user_text: str, assistant_text: str):
        """Callback triggered by voice thread to update chat tab logs."""
        logger.info(f"Voice interaction triggered UI update. User: {user_text}")
        
        # Switch tab to Chat so the user sees the output!
        self.switch_tab(1)

        if self.chat_tab.active_session_id == -1:
            self.chat_tab.create_new_session()
        
        # Push into active chat log
        # For simplicity, if we have an active chat session, save and load
        if self.chat_tab.active_session_id != -1:
            if assistant_text == "...":
                chat_service.save_message(self.chat_tab.active_session_id, "user", user_text)
            elif assistant_text:
                history = chat_service.get_session_history(self.chat_tab.active_session_id)
                user_already_saved = bool(
                    history
                    and history[-1]["role"] == "user"
                    and history[-1]["content"] == user_text
                )
                if not user_already_saved:
                    chat_service.save_message(self.chat_tab.active_session_id, "user", user_text)
                chat_service.save_message(self.chat_tab.active_session_id, "assistant", assistant_text)
            self.chat_tab.load_session_history(self.chat_tab.active_session_id)

    def closeEvent(self, event):
        """Ensures background listening engines stop on exit."""
        logger.info("Shutting down MJ MainWindow application...")
        voice_service.stop_voice_assistant()
        
        # Stop background fast api server thread
        try:
            from api.server import stop_server
            stop_server()
        except Exception as e:
            logger.warning(f"Error stopping API server: {e}")
            
        event.accept()
