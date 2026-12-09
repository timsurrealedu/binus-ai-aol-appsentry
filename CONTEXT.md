# AppSentry — Pipeline Context

The flow in one line: audit EMBER2024 temporally on Colab Ultra, train and calibrate LightGBM from scratch, wrap in an isolated local Streamlit MVP, evaluate with real UMKM users, and ship the PKM-KC deliverables.

| Stage | Job | Contract |
| :--- | :--- | :--- |
| `01_data-audit` | Audit EMBER2024 temporal split and parity | [CONTEXT.md](stages/01_data-audit/CONTEXT.md) |
| `02_baselines` | Benchmark rule heuristic and Logistic Regression | [CONTEXT.md](stages/02_baselines/CONTEXT.md) |
| `03_models-calibration` | Train RF and LightGBM, calibrate thresholds | [CONTEXT.md](stages/03_models-calibration/CONTEXT.md) |
| `04_safe-pipeline` | Build validator, isolated extractor, TreeSHAP, PDF/HTML | [CONTEXT.md](stages/04_safe-pipeline/CONTEXT.md) |
| `05_mvp-ui` | Build Bahasa Indonesia Streamlit MVP | [CONTEXT.md](stages/05_mvp-ui/CONTEXT.md) |
| `06_evaluation-study` | Run untouched test eval and 10-15 user study | [CONTEXT.md](stages/06_evaluation-study/CONTEXT.md) |
| `07_deliverables` | Ship PKM-KC report, forms, and live presentation | [CONTEXT.md](stages/07_deliverables/CONTEXT.md) |

- **Factory (stable, every run):** `_shared/{rubric-and-policy.md, technical-contract.md, voice-and-ux.md}`
- **Product (new per stage/run):** `stages/*/output/`, `models/`, `src/appsentry/`, `app/`
- **Status rule:** A stage is complete only when its `output/` contains the named artifact and `check.md` whose first line is `pass`.
