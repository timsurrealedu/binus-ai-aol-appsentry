# Script Presentasi Lengkap AppSentry (Slide 1 sampai 13)

Dokumen ini adalah naskah siap baca dalam Bahasa Indonesia untuk presentasi **AppSentry** (Kelompok 2, Kelas LA07, mata kuliah COMP6065001 Artificial Intelligence, skema PKM-KC, SDG 9 Poin v). Semua angka, istilah, dan alur visual sudah disesuaikan dengan `docs/Group2_AppSentry_Presentation.pptx` (13 slide) serta `docs/DEMO_SCRIPT_60_90S.md`.

## Panduan Cepat Presentasi

- **Total durasi:** sekitar **10 sampai 12 menit** (presentasi Slide 1 sampai 13 sekitar **9 sampai 10 menit**, ditambah live demo **60 sampai 90 detik** di Slide 11).
- **Sudut pandang naskah:** ditulis memakai kata **"kami"** sehingga mulus dibaca **solo** maupun **estafet 3 orang** tanpa perlu mengubah kalimat.
- **Catatan pembuka:** Slide 1 adalah sampul Open Horizon (dua lingkaran dekoratif di kanan atas, tanpa video tertanam). Jika ingin menampilkan video ringkas 24,5 detik sebagai cadangan, putar file terpisah `docs/Group2_AppSentry_Demo.mp4` di Slide 11 atau setelah Q&A.
- **Catatan pembagian peran:** saran di bawah ini opsional dan bisa disesuaikan di hari H sesuai peran kontribusi (Timothy 50%, Nathan 25%, Cornelius 25%).

| Bagian | Slide | Estimasi Durasi | Saran Pembicara |
| :--- | :--- | :---: | :--- |
| Pembukaan, Masalah & Tujuan | Slide 1 sampai 3 | ~2 menit 10 detik | Cornelius / Timothy |
| Solusi, Keterbaruan & Metodologi | Slide 4 sampai 6 | ~2 menit 45 detik | Timothy |
| Hasil, Evaluasi, XAI & Batas Statis | Slide 7 sampai 10 | ~3 menit 15 detik | Nathan / Timothy |
| Purwarupa, Validasi, Testimoni, Live Demo & Penutup | Slide 11 sampai 13 | ~3 menit + 60–90s demo | Timothy, Cornelius & Nathan |

---

## Slide 1: AppSentry: Pemindai risiko malware PE luring dengan penjelasan Bahasa Indonesia

- **Durasi target:** ~35 detik
- **Saran pembicara:** Cornelius / Timothy
- **Yang ditunjuk di layar:** Judul utama **AppSentry**, subjudul manfaat UMKM, lalu blok metadata di bagian bawah (Skema PKM-KC & SDG 9, Kelompok 2 LA07, dan mata kuliah).

### Naskah Lengkap (Siap Baca)

"Selamat pagi/siang Bapak/Ibu dosen dan teman-teman semuanya. Hari ini kami dari **Kelompok 2, kelas LA07**, ingin mempresentasikan proyek kami yang berjudul **AppSentry: Pemindai risiko malware PE luring dengan penjelasan Bahasa Indonesia**.

Secara singkat, AppSentry adalah alat pemindai risiko *malware* **100% offline** untuk berkas *installer* Windows (`.exe` dan `.dll`) yang menjelaskan hasil pemeriksaan dalam Bahasa Indonesia sederhana. Bayangkan AppSentry seperti **mesin X-ray sekaligus penerjemah di pintu depan** sebelum pemilik UMKM mengklik *install*, sehingga tidak ada file yang perlu diunggah ke internet dan tidak ada istilah teknis yang membingungkan.

Proyek ini kami rancang dalam skema **PKM-KC Karsa Cipta** untuk mendukung **SDG 9 poin v**, yaitu mengatasi hambatan adopsi teknologi pada UMKM. Kelompok kami beranggotakan saya **Timothy S. Darmawan**, bersama **Nathan J. A. Kurniawan** dan **Cornelius N. Bedu**."

- **Transisi ke Slide 2:** "Untuk memulai, mari kita lihat mengapa masalah keamanan *installer* ini benar-benar mendesak bagi UMKM di Indonesia."
- **Tips penyampaian:** Ucapkan analogi "mesin X-ray dan penerjemah di pintu depan" dengan tempo sedikit pelan karena kalimat ini langsung menempel di ingatan dosen.

---

## Slide 2: Latar belakang: risiko malware bagi UMKM Indonesia

