# AppSentry 60–90 Second Live Demo Script

1. **0–15s (Context & Offline Guarantee):** Open the Streamlit dashboard (`streamlit run app/streamlit_app.py`). Point out the offline badge: no internet connection, no cloud upload, and a 25-second isolated subprocess extractor for safety.
2. **15–40s (Safe Demo Mode Walkthrough):** Select **Mode Demo Aman** and run **Sampel Risiko Tinggi** (`demo_high_risk.json` from the EMBER2024 temporal test set). Show the calibrated probability score (`>= 0.50`) and the three plain-Indonesian action steps.
3. **40–65s (TreeSHAP Explainability & Evidence):** Scroll to the **Kontribusi Kelompok Fitur (TreeSHAP)** chart and **Tabel Indikator Teknis**. Highlight why the model flagged the sample (missing Authenticode signature, anomalous section entropy, sensitive Windows API imports).
4. **65–85s (Comparison & Export):** Switch to **Sampel Risiko Rendah** (`demo_low_risk.json`) to show low risk (`< 0.45`) with valid signature evidence, then click **Unduh Laporan HTML / PDF** and open **Riwayat Pemindaian (SQLite)**.
