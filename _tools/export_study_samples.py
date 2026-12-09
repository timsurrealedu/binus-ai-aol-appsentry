"""Export paired raw-metric vs. AppSentry Bahasa Indonesia HTML study samples.

Usage:
    .venv/bin/python _tools/export_study_samples.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from appsentry.config import DISCLAIMER_ID, SAMPLE_FIXTURES_DIR  # noqa: E402
from appsentry.explainer import generate_indonesian_explanation  # noqa: E402
from appsentry.inference import AppSentryModel  # noqa: E402
from appsentry.report_gen import render_html_report  # noqa: E402

OUT_DIR = ROOT / "docs" / "study_samples"

FIXTURE_MAP = [
    ("demo_low_risk.json", "sample_a_low.html", "raw_a_low.txt"),
    ("demo_medium_risk.json", "sample_b_medium.html", "raw_b_medium.txt"),
    ("demo_high_risk.json", "sample_c_high.html", "raw_c_high.txt"),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    model = AppSentryModel()

    for fixture_name, html_name, raw_name in FIXTURE_MAP:
        payload = json.loads((SAMPLE_FIXTURES_DIR / fixture_name).read_text(encoding="utf-8"))
        vector = np.asarray(payload["feature_vector"], dtype=np.float32)
        evidence = payload["evidence"]

        pred = model.predict_vector(vector, group_slices=None)
        explanation = generate_indonesian_explanation(
            risk_tier=pred.risk_tier,
            risk_score=pred.risk_score,
            grouped_shap=pred.group_contributions,
            evidence=evidence,
        )

        file_info = payload["file_info"]
        scan_record = {
            "file_info": file_info,
            "risk_tier": pred.risk_tier,
            "risk_score": pred.risk_score,
            "model_version": pred.model_version,
            "is_demo": True,
            "summary_id": explanation.summary_id,
            "action_guidance_id": explanation.action_guidance_id,
            "indicators": [
                {
                    "no": row.no,
                    "indicator": row.indicator,
                    "description": row.description,
                }
                for row in explanation.indicators
            ],
            "top_shap_groups": explanation.top_shap_groups,
            "disclaimer_id": DISCLAIMER_ID,
        }

        html = render_html_report(scan_record)
        (OUT_DIR / html_name).write_text(html, encoding="utf-8")

        raw_lines = [
            f"FILE: {file_info['file_name']}",
            f"SHA256: {file_info['sha256']}",
            f"PROBABILITY_SCORE: {pred.risk_score:.6f}",
            f"RAW_MARGIN: {pred.raw_margin:.6f}",
            "TOP_SHAP_GROUPS:",
        ]
        for group_key, label_id, val in explanation.top_shap_groups:
            raw_lines.append(f"  - {group_key} ({label_id}): {val:+.6f}")
        raw_lines.append("EVIDENCE_JSON:")
        raw_lines.append(json.dumps(evidence, indent=2))
        (OUT_DIR / raw_name).write_text("\n".join(raw_lines), encoding="utf-8")

    print(f"Exported 3 HTML + 3 raw study samples to {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
