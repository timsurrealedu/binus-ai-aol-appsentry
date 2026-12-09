# Stage 06 — Evaluasi Kuantitatif & Studi Pengguna

## 1. Evaluasi Kuantitatif Temporal (EMBER2024 Untouched Test Set: 150.000 Sampel)

Seluruh metrik berikut berasal langsung dari eksekusi `notebooks/04_final_eval_and_shap.ipynb` pada **Google Colab Ultra** menggunakan split temporal murni (`Weeks 53–64`, `0%` duplikasi SHA-256 terhadap data latih/validasi):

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

## 2. Evaluasi Biner Windows Bersih (20–30 Aplikasi UMKM / Utilitas)

- **Status:** `[MENUNGGU DATA NYATA]`
- **Skrip Eksekusi Siap Pakai:** `.venv/bin/python _tools/run_benign_pe_test.py --input-dir <folder_pe_bersih>`
- **Output Target:** `stages/06_evaluation-study/output/benign_pe_results.json` (mengukur False Positive Rate lokal dan rata-rata latensi milidetik per berkas).

## 3. Studi Pemahaman Pengguna Non-Teknis (10–15 Responden)

- **Status:** `[MENUNGGU DATA NYATA]`
- **Sampel Studi Tersedia:** `docs/study_samples/` (`sample_a_low.html`, `sample_b_medium.html`, `sample_c_high.html` beserta pasangan metrik mentah `raw_*.txt`) hasil ekspor `_tools/export_study_samples.py`.
- **Kuesioner & Skrip Analisis:** Isi `docs/user_study_responses.csv` lalu jalankan `.venv/bin/python _tools/analyze_user_study.py` untuk menghasilkan `stages/06_evaluation-study/output/user_study_summary.json`.
