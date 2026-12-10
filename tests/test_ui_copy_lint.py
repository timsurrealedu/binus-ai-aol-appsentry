"""Lint UI copy for anti-slop rules, zero external LLM APIs, and Streamlit AppTest smoke run."""

from __future__ import annotations

from streamlit.testing.v1 import AppTest

from appsentry.config import PROJECT_ROOT


def test_ui_and_core_copy_clean_and_no_external_llm() -> None:
    py_files = list((PROJECT_ROOT / "app").glob("*.py")) + list(
        (PROJECT_ROOT / "src" / "appsentry").glob("*.py")
    )
    assert len(py_files) >= 8

    for path in py_files:
        txt = path.read_text(encoding="utf-8")
        assert "\u2014" not in txt, f"Em-dash found in {path.name}"
        assert "\u2013" not in txt, f"En-dash found in {path.name}"
        for forbidden in ("import anthropic", "import openai", "api.deepseek.com", "api.anthropic.com"):
            assert forbidden not in txt, f"External LLM reference {forbidden} in {path.name}"


def test_streamlit_app_renders_all_tabs_without_exception() -> None:
    at = AppTest.from_file(str(PROJECT_ROOT / "app" / "streamlit_app.py"))
    at.run(timeout=15)
    assert not at.exception
    assert len(at.tabs) == 4
    # Trigger Safe Demo Mode button to verify results panel, then toggle Detailed Analysis (TreeSHAP + HTML export)
    at.button[0].click().run(timeout=15)
    assert not at.exception
    at.button[1].click().run(timeout=15)
    assert not at.exception


def test_timmy_touch_v48_ui_hygiene() -> None:
    styles_txt = (PROJECT_ROOT / "app" / "styles.py").read_text(encoding="utf-8")
    for required in (
        "Newsreader",
        "DM Sans",
        '[data-testid="stAlert"]',
        "prefers-reduced-motion",
        "prefers-reduced-transparency",
        ".timmy-frosted-glass",
    ):
        assert required in styles_txt, f"Missing {required} in app/styles.py"
    for forbidden in ("text-transform: uppercase", "timmy-liquid-glass", "Arial", "#171512"):
        assert forbidden not in styles_txt, f"Forbidden token {forbidden} in app/styles.py"

    report_txt = (PROJECT_ROOT / "src" / "appsentry" / "report_gen.py").read_text(encoding="utf-8")
    assert "Newsreader" in report_txt and "DM Sans" in report_txt
    assert "Arial" not in report_txt
    assert "#f8f5ee" not in report_txt
