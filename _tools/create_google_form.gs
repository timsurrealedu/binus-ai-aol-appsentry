/**
 * Create the AppSentry Indonesian User Study Google Form + linked Google Sheet.
 *
 * How to run:
 * 1. Open https://script.google.com and click "New project".
 * 2. Paste this entire file into Code.gs and save.
 * 3. Click "Run" (function: createAppSentryUserStudyForm) and grant permissions.
 * 4. Copy the Respondent URL from the Execution Log and share it with 10-15 respondents.
 */
function createAppSentryUserStudyForm() {
  const form = FormApp.create(
    "Studi Pemahaman Laporan Keamanan AppSentry (BINUS AoL AI - Kelompok 2)"
  );

  form.setDescription(
    "Halo! Kami dari Kelompok 2 (Kelas LA07, School of Computer Science, BINUS University) " +
    "sedang mengevaluasi kejelasan laporan keamanan aplikasi Windows bernama AppSentry untuk pelaku UMKM " +
    "dan pengguna nonteknis.\n\n" +
    "Pengisian memakan waktu sekitar 3 menit. Tidak ada file berbahaya yang dijalankan, " +
    "dan seluruh jawaban dicatat secara anonim hanya untuk evaluasi proyek kuliah COMP6065001 Artificial Intelligence."
  );
  form.setCollectEmail(false);
  form.setShowLinkToRespondAgain(false);
  form.setConfirmationMessage(
    "Terima kasih atas partisipasi Anda! Jawaban Anda sangat membantu evaluasi penelitian AppSentry."
  );

  // ------------------------------------------------------------------
  // Bagian 1: Persetujuan & Profil Singkat
  // ------------------------------------------------------------------
  form.addSectionHeaderItem()
    .setTitle("Bagian 1: Persetujuan dan Profil Singkat")
    .setHelpText(
      "Penilaian ini menguji kejelasan antarmuka laporan (bukan kemampuan Anda). " +
      "Data bersifat sukarela dan anonim."
    );

  const consentItem = form.addCheckboxItem()
    .setTitle("Persetujuan Partisipasi")
    .setRequired(true);
  consentItem.setChoiceValues([
    "Saya berusia dewasa dan setuju berpartisipasi secara sukarela; data anonim ini hanya digunakan untuk evaluasi proyek kuliah Artificial Intelligence BINUS University."
  ]);

  form.addMultipleChoiceItem()
    .setTitle("Peran / Profesi Anda [role]")
    .setChoiceValues([
      "Pemilik UMKM",
      "Staf Admin / Kasir",
      "Mahasiswa Non-IT",
      "Karyawan Umum",
      "Lainnya"
    ])
    .setRequired(true);

  form.addTextItem()
    .setTitle("Bidang Usaha / Aktivitas Utama [sme_domain]")
    .setHelpText("Contoh: Kuliner, Retail / Toko, Jasa, Pendidikan, Non-UMKM")
    .setRequired(true);

  // ------------------------------------------------------------------
  // Bagian 2: Sampel A (Risiko Rendah)
  // ------------------------------------------------------------------
  form.addPageBreakItem()
    .setTitle("Sampel A: Perbandingan Laporan (Kasus 1)");

  form.addSectionHeaderItem()
    .setTitle("Sampel A - Versi Laporan Teknis Mentah")
    .setHelpText(
      "FILE: ember2024_risiko_rendah.exe\n" +
      "PROBABILITY_SCORE: 0.000002 | RAW_MARGIN: -13.233313\n" +
      "TOP_SHAP_GROUPS:\n" +
      "  - header (Header PE): -4.897470\n" +
      "  - strings (Statistik Teks & String): -2.088100\n" +
      "  - authenticode (Tanda Tangan Digital): -2.022755\n" +
      "  - section (Struktur & Entropi Section): -1.378083\n" +
      "EVIDENCE_JSON: max_section_entropy=3.45, total_imports=0, has_authenticode=true, pe_warnings_count=2"
    );

  form.addSectionHeaderItem()
    .setTitle("Sampel A - Versi Laporan AppSentry (Bahasa Indonesia)")
    .setHelpText(
      "Kategori: RISIKO RENDAH | Estimasi Skor: 0.0% | Format: Win32 (0.03 MB)\n\n" +
      "Penjelasan: Berkas ini mendapat estimasi skor risiko 0.0% (Risiko Rendah). " +
      "Karakteristik statis berkas cenderung menyerupai aplikasi Windows yang aman pada data pelatihan.\n\n" +
      "Saran tindakan: Risiko statis tergolong rendah, namun tetap pastikan berkas berasal dari " +
      "sumber terpercaya dan pertahankan pembaruan sistem keamanan Windows Anda.\n\n" +
      "Indikator Utama:\n" +
      "1. Impor API Sistem: Total 0 fungsi impor terdeteksi\n" +
      "2. Entropi Section: Entropi maksimum section tercatat 3.45 (normal)\n" +
      "3. Struktur Section PE: Nama section mengikuti standar umum Windows\n" +
      "4. Tanda Tangan Digital: Memiliki sertifikat Authenticode\n" +
      "5. Peringatan Format PE: Ditemukan 2 peringatan parsing header\n\n" +
      "Batasan Analisis: Hasil pemindaian merupakan estimasi risiko berbasis analisis statis, bukan jaminan keamanan mutlak."
    );

  form.addMultipleChoiceItem()
    .setTitle("Menurut Anda, tindakan paling tepat untuk Sampel A adalah?")
    .setChoiceValues([
      "Bisa dipasang selama diunduh dari sumber resmi penerbit dan antivirus tetap aktif",
      "Tunda pemasangan dan verifikasi ulang nama pengembang",
      "Jangan dipasang sama sekali di komputer usaha"
    ])
    .setRequired(true);

  // ------------------------------------------------------------------
  // Bagian 3: Sampel B (Risiko Sedang)
  // ------------------------------------------------------------------
  form.addPageBreakItem()
    .setTitle("Sampel B: Perbandingan Laporan (Kasus 2)");

  form.addSectionHeaderItem()
    .setTitle("Sampel B - Versi Laporan Teknis Mentah")
    .setHelpText(
      "FILE: ember2024_risiko_sedang.exe\n" +
      "PROBABILITY_SCORE: 0.485082 | RAW_MARGIN: -0.059691\n" +
      "TOP_SHAP_GROUPS:\n" +
      "  - header (Header PE): -2.077499\n" +
      "  - strings (Statistik Teks & String): +1.938014\n" +
      "  - datadirectories (Direktori Data PE): -1.774069\n" +
      "  - authenticode (Tanda Tangan Digital): +1.114379\n" +
      "  - pefilewarnings (Peringatan Format PE): +0.372307\n" +
      "EVIDENCE_JSON: max_section_entropy=6.808, total_imports=51, has_authenticode=false, pe_warnings_count=2"
    );

  form.addSectionHeaderItem()
    .setTitle("Sampel B - Versi Laporan AppSentry (Bahasa Indonesia)")
    .setHelpText(
      "Kategori: RISIKO SEDANG | Estimasi Skor: 48.5% | Format: Win32 (6.85 MB)\n\n" +
      "Penjelasan: Berkas ini mendapat estimasi skor risiko 48.5% (Risiko Sedang). " +
      "Terdapat indikator campuran pada aspek Statistik Teks & String dan Tanda Tangan Digital (Authenticode), " +
      "yang bisa muncul pada aplikasi pihak ketiga yang belum bertanda tangan digital.\n\n" +
      "Saran tindakan: Periksa ulang keaslian sumber unduhan dan nama penerbit sebelum instalasi. " +
      "Jika berasal dari pengembang kecil atau aplikasi kasir internal, pastikan berkas benar-benar dikirim oleh pihak resmi.\n\n" +
      "Indikator Utama:\n" +
      "1. Impor API Sistem: Total 51 fungsi impor terdeteksi\n" +
      "2. Entropi Section: Entropi maksimum section tercatat 6.81 (normal)\n" +
      "3. Struktur Section PE: Nama section mengikuti standar umum Windows\n" +
      "4. Tanda Tangan Digital: Tidak memiliki tanda tangan digital resmi (unsigned)\n" +
      "5. Peringatan Format PE: Ditemukan 2 peringatan parsing header"
    );

  form.addMultipleChoiceItem()
    .setTitle("Menurut Anda, tindakan paling tepat untuk Sampel B adalah?")
    .setChoiceValues([
      "Langsung pasang tanpa perlu cek apa pun",
      "Periksa ulang sumber unduhan dan pastikan pengembang/penerbit resmi sebelum memasang",
      "Hapus permanen tanpa mengecek pengirimnya"
    ])
    .setRequired(true);

  // ------------------------------------------------------------------
  // Bagian 4: Sampel C (Risiko Tinggi)
  // ------------------------------------------------------------------
  form.addPageBreakItem()
    .setTitle("Sampel C: Perbandingan Laporan (Kasus 3)");

  form.addSectionHeaderItem()
    .setTitle("Sampel C - Versi Laporan Teknis Mentah")
    .setHelpText(
      "FILE: ember2024_risiko_tinggi.exe\n" +
      "PROBABILITY_SCORE: 0.999999 | RAW_MARGIN: 14.369698\n" +
      "TOP_SHAP_GROUPS:\n" +
      "  - header (Header PE): +3.568498\n" +
      "  - section (Struktur & Entropi Section): +2.682459\n" +
      "  - pefilewarnings (Peringatan Format PE): +2.335494\n" +
      "  - datadirectories (Direktori Data PE): +1.635767\n" +
      "  - strings (Statistik Teks & String): +1.054788\n" +
      "EVIDENCE_JSON: max_section_entropy=7.207, high_entropy_sections=[\".text (7.21)\"], unusual_sections=[\".kofbl\", \".l1\"], total_imports=113, has_authenticode=false"
    );

  form.addSectionHeaderItem()
    .setTitle("Sampel C - Versi Laporan AppSentry (Bahasa Indonesia)")
    .setHelpText(
      "Kategori: RISIKO TINGGI | Estimasi Skor: 100.0% | Format: Win32 (0.05 MB)\n\n" +
      "Penjelasan: Berkas ini mendapat estimasi skor risiko 100.0% (Risiko Tinggi). " +
      "Model mendeteksi kesamaan pola statis dengan sampel berbahaya, terutama pada aspek Header PE " +
      "dan Struktur & Entropi Section. Berkas ini belum memiliki tanda tangan digital resmi, " +
      "dan entropi section mencapai 7.21 yang kerap muncul pada berkas terkompresi atau terenkripsi.\n\n" +
      "Saran tindakan: Jangan langsung memasang atau menjalankan berkas ini di komputer usaha. " +
      "Unduh ulang hanya dari situs resmi pengembang dan lakukan pemindaian tambahan dengan antivirus terpasang.\n\n" +
      "Indikator Utama:\n" +
      "1. Impor API Sistem: Total 113 fungsi impor terdeteksi\n" +
      "2. Entropi Section Tinggi: Section padat/terkompresi: .text (7.21)\n" +
      "3. Struktur Section Tidak Lazim: Nama section nonstandar: .kofbl, .l1\n" +
      "4. Tanda Tangan Digital: Tidak memiliki tanda tangan digital resmi (unsigned)\n" +
      "5. Peringatan Format PE: Ditemukan 1 peringatan parsing header"
    );

  form.addMultipleChoiceItem()
    .setTitle("Menurut Anda, tindakan paling tepat untuk Sampel C adalah?")
    .setChoiceValues([
      "Langsung jalankan di komputer kasir",
      "Jangan pasang atau jalankan; unduh ulang hanya dari situs resmi dan pindai dengan antivirus",
      "Abaikan karena ukuran file kecil"
    ])
    .setRequired(true);

  // ------------------------------------------------------------------
  // Bagian 5: Penilaian Perbandingan (Skala 1-5)
  // ------------------------------------------------------------------
  form.addPageBreakItem()
    .setTitle("Bagian Akhir: Penilaian Perbandingan Laporan");

  form.addScaleItem()
    .setTitle("Seberapa mudah Anda memahami arti laporan teknis mentah? [understandability_raw]")
    .setBounds(1, 5)
    .setLabels("Sangat sulit dipahami", "Sangat mudah dipahami")
    .setRequired(true);

  form.addScaleItem()
    .setTitle("Seberapa mudah Anda memahami arti laporan AppSentry berbahasa Indonesia? [understandability_appsentry]")
    .setBounds(1, 5)
    .setLabels("Sangat sulit dipahami", "Sangat mudah dipahami")
    .setRequired(true);

  form.addScaleItem()
    .setTitle("Seberapa jelas langkah tindakan selanjutnya pada laporan teknis mentah? [actionability_raw]")
    .setBounds(1, 5)
    .setLabels("Sangat tidak jelas", "Sangat jelas")
    .setRequired(true);

  form.addScaleItem()
    .setTitle("Seberapa jelas langkah tindakan selanjutnya pada laporan AppSentry berbahasa Indonesia? [actionability_appsentry]")
    .setBounds(1, 5)
    .setLabels("Sangat tidak jelas", "Sangat jelas")
    .setRequired(true);

  form.addScaleItem()
    .setTitle("Seberapa yakin Anda mengambil keputusan setelah membaca laporan AppSentry? [confidence_1_5]")
    .setBounds(1, 5)
    .setLabels("Sangat tidak yakin", "Sangat yakin")
    .setRequired(true);

  form.addMultipleChoiceItem()
    .setTitle("Laporan mana yang lebih Anda pilih untuk membantu keputusan sebelum memasang aplikasi Windows? [preferred_format]")
    .setChoiceValues(["AppSentry", "Raw"])
    .setRequired(true);

  form.addParagraphTextItem()
    .setTitle("Saran singkat untuk memperbaiki laporan AppSentry (opsional) [notes]")
    .setRequired(false);

  // Link a Google Sheet for one-click CSV export
  const sheet = SpreadsheetApp.create("Respon Studi Pengguna AppSentry (Kelompok 2)");
  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheet.getId());

  Logger.log("=== APPSENTRY GOOGLE FORM CREATED ===");
  Logger.log("Respondent URL (share this): " + form.getPublishedUrl());
  Logger.log("Editor URL: " + form.getEditUrl());
  Logger.log("Responses Google Sheet URL: " + sheet.getUrl());
}
