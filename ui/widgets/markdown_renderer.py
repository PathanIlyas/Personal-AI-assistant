import markdown
from PyQt6.QtWidgets import QTextBrowser
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtCore import QUrl
from utils.logger import get_logger

logger = get_logger("ui_markdown")

# Pygments dark syntax highlighting styling
SYNTAX_HIGHLIGHT_CSS = """
.codehilite {
    background-color: #0f141c;
    border: 1px solid rgba(0, 240, 255, 0.15);
    border-radius: 6px;
    padding: 10px;
    margin: 8px 0;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 12px;
    color: #cbd5e1;
}
.codehilite pre { margin: 0; }
.codehilite .k { color: #ff79c6; } /* Keyword */
.codehilite .s { color: #f1fa8c; } /* String */
.codehilite .c { color: #6272a4; } /* Comment */
.codehilite .nf { color: #50fa7b; } /* Function name */
.codehilite .nb { color: #8be9fd; } /* Built-in */
.codehilite .mi { color: #bd93f9; } /* Number */
"""

MARKDOWN_STYLESHEET = f"""
<style>
    body {{
        font-family: 'Segoe UI', sans-serif;
        font-size: 13px;
        color: #e2e8f0;
        line-height: 1.5;
        background-color: transparent;
    }}
    a {{
        color: #00f0ff;
        text-decoration: none;
    }}
    a:hover {{
        text-decoration: underline;
    }}
    p {{
        margin: 0 0 10px 0;
    }}
    ul, ol {{
        margin: 0 0 10px 0;
        padding-left: 20px;
    }}
    li {{
        margin-bottom: 4px;
    }}
    code {{
        background-color: rgba(255, 255, 255, 0.08);
        color: #ff007f;
        padding: 2px 4px;
        border-radius: 4px;
        font-family: 'Consolas', monospace;
        font-size: 12px;
    }}
    blockquote {{
        border-left: 3px solid #00f0ff;
        padding-left: 10px;
        margin: 10px 0;
        color: #94a3b8;
        font-style: italic;
    }}
    table {{
        border-collapse: collapse;
        width: 100%;
        margin: 10px 0;
    }}
    th, td {{
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 8px;
        text-align: left;
    }}
    th {{
        background-color: rgba(0, 240, 255, 0.08);
        color: #00f0ff;
    }}
    tr:nth-child(even) {{
        background-color: rgba(255, 255, 255, 0.02);
    }}
    {SYNTAX_HIGHLIGHT_CSS}
</style>
"""

class MarkdownRenderer(QTextBrowser):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setOpenExternalLinks(False)
        self.setOpenLinks(False)
        self.anchorClicked.connect(self.handle_link_click)
        
        # Transparent background for card integration
        self.setStyleSheet("background: transparent; border: none;")
        self.setAcceptRichText(True)

    def handle_link_click(self, url: QUrl):
        """Intercepts link clicks and redirects them to the default web browser."""
        logger.info(f"Opening external link in system browser: {url.toString()}")
        QDesktopServices.openUrl(url)

    def set_markdown(self, text: str):
        """Converts Markdown to styled HTML and renders it."""
        try:
            # Parse markdown with standard extensions
            html_content = markdown.markdown(
                text,
                extensions=['fenced_code', 'codehilite', 'tables', 'nl2br']
            )
            # Assemble HTML
            full_html = f"<html><head>{MARKDOWN_STYLESHEET}</head><body>{html_content}</body></html>"
            self.setHtml(full_html)
        except Exception as e:
            logger.error(f"Markdown rendering failed: {e}")
            self.setPlainText(text)