- **Durasi target:** ~50 detik
- **Saran pembicara:** Cornelius / Timothy
- **Yang ditunjuk di layar:** Tiga poin masalah bernomor (1, 2, 3), kartu angka besar **330,5 juta** (BSSN, 2025), dan kotak **SDG 9 (Poin v)** di kanan bawah.

### Naskah Lengkap (Siap Baca)

"Di lapangan, UMKM di Indonesia makin bergantung pada aplikasi kasir, akuntansi, PDF, dan pajak. Masalahnya, menurut laporan **OECD 2021**, hampir seluruh usaha kecil mengunduh dan memasang aplikasi pihak ketiga ini **tanpa tim keamanan IT khusus** karena keterbatasan biaya.

Padahal ancaman sibernya nyata. Di sisi kanan layar, data **BSSN 2025** mencatat **330,5 juta** anomali trafik siber sepanjang tahun 2024 di Indonesia, tepatnya **330.527.636** anomali, termasuk **514.508 aktivitas *ransomware*** dan **26,7 juta *phishing***.

Ketika pemilik UMKM ingin memeriksa sebuah *installer*, dua pilihan yang umum saat ini sama-sama punya dilema. Pertama, layanan *cloud* seperti **VirusTotal** berisiko membocorkan konfigurasi atau aset internal usaha karena file harus diunggah ke server luar. Kedua, peringatan **antivirus konvensional** penuh istilah teknis berbahasa Inggris sehingga pengguna nonteknis tetap tidak tahu apakah file tersebut aman dipasang atau tidak. Inilah alasan kami menyasar **SDG 9 poin v**: menurunkan hambatan adopsi teknologi lewat pemindai pra-instalasi yang **100% luring dan gratis**."

- **Transisi ke Slide 3:** "Dari masalah nyata tersebut, kami merumuskan tiga pertanyaan riset dan tiga tujuan proyek yang terukur."
- **Tips penyampaian:** Tekankan kontras dua pilihan lama ("bocor ke cloud" vs "bahasa teknis yang membingungkan") agar kebutuhan AppSentry terasa jelas.

---

## Slide 3: Rumusan masalah dan tujuan proyek AppSentry

- **Durasi target:** ~45 detik
- **Saran pembicara:** Cornelius / Timothy
- **Yang ditunjuk di layar:** Kolom kiri **Rumusan masalah** (1 sampai 3), lalu kolom kanan **Tujuan proyek** (1 sampai 3).

### Naskah Lengkap (Siap Baca)

"Di kolom kiri, ada tiga rumusan masalah utama yang ingin kami jawab. Pertama, seberapa baik model *machine learning* membedakan berkas PE aman dan berbahaya hanya dari **2.568 fitur statis**. Kedua, apakah **LightGBM** benar-benar mengungguli *baseline* aturan, **Logistic Regression**, dan **Random Forest** saat diuji dengan pembagian waktu (*temporal split*) tanpa kebocoran data. Ketiga, apakah ringkasan **TreeSHAP** berbahasa Indonesia benar-benar membantu pengguna nonteknis dibanding angka metrik teknis mentah.

Untuk menjawabnya, kolom kanan menunjukkan tiga tujuan proyek yang konkret dan bisa langsung diaudit. Pertama, membangun *pipeline* ekstraktor **`thrember v3`** di dalam *subprocess* terpisah dengan batas **50 MB** dan waktu maksimal **25 detik**. Kedua, melatih model **LightGBM dari awal** pada **500.000 sampel EMBER2024** dengan ukuran model di bawah **15 MB** dan akurasi minimal **85%**. Ketiga, menghadirkan aplikasi MVP **Streamlit** berbahasa Indonesia lengkap dengan *Safe Demo Mode*, ekspor laporan HTML/PDF, serta seluruh dokumen AoL."

- **Transisi ke Slide 4:** "Sekarang mari kita lihat bagaimana arsitektur AppSentry bekerja dalam tiga tahap yang terisolasi."
- **Tips penyampaian:** Baca berpasangan secara ringkas (masalah 1 ke tujuan 1, dst.) supaya alurnya terasa rapi dan tidak monoton.

---

## Slide 4: Solusi yang ditawarkan: pemindai PE luring dalam tiga tahap terisolasi

- **Durasi target:** ~60 detik
- **Saran pembicara:** Timothy
- **Yang ditunjuk di layar:** Diagram alur **Tahap 1**, **Tahap 2**, **Tahap 3**, lalu tiga lencana batas pengaman di bagian bawah (`25 detik`, `50 MB`, `Nol API LLM`).

