import ctypes
import time
from ctypes import wintypes
from typing import Optional, Tuple
from utils.logger import get_logger

logger = get_logger("desktop_control")

user32 = ctypes.windll.user32

SW_RESTORE = 9
VK_CONTROL = 0x11
VK_RETURN = 0x0D
VK_ESCAPE = 0x1B
VK_F = 0x46
VK_L = 0x4C
KEYEVENTF_KEYUP = 0x0002
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
TREE_SCOPE_SUBTREE = 7
UIA_BUTTON = 50000
UIA_HYPERLINK = 50005
UIA_LIST_ITEM = 50007
UIA_MENU_ITEM = 50011
CLICKABLE_CONTROL_TYPES = {UIA_BUTTON, UIA_HYPERLINK, UIA_LIST_ITEM, UIA_MENU_ITEM}


def focus_window(title_keyword: str) -> bool:
    hwnd = _find_window(title_keyword)
    if not hwnd:
        logger.warning(f"No window found for title keyword: {title_keyword}")
        return False

    user32.ShowWindow(hwnd, SW_RESTORE)
    time.sleep(0.1)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.2)
    return True


def press_enter() -> bool:
    _press_key(VK_RETURN)
    return True


def send_ctrl_l_and_type(text: str) -> bool:
    _hotkey(VK_CONTROL, VK_L)
    time.sleep(0.1)
    _type_text(text)
    _press_key(VK_RETURN)
    return True


def click_chrome_text(text: str) -> Tuple[bool, str]:
    if not focus_window("chrome"):
        return False, "Chrome window focus nahi hua."

    query = _clean_query(text)
    if not query:
        if _click_first_chrome_choice():
            return True, "Chrome me pehli visible ID/profile select karne ki koshish ki."

        _press_key(0x09)  # Tab
        time.sleep(0.1)
        press_enter()
        return True, "Chrome me default/highlighted item select karne ki koshish ki."

    found = _click_uia_text(query)
    if found:
        return True, f"'{query}' select karne ki koshish ki."

    # Fallback: browser find, then Enter. This is imperfect but helps on account/profile pages.
    _hotkey(VK_CONTROL, VK_F)
    time.sleep(0.1)
    _type_text(query)
    time.sleep(0.2)
    _press_key(VK_ESCAPE)
    time.sleep(0.1)
    _press_key(VK_RETURN)
    return True, f"'{query}' find karke select karne ki koshish ki."


def click_chrome_action(action_names: tuple[str, ...]) -> Tuple[bool, str]:
    if not focus_window("chrome"):
        return False, "Chrome window focus nahi hua."

    if _click_uia_any_text(action_names):
        readable = "/".join(action_names[:3])
        return True, f"Chrome me {readable} button click karne ki koshish ki."

    press_enter()
    return True, "Chrome me focused/default action confirm karne ki koshish ki."


def _find_window(title_keyword: str) -> Optional[int]:
    keyword = title_keyword.lower()
    found_hwnd: Optional[int] = None

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def enum_proc(hwnd, _lparam):
        nonlocal found_hwnd
        if not user32.IsWindowVisible(hwnd):
            return True

        length = user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return True

        buffer = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buffer, length + 1)
        title = buffer.value.lower()
        if keyword in title:
            found_hwnd = hwnd
            return False
        return True

    user32.EnumWindows(enum_proc, 0)
    return found_hwnd


def _click_uia_text(query: str) -> bool:
    query_tokens = [token for token in query.lower().split() if token]
    if not query_tokens:
        return False

    comtypes_module = None
    try:
        import comtypes
        from comtypes.client import CreateObject

        comtypes_module = comtypes
        comtypes.CoInitialize()
        uia = CreateObject("UIAutomationClient.CUIAutomation")
        elements = _chrome_uia_elements(uia)
        chrome_rect = _get_foreground_rect()

        for idx in range(min(elements.Length, 3000)):
            element = elements.GetElement(idx)
            name = (element.CurrentName or "").strip()
            if not name:
                continue

            rect = element.CurrentBoundingRectangle
            if not _is_usable_content_rect(rect, chrome_rect):
                continue

            lower_name = name.lower()
            if all(token in lower_name for token in query_tokens):
                if _click_rect_center(rect):
                    logger.info(f"Clicked UI element: {name}")
                    return True
    except Exception as e:
        logger.warning(f"UIA text click failed: {e}")
    finally:
        _co_uninitialize(comtypes_module)

    return False


