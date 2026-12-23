# Cheat Sheet Presentasi AppSentry (Review Cepat Sebelum Maju)

Panduan belajar satu file untuk presentasi besok (Kelompok 2, Kelas LA07, COMP6065001 Artificial Intelligence). Semua analogi, istilah teknis, angka eksperimen, skrip demo Linux, dan jawaban Q&A dari sesi diskusi sudah dirangkum di sini.

---

## 1. Pitch 30 Detik & Konteks Proyek

**→ AppSentry itu apa?** Pemindai risiko *malware* **100% offline** untuk file *installer* Windows (`.exe` / `.dll`) yang menjelaskan alasan risikonya dalam **Bahasa Indonesia sederhana**, sebelum pengguna mengklik *install*.

**→ Masalah nyatanya:** UMKM di Indonesia memakai aplikasi kasir, akuntansi, PDF, dan pajak tanpa tim IT keamanan khusus (**OECD, 2021**). Di sisi lain, **BSSN (2025)** mencatat **330.527.636 anomali trafik siber** di Indonesia sepanjang 2024 (**514.508 *ransomware*** dan **26.771.610 *phishing***). Mengunggah *installer* internal ke *cloud* seperti VirusTotal berisiko membocorkan konfigurasi usaha, sedangkan peringatan antivirus biasa penuh istilah teknis berbahasa Inggris.

**→ Peta rubrik:** **SDG 9** (*Industry, Innovation and Infrastructure*), **AoL Problem v** (hambatan adopsi teknologi pada UMKM), purwarupa **PKM-KC**.

---

## 2. AppSentry vs. Antivirus (Windows Defender / McAfee) & Static vs. Dynamic

**→ Koreksi penting biar aman saat ditanya dosen:** Antivirus modern seperti Windows Defender atau McAfee **tidak cuma aktif saat program sudah jalan**. Mereka memakai gabungan **static** (*signature* sidik jari virus lama) + **dynamic real-time** (mengawasi program saat berjalan di kernel Windows) + sering mengirim sampel asing ke **cloud sandbox** vendor.

**→ Static Analysis (AppSentry): baca tanpa menjalankan.** AppSentry memeriksa struktur file `.exe`/`.dll` seperti **mesin X-ray koper atau membaca cetak biru rumah** tanpa pernah mengeksekusinya. Super cepat (`0,039 ms` inferensi), ringan, aman karena *malware* tidak pernah hidup, dan **100% offline**. Kekurangannya: jika *malware* dibungkus *packer*/enkripsi berat, kode aslinya baru terbuka saat jalan.

**→ Dynamic Analysis (Sandbox / runtime): jalankan lalu awasi.** File benar-benar dieksekusi di ruang isolasi untuk melihat aksinya (mengenkripsi dokumen, ubah Registry, kontak server asing). Bisa membongkar *malware* terenkripsi, tapi berat, lambat, sering butuh *cloud sandbox*, dan *malware* canggih bisa berpura-pura aman saat sadar sedang diawasi.

**→ 3 beda utama AppSentry dibanding Antivirus biasa:**
1. **Privasi 100% offline:** nol unggahan file usaha, nol telemetri ke *cloud*.
2. **Explainable AI berbahasa Indonesia:** bukan kode kriptik seperti `Trojan:Win32/Wacatac.B!ml`, tapi alasan risiko berbasis **TreeSHAP** + bukti nyata file + 3 langkah tindakan dalam Bahasa Indonesia (ekspor HTML/PDF).
3. **Zona tengah untuk aplikasi UMKM lokal:** zona **Risiko Sedang (`0,45` sampai `< 0,50`)** mencegah aplikasi kasir lokal tanpa sertifikat digital mahal langsung diblokir.

**→ Kalimat pamungkas buat dosen:** *"Antivirus tetap jadi satpam real-time saat program berjalan, sementara AppSentry adalah mesin X-ray offline dan penerjemah Bahasa Indonesia di pintu depan supaya pemilik UMKM paham risikonya sebelum klik install."*