### Naskah Lengkap (Siap Baca)

"Sebelum masuk ke alurnya, berkas aplikasi Windows seperti `.exe` dan `.dll` disebut **Portable Executable** atau **PE**. Anggap saja file PE ini seperti cetak biru rumah: ada sampul identitas (*header*), ruangan kode (*section*), daftar izin alat Windows (*imports*), teks (*strings*), sampai tanda tangan digital (*Authenticode*). AppSentry memakai **analisis statis**, artinya kami cukup membaca cetak birunya **tanpa pernah menjalankan programnya**, berbeda dari analisis dinamis yang harus mengeksekusi file di *sandbox*.

Alurnya berjalan dalam tiga tahap terisolasi. Di **Tahap 1**, berkas masuk lalu diperiksa ekstensinya (`.exe` atau `.dll`), *header* `MZ/PE`, serta batas ukuran maksimal **50 MB**. Proses ini dijalankan di dalam *worker subprocess* terpisah dengan batas waktu **25 detik** dan **soket jaringan diblokir**, sehingga jika file rusak atau bermasalah, aplikasi utama tidak ikut *crash*.

Di **Tahap 2**, ekstraktor **`thrember v3`** menghitung **2.568 fitur statis** EMBER2024 di **12 grup semantik** tanpa eksekusi, lalu salinan file sementara langsung dihapus begitu selesai.

Di **Tahap 3**, model **LightGBM** memetakan probabilitas ke tiga tingkat risiko: **Rendah**, **Sedang**, atau **Tinggi**. Kemudian **TreeSHAP** digabung dengan fakta asli dari parser PE untuk dirangkum menjadi Bahasa Indonesia sederhana dengan **nol API LLM eksternal**, artinya **100% deterministik**.

Penting juga kami tegaskan posisinya: antivirus modern seperti **Windows Defender** atau **McAfee** tetap menjadi satpam *real-time* saat program berjalan, sementara AppSentry adalah mesin X-ray *offline* di pintu depan sebelum *installer* diklik. Keduanya saling melengkapi."

- **Transisi ke Slide 5:** "Lalu apa yang membuat pendekatan ini berbeda dibanding pemindai keamanan yang sudah ada?"
- **Tips penyampaian:** Antisipasi pertanyaan "bedanya sama Defender apa?" sudah terjawab rapi di paragraf terakhir. Sorot tiga angka pengaman di bawah: `25 detik`, `50 MB`, dan `0 API LLM`.

---

## Slide 5: Keterbaruan proyek dibanding pemindai keamanan yang ada

- **Durasi target:** ~50 detik
- **Saran pembicara:** Timothy
- **Yang ditunjuk di layar:** Tabel perbandingan 5 baris (sorot baris paling bawah **AppSentry (Kelompok 2)**), lalu tiga kartu keterbaruan di bawah tabel.

### Naskah Lengkap (Siap Baca)

"Tabel ini membandingkan posisi AppSentry dengan empat pendekatan yang sudah umum dikenal. **VirusTotal** berfokus pada Windows PE, tetapi mengunggah file ke *cloud* sehingga kurang aman untuk data usaha internal. **Antivirus umum** berjalan lokal, namun penjelasannya masih terbatas pada istilah teknis. **MobSF** kuat di lokal, tetapi fokusnya aplikasi seluler Android dan iOS, bukan Windows PE. Sementara **model riset EMBER** umumnya hanya mengeluarkan angka probabilitas tanpa penjelasan.

AppSentry mengisi celah itu melalui tiga hal baru yang praktis untuk UMKM. Pertama, **tanpa API LLM**: narasi **TreeSHAP 12 grup** dirangkai secara deterministik oleh kode Python sehingga gratis, berjalan luring, instan, dan bebas halusinasi. Kedua, **kalibrasi tiga tingkat**: kami menyediakan zona tengah **Risiko Sedang di 0,45 sampai 0,50** agar utilitas kasir lokal yang sah namun belum punya sertifikat digital mahal tidak langsung diblokir. Ketiga, **Safe Demo Mode**: kami memakai **3 vektor fitur asli EMBER2024** di antarmuka sehingga demonstrasi tetap akurat tanpa pernah menyimpan biner *malware* aktif di repositori."

- **Transisi ke Slide 6:** "Berikutnya kami bahas metodologi dan cara kami mencegah kebocoran data selama pelatihan."
- **Tips penyampaian:** Jangan membaca setiap sel tabel satu per satu; cukup sebut alasan utama mengapa 4 pendekatan lama tidak memenuhi keempat kriteria sekaligus.

