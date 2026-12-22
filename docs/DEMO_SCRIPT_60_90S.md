# AppSentry 60–90 Second Live Demo Script (Arch Linux & Windows)

## Launch Command (Run Before Presenting)

```bash
.venv/bin/streamlit run app/streamlit_app.py
```

Open `http://localhost:8501` in fullscreen/clean browser tab. Optional clean PE demo files are kept outside the repo in `/tmp/appsentry_demo_pes/` (`procexp64.exe`, `7zFM.exe`).

## Live Walkthrough (60–90 Seconds)

1. **0–15s (Context & Offline Guarantee):** Point out the offline badge: no internet connection, no cloud upload, 50 MB max size, and a 25-second isolated subprocess extractor that deletes temp files immediately.
2. **15–40s (Safe Demo Mode — High Risk):** Select **Mode Demo Aman** and run **Sampel Risiko Tinggi** (`demo_high_risk.json` from the EMBER2024 temporal test set). Show the calibrated probability score (`>= 0.50`) and the three plain-Indonesian action steps.
3. **40–65s (TreeSHAP Explainability & Evidence):** Scroll to the **Kontribusi Kelompok Fitur (TreeSHAP)** chart and **Tabel Indikator Teknis**. Highlight why the model flagged the sample (missing Authenticode signature, anomalous section entropy, sensitive Windows API imports).
4. **65–85s (Comparison, Optional Real `.exe`, & Export):** Switch to **Sampel Risiko Rendah** (`demo_low_risk.json`, `< 0.45`) with valid signature evidence. If time allows (or during Q&A), drop `/tmp/appsentry_demo_pes/procexp64.exe` (Microsoft-signed, Risiko Rendah) or `7zFM.exe` in the **Pindai** tab to prove live static scanning on Linux without executing Windows binaries. Click **Unduh Laporan HTML / PDF** and show **Riwayat Pemindaian (SQLite)**.
