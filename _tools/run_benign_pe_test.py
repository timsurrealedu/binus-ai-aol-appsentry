"""Run offline benign Windows PE evaluation against AppSentry's local pipeline.

Usage:
    .venv/bin/python _tools/run_benign_pe_test.py --input-dir /path/to/benign_pes
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from appsentry.extractor import extract_features_isolated  # noqa: E402
from appsentry.inference import AppSentryModel  # noqa: E402
from appsentry.validator import validate_pe_bytes  # noqa: E402

OUTPUT_PATH = ROOT / "stages" / "06_evaluation-study" / "output" / "benign_pe_results.json"


def scan_directory(input_dir: Path, timeout_seconds: int = 25) -> dict[str, Any]:
    """Scan all .exe/.dll files in input_dir and return summary metrics."""
    pe_files = sorted(
        p for p in input_dir.rglob("*") if p.is_file() and p.suffix.lower() in {".exe", ".dll"}
    )
    model = AppSentryModel()
    rows: list[dict[str, Any]] = []
    false_positives = 0
    medium_flags = 0
    errors = 0

    for path in pe_files:
        t0 = time.perf_counter()
        data = path.read_bytes()
        val = validate_pe_bytes(data, path.name)
        if not val.valid:
            errors += 1
            rows.append(
                {
                    "file_name": path.name,
                    "status": "validation_error",
                    "error": val.error_message,
                    "elapsed_ms": round((time.perf_counter() - t0) * 1000, 2),
                }
            )
            continue

        ext = extract_features_isolated(data, path.name, timeout_seconds=timeout_seconds)
        if not ext.ok or ext.feature_vector is None:
            errors += 1
            rows.append(
                {
                    "file_name": path.name,
                    "status": ext.status,
                    "error": ext.error_message,
                    "elapsed_ms": round((time.perf_counter() - t0) * 1000, 2),
                }
            )
            continue

        pred = model.predict_vector(ext.feature_vector, group_slices=ext.group_slices)
        total_ms = round((time.perf_counter() - t0) * 1000, 2)
        tier = pred.risk_tier.upper()
        if tier in {"RISIKO TINGGI", "HIGH"}:
            false_positives += 1
        elif tier in {"RISIKO SEDANG", "MEDIUM"}:
            medium_flags += 1

        rows.append(
            {
                "file_name": path.name,
                "sha256": val.sha256,
                "file_size": val.file_size,
                "status": "ok",
                "risk_tier": pred.risk_tier,
                "risk_score": round(pred.risk_score, 6),
                "extraction_ms": round(ext.elapsed_ms, 2),
                "inference_ms": round(pred.inference_ms, 2),
                "total_ms": total_ms,
            }
        )

    valid_count = sum(1 for r in rows if r["status"] == "ok")
    fpr = (false_positives / valid_count) if valid_count else None
    latencies = [r["total_ms"] for r in rows if r["status"] == "ok"]
    avg_ms = round(sum(latencies) / len(latencies), 2) if latencies else None

    return {
        "input_dir": str(input_dir),
        "total_files": len(pe_files),
        "valid_scanned": valid_count,
        "errors": errors,
        "false_positives_high": false_positives,
        "medium_flags": medium_flags,
        "false_positive_rate": round(fpr, 6) if fpr is not None else None,
        "avg_total_ms": avg_ms,
        "results": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate AppSentry on benign Windows PE files.")
    parser.add_argument("--input-dir", type=Path, required=True, help="Folder of benign .exe/.dll files")
    parser.add_argument("--timeout", type=int, default=25, help="Per-file extraction timeout (s)")
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH, help="Output JSON path")
    args = parser.parse_args()

    if not args.input_dir.exists():
        print(f"Input directory not found: {args.input_dir}")
        return 1

    summary = scan_directory(args.input_dir, timeout_seconds=args.timeout)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(
        f"Scanned {summary['valid_scanned']}/{summary['total_files']} benign PEs | "
        f"FP (high)={summary['false_positives_high']} | "
        f"FPR={summary['false_positive_rate']} | Avg={summary['avg_total_ms']} ms"
    )
    print(f"Saved: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
