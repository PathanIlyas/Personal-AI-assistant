import re
import time
import urllib.parse
import webbrowser
from typing import Optional, Tuple
from core.automation.apps import launch_application
from core.automation.browser import open_website, search_google
from core.automation.desktop_control import click_chrome_action, click_chrome_text, focus_window, send_ctrl_l_and_type
from core.automation.system import write_to_clipboard
from utils.logger import get_logger

logger = get_logger("automation_web_tasks")


def open_chrome() -> Tuple[bool, str]:
    return launch_application("chrome")


def open_youtube() -> Tuple[bool, str]:
    return open_website("https://www.youtube.com")


def search_youtube(query: str) -> Tuple[bool, str]:
    query = query.strip()
    if not query:
        return False, "Please tell me what to search on YouTube."

    encoded_query = urllib.parse.quote_plus(query)
    url = f"https://www.youtube.com/results?search_query={encoded_query}"
    webbrowser.open(url)
    return True, f"Opened YouTube search for: {query}"


def open_whatsapp() -> Tuple[bool, str]:
    webbrowser.open("https://web.whatsapp.com")
    return True, "Opened WhatsApp Web."


def send_whatsapp_message(phone_or_contact: str, message: str) -> Tuple[bool, str]:
    phone_or_contact = phone_or_contact.strip()
    message = message.strip()

    if not message:
        return False, "Please tell me the WhatsApp message text."

    phone = _extract_phone_number(phone_or_contact)
    if not phone:
        write_to_clipboard(message)
        open_whatsapp()
        return (
            False,
            "I opened WhatsApp Web and copied the message. I need a phone number to open a chat directly."
        )

    encoded_message = urllib.parse.quote(message)
    url = f"https://web.whatsapp.com/send?phone={phone}&text={encoded_message}"
    webbrowser.open(url)
    return True, f"Opened WhatsApp chat for {phone} with the message ready."


def direct_web_action(prompt: str) -> Optional[str]:
    normalized = _strip_wake_prefix(" ".join(prompt.lower().strip().split()))

    if _looks_like_inside_browser_selection(normalized):
        success, result = _select_in_chrome(normalized)
        if success:
            return f"{result} Suggestion: agar galat ID select hui ho to exact naam/email bolo."
        return f"{result} Suggestion: exact ID/email/profile name bolo, ya Chrome window saamne rakho."

    if _contains_any(normalized, ("open chrome", "open google chrome", "chrome open", "chrome kholo", "google chrome kholo", "google chrome open karo")):
        return _format_result(open_chrome(), "Chrome ready hai boss. Suggestion: ab exact website, search, ya profile/email bolo.")

    chrome_query = _extract_chrome_search_query(normalized)
    if chrome_query:
        open_chrome()
        if focus_window("chrome"):
            send_ctrl_l_and_type(chrome_query)
            return f"Chrome me '{chrome_query}' search/open kar diya boss. Suggestion: exact naam ya URL doge to result better milega."
        return "Chrome open karne ki koshish ki boss, lekin window focus nahi hui."

    if _contains_any(normalized, ("open youtube", "youtube open", "youtube kholo", "youtube khol", "youtube open karo")):
        return _format_result(open_youtube(), "YouTube open ho gaya boss. Suggestion: video ya topic ka exact naam bolo.")

    youtube_query = _extract_youtube_query(normalized)
    if youtube_query:
        return _format_result(search_youtube(youtube_query), f"YouTube par '{youtube_query}' search kar diya boss. Suggestion: agar result galat ho to video ka exact title bolo.")

    if _contains_any(normalized, ("open whatsapp", "whatsapp open", "whatsapp kholo", "whatsapp khol", "whatsapp open karo")):
        return _format_result(open_whatsapp(), "WhatsApp Web open ho gaya boss. Suggestion: message bhejne ke liye phone number aur message saath me bolo.")

    whatsapp_message = _extract_whatsapp_message(prompt)
    if whatsapp_message:
        recipient, message = whatsapp_message
        success, result = send_whatsapp_message(recipient, message)
        if success:
            return f"{result} WhatsApp Web me send button confirm kar dena boss."
        return f"{result} Suggestion: contact name ki jagah phone number bolo, jaise 'MJ WhatsApp par 919876543210 ko hello bhejo'."

    google_query = _extract_google_query(normalized)
    if google_query:
        return _format_result(search_google(google_query), f"Google par '{google_query}' search kar diya boss. Suggestion: search ko zyada exact karoge to result better aayega.")

    return None


def _format_result(result: Tuple[bool, str], success_message: str) -> str:
    success, detail = result
    if success:
        return success_message
    return f"Kaam complete nahi hua boss. Reason: {detail}"


