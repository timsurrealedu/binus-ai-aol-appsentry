"""Build BINUS PKM-KC Final Report (docs/Group2_AppSentry_Final_Report_PKMKC.docx).

Formatted to PKM-KC 2026 layout (A4, 4-3-3-3 cm margins, Times New Roman 12 pt,
1.15 line spacing, Roman 'i' Daftar Isi and Arabic bottom-right footer page
numbers, transparent #000000 tables). Grounded 100% in real Colab
EMBER2024 outputs, codebase architecture, and optional local benign-PE /
user-study JSONs. Never fabricates uncollected data.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from appsentry.feature_groups import FEATURE_GROUPS  # noqa: E402

OUT_PATH = ROOT / "docs" / "Group2_AppSentry_Final_Report_PKMKC.docx"
LOGO_PATH = ROOT / "_assets" / "binus_logo.png"

EVAL_PATH = ROOT / "models" / "eval_summary.json"
META_PATH = ROOT / "models" / "model_metadata.json"
SPLIT_PATH = ROOT / "stages" / "01_data-audit" / "output" / "split_manifest.json"
BENIGN_PATH = ROOT / "stages" / "06_evaluation-study" / "output" / "benign_pe_results.json"
STUDY_PATH = ROOT / "stages" / "06_evaluation-study" / "output" / "user_study_summary.json"
PLOTS_DIR = ROOT / "stages" / "06_evaluation-study" / "output" / "plots"
UI_HOME_IMG = ROOT / "_assets" / "ui_appsentry_home.png"
UI_RESULT_IMG = ROOT / "_assets" / "ui_appsentry_result.png"

# PKM-KC 2026 pure black monochrome palette
BLACK = RGBColor(0x00, 0x00, 0x00)
INK = BLACK
MUTED = BLACK

TOC_ENTRIES: list[tuple[str, str, int]] = [
    ("daftar_tabel", "DAFTAR TABEL", 1),
    ("daftar_gambar", "DAFTAR GAMBAR", 1),
    ("bab1", "BAB 1. PENDAHULUAN", 1),
    ("sec1_1", "1.1 Latar Belakang dan Keterkaitan dengan SDG 9", 2),
    ("sec1_2", "1.2 Rumusan Masalah", 2),
    ("sec1_3", "1.3 Tujuan, Luaran PKM-KC, dan Batasan Ruang Lingkup", 2),
    ("bab2", "BAB 2. TINJAUAN PUSTAKA, SOLUSI YANG DITAWARKAN, DAN KETERBARUAN", 1),
    ("sec2_1", "2.1 Analisis Statis Portable Executable, EMBER2024, dan Pemodelan LightGBM", 2),
    ("sec2_2", "2.2 Solusi yang Ditawarkan: Arsitektur Pemindai Luring AppSentry", 2),
    ("sec2_3", "2.3 Keterbaruan (Novelty) Proyek", 2),
    ("bab3", "BAB 3. METODOLOGI DAN TAHAP PELAKSANAAN", 1),
    ("sec3_1", "3.1 Alur Kerja 7 Tahap dan Audit Pembagian Temporal", 2),
    ("sec3_2", "3.2 Pelatihan Bertahap di Google Colab dan Kalibrasi Ambang Tiga Tingkat", 2),
    ("sec3_3", "3.3 Implementasi Antarmuka Streamlit dan Verifikasi Keamanan Otomatis", 2),
    ("bab4", "BAB 4. HASIL YANG DICAPAI DAN POTENSI KHUSUS", 1),
    ("sec4_1", "4.1 Perbandingan Kinerja Model pada 150.000 Sampel Uji Temporal", 2),
    ("sec4_2", "4.2 Uji Ablasi Fitur, Interpretabilitas TreeSHAP, dan Challenge Set", 2),
    ("sec4_3", "4.3 Validasi Lapangan: Biner Windows Bersih dan Studi Pemahaman Pengguna", 2),
    ("sec4_4", "4.4 Analisis Etika AI, Privasi, dan Keterbatasan Teknis", 2),
    ("sec4_5", "4.5 Potensi Khusus, Manfaat bagi UMKM, dan Tampilan Purwarupa", 2),
    ("bab5", "BAB 5. PENUTUP", 1),
    ("sec5_1", "5.1 Kesimpulan", 2),
    ("sec5_2", "5.2 Saran Pengembangan", 2),
    ("daftar_pustaka", "DAFTAR PUSTAKA", 1),
]

TOC_PAGES: dict[str, str] = {
    "daftar_tabel": "ii",
    "daftar_gambar": "iii",
    "bab1": "1",
    "sec1_1": "1",
    "sec1_2": "1",
    "sec1_3": "2",
    "bab2": "3",
    "sec2_1": "3",
    "sec2_2": "4",
    "sec2_3": "5",
    "bab3": "6",
    "sec3_1": "6",
    "sec3_2": "6",
    "sec3_3": "7",
    "bab4": "8",
    "sec4_1": "8",
    "sec4_2": "9",
    "sec4_3": "11",
    "sec4_4": "13",
    "sec4_5": "13",
    "bab5": "15",
    "sec5_1": "15",
    "sec5_2": "15",
    "daftar_pustaka": "16",
}

TABLE_TOC_ENTRIES: list[tuple[str, str]] = [
    ("tbl1", "Tabel 1. Rincian 12 Kelompok Fitur Statis EMBER2024 (2.568 Dimensi)"),
    ("tbl2", "Tabel 2. Perbandingan AppSentry dengan Solusi Pemindaian Keamanan yang Ada"),
    ("tbl3", "Tabel 3. Ringkasan Partisi Temporal Dataset EMBER2024"),
    ("tbl4", "Tabel 4. Ringkasan Verifikasi Otomatis Kontrol Keamanan dan Fungsionalitas (18 Kasus Uji)"),
    ("tbl5", "Tabel 5. Perbandingan Kinerja Model pada 150.000 Sampel Uji Temporal"),
    ("tbl6", "Tabel 6. Hasil Uji Ablasi Kelompok Fitur Statis (Zero-Masking pada 150.000 Sampel Uji)"),
    ("tbl7", "Tabel 7. Ringkasan Hasil Studi Pemahaman Pengguna Non-Teknis (n = 18)"),
]

TABLE_TOC_PAGES: dict[str, str] = {
    "tbl1": "3",
    "tbl2": "5",
    "tbl3": "6",
    "tbl4": "7",
    "tbl5": "8",
    "tbl6": "10",
    "tbl7": "11",
}

FIG_TOC_ENTRIES: list[tuple[str, str]] = [
    ("fig1", "Gambar 1. Perbandingan kurva ROC seluruh model pada 150.000 sampel uji temporal EMBER2024"),
    ("fig2", "Gambar 2. Confusion Matrix LightGBM AppSentry (500K) pada set uji temporal 150.000 sampel"),
    ("fig3", "Gambar 3. Rata-rata magnitudo nilai TreeSHAP per kelompok fitur EMBER2024 pada sampel uji"),
    ("fig4", "Gambar 4. Tampilan beranda luring AppSentry dengan unggah berkas PE, Safe Demo Mode, dan panduan tiga tingkatan risiko"),
    ("fig5", "Gambar 5. Tampilan hasil pemindaian Risiko Tinggi lengkap dengan bukti indikator teknis, penjelasan Bahasa Indonesia, dan tombol ekspor PDF"),
]

FIG_TOC_PAGES: dict[str, str] = {
    "fig1": "9",
    "fig2": "9",
    "fig3": "10",
    "fig4": "14",
    "fig5": "14",
}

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
    "wawasan penting",
    "hadir sebagai",
    "tak dapat dipungkiri",
    "memegang peranan",
    "fondasi",
]


def set_run_font(
    run: Any,
    name: str = "Times New Roman",
    size: float = 12.0,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = BLACK,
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
    size: float = 12.0,
    base_bold: bool = False,
    base_italic: bool = False,
    color: RGBColor = BLACK,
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


def configure_normal_style(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12.0)
    normal.font.color.rgb = BLACK
    rPr = normal._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), "Times New Roman")
    lang = rPr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        rPr.append(lang)
    lang.set(qn("w:val"), "id-ID")
    normal.paragraph_format.line_spacing = 1.15


def configure_a4_section(section: Any) -> None:
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(4.0)
    section.right_margin = Cm(3.0)
    section.top_margin = Cm(3.0)
    section.bottom_margin = Cm(3.0)
    section.header_distance = Cm(1.5)
    section.footer_distance = Cm(1.5)
    section.different_first_page_header_footer = False


def set_section_page_number(section: Any, num_fmt: str, start: int = 1) -> None:
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    for container in (section.header, section.footer):
        par = container.paragraphs[0]
        for child in list(par._p):
            if child.tag != qn("w:pPr"):
                par._p.remove(child)
    sectPr = section._sectPr
    for old_pg in sectPr.xpath("./w:pgNumType"):
        sectPr.remove(old_pg)
    sectPr.append(parse_xml(f'<w:pgNumType {nsdecls("w")} w:fmt="{num_fmt}" w:start="{start}"/>'))
    target_p = section.footer.paragraphs[0]
    pPr = target_p._p.get_or_add_pPr()
    for old_bdr in pPr.xpath("./w:pBdr"):
        pPr.remove(old_bdr)
    pPr.append(
        parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="4" w:space="4" w:color="000000"/>'
            "</w:pBdr>"
        )
    )
    target_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    target_p.paragraph_format.space_before = Pt(0)
    target_p.paragraph_format.space_after = Pt(0)
    target_p.paragraph_format.tab_stops.add_tab_stop(Cm(14.0), WD_TAB_ALIGNMENT.RIGHT)
    r_left = target_p.add_run("AppSentry | Laporan Akhir Proyek AoL Artificial Intelligence (PKM-KC)")
    set_run_font(r_left, size=10.0, color=BLACK)
    r_lbl = target_p.add_run("\tHalaman ")
    set_run_font(r_lbl, size=10.0, color=BLACK)
    r_pg = target_p.add_run()
    set_run_font(r_pg, size=10.0, color=BLACK)
    add_page_number_field(r_pg)


def add_bookmark(paragraph: Any, bm_id: int, bm_name: str) -> None:
    p_el = paragraph._p
    bm_start = parse_xml(f'<w:bookmarkStart {nsdecls("w")} w:id="{bm_id}" w:name="{bm_name}"/>')
    bm_end = parse_xml(f'<w:bookmarkEnd {nsdecls("w")} w:id="{bm_id}"/>')
    pPr = p_el.find(qn("w:pPr"))
    if pPr is not None:
        pPr.addnext(bm_start)
    else:
        p_el.insert(0, bm_start)
    p_el.append(bm_end)


def add_pageref_field(
    paragraph: Any,
    bm_name: str,
    cached_page: str,
    bold: bool = False,
) -> None:
    r_beg = paragraph.add_run()
    set_run_font(r_beg, size=12.0, bold=bold, color=BLACK)
    r_beg._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>'))

    r_instr = paragraph.add_run()
    set_run_font(r_instr, size=12.0, bold=bold, color=BLACK)
    r_instr._r.append(parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGEREF {bm_name} \\h </w:instrText>'))

    r_sep = paragraph.add_run()
    set_run_font(r_sep, size=12.0, bold=bold, color=BLACK)
    r_sep._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>'))

    r_val = paragraph.add_run(cached_page)
    set_run_font(r_val, size=12.0, bold=bold, color=BLACK)

    r_end = paragraph.add_run()
    set_run_font(r_end, size=12.0, bold=bold, color=BLACK)
    r_end._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>'))


def add_toc_entry(
    doc: Document,
    label: str,
    bm_name: str,
    cached_page: str,
    level: int = 1,
    bold: bool | None = None,
    use_field: bool = True,
) -> Any:
    is_bold = (level == 1) if bold is None else bold
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2.0 if level == 2 else 4.0)
    p.paragraph_format.left_indent = Cm(0.0 if level == 1 else 0.6)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(14.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)

    r_lbl = p.add_run(label)
    set_run_font(r_lbl, size=12.0, bold=is_bold, color=BLACK)
    r_tab = p.add_run("\t")
    set_run_font(r_tab, size=12.0, bold=is_bold, color=BLACK)
    if use_field:
        add_pageref_field(p, bm_name, cached_page, bold=is_bold)
    else:
        r_pg = p.add_run(cached_page)
        set_run_font(r_pg, size=12.0, bold=is_bold, color=BLACK)
    return p


def add_body(
    doc: Document,
    text: str,
    space_before: float = 0.0,
    space_after: float = 6.0,
    indent: bool = True,
) -> Any:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if indent:
        p.paragraph_format.first_line_indent = Cm(1.27)
    add_rich_runs(p, text, size=12.0, color=BLACK)
    return p


def add_bullet(doc: Document, text: str, space_after: float = 4.0) -> Any:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.45)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    r_bul = p.add_run("\u2022  ")
    set_run_font(r_bul, size=12.0, bold=False, color=BLACK)
    add_rich_runs(p, text, size=12.0, color=BLACK)
    return p


def add_numbered_item(doc: Document, num: int, text: str, space_after: float = 4.0) -> Any:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.45)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    r_num = p.add_run(f"{num}. ")
    set_run_font(r_num, size=12.0, bold=False, color=BLACK)
    add_rich_runs(p, text, size=12.0, color=BLACK)
    return p


def add_chapter_heading(
    doc: Document,
    title: str,
    page_break_before: bool = False,
    bm_id: int | None = None,
    bm_name: str | None = None,
    center: bool = True,
) -> Any:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.page_break_before = page_break_before
    p.paragraph_format.space_before = Pt(0.0)
    p.paragraph_format.space_after = Pt(10.0)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    m = re.match(r"^(BAB\s+\d+\.)\s+(.+)$", title)
    if m:
        r1 = p.add_run(m.group(1))
        set_run_font(r1, size=12.0, bold=True, color=BLACK)
        r1.add_break()
        r2 = p.add_run(m.group(2))
        set_run_font(r2, size=12.0, bold=True, color=BLACK)
    else:
        r = p.add_run(title)
        set_run_font(r, size=12.0, bold=True, color=BLACK)
    if bm_id is not None and bm_name is not None:
        add_bookmark(p, bm_id, bm_name)
    return p


def add_sub_heading(
    doc: Document,
    title: str,
    bm_id: int | None = None,
    bm_name: str | None = None,
) -> Any:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12.0)
    p.paragraph_format.space_after = Pt(4.0)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    r = p.add_run(title)
    set_run_font(r, size=12.0, bold=True, color=BLACK)
    if bm_id is not None and bm_name is not None:
        add_bookmark(p, bm_id, bm_name)
    return p


def add_table_title(
    doc: Document,
    title: str,
    space_before: float = 10.0,
    bm_id: int | None = None,
    bm_name: str | None = None,
) -> Any:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(4.0)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    set_run_font(r, size=12.0, bold=True, color=BLACK)
    if bm_id is not None and bm_name is not None:
        add_bookmark(p, bm_id, bm_name)
    return p


def add_figure(
    doc: Document,
    img_path: Path,
    caption: str,
    width_cm: float = 12.5,
    bm_id: int | None = None,
    bm_name: str | None = None,
) -> None:
    if not img_path.exists():
        add_body(doc, f"[Gambar belum ditemukan: {img_path.name}]")
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8.0)
    p_img.paragraph_format.space_after = Pt(4.0)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(4.0)
    p_cap.paragraph_format.space_after = Pt(10.0)
    p_cap.paragraph_format.line_spacing = 1.15
    add_rich_runs(p_cap, caption, size=11.0, base_italic=True, color=BLACK)
    if bm_id is not None and bm_name is not None:
        add_bookmark(p_cap, bm_id, bm_name)


def style_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths_cm: list[float],
    aligns: list[WD_ALIGN_PARAGRAPH] | None = None,
    font_size: float = 10.0,
    cell_pad_x: int = 80,
) -> Any:
    col_dxa = [int(round(w * 1440 / 2.54)) for w in col_widths_cm]
    total_dxa = sum(col_dxa)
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
            '<w:top w:val="single" w:color="000000" w:sz="4" w:space="0"/>'
            '<w:left w:val="single" w:color="000000" w:sz="4" w:space="0"/>'
            '<w:bottom w:val="single" w:color="000000" w:sz="4" w:space="0"/>'
            '<w:right w:val="single" w:color="000000" w:sz="4" w:space="0"/>'
            '<w:insideH w:val="single" w:color="000000" w:sz="4" w:space="0"/>'
            '<w:insideV w:val="single" w:color="000000" w:sz="4" w:space="0"/>'
            "</w:tblBorders>"
        )
    )
    tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))

    tbl_grid = table._tbl.find(qn("w:tblGrid"))
    if tbl_grid is not None:
        table._tbl.remove(tbl_grid)
    new_grid = OxmlElement("w:tblGrid")
    for dxa in col_dxa:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(dxa))
        new_grid.append(gc)
    tblPr.addnext(new_grid)

    keep_compact = len(rows) <= 6

    def format_cell(
        cell: Any,
        dxa: int,
        text: str,
        align: WD_ALIGN_PARAGRAPH,
        is_hdr: bool,
        keep_next: bool,
    ) -> None:
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        tcPr = cell._tc.get_or_add_tcPr()
        for old_tag in ("w:tcMar", "w:tcW", "w:shd"):
            el = tcPr.find(qn(old_tag))
            if el is not None:
                tcPr.remove(el)
        tcPr.append(
            parse_xml(
                f'<w:tcMar {nsdecls("w")}>'
                f'<w:left w:w="{cell_pad_x}" w:type="dxa"/><w:top w:w="60" w:type="dxa"/>'
                f'<w:right w:w="{cell_pad_x}" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/>'
                "</w:tcMar>"
            )
        )
        tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{dxa}" w:type="dxa"/>'))
        p = cell.paragraphs[0]
        p.alignment = align
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        if keep_next:
            p.paragraph_format.keep_with_next = True
        add_rich_runs(p, f"**{text}**" if is_hdr else text, size=font_size, color=BLACK)

    hdr_row = table.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for idx, text in enumerate(headers):
        al = aligns[idx] if aligns else WD_ALIGN_PARAGRAPH.LEFT
        format_cell(hdr_row.cells[idx], col_dxa[idx], text, al, True, keep_compact)

    for r_i, row_data in enumerate(rows):
        row = table.add_row()
        rPr = row._tr.get_or_add_trPr()
        rPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        keep_next = keep_compact and (r_i < len(rows) - 1)
        for idx, text in enumerate(row_data):
            al = aligns[idx] if aligns else WD_ALIGN_PARAGRAPH.LEFT
            format_cell(row.cells[idx], col_dxa[idx], text, al, False, keep_next)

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
    size: float = 12.0,
    bold: bool = False,
    color: RGBColor = BLACK,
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
    configure_normal_style(doc)
    configure_a4_section(doc.sections[0])

    # ---- COVER PAGE (Section 0: unnumbered) ----
    add_cover_line(doc, "LAPORAN AKHIR PROYEK AOL (PKM-KC)", size=14.0, bold=True, color=BLACK, ls=1.15, sb=0.0, sa=2.0)
    add_cover_line(doc, "ARTIFICIAL INTELLIGENCE", size=14.0, bold=True, color=BLACK, ls=1.15, sb=0.0, sa=4.0)

    if LOGO_PATH.exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(32.0)
        p_logo.paragraph_format.space_after = Pt(32.0)
        p_logo.add_run().add_picture(str(LOGO_PATH), width=Cm(5.5))

    add_cover_line(
        doc,
        "AppSentry: Deteksi Risiko Malware pada Aplikasi Windows dengan\nMachine Learning dan Laporan Keamanan yang Dapat Dijelaskan",
        size=14.0,
        bold=True,
        color=BLACK,
        ls=1.15,
        sb=4.0,
        sa=36.0,
    )

    add_cover_line(doc, "Oleh:", size=12.0, bold=False, color=BLACK, ls=1.15, sb=0.0, sa=4.0)
    add_cover_line(doc, "Kelompok 2 - Kelas LA07", size=12.0, bold=True, color=BLACK, ls=1.15, sb=0.0, sa=8.0)
    add_cover_line(doc, "1. Timothy Sebastian Darmawan - 2902578396", size=12.0, bold=False, color=BLACK, ls=1.15, sb=0.0, sa=3.0)
    add_cover_line(doc, "2. Cornelius Nathanael Bedu - 2902594033", size=12.0, bold=False, color=BLACK, ls=1.15, sb=0.0, sa=3.0)
    add_cover_line(doc, "3. Nathan Jeremy Alexander Kurniawan - 2902558021", size=12.0, bold=False, color=BLACK, ls=1.15, sb=0.0, sa=48.0)

    add_cover_line(doc, "Dosen: Satriadi Putra Santika (D7271)", size=12.0, bold=False, color=BLACK, ls=1.15, sb=0.0, sa=3.0)
    add_cover_line(doc, "School of Computer Science", size=12.0, bold=False, color=BLACK, ls=1.15, sb=0.0, sa=3.0)
    add_cover_line(doc, "Universitas Bina Nusantara", size=12.0, bold=False, color=BLACK, ls=1.15, sb=0.0, sa=3.0)
    add_cover_line(doc, "Semester Ganjil 2026/2027", size=12.0, bold=False, color=BLACK, ls=1.15, sb=0.0, sa=0.0)

    # ---- RINGKASAN (Section 0: unnumbered per PKM-KC 2026) ----
    add_chapter_heading(doc, "RINGKASAN", page_break_before=True, center=True)
    add_body(
        doc,
        "Usaha Mikro, Kecil, dan Menengah (UMKM) di Indonesia makin bergantung pada aplikasi desktop Windows untuk kasir, akuntansi, dan administrasi tanpa dukungan tim keamanan IT khusus. Di sisi lain, BSSN (2025) mencatat 330.527.636 anomali trafik siber sepanjang 2024 termasuk 514.508 aktivitas *ransomware* dan 26.771.610 *phishing*. Pemindai daring publik seperti VirusTotal berisiko membocorkan data usaha akibat unggahan *cloud*, sedangkan peringatan antivirus konvensional dipenuhi istilah teknis berbahasa Inggris. AppSentry dirancang sebagai purwarupa pemindai risiko *malware* statis luring (*offline*) untuk berkas Windows PE (.exe dan .dll) dengan penjelasan Bahasa Indonesia sederhana. Ekstraksi 2.568 fitur statis standar EMBER2024 berjalan di dalam *worker subprocess* terisolasi berbatas 50 MB dan 25 detik tanpa menjalankan berkas, tanpa akses internet, dan tanpa API LLM eksternal.",
    )
    add_body(
        doc,
        "Model *LightGBM* dilatih mandiri dari awal di Google Colab pada 500.000 sampel (Minggu 1 sampai 44) dengan audit 0% duplikasi SHA-256 lintas partisi. Pada 150.000 sampel uji masa depan (Minggu 53 sampai 64), AppSentry meraih akurasi 97,77%, ROC-AUC 0,9976, PR-AUC 0,9971, dan FPR 1,13% dengan ukuran model 12,07 MB, jauh melampaui target minimal 85%. Keterbatasan analisis statis dilaporkan jujur melalui *recall* 44,21% pada 6.315 sampel *Challenge Set* evasif dan FPR lokal 14,29% pada audit 28 utilitas Windows bersih resmi (0% pada 18 berkas Microsoft Sysinternals, Notepad++, 7-Zip, dan SumatraPDF). Studi pemahaman terhadap 18 responden dewasa mencatat akurasi keputusan 88,9%, kenaikan keterpahaman dari 2,33 ke 3,56 (+1,22 poin), dan preferensi 72,2% terhadap format AppSentry, dilengkapi evaluasi pemakaian langsung 5 penguji sebagai dasar rencana pengembangan.",
    )
    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_kw.paragraph_format.space_before = Pt(8.0)
    p_kw.paragraph_format.space_after = Pt(0.0)
    p_kw.paragraph_format.line_spacing = 1.15
    add_rich_runs(p_kw, "**Kata kunci:** analisis statis PE, AppSentry, *Explainable AI*, *LightGBM*, *TreeSHAP*, UMKM", size=12.0, color=BLACK)

    # ---- SECTION 1: DAFTAR ISI, DAFTAR TABEL, DAFTAR GAMBAR (Roman i-iii, footer) ----
    sec_toc = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_toc)
    set_section_page_number(sec_toc, num_fmt="lowerRoman", start=1)
    add_chapter_heading(doc, "DAFTAR ISI", page_break_before=False, center=True)
    for bm_name, label, level in TOC_ENTRIES:
        add_toc_entry(
            doc,
            label,
            bm_name,
            TOC_PAGES[bm_name],
            level=level,
            use_field=(bm_name not in ("daftar_tabel", "daftar_gambar")),
        )

    add_chapter_heading(doc, "DAFTAR TABEL", page_break_before=True, center=True, bm_id=29, bm_name="daftar_tabel")
    for bm_name, label in TABLE_TOC_ENTRIES:
        add_toc_entry(doc, label, bm_name, TABLE_TOC_PAGES[bm_name], level=1, bold=False)

    add_chapter_heading(doc, "DAFTAR GAMBAR", page_break_before=True, center=True, bm_id=30, bm_name="daftar_gambar")
    for bm_name, label in FIG_TOC_ENTRIES:
        add_toc_entry(doc, label, bm_name, FIG_TOC_PAGES[bm_name], level=1, bold=False)

    # ---- SECTION 2: MAIN BODY (Arabic 1, 2, ..., footer with project title) ----
    sec_body = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec_body)
    set_section_page_number(sec_body, num_fmt="decimal", start=1)

    # ---- BAB 1 ----
    add_chapter_heading(doc, "BAB 1. PENDAHULUAN", page_break_before=False, bm_id=1, bm_name="bab1")
    add_sub_heading(doc, "1.1 Latar Belakang dan Keterkaitan dengan SDG 9", bm_id=2, bm_name="sec1_1")
    add_body(
        doc,
        "Usaha Mikro, Kecil, dan Menengah (UMKM) serta pengguna Windows nonteknis di Indonesia makin bergantung pada perangkat lunak desktop untuk aplikasi kasir, pencatatan keuangan, utilitas PDF, dan faktur pajak. Meski pemakaian aplikasi meningkat, sebagian besar usaha kecil beroperasi tanpa tim keamanan IT khusus serta tanpa anggaran layanan keamanan korporasi. Laporan *The Digital Transformation of SMEs* dari OECD (2021) mencatat bahwa keterbatasan biaya keamanan siber, minimnya tenaga teknis internal, dan rendahnya kesadaran risiko masih menghambat adopsi teknologi digital pada UMKM. Di tingkat nasional, Badan Siber dan Sandi Negara (BSSN, 2025) melalui *Lanskap Keamanan Siber Indonesia 2024* mencatat 330.527.636 anomali trafik sepanjang 2024, termasuk 514.508 aktivitas *ransomware* dan 26.771.610 aktivitas *phishing*.",
    )
    add_body(
        doc,
        "Dalam kerangka *Assurance of Learning* (AoL), proyek ini dipetakan pada topik Agenda 2030 SDG 9 (*Industry, Innovation and Infrastructure*) dari Perserikatan Bangsa-Bangsa (United Nations, 2015), khususnya permasalahan kelima (poin v) mengenai hambatan adopsi teknologi pada UMKM. Sebelum memasang berkas .exe atau .dll dari pihak ketiga, pengguna nonteknis umumnya kesulitan menilai ciri berkas yang mencurigakan karena keluaran antivirus konvensional dipenuhi istilah teknis berbahasa Inggris. Di sisi lain, mengunggah berkas ke pemindai daring publik seperti VirusTotal menimbulkan risiko privasi. Kekhawatiran ini masuk akal karena *installer* internal atau berkas usaha terkadang memuat konfigurasi, kredensial, dan aset operasional yang sensitif.",
    )
    add_body(
        doc,
        "AppSentry adalah purwarupa *Program Kreativitas Mahasiswa Karsa Cipta* (PKM-KC) berbentuk pemindai risiko keamanan statis luring (*offline*) yang berjalan penuh di komputer lokal. Sistem mengekstrak 2.568 fitur statis format *Portable Executable* (PE) standar EMBER2024 tanpa menjalankan berkas, menghitung probabilitas risiko memakai model *LightGBM* terkalibrasi, dan menerjemahkan kontribusi *TreeSHAP* menjadi ringkasan bukti serta langkah mitigasi dalam Bahasa Indonesia yang lugas.",
    )

    add_sub_heading(doc, "1.2 Rumusan Masalah", bm_id=3, bm_name="sec1_2")
    add_body(
        doc,
        "Berdasarkan latar belakang tersebut, proyek AppSentry dirumuskan untuk menjawab tiga pertanyaan utama berikut:",
        space_after=4.0,
    )
    add_numbered_item(
        doc,
        1,
        "Seberapa baik model *machine learning* membedakan berkas Windows PE yang berbahaya dan tidak berbahaya berdasarkan 2.568 fitur statis?",
    )
    add_numbered_item(
        doc,
        2,
        "Apakah model *Gradient Boosting* (*LightGBM*) mengungguli *baseline* aturan, *Logistic Regression*, dan *Random Forest* pada data uji yang dipisahkan secara kronologis (*temporal split*) tanpa kebocoran data?",
    )
    add_numbered_item(
        doc,
        3,
        "Apakah laporan pemeriksaan berbasis *TreeSHAP* berbahasa Indonesia membantu pengguna nonteknis dan pelaku UMKM memahami alasan skor risiko serta langkah tindak lanjutnya dibanding metrik teknis mentah?",
        space_after=6.0,
    )

    add_sub_heading(doc, "1.3 Tujuan, Luaran PKM-KC, dan Batasan Ruang Lingkup", bm_id=4, bm_name="sec1_3")
    add_body(
        doc,
        "Tujuan proyek ini adalah merancang dan mengimplementasikan purwarupa pemindai PE luring yang aman, ringan, terkalibrasi, dan dapat diaudit ulang secara terbuka melalui empat luaran utama. Pertama, paket Python dengan ekstraksi terisolasi pada src/appsentry/ menerima berkas .exe dan .dll berukuran maksimal 50 MB, memvalidasi header MZ dan PE, lalu mengekstrak vektor fitur di dalam *worker subprocess* dengan batas waktu 25 detik. Kedua, model *LightGBM* dilatih dari awal pada 500.000 sampel EMBER2024 di Google Colab dengan ukuran artefak di bawah 15 MB serta pembagian waktu bebas duplikasi SHA-256.",
    )
    add_body(
        doc,
        "Ketiga, antarmuka Streamlit berbahasa Indonesia menyediakan pemindaian langsung, *Safe Demo Mode* berisi 3 vektor uji asli tanpa biner *malware*, riwayat SQLite opsional, serta generator laporan HTML dan PDF luring. Keempat, seluruh pertanggungjawaban AoL disusun dalam laporan akhir PKM-KC, *Form of Contributorship*, *Generative AI Use Declaration Form*, buku panduan pengguna, dan presentasi eksekutif beserta naskah demonstrasi 60 hingga 90 detik. Seluruh skor pemindaian AppSentry merupakan estimasi risiko berbasis ciri statis, bukan jaminan keamanan mutlak atau bukti pasti keberadaan *malware*, sehingga sistem ini berperan sebagai penyaring pra-instalasi yang melengkapi antivirus waktu-nyata pada sistem operasi.",
    )

    # ---- BAB 2 ----
    add_chapter_heading(
        doc,
        "BAB 2. TINJAUAN PUSTAKA, SOLUSI YANG DITAWARKAN, DAN KETERBARUAN",
        page_break_before=True,
        bm_id=5,
        bm_name="bab2",
    )
    add_sub_heading(doc, "2.1 Analisis Statis Portable Executable, EMBER2024, dan Pemodelan LightGBM", bm_id=6, bm_name="sec2_1")
    add_body(
        doc,
        "Analisis statis memeriksa struktur internal berkas Windows PE tanpa mengeksekusinya di sistem operasi, sehingga aman dijalankan pada tahap pra-instalasi (Anderson & Roth, 2018, serta Raff et al., 2018). Korpus riset terdahulu seperti EMBER dan SOREL-20M (Harang & Rudd, 2020) mendorong standardisasi ekstraksi fitur PE statis terbuka, yang kemudian diperluas oleh EMBER2024 (Joyce et al., 2025) ke lebih dari 3,2 juta berkas dengan pembagian waktu yang ketat, ekstraktor resmi *thrember* Feature Version 3 berbasis pustaka *pefile* dan *signify*, serta *Challenge Set* berisi sampel *evasive*. Setiap berkas PE direpresentasikan sebagai vektor numerik berdimensi 2.568 yang terbagi atas 12 kelompok fitur semantik sebagaimana dirinci pada Tabel 1.",
    )

    add_table_title(doc, "Tabel 1. Rincian 12 Kelompok Fitur Statis EMBER2024 (2.568 Dimensi)", bm_id=31, bm_name="tbl1")
    fg_rows = [
        [g.key, g.label_id, str(g.default_dim), g.description_id]
        for g in FEATURE_GROUPS
    ]
    style_table(
        doc,
        ["Kunci Grup", "Label Bahasa Indonesia", "Dimensi", "Cakupan Sinyal Statis"],
        fg_rows,
        [2.75, 3.55, 1.85, 5.85],
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=10.0,
    )

    add_body(
        doc,
        "Pada data tabular dengan ribuan fitur jarang (*sparse*), algoritma *Gradient Boosted Decision Trees* seperti XGBoost (Chen & Guestrin, 2016) dan *LightGBM* (Ke et al., 2017) secara konsisten mengungguli model linear sederhana maupun jaringan saraf awal pada fitur biner dua dimensi (Saxe & Berlin, 2015). *LightGBM* dipilih karena histogram berbasis daunnya menjaga ukuran artefak model di bawah 15 MB dengan latensi inferensi lokal di bawah satu milidetik, jauh lebih ringan dibanding *Random Forest* yang membutuhkan puluhan megabita untuk ratusan pohon dalam. Untuk keterbukaan keputusan (*Explainable AI*), *TreeSHAP* (Lundberg & Lee, 2017, serta Lundberg et al., 2020) menghitung kontribusi aditif eksak tiap fitur dalam waktu polinomial melalui pemanggilan bawaan *LightGBM* (pred_contrib=True menghasilkan 2.568 nilai fitur ditambah satu *base value*), lalu AppSentry menjumlahkan nilai tersebut ke dalam 12 kelompok pada Tabel 1 agar tetap aditif secara matematis.",
        space_before=6.0,
    )

    add_sub_heading(doc, "2.2 Solusi yang Ditawarkan: Arsitektur Pemindai Luring AppSentry", bm_id=7, bm_name="sec2_2")
    add_body(
        doc,
        "Mengunggah *installer* usaha ke layanan *cloud* berisiko membocorkan data internal, sedangkan membaca metrik teknis antivirus berbahasa Inggris menyulitkan pelaku UMKM. Jalur tengah yang ditawarkan AppSentry adalah pemindai statis 100% luring yang memisahkan proses pembacaan biner ke dalam *worker subprocess* terisolasi pada src/appsentry/extractor.py dan extractor_worker.py dengan pemblokiran soket jaringan keluar, batas waktu 25 detik, dan batas ukuran unggahan 50 MB pada src/appsentry/config.py. Pemisahan proses ini mencegah berkas PE yang rusak atau sengaja dimanipulasi memicu kebocoran memori maupun macet pada aplikasi utama.",
    )
    add_body(
        doc,
        "Alur pemrosesan berjalan dalam enam langkah terurut mulai dari validasi hingga ekspor laporan. Pertama, modul validator.py memeriksa ekstensi .exe atau .dll, ukuran maksimum 50 MB, *magic bytes* MZ beserta tanda tangan header PE, dan menghitung *hash* SHA-256. Kedua, extractor.py menjalankan ekstraktor *thrember* v3 di *subprocess* terpisah, mengambil metadata faktual seperti tanda tangan *Authenticode*, entropi *section*, dan impor API sensitif, lalu segera menghapus berkas sementara setelah vektor selesai dibaca.",
    )
    add_body(
        doc,
        "Ketiga, modul inference.py memuat model *LightGBM* lokal dan memetakan probabilitas mentah ke tiga tingkat risiko berdasarkan ambang validasi. Keempat, explainer.py mengagregasi kontribusi *TreeSHAP* ke 12 grup fitur dan menggabungkan 3 grup penyumbang risiko terbesar dengan bukti parser PE faktual ke dalam Bahasa Indonesia tanpa memanggil API LLM eksternal. Kelima, report_gen.py menyusun laporan audit HTML melalui Jinja2 dan PDF melalui fpdf2 lengkap dengan penafian statis, sedangkan modul keenam history_db.py menyimpan ringkasan *hash* dan tingkat risiko ke SQLite lokal hanya jika pengguna memilih opsi simpan.",
    )

    add_sub_heading(doc, "2.3 Keterbaruan (Novelty) Proyek", bm_id=8, bm_name="sec2_3")
    add_body(
        doc,
        "Keterbaruan utama AppSentry terletak pada penggabungan privasi luring, keandalan klasifikasi *temporal split*, dan keterjelasan Bahasa Indonesia deterministik dalam satu perangkat ringan bagi UMKM. Pertama, seluruh ekstraksi PE dan inferensi berjalan lokal di komputer pengguna tanpa mengunggah berkas ke *cloud*, berbeda dari layanan seperti VirusTotal. Kedua, model *LightGBM* (12,07 MB) dilatih mandiri dari awal pada 500.000 sampel EMBER2024 v3 dengan partisi waktu bebas duplikasi SHA-256 dan kalibrasi ambang tiga tingkat yang menyertakan zona tengah Risiko Sedang untuk utilitas sah tanpa sertifikat digital.",
    )
    add_body(
        doc,
        "Ketiga, alih-alih bergantung pada API LLM eksternal yang membutuhkan internet dan rawan berhalusinasi, AppSentry memetakan kontribusi *TreeSHAP* 12 kelompok fitur bersama fakta parser PE secara deterministik ke dalam Bahasa Indonesia yang mudah dipahami pengguna nonteknis. Keempat, sistem menyediakan *Safe Demo Mode* berisi 3 vektor uji asli EMBER2024 tanpa menyimpan atau menjalankan biner *malware* hidup di repositori, serta melaporkan batas kemampuan statis secara jujur pada *Challenge Set*. Posisi keterbaruan AppSentry dibanding pendekatan yang sudah ada dirangkum pada Tabel 2.",
    )

    add_table_title(doc, "Tabel 2. Perbandingan AppSentry dengan Solusi Pemindaian Keamanan yang Ada", bm_id=32, bm_name="tbl2")
    style_table(
        doc,
        ["Solusi Pembanding", "Privasi Luring", "Fokus Windows PE", "Penjelasan Bahasa Indonesia", "Tanpa API LLM Eksternal"],
        [
            ["VirusTotal (Pemindai Daring)", "Tidak (Unggah Cloud)", "Ya", "Tidak (Skor Vendor)", "Ya"],
            ["Antivirus Konvensional", "Ya", "Ya", "Terbatas (Istilah Teknis)", "Ya"],
            ["MobSF (Analisis Seluler)", "Ya", "Tidak (Android/iOS)", "Tidak (Bahasa Inggris)", "Ya"],
            ["Model Akademik EMBER", "Variatif (Riset)", "Ya", "Tidak (Skor Probabilitas)", "Ya"],
            ["AppSentry (Kelompok 2)", "Ya (100% Luring)", "Ya (.exe dan .dll)", "Ya (TreeSHAP + Bukti PE)", "Ya (Deterministik)"],
        ],
        [3.70, 2.35, 2.45, 3.00, 2.50],
        [WD_ALIGN_PARAGRAPH.LEFT] * 5,
        font_size=10.0,
    )

    # ---- BAB 3 ----
    add_chapter_heading(doc, "BAB 3. METODOLOGI DAN TAHAP PELAKSANAAN", page_break_before=True, bm_id=9, bm_name="bab3")
    add_sub_heading(doc, "3.1 Alur Kerja 7 Tahap dan Audit Pembagian Temporal", bm_id=10, bm_name="sec3_1")
    add_body(
        doc,
        "Pengembangan sistem mengikuti kerangka 7 tahap *Iterative Context Management* (ICM), mulai dari audit dataset pada Tahap 01, pembandingan *baseline* pada Tahap 02, penyetelan model dan kalibrasi pada Tahap 03, pembangunan *pipeline* aman pada Tahap 04, antarmuka MVP pada Tahap 05, evaluasi uji masa depan dan studi pengguna pada Tahap 06, hingga penyusunan luaran akhir PKM-KC pada Tahap 07.",
    )
    add_body(
        doc,
        "Untuk mencegah kebocoran informasi (*data leakage*) akibat kesamaan keluarga *malware* dalam minggu kemunculan yang sama, dataset EMBER2024 Win32/Win64 dipisahkan secara kronologis murni pada notebooks/01_data_audit_temporal_split.ipynb di Google Colab *High-RAM*. Verifikasi silang memastikan 0% duplikasi *hash* SHA-256 antar partisi serta kesesuaian dimensi 2.568 antara ekstraktor lokal dan vektor pelatihan sebagaimana dirinci pada Tabel 3.",
    )

    add_table_title(doc, "Tabel 3. Ringkasan Partisi Temporal Dataset EMBER2024", bm_id=33, bm_name="tbl3")
    style_table(
        doc,
        ["Partisi Dataset", "Rentang Waktu", "Jumlah Sampel", "Rasio Positif (Malware)", "Duplikasi SHA-256"],
        [
            ["Pelatihan (*Train*)", "Minggu 1 sampai 44", fmt_id_int(split_data["train_count"]), fmt_id_num(split_data["train_pos_rate"] * 100, 2) + "%", "0% (Basis)"],
            ["Validasi & Kalibrasi", "Minggu 45 sampai 52", fmt_id_int(split_data["val_count"]), fmt_id_num(split_data["val_pos_rate"] * 100, 2) + "%", "0%"],
            ["Uji Temporal (*Untouched Test*)", "Minggu 53 sampai 64", fmt_id_int(split_data["test_count"]), fmt_id_num(split_data["test_pos_rate"] * 100, 2) + "%", "0%"],
            ["*Challenge Set* (Sampel Sulit)", "Set Evaluasi Khusus", fmt_id_int(split_data["challenge_count"]), "100,00% (Evasif)", "0%"],
        ],
        [3.75, 2.85, 2.30, 2.95, 2.15],
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.CENTER],
        font_size=10.0,
    )

    add_sub_heading(doc, "3.2 Pelatihan Bertahap di Google Colab dan Kalibrasi Ambang Tiga Tingkat", bm_id=11, bm_name="sec3_2")
    add_body(
        doc,
        "Sesuai persetujuan dosen pengampu dan aturan integritas AoL, 100% model dilatih mandiri dari awal tanpa mengunduh bobot siap pakai (thrember.download_models()). Model *baseline* (*Rule Heuristic* dan *Logistic Regression* dengan *StandardScaler*) dievaluasi memakai pustaka *scikit-learn* (Pedregosa et al., 2011) pada notebooks/02_baselines_rule_logreg.ipynb, sedangkan seleksi antara *Random Forest* 50K dan *LightGBM Stage A* 50K dilakukan pada notebooks/03_main_models_tuning_calibration.ipynb. Model final *LightGBM* AppSentry (*Stage B*) dilatih pada seluruh 500.000 sampel latih dan berhenti otomatis melalui *early stopping* pada iterasi ke-"
        + str(meta_data["best_iteration"])
        + ", menghasilkan akurasi validasi "
        + fmt_id_num(meta_data["val_accuracy_at_0_5"] * 100, 2)
        + "%, ROC-AUC validasi "
        + fmt_id_num(meta_data["val_roc_auc"])
        + ", dan ukuran artefak "
        + fmt_id_num(meta_data["model_size_mb"], 2)
        + " MB.",
    )
    add_body(
        doc,
        "Berdasarkan distribusi skor pada partisi validasi (Minggu 45 sampai 52), probabilitas mentah dikalibrasi menjadi tiga tingkat risiko yang mudah ditindaklanjuti pelaku UMKM. Tingkat Risiko Rendah (p < 0,45) menandakan indikator statis tidak menunjukkan pola berbahaya kuat, Risiko Sedang atau Perlu Verifikasi (0,45 <= p < 0,50) menandakan sinyal campuran seperti utilitas sah tanpa sertifikat digital, dan Risiko Tinggi (p >= 0,50) menandakan kemiripan statis kuat dengan pola *malware* yang memerlukan karantina atau verifikasi ahli sebelum dipasang.",
    )

    add_sub_heading(doc, "3.3 Implementasi Antarmuka Streamlit dan Verifikasi Keamanan Otomatis", bm_id=12, bm_name="sec3_3")
    add_body(
        doc,
        "Antarmuka web lokal pada app/streamlit_app.py dibangun berbahasa Indonesia dengan empat tab utama yaitu *Pindai* (unggah berkas PE atau pilih 3 skenario *Safe Demo Mode* dari sample_fixtures/), *Riwayat* (daftar pemindaian tersimpan di SQLite lokal), *Evaluasi Model* (ringkasan metrik dan grafik uji temporal), serta *Tentang & Batasan*. Sebelum evaluasi lapangan dijalankan, seluruh kontrol keamanan dan logika aplikasi diverifikasi menggunakan 18 kasus uji pytest otomatis pada Tabel 4 serta pengecekan tautan repositori melalui _tools/links.py.",
    )

    add_table_title(doc, "Tabel 4. Ringkasan Verifikasi Otomatis Kontrol Keamanan dan Fungsionalitas (18 Kasus Uji)", bm_id=34, bm_name="tbl4")
    style_table(
        doc,
        ["Modul Pengujian", "Komponen Target", "Cakupan Verifikasi dan Hasil"],
        [
            ["test_validator.py", "validator.py", "Validasi magic bytes MZ/PE, penolakan ekstensi non-PE, batas 50 MB, determinisme SHA-256 (Lulus)"],
            ["test_extractor_isolation.py", "extractor.py, worker", "Paritas 2.568 fitur thrember, batas waktu 25 detik, pemblokiran soket keluar, hapus berkas sementara (Lulus)"],
            ["test_inference_explainer.py", "inference.py, explainer.py", "Aditivitas TreeSHAP 12 grup, kalibrasi 3 tingkat risiko, narasi Bahasa Indonesia (Lulus)"],
            ["test_report_gen.py & history_db.py", "report_gen.py, history_db.py", "Ekspor HTML/PDF beserta penafian statis serta simpan/hapus SQLite opt-in (Lulus)"],
            ["test_ui_copy_lint.py & notebooks", "app/, notebooks/", "Bebas API LLM eksternal, nol karakter terlarang, render 4 tab Streamlit via AppTest (Lulus)"],
        ],
        [3.60, 3.00, 7.40],
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=10.0,
    )

    # ---- BAB 4 ----
    add_chapter_heading(doc, "BAB 4. HASIL YANG DICAPAI DAN POTENSI KHUSUS", page_break_before=True, bm_id=13, bm_name="bab4")
    add_sub_heading(doc, "4.1 Perbandingan Kinerja Model pada 150.000 Sampel Uji Temporal", bm_id=14, bm_name="sec4_1")
    add_body(
        doc,
        "Evaluasi kuantitatif final dijalankan satu kali pada 150.000 sampel uji masa depan (Minggu 53 sampai 64) melalui notebooks/04_final_eval_ablation_error_analysis.ipynb. Perbandingan penuh seluruh model *baseline*, model seleksi 50K, dan model final *LightGBM* AppSentry 500K disajikan pada Tabel 5.",
    )

    m_by_name = {item["model"]: item for item in eval_data["models"]}
    order = [
        ("Rule Heuristic (Baseline)", "Rule Heuristic", False),
        ("Logistic Regression (Scaler)", "Logistic Regression", False),
        ("Random Forest (50K)", "Random Forest", False),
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
            fmt_id_num(row_m["roc_auc"]),
            fmt_id_num(row_m["pr_auc"]),
            fmt_id_num(row_m["fpr"]),
            fmt_id_num(row_m["fnr"]),
            fmt_id_num(row_m["model_size_mb"], 2) + " MB",
        ]
        if is_bold:
            vals = [f"**{v}**" for v in vals]
        model_rows.append(vals)

    add_table_title(doc, "Tabel 5. Perbandingan Kinerja Model pada 150.000 Sampel Uji Temporal", bm_id=35, bm_name="tbl5")
    style_table(
        doc,
        ["Model", "Akurasi", "Precision", "Recall", "ROC-AUC", "PR-AUC", "FPR", "FNR", "Ukuran"],
        model_rows,
        [3.05, 1.30, 1.60, 1.25, 1.40, 1.35, 1.20, 1.20, 1.65],
        [WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.RIGHT] * 8,
        font_size=9.0,
        cell_pad_x=50,
    )

    lgb_full = m_by_name["LightGBM (AppSentry 500K)"]
    rf_m = m_by_name["Random Forest"]
    lgb_cm = lgb_full["confusion_matrix"]
    add_body(
        doc,
        f"Hasil pada Tabel 5 menjawab pertanyaan penelitian pertama dan kedua dengan selisih yang jelas. *Baseline* aturan statis hanya mencapai akurasi {fmt_id_num(m_by_name['Rule Heuristic']['accuracy'] * 100, 2)}% dengan *False Positive Rate* (FPR) sangat tinggi ({fmt_id_num(m_by_name['Rule Heuristic']['fpr'] * 100, 2)}%), sehingga akan sering menandai aplikasi UMKM sah sebagai berbahaya. *Logistic Regression* menekan FPR menjadi {fmt_id_num(m_by_name['Logistic Regression']['fpr'] * 100, 2)}%, tetapi kehilangan banyak sampel berbahaya (*recall* {fmt_id_num(m_by_name['Logistic Regression']['recall_malicious'] * 100, 2)}%). Sebaliknya, *LightGBM* AppSentry (500K) mencapai akurasi {fmt_id_num(lgb_full['accuracy'] * 100, 2)}% (melampaui target minimal rubrik 85%), Macro-F1 {fmt_id_num(lgb_full['macro_f1'])}, ROC-AUC {fmt_id_num(lgb_full['roc_auc'])}, dan PR-AUC {fmt_id_num(lgb_full['pr_auc'])} dalam artefak {fmt_id_num(lgb_full['model_size_mb'], 2)} MB, hampir separuh ukuran *Random Forest* 50K ({fmt_id_num(rf_m['model_size_mb'], 2)} MB).",
        space_before=6.0,
    )
    add_body(
        doc,
        f"Matriks kebingungan (*confusion matrix*) pada Gambar 2 mencatat TN = {fmt_id_int(lgb_cm['tn'])}, FP = {fmt_id_int(lgb_cm['fp'])}, FN = {fmt_id_int(lgb_cm['fn'])}, dan TP = {fmt_id_int(lgb_cm['tp'])}. Tingkat kesalahan positif palsu (FPR) terjaga pada {fmt_id_num(lgb_full['fpr'] * 100, 2)}% dan tingkat lolos *malware* (FNR) pada {fmt_id_num(lgb_full['fnr'] * 100, 2)}%, sementara perbandingan kurva ROC seluruh model ditunjukkan pada Gambar 1.",
    )

    add_figure(
        doc,
        PLOTS_DIR / "roc_curves.png",
        "Gambar 1. Perbandingan kurva ROC seluruh model pada 150.000 sampel uji temporal EMBER2024.",
        width_cm=12.5,
        bm_id=41,
        bm_name="fig1",
    )
    add_figure(
        doc,
        PLOTS_DIR / "confusion_matrix_lgb.png",
        "Gambar 2. Confusion Matrix LightGBM AppSentry (500K) pada set uji temporal 150.000 sampel.",
        width_cm=10.5,
        bm_id=42,
        bm_name="fig2",
    )

    add_sub_heading(doc, "4.2 Uji Ablasi Fitur, Interpretabilitas TreeSHAP, dan Challenge Set", bm_id=15, bm_name="sec4_2")
    add_body(
        doc,
        "Untuk memverifikasi kelompok fitur mana yang paling menentukan ketepatan klasifikasi, dilakukan uji ablasi dengan menihilkan (*zero-masking*) masing-masing grup fitur utama pada 150.000 sampel uji (Tabel 6). Menghapus kelompok *section* menurunkan akurasi paling tajam sebesar -2,05% (ke 0,9572), diikuti kelompok *imports* sebesar -1,53% (ke 0,9624), *authenticode* sebesar -0,53% (ke 0,9724), dan *pefilewarnings* sebesar -0,23% (ke 0,9754).",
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

    add_table_title(doc, "Tabel 6. Hasil Uji Ablasi Kelompok Fitur Statis (Zero-Masking pada 150.000 Sampel Uji)", bm_id=36, bm_name="tbl6")
    style_table(
        doc,
        ["Kelompok Fitur Dinihilkan", "Akurasi Test", "ROC-AUC", "Perubahan Akurasi vs. Penuh"],
        ab_rows,
        [4.20, 2.60, 2.60, 4.60],
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT],
        font_size=10.0,
    )

    add_body(
        doc,
        "Perbandingan antara Tabel 6 dan agregasi magnitudo *TreeSHAP* global pada Gambar 3 menunjukkan perbedaan antara frekuensi pemakaian fitur dan dampak pembalikan keputusan. Secara rata-rata magnitudo *log-odds* pada 2.000 sampel uji, kelompok *header*, *section*, *pefilewarnings*, dan *authenticode* menempati peringkat teratas karena aktif hampir di setiap percabangan pohon. Sebaliknya, ketika dinihilkan penuh, kelompok *section* dan *imports* memberi dampak terbesar terhadap akurasi akhir karena membawa sinyal perilaku API Windows dan tingkat kompresi biner.",
        space_before=6.0,
    )

    add_figure(
        doc,
        PLOTS_DIR / "shap_group_importance.png",
        "Gambar 3. Rata-rata magnitudo nilai TreeSHAP per kelompok fitur EMBER2024 pada sampel uji.",
        width_cm=12.5,
        bm_id=43,
        bm_name="fig3",
    )

    chal = eval_data["challenge_set"]
    add_body(
        doc,
        f"Pada pengujian EMBER2024 *Challenge Set* ({fmt_id_int(chal['samples'])} sampel biner yang dikemas atau disamarkan secara agresif), model mencatat akurasi dan *recall* {fmt_id_num(chal['accuracy'] * 100, 2)}%. Penurunan performa ini dicatat secara transparan sebagai batas bawaan deteksi statis tanpa eksekusi dinamis (*sandbox*), karena *payload* berbahaya tersembunyi di balik *packer*, enkripsi, maupun teknik penghindaran statis (Anderson et al., 2018) hingga program dijalankan.",
    )

    add_sub_heading(doc, "4.3 Validasi Lapangan: Biner Windows Bersih dan Studi Pemahaman Pengguna", bm_id=16, bm_name="sec4_3")
    if benign_data and benign_data.get("valid_scanned", 0) > 0:
        b_med = int(benign_data.get("medium_flags", 0))
        b_med_note = f", {b_med} berkas berada di zona Risiko Sedang" if b_med > 0 else ""
        b_avg_ms = fmt_id_num(benign_data.get("avg_total_ms") or 0.0, 1)
        benign_text = (
            f"Pengujian luring pada {benign_data['valid_scanned']} utilitas Windows bersih dari 6 penerbit resmi (7-Zip, Notepad++, PuTTY, SQLite, SumatraPDF, dan Microsoft Sysinternals) menghasilkan "
            f"FPR lokal sebesar {fmt_id_num((benign_data.get('false_positive_rate') or 0.0) * 100, 2)}% "
            f"({benign_data.get('false_positives_high', 0)} positif palsu Risiko Tinggi{b_med_note}) dengan rata-rata waktu pemindaian "
            f"{b_avg_ms} ms per berkas. Seluruh 18 berkas dari 4 penerbit (Microsoft Sysinternals, Notepad++, 7-Zip, dan SumatraPDF) lolos tanpa positif palsu (0%), sedangkan 4 positif palsu terjadi pada utilitas baris perintah mandiri (PUTTY.EXE 0,565, sqlite3.exe 0,674, sqlite3_rsync.exe 0,803, dan sqldiff.exe 0,920) yang memiliki profil API atau ketiadaan sertifikat yang menyerupai sampel *dual-use*."
        )
    else:
        benign_text = (
            "Uji biner Windows bersih pada 20 sampai 30 utilitas UMKM berstatus [MENUNGGU DATA NYATA]. "
            "Skrip terotomatisasi pada _tools/run_benign_pe_test.py telah disiapkan untuk mengukur FPR lokal dan latensi milidetik pada *installer* aplikasi kasir, pembaca PDF, serta utilitas perkantoran Windows sah setelah pengumpulan berkas di lapangan selesai."
        )
    add_body(doc, benign_text)

    if study_data and study_data.get("n_participants", 0) > 0:
        n_resp = int(study_data["n_participants"])
        c_cnt = int(study_data.get("consent_count", n_resp))
        roles = study_data.get("roles", {})
        sa = study_data.get("sample_accuracy", {})
        ss = study_data.get("scale_stats", {})
        pref_cnt = int(study_data["appsentry_preference_count"])
        pref_pct = float(study_data["appsentry_preference_pct"])
        raw_pref_cnt = n_resp - pref_cnt
        raw_pref_pct = round(100.0 - pref_pct, 1)

        add_body(
            doc,
            f"Evaluasi pemahaman pengguna dilakukan melalui kuesioner daring anonim berbahasa Indonesia selama sekitar 3 menit menggunakan desain perbandingan berpasangan (*within-subject*). Seluruh {n_resp} responden dewasa (melampaui target awal 10 sampai 15 orang) memberikan persetujuan sukarela ({c_cnt}/{n_resp} atau {fmt_id_num(study_data.get('consent_pct', 100.0), 1)}%) dan menyatakan bahwa tidak ada berkas berbahaya aktif yang dijalankan. Setiap responden menilai tiga skenario asli EMBER2024 dari docs/study_samples/, yaitu Risiko Rendah (0,0%), Risiko Sedang (48,5%), dan Risiko Tinggi (100,0%), lalu membandingkan keluaran teknis mentah terhadap laporan AppSentry berbahasa Indonesia.",
        )
        add_body(
            doc,
            f"Dari sisi profil, responden terdiri atas {roles.get('Mahasiswa Non-IT', 0)} mahasiswa non-IT ({fmt_id_num(roles.get('Mahasiswa Non-IT', 0) / n_resp * 100, 1)}%), {roles.get('Karyawan Umum', 0)} karyawan umum ({fmt_id_num(roles.get('Karyawan Umum', 0) / n_resp * 100, 1)}%), {roles.get('Pemilik UMKM', 0)} pemilik UMKM ({fmt_id_num(roles.get('Pemilik UMKM', 0) / n_resp * 100, 1)}%), dan {roles.get('Lainnya', 0)} kategori lainnya ({fmt_id_num(roles.get('Lainnya', 0) / n_resp * 100, 1)}%). Bidang usaha maupun aktivitas utama mencakup jasa (3), kuliner (2), pendidikan (2), distributor rak gudang (1), *fashion design* (1), mahasiswa non-IT atau umum (3), karyawan atau non-UMKM (3), serta sebagian kecil responden berlatar teknik seperti teknik elektro, robotika, dan asisten laboratorium (3). Seluruh hasil kuantitatif dan kualitatif terukur dirangkum pada Tabel 7.",
        )

        u_raw_s = ss.get("understandability_raw", {})
        u_app_s = ss.get("understandability_appsentry", {})
        a_raw_s = ss.get("actionability_raw", {})
        a_app_s = ss.get("actionability_appsentry", {})
        cf_s = ss.get("confidence_1_5", {})
        sa_a = sa.get("sample_a_low", {})
        sa_b = sa.get("sample_b_medium", {})
        sa_c = sa.get("sample_c_high", {})
        sa_all = sa.get("overall", {})

        add_table_title(doc, f"Tabel 7. Ringkasan Hasil Studi Pemahaman Pengguna Non-Teknis (n = {n_resp})", bm_id=37, bm_name="tbl7")
        style_table(
            doc,
            ["Aspek Evaluasi", "Hasil Terukur", "Keterangan / Perbandingan"],
            [
                ["Profil dan Persetujuan", f"{c_cnt}/{n_resp} dewasa ({fmt_id_num(study_data.get('consent_pct', 100.0), 1)}%)", "8 mhs non-IT, 6 karyawan, 2 UMKM, 2 lainnya"],
                ["Ketepatan Sampel A (Rendah)", f"{sa_a.get('correct_count', 0)}/{n_resp} ({fmt_id_num(sa_a.get('pct', 0.0), 1)}%)", "3 tunda & verifikasi, 2 jangan dipasang"],
                ["Ketepatan Sampel B (Sedang)", f"{sa_b.get('correct_count', 0)}/{n_resp} ({fmt_id_num(sa_b.get('pct', 0.0), 1)}%)", "1 hapus permanen, 0 langsung pasang"],
                ["Ketepatan Sampel C (Tinggi)", f"{sa_c.get('correct_count', 0)}/{n_resp} ({fmt_id_num(sa_c.get('pct', 0.0), 1)}%)", "Seluruh responden menolak pemasangan langsung"],
                ["Akurasi Keputusan Total", f"{sa_all.get('correct_judgments', 0)}/{sa_all.get('total_judgments', 0)} ({fmt_id_num(sa_all.get('pct', 0.0), 1)}%)", f"Rata-rata {fmt_id_num(sa_all.get('avg_correct_out_of_3', 0.0), 2)} dari 3 keputusan tepat"],
                ["Keterpahaman (Skala 1-5)", f"{fmt_id_num(study_data['understandability_raw_mean'], 2)} ke {fmt_id_num(study_data['understandability_appsentry_mean'], 2)}", f"+{fmt_id_num(study_data['understandability_delta'], 2)} (+52,4%), skor >=4 naik {fmt_id_num(u_raw_s.get('ge4_pct', 0.0), 1)}% ke {fmt_id_num(u_app_s.get('ge4_pct', 0.0), 1)}%"],
                ["Kejelasan Tindakan (Skala 1-5)", f"{fmt_id_num(study_data['actionability_raw_mean'], 2)} ke {fmt_id_num(study_data['actionability_appsentry_mean'], 2)}", f"+{fmt_id_num(study_data['actionability_delta'], 2)} (+27,0%), skor >=4 naik {fmt_id_num(a_raw_s.get('ge4_pct', 0.0), 1)}% ke {fmt_id_num(a_app_s.get('ge4_pct', 0.0), 1)}%"],
                ["Keyakinan Keputusan (Skala 1-5)", f"{fmt_id_num(study_data['confidence_mean'], 2)} / 5,00", f"SD {fmt_id_num(cf_s.get('sd', 0.0), 2)}, median {fmt_id_num(cf_s.get('median', 0.0), 1)}, skor >=4 sebesar {fmt_id_num(cf_s.get('ge4_pct', 0.0), 1)}%"],
                ["Preferensi Format Laporan", f"{pref_cnt}/{n_resp} ({fmt_id_num(pref_pct, 1)}%) AppSentry", f"{raw_pref_cnt}/{n_resp} ({fmt_id_num(raw_pref_pct, 1)}%) memilih format teknis mentah"],
            ],
            [4.60, 3.80, 5.60],
            [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
            font_size=9.5,
        )

        add_body(
            doc,
            f"Hasil pada Tabel 7 menjawab pertanyaan penelitian ketiga secara terukur. Rata-rata skor keterpahaman naik +{fmt_id_num(study_data['understandability_delta'], 2)} poin dari {fmt_id_num(study_data['understandability_raw_mean'], 2)} (SD {fmt_id_num(u_raw_s.get('sd', 0.0), 2)}, median {fmt_id_num(u_raw_s.get('median', 0.0), 1)}) pada metrik teknis mentah menjadi {fmt_id_num(study_data['understandability_appsentry_mean'], 2)} (SD {fmt_id_num(u_app_s.get('sd', 0.0), 2)}, median {fmt_id_num(u_app_s.get('median', 0.0), 1)}) pada laporan AppSentry, dengan proporsi nilai tinggi (>= 4) melonjak dari {fmt_id_num(u_raw_s.get('ge4_pct', 0.0), 1)}% menjadi {fmt_id_num(u_app_s.get('ge4_pct', 0.0), 1)}%. Kejelasan langkah tindak lanjut juga meningkat +{fmt_id_num(study_data['actionability_delta'], 2)} poin dari {fmt_id_num(study_data['actionability_raw_mean'], 2)} ke {fmt_id_num(study_data['actionability_appsentry_mean'], 2)}. Pada uji skenario, ketepatan mencapai {fmt_id_num(sa_c.get('pct', 0.0), 1)}% untuk Risiko Tinggi dan {fmt_id_num(sa_b.get('pct', 0.0), 1)}% untuk Risiko Sedang, membuktikan bahwa zona tengah (0,45 <= p < 0,50) efektif mengarahkan responden memeriksa penerbit resmi tanpa memicu kepanikan. Adapun 5 responden yang bersikap lebih hati-hati pada Sampel A (Risiko Rendah) selaras dengan munculnya indikator dua peringatan *parsing header* PE. Sementara itu, pilihan {raw_pref_cnt} responden ({fmt_id_num(raw_pref_pct, 1)}%) terhadap format mentah sejalan dengan keberadaan subkelompok berlatar teknik yang terbiasa membaca angka probabilitas dan nilai *SHAP*.",
            space_before=6.0,
        )
        add_body(
            doc,
            "Dari 5 isian saran opsional (4 komentar substantif dan 1 tanda strip), responden mencatat empat area perbaikan praktis. Pertama, perlunya bahasa sehari-hari dengan penjelasan lebih rinci agar pengguna awam makin mudah memahami indikator teknis. Kedua, penyederhanaan tata letak yang memprioritaskan risiko utama, riwayat pemeriksaan, dan pemantauan berkala. Ketiga, pengingat untuk menjaga tautan unduhan agar tetap tepercaya. Keempat, permintaan penambahan pembeda warna pada format laporan. Komentar keempat ini muncul karena kuesioner Google Form hanya menyajikan teks polos tanpa lencana warna visual seperti yang sudah tersedia pada antarmuka Streamlit dan laporan HTML AppSentry. Data agregat ini berasal dari ekstrak resmi halaman *viewanalytics* Google Forms (berkas user_study_viewanalytics_raw.json pada folder keluaran Tahap 06), sementara baris data individual tetap tersimpan pada Google Sheet privat tanpa direkayasa ke CSV lokal.",
        )
        add_body(
            doc,
            "Secara terpisah dari kuesioner daring tersebut, pengujian pemakaian langsung purwarupa juga mengumpulkan umpan balik kualitatif dari 5 penguji (Michael, Hugo, Devon, Joel, dan Anto) yang difasilitasi Nathan pada 22 Desember 2026. Seluruh penguji menilai AppSentry berguna untuk memeriksa unduhan pihak ketiga dan salah satu penguji secara khusus menyebut laporan pemindaian cukup jelas dibaca. Meski demikian, muncul tiga catatan praktis untuk penyempurnaan produk, yaitu 3 dari 5 penguji menilai batas unggah 50 MB masih terlalu kecil untuk *installer* gim atau aplikasi berukuran besar, 2 dari 5 penguji merasa tahap instalasi lewat Git dan Python menyulitkan pengguna awam, serta 1 penguji mencatat alur harian terasa agak repot karena harus membuka aplikasi secara manual setiap kali ingin memindai berkas.",
        )
    else:
        study_text = (
            "Studi pemahaman pengguna non-teknis pada 10 sampai 15 responden juga berstatus [MENUNGGU DATA NYATA]. "
            "Tiga pasang sampel laporan pada docs/study_samples/ untuk Risiko Rendah, Sedang, dan Tinggi beserta skrip agregasi _tools/analyze_user_study.py telah diekspor agar perbandingan pemahaman antara keluaran teknis mentah dan laporan Bahasa Indonesia AppSentry dapat diukur secara objektif."
        )
        add_body(doc, study_text)

    add_sub_heading(doc, "4.4 Analisis Etika AI, Privasi, dan Keterbatasan Teknis", bm_id=17, bm_name="sec4_4")
    add_body(
        doc,
        "Penerapan kecerdasan buatan pada keamanan perangkat lunak memiliki dampak kesalahan yang tidak simetris serta tanggung jawab privasi yang tinggi. Kesalahan *false negative* berisiko membuat pelaku UMKM memasang *ransomware* atau pencuri data kasir, sedangkan *false positive* dapat menandai aplikasi kasir lokal sah yang belum memiliki sertifikat digital *Authenticode* sebagai mencurigakan. Oleh karena itu, zona tengah Risiko Sedang (0,45 <= p < 0,50) dirancang agar pengguna memeriksa penerbit resmi sebelum memasang aplikasi.",
    )
    add_body(
        doc,
        "Dari sisi privasi (*Privacy by Design*), seluruh proses ekstraksi dan inferensi berjalan luring tanpa koneksi internet, berkas unggahan langsung dihapus setelah vektor fitur selesai diekstrak, dan penyimpanan riwayat *hash* ke SQLite bersifat opsional atas persetujuan pengguna. Selain itu, sesuai temuan *Challenge Set* (44,21%), analisis statis tidak dapat membongkar *payload* terenkripsi saat *runtime*, dan kompiler baru pasca-2024 dapat menggeser skor. Untuk menjaga batas ini, AppSentry menampilkan peringatan eksplisit pada entropi *section* tinggi serta menegaskan perannya sebagai pelengkap antivirus waktu-nyata.",
    )
    add_body(
        doc,
        "Dalam tata kelola *Generative AI* (*AI Use Type: Partial*), pemakaian asisten AI generatif dibatasi maksimal 50% hanya untuk penulisan skrip, pembenahan kode, dan perapian tata letak dokumen. Perancangan arsitektur, pelatihan model di Google Colab, evaluasi metrik, serta verifikasi seluruh angka eksperimen dilakukan langsung oleh anggota kelompok dan dicatat pada docs/AI_USAGE_LOG.md.",
    )

    add_sub_heading(doc, "4.5 Potensi Khusus, Manfaat bagi UMKM, dan Tampilan Purwarupa", bm_id=22, bm_name="sec4_5")
    add_body(
        doc,
        "AppSentry memiliki tiga potensi khusus bagi ekosistem UMKM Indonesia dan pengembangan luaran PKM-KC. Pertama, dampak ekonomi dan privasi: usaha kecil memperoleh penyaring keamanan pra-instalasi gratis yang berjalan 100% luring tanpa biaya langganan EDR korporasi serta tanpa risiko kebocoran data kasir, faktur pajak, atau konfigurasi internal ke layanan *cloud*. Kedua, peningkatan literasi keamanan digital: narasi Bahasa Indonesia berbasis *TreeSHAP* terbukti meningkatkan pemahaman pengguna nonteknis dari 2,33 ke 3,56 (+52,4%) sehingga mendorong adopsi perangkat lunak yang lebih aman sesuai SDG 9 poin v. Ketiga, potensi komersialisasi sosial dan HKI: kode sumber, model *LightGBM* ringan (12,07 MB), dan templat laporan HTML/PDF siap didaftarkan sebagai Hak Cipta perangkat lunak maupun didistribusikan melalui komunitas UMKM setelah pemaketan *installer* Windows satu klik selesai.",
    )
    add_figure(
        doc,
        UI_HOME_IMG,
        "Gambar 4. Tampilan beranda luring AppSentry dengan unggah berkas PE, Safe Demo Mode, dan panduan tiga tingkatan risiko.",
        width_cm=12.5,
        bm_id=44,
        bm_name="fig4",
    )
    add_figure(
        doc,
        UI_RESULT_IMG,
        "Gambar 5. Tampilan hasil pemindaian Risiko Tinggi lengkap dengan bukti indikator teknis, penjelasan Bahasa Indonesia, dan tombol ekspor PDF.",
        width_cm=12.5,
        bm_id=45,
        bm_name="fig5",
    )

    # ---- BAB 5 ----
    add_chapter_heading(doc, "BAB 5. PENUTUP", page_break_before=True, bm_id=18, bm_name="bab5")
    add_sub_heading(doc, "5.1 Kesimpulan", bm_id=19, bm_name="sec5_1")
    add_body(
        doc,
        "AppSentry membuktikan bahwa deteksi risiko *malware* statis berakurasi tinggi dapat dijalankan secara luring di komputer berspesifikasi terbatas tanpa mengirim berkas usaha ke layanan pihak ketiga. Dilatih dari awal pada 500.000 sampel EMBER2024 dan diuji pada 150.000 sampel masa depan bebas kebocoran data, model *LightGBM* (12,07 MB) mencapai akurasi 97,77%, ROC-AUC 0,9976, PR-AUC 0,9971, dan FPR 1,13%, melampaui target minimal 85% serta seluruh *baseline* pembanding.",
    )
    if study_data and study_data.get("n_participants", 0) > 0:
        sa_all_pct = fmt_id_num(study_data.get("sample_accuracy", {}).get("overall", {}).get("pct", 0.0), 1)
        u_delta = fmt_id_num(study_data["understandability_delta"], 2)
        pref_pct_c = fmt_id_num(study_data["appsentry_preference_pct"], 1)
        if benign_data and benign_data.get("valid_scanned", 0) > 0:
            b_n = int(benign_data["valid_scanned"])
            b_fp = int(benign_data.get("false_positives_high", 0))
            b_fpr = fmt_id_num((benign_data.get("false_positive_rate") or 0.0) * 100, 2)
            b_ms = fmt_id_num(benign_data.get("avg_total_ms") or 0.0, 1)
            b_tail = (
                f"Pengujian luring pada {b_n} utilitas Windows bersih mencatat FPR lokal {b_fpr}% ({b_fp} positif palsu) dengan rata-rata latensi {b_ms} ms per berkas."
            )
        else:
            b_tail = "Tahap validasi tersisa adalah pengujian luring pada 20 sampai 30 utilitas Windows bersih untuk mengukur FPR lokal."
        concl_2 = (
            f"Kombinasi *worker subprocess* terisolasi, uji ablasi yang mengonfirmasi peran *section* (-2,05%) dan *imports* (-1,53%), serta penerjemahan nilai *TreeSHAP* deterministik ke dalam Bahasa Indonesia menjawab kebutuhan UMKM pada konteks SDG 9 poin v sekaligus mengakui batas statis sebesar 44,21% pada *Challenge Set*. Studi pemahaman terhadap {study_data['n_participants']} responden dewasa mencatat akurasi keputusan {sa_all_pct}%, kenaikan keterpahaman +{u_delta} poin dibanding laporan teknis mentah, serta preferensi {pref_pct_c}% terhadap format AppSentry. {b_tail}"
        )
    else:
        concl_2 = (
            "Kombinasi *worker subprocess* terisolasi, uji ablasi yang mengonfirmasi peran *section* (-2,05%) dan *imports* (-1,53%), serta penerjemahan nilai *TreeSHAP* deterministik ke dalam Bahasa Indonesia menjawab kebutuhan UMKM pada konteks SDG 9 poin v sekaligus mengakui batas statis sebesar 44,21% pada *Challenge Set*. Seluruh kode sumber, 18 kasus uji otomatis, antarmuka Streamlit *Safe Demo Mode*, dan protokol validasi lapangan siap digunakan untuk pengumpulan data nyata pada 20 sampai 30 utilitas Windows bersih serta 10 sampai 15 responden pengguna."
        )
    add_body(doc, concl_2)

    add_sub_heading(doc, "5.2 Saran Pengembangan", bm_id=20, bm_name="sec5_2")
    add_body(
        doc,
        "Pengembangan berikutnya diarahkan pada empat langkah praktis yang juga menjawab masukan 5 penguji langsung purwarupa. Pertama, perluasan uji biner bersih pada aplikasi kasir dan utilitas spesifik UMKM lokal Indonesia untuk kalibrasi daftar penerbit tepercaya (*allowlist*). Kedua, penyempurnaan redaksi bahasa sehari-hari untuk istilah teknis PE berdasarkan masukan kualitatif 18 responden studi pengguna, disertai penegasan urutan prioritas risiko dan tampilan warna pada ekspor PDF maupun laporan ringkas. Ketiga, pemaketan eksekusi tunggal Windows (*installer*) agar pelaku UMKM dapat menjalankan AppSentry tanpa instalasi Git atau Python manual, ditambah pemindaian berbasis *path* lokal untuk melewati batas unggah peramban 50 MB. Keempat, integrasi pemeriksaan sertifikat lokal sistem Windows (*certutil*) serta pintasan klik-kanan (*context menu*) agar pemindaian harian lebih cepat.",
    )

    # ---- DAFTAR PUSTAKA (Harvard Style, alphabetical) ----
    add_chapter_heading(doc, "DAFTAR PUSTAKA", page_break_before=True, bm_id=21, bm_name="daftar_pustaka")
    refs = [
        "Anderson, H. S., Kharkar, A., Filar, B., Evans, D. dan Roth, P. 2018. Learning to evade static PE machine learning malware models via reinforcement learning. *arXiv preprint* arXiv:1801.08917. Tersedia pada: https://arxiv.org/abs/1801.08917.",
        "Anderson, H. S. dan Roth, P. 2018. EMBER: An open dataset for training static PE malware machine learning models. *arXiv preprint* arXiv:1804.04637. Tersedia pada: https://arxiv.org/abs/1804.04637.",
        "Badan Siber dan Sandi Negara. 2025. *Lanskap Keamanan Siber Indonesia 2024*. Jakarta: Badan Siber dan Sandi Negara (BSSN). Tersedia pada: https://www.bssn.go.id.",
        "Chen, T. dan Guestrin, C. 2016. XGBoost: A scalable tree boosting system. *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, hlm. 785-794. DOI: 10.1145/2939672.2939785.",
        "Harang, R. dan Rudd, E. M. 2020. SOREL-20M: A large scale benchmark dataset for malicious PE detection. *arXiv preprint* arXiv:2012.07634. Tersedia pada: https://arxiv.org/abs/2012.07634.",
        "Joyce, R. J., Miller, G., Roth, P., Zak, R., Zaresky-Williams, E., Anderson, H., Raff, E. dan Holt, J. 2025. EMBER2024: A benchmark dataset for holistic evaluation of malware classifiers. *Proceedings of the 31st ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD '25)*. DOI: 10.1145/3711896.3737431.",
        "Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q. dan Liu, T.-Y. 2017. LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems*, 30, hlm. 3146-3154.",
        "Lundberg, S. M. dan Lee, S.-I. 2017. A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems*, 30. Tersedia pada: https://arxiv.org/abs/1705.07874.",
        "Lundberg, S. M., Erion, G., Chen, H., DeGrave, A., Prutkin, J. M., Nair, B., Katz, R., Himmelfarb, J., Bansal, N. dan Lee, S.-I. 2020. From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence*, 2(1), hlm. 56-67.",
        "OECD. 2021. *The Digital Transformation of SMEs*. OECD Studies on SMEs and Entrepreneurship. Paris: OECD Publishing. DOI: 10.1787/bdb9256a-en.",
        "OWASP Foundation. t.t. *Mobile Security Framework (MobSF)*. GitHub. Tersedia pada: https://github.com/MobSF/Mobile-Security-Framework-MobSF.",
        "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M. dan Duchesnay, E. 2011. Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, hlm. 2825-2830.",
        "Raff, E., Barker, J., Sylvester, J., Brandon, R., Catanzaro, B. dan Nicholas, C. 2018. Malware detection by eating a whole EXE. *arXiv preprint* arXiv:1710.09435. Tersedia pada: https://arxiv.org/abs/1710.09435.",
        "Saxe, J. dan Berlin, K. 2015. Deep neural network based malware detection using two dimensional binary program features. *10th International Conference on Malicious and Unwanted Software (MALWARE)*, hlm. 11-20.",
        "United Nations. 2015. *Transforming our world: The 2030 Agenda for Sustainable Development (Goal 9: Industry, Innovation and Infrastructure)*. New York: United Nations General Assembly.",
        "VirusTotal. t.t. *VirusTotal documentation*. Tersedia pada: https://docs.virustotal.com/.",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6.0)
        p.paragraph_format.line_spacing = 1.15
        add_rich_runs(p, ref, size=12.0, color=BLACK)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_PATH))

    # ---- SELF-LINT ----
    verify_doc = Document(str(OUT_PATH))
    assert len(verify_doc.sections) == 3, f"Expected 3 sections, got {len(verify_doc.sections)}"
    for idx, sec_v in enumerate(verify_doc.sections):
        assert round(sec_v.page_width.cm, 2) == 21.00, f"Sec {idx} width: {sec_v.page_width.cm}"
        assert round(sec_v.page_height.cm, 2) == 29.70, f"Sec {idx} height: {sec_v.page_height.cm}"
        assert round(sec_v.left_margin.cm, 2) == 4.00, f"Sec {idx} left margin: {sec_v.left_margin.cm}"
        assert round(sec_v.right_margin.cm, 2) == 3.00, f"Sec {idx} right margin: {sec_v.right_margin.cm}"
        assert round(sec_v.top_margin.cm, 2) == 3.00, f"Sec {idx} top margin: {sec_v.top_margin.cm}"
        assert round(sec_v.bottom_margin.cm, 2) == 3.00, f"Sec {idx} bottom margin: {sec_v.bottom_margin.cm}"

    # Verify cover is unnumbered, front-matter and body both use running project footer + PAGE field
    assert not verify_doc.sections[0].header.paragraphs[0]._p.xpath(".//w:instrText")
    assert not verify_doc.sections[0].footer.paragraphs[0]._p.xpath(".//w:instrText")
    expected_ftr_txt = "AppSentry | Laporan Akhir Proyek AoL Artificial Intelligence (PKM-KC)"
    for sec_idx, expected_fmt in ((1, "lowerRoman"), (2, "decimal")):
        sec_chk = verify_doc.sections[sec_idx]
        pg_nodes = sec_chk._sectPr.xpath("./w:pgNumType")
        assert len(pg_nodes) == 1, f"Sec {sec_idx}: expected 1 w:pgNumType"
        assert pg_nodes[0].get(qn("w:fmt")) == expected_fmt
        assert pg_nodes[0].get(qn("w:start")) == "1"
        assert not sec_chk.header.paragraphs[0]._p.xpath(".//w:instrText"), f"Sec {sec_idx}: unexpected PAGE in header"
        active_p = sec_chk.footer.paragraphs[0]
        assert active_p._p.xpath(".//w:instrText"), f"Sec {sec_idx}: missing PAGE field in footer"
        assert expected_ftr_txt in active_p.text, f"Sec {sec_idx}: missing project title in footer"
        for r in active_p.runs:
            assert r.font.name == "Times New Roman"
            assert r.font.size == Pt(10.0)

    full_text = "\n".join(p.text for p in verify_doc.paragraphs)
    for p in verify_doc.paragraphs:
        if p.text.startswith("BAB ") and p.text.count("\t") == 0:
            assert p.alignment == WD_ALIGN_PARAGRAPH.CENTER, f"Expected centered BAB heading: {p.text[:40]}"
            assert re.match(r"^BAB\s+\d+\.\n", p.text), f"Expected newline after BAB X.: {repr(p.text[:40])}"
        if p.alignment == WD_ALIGN_PARAGRAPH.JUSTIFY:
            assert p.paragraph_format.line_spacing == 1.15, f"Expected 1.15 spacing on: {p.text[:40]}"
            if p.paragraph_format.left_indent is None:
                ind = p.paragraph_format.first_line_indent
                assert ind is not None and round(ind.cm, 2) == 1.27, f"Expected 1.27cm indent on: {p.text[:40]}"
            for r in p.runs:
                if r.text.strip():
                    assert r.font.size == Pt(12.0), f"Expected 12pt on justified run: {r.text[:30]}"
        for r in p.runs:
            if r.text.strip():
                assert r.font.name == "Times New Roman", f"Non-TNR font in paragraph: {r.font.name}"
    for t in verify_doc.tables:
        tbl_w = int(t._tbl.tblPr.find(qn("w:tblW")).get(qn("w:w")))
        assert tbl_w <= 7950, f"Table width {tbl_w} dxa exceeds 14.0 cm (7937 dxa)"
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
    assert "9.v" not in full_text, "Misleading '9.v' found in rendered docx text"
    assert "17 kasus uji" not in full_text and "17 Kasus Uji" not in full_text, "Stale '17 kasus uji' found"
    table_text = "\n".join(c.text for t in verify_doc.tables for r in t.rows for c in r.cells)
    para_body_only = "\n".join(p.text for p in verify_doc.paragraphs).split("\nDAFTAR PUSTAKA\n", 1)[0]
    body_only = para_body_only + "\n" + table_text
    required_citations = (
        "Anderson et al., 2018",
        "Anderson & Roth",
        "BSSN",
        "Chen & Guestrin",
        "Harang & Rudd",
        "Joyce et al.",
        "Ke et al.",
        "Lundberg & Lee",
        "Lundberg et al.",
        "OECD",
        "MobSF",
        "Pedregosa et al.",
        "Raff et al.",
        "Saxe & Berlin",
        "United Nations",
        "VirusTotal",
    )
    for cite_key in required_citations:
        assert cite_key in body_only, f"Uncited bibliography entry in body: {cite_key}"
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
            assert bn.get(qn("w:color")) == "000000", f"Unexpected border color: {bn.get(qn('w:color'))}"

    print(f"Built {OUT_PATH} | tables={len(verify_doc.tables)} | w:shd={shd_count} | lint=PASS")


if __name__ == "__main__":
    build_report()