---

## Slide 6: Metodologi: alur 7 tahap ICM dan partisi temporal EMBER2024

- **Durasi target:** ~55 detik
- **Saran pembicara:** Timothy
- **Yang ditunjuk di layar:** Tiga kotak partisi waktu (**500.000**, **100.000**, **150.000**), lalu tiga poin verifikasi di bawah (**0% duplikasi SHA-256**, **Pelatihan mandiri Colab**, **Kalibrasi ambang validasi**).

### Naskah Lengkap (Siap Baca)

"Seluruh proyek dikerjakan mengikuti alur **7 tahap ICM** agar tiap tahap punya gerbang pemeriksaan sebelum lanjut. Dataset yang kami gunakan adalah **EMBER2024** dari riset KDD 2025 (**Joyce et al.**), yang mencatat berkas Windows selama **64 minggu** berturut-turut dan diekstrak menjadi **2.568 fitur** `thrember v3`.

Kunci kejujuran evaluasi kami ada pada **partisi temporal** berdasarkan minggu kemunculan pertama: **500.000 data latih** dari **Minggu 1 sampai 44** (`45,45%` malware), **100.000 data validasi** dari **Minggu 45 sampai 52** (`45,37%` malware), dan **150.000 data uji masa depan** dari **Minggu 53 sampai 64** (`42,64%` malware). Analoginya seperti belajar memakai soal tahun 2024, lalu diuji memakai soal baru tahun 2025. Jika data diacak begitu saja, varian *malware* yang mirip bisa masuk ke data latih dan uji sekaligus sehingga akurasinya tinggi palsu.

Kami membuktikan hal ini lewat pengecekan sidik jari digital **SHA-256**: hasilnya **0% duplikasi** antar partisi latih, validasi, uji temporal, maupun Challenge Set.

Di Google Colab, kami melatih **4 algoritma dari awal** tanpa mengunduh bobot model siap pakai: Rule Heuristic, Logistic Regression, Random Forest, dan **LightGBM *leaf-wise* GBDT plus TreeSHAP** yang berhenti otomatis (*early stopping*) di **iterasi 875**. Terakhir, skor validasi dikalibrasi menjadi tiga zona: di bawah **0,45 (Rendah)**, **0,45 sampai kurang dari 0,50 (Sedang)**, dan **0,50 ke atas (Tinggi)**."

- **Transisi ke Slide 7:** "Sekarang mari kita lihat hasil perbandingan performa kelima model pada 150.000 data uji masa depan."
- **Tips penyampaian:** Jika waktu ketat, cukup tekankan tiga kalimat kunci: urutan minggu (1–44, 45–52, 53–64), `0%` SHA-256, dan dilatih dari awal di Colab (nol *download* model jadi).

---

## Slide 7: Hasil dan pembahasan: LightGBM 500K meraih akurasi 97,77%

- **Durasi target:** ~55 detik
- **Saran pembicara:** Nathan / Timothy
- **Yang ditunjuk di layar:** Tabel perbandingan 5 model, fokus pada baris terbawah **LightGBM AppSentry (500K)**.

### Naskah Lengkap (Siap Baca)

"Pada pengujian **150.000 sampel masa depan**, perbedaan performa antar model terlihat sangat jelas. **Rule Heuristic** sebagai *baseline* hanya mencapai akurasi **58,68%** dengan *false positive rate* **68,24%**, artinya terlalu sering salah menuduh file aman sebagai berbahaya. **Logistic Regression** terlalu kaku dengan akurasi **84,14%** dan *recall* **64,98%**, sehingga cukup banyak *malware* yang lolos. **Random Forest (50K)** sebenarnya sudah kuat di **95,82%**, tetapi ukuran modelnya berat mencapai **22,58 MB**.

Sebaliknya, **LightGBM** sangat cocok untuk **2.568 fitur PE tabular yang jarang**. Secara singkat, model ini membangun pohon keputusan berurutan (*gradient boosting*), mengelompokkan angka ke **256 keranjang histogram** agar cepat, lalu membelah hanya **cabang dengan kesalahan terbesar (*leaf-wise*)**. Hasilnya, pada skala **50K** saja LightGBM sudah mengalahkan Random Forest (**96,26%**, cuma **3,24 MB**).

Saat diskalakan ke **500K sampel**, **LightGBM AppSentry** meraih akurasi **97,77%**, jauh melampaui target minimal rubrik **85%**. *Precision*-nya **98,45%**, *recall* **96,29%**, **ROC-AUC 0,9976**, **FPR hanya 1,13%**, ukuran model cuma **12,07 MB**, dan waktu inferensinya hanya **0,039 milidetik per berkas**."

