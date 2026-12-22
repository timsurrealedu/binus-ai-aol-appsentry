"""Summarize collected AppSentry Indonesian user-study responses.

Supports two real-data inputs (never fabricates participant rows):
1. Row-level CSV at docs/user_study_responses.csv (preferred when populated).
2. Archived Google Forms viewanalytics aggregate JSON at
   stages/06_evaluation-study/output/user_study_viewanalytics_raw.json.

Usage:
    .venv/bin/python _tools/analyze_user_study.py
"""

from __future__ import annotations

import csv
import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "docs" / "user_study_responses.csv"
RAW_ANALYTICS_PATH = ROOT / "stages" / "06_evaluation-study" / "output" / "user_study_viewanalytics_raw.json"
OUT_PATH = ROOT / "stages" / "06_evaluation-study" / "output" / "user_study_summary.json"

SAMPLE_CORRECT_ANSWERS = {
    "sample_a_low": "Bisa dipasang selama diunduh dari sumber resmi penerbit dan antivirus tetap aktif",
    "sample_b_medium": "Periksa ulang sumber unduhan dan pastikan pengembang/penerbit resmi sebelum memasang",
    "sample_c_high": "Jangan pasang atau jalankan; unduh ulang hanya dari situs resmi dan pindai dengan antivirus",
}


def compute_scale_stats(vals: list[int]) -> dict[str, Any]:
    n = len(vals)
    ge4 = sum(1 for v in vals if v >= 4)
    return {
        "n": n,
        "mean": round(statistics.mean(vals), 2),
        "sd": round(statistics.stdev(vals), 2) if n > 1 else 0.0,
        "median": round(float(statistics.median(vals)), 1),
        "ge4_count": ge4,
        "ge4_pct": round((ge4 / n) * 100, 1),
        "dist": {str(k): vals.count(k) for k in range(1, 6)},
    }


def classify_domain_group(raw_domain: str) -> str:
    d = raw_domain.strip().lower()
    if any(k in d for k in ("jasa",)):
        return "Jasa"
    if any(k in d for k in ("kuliner",)):
        return "Kuliner"
    if any(k in d for k in ("pendidikan",)):
        return "Pendidikan"
    if any(k in d for k in ("distributor", "fashion")):
        return "Usaha / Kreatif Lainnya"
    if any(k in d for k in ("asisten lab", "elektro", "robotika")):
        return "Latar Teknik / Lab"
    if "mahasiswa" in d:
        return "Mahasiswa Non-IT / Umum"
    return "Karyawan / Non-UMKM"


def summarize_from_csv(rows: list[dict[str, str]]) -> dict[str, Any]:
    n = len(rows)
    u_raw = [int(round(float(r["understandability_raw"]))) for r in rows]
    u_app = [int(round(float(r["understandability_appsentry"]))) for r in rows]
    a_raw = [int(round(float(r["actionability_raw"]))) for r in rows]
    a_app = [int(round(float(r["actionability_appsentry"]))) for r in rows]
    conf = [int(round(float(r["confidence_1_5"]))) for r in rows]
    pref_appsentry = sum(1 for r in rows if r["preferred_format"].strip().lower() == "appsentry")

    role_counts = dict(Counter(r["role"].strip() for r in rows if r.get("role", "").strip()))
    domain_raw = dict(Counter(r["sme_domain"].strip() for r in rows if r.get("sme_domain", "").strip()))
    domain_groups = dict(Counter(classify_domain_group(r["sme_domain"]) for r in rows if r.get("sme_domain", "").strip()))
    notes = [r["notes"].strip() for r in rows if r.get("notes", "").strip() and r["notes"].strip() != "-"]

    return {
        "source": "docs/user_study_responses.csv",
        "n_participants": n,
        "understandability_raw_mean": round(statistics.mean(u_raw), 2),
        "understandability_appsentry_mean": round(statistics.mean(u_app), 2),
        "understandability_delta": round(statistics.mean(u_app) - statistics.mean(u_raw), 2),
        "actionability_raw_mean": round(statistics.mean(a_raw), 2),
        "actionability_appsentry_mean": round(statistics.mean(a_app), 2),
        "actionability_delta": round(statistics.mean(a_app) - statistics.mean(a_raw), 2),
        "confidence_mean": round(statistics.mean(conf), 2),
        "appsentry_preference_count": pref_appsentry,
        "appsentry_preference_pct": round((pref_appsentry / n) * 100, 1),
        "roles": role_counts,
        "sme_domains_raw": domain_raw,
        "sme_domain_groups": domain_groups,
        "scale_stats": {
            "understandability_raw": compute_scale_stats(u_raw),
            "understandability_appsentry": compute_scale_stats(u_app),
            "actionability_raw": compute_scale_stats(a_raw),
            "actionability_appsentry": compute_scale_stats(a_app),
            "confidence_1_5": compute_scale_stats(conf),
        },
        "qualitative_feedback": notes,
    }


def _find_q(questions: list[dict[str, Any]], needle: str) -> dict[str, Any]:
    for q in questions:
        if needle.lower() in q["title"].lower():
            return q
    raise KeyError(f"Question matching '{needle}' not found in {RAW_ANALYTICS_PATH}")


