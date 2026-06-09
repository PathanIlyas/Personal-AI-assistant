def get_dark_qss() -> str:
    """Returns the custom glassmorphism dark QSS stylesheet for Maze."""
    return """
    /* Global Styles */
    QWidget {
        color: #E2E8F0;
        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, sans-serif;
        font-size: 13px;
        background: transparent;
    }

    QMainWindow {
        background-color: #080A0F;
    }

    /* Scrollbars */
    QScrollBar:vertical {
        background: rgba(15, 20, 30, 0.3);
        width: 8px;
        margin: 0px;
        border-radius: 4px;
    }
    QScrollBar::handle:vertical {
        background: rgba(0, 240, 255, 0.3);
        min-height: 20px;
        border-radius: 4px;
    }
    QScrollBar::handle:vertical:hover {
        background: rgba(0, 240, 255, 0.6);
    }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
    }

    QScrollBar:horizontal {
        background: rgba(15, 20, 30, 0.3);
        height: 8px;
        margin: 0px;
        border-radius: 4px;
    }
    QScrollBar::handle:horizontal {
        background: rgba(0, 240, 255, 0.3);
        min-width: 20px;
        border-radius: 4px;
    }
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        width: 0px;
    }

    /* Glass Cards */
    QFrame#glass_card {
        background-color: rgba(20, 26, 38, 0.65);
        border: 1px solid rgba(0, 240, 255, 0.15);
        border-radius: 12px;
    }

    QFrame#glass_card:hover {
        border: 1px solid rgba(0, 240, 255, 0.3);
        background-color: rgba(24, 32, 48, 0.75);
    }

    /* Sidebar Navigation */
    QFrame#sidebar {
        background-color: rgba(10, 13, 20, 0.9);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }

    QPushButton#sidebar_btn {
        background-color: transparent;
        border: none;
        border-radius: 8px;
        color: #94A3B8;
        text-align: left;
        padding: 10px 15px;
        font-weight: 500;
    }

    QPushButton#sidebar_btn:hover {
        background-color: rgba(0, 240, 255, 0.08);
        color: #00F0FF;
    }

    QPushButton#sidebar_btn:checked {
        background-color: rgba(0, 240, 255, 0.15);
        color: #00F0FF;
        border-left: 3px solid #00F0FF;
        font-weight: bold;
    }

    /* Inputs */
    QLineEdit, QTextEdit {
        background-color: rgba(13, 17, 24, 0.85);
        border: 1px solid rgba(0, 240, 255, 0.2);
        border-radius: 8px;
        padding: 8px 12px;
        color: #FFFFFF;
        selection-background-color: rgba(0, 240, 255, 0.4);
    }

    QLineEdit:focus, QTextEdit:focus {
        border: 1px solid #00F0FF;
        background-color: rgba(18, 24, 34, 0.95);
    }

    /* Standard Buttons */
    QPushButton#primary_btn {
        background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #00F0FF, stop:1 #FF007F);
        color: #080A0F;
        border: none;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: bold;
    }

    QPushButton#primary_btn:hover {
        background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #33F3FF, stop:1 #FF3399);
    }

    QPushButton#secondary_btn {
        background-color: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        padding: 8px 16px;
        color: #FFFFFF;
    }

    QPushButton#secondary_btn:hover {
        background-color: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(0, 240, 255, 0.3);
    }

    /* Labels */
    QLabel#title_lbl {
        font-size: 20px;
        font-weight: bold;
        color: #FFFFFF;
    }

    QLabel#subtitle_lbl {
        font-size: 13px;
        color: #94A3B8;
    }

    /* ProgressBar */
    QProgressBar {
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 6px;
        text-align: center;
        background-color: rgba(15, 20, 30, 0.5);
        color: #FFFFFF;
        font-weight: bold;
    }

    QProgressBar::chunk {
        background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #00F0FF, stop:1 #0099FF);
        border-radius: 5px;
    }

    /* ComboBox & SpinBox */
    QComboBox, QSpinBox {
        background-color: rgba(13, 17, 24, 0.85);
        border: 1px solid rgba(0, 240, 255, 0.2);
        border-radius: 8px;
        padding: 6px 12px;
        color: #FFFFFF;
    }

    QComboBox::drop-down {
        border: none;
        width: 20px;
    }
    
    QComboBox QAbstractItemView {
        background-color: #121822;
        border: 1px solid rgba(0, 240, 255, 0.2);
        selection-background-color: rgba(0, 240, 255, 0.2);
        selection-color: #00F0FF;
    }

    /* ListWidgets & TableWidgets */
    QListWidget {
        background-color: rgba(13, 17, 24, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 5px;
    }

    QListWidget::item {
        background-color: transparent;
        padding: 10px;
        border-radius: 6px;
        margin-bottom: 4px;
        color: #E2E8F0;
    }

    QListWidget::item:hover {
        background-color: rgba(0, 240, 255, 0.05);
        color: #00F0FF;
    }

    QListWidget::item:selected {
        background-color: rgba(0, 240, 255, 0.12);
        color: #00F0FF;
        border-left: 2px solid #00F0FF;
    }
    """
