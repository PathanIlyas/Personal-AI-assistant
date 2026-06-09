import webbrowser
import urllib.parse
from config.settings import settings
from utils.validators import is_valid_url
from utils.logger import get_logger

logger = get_logger("automation_browser")

def open_website(url: str) -> tuple[bool, str]:
    """Opens a website in the default system browser."""
    try:
        clean_url = url.strip()
        # Prepend https if not present
        if not clean_url.startswith(("http://", "https://")):
            clean_url = f"https://{clean_url}"

        # Validate URL
        if not is_valid_url(clean_url):
            return False, f"Invalid URL format: {url}"

        # Check allowed websites list (if restricted in settings)
        allowed_sites = settings.parsed_allowed_websites
        if allowed_sites:
            domain = urllib.parse.urlparse(clean_url).netloc.lower()
            # Check if domain matches any in allowed sites
            matched = any(site in domain for site in allowed_sites)
            if not matched:
                return False, f"Access to domain '{domain}' is restricted by system settings."

        logger.info(f"Opening website: {clean_url}")
        webbrowser.open(clean_url)
        return True, f"Opened web page: {clean_url}"
    except Exception as e:
        logger.exception("Failed to open website")
        return False, str(e)

def search_google(query: str) -> tuple[bool, str]:
    """Performs a Google search using the default browser."""
    try:
        logger.info(f"Performing Google search for: {query}")
        encoded_query = urllib.parse.quote_plus(query)
        search_url = f"https://www.google.com/search?q={encoded_query}"
        webbrowser.open(search_url)
        return True, f"Searched Google for: {query}"
    except Exception as e:
        logger.exception("Failed to execute search query")
        return False, str(e)