- **Transisi ke Slide 8:** "Untuk melihat seberapa rapi pemisahan kelasnya dan di mana kesalahan terjadi, mari kita lihat kurva ROC dan *confusion matrix*."
- **Tips penyampaian:** Hafalkan satu kalimat pembeda histogram + *leaf-wise* untuk dosen: "256 keranjang supaya cepat, belah cabang paling salah supaya akurat dan ramping."

---

## Slide 8: Pemisahan kelas kuat dengan tingkat positif palsu 1,13%

- **Durasi target:** ~45 detik
- **Saran pembicara:** Nathan / Timothy
- **Yang ditunjuk di layar:** Kurva ROC di sisi kiri, lalu keempat sel **Confusion matrix LightGBM 500K** di sisi kanan, serta catatan ringkas di bawahnya.

### Naskah Lengkap (Siap Baca)

"Di sisi kiri adalah **kurva ROC** yang mengukur kemampuan model memisahkan file aman dan berbahaya di berbagai ambang batas. Kurva LightGBM 500K menempel tajam di pojok kiri atas dengan **ROC-AUC 0,9976** dan **PR-AUC 0,9971**, menandakan pemisahan kedua kelas yang sangat tegas.

Supaya angkanya lebih konkret, mari lihat empat kotak *confusion matrix* di sisi kanan dari total **150.000 berkas uji**. Sebanyak **85.067 berkas aman** berhasil dikenali dengan benar (*True Negative*) dan **61.593 *malware*** berhasil tertangkap (*True Positive*), sehingga total prediksi tepatnya mencapai **146.660 berkas**.

Di sisi kesalahan, ada **968 berkas aman** yang kena salah tuduh (*False Positive*, **FPR 1,13%**) dan **2.372 *malware*** yang lolos (*False Negative*, **FNR 3,71%**). Justru karena **3,71% *malware*** ini masih bisa lolos, kami selalu menempatkan AppSentry sebagai **penyaring awal**, bukan satu-satunya benteng keamanan."

- **Transisi ke Slide 9:** "Setelah mengetahui angkanya, pertanyaan berikutnya adalah fitur apa saja yang paling menentukan keputusan model ini."
- **Tips penyampaian:** Sebutkan pasangan angka `TN` + `TP` = `146.660` benar vs `FP 968` dan `FN 2.372` agar dosen langsung menangkap keseimbangan FPR dan FNR.

---

## Slide 9: Struktur section PE dan impor API Windows menentukan prediksi

- **Durasi target:** ~50 detik
- **Saran pembicara:** Nathan / Timothy
- **Yang ditunjuk di layar:** Grafik TreeSHAP global di sebelah kiri, kotak **Penjelasan Bahasa Indonesia** di kanan atas, dan diagram batang **Penurunan akurasi saat grup dinihilkan** (uji ablasi) di kanan bawah.

### Naskah Lengkap (Siap Baca)

"Untuk memastikan model tidak sekadar menebak, kami melakukan dua pengecekan interpretabilitas. Di sebelah kiri adalah grafik **TreeSHAP global** yang dihitung langsung secara eksak lewat fungsi bawaan LightGBM `pred_contrib=True`. Nilai kontribusi dari 2.568 fitur kami jumlahkan ke dalam **12 grup semantik**, lalu **3 pendorong terbesar** digabung dengan bukti faktual parser PE untuk dirangkai menjadi narasi Bahasa Indonesia bagi pengguna.

Di sebelah kanan adalah **uji ablasi *zero-masking***, yaitu eksperimen mematikan satu kelompok fitur menjadi nol lalu melihat seberapa jauh **akurasi model turun dari basis 97,77%** pada 150.000 file yang sama. Ketika **struktur *section* PE** dimatikan, akurasi turun paling tajam sebesar **-2,05%**. Disusul **impor API Windows** turun **-1,53%**, **tanda tangan *Authenticode*** turun **-0,53%**, dan **peringatan parser PE** turun **-0,23%**. Ini membuktikan secara empiris bahwa LightGBM benar-benar membaca ciri teknis file Windows PE."

- **Transisi ke Slide 10:** "Namun kami juga harus jujur soal keterbatasan analisis statis ketika berhadapan dengan *malware* yang menyamar agresif."
- **Tips penyampaian:** Jelaskan *zero-masking* dengan bahasa santai ("copot satu bagian fitur, lalu lihat seberapa anjlok akurasinya").

