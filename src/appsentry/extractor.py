"""Subprocess-isolated static PE feature extraction with guaranteed temp cleanup."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from appsentry.config import EXTRACTOR_TIMEOUT_SECONDS, FEATURE_DIM


@dataclass
class ExtractionResult:
    """Structured result returned by the isolated PE extractor."""

    ok: bool
    status: str
    error_message: str
    feature_vector: np.ndarray | None = None
    evidence: dict[str, Any] = field(default_factory=dict)
    group_slices: dict[str, tuple[int, int]] = field(default_factory=dict)
    elapsed_ms: float = 0.0


def extract_features_isolated(
    data: bytes,
    file_name: str,
    timeout_seconds: int = EXTRACTOR_TIMEOUT_SECONDS,
    worker_module: str = "appsentry.extractor_worker",
) -> ExtractionResult:
    """Write PE bytes to a short-lived temp dir, run isolated subprocess, and delete."""
    t0 = time.perf_counter()
    safe_name = Path(file_name).name or "sample.exe"

    # Minimal environment preserving PYTHONPATH for src-layout resolution
    env = {
        "PATH": os.environ.get("PATH", ""),
        "PYTHONNOUSERSITE": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "OMP_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
    }
    for key in ("SYSTEMROOT", "WINDIR", "TEMP", "TMP"):
        if key in os.environ:
            env[key] = os.environ[key]
    if "PYTHONPATH" in os.environ:
        env["PYTHONPATH"] = os.environ["PYTHONPATH"]
    else:
        src_dir = str(Path(__file__).resolve().parents[1])
        env["PYTHONPATH"] = src_dir

    try:
        with tempfile.TemporaryDirectory(prefix="appsentry_") as tmp_dir:
            tmp_path = Path(tmp_dir) / safe_name
            tmp_path.write_bytes(data)

            proc = subprocess.run(
                [sys.executable, "-m", worker_module, str(tmp_path)],
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                env=env,
                check=False,
            )
    except subprocess.TimeoutExpired:
        elapsed = (time.perf_counter() - t0) * 1000.0
        return ExtractionResult(
            ok=False,
            status="Tidak dapat dianalisis",
            error_message=f"Ekstraksi melewati batas waktu {timeout_seconds} detik.",
            elapsed_ms=elapsed,
        )
    except Exception as exc:
        elapsed = (time.perf_counter() - t0) * 1000.0
        return ExtractionResult(
            ok=False,
            status="Tidak dapat dianalisis",
            error_message=f"Proses ekstraksi terisolasi gagal: {exc}",
            elapsed_ms=elapsed,
        )

    elapsed = (time.perf_counter() - t0) * 1000.0
    stdout_txt = (proc.stdout or "").strip()
    if proc.returncode != 0 or not stdout_txt:
        err_msg = "Ekstraksi fitur statis gagal."
        if stdout_txt:
            try:
                parsed_err = json.loads(stdout_txt.splitlines()[-1])
                err_msg = str(parsed_err.get("error") or err_msg)
            except json.JSONDecodeError:
                pass
        return ExtractionResult(
            ok=False,
            status="Tidak dapat dianalisis",
            error_message=err_msg,
            elapsed_ms=elapsed,
        )

    try:
        payload = json.loads(stdout_txt.splitlines()[-1])
        if not payload.get("ok"):
            return ExtractionResult(
                ok=False,
                status="Tidak dapat dianalisis",
                error_message=str(payload.get("error") or "Ekstraksi gagal."),
                elapsed_ms=elapsed,
            )
        vec = np.asarray(payload["vector"], dtype=np.float32)
        if vec.shape != (FEATURE_DIM,) or not np.isfinite(vec).all():
            return ExtractionResult(
                ok=False,
                status="Tidak dapat dianalisis",
                error_message="Dimensi atau nilai vektor fitur tidak valid.",
                elapsed_ms=elapsed,
            )
        raw_slices = payload.get("group_slices", {})
        slices = {str(k): (int(v[0]), int(v[1])) for k, v in raw_slices.items()}
        return ExtractionResult(
            ok=True,
            status="Berhasil",
            error_message="",
            feature_vector=vec,
            evidence=dict(payload.get("evidence", {})),
            group_slices=slices,
            elapsed_ms=elapsed,
        )
    except Exception as exc:
        return ExtractionResult(
            ok=False,
            status="Tidak dapat dianalisis",
            error_message=f"Gagal membaca keluaran ekstraktor: {exc}",
            elapsed_ms=elapsed,
        )
