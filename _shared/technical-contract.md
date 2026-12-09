# Technical Contract

## Dataset & Temporal Split (`EMBER2024` Win32 + Win64)
- **Source:** `thrember.download_dataset(..., file_types=["Win32", "Win64"])` on Google Colab Ultra High-RAM CPU runtime; artifacts persisted to Google Drive.
- **Strict 3-Way Temporal Split (`first_seen`):**
  - Train: Weeks 1-44
  - Validation: Weeks 45-52 (only split used for hyperparameter tuning & risk-band calibration)
  - Official Untouched Test: Weeks 53-64 (evaluated once at Stage 06)
- **Deduplication:** Deduplicate by `sha256` and assert 0% hash overlap across Train/Val/Test.
- **Two-Stage Scaling:** Stage A prototype (50K train / 10K val / 20K test) -> Stage B Colab Ultra scale (300K-500K+ or full Win32+Win64). Export compact model bundle (< 30 MB).

## Feature Extraction & Parity (`thrember` Feature Version 3)
- Uses `thrember.PEFeatureExtractor()` (`pefile` + `signify`) producing **2,568 `float32` features** across 12 groups.
- Mandatory parity unit test: `process_raw_features` matches vectorized rows bit-for-bit; live `feature_vector` returns shape `(2568,)`, `float32`, zero `NaN`/`Inf`.
- Fallback to `EMBER2018` only if `EMBER2024`/`thrember` hits an unresolvable blocker (document dataset-age limitation).

## Models, Explainability & Metrics
- **4 Models:** Rule-Based PE Heuristic, Logistic Regression (`StandardScaler`), Random Forest, and **LightGBM** (primary).
- **Local Explainability:** LightGBM native TreeSHAP via `pred_contrib=True`, summed across `thrember`'s 12 feature groups and paired with factual `raw_features` evidence.
- **Required Metrics:** Confusion Matrix, Accuracy, Precision, Recall (Malicious), FNR, FPR, Macro-F1, ROC-AUC, PR-AUC, inference latency (ms/file), model size (MB).

## Security, Isolation & Cross-Platform Reporting
- **Validation:** `.exe`/`.dll` only, max **50 MB**, `MZ` + `PE\x00\x00` header magic check, SHA-256 hash.
- **Isolation:** Dedicated `subprocess` worker, **25s** timeout, stripped env, no outbound network, read-only parse, `try...finally` temp file deletion. Invalid/corrupt/timed-out files return `"Tidak dapat dianalisis"`.
- **Persistence & Reports:** Opt-in local SQLite only; pure-Python **`fpdf2`** (PDF) + **`Jinja2`** (HTML).
