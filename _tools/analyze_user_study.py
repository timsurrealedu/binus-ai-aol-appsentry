"""Summarize collected AppSentry Indonesian user-study responses.

Usage:
    .venv/bin/python _tools/analyze_user_study.py
"""

from __future__ import annotations

import csv
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "docs" / "user_study_responses.csv"
OUT_PATH = ROOT / "stages" / "06_evaluation-study" / "output" / "user_study_summary.json"


def main() -> int:
    if not CSV_PATH.exists():
        print(f"Missing CSV: {CSV_PATH}")
        return 1

    with CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    if not rows:
        print("[MENUNGGU DATA NYATA] docs/user_study_responses.csv has 0 participant rows.")
        return 0

    u_raw = [float(r["understandability_raw"]) for r in rows]
    u_app = [float(r["understandability_appsentry"]) for r in rows]
    a_raw = [float(r["actionability_raw"]) for r in rows]
    a_app = [float(r["actionability_appsentry"]) for r in rows]
    conf = [float(r["confidence_1_5"]) for r in rows]
    pref_appsentry = sum(1 for r in rows if r["preferred_format"].strip().lower() == "appsentry")

    summary = {
        "n_participants": len(rows),
        "understandability_raw_mean": round(statistics.mean(u_raw), 2),
        "understandability_appsentry_mean": round(statistics.mean(u_app), 2),
        "understandability_delta": round(statistics.mean(u_app) - statistics.mean(u_raw), 2),
        "actionability_raw_mean": round(statistics.mean(a_raw), 2),
        "actionability_appsentry_mean": round(statistics.mean(a_app), 2),
        "actionability_delta": round(statistics.mean(a_app) - statistics.mean(a_raw), 2),
        "confidence_mean": round(statistics.mean(conf), 2),
        "appsentry_preference_count": pref_appsentry,
        "appsentry_preference_pct": round((pref_appsentry / len(rows)) * 100, 1),
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
