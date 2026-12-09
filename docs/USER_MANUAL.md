# Panduan Penggunaan AppSentry (User Manual)

AppSentry adalah alat pemeriksaan statis lokal (*offline*) untuk berkas Windows PE (`.exe` dan `.dll`) dengan laporan risiko berbahasa Indonesia.

## 1. Instalasi Lingkungan Lokal

Prasyarat: Python 3.12 dan `uv`.

```bash
uv venv --python 3.12
uv pip install -e ".[dev]"
uv pip install "git+https://github.com/FutureComputing4AI/EMBER2024.git"
```

## 2. Memasang Artefak Model dari Google Colab Ultra

1. Jalankan `notebooks/01_data_audit_temporal_split.ipynb` sampai `notebooks/04_final_eval_ablation_error_analysis.ipynb` di Google Colab Ultra.
2. Salin berkas berikut dari Google Drive (`AppSentry_AoL/`) ke folder `models/` di repositori lokal:
   - `models/lightgbm_appsentry.txt`
   - `models/model_metadata.json`
   - `models/eval_summary.json` (opsional, untuk tab **Evaluasi Model**)

## 3. Menjalankan Aplikasi

```bash
.venv/bin/streamlit run app/streamlit_app.py
```

## 4. Cara Menggunakan

- **Pemindaian Berkas Lokal:** Buka tab **Pindai**, unggah berkas `.exe` atau `.dll` (maksimal 50 MB). Sistem memeriksa *header* PE di dalam *subprocess* terisolasi selama maksimal 25 detik tanpa menjalankan berkas dan tanpa koneksi internet, lalu menghapus berkas sementara setelah selesai.
- **Mode Contoh Aman:** Jika ingin mencoba antarmuka tanpa mengunggah berkas biner, pilih salah satu dari 3 contoh aman (*Risiko Rendah*, *Risiko Sedang*, *Risiko Tinggi*) pada bagian **Mode Contoh Aman**.
- **Membaca Tiga Tingkatan Risiko:**
  - **Risiko Rendah:** Pola statis menyerupai aplikasi aman pada data latih; tetap pastikan berkas diunduh dari situs resmi.
  - **Risiko Sedang:** Terdapat indikator campuran (misalnya aplikasi belum memiliki tanda tangan digital resmi); periksa kembali penerbit sebelum instalasi.
  - **Risiko Tinggi:** Pola statis sangat mirip dengan sampel berbahaya; jangan jalankan berkas di komputer usaha tanpa pemeriksaan lanjutan.
- **Ekspor Laporan:** Klik **Unduh Laporan PDF** atau **Unduh Laporan HTML** untuk menyimpan ringkasan hasil.
- **Status "Tidak dapat dianalisis":** Muncul apabila berkas bukan PE yang valid, rusak, melebihi 50 MB, atau ekstraksi melewati batas waktu 25 detik.
