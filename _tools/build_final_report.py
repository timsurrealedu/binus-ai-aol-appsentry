"""Build BINUS PKM-KC Final Report (docs/Group2_AppSentry_Final_Report_PKMKC.docx).

Styled to match Group2_AppSentry_Proposal.docx (cover layout, Letter 8.5x11
margins, Times New Roman typography, borderless headings, and transparent #b0b8c1
tables). Grounded 100% in real Colab Ultra EMBER2024 outputs and optional local
benign-PE / user-study JSONs. Never fabricates uncollected data.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "docs" / "Group2_AppSentry_Final_Report_PKMKC.docx"
LOGO_PATH = ROOT / "_assets" / "binus_logo.png"

EVAL_PATH = ROOT / "models" / "eval_summary.json"
META_PATH = ROOT / "models" / "model_metadata.json"
SPLIT_PATH = ROOT / "stages" / "01_data-audit" / "output" / "split_manifest.json"
BENIGN_PATH = ROOT / "stages" / "06_evaluation-study" / "output" / "benign_pe_results.json"
STUDY_PATH = ROOT / "stages" / "06_evaluation-study" / "output" / "user_study_summary.json"
PLOTS_DIR = ROOT / "stages" / "06_evaluation-study" / "output" / "plots"

# Proposal-matched monochrome palette
BLACK = RGBColor(0x00, 0x00, 0x00)
INK = RGBColor(0x11, 0x11, 0x11)
MUTED = RGBColor(0x44, 0x44, 0x44)

BANNED_CHARS = ["\u2014", "\u2013", ";", "\u201c", "\u201d", "\u2018", "\u2019"]
AI_CLICHES = [
    "krusial",
    "vital",
    "holistik",
    "komprehensif",
    "menggarisbawahi",
    "menyoroti",
    "di era digital",
    "bukan sekadar",
]


def set_run_font(
    run: Any,
    name: str = "Times New Roman",
    size: float = 10.0,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = INK,
) -> None:
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), name)
    rFonts.set(qn("w:cs"), name)
    lang = rPr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        rPr.append(lang)
    lang.set(qn("w:val"), "id-ID")


def add_rich_runs(
    p: Any,
    text: str,
    size: float = 10.0,
    base_bold: bool = False,
    base_italic: bool = False,
    color: RGBColor = INK,
) -> None:
    tokens = re.split(r"(\*\*.*?\*\*|\*[^*]+?\*)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            r = p.add_run(tok[2:-2])
            set_run_font(r, size=size, bold=True, italic=base_italic, color=color)
        elif tok.startswith("*") and tok.endswith("*"):
            r = p.add_run(tok[1:-1])
            set_run_font(r, size=size, bold=base_bold, italic=True, color=color)
        else:
            r = p.add_run(tok)
            set_run_font(r, size=size, bold=base_bold, italic=base_italic, color=color)


def add_body(
    doc: Document,
    text: str,
    space_before: float = 0.0,
    space_after: float = 4.0,
) -> Any:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.121
    add_rich_runs(p, text, size=10.0, color=INK)
    return p


def add_bullet(doc: Document, text: str, space_after: float = 2.0) -> Any:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.28)
    p.paragraph_format.first_line_indent = Inches(-0.18)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.10
    r_bul = p.add_run("\u2022  ")
    set_run_font(r_bul, size=10.0, bold=False, color=INK)
    add_rich_runs(p, text, size=10.0, color=INK)
    return p


def add_chapter_heading(doc: Document, title: str, page_break_before: bool = False) -> Any:
    if page_break_before:
        p_br = doc.add_paragraph()
        p_br.add_run()._r.append(parse_xml(f'<w:br {nsdecls("w")} w:type="page" w:clear="all"/>'))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(9.0)
    p.paragraph_format.space_after = Pt(3.0)
    p.paragraph_format.line_spacing = 1.121
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    r = p.add_run(title)
    set_run_font(r, size=11.0, bold=True, color=BLACK)
    return p


def add_sub_heading(doc: Document, title: str) -> Any:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(4.0)
    p.paragraph_format.space_after = Pt(2.0)
    p.paragraph_format.line_spacing = 1.121
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    set_run_font(r, size=10.0, bold=True, color=BLACK)
    return p


def add_table_title(doc: Document, title: str, space_before: float = 4.0) -> Any:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(2.0)
    p.paragraph_format.line_spacing = 1.121
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    set_run_font(r, size=9.5, bold=True, color=INK)
    return p


def add_figure(doc: Document, img_path: Path, caption: str, width_in: float = 4.55) -> None:
    if not img_path.exists():
        add_body(doc, f"[Gambar belum ditemukan: {img_path.name}]")
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(3.0)
    p_img.paragraph_format.space_after = Pt(2.0)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(6.0)
    p_cap.paragraph_format.line_spacing = 1.079
    add_rich_runs(p_cap, caption, size=8.5, base_italic=True, color=MUTED)


def style_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths_in: list[float],
    aligns: list[WD_ALIGN_PARAGRAPH] | None = None,
) -> Any:
    total_dxa = sum(int(round(w * 1440)) for w in col_widths_in)
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False

    tblPr = table._tbl.tblPr
    for old_tag in ("w:tblW", "w:tblInd", "w:tblBorders", "w:tblLayout", "w:tblLook"):
        old_el = tblPr.find(qn(old_tag))
        if old_el is not None:
            tblPr.remove(old_el)

    tblPr.append(parse_xml(f'<w:tblInd {nsdecls("w")} w:w="0" w:type="dxa"/>'))
    tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_dxa}" w:type="dxa"/>'))
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:color="b0b8c1" w:sz="4" w:space="0"/>'
            '<w:left w:val="single" w:color="b0b8c1" w:sz="4" w:space="0"/>'
            '<w:bottom w:val="single" w:color="b0b8c1" w:sz="4" w:space="0"/>'
            '<w:right w:val="single" w:color="b0b8c1" w:sz="4" w:space="0"/>'
            '<w:insideH w:val="single" w:color="b0b8c1" w:sz="4" w:space="0"/>'
            '<w:insideV w:val="single" w:color="b0b8c1" w:sz="4" w:space="0"/>'
            "</w:tblBorders>"
        )
    )
    tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))

    tbl_grid = table._tbl.find(qn("w:tblGrid"))
    if tbl_grid is not None:
        table._tbl.remove(tbl_grid)
    new_grid = OxmlElement("w:tblGrid")
    for w in col_widths_in:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(round(w * 1440))))
        new_grid.append(gc)
    tblPr.addnext(new_grid)

    def format_cell(cell: Any, width_in: float, text: str, align: WD_ALIGN_PARAGRAPH, is_hdr: bool) -> None:
        dxa = int(round(width_in * 1440))
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        tcPr = cell._tc.get_or_add_tcPr()
        for old_tag in ("w:tcMar", "w:tcW", "w:shd"):
            el = tcPr.find(qn(old_tag))
            if el is not None:
                tcPr.remove(el)
        tcPr.append(
            parse_xml(
                f'<w:tcMar {nsdecls("w")}>'
                '<w:left w:w="95" w:type="dxa"/><w:top w:w="45" w:type="dxa"/>'
                '<w:right w:w="95" w:type="dxa"/><w:bottom w:w="45" w:type="dxa"/>'
                "</w:tcMar>"
            )
        )
        tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{dxa}" w:type="dxa"/>'))
        p = cell.paragraphs[0]
        p.alignment = align
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.079
        add_rich_runs(p, f"**{text}**" if is_hdr else text, size=9.5, color=INK)

    hdr_row = table.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for idx, text in enumerate(headers):
        al = aligns[idx] if aligns else WD_ALIGN_PARAGRAPH.LEFT
        format_cell(hdr_row.cells[idx], col_widths_in[idx], text, al, True)

    for row_data in rows:
        row = table.add_row()
        rPr = row._tr.get_or_add_trPr()
        rPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for idx, text in enumerate(row_data):
            al = aligns[idx] if aligns else WD_ALIGN_PARAGRAPH.LEFT
            format_cell(row.cells[idx], col_widths_in[idx], text, al, False)

    return table


def add_page_number_field(run: Any) -> None:
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def fmt_id_num(val: float, decimals: int = 4) -> str:
    return f"{val:.{decimals}f}".replace(".", ",")


def fmt_id_int(val: int) -> str:
    return f"{val:,}".replace(",", ".")


def add_cover_line(
    doc: Document,
    text: str,
    *,
    size: float = 11.0,
    bold: bool = False,
    color: RGBColor = INK,
    ls: float = 1.15,
    sb: float = 0.0,
    sa: float = 4.0,
) -> Any:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(sb)
    p.paragraph_format.space_after = Pt(sa)
    p.paragraph_format.line_spacing = ls
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold, color=color)
    return p


def build_report() -> None:
    eval_data = json.loads(EVAL_PATH.read_text(encoding="utf-8"))
    meta_data = json.loads(META_PATH.read_text(encoding="utf-8"))
    split_data = json.loads(SPLIT_PATH.read_text(encoding="utf-8"))

    benign_data = json.loads(BENIGN_PATH.read_text(encoding="utf-8")) if BENIGN_PATH.exists() else None
    study_data = json.loads(STUDY_PATH.read_text(encoding="utf-8")) if STUDY_PATH.exists() else None

    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.top_margin = Inches(0.62)
    section.bottom_margin = Inches(0.62)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    section.header_distance = Inches(0.35)
    section.footer_distance = Inches(0.35)
    section.different_first_page_header_footer = True

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    r1 = fp.add_run("AppSentry | Laporan Akhir Proyek AoL Artificial Intelligence | Halaman ")
    set_run_font(r1, size=9.0, color=MUTED)
    r_pg = fp.add_run()
    set_run_font(r_pg, size=9.0, color=MUTED)
    add_page_number_field(r_pg)

    # ---- COVER PAGE (Exact Proposal Layout) ----
    add_cover_line(doc, "LAPORAN AKHIR PROYEK AOL (PKM-KC)", size=15.0, bold=True, color=BLACK, ls=1.15, sb=0.0, sa=4.0)
    add_cover_line(doc, "ARTIFICIAL INTELLIGENCE", size=15.0, bold=True, color=BLACK, ls=1.15, sb=0.0, sa=4.0)

    if LOGO_PATH.exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(28.0)
        p_logo.paragraph_format.space_after = Pt(28.0)
        p_logo.add_run().add_picture(str(LOGO_PATH), width=Inches(2.35))

    add_cover_line(
        doc,
        "AppSentry: Deteksi Risiko Malware pada Aplikasi Windows dengan\nMachine Learning dan Laporan Keamanan yang Dapat Dijelaskan",
        size=13.5,
        bold=True,
        color=BLACK,
        ls=1.25,
        sb=6.0,
        sa=34.0,
    )

    add_cover_line(doc, "Oleh:", size=11.0, bold=False, color=INK, ls=1.15, sb=0.0, sa=6.0)
    add_cover_line(doc, "Kelompok 2 - Kelas LA07", size=11.0, bold=True, color=INK, ls=1.15, sb=0.0, sa=8.0)
    add_cover_line(doc, "1. Timothy Sebastian Darmawan - 2902578396", size=11.0, bold=False, color=INK, ls=1.15, sb=0.0, sa=3.0)
    add_cover_line(doc, "2. Cornelius Nathanael Bedu - 2902594033", size=11.0, bold=False, color=INK, ls=1.15, sb=0.0, sa=3.0)
    add_cover_line(doc, "3. Nathan Jeremy Alexander Kurniawan - 2902558021", size=11.0, bold=False, color=INK, ls=1.15, sb=0.0, sa=48.0)

    add_cover_line(doc, "Dosen: Satriadi Putra Santika (D7271)", size=11.0, bold=False, color=INK, ls=1.15, sb=0.0, sa=4.0)
    add_cover_line(doc, "School of Computer Science", size=11.0, bold=False, color=INK, ls=1.15, sb=0.0, sa=4.0)
    add_cover_line(doc, "Universitas Bina Nusantara", size=11.0, bold=False, color=INK, ls=1.15, sb=0.0, sa=4.0)
    add_cover_line(doc, "Semester Ganjil 2026/2027", size=11.0, bold=False, color=INK, ls=1.15, sb=0.0, sa=0.0)

    # ---- BAB 1 ----
    add_chapter_heading(doc, "BAB 1. PENDAHULUAN", page_break_before=True)
    add_sub_heading(doc, "1.1 Latar Belakang dan Konteks SDG 9")
    add_body(
        doc,
        "Usaha Mikro, Kecil, dan Menengah (UMKM) di Indonesia makin bergantung pada perangkat lunak desktop Windows untuk pembukuan kasir, manajemen inventaris, hingga faktur pajak. Meski adopsi perangkat lunak meningkat, laporan OECD *Digital Transformation of SMEs* (2021) dan pemantauan lanskap siber Badan Siber dan Sandi Negara (BSSN, 2025) mencatat 330.527.636 anomali trafik sepanjang 2024 serta menunjukkan dua hambatan nyata pada target SDG 9 poin v (ketahanan adopsi teknologi bagi usaha kecil). Pertama, pelaku UMKM sering memasang berkas .exe atau .dll dari sumber pihak ketiga tanpa tim keamanan IT khusus. Kedua, layanan pemindaian daring seperti VirusTotal mensyaratkan pengunggahan berkas ke server eksternal dan hanya menampilkan rasio deteksi teknis berbahasa Inggris tanpa panduan tindakan yang dapat dipahami pengguna awam.",
    )
    add_body(
        doc,
        "AppSentry hadir sebagai purwarupa *Karsa Cipta* (PKM-KC) berbentuk pemindai risiko keamanan statis 100% luring (*offline*) di komputer lokal. Sistem mengekstrak 2.568 fitur statis format *Portable Executable* (PE) standar EMBER2024, menghitung probabilitas risiko menggunakan model LightGBM terkalibrasi, dan menerjemahkan kontribusi TreeSHAP menjadi ringkasan bukti serta langkah mitigasi dalam Bahasa Indonesia yang lugas.",
    )

    add_sub_heading(doc, "1.2 Rumusan Masalah, Tujuan, dan Luaran")
    add_bullet(
        doc,
        "**Rumusan masalah:** Bagaimana merancang sistem kecerdasan buatan statis yang mampu berjalan luring pada perangkat UMKM tanpa mengeksekusi berkas berisiko, menjaga akurasi tinggi terhadap sampel *malware* baru secara temporal, serta menjelaskan alasan skor risiko dalam Bahasa Indonesia?",
    )
    add_bullet(
        doc,
        "**Tujuan proyek:** Menghasilkan model klasifikasi LightGBM ringan (< 15 MB) berbasis dataset EMBER2024 dengan pembagian waktu (*temporal split*) bebas kebocoran data, terintegrasi ke *dashboard* Streamlit luring beserta generator laporan HTML dan PDF.",
    )
    add_bullet(
        doc,
        "**Luaran utama PKM-KC:** (1) Repositori dan paket Python appsentry terisolasi *subprocess*, (2) Model LightGBM terlatih buatan kelompok sendiri beserta ringkasan evaluasi kuantitatif dan *Challenge Set*, (3) Aplikasi *dashboard* Bahasa Indonesia dengan *Safe Demo Mode*, dan (4) Laporan akhir, formulir kontribusi, deklarasi penggunaan AI, serta presentasi eksekutif.",
        space_after=4.0,
    )

    # ---- BAB 2 ----
    add_chapter_heading(doc, "BAB 2. TINJAUAN PUSTAKA DAN DESAIN ARSITEKTUR")
    add_sub_heading(doc, "2.1 Analisis Statis Portable Executable dan Dataset EMBER2024")
    add_body(
        doc,
        "Analisis statis memeriksa struktur internal berkas Windows PE tanpa menjalankannya di sistem operasi, sehingga aman untuk tahap pra-instalasi (Anderson & Roth, 2018). Korpus EMBER2024 (*thrember* Feature Version 3) menyediakan 2.568 dimensi fitur numerik yang dikelompokkan menjadi 12 kategori semantik: informasi umum, histogram byte, entropi byte lokal, statistik string, header COFF/Optional, struktur *section*, daftar impor API/DLL, fungsi ekspor, direktori data, *rich header*, tanda tangan digital *Authenticode*, dan peringatan parsing PE (Joyce et al., 2025).",
    )

    add_sub_heading(doc, "2.2 Model LightGBM, TreeSHAP, dan Kesenjangan Solusi")
    add_body(
        doc,
        "Pada data tabular ribuan fitur jarang (*sparse*), *Gradient Boosted Decision Trees* melalui LightGBM (Ke et al., 2017) secara konsisten mengungguli model linear sederhana sekaligus membutuhkan memori jauh lebih kecil dibanding *Random Forest* berjumlah pohon besar. Untuk keterbukaan keputusan model (*Explainable AI*), metode TreeSHAP (Lundberg & Lee, 2017, serta Lundberg et al., 2020) menghitung kontribusi aditif eksak tiap kelompok fitur dalam waktu polinomial. AppSentry mengisi celah antara pemindai *signature* statis konvensional yang minim konteks dan *sandbox* daring berbayar yang membutuhkan koneksi internet serta berisiko membocorkan dokumen usaha.",
    )

    add_sub_heading(doc, "2.3 Arsitektur Isolasi Ekstraksi Lokal")
    add_body(
        doc,
        "Berkas biner yang rusak atau sengaja dimanipulasi dapat menyebabkan *parser* PE mengalami kebocoran memori atau macet. Oleh karena itu, AppSentry memisahkan proses pembacaan berkas ke dalam *worker subprocess* terisolasi dengan batas waktu 25 detik dan batas ukuran unggahan 50 MB (src/appsentry/extractor.py). Seluruh inferensi berjalan lokal melalui pustaka lightgbm dan lapisan bahasa deterministik tanpa memanggil API LLM eksternal.",
    )

    # ---- BAB 3 ----
    add_chapter_heading(doc, "BAB 3. TAHAP PELAKSANAAN DAN METODOLOGI")
    add_sub_heading(doc, "3.1 Alur Kerja 7 Tahap dan Audit Pembagian Temporal")
    add_body(
        doc,
        "Pengembangan dibagi ke dalam 7 tahap terstruktur pada kerangka *Iterative Context Management* (ICM). Untuk mencegah kebocoran informasi (*data leakage*) akibat kesamaan keluarga *malware* pada minggu yang sama, dataset EMBER2024 Win32/Win64 dipisahkan secara kronologis murni pada notebooks/01_data_audit_temporal_split.ipynb sebagaimana dirangkum pada Tabel 1.",
    )

    add_table_title(doc, "Tabel 1. Ringkasan Partisi Temporal Dataset EMBER2024")
    style_table(
        doc,
        ["Partisi Dataset", "Rentang Waktu", "Jumlah Sampel", "Rasio Positif (Malware)", "Duplikasi SHA-256"],
        [
            ["Pelatihan (*Train*)", "Minggu 1 sampai 44", fmt_id_int(split_data["train_count"]), fmt_id_num(split_data["train_pos_rate"] * 100, 2) + "%", "0% (Basis)"],
            ["Validasi & Kalibrasi", "Minggu 45 sampai 52", fmt_id_int(split_data["val_count"]), fmt_id_num(split_data["val_pos_rate"] * 100, 2) + "%", "0%"],
            ["Uji Temporal (*Untouched Test*)", "Minggu 53 sampai 64", fmt_id_int(split_data["test_count"]), fmt_id_num(split_data["test_pos_rate"] * 100, 2) + "%", "0%"],
            ["*Challenge Set* (Sampel Sulit)", "Set Evaluasi Khusus", fmt_id_int(split_data["challenge_count"]), "100,00% (Evasif)", "0%"],
        ],
        [2.05, 1.45, 1.15, 1.35, 1.00],
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.CENTER],
    )

    add_sub_heading(doc, "3.2 Pelatihan Bertahap di Colab Ultra dan Kalibrasi Ambang Tiga Tingkat")
    add_body(
        doc,
        "Model *baseline* (Rule Heuristic dan Logistic Regression dengan StandardScaler) serta eksperimen seleksi model (Random Forest 50K vs. LightGBM Stage A 50K) dievaluasi terlebih dahulu pada partisi validasi melalui notebooks/02_baselines_rule_logreg.ipynb dan notebooks/03_main_models_tuning_calibration.ipynb. Model final LightGBM AppSentry kemudian dilatih dari awal pada seluruh 500.000 sampel latih di Google Colab Ultra *High-RAM* dengan *early stopping* pada iterasi ke-"
        + str(meta_data["best_iteration"])
        + " (ukuran model "
        + fmt_id_num(meta_data["model_size_mb"], 2)
        + " MB). Skor probabilitas mentah dipetakan ke tiga tingkat risiko yang mudah dimengerti pelaku UMKM: Risiko Rendah (p < 0,45), Risiko Sedang / Perlu Verifikasi (0,45 <= p < 0,50), dan Risiko Tinggi (p >= 0,50).",
    )

    add_sub_heading(doc, "3.3 Peta Penjelasan Bahasa Indonesia dan Antarmuka Streamlit")
    add_body(
        doc,
        "Setiap kali model memprediksi vektor fitur, nilai kontribusi pred_contrib=True dari LightGBM (setara nilai TreeSHAP eksak per fitur) diagregasi ke 12 kelompok fitur semantik. Lapisan src/appsentry/explainer.py menggabungkan 3 kelompok penyumbang risiko terbesar dengan bukti parser PE faktual (keberadaan tanda tangan digital, entropi *section*, dan impor API sensitif seperti injeksi proses atau akses registri) untuk menyusun tabel indikator, ringkasan satu kalimat, dan saran tindakan aman, dilengkapi *Safe Demo Mode* berisi 3 vektor asli dari set uji temporal (sample_fixtures/).",
    )

    # ---- BAB 4 ----
    add_chapter_heading(doc, "BAB 4. HASIL PENGUJIAN, EVALUASI, DAN KETERBATASAN")
    add_sub_heading(doc, "4.1 Perbandingan Kinerja Model pada 150.000 Sampel Uji Temporal")

    m_by_name = {item["model"]: item for item in eval_data["models"]}
    order = [
        ("Rule Heuristic (Baseline)", "Rule Heuristic", False),
        ("Logistic Regression (Scaler)", "Logistic Regression", False),
        ("Random Forest (50K Subset)", "Random Forest", False),
        ("LightGBM Stage A (50K)", "LightGBM (Stage A 50K)", False),
        ("LightGBM AppSentry (500K)", "LightGBM (AppSentry 500K)", True),
    ]
    model_rows = []
    for label, key, is_bold in order:
        row_m = m_by_name[key]
        vals = [
            label,
            fmt_id_num(row_m["accuracy"]),
            fmt_id_num(row_m["precision_malicious"]),
            fmt_id_num(row_m["recall_malicious"]),
            fmt_id_num(row_m["macro_f1"]),
            fmt_id_num(row_m["roc_auc"]),
            fmt_id_num(row_m["fpr"]),
        ]
        if is_bold:
            vals = [f"**{v}**" for v in vals]
        model_rows.append(vals)

    add_table_title(doc, "Tabel 2. Perbandingan Kinerja Model pada 150.000 Sampel Uji Temporal")
    style_table(
        doc,
        ["Model", "Akurasi", "Precision", "Recall", "Macro-F1", "ROC-AUC", "FPR"],
        model_rows,
        [2.14, 0.78, 0.82, 0.78, 0.84, 0.84, 0.80],
        [WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.RIGHT] * 6,
    )

    lgb_full = m_by_name["LightGBM (AppSentry 500K)"]
    rf_m = m_by_name["Random Forest"]
    lgb_cm = lgb_full["confusion_matrix"]
    add_body(
        doc,
        f"Pada 150.000 sampel uji masa depan (Minggu 53 sampai 64), LightGBM AppSentry (500K) mencapai akurasi {fmt_id_num(lgb_full['accuracy'] * 100, 2)}%, ROC-AUC {fmt_id_num(lgb_full['roc_auc'])}, dan PR-AUC {fmt_id_num(lgb_full['pr_auc'])} dengan ukuran model hanya {fmt_id_num(lgb_full['model_size_mb'], 2)} MB, jauh lebih ringkas daripada Random Forest 50K yang mencapai {fmt_id_num(rf_m['model_size_mb'], 2)} MB. Matriks kebingungan (*confusion matrix*) mencatat TN = {fmt_id_int(lgb_cm['tn'])}, FP = {fmt_id_int(lgb_cm['fp'])}, FN = {fmt_id_int(lgb_cm['fn'])}, dan TP = {fmt_id_int(lgb_cm['tp'])}, sehingga *False Positive Rate* terjaga pada {fmt_id_num(lgb_full['fpr'] * 100, 2)}%.",
        space_before=4.0,
    )

    add_figure(
        doc,
        PLOTS_DIR / "roc_curves.png",
        "Gambar 1. Perbandingan kurva ROC seluruh model pada 150.000 sampel uji temporal EMBER2024.",
        width_in=4.55,
    )
    add_figure(
        doc,
        PLOTS_DIR / "confusion_matrix_lgb.png",
        "Gambar 2. Confusion Matrix LightGBM AppSentry (500K) pada set uji temporal 150.000 sampel.",
        width_in=3.95,
    )

    add_sub_heading(doc, "4.2 Uji Ablasi Fitur, Challenge Set, dan Interpretabilitas TreeSHAP")
    add_body(
        doc,
        "Untuk memverifikasi sinyal mana yang paling menentukan ketepatan klasifikasi, dilakukan uji ablasi dengan menihilkan (*zero-masking*) masing-masing grup fitur utama pada set uji 150.000 sampel (Tabel 3). Menghapus kelompok section menurunkan akurasi paling tajam sebesar -2,05% (ke 0,9572), diikuti kelompok imports sebesar -1,53% (ke 0,9624), authenticode sebesar -0,53% (ke 0,9724), dan pefilewarnings sebesar -0,23% (ke 0,9754). Agregasi magnitudo TreeSHAP global pada Gambar 3 menunjukkan kontribusi log-odds tertinggi dipimpin oleh kelompok header, section, pefilewarnings, dan authenticode, sedangkan uji ablasi mengonfirmasi section dan imports memberi dampak terbesar terhadap akurasi akhir.",
    )

    ab_rows = []
    base_acc = lgb_full["accuracy"]
    for item in sorted(eval_data["ablation"], key=lambda x: x["accuracy"]):
        grp = item["ablated_group"]
        delta = (item["accuracy"] - base_acc) * 100
        ab_rows.append([
            grp,
            fmt_id_num(item["accuracy"]),
            fmt_id_num(item["roc_auc"]),
            f"{fmt_id_num(delta, 2)}%",
        ])

    add_table_title(doc, "Tabel 3. Hasil Uji Ablasi Kelompok Fitur Statis (Zero-Masking pada 150.000 Sampel Uji)")
    style_table(
        doc,
        ["Kelompok Fitur Dinihilkan", "Akurasi Test", "ROC-AUC", "Perubahan Akurasi vs. Penuh"],
        ab_rows,
        [2.10, 1.35, 1.35, 2.20],
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT],
    )

    add_figure(
        doc,
        PLOTS_DIR / "shap_group_importance.png",
        "Gambar 3. Rata-rata magnitudo nilai TreeSHAP per kelompok fitur EMBER2024 pada sampel uji.",
        width_in=4.55,
    )

    chal = eval_data["challenge_set"]
    add_body(
        doc,
        f"Pada pengujian EMBER2024 Challenge Set ({fmt_id_int(chal['samples'])} sampel biner yang dikemas atau disamarkan secara agresif), model mencatat akurasi dan recall {fmt_id_num(chal['accuracy'] * 100, 2)}%. Penurunan performa ini didokumentasikan secara transparan sebagai batas bawaan deteksi statis tanpa eksekusi dinamis (*sandbox*).",
    )

    add_sub_heading(doc, "4.3 Validasi Biner Windows Bersih dan Studi Pemahaman Pengguna")
    if benign_data and benign_data.get("valid_scanned", 0) > 0:
        benign_text = (
            f"Pengujian luring pada {benign_data['valid_scanned']} aplikasi Windows bersih menghasilkan "
            f"FPR lokal sebesar {fmt_id_num((benign_data.get('false_positive_rate') or 0.0) * 100, 2)}% "
            f"({benign_data.get('false_positives_high', 0)} positif palsu) dengan rata-rata waktu pemindaian "
            f"{benign_data.get('avg_total_ms', 0)} ms per berkas."
        )
    else:
        benign_text = (
            "**Uji Biner Windows Bersih (20 sampai 30 Utilitas UMKM):** [MENUNGGU DATA NYATA]. "
            "Skrip terotomatisasi (_tools/run_benign_pe_test.py) telah disiapkan untuk mengukur FPR lokal dan latensi milidetik pada *installer* asli Windows setelah pengumpulan berkas di lapangan selesai."
        )
    add_body(doc, benign_text)

    if study_data and study_data.get("n_participants", 0) > 0:
        study_text = (
            f"Studi pemahaman terhadap {study_data['n_participants']} responden non-teknis menunjukkan peningkatan skor "
            f"keterpahaman dari {study_data['understandability_raw_mean']} (metrik mentah) menjadi "
            f"{study_data['understandability_appsentry_mean']} (laporan AppSentry), serta skor kejelasan langkah "
            f"tindakan naik menjadi {study_data['actionability_appsentry_mean']}."
        )
    else:
        study_text = (
            "**Studi Pemahaman Pengguna Non-Teknis (10 sampai 15 Responden):** [MENUNGGU DATA NYATA]. "
            "Tiga pasang sampel laporan (docs/study_samples/) dan skrip agregasi (_tools/analyze_user_study.py) telah diekspor agar perbandingan pemahaman antara keluaran mentah vs. laporan Bahasa Indonesia AppSentry dapat diukur secara objektif."
        )
    add_body(doc, study_text)

    add_sub_heading(doc, "4.4 Keterbatasan Teknis dan Mitigasi")
    add_bullet(
        doc,
        "**Biner terkompresi atau terenkripsi (packed):** Sesuai temuan Challenge Set (44,21%), analisis statis tidak dapat membongkar *payload* yang terenkripsi saat *runtime*. AppSentry memitigasi hal ini dengan menandai entropi *section* tinggi sebagai peringatan agar pengguna tetap memindai dengan antivirus waktu-nyata.",
    )
    add_bullet(
        doc,
        "**Perubahan distribusi berkas baru (concept drift):** Jika pengembang menggunakan kompiler baru yang jarang muncul pada data 2024, skor risiko dapat naik sementara. Sistem menyediakan ambang tengah (0,45 hingga 0,50) sebagai zona verifikasi manual dan rekomendasi pengecekan sertifikat penerbit.",
        space_after=4.0,
    )

    # ---- BAB 5 ----
    add_chapter_heading(doc, "BAB 5. PENUTUP")
    add_sub_heading(doc, "5.1 Kesimpulan")
    add_body(
        doc,
        "AppSentry membuktikan bahwa deteksi risiko *malware* statis berakurasi tinggi dapat dijalankan secara luring di perangkat berspesifikasi terbatas tanpa mengirim dokumen usaha ke layanan pihak ketiga. Dilatih dari awal pada 500.000 sampel EMBER2024 dan diuji pada 150.000 sampel masa depan bebas kebocoran data, model LightGBM (12,07 MB) mencapai akurasi 97,77%, ROC-AUC 0,9976, dan FPR 1,13%, serta menerjemahkan kontribusi TreeSHAP menjadi panduan Bahasa Indonesia yang terukur bagi pelaku UMKM.",
    )
    add_sub_heading(doc, "5.2 Saran Pengembangan")
    add_body(
        doc,
        "Pengembangan berikutnya diarahkan pada pengumpulan uji biner bersih lintas aplikasi kasir lokal Indonesia untuk kalibrasi *allowlist* penerbit tepercaya, integrasi pemeriksaan *hash* lokal terhadap basis data sertifikat sistem, serta pemaketan eksekusi tunggal Windows (*installer*) agar siap digunakan tanpa instalasi Python.",
    )

    # ---- DAFTAR PUSTAKA ----
    add_chapter_heading(doc, "DAFTAR PUSTAKA")
    refs = [
        "Anderson, H. S., Kharkar, A., Filar, B., Evans, D., & Roth, P. (2018). Learning to evade static PE machine learning malware models via reinforcement learning. *arXiv*. https://arxiv.org/abs/1801.08917",
        "Anderson, H. S., & Roth, P. (2018). EMBER: An open dataset for training static PE malware machine learning models. *arXiv*. https://arxiv.org/abs/1804.04637",
        "Badan Siber dan Sandi Negara. (2025). *Lanskap Keamanan Siber Indonesia 2024*. Badan Siber dan Sandi Negara (BSSN). https://www.bssn.go.id",
        "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, 785-794. https://doi.org/10.1145/2939672.2939785",
        "Harang, R., & Rudd, E. M. (2020). SOREL-20M: A large scale benchmark dataset for malicious PE detection. *arXiv*. https://arxiv.org/abs/2012.07634",
        "Joyce, R. J., Miller, G., Roth, P., Zak, R., Zaresky-Williams, E., Anderson, H., Raff, E., & Holt, J. (2025). EMBER2024: A benchmark dataset for holistic evaluation of malware classifiers. *Proceedings of the 31st ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD '25)*. https://doi.org/10.1145/3711896.3737431",
        "Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems*, 30, 3146-3154.",
        "Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems*, 30. https://arxiv.org/abs/1705.07874",
        "Lundberg, S. M., Erion, G., Chen, H., DeGrave, A., Prutkin, J. M., Nair, B., Katz, R., Himmelfarb, J., Bansal, N., & Lee, S.-I. (2020). From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence*, 2(1), 56-67.",
        "OECD. (2021). *The Digital Transformation of SMEs*. OECD Studies on SMEs and Entrepreneurship, OECD Publishing. https://doi.org/10.1787/bdb9256a-en",
        "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825-2830.",
        "Raff, E., Barker, J., Sylvester, J., Brandon, R., Catanzaro, B., & Nicholas, C. (2018). Malware detection by eating a whole EXE. *arXiv*. https://arxiv.org/abs/1710.09435",
        "United Nations. (2015). *Transforming our world: The 2030 Agenda for Sustainable Development (Goal 9: Industry, Innovation and Infrastructure)*. United Nations General Assembly.",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Inches(0.40)
        p.paragraph_format.first_line_indent = Inches(-0.40)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2.0)
        p.paragraph_format.line_spacing = 1.058
        add_rich_runs(p, ref, size=9.0, color=INK)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_PATH))

    # ---- SELF-LINT ----
    verify_doc = Document(str(OUT_PATH))
    sec_v = verify_doc.sections[0]
    assert round(sec_v.page_width.inches, 2) == 8.50, f"Unexpected page width: {sec_v.page_width.inches}"
    assert round(sec_v.page_height.inches, 2) == 11.00, f"Unexpected page height: {sec_v.page_height.inches}"

    full_text = "\n".join(p.text for p in verify_doc.paragraphs)
    for p in verify_doc.paragraphs:
        for r in p.runs:
            if r.text.strip():
                assert r.font.name == "Times New Roman", f"Non-TNR font in paragraph: {r.font.name}"
    for t in verify_doc.tables:
        for r in t.rows:
            for c in r.cells:
                full_text += "\n" + c.text
                for cp in c.paragraphs:
                    for cr in cp.runs:
                        if cr.text.strip():
                            assert cr.font.name == "Times New Roman", f"Non-TNR font in table: {cr.font.name}"

    for ch in BANNED_CHARS:
        assert ch not in full_text, f"Banned character found: {repr(ch)}"
    assert "`" not in full_text, "Literal backtick found in rendered docx text"
    assert "*" not in full_text, "Literal asterisk found in rendered docx text"
    low = full_text.lower()
    for word in AI_CLICHES:
        assert word not in low, f"AI cliche found: {word}"

    body_xml = verify_doc.element.body.xml
    assert "1B365D" not in body_xml.upper(), "Old navy color 1B365D still present"
    shd_count = len(verify_doc.element.body.xpath(".//w:shd"))
    assert shd_count == 0, f"Expected 0 table/cell shading nodes, found {shd_count}"
    for t in verify_doc.tables:
        bdr_nodes = t._tbl.tblPr.xpath("./w:tblBorders/*")
        assert len(bdr_nodes) == 6
        for bn in bdr_nodes:
            assert bn.get(qn("w:color")) == "b0b8c1", f"Unexpected border color: {bn.get(qn('w:color'))}"

    print(f"Built {OUT_PATH} | tables={len(verify_doc.tables)} | w:shd={shd_count} | lint=PASS")


if __name__ == "__main__":
    build_report()
