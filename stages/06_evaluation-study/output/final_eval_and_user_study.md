# Stage 06 — Evaluasi Kuantitatif & Studi Pengguna

## 1. Evaluasi Kuantitatif Temporal (EMBER2024 Untouched Test Set: 150.000 Sampel)

Seluruh metrik berikut berasal langsung dari eksekusi `notebooks/04_final_eval_and_shap.ipynb` pada **Google Colab** menggunakan split temporal murni (`Weeks 53–64`, `0%` duplikasi SHA-256 terhadap data latih/validasi):

| Model | Akurasi Test | Precision | Recall | Macro-F1 | ROC-AUC | PR-AUC | FPR | Ukuran Artefak |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Rule Heuristic (Baseline) | 0.5868 | 0.5083 | 0.9488 | 0.5653 | 0.7857 | 0.6663 | 0.6824 | 0.01 MB |
| Logistic Regression | 0.8414 | 0.9678 | 0.6498 | 0.8272 | 0.9585 | 0.9469 | 0.0161 | 0.07 MB |
| Random Forest (50K Subset) | 0.9582 | 0.9663 | 0.9346 | 0.9571 | 0.9931 | 0.9915 | 0.0242 | 22.58 MB |
| LightGBM Stage A (50K Subset) | 0.9626 | 0.9683 | 0.9431 | 0.9616 | 0.9947 | 0.9935 | 0.0229 | 3.24 MB |
| **LightGBM AppSentry (500K Full)** | **0.9777** | **0.9845** | **0.9629** | **0.9772** | **0.9976** | **0.9971** | **0.0113** | **12.07 MB** |

- **Confusion Matrix LightGBM AppSentry (`150.000` sampel):** `TN = 85.067`, `FP = 968`, `FN = 2.372`, `TP = 61.593`.
- **EMBER2024 Challenge Set (`6.315` sampel sulit / *evasive*):** Akurasi / Recall terukur **0.4421** (`44.21%`), menunjukkan batas jujur detektor statis terhadap biner yang dikemas (*packed*) atau disamarkan secara agresif.
- **Ablasi 4 Fitur Statis Utama:** Menghapus fitur `section` menurunkan akurasi dari `0.9777` menjadi `0.9573` (`-2.05%`), menghapus `imports` menurunkan ke `0.9624` (`-1.53%`), menghapus `authenticode` menurunkan ke `0.9724` (`-0.53%`), dan menghapus `pefilewarnings` menurunkan ke `0.9754` (`-0.23%`).

## 2. Evaluasi Biner Windows Bersih (28 Utilitas Resmi, 6 Penerbit)

