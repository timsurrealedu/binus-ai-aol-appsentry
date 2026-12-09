# 05_mvp-ui - build Bahasa Indonesia Streamlit MVP

One job: build the 4-tab Streamlit application wired to local inference, TreeSHAP explanations, Safe Demo Mode, and PDF/HTML export.

## Inputs
- Working (this run): `../04_safe-pipeline/output/security_pytest_summary.md`
- Reference (every run): `../../_shared/voice-and-ux.md`
- Reference (every run): `../../_shared/technical-contract.md`

Do NOT load: Colab training notebooks.

## Process
1. Build `app/streamlit_app.py` with Pindai (+ Safe Demo Mode using 3 pre-extracted JSON vectors in `sample_fixtures/`), Riwayat (opt-in SQLite), Evaluasi Model, and Tentang & Batasan.
2. Ensure all UI copy, indicators, and pre-install guidance target non-technical UMKM users in plain Bahasa Indonesia with the mandatory non-guarantee disclaimer.
3. Smoke-test clean Windows PEs, invalid files (`"Tidak dapat dianalisis"`), Safe Demo Mode, and PDF/HTML downloads.

## Outputs
- `ui_smoke_check.md` -> `output/`

## Check
End-to-end local Streamlit scan and Safe Demo Mode pass with clean PDF and HTML exports; record result in `output/check.md` starting with `pass`.
