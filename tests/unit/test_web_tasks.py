from core.automation import web_tasks
from core.automation.desktop_control import _clean_query


def test_chrome_open_and_select_runs_both_steps(monkeypatch):
    calls = []
    monkeypatch.setattr(web_tasks, "open_chrome", lambda: calls.append("open") or (True, "opened"))
    monkeypatch.setattr(
        web_tasks,
        "click_chrome_text",
        lambda text: calls.append(("click", _clean_query(text))) or (True, "selected"),
    )
    monkeypatch.setattr(
        web_tasks,
        "click_chrome_action",
        lambda actions: calls.append(("action", actions[:3])) or (True, "confirmed"),
    )

    result = web_tasks.direct_web_action("MJ Google Chrome open karo aur koi bhi ID select karke login")

    assert "Suggestion" in result
    assert calls == ["open", ("click", ""), ("action", ("continue", "next", "sign in"))]


def test_chrome_selection_handles_speech_recognition_variants(monkeypatch):
    calls = []
    monkeypatch.setattr(web_tasks, "open_chrome", lambda: calls.append("open") or (True, "opened"))
    monkeypatch.setattr(
        web_tasks,
        "click_chrome_text",
        lambda text: calls.append(("click", _clean_query(text))) or (True, "selected"),
    )
    monkeypatch.setattr(
        web_tasks,
        "click_chrome_action",
        lambda actions: calls.append(("action", actions[:3])) or (True, "confirmed"),
    )

    result = web_tasks.direct_web_action("CID select karo")

    assert "Suggestion" in result
    assert calls == [("click", "")]


def test_specific_chrome_profile_keeps_requested_name(monkeypatch):
    calls = []
    monkeypatch.setattr(web_tasks, "open_chrome", lambda: calls.append("open") or (True, "opened"))
    monkeypatch.setattr(
        web_tasks,
        "click_chrome_text",
        lambda text: calls.append(("click", _clean_query(text))) or (True, "selected"),
    )
    monkeypatch.setattr(
        web_tasks,
        "click_chrome_action",
        lambda actions: calls.append(("action", actions[:3])) or (True, "confirmed"),
    )

    result = web_tasks.direct_web_action("usmein Mr Khan wali ID select karo")

    assert "Suggestion" in result
    assert calls == ["open", ("click", "mr khan")]


def test_specific_chrome_profile_with_login_keeps_requested_name(monkeypatch):
    calls = []
    monkeypatch.setattr(web_tasks, "open_chrome", lambda: calls.append("open") or (True, "opened"))
    monkeypatch.setattr(
        web_tasks,
        "click_chrome_text",
        lambda text: calls.append(("click", _clean_query(text))) or (True, "selected"),
    )
    monkeypatch.setattr(
        web_tasks,
        "click_chrome_action",
        lambda actions: calls.append(("action", actions[:3])) or (True, "confirmed"),
    )

    result = web_tasks.direct_web_action("usmein Mr Khan wali ID select karo aur login karo")

    assert "Suggestion" in result
    assert calls == ["open", ("click", "mr khan"), ("action", ("continue", "next", "sign in"))]