- **Status:** Selesai (`28/28` valid, `0` error ekstraksi)
- **Skrip & Artefak:** `_tools/run_benign_pe_test.py` -> `stages/06_evaluation-study/output/benign_pe_results.json` (`2026-12-23`, dijalankan secara luring tanpa mengeksekusi berkas; berkas biner sementara dihapus setelah pemindaian dan tidak pernah disimpan di repositori).
- **Ringkasan Metrik:** **FPR lokal = `14,29%`** (`4/28` positif palsu *Risiko Tinggi*, `0` *Risiko Sedang*), **rata-rata waktu pemindaian = `4.403,0 ms`** per berkas (`2,85 s` untuk `NppExport.dll` 158 KB hingga `16,91 s` untuk `SumatraPDF-3.5.2-64.exe` 16,1 MB).
- **Perbaikan Teknis yang Ditemukan Selama Audit:** Menemukan dan memperbaiki bug pencocokan string label di `_tools/run_benign_pe_test.py` (`"high"`/`"medium"` -> `"RISIKO TINGGI"`/`"RISIKO SEDANG"`), serta mengatasi batas memori virtual Linux OpenBLAS pada berkas `>= 3,9 MB` (`OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, dan `RLIMIT_AS` `2 GB -> 4 GB`).

| Penerbit / Paket Resmi | Jumlah Berkas | Risiko Rendah | Risiko Sedang | Risiko Tinggi (FP) | Rentang Skor |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Microsoft Sysinternals | 6 | 6 | 0 | 0 (0,0%) | `0,0007`–`0,0129` |
| Notepad++ (v8.7.5 x64) | 6 | 6 | 0 | 0 (0,0%) | `0,0007`–`0,0358` |
| 7-Zip (v24.09 x64) | 5 | 5 | 0 | 0 (0,0%) | `0,0313`–`0,4356` |
| SumatraPDF (v3.5.2 x64) | 1 | 1 | 0 | 0 (0,0%) | `0,0175` |
| PuTTY (latest w64) | 6 | 5 | 0 | 1 (`PUTTY.EXE`) | `0,0106`–`0,5651` |
| SQLite Tools (3.49.1 x64) | 4 | 1 | 0 | 3 (`sqlite3.exe`, `sqlite3_rsync.exe`, `sqldiff.exe`) | `0,0865`–`0,9204` |
| **Total** | **28** | **24** | **0** | **4 (14,29%)** | `0,0007`–`0,9204` |

**Analisis jujur positif palsu:** Seluruh 18 berkas dari 4 penerbit (Microsoft Sysinternals, Notepad++, 7-Zip, SumatraPDF) mendapat skor *Risiko Rendah* (`0%` FP). Keempat positif palsu muncul pada utilitas baris perintah/jaringan *standalone* (`PUTTY.EXE`: `0,5651`, `sqlite3.exe`: `0,6740`, `sqlite3_rsync.exe`: `0,8031`, `sqldiff.exe`: `0,9204`), yang mencerminkan risiko *dual-use* dan ketiadaan tanda tangan digital pada biner CLI mandiri. Temuan ini menjadi dasar langsung rekomendasi *allowlist* penerbit tepercaya dan verifikasi sertifikat lokal pada `BAB 5.2`.

## 3. Studi Pemahaman Pengguna Non-Teknis (18 Responden)

- **Status:** Selesai (`n = 18`, melampaui target 10–15 responden dewasa)
- **Instrumen & Sumber Data:** Google Form anonim berbahasa Indonesia (~3 menit, `18/18` persetujuan *informed consent*) dengan desain perbandingan berpasangan (*within-subject*) antara keluaran teknis mentah dan laporan AppSentry pada 3 sampel EMBER2024 (`docs/study_samples/`). Ekstrak agregat terverifikasi tersimpan di `stages/06_evaluation-study/output/user_study_viewanalytics_raw.json` (ID Form `1Bwxk-sYmaytqzJn072vTTkcik4Kf_kzrJB3meyip1qE`, dikumpulkan `2026-12-22`) dan diolah oleh `_tools/analyze_user_study.py` menjadi `stages/06_evaluation-study/output/user_study_summary.json`. Data baris per peserta tetap tersimpan pada Google Sheet privat sehingga `docs/user_study_responses.csv` dibiarkan kosong (tanpa baris sintetis).

### 3.1 Profil Responden (`n = 18`)

| Peran / Profesi (`[role]`) | Jumlah | Persentase |
| :--- | :---: | :---: |
| Mahasiswa Non-IT | 8 | 44,4% |
| Karyawan Umum | 6 | 33,3% |
| Pemilik UMKM | 2 | 11,1% |
| Lainnya | 2 | 11,1% |
| Staf Admin / Kasir | 0 | 0,0% |
| **Total (Persetujuan Dewasa)** | **18** | **100,0%** |

Kelompok bidang usaha / aktivitas utama (`[sme_domain]`, 18 entri asli): **Jasa** (3), **Kuliner** (2), **Pendidikan** (2: `Pendidikan`, `Pendidikan `), **Usaha / Kreatif Lainnya** (2: `Distributor Rak Gudang`, `Fashion Design`), **Mahasiswa Non-IT / Umum** (3: `Mahasiswa`, `Mahasiswa Kedokteran`, `mahasiswa non it`), **Karyawan / Non-UMKM** (3: `Karyawan `, `Non UMKM`, `Non umkm`), serta **Latar Teknik / Lab** (3: `Asisten lab `, `Teknik Elektro`, `robotika`).

### 3.2 Ketepatan Keputusan pada 3 Skenario EMBER2024

| Skenario Uji | Skor Model AppSentry | Jawaban Tepat | Distribusi Pilihan Responden (`n = 18`) |
| :--- | :---: | :---: | :--- |
| **Sampel A — Risiko Rendah** (`ember2024_risiko_rendah.exe`) | 0,0% | **13/18 (72,2%)** | Pasang dari sumber resmi + antivirus aktif (13), Tunda & verifikasi pengembang (3), Jangan dipasang (2) |
| **Sampel B — Risiko Sedang** (`ember2024_risiko_sedang.exe`) | 48,5% | **17/18 (94,4%)** | Periksa ulang sumber & penerbit resmi (17), Hapus permanen (1), Langsung pasang tanpa cek (0) |
| **Sampel C — Risiko Tinggi** (`ember2024_risiko_tinggi.exe`) | 100,0% | **18/18 (100,0%)** | Jangan pasang/jalankan + unduh resmi & pindai antivirus (18) |
| **Akurasi Keputusan Keseluruhan** | — | **48/54 (88,9%)** | Rata-rata **2,67 / 3,00** keputusan tepat per responden |

Kehati-hatian ekstra pada Sampel A (5 responden memilih menunda atau tidak memasang) sejalan dengan munculnya indikator `2 peringatan parsing header` pada rincian Sampel A. Sementara itu, ketepatan `94,4%` pada Sampel B memvalidasi efektivitas zona tengah *Risiko Sedang* (`0,45 <= p < 0,50`).

### 3.3 Perbandingan Skala Likert (1–5) dan Preferensi Format

| Dimensi Evaluasi | Rata-rata (SD) | Median | Skor >= 4 | Selisih vs. Mentah | Distribusi (`1 / 2 / 3 / 4 / 5`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Keterpahaman — Laporan Teknis Mentah | 2,33 (1,14) | 2,5 | 3/18 (16,7%) | — | `6 / 3 / 6 / 3 / 0` |
| **Keterpahaman — AppSentry (ID)** | **3,56 (1,20)** | **3,5** | **9/18 (50,0%)** | **+1,22 (+52,4%)** | `1 / 2 / 6 / 4 / 5` |
| Kejelasan Tindakan — Laporan Teknis Mentah | 2,67 (1,08) | 3,0 | 5/18 (27,8%) | — | `3 / 5 / 5 / 5 / 0` |
| **Kejelasan Tindakan — AppSentry (ID)** | **3,39 (1,14)** | **3,5** | **9/18 (50,0%)** | **+0,72 (+27,0%)** | `1 / 3 / 5 / 6 / 3` |
| Keyakinan Keputusan (AppSentry) | 3,33 (0,77) | 3,0 | 7/18 (38,9%) | — | `0 / 2 / 9 / 6 / 1` |

- **Preferensi Format:** **13/18 responden (72,2%)** memilih **AppSentry**, sedangkan **5/18 responden (27,8%)** memilih format **Raw** (selaras dengan keberadaan subkelompok berlatar teknik: Teknik Elektro, robotika, dan asisten laboratorium).

### 3.4 Masukan Kualitatif Responden (4 Komentar Substantif dari 5 Isian Opsional)

1. *"buat laporan menggunakan bahasa sehari2 dengan penjelasan yang lebih rinci supaya pengguna awam lebih mudah membaca laporan"*
2. *"Format dibuat lebih dan diberi warna2"* (Google Form menampilkan teks polos tanpa lencana warna HTML/Streamlit, mengonfirmasi relevansi kode warna visual pada aplikasi asli).
3. *"Buat lebih sederhana, prioritaskan risiko, riwayat pemeriksaan dan monitoring"*
4. *"jaga link agar tidak mudah terkontaminasi terpercaya"*

*(1 isian opsional lainnya berupa tanda `"-"`.)*

## 4. Umpan Balik Kualitatif Uji Coba Langsung Purwarupa (5 Penguji)

Dicatat terpisah dari kuesioner Google Forms (`n = 18`) karena menilai pengalaman instalasi dan pemakaian aplikasi AppSentry secara langsung (difasilitasi Nathan, `2026-12-22`):

| Penguji | Ringkasan Umpan Balik Asli | Tema Utama |
| :--- | :--- | :--- |
| **Michael** | Setup Git/Python agak susah bagi pengguna non-komputer, ukuran unggah kurang besar, selain itu bagus | Setup teknis, batas `50 MB` |
| **Hugo** | Pemakaian harian agak repot karena harus membuka aplikasi manual, namun berpotensi berguna bagi developer | Alur harian manual |
| **Devon** | Setup rumit bagi yang tidak paham komputer, berguna bagi pengguna yang sering mengunduh dari Google | Setup teknis, manfaat nyata |
| **Joel** | Menarik untuk mengecek unduhan dari situs meragukan, namun batas ukuran file terlalu kecil untuk gim besar | Batas `50 MB`, manfaat nyata |
| **Anto** | Laporan pemindaian cukup jelas dan mudah dibaca, batas unggah terasa kecil, berguna untuk keseharian | Keterbacaan laporan, batas `50 MB` |

**Sintesis temuan (`n = 5`):** `3/5` penguji menyoroti batas unggah `50 MB` terasa sempit untuk *installer* gim atau aplikasi besar, `2/5` menilai setup Git dan Python menyulitkan pengguna awam, `1/5` mencatat pembukaan aplikasi manual menambah gesekan harian, sementara `5/5` menilai purwarupa berguna (Anto secara khusus menyebut laporan cukup jelas dibaca). Ketiga kendala ini masuk langsung ke rencana pengembangan (`BAB 5.2`).