def _click_uia_any_text(queries: tuple[str, ...]) -> bool:
    query_tokens = [
        [token for token in query.lower().split() if token]
        for query in queries
        if query.strip()
    ]
    if not query_tokens:
        return False

    comtypes_module = None
    try:
        import comtypes
        from comtypes.client import CreateObject

        comtypes_module = comtypes
        comtypes.CoInitialize()
        uia = CreateObject("UIAutomationClient.CUIAutomation")
        elements = _chrome_uia_elements(uia)
        chrome_rect = _get_foreground_rect()

        for idx in range(min(elements.Length, 3000)):
            element = elements.GetElement(idx)
            name = (element.CurrentName or "").strip()
            if not name:
                continue

            rect = element.CurrentBoundingRectangle
            if not _is_usable_content_rect(rect, chrome_rect):
                continue

            try:
                control_type = int(element.CurrentControlType)
            except Exception:
                control_type = 0
            if control_type not in CLICKABLE_CONTROL_TYPES:
                continue

            lower_name = name.lower()
            if any(all(token in lower_name for token in tokens) for tokens in query_tokens):
                if _click_rect_center(rect):
                    logger.info(f"Clicked Chrome action element: {name}")
                    return True
    except Exception as e:
        logger.warning(f"UIA action click failed: {e}")
    finally:
        _co_uninitialize(comtypes_module)

    return False


def _click_first_chrome_choice() -> bool:
    comtypes_module = None
    try:
        import comtypes
        from comtypes.client import CreateObject

        comtypes_module = comtypes
        comtypes.CoInitialize()
        uia = CreateObject("UIAutomationClient.CUIAutomation")
        elements = _chrome_uia_elements(uia)
        chrome_rect = _get_foreground_rect()
        candidates = []

        for idx in range(min(elements.Length, 3000)):
            element = elements.GetElement(idx)
            name = (element.CurrentName or "").strip()
            rect = element.CurrentBoundingRectangle
            if not name or not _is_usable_content_rect(rect, chrome_rect):
                continue

            try:
                control_type = int(element.CurrentControlType)
            except Exception:
                control_type = 0

            score = _choice_score(name, control_type)
            if score is None:
                continue

            candidates.append((score, rect.top, rect.left, rect, name))

        candidates.sort(key=lambda item: (-item[0], item[1], item[2]))
        if candidates and _click_rect_center(candidates[0][3]):
            logger.info(f"Clicked first Chrome choice: {candidates[0][4]}")
            return True
    except Exception as e:
        logger.warning(f"UIA first choice click failed: {e}")
    finally:
        _co_uninitialize(comtypes_module)

    return False


def _chrome_uia_elements(uia):
    hwnd = user32.GetForegroundWindow()
    if hwnd:
        element = uia.ElementFromHandle(hwnd)
    else:
        element = uia.GetRootElement()
    return element.FindAll(TREE_SCOPE_SUBTREE, uia.CreateTrueCondition())


def _get_foreground_rect():
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return None

    rect = wintypes.RECT()
    if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        return None
    return rect


def _is_usable_content_rect(rect, chrome_rect) -> bool:
    width = rect.right - rect.left
    height = rect.bottom - rect.top
    if width < 10 or height < 10:
        return False

    if rect.left <= 0 or rect.top <= 0:
        return False

    if not chrome_rect:
        return True

    if rect.left < chrome_rect.left - 5 or rect.right > chrome_rect.right + 5:
        return False
    if rect.top < chrome_rect.top + 80 or rect.bottom > chrome_rect.bottom + 5:
        return False
    return True


