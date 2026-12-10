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


def test_timmy_touch_v53_ui_hygiene() -> None:
    assets_dir = PROJECT_ROOT / "app" / "assets"
    tokens_path = assets_dir / "timmy-tokens.css"
    ui_js_path = assets_dir / "timmy-ui.js"
    appsentry_css_path = assets_dir / "appsentry.css"

    assert tokens_path.is_file()
    assert ui_js_path.is_file()
    assert appsentry_css_path.is_file()

    styles_txt = (PROJECT_ROOT / "app" / "styles.py").read_text(encoding="utf-8")
    assert "timmy-tokens.css" in styles_txt
    assert "appsentry.css" in styles_txt
    assert "timmy-ui.js" in styles_txt
    assert "Newsreader" in styles_txt and "DM+Sans" in styles_txt
    assert "window.TimmyUI" in styles_txt
    assert "syncAllDocks(false)" not in styles_txt
    assert "moveMainDock(false)" not in styles_txt
    assert "previewTo" in styles_txt

    tokens_txt = tokens_path.read_text(encoding="utf-8")
    appsentry_css_txt = appsentry_css_path.read_text(encoding="utf-8")
    ui_js_txt = ui_js_path.read_text(encoding="utf-8")
    app_txt = (PROJECT_ROOT / "app" / "streamlit_app.py").read_text(encoding="utf-8")
    report_txt = (PROJECT_ROOT / "src" / "appsentry" / "report_gen.py").read_text(encoding="utf-8")

    assert "v5.3.0" in tokens_txt and "v5.3.0" in ui_js_txt

    for required in (
        '[data-testid="stAlert"]',
        "prefers-reduced-motion",
        "prefers-reduced-transparency",
        ".timmy-frosted-glass",
        ".timmy-dock-indicator",
        "--ease-melt",
        "data-dock-upgraded",
        "object-fit: none",
        ".timmy-slider",
        ".switch-list",
    ):
        assert required in (tokens_txt + "\n" + appsentry_css_txt), f"Missing {required} in CSS assets"

    assert "timmy-dialog" in app_txt and "timmy-details" in app_txt
    assert "data-appsentry-sim" in app_txt and "switch-list" in app_txt
    assert "window.TimmyUI" in ui_js_txt

    for name, content in (
        ("app/assets/appsentry.css", appsentry_css_txt),
        ("app/streamlit_app.py", app_txt),
        ("src/appsentry/report_gen.py", report_txt),
    ):
        for forbidden in ("text-transform: uppercase", "timmy-liquid-glass", "Arial", "#171512"):
            assert forbidden not in content, f"Forbidden token {forbidden} in {name}"

    assert "Newsreader" in report_txt and "DM+Sans" in report_txt
    assert "Newsreader" in tokens_txt and "DM Sans" in tokens_txt
    assert "#f8f5ee" not in report_txt
