"""Convert exported Google Forms / Google Sheets CSV into docs/user_study_responses.csv.

Usage:
    .venv/bin/python _tools/import_google_form_csv.py path/to/exported_responses.csv
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "docs" / "user_study_responses.csv"

OUT_HEADERS = [
    "participant_id",
    "role",
    "sme_domain",
    "understandability_raw",
    "understandability_appsentry",
    "actionability_raw",
    "actionability_appsentry",
    "confidence_1_5",
    "preferred_format",
    "notes",
]


def find_col(headers: list[str], key: str, fallback_substr: str) -> str:
    for h in headers:
        if f"[{key}]" in h:
            return h
    for h in headers:
        if fallback_substr.lower() in h.lower():
            return h
    raise KeyError(f"Could not find column for '{key}' ({fallback_substr}) in CSV headers: {headers}")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: .venv/bin/python _tools/import_google_form_csv.py <exported.csv>")
        return 1

    src = Path(argv[1]).expanduser().resolve()
    if not src.exists():
        print(f"File not found: {src}")
        return 1

    with src.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        headers = list(reader.fieldnames or [])
        rows = list(reader)

    col_role = find_col(headers, "role", "Peran")
    col_domain = find_col(headers, "sme_domain", "Bidang Usaha")
    col_ur = find_col(headers, "understandability_raw", "memahami arti laporan teknis mentah")
    col_ua = find_col(headers, "understandability_appsentry", "memahami arti laporan AppSentry")
    col_ar = find_col(headers, "actionability_raw", "tindakan selanjutnya pada laporan teknis mentah")
    col_aa = find_col(headers, "actionability_appsentry", "tindakan selanjutnya pada laporan AppSentry")
    col_conf = find_col(headers, "confidence_1_5", "yakin Anda mengambil keputusan")
    col_pref = find_col(headers, "preferred_format", "lebih Anda pilih")
    col_notes = find_col(headers, "notes", "Saran singkat")

    converted: list[dict[str, str]] = []
    for idx, row in enumerate(rows, start=1):
        pref_raw = (row.get(col_pref) or "").strip().lower()
        pref = "appsentry" if "appsentry" in pref_raw else "raw"
        converted.append({
            "participant_id": f"P{idx:02d}",
            "role": (row.get(col_role) or "").strip(),
            "sme_domain": (row.get(col_domain) or "").strip(),
            "understandability_raw": (row.get(col_ur) or "").strip(),
            "understandability_appsentry": (row.get(col_ua) or "").strip(),
            "actionability_raw": (row.get(col_ar) or "").strip(),
            "actionability_appsentry": (row.get(col_aa) or "").strip(),
            "confidence_1_5": (row.get(col_conf) or "").strip(),
            "preferred_format": pref,
            "notes": (row.get(col_notes) or "").strip().replace("\n", " "),
        })

    with OUT_PATH.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=OUT_HEADERS)
        writer.writeheader()
        writer.writerows(converted)

    print(f"Wrote {len(converted)} responses to {OUT_PATH}")
    print("Next: .venv/bin/python _tools/analyze_user_study.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
