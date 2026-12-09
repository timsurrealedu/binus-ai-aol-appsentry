"""Smoke tests for AppSentry package configuration and safety bounds."""

from appsentry import APP_NAME, APP_VERSION
from appsentry.config import (
    ALLOWED_EXTENSIONS,
    DEFAULT_RISK_THRESHOLDS,
    DISCLAIMER_ID,
    EXTRACTOR_TIMEOUT_SECONDS,
    FEATURE_DIM,
    MAX_FILE_SIZE_BYTES,
    MODELS_DIR,
    PROJECT_ROOT,
    SAMPLE_FIXTURES_DIR,
)


def test_package_metadata() -> None:
    assert APP_NAME == "AppSentry"
    assert APP_VERSION == "0.1.0"


def test_safety_and_feature_constants() -> None:
    assert ALLOWED_EXTENSIONS == (".exe", ".dll")
    assert MAX_FILE_SIZE_BYTES == 52_428_800
    assert EXTRACTOR_TIMEOUT_SECONDS == 25
    assert FEATURE_DIM == 2568


def test_risk_thresholds_ordered() -> None:
    low = DEFAULT_RISK_THRESHOLDS["low_max"]
    high = DEFAULT_RISK_THRESHOLDS["high_min"]
    assert 0.0 < low < high < 1.0


def test_paths_and_disclaimer() -> None:
    assert PROJECT_ROOT.is_dir()
    assert MODELS_DIR.parent == PROJECT_ROOT
    assert SAMPLE_FIXTURES_DIR.parent == PROJECT_ROOT
    assert "estimasi risiko" in DISCLAIMER_ID.lower()
    assert "bukan jaminan keamanan" in DISCLAIMER_ID.lower()