---

## 3. Apakah LightGBM Itu AI-nya & Siapa yang Menulis Teks Penjelasan?

**→ Ya, LightGBM adalah AI-nya, tapi LightGBM TIDAK menulis teks.** Model ini hanya menerima `2.568` angka fitur dan mengeluarkan **2 jenis angka**:
1. **Probabilitas risiko** (`0,00` sampai `1,00`, misalnya `0,96` -> Risiko Tinggi).
2. **Angka TreeSHAP** (`pred_contrib=True`) yang mengukur seberapa besar tiap fitur mendorong skor naik (berbahaya) atau turun (aman).

**→ Siapa yang menulis penjelasan Bahasa Indonesia?** Kode Python deterministik di [explainer.py](../src/appsentry/explainer.py) (pemetaan/template, **bukan LLM/ChatGPT**). Caranya: ambil **3 kelompok TreeSHAP terbesar** dari LightGBM + gabungkan dengan **fakta asli parser PE** (tidak ada tanda tangan digital, entropi tinggi, impor API sensitif) -> rangkai menjadi kalimat Bahasa Indonesia dan 3 saran tindakan. Hasilnya **100% offline, gratis, instan, dan mustahil berhalusinasi**.

---

## 4. Cara Kerja LightGBM, Histogram, Leaf-wise & Early Stopping

**→ 1. Decision Tree (Pohon Keputusan):** Seperti game *Akinator* pakai pertanyaan YA/TIDAK (contoh: *"Entropi > 7,2?"*). Di ujung daun (*leaf*) keluar skor kecil `+` (mengarah ke *malware*) atau `-` (mengarah ke aman).

**→ 2. Gradient Boosting (Belajar Berurutan Tutup Kesalahan):** Tidak bikin ratusan pohon terpisah seperti Random Forest, melainkan berurutan: **Pohon #1** nebak -> **Pohon #2** khusus memperbaiki sisa kesalahan Pohon #1 -> **Pohon #3** memperbaiki sisa kesalahan gabungan -> terus sampai **Pohon #875**. Skor akhir file adalah gabungan dari `875` pohon tersebut.

**→ 3. Histogram (256 keranjang):** Di `500.000` file ada ratusan ribu nilai desimal berbeda. Daripada dicek satu-satu, angka yang berdekatan dikelompokkan ke **256 keranjang (*bins*)** dulu (seperti rentang nilai ujian). Komputer cukup mencari batas dari 256 keranjang, jauh lebih cepat dan hemat RAM.

**→ 4. Leaf-wise (fokus ke 1 cabang paling salah):**

```text
Level-wise (pohon biasa: boros, semua lantai dibelah rata)
        [A]
       /   \
     [B]   [C]
    /  \   /  \
  [D] [E] [F] [G]   <- semua cabang dibelah rata dulu

Leaf-wise (LightGBM: fokus ke 1 daun yang error-nya paling besar)
        [A]
       /   \
     [B]   [C]      <- C sudah akurat, dibiarkan
    /  \
  [D] [E]           <- B paling banyak salah, jadi B yang dibelah
      /  \
    [F]  [G]        <- lanjut belah E saja yang masih salah
```

**→ Analogi singkat:** Kalau kamu lemah di Bab 3 saja, *level-wise* memaksa mengulang Bab 1 sampai 4 rata semua, sedangkan **leaf-wise langsung fokus menambal Bab 3**. Hasilnya model akurat (`97,77%`), super cepat (`0,039 ms/file`), tapi ukurannya cuma **`12,07 MB`** (separuh Random Forest `22,58 MB`).

**→ 5. Early Stopping (iterasi `875`):** Rem otomatis saat latihan. Begitu nilai tryout (validasi) berhenti membaik, latihan langsung berhenti di pohon ke-`875` supaya model tidak menghafal buta (*overfitting*).

