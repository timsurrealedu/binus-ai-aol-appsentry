"""Local LightGBM inference and native TreeSHAP computation for AppSentry."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import lightgbm as lgb
import numpy as np

from appsentry.config import DEFAULT_RISK_THRESHOLDS, FEATURE_DIM, MODELS_DIR
from appsentry.feature_groups import aggregate_shap_by_group, resolve_group_slices


class ModelNotFoundError(FileNotFoundError):
    """Raised when the trained LightGBM model artifact is not yet present in models/."""


@dataclass(frozen=True)
class PredictionResult:
    """Risk prediction and 12-group TreeSHAP attribution for one PE vector."""

    risk_tier: str
    risk_label_id: str
    risk_score: float
    raw_margin: float
    base_value: float
    group_contributions: dict[str, float]
    model_version: str
    thresholds: dict[str, float]
    inference_ms: float


def classify_risk_tier(prob: float, thresholds: dict[str, float]) -> tuple[str, str]:
    """Map probability in [0, 1] into 3 calibrated Indonesian risk tiers."""
    low_max = float(thresholds.get("low_max", DEFAULT_RISK_THRESHOLDS["low_max"]))
    high_min = float(thresholds.get("high_min", DEFAULT_RISK_THRESHOLDS["high_min"]))
    if prob < low_max:
        return "RISIKO RENDAH", "Risiko Rendah"
    if prob < high_min:
        return "RISIKO SEDANG", "Risiko Sedang"
    return "RISIKO TINGGI", "Risiko Tinggi"


class AppSentryModel:
    """Wrapper around a Group 2-trained LightGBM booster and its calibration metadata."""

    def __init__(
        self,
        model_path: Path | None = None,
        metadata_path: Path | None = None,
    ) -> None:
        self.model_path = model_path or (MODELS_DIR / "lightgbm_appsentry.txt")
        self.metadata_path = metadata_path or (MODELS_DIR / "model_metadata.json")

        if not self.model_path.is_file():
            raise ModelNotFoundError(
                "Artefak model belum ditemukan di models/lightgbm_appsentry.txt. "
                "Jalankan Notebook 03 di Google Colab Ultra lalu salin hasilnya ke folder models/."
            )

        self.booster = lgb.Booster(model_file=str(self.model_path))
        self.metadata: dict[str, Any] = {}
        if self.metadata_path.is_file():
            self.metadata = json.loads(self.metadata_path.read_text(encoding="utf-8"))

        self.model_version = str(self.metadata.get("model_version", "LightGBM-EMBER2024"))
        self.thresholds: dict[str, float] = dict(
            self.metadata.get("thresholds", DEFAULT_RISK_THRESHOLDS)
        )
        self.group_slices = resolve_group_slices(metadata=self.metadata)

    def predict_vector(
        self,
        vector: np.ndarray,
        group_slices: dict[str, tuple[int, int]] | None = None,
    ) -> PredictionResult:
        """Score a 2,568-dim feature vector and compute exact 12-group TreeSHAP values."""
        arr = np.asarray(vector, dtype=np.float32).reshape(1, -1)
        if arr.shape != (1, FEATURE_DIM):
            raise ValueError(f"Expected feature vector shape (1, {FEATURE_DIM}), got {arr.shape}")

        slices = group_slices or self.group_slices
        t0 = time.perf_counter()
        prob = float(self.booster.predict(arr)[0])
        raw_margin = float(self.booster.predict(arr, raw_score=True)[0])
        contrib_row = self.booster.predict(arr, pred_contrib=True)[0]
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        grouped_shap, base_val = aggregate_shap_by_group(contrib_row, slices)
        tier, label_id = classify_risk_tier(prob, self.thresholds)

        return PredictionResult(
            risk_tier=tier,
            risk_label_id=label_id,
            risk_score=prob,
            raw_margin=raw_margin,
            base_value=base_val,
            group_contributions=grouped_shap,
            model_version=self.model_version,
            thresholds=self.thresholds,
            inference_ms=elapsed_ms,
        )
