"""Tests for LightGBM inference, 12-group TreeSHAP additivity, and Indonesian NLG."""

from __future__ import annotations

import json
from pathlib import Path

import lightgbm as lgb
import numpy as np

from appsentry.config import FEATURE_DIM
from appsentry.explainer import generate_indonesian_explanation
from appsentry.feature_groups import resolve_group_slices
from appsentry.inference import AppSentryModel


def test_model_inference_treeshap_and_indonesian_explanation(tmp_path: Path) -> None:
    rng = np.random.default_rng(7)
    X = rng.normal(size=(32, FEATURE_DIM)).astype(np.float32)
    y = (X[:, 0] + X[:, 100] > 0).astype(np.int32)

    dtrain = lgb.Dataset(X, label=y)
    booster = lgb.train(
        {"objective": "binary", "num_leaves": 4, "min_data_in_leaf": 2, "verbose": -1, "seed": 7},
        dtrain,
        num_boost_round=8,
    )
    model_path = tmp_path / "lightgbm_appsentry.txt"
    booster.save_model(str(model_path))

    slices = resolve_group_slices()
    meta_path = tmp_path / "model_metadata.json"
    meta_path.write_text(
        json.dumps(
            {
                "model_version": "LightGBM-Test-Synthetic",
                "thresholds": {"low_max": 0.35, "high_min": 0.70},
                "group_slices": {k: list(v) for k, v in slices.items()},
            }
        ),
        encoding="utf-8",
    )

    model = AppSentryModel(model_path=model_path, metadata_path=meta_path)
    pred = model.predict_vector(X[0])

    assert 0.0 <= pred.risk_score <= 1.0
    assert pred.risk_tier in {"RISIKO RENDAH", "RISIKO SEDANG", "RISIKO TINGGI"}
    assert len(pred.group_contributions) == 12
    assert np.isclose(sum(pred.group_contributions.values()) + pred.base_value, pred.raw_margin, atol=1e-4)

    exp = generate_indonesian_explanation(
        pred.risk_tier,
        pred.risk_score,
        pred.group_contributions,
        {
            "max_section_entropy": 7.5,
            "high_entropy_sections": [".upx (7.50)"],
            "unusual_sections": [".upx"],
            "total_imports": 45,
            "flagged_apis": ["VirtualAlloc"],
            "has_authenticode": False,
            "pe_warnings_count": 1,
        },
    )
    assert len(exp.indicators) == 5
    for txt in (exp.summary_id, exp.action_guidance_id, exp.disclaimer_id):
        assert "—" not in txt
        assert "–" not in txt
        assert ";" not in txt
