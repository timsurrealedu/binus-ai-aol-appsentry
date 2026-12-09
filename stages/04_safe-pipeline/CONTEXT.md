# 04_safe-pipeline - build validator, isolated extractor, inference, TreeSHAP, reports

One job: implement and test the offline local analysis pipeline in `src/appsentry/` with strict process isolation and zero file retention.

## Inputs
- Working (this run): `../03_models-calibration/output/calibration_report.md`
- Working (this run): `../../models/model_metadata.json`
- Reference (every run): `../../_shared/technical-contract.md`
- Reference (every run): `../../_shared/voice-and-ux.md`

Do NOT load: Colab notebooks or user study raw data.

## Process
1. Implement `validator.py` (extension, 50 MB max, MZ/PE magic, SHA-256) and `extractor_worker.py` (subprocess isolation, 25s timeout, no network, temp cleanup, `"Tidak dapat dianalisis"` fallback).
2. Implement `inference.py`, `explainer.py` (12-group TreeSHAP + Indonesian NLG), `report_gen.py` (`fpdf2` + `Jinja2`), and opt-in `history_db.py`.
3. Run `uv run --python 3.12 python -m pytest -v`.

## Outputs
- `security_pytest_summary.md` -> `output/`

## Check
`pytest` passes all validator, isolation, timeout, parity, inference, explainer, and PDF/HTML report tests with zero retained temp files; record result in `output/check.md` starting with `pass`.
