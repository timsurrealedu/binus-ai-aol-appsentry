"""Opt-in local SQLite history store (metadata and hash only, never binary bytes)."""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from appsentry.config import PROJECT_ROOT

DEFAULT_DB_PATH = PROJECT_ROOT / "appsentry_history.sqlite3"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS scan_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    file_name TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    file_size INTEGER NOT NULL,
    pe_format TEXT NOT NULL,
    risk_tier TEXT NOT NULL,
    risk_score REAL NOT NULL,
    model_version TEXT NOT NULL,
    is_demo INTEGER NOT NULL DEFAULT 0
);
"""


def _connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute(SCHEMA_SQL)
    conn.commit()
    return conn


def save_scan(
    *,
    file_name: str,
    sha256: str,
    file_size: int,
    pe_format: str,
    risk_tier: str,
    risk_score: float,
    model_version: str,
    is_demo: bool = False,
    db_path: Path = DEFAULT_DB_PATH,
) -> int:
    """Persist one non-binary scan summary row when the user opts in."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with _connect(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO scan_history (
                created_at, file_name, sha256, file_size, pe_format,
                risk_tier, risk_score, model_version, is_demo
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                now_str,
                file_name,
                sha256,
                int(file_size),
                pe_format,
                risk_tier,
                float(risk_score),
                model_version,
                1 if is_demo else 0,
            ),
        )
        conn.commit()
        return int(cur.lastrowid or 0)


def list_scans(limit: int = 100, db_path: Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    """Return recent opt-in scan records newest-first."""
    if not db_path.is_file():
        return []
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM scan_history ORDER BY id DESC LIMIT ?",
            (int(limit),),
        ).fetchall()
        return [dict(r) for r in rows]


def clear_history(db_path: Path = DEFAULT_DB_PATH) -> None:
    """Delete all stored scan history rows."""
    if not db_path.is_file():
        return
    with _connect(db_path) as conn:
        conn.execute("DELETE FROM scan_history")
        conn.commit()