---

## Slide 10: Recall 44,21% pada sampel evasif menegaskan batas analisis statis

- **Durasi target:** ~45 detik
- **Saran pembicara:** Nathan / Timothy
- **Yang ditunjuk di layar:** Dua angka sorotan kiri (**44,21%** dan **0,45 sampai 0,50**), lalu 4 poin bernomor di sebelah kanan.

### Naskah Lengkap (Siap Baca)

"Slide ini sengaja kami tampilkan secara terbuka sebagai batas ilmiah dari analisis statis. Saat kami menguji model pada **6.315 biner *Challenge Set*** yang sengaja dikemas (*packed*) atau dienkripsi agar terlihat seperti file normal, ***recall* model turun ke 44,21%**.

Mengapa turun tajam dari 96,29%? Karena seperti tertulis di poin pertama, **kode berbahaya baru terbuka ketika program dijalankan di memori**, sesuatu yang memang tidak bisa dibaca tanpa *sandbox* dinamis.

Untuk mengatasinya secara jujur, kami menerapkan tiga langkah pengaman tambahan: pertama, **peringatan entropi *section* tinggi** dalam Bahasa Indonesia agar pengguna melakukan verifikasi manual dan tidak mendapat rasa aman palsu; kedua, **batas isolasi *subprocess* 25 detik dan unggahan 50 MB** untuk melindungi perangkat lokal; serta ketiga, **zona Risiko Sedang 0,45 sampai 0,50** sambil menegaskan posisi AppSentry sebagai **pelengkap Windows Defender**, bukan penggantinya."

- **Transisi ke Slide 11:** "Sekarang mari kita masuk ke hasil purwarupa, validasi lapangan dan manusia, sekaligus demo singkat aplikasinya."
- **Tips penyampaian:** Dosen biasanya sangat menghargai keterbukaan ilmiah seperti angka `44,21%` ini. Sampaikan dengan percaya diri sebagai kekuatan kejujuran riset.

---

## Slide 11: Purwarupa luring terverifikasi dan kesiapan validasi lapangan

- **Durasi target:** ~75 detik penjelasan + **60 sampai 90 detik live demo**
- **Saran pembicara:** Timothy (purwarupa, 28 PE & live demo) + Cornelius (studi 18 responden) + Nathan (5 penguji langsung)
- **Yang ditunjuk di layar:** Tiga kartu kiri atas (**Pemindaian PE lokal**, **Safe Demo Mode**, **18/18 uji otomatis**), kartu kanan atas (**Audit biner Windows bersih: 28 utilitas, FPR 14,29%, 4.403,0 ms**), dan kartu kanan bawah (**18 responden studi pemahaman pengguna**).

### Naskah Lengkap (Siap Baca)

"Secara teknis, seluruh pengaman aplikasi telah melewati **18 dari 18 uji otomatis `pytest`** dan verifikasi **49 dari 49 tautan repositori** tanpa error. Menariknya, meski file yang dipindai adalah Windows PE, kode AppSentry sendiri murni Python sehingga berjalan lintas OS di Linux maupun Windows.