def _expand_scale_q(q: dict[str, Any]) -> list[int]:
    vals: list[int] = []
    for opt in q["options"]:
        vals.extend([int(opt["label"])] * int(opt["count"]))
    return sorted(vals)


def summarize_from_viewanalytics(raw: dict[str, Any]) -> dict[str, Any]:
    n = int(raw["n_respondents"])
    qs = raw["questions"]

    q_consent = _find_q(qs, "Persetujuan Partisipasi")
    q_role = _find_q(qs, "[role]")
    q_domain = _find_q(qs, "[sme_domain]")
    q_a = _find_q(qs, "Sampel A adalah")
    q_b = _find_q(qs, "Sampel B adalah")
    q_c = _find_q(qs, "Sampel C adalah")
    q_ur = _find_q(qs, "[understandability_raw]")
    q_ua = _find_q(qs, "[understandability_appsentry]")
    q_ar = _find_q(qs, "[actionability_raw]")
    q_aa = _find_q(qs, "[actionability_appsentry]")
    q_cf = _find_q(qs, "[confidence_1_5]")
    q_pref = _find_q(qs, "[preferred_format]")
    q_notes = _find_q(qs, "[notes]")

    consent_count = sum(int(o["count"]) for o in q_consent["options"])
    roles = {o["label"]: int(o["count"]) for o in q_role["options"]}
    domains_raw = {o["label"]: int(o["count"]) for o in q_domain["options"]}
    domain_grp_counter: Counter[str] = Counter()
    for lbl, cnt in domains_raw.items():
        domain_grp_counter[classify_domain_group(lbl)] += cnt

    u_raw = _expand_scale_q(q_ur)
    u_app = _expand_scale_q(q_ua)
    a_raw = _expand_scale_q(q_ar)
    a_app = _expand_scale_q(q_aa)
    conf = _expand_scale_q(q_cf)

    pref_map = {o["label"].strip().lower(): int(o["count"]) for o in q_pref["options"]}
    pref_appsentry = pref_map.get("appsentry", 0)

    sample_accuracy: dict[str, Any] = {}
    total_correct = 0
    for key, q_obj in (
        ("sample_a_low", q_a),
        ("sample_b_medium", q_b),
        ("sample_c_high", q_c),
    ):
        opts = {o["label"]: int(o["count"]) for o in q_obj["options"]}
        corr = opts.get(SAMPLE_CORRECT_ANSWERS[key], 0)
        total_correct += corr
        sample_accuracy[key] = {
            "correct_count": corr,
            "total": n,
            "pct": round((corr / n) * 100, 1),
            "distribution": opts,
        }
    sample_accuracy["overall"] = {
        "correct_judgments": total_correct,
        "total_judgments": n * 3,
        "pct": round((total_correct / (n * 3)) * 100, 1),
        "avg_correct_out_of_3": round(total_correct / n, 2),
    }

    notes = [
        o["label"].strip()
        for o in q_notes["options"]
        if o["label"].strip() and o["label"].strip() != "-"
    ]

    return {
        "source": "stages/06_evaluation-study/output/user_study_viewanalytics_raw.json",
        "form_id": raw["form_id"],
        "collected_at": raw["collected_at"],
        "n_participants": n,
        "consent_count": consent_count,
        "consent_pct": round((consent_count / n) * 100, 1),
        "understandability_raw_mean": round(statistics.mean(u_raw), 2),
        "understandability_appsentry_mean": round(statistics.mean(u_app), 2),
        "understandability_delta": round(statistics.mean(u_app) - statistics.mean(u_raw), 2),
        "actionability_raw_mean": round(statistics.mean(a_raw), 2),
        "actionability_appsentry_mean": round(statistics.mean(a_app), 2),
        "actionability_delta": round(statistics.mean(a_app) - statistics.mean(a_raw), 2),
        "confidence_mean": round(statistics.mean(conf), 2),
        "appsentry_preference_count": pref_appsentry,
        "appsentry_preference_pct": round((pref_appsentry / n) * 100, 1),
        "roles": roles,
        "sme_domains_raw": domains_raw,
        "sme_domain_groups": dict(domain_grp_counter),
        "sample_accuracy": sample_accuracy,
        "scale_stats": {
            "understandability_raw": compute_scale_stats(u_raw),
            "understandability_appsentry": compute_scale_stats(u_app),
            "actionability_raw": compute_scale_stats(a_raw),
            "actionability_appsentry": compute_scale_stats(a_app),
            "confidence_1_5": compute_scale_stats(conf),
        },
        "qualitative_feedback_total": int(q_notes["n_responses"]),
        "qualitative_feedback": notes,
    }


def main() -> int:
    rows: list[dict[str, str]] = []
    if CSV_PATH.exists():
        with CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))

    if rows:
        summary = summarize_from_csv(rows)
    elif RAW_ANALYTICS_PATH.exists():
        raw = json.loads(RAW_ANALYTICS_PATH.read_text(encoding="utf-8"))
        summary = summarize_from_viewanalytics(raw)
    else:
        print("[MENUNGGU DATA NYATA] No rows in CSV and no viewanalytics archive found.")
        return 0

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
