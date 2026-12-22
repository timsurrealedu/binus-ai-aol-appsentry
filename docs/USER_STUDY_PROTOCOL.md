# Protokol dan Ringkasan Uji Pengguna AppSentry (n = 18 Responden)

Dokumen ini mendokumentasikan protokol serta hasil evaluasi pengguna nyata untuk menjawab Rumusan Masalah #3 (*apakah laporan berbahasa Indonesia memudahkan pengguna nonteknis dan pelaku UMKM memahami hasil pemindaian dibanding laporan teknis mentah?*).

## 1. Kriteria Peserta & Persetujuan
- **Target awal:** 10–15 peserta dewasa (prioritas pengguna Windows nonteknis dan pelaku UMKM).
- **Realisasi:** **18 peserta dewasa** dengan **18/18 (100,0%)** persetujuan sukarela (*informed consent*) pada Google Form anonim (~3 menit, ID Form `1Bwxk-sYmaytqzJn072vTTkcik4Kf_kzrJB3meyip1qE`, dikumpulkan `2026-12-22`).
- **Persetujuan (*Informed Consent*):** Sebelum mengisi, peserta diinformasikan bahwa pengujian menilai kejelasan antarmuka laporan (bukan kemampuan peserta), tidak menjalankan berkas berbahaya aktif, dan hanya mencatat data anonim untuk evaluasi proyek kuliah COMP6065001 Artificial Intelligence.

## 2. Skenario Uji (3 Contoh Pemindaian Aman)
Setiap peserta membandingkan **ringkasan indikator teknis mentah** vs. **laporan AppSentry berbahasa Indonesia** pada 3 sampel aman dari vektor asli EMBER2024 (`docs/study_samples/`):
1. **Sampel A — Risiko Rendah** (`ember2024_risiko_rendah.exe`, `raw_a_low.txt` vs. `sample_a_low.html`, skor `0,0%`)
2. **Sampel B — Risiko Sedang** (`ember2024_risiko_sedang.exe`, `raw_b_medium.txt` vs. `sample_b_medium.html`, skor `48,5%`)
3. **Sampel C — Risiko Tinggi** (`ember2024_risiko_tinggi.exe`, `raw_c_high.txt` vs. `sample_c_high.html`, skor `100,0%`)

## 3. Ringkasan Hasil Pengujian Nyata (Agregat `viewanalytics`, `n = 18`)

> **Catatan Integritas Data:** Hasil di bawah ditarik langsung dari halaman agregat resmi Google Forms (`stages/06_evaluation-study/output/user_study_viewanalytics_raw.json`) dan diringkas otomatis oleh `_tools/analyze_user_study.py` ke `stages/06_evaluation-study/output/user_study_summary.json`. Baris individual per peserta tetap tersimpan pada Google Sheet privat yang terhubung ke Form sehingga `docs/user_study_responses.csv` dibiarkan berisi header saja (tanpa membuat baris peserta sintetis).

### 3.1 Profil Responden
| Peran / Profesi (`[role]`) | Jumlah | Persentase |
| :--- | :---: | :---: |
| Mahasiswa Non-IT | 8 | 44,4% |
| Karyawan Umum | 6 | 33,3% |
| Pemilik UMKM | 2 | 11,1% |
| Lainnya | 2 | 11,1% |
| Staf Admin / Kasir | 0 | 0,0% |

Bidang usaha / aktivitas utama (`[sme_domain]`, 18 respons): `Jasa` (3), `Kuliner` (2), `Pendidikan` (2), `Distributor Rak Gudang` (1), `Fashion Design` (1), `Mahasiswa` / `Mahasiswa Kedokteran` / `mahasiswa non it` (3), `Karyawan` / `Non UMKM` / `Non umkm` (3), serta `Asisten lab` / `Teknik Elektro` / `robotika` (3).

### 3.2 Ketepatan Keputusan dan Penilaian Perbandingan
| Metrik Evaluasi | Hasil Terukur |
| :--- | :--- |
| Ketepatan Sampel A (Risiko Rendah) | **13/18 (72,2%)** tepat; 3 tunda & verifikasi, 2 jangan dipasang |
| Ketepatan Sampel B (Risiko Sedang) | **17/18 (94,4%)** tepat; 1 hapus permanen, 0 langsung pasang |
| Ketepatan Sampel C (Risiko Tinggi) | **18/18 (100,0%)** tepat |
| Akurasi Keputusan Total | **48/54 (88,9%)** keputusan tepat (rata-rata **2,67/3,00**) |
| Keterpahaman (Skala 1–5) | Mentah **2,33** (SD 1,14, med 2,5, >=4: 16,7%) → AppSentry **3,56** (SD 1,20, med 3,5, >=4: 50,0%) [**+1,22 / +52,4%**] |
| Kejelasan Tindakan (Skala 1–5) | Mentah **2,67** (SD 1,08, med 3,0, >=4: 27,8%) → AppSentry **3,39** (SD 1,14, med 3,5, >=4: 50,0%) [**+0,72 / +27,0%**] |
| Keyakinan Keputusan (Skala 1–5) | **3,33** (SD 0,77, med 3,0, >=4: 38,9%) |
| Preferensi Format | **AppSentry: 13/18 (72,2%)** vs. Raw: 5/18 (27,8%) |

### 3.3 Komentar Kualitatif Verbatim (4 Substantif dari 5 Isian Opsional)
1. *"buat laporan menggunakan bahasa sehari2 dengan penjelasan yang lebih rinci supaya pengguna awam lebih mudah membaca laporan"*
2. *"Format dibuat lebih dan diberi warna2"*
3. *"Buat lebih sederhana, prioritaskan risiko, riwayat pemeriksaan dan monitoring"*
4. *"jaga link agar tidak mudah terkontaminasi terpercaya"*

*(1 isian opsional lainnya berupa tanda `"-"`.)*

> Ringkasan lengkap terintegrasi pada [final_eval_and_user_study.md](../stages/06_evaluation-study/output/final_eval_and_user_study.md), Laporan Akhir PKM-KC, dan Presentasi 12 Slide.