**→ Kalimat 10 detik untuk dosen:** *"Histogram mengelompokkan nilai fitur ke 256 keranjang supaya pencariannya cepat, sedangkan leaf-wise cuma membelah cabang pohon yang error-nya paling besar, sehingga LightGBM lebih akurat (`97,77%`) dan lebih ramping (`12,07 MB`) dibanding Random Forest (`22,58 MB`)."*

---

## 5. Uji Masa Depan (Temporal Split), Data Leakage & `0%` Duplikasi SHA-256

**→ Arti Week 1 sampai Week 64:** Dataset **EMBER2024** (**Joyce et al., KDD 2025**) mencatat jutaan file Windows selama **64 minggu berturut-turut** (~15 bulan) dari waktu pertama kali ditemukan. **Week 1** paling lama, **Week 64** paling baru.

**→ Pembagian 3 periode waktu (Temporal Split):**
1. **Latih / Train (`Week 1 sampai 44`, `500.000` file, `45,45%` malware):** buku pelajaran dari masa lalu.
2. **Validasi / Val (`Week 45 sampai 52`, `100.000` file, `45,37%` malware):** tryout untuk *early stopping* (`iterasi 875`) dan kalibrasi ambang (`0,45` dan `0,50`).
3. **Uji Masa Depan / Test (`Week 53 sampai 64`, `150.000` file, `42,64%` malware):** ujian akhir pakai file baru yang muncul **setelah** masa belajar selesai.

**→ Data Leakage (bocor soal ujian):** Jika data diacak (*random split*), *malware* dari keluarga dan minggu yang sama bisa masuk ke data latih sekaligus uji, membuat akurasi tinggi palsu karena AI cuma menghafal kembarannya.

**→ SHA-256 (`0%` duplikasi):** Sidik jari digital unik tiap file (kode 64 karakter). Walau nama file diganti dari `virus.exe` ke `kasir.exe`, SHA-256-nya tetap sama persis. Kita cek irisan SHA-256 antar Train, Val, Test, dan Challenge Set hasilnya **`0%`** (bukti matematis tidak ada file ujian yang bocor ke data latih).

---

## 6. Confusion Matrix (`TP/TN/FP/FN`), Accuracy, Precision, Recall, FPR, FNR, AUC

Tabel 2x2 pada **`150.000` file uji masa depan** (**Positif = Malware**, **Negatif = Aman**):

| Kenyataan \ Tebakan AI | AI tebak **Aman** (Negatif) | AI tebak **Malware** (Positif) |
| :--- | :--- | :--- |
| **Aslinya Aman** (`86.035` file) | **TN = `85.067`** (Benar!) | **FP = `968`** (Salah tuduh) |
| **Aslinya Malware** (`63.965` file) | **FN = `2.372`** (Virus lolos) | **TP = `61.593`** (Benar!) |

**→ Cara hafal 2 hurufnya:** Huruf **kedua** (`P`/`N`) = tebakan AI (*Positive* = virus, *Negative* = aman). Huruf **pertama** (`T`/`F`) = apakah tebakan AI benar (*True*) atau salah (*False*).

**→ Rumus & arti singkat:**
- **Accuracy (`97,77%`):** `(85.067 + 61.593) / 150.000` -> total tebakan benar.
- **Precision (`98,45%`):** saat AppSentry bilang "berbahaya", seberapa sering memang benar *malware* (jarang salah tuduh).
- **Recall (`96,29%`):** dari semua *malware* asli (`63.965`), berapa persen yang ketangkap (`Recall + FNR = 100%`).
- **FPR (`1,13%`):** `968 / 86.035` -> persentase file aman yang kena **salah tuduh / alarm palsu** (makin kecil makin bagus).
- **FNR (`3,71%`):** `2.372 / 63.965` -> persentase *malware* yang **lolos**.
- **ROC-AUC (`0,9976`) & PR-AUC (`0,9971`):** nilai rapor `0` sampai `1` untuk kemampuan memisahkan kelas aman vs. berbahaya di semua ambang (`0,5` = tebak koin, `1,0` = sempurna).