def _contains_any(text: str, phrases: tuple[str, ...]) -> bool:
    return any(phrase in text for phrase in phrases)


def _extract_phone_number(text: str) -> Optional[str]:
    digits = re.sub(r"\D+", "", text)
    if len(digits) < 10:
        return None
    if len(digits) == 10:
        return f"91{digits}"
    return digits


def _extract_youtube_query(text: str) -> Optional[str]:
    patterns = (
        r"youtube (?:par|pe|me|mein) (.+?) search",
        r"youtube (?:par|pe|me|mein) (.+?) dhundo",
        r"search youtube for (.+)",
        r"youtube search (.+)",
    )
    return _first_match(text, patterns)


def _extract_chrome_search_query(text: str) -> Optional[str]:
    patterns = (
        r"chrome (?:me|mein|par|pe) (.+?) search",
        r"chrome (?:me|mein|par|pe) (.+?) kholo",
        r"chrome (?:me|mein|par|pe) (.+?) open",
        r"google chrome (?:me|mein|par|pe) (.+?) search",
        r"google chrome (?:me|mein|par|pe) (.+?) kholo",
        r"google chrome (?:me|mein|par|pe) (.+?) open",
    )
    return _first_match(text, patterns)


def _extract_google_query(text: str) -> Optional[str]:
    patterns = (
        r"google (?:par|pe|me|mein) (.+?) search",
        r"google (?:par|pe|me|mein) (.+?) dhundo",
        r"search google for (.+)",
        r"google search (.+)",
    )
    return _first_match(text, patterns)


def _extract_whatsapp_message(text: str) -> Optional[tuple[str, str]]:
    normalized = " ".join(text.strip().split())
    patterns = (
        r"whatsapp (?:par|pe)?\s*(.+?) ko (.+?) (?:bhejo|send karo|send kar do|message karo|msg karo)$",
        r"(.+?) ko whatsapp (?:par|pe)?\s*(.+?) (?:bhejo|send karo|send kar do|message karo|msg karo)$",
        r"send whatsapp message to (.+?) (?:saying )?(.+)$",
        r"whatsapp message to (.+?) (?:saying )?(.+)$",
    )

    for pattern in patterns:
        match = re.search(pattern, normalized, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip(), match.group(2).strip()

    return None


def _first_match(text: str, patterns: tuple[str, ...]) -> Optional[str]:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            query = match.group(1).strip()
            return query or None
    return None


def _looks_like_inside_browser_selection(text: str) -> bool:
    selection_words = (
        "id select",
        "i d select",
        "cid select",
        "email select",
        "gmail select",
        "profile select",
        "account select",
        "contact select",
        "select id",
        "select email",
        "select gmail",
        "select profile",
        "select account",
        "id chuno",
        "profile chuno",
        "account chuno",
        "choose profile",
        "choose account",
        "wali id",
        "wala id",
        "wali email",
        "wala email",
        "koi bhi id",
        "koi bhi profile",
        "koi bhi account",
    )
    return _contains_any(text, selection_words)


def _select_in_chrome(text: str) -> tuple[bool, str]:
    if _mentions_chrome_context(text):
        open_chrome()
        time.sleep(1.5)

    success, result = click_chrome_text(text)
    if success and _asks_login_after_selection(text):
        time.sleep(1.0)
        action_success, action_result = click_chrome_action(
            ("continue", "next", "sign in", "log in", "login", "use profile", "continue as")
        )
        if action_success:
            return True, f"{result} {action_result}"
        return True, f"{result} Login/continue button automatic click nahi hua: {action_result}"

    if success:
        return True, result

    if "focus nahi hua" in result.lower():
        open_chrome()
        time.sleep(1.5)
        return click_chrome_text(text)

    return success, result


def _asks_login_after_selection(text: str) -> bool:
    return _contains_any(
        text,
        (
            "login",
            "log in",
            "sign in",
            "signin",
            "continue",
            "next",
            "aage",
            "enter",
        ),
    )


def _asks_to_open_chrome(text: str) -> bool:
    return "chrome" in text and _contains_any(text, ("open", "kholo", "khol"))


def _mentions_chrome_context(text: str) -> bool:
    return (
        "chrome" in text
        or "google chrome" in text
        or "usme" in text
        or "usmein" in text
    )


def _strip_wake_prefix(text: str) -> str:
    wake_prefixes = ("hey mj ", "hi mj ", "ok mj ", "mj ", "m j ", "em jay ", "hey em jay ")
    for prefix in wake_prefixes:
        if text.startswith(prefix):
            return text[len(prefix):].strip()
    return text
