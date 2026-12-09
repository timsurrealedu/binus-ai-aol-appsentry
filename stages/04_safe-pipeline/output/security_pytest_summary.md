# Stage 04 Local Security & Unit Test Summary

- **Date:** 2026-12-10
- **Command:** `.venv/bin/python -m pytest -v`
- **Result:** `17 passed in 10.62s`

## Verified Controls
- `test_validator.py`: PE32/PE32+ header magic, `.exe`/`.dll` extension enforcement, 50 MB max size, SHA-256 determinism.
- `test_extractor_isolation.py`: `thrember` 2,568-dim parity (`imports=1282`, `exports=129`), `signify==0.7.1` compatibility, corrupt PE -> `"Tidak dapat dianalisis"`, timeout -> `"Tidak dapat dianalisis"`, outbound socket block, zero retained `appsentry_*` temp directories.
- `test_inference_explainer.py`: Synthetic LightGBM booster, exact `pred_contrib=True` 12-group TreeSHAP additivity, 3-tier calibration, Bahasa Indonesia explanations.
- `test_report_gen.py`: Cross-platform `Jinja2` HTML and `fpdf2` `%PDF-` export with SHA-256 and disclaimer.
- `test_history_db.py`: Opt-in SQLite save, list, and clear.
- `test_notebooks_syntax.py`: All 4 Colab notebooks parse cleanly (`ast.parse`) with zero `download_models()` calls.
- `test_ui_copy_lint.py`: Zero em/en-dashes, zero external LLM APIs, and `AppTest` renders all 4 Streamlit tabs without exception.

> **Pending for Stage 04 final `check.md = pass`:** Run `notebooks/01`–`03` on Google Colab Ultra and drop `models/lightgbm_appsentry.txt` + `models/model_metadata.json` into `models/`.
