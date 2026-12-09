"""Central configuration constants and safety bounds for AppSentry."""

from pathlib import Path

APP_NAME = "AppSentry"
APP_VERSION = "0.1.0"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODELS_DIR = PROJECT_ROOT / "models"
SAMPLE_FIXTURES_DIR = PROJECT_ROOT / "sample_fixtures"

# Upload & isolated extraction safety bounds
ALLOWED_EXTENSIONS: tuple[str, ...] = (".exe", ".dll")
MAX_FILE_SIZE_BYTES: int = 50 * 1024 * 1024  # 50 MB
EXTRACTOR_TIMEOUT_SECONDS: int = 25

# EMBER2024 thrember (Feature Version 3) vector dimension for PE files
FEATURE_DIM: int = 2568

# Default probability thresholds (re-calibrated on temporal Validation Weeks 45-52 in Stage 03)
DEFAULT_RISK_THRESHOLDS: dict[str, float] = {
    "low_max": 0.35,
    "high_min": 0.70,
}

DISCLAIMER_ID: str = (
    "Hasil pemindaian AppSentry merupakan estimasi risiko berbasis analisis statis, "
    "bukan jaminan keamanan mutlak atau bukti pasti keberadaan malware. Selalu "
    "verifikasi sumber resmi penerbit sebelum memasang perangkat lunak."
)
