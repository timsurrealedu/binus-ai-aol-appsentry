"""Tests for opt-in local SQLite history storage."""

from __future__ import annotations

from pathlib import Path

from appsentry.history_db import clear_history, list_scans, save_scan


def test_history_save_list_and_clear(tmp_path: Path) -> None:
    db = tmp_path / "test_hist.sqlite3"
    assert list_scans(db_path=db) == []

    row_id = save_scan(
        file_name="app.exe",
        sha256="deadbeef" * 8,
        file_size=2048,
        pe_format="PE32 (Win32)",
        risk_tier="RISIKO RENDAH",
        risk_score=0.12,
        model_version="LightGBM-v1",
        is_demo=True,
        db_path=db,
    )
    assert row_id > 0

    rows = list_scans(db_path=db)
    assert len(rows) == 1
    assert rows[0]["file_name"] == "app.exe"
    assert rows[0]["is_demo"] == 1

    clear_history(db_path=db)
    assert list_scans(db_path=db) == []
