from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QProgressBar, QListWidget, QListWidgetItem
from PyQt6.QtCore import QTimer, Qt
from services.automation_service import automation_service
from utils.logger import get_logger

logger = get_logger("ui_dashboard")

class DashboardTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        
        # Setup polling timer for system stats
        self.stats_timer = QTimer(self)
        self.stats_timer.timeout.connect(self.update_system_stats)
        self.stats_timer.start(2000) # Update every 2 seconds
        
        # Initial stats load
        self.update_system_stats()
        self.load_recent_activities()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # Header Label
        header_frame = QFrame()
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title = QLabel("System Dashboard")
        title.setObjectName("title_lbl")
        subtitle = QLabel("Live resource telemetry and command automation logs")
        subtitle.setObjectName("subtitle_lbl")
        
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        main_layout.addWidget(header_frame)

        # Cards Layout (CPU, RAM, Storage)
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)

        # CPU Card
        self.cpu_card = self.create_metric_card("CPU UTILIZATION", "0.0%")
        self.cpu_bar = QProgressBar()
        self.cpu_bar.setRange(0, 100)
        self.cpu_card.layout().addWidget(self.cpu_bar)
        cards_layout.addWidget(self.cpu_card)

        # RAM Card
        self.ram_card = self.create_metric_card("RAM UTILIZATION", "0 GB / 0 GB")
        self.ram_bar = QProgressBar()
        self.ram_bar.setRange(0, 100)
        self.ram_card.layout().addWidget(self.ram_bar)
        cards_layout.addWidget(self.ram_card)

        # Storage Card
        self.storage_card = self.create_metric_card("DISK STORAGE", "0 GB / 0 GB")
        self.storage_bar = QProgressBar()
        self.storage_bar.setRange(0, 100)
        self.storage_card.layout().addWidget(self.storage_bar)
        cards_layout.addWidget(self.storage_card)

        main_layout.addLayout(cards_layout)

        # Recent Activity Panel
        activity_frame = QFrame()
        activity_frame.setObjectName("glass_card")
        activity_layout = QVBoxLayout(activity_frame)
        activity_layout.setContentsMargins(15, 15, 15, 15)

        activity_title = QLabel("Recent Automation Logs")
        activity_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #FFFFFF; margin-bottom: 5px;")
        
        self.activity_list = QListWidget()
        self.activity_list.setStyleSheet("background: transparent; border: none;")
        self.activity_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        activity_layout.addWidget(activity_title)
        activity_layout.addWidget(self.activity_list)
        main_layout.addWidget(activity_frame)

    def create_metric_card(self, title: str, subtitle: str) -> QFrame:
        """Helper to construct a translucent glass metric card."""
        card = QFrame()
        card.setObjectName("glass_card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(15, 15, 15, 15)
        card_layout.setSpacing(8)

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #8F9CAE; letter-spacing: 1px;")
        
        lbl_val = QLabel(subtitle)
        lbl_val.setStyleSheet("font-size: 16px; font-weight: bold; color: #00F0FF;")
        lbl_val.setObjectName("value_lbl")

        card_layout.addWidget(lbl_title)
        card_layout.addWidget(lbl_val)
        return card

    def update_system_stats(self):
        """Polls metrics from automation service and renders progress values."""
        stats = automation_service.get_system_usage()
        
        # CPU
        cpu_val = stats["cpu"]["percent"]
        self.cpu_bar.setValue(int(cpu_val))
        self.cpu_card.findChild(QLabel, "value_lbl").setText(f"{cpu_val}%")

        # RAM
        ram_val = stats["ram"]["percent"]
        ram_detail = f"{stats['ram']['used']} / {stats['ram']['total']}"
        self.ram_bar.setValue(int(ram_val))
        self.cpu_card.parentWidget() # dummy call
        self.ram_card.findChild(QLabel, "value_lbl").setText(ram_detail)

        # Storage
        storage_val = stats["storage"]["percent"]
        storage_detail = f"{stats['storage']['used']} / {stats['storage']['total']}"
        self.storage_bar.setValue(int(storage_val))
        self.storage_card.findChild(QLabel, "value_lbl").setText(storage_detail)

    def load_recent_activities(self):
        """Queries automation activities from the DB and lists them."""
        self.activity_list.clear()
        activities = automation_service.get_recent_activities(limit=8)
        
        if not activities:
            item = QListWidgetItem("No recent automation runs logged.")
            item.setForeground(Qt.GlobalColor.gray)
            self.activity_list.addItem(item)
            return

        for act in activities:
            # Format display string
            status_symbol = "✓" if act["status"] == "success" else "✗"
            color = "#00F0FF" if act["status"] == "success" else "#FF007F"
            
            log_str = f"[{status_symbol}]  {act['name']} ({act['action_type']}) - {act['details']}"
            if act["error"]:
                log_str += f" | Err: {act['error']}"

            item = QListWidgetItem(log_str)
            item.setToolTip(f"Executed at: {act['created_at']}")
            # Set styled item details or rely on formatting
            self.activity_list.addItem(item)
            
    def showEvent(self, event):
        """Reload activities log when tab gains focus."""
        super().showEvent(event)
        self.load_recent_activities()