def _choice_score(name: str, control_type: int) -> Optional[int]:
    lower_name = name.lower().strip()
    blocked_words = (
        "address and search",
        "back",
        "bookmarks",
        "close",
        "customize and control",
        "downloads",
        "extensions",
        "forward",
        "history",
        "maximize",
        "minimize",
        "new tab",
        "reload",
        "search tabs",
        "side panel",
    )
    if any(word in lower_name for word in blocked_words):
        return None

    score = 0
    if control_type in CLICKABLE_CONTROL_TYPES:
        score += 4
    if "@" in lower_name:
        score += 6
    if any(word in lower_name for word in ("profile", "account", "email", "gmail", "person", "signed", "sign in", "continue")):
        score += 5
    if lower_name in {"add", "browse as guest", "guest", "manage profiles"}:
        score -= 6

    if score <= 0 and control_type not in CLICKABLE_CONTROL_TYPES:
        return None
    return score


def _click_rect_center(rect) -> bool:
    x = int((rect.left + rect.right) / 2)
    y = int((rect.top + rect.bottom) / 2)
    if x <= 0 or y <= 0:
        return False

    user32.SetCursorPos(x, y)
    user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
    user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
    return True


def _co_uninitialize(comtypes_module):
    if not comtypes_module:
        return

    try:
        comtypes_module.CoUninitialize()
    except Exception:
        pass


def _clean_query(text: str) -> str:
    text = text.lower()
    replacements = (
        "google chrome open karo",
        "google chrome open kar do",
        "google chrome kholo",
        "google chrome khol do",
        "google chrome khol",
        "chrome open karo",
        "chrome open kar do",
        "chrome kholo",
        "chrome khol do",
        "chrome khol",
        "open google chrome",
        "open chrome",
        "google chrome mein",
        "google chrome me",
        "chrome mein",
        "chrome me",
        "aur usmein",
        "aur usme",
        "aur",
        "usmein",
        "usme",
        "cid select karo",
        "cid select",
        "c id select karo",
        "c id select",
        "i d select karo",
        "i d select",
        "email id",
        "wali id",
        "wala id",
        "wali email",
        "wala email",
        "id select karo",
        "id select",
        "email select karo",
        "email select",
        "gmail select karo",
        "gmail select",
        "profile select karo",
        "profile select",
        "account select karo",
        "account select",
        "select karo",
        "select",
        "chuno",
        "continue karo",
        "next karo",
        "sign in karo",
        "login karo",
        "karke login",
        "kar ke login",
        "karke",
        "kar ke",
        "kar do",
        "login",
        "karo",
        "koi bhi",
        "koi",
        "any id",
        "any profile",
        "any account",
        "any",
    )
    for item in replacements:
        text = text.replace(item, " ")

    cleaned = " ".join(text.split()).strip()
    if cleaned in {"c", "id", "profile", "account", "email", "gmail", "ek", "first"}:
        return ""
    return cleaned


def _press_key(vk_code: int):
    user32.keybd_event(vk_code, 0, 0, 0)
    user32.keybd_event(vk_code, 0, KEYEVENTF_KEYUP, 0)


def _hotkey(modifier: int, key: int):
    user32.keybd_event(modifier, 0, 0, 0)
    user32.keybd_event(key, 0, 0, 0)
    user32.keybd_event(key, 0, KEYEVENTF_KEYUP, 0)
    user32.keybd_event(modifier, 0, KEYEVENTF_KEYUP, 0)


def _type_text(text: str):
    # Clipboard paste handles spaces, Hindi transliteration, and punctuation better than key-by-key typing.
    try:
        from PyQt6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        if clipboard:
            clipboard.setText(text)
            user32.keybd_event(VK_CONTROL, 0, 0, 0)
            user32.keybd_event(0x56, 0, 0, 0)
            user32.keybd_event(0x56, 0, KEYEVENTF_KEYUP, 0)
            user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)
            return
    except Exception as e:
        logger.warning(f"Clipboard typing failed: {e}")

    for char in text:
        user32.VkKeyScanW(ord(char))