Kami juga menjalankan **audit lapangan lokal** terhadap **28 utilitas Windows bersih resmi** dari **6 penerbit** tanpa satu pun *error*. Sebanyak **24 dari 28 berkas** terklasifikasi aman sebagai **Risiko Rendah**, termasuk **18 dari 18 berkas** dari Microsoft Sysinternals, Notepad++, 7-Zip, dan SumatraPDF dengan **0% *false positive***. Ada **4 *false positive*** pada utilitas CLI/*dual-use* tanpa sertifikat komersial (`PUTTY.EXE` dan 3 biner SQLite), sehingga **FPR lokal terukur 14,29%** dengan rata-rata waktu pemindaian **4.403,0 milidetik per berkas**.

Untuk validasi manusia, kami mengadakan **studi pemahaman pengguna** lewat Google Forms dengan **18 responden dewasa** (`100%` persetujuan): **8 mahasiswa non-IT, 6 karyawan umum, 2 pemilik UMKM, dan 2 lainnya**. Hasilnya, **akurasi keputusan mencapai 88,9%** (`100%` tepat pada Risiko Tinggi, `94,4%` pada Risiko Sedang, dan `72,2%` pada Risiko Rendah). Skor **keterpahaman naik dari 2,33 ke 3,56 (+1,22 poin)**, **kejelasan tindakan naik dari 2,67 ke 3,39 (+0,72 poin)**, dan **72,2% responden memilih format AppSentry**. Sementara `27,8%` yang memilih format mentah sejalan dengan keberadaan 3 responden berlatar teknik yang terbiasa membaca angka probabilitas, serta format Google Forms yang berupa teks polos tanpa lencana warna visual."

### Blok Live Demo Terintegrasi (60 sampai 90 Detik)

> **Persiapan sebelum maju:** jalankan `.venv/bin/streamlit run app/streamlit_app.py` dan buka `http://localhost:8501` di tab layar penuh. Berkas demo opsional di luar repo: `/tmp/appsentry_demo_pes/procexp64.exe` atau `7zFM.exe`. **Opsi cadangan:** jika laptop bermasalah, putar video terpisah `docs/Group2_AppSentry_Demo.mp4` (24,5 detik, 1080p).

1. **0 sampai 15 detik (Jaminan Luring):**
   *"Sekarang saya perlihatkan aplikasinya secara langsung. Di bagian atas terlihat lencana mode luring: tidak ada koneksi internet, tidak ada unggahan ke cloud, ukuran maksimal 50 MB, dan ekstraksi berjalan di subprocess terisolasi maksimal 25 detik yang langsung menghapus file sementara."*
2. **15 sampai 40 detik (Mode Demo Aman, Risiko Tinggi):**
   *"Kami buka Mode Demo Aman dan jalankan sampel Risiko Tinggi (`demo_high_risk.json`) yang diambil dari data uji temporal EMBER2024. Skor risikonya berada di atas ambang 0,50 dan langsung muncul tiga langkah tindakan praktis dalam Bahasa Indonesia sederhana."*
3. **40 sampai 65 detik (TreeSHAP & Bukti Teknis):**
   *"Jika kita gulir ke bawah, grafik Kontribusi Kelompok Fitur TreeSHAP dan Tabel Indikator Teknis menunjukkan alasan di balik skor tersebut, misalnya tidak adanya tanda tangan digital Authenticode, entropi section yang tidak biasa, serta impor API Windows yang sensitif."*
4. **65 sampai 85 detik (Perbandingan Risiko Rendah, Opsional `.exe` Asli & Ekspor):**
   *"Bandingkan dengan sampel Risiko Rendah (`demo_low_risk.json`, skor di bawah 0,45) yang punya bukti tanda tangan valid. (Opsional: di tab Pindai, kami jatuhkan `procexp64.exe` bertanda tangan Microsoft untuk membuktikan pemindaian statis langsung di Linux tanpa mengeksekusi biner Windows.) Hasilnya juga bisa diekspor ke laporan HTML atau PDF dan tersimpan di riwayat lokal SQLite."*

- **Transisi ke Slide 12:** "Selain kuesioner daring, kami juga menguji instalasi dan pemakaian langsung dengan 5 penguji. Mari saya tampilkan testimoni asli mereka."
- **Tips penyampaian:** Jika jatah waktu dari dosen mepet, lewati langkah *drag-and-drop* `.exe` asli dan cukup jalankan **Mode Demo Aman** (Risiko Tinggi lalu Risiko Rendah) serta tombol ekspor HTML/PDF.

---

## Slide 12: Testimoni uji coba langsung purwarupa dari 5 penguji

- **Durasi target:** ~55 detik
- **Saran pembicara:** Nathan / Timothy
- **Yang ditunjuk di layar:** Lima kartu kutipan penguji (**Michael**, **Hugo**, **Devon**, **Joel**, **Anto**), kotak **Sintesis temuan (n = 5 penguji langsung)** di kiri bawah, dan kotak **Tindak lanjut pengembangan (BAB 5.2)** di kanan bawah.

### Naskah Lengkap (Siap Baca)

"Secara terpisah dari kuesioner daring 18 responden, **Nathan** mengumpulkan **testimoni pemakaian langsung dari 5 penguji** pada 22 Desember 2026 untuk menilai pengalaman instalasi dan penggunaan AppSentry secara nyata.

Pertama, **Michael** menyampaikan bahwa *setup* Git dan Python agak susah bagi pengguna non-komputer dan ukuran unggah kurang besar, namun selain itu bagus. Kedua, **Hugo** mencatat bahwa pemakaian harian agak repot karena harus membuka aplikasi secara manual, namun berpotensi berguna bagi *developer*. Ketiga, **Devon** menyebut *setup* masih rumit bagi yang tidak paham komputer, tetapi alat ini berguna bagi pengguna yang sering mengunduh dari Google. Keempat, **Joel** menilai AppSentry menarik untuk mengecek unduhan dari situs meragukan, meski batas ukuran file terlalu kecil untuk gim besar. Kelima, **Anto** mengatakan laporan pemindaiannya cukup jelas dan mudah dibaca untuk keseharian, dengan catatan batas unggah terasa kecil.

Jika disintesis, **5 dari 5 penguji** menilai purwarupa ini berguna dan **Anto** secara khusus mengapresiasi keterbacaan laporannya. Tiga kendala praktis yang muncul adalah **3 dari 5** mencatat batas unggah **50 MB**, **2 dari 5** mencatat *setup* **Git dan Python**, dan **1 dari 5** mencatat alur buka aplikasi secara manual. Seluruh masukan ini kami tindak lanjuti langsung pada rencana pengembangan **BAB 5.2**: pertama, ***installer* Windows satu klik** tanpa instalasi Git atau Python manual; kedua, **pemindaian *path* lokal** untuk melewati batas unggah 50 MB serta **pintasan klik kanan**."

- **Transisi ke Slide 13:** "Setelah melihat seluruh hasil pengujian dan testimoni pengguna, mari saya tutup dengan kesimpulan dan pembagian kontribusi Kelompok 2."
- **Tips penyampaian:** Bacakan inti masing-masing penguji dengan cepat dan natural tanpa bertele-tele, lalu tekankan bahwa kritik mereka langsung masuk ke roadmap **BAB 5.2**.

---

## Slide 13: Kesimpulan dan pembagian kontribusi Kelompok 2

- **Durasi target:** ~45 detik
- **Saran pembicara:** Timothy (kesimpulan) + perkenalan peran singkat masing-masing / penutup bersama
- **Yang ditunjuk di layar:** Empat poin kesimpulan di sebelah kiri, lalu daftar kontribusi **Timothy (50%)**, **Nathan (25%)**, dan **Cornelius (25%)** di sebelah kanan.

### Naskah Lengkap (Siap Baca)

"Sebagai penutup, AppSentry membuktikan bahwa deteksi risiko *malware* statis berakurasi tinggi tetap bisa berjalan **100% luring** di laptop biasa tanpa mengorbankan privasi data UMKM. Model **LightGBM 500K** meraih akurasi **97,77%**, **ROC-AUC 0,9976**, dan **FPR 1,13%** pada **150.000 sampel uji masa depan**, sementara isolasi *subprocess* **25 detik** dan **TreeSHAP** berhasil menghasilkan panduan Bahasa Indonesia yang mudah dipahami.

Di sisi validasi, **studi 18 responden** mencatat akurasi keputusan **88,9%** dengan **72,2%** memilih format AppSentry, sedangkan **audit 28 biner Windows bersih** mencatat **FPR lokal 14,29%**, sehingga posisi AppSentry tetap jelas sebagai penyaring pra-instalasi pelengkap antivirus waktu-nyata.

Terakhir, pembagian kontribusi Kelompok 2 kami adalah: **Timothy S. Darmawan (50%)** untuk arsitektur sistem, *notebook* Colab LightGBM dan TreeSHAP, isolasi PE, MVP Streamlit, laporan akhir, serta dek presentasi; **Nathan J. A. Kurniawan (25%)** untuk perbaikan kompatibilitas Windows pada **PR #1** (`.gitattributes` dan `extractor.py`), perumusan SDG 9, tinjauan metrik dan ablasi, review langsung 5 penguji, uji biner bersih Stage 06, serta sesi tanya jawab; dan **Cornelius N. Bedu (25%)** untuk tinjauan UX UMKM, fasilitasi studi **18 responden**, rekaman demo 60 sampai 90 detik, serta penyampaian.

Sekian presentasi dari Kelompok 2 AppSentry. Terima kasih atas perhatian Bapak/Ibu dosen dan teman-teman, kami persilakan apabila ada pertanyaan atau masukan."

- **Penutup & Q&A:** Siapkan `docs/PRESENTATION_CHEATSHEET.md` (bagian 12) untuk pertanyaan umum: mengapa tidak memakai Deep Learning/CNN, mengapa tidak memakai LLM untuk penjelasan, konfirmasi 0% *download* model siap pakai, penjelasan jujur `44,21%` Challenge Set & `14,29%` FPR lokal, alasan `5/18` memilih format mentah, batas `50 MB`, serta penggunaan Generative AI (*Partial Use* `<= 50%`).
- **Tips penyampaian:** Berhenti sejenak 1 detik setelah angka "18 responden" dan tutup dengan kontak mata + senyum sebelum membuka sesi tanya jawab.