**→ 1 kalimat untuk Slide 8:** *"Dari 150.000 file uji masa depan, AppSentry menebak benar 146.660 file (`97,77%`), cuma salah tuduh `1,13%` pada file aman, dan meloloskan `3,71%` malware, sehingga posisinya tetap pelengkap Windows Defender."*

---

## 7. Uji Ablasi (Zero-Masking) & TreeSHAP (XAI)

**→ Apa itu Uji Ablasi?** Eksperimen "copot satu bagian, lihat efeknya". Satu kelompok fitur kita **nol-kan semua angkanya** (*zero-masking*), lalu kita uji ulang `150.000` file yang sama. **Yang turun adalah AKURASI model** (dari basis **`97,77%`**):
- Tutup **`section`** -> turun **`-2,05%`** (ke `95,72%`, ~`3.073` file tambahan salah).
- Tutup **`imports`** -> turun **`-1,53%`** (ke `96,24%`, ~`2.301` file tambahan salah).
- Tutup **`authenticode`** -> turun **`-0,53%`** (ke `97,24%`).
- Tutup **`pefilewarnings`** -> turun **`-0,23%`** (ke `97,54%`).

**→ Apa artinya?** Makin anjlok akurasinya saat dimatikan, makin penting kelompok fitur itu bagi keputusan AI. Ini membuktikan LightGBM benar-benar membaca ciri teknis PE, bukan menebak hoki.

**→ TreeSHAP:** Perhitungan matematis eksak bawaan LightGBM untuk mengetahui fitur mana yang paling mendorong skor risiko naik atau turun **pada file yang sedang dipindai**. Nilai dari `2.568` fitur dijumlahkan ke **12 grup**, lalu 3 terbesarnya dijelaskan ke pengguna.

---

## 8. Recall Challenge Set (`44,21%`) & Batas Analisis Statis

**→ Maksudnya:** **Recall** = persentase *malware* yang berhasil ditangkap. **Challenge Set** = paket uji khusus EMBER2024 berisi **`6.315` file yang semuanya 100% *malware* evasif** (dibungkus *packer*/enkripsi berat agar terlihat seperti file aman).

**→ Kenapa turun dari `96,29%` ke `44,21%`?** Karena kode berbahaya aslinya tersembunyi di balik kompresi/enkripsi dan baru terbuka saat dijalankan di memori. Analisis statis tanpa *sandbox* memang punya batas ini. Karena itu kita menampilkan angka ini secara jujur, memberi peringatan saat entropi *section* tinggi, dan memosisikan AppSentry sebagai penyaring awal (bukan pengganti Windows Defender).

---

## 9. Glosarium Singkat PE & Pengaman Aplikasi

- **PE (*Portable Executable*):** format standar file aplikasi Windows (`.exe` / `.dll`), berisi `2.568` fitur *thrember* v3 di `12` grup (`imports`: `1.282`, `histogram`: `256`, `byteentropy`: `256`, `section`: `224`, `strings`: `177`, `exports`: `129`, `pefilewarnings`: `88`, `header`: `74`, `datadirectories`: `34`, `richheader`: `33`, `authenticode`: `8`, `general`: `7`).
- **Header:** sampul/identitas file (waktu kompilasi, arsitektur 32/64-bit).
- **Section:** "ruangan" di dalam file tempat kode dan data disimpan.
- **Entropy (`0–8`):** tingkat keacakan data. File normal lebih teratur; file terenkripsi/*packed* entropinya tinggi mendekati `8`.
- **Imports:** daftar fungsi Windows API yang diminta file (akses jaringan, Registry, file).
- **Authenticode:** tanda tangan digital resmi dari pembuat aplikasi.
- **Packer / Evasif:** pembungkus/pengacak file agar isinya tidak terbaca dari luar.
- **Threshold Calibration:** pembagian skor validasi menjadi 3 tingkat risiko: **`< 0,45` Rendah**, **`0,45` sampai `< 0,50` Sedang / Perlu Verifikasi**, **`>= 0,50` Tinggi**.
- **Subprocess Isolation:** pembacaan `.exe`/`.dll` dipisah ke proses pekerja kecil sementara dengan batas **`50 MB`**, timeout **`25 detik`**, **akses internet diblokir**, dan **file sementara langsung dihapus** agar aplikasi utama tidak ikut *crash* bila file rusak/berbahaya.

---

## 10. Cheat Sheet Semua Angka Penting

### A. Perbandingan 5 Model (`150.000` Sampel Uji Temporal)

| Model | Akurasi | Precision | Recall | ROC-AUC | FPR | Ukuran |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Rule Heuristic (Baseline) | 58,68% | 50,83% | 94,88% | 0,7857 | 68,24% | 0,01 MB |
| Logistic Regression | 84,14% | 96,78% | 64,98% | 0,9585 | 1,61% | 0,07 MB |
| Random Forest (50K) | 95,82% | 96,63% | 93,46% | 0,9931 | 2,42% | 22,58 MB |
| LightGBM Stage A (50K) | 96,26% | 96,83% | 94,31% | 0,9947 | 2,29% | 3,24 MB |
| **LightGBM AppSentry (500K)** | **97,77%** | **98,45%** | **96,29%** | **0,9976** | **1,13%** | **12,07 MB** |

*(Target minimal rubrik: **85%**. PR-AUC LightGBM 500K: **0,9971**, FNR: **3,71%**, Macro-F1: **0,9772**, inferensi: **0,039 ms/file**, iterasi early stopping: **875**.)*

### B. Studi Pemahaman Pengguna Google Forms (`n = 18`, 100% persetujuan)

- **Profil:** `8` mahasiswa non-IT, `6` karyawan umum, `2` pemilik UMKM, `2` lainnya (termasuk 3 responden berlatar teknik/lab: Teknik Elektro, robotika, asisten lab).
- **Akurasi keputusan:** **`48/54` (`88,9%`)** keseluruhan -> Risiko Tinggi **`100%` (`18/18`)**, Risiko Sedang **`94,4%` (`17/18`)**, Risiko Rendah **`72,2%` (`13/18`)**.
- **Keterpahaman (skala 1–5):** **`2,33` -> `3,56`** (**`+1,22` / `+52,4%`**; skor `>= 4` naik `16,7%` -> `50,0%`).
- **Kejelasan tindakan (skala 1–5):** **`2,67` -> `3,39`** (**`+0,72` / `+27,0%`**; skor `>= 4` naik `27,8%` -> `50,0%`).
- **Keyakinan keputusan:** **`3,33 / 5,00`** (SD `0,77`).
- **Preferensi format:** **`13/18` (`72,2%`)** memilih AppSentry vs. `5/18` (`27,8%`) format mentah.

### C. Review Uji Coba Langsung Purwarupa (`n = 5` penguji, terpisah dari Google Forms)

Difasilitasi Nathan (`2026-12-22`), menguji instalasi dan pemakaian langsung:
- **Michael:** setup Git/Python agak susah untuk non-IT, batas unggah kurang besar, selain itu keren.
- **Hugo:** pemakaian harian agak repot karena harus buka aplikasi manual, berpotensi berguna untuk *developer*.
- **Devon:** setup rumit bagi awam, berguna untuk yang sering unduh file dari Google.
- **Joel:** keren untuk cek file dari situs meragukan, tapi batas `50 MB` terlalu kecil untuk gim besar.
- **Anto:** laporan pemindaian cukup jelas dan mudah dibaca, batas unggah terasa kecil, cukup berguna untuk keseharian.
- **Ringkasan:** **`3/5`** soroti batas `50 MB`, **`2/5`** soroti setup Git/Python, **`1/5`** soroti alur buka manual harian, **`5/5`** nilai berguna.

### D. Uji Biner Windows Bersih Resmi (`28/28` berkas, `6` penerbit, `0` error)

- **Ringkasan:** **`24/28` *Risiko Rendah***, **`0` *Risiko Sedang***, **`4/28` *Risiko Tinggi* (FP)** -> **FPR lokal `14,29%`**, rata-rata **`4.403,0 ms`/berkas** (`2,85 s`–`16,91 s`).
- **0% FP (`18/18`):** Microsoft Sysinternals (`6/6`, `0,0007`–`0,0129`), Notepad++ (`6/6`, `0,0007`–`0,0358`), 7-Zip (`5/5`, `0,0313`–`0,4356`), SumatraPDF (`1/1`, `0,0175`).
- **4 FP (utilitas CLI/*dual-use*):** `PUTTY.EXE` (`0,5651`), `sqlite3.exe` (`0,6740`), `sqlite3_rsync.exe` (`0,8031`), `sqldiff.exe` (`0,9204`). *(Bug `run_benign_pe_test.py` dan limit OpenBLAS 2 GB -> 4 GB sudah diperbaiki saat audit.)*

---

## 11. Peta Slide 1–13 & Demo Langsung di Arch Linux (60–90 Detik)

- **Slide 1:** Cover, pitch 1 kalimat, SDG 9 poin v, Kelompok 2 LA07.
- **Slide 2:** Latar belakang UMKM (OECD 2021, BSSN 2025 `330,5 juta` anomali).
- **Slide 3:** 3 rumusan masalah + 3 tujuan proyek.
- **Slide 4:** Solusi 3 tahap terisolasi + analogi X-ray vs. antivirus.
- **Slide 5:** Keterbaruan (*novelty*): offline, tanpa LLM, 3 zona risiko, Safe Demo Mode.
- **Slide 6:** Metodologi: Temporal Split (`500K/100K/150K`), `0%` SHA-256, 4 algoritma di Colab.
- **Slide 7:** Tabel hasil 5 model (**LightGBM 500K: `97,77%`, `12,07 MB`**).
- **Slide 8:** Kurva ROC (`0,9976`) & Confusion Matrix (`968` FP, `2.372` FN).
- **Slide 9:** Uji ablasi (`section -2,05%`, `imports -1,53%`) & TreeSHAP.
- **Slide 10:** Challenge Set (`44,21%`) & batas analisis statis.
- **Slide 11:** Purwarupa (`18/18` pytest, `49/49` tautan), `n = 18` survei, uji `28/28` PE bersih (`FPR 14,29%`, `4.403,0 ms`).
- **Slide 12:** Testimoni 5 penguji langsung (`Michael, Hugo, Devon, Joel, Anto`: `3/5` batas `50 MB`, `2/5` setup, `1/5` buka manual) + rencana `BAB 5.2`.
- **Slide 13:** Kesimpulan, kontribusi `50% / 25% / 25%` (PR #1 Nathan + 5 penguji), Q&A.

**→ Cara demo di laptop Arch Linux:**
AppSentry memindai file **Windows PE** (`.exe`/`.dll`), tapi **aplikasinya sendiri murni Python sehingga jalan lintas OS (Linux, macOS, Windows)**.
1. Jalankan `.venv/bin/streamlit run app/streamlit_app.py` (buka `http://localhost:8501`).
2. **0–15 detik:** tunjukkan lencana **offline** (tanpa internet, tanpa unggah, isolasi `25 detik`).
3. **15–40 detik:** buka **Mode Demo Aman** -> jalankan **Risiko Tinggi** (`demo_high_risk.json`, skor `>= 0,50`) -> baca 3 langkah Bahasa Indonesia.
4. **40–65 detik:** sorot grafik **TreeSHAP** & tabel indikator teknis (tanda tangan, entropi, API impor).
5. **65–85 detik:** ganti ke **Risiko Rendah** (`demo_low_risk.json`, `< 0,45`), klik **Unduh Laporan HTML/PDF**, dan tunjukkan **Riwayat SQLite** opsional. *(Opsional live drop: `/tmp/appsentry_demo_pes/procexp64.exe` atau `7zFM.exe` — keduanya verified Risiko Rendah!)*

---

## 12. Saku Jawaban Q&A Dosen

**→ "Kenapa tidak pakai Deep Learning / CNN?"** Di data tabular jarang `2.568` fitur, LightGBM lebih akurat, cuma **`12,07 MB`**, inferensi **`0,039 ms/file`** di CPU laptop biasa, dan mendukung **TreeSHAP eksak bawaan**.

**→ "Kalian download model siap pakai?"** **Tidak.** `100%` model dilatih dari awal di notebook Colab (`01` sampai `04`), nol pemanggilan `thrember.download_models()`.

**→ "Kenapa tidak pakai ChatGPT/LLM untuk menulis laporan?"** LLM butuh internet (merusak jaminan offline/privasi), berbayar, dan bisa berhalusinasi. Pemetaan TreeSHAP Python kami **100% offline, gratis, dan deterministik**.

**→ "Akurasi `97,77%` dijamin sama di dunia nyata?"** **Tidak.** Dua keterbatasan jujur: di *Challenge Set* (*malware* evasif/*packed*) recall turun ke **`44,21%`**, dan pada uji lokal `28` utilitas Windows bersih resmi tercatat **FPR `14,29%`** (`18/18` berkas Sysinternals/Notepad++/7-Zip/SumatraPDF `0%` FP; 4 FP berasal dari utilitas CLI *standalone* seperti `PUTTY.EXE` dan 3 biner SQLite tak bertanda tangan). Karena itu AppSentry adalah penyaring pra-instalasi pelengkap Windows Defender, dan *allowlist* penerbit menjadi prioritas `BAB 5.2`.

**→ "Kenapa `27,8%` (`5/18`) responden memilih format mentah?"** Ada `3` responden berlatar teknik/lab (Teknik Elektro, robotika, asisten lab) yang terbiasa membaca angka probabilitas dan *SHAP*, ditambah Google Forms hanya menampilkan teks polos tanpa lencana warna visual seperti di aplikasi asli.

**→ "Kenapa batas upload cuma `50 MB` dan setup pakai Git/Python?"** Diakui jujur dari review `5` penguji langsung (`3/5` soroti `50 MB`, `2/5` soroti setup teknis, `1/5` soroti alur buka manual). `50 MB` adalah batas aman purwarupa agar RAM dan timeout `25 detik` tetap terjaga. Pengembangan berikutnya (`BAB 5.2`) adalah **installer Windows satu klik**, **pemindaian *path* lokal** tanpa batas unggah browser, dan **klik-kanan (*context menu*)**.

**→ "Pembagian kerja tim & batas AI?"** **Timothy (`50%`)**: arsitektur, notebook Colab & model LightGBM/TreeSHAP, pipeline isolasi PE, Streamlit, laporan akhir, PPT. **Nathan (`25%`)**: PR #1 perbaikan kompatibilitas Windows (`.gitattributes` & `src/appsentry/extractor.py`), review langsung `5` penguji, SDG 9, tinjauan metrik, uji biner bersih, Q&A. **Cornelius (`25%`)**: UX UMKM, fasilitasi studi `18` responden, video demo, penyampaian. **Generative AI:** *Partial Use* **`<= 50%`** (tercatat ~`35–40%` di [AI_USAGE_LOG.md](AI_USAGE_LOG.md)), semua pelatihan dan metrik diverifikasi manusia.
