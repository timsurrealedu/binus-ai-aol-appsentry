"""Build BINUS official Group 2 Generative AI Declaration & Form of Contributorship."""

from __future__ import annotations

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
LOGO_PATH = ROOT / "_assets" / "binus_logo.png"
AI_DOC_PATH = ROOT / "docs" / "Group2_Generative_AI_Declaration.docx"
CONTRIB_DOC_PATH = ROOT / "docs" / "Group2_Form_of_Contributorship.docx"

NAVY = RGBColor(0x1B, 0x36, 0x5D)
DARK = RGBColor(0x22, 0x22, 0x22)
MUTED = RGBColor(0x55, 0x55, 0x55)


def set_run_font(run: Any, name: str = "Calibri", size: float = 10.5, bold: bool = False, italic: bool = False, color: RGBColor = DARK) -> None:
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
    rFonts.set(qn("w:cs"), name)


def add_rich(p: Any, text: str, size: float = 10.5, color: RGBColor = DARK) -> None:
    for tok in re.split(r"(\*\*.*?\*\*|\*[^*]+?\*|`[^`]+?`)", text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            set_run_font(p.add_run(tok[2:-2]), size=size, bold=True, color=color)
        elif tok.startswith("*") and tok.endswith("*"):
            set_run_font(p.add_run(tok[1:-1]), size=size, italic=True, color=color)
        elif tok.startswith("`") and tok.endswith("`"):
            set_run_font(p.add_run(tok[1:-1]), name="Consolas", size=max(size - 1.0, 8.5), color=color)
        else:
            set_run_font(p.add_run(tok), size=size, color=color)


def lint_docx(path: Path) -> None:
    d = Document(str(path))
    txt = "\n".join(p.text for p in d.paragraphs) + "\n" + "\n".join(
        c.text for t in d.tables for r in t.rows for c in r.cells
    )
    for bad in ("\u2014", "\u2013", ";", "`", "*"):
        assert bad not in txt, f"{path.name}: found disallowed char {repr(bad)}"
    assert len(d.element.body.xpath(".//w:shd")) == 0, f"{path.name}: expected 0 w:shd"


def add_table(doc: Document, headers: list[str], rows: list[list[str]], widths_in: list[float]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tblPr = table._tbl.tblPr
    tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="6" w:space="0" w:color="888888"/>'
            '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="888888"/>'
            '<w:left w:val="single" w:sz="4" w:space="0" w:color="BBBBBB"/>'
            '<w:right w:val="single" w:sz="4" w:space="0" w:color="BBBBBB"/>'
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
            '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
            "</w:tblBorders>"
        )
    )
    hdr = table.rows[0]
    hdr._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for i, text in enumerate(headers):
        cell = hdr.cells[i]
        cell.width = Inches(widths_in[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        add_rich(p, f"**{text}**", size=9.5, color=NAVY)
    for row_data in rows:
        row = table.add_row()
        row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for i, text in enumerate(row_data):
            cell = row.cells[i]
            cell.width = Inches(widths_in[i])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            add_rich(p, text, size=9.5, color=DARK)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def new_doc_with_header(title: str, subtitle: str) -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(0.75)
    sec.bottom_margin = Inches(0.75)
    sec.left_margin = Inches(0.85)
    sec.right_margin = Inches(0.85)
    if LOGO_PATH.exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_after = Pt(6)
        p_logo.add_run().add_picture(str(LOGO_PATH), width=Inches(1.35))
    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_after = Pt(3)
    set_run_font(p_t.add_run(title), size=13.5, bold=True, color=NAVY)
    p_s = doc.add_paragraph()
    p_s.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_s.paragraph_format.space_after = Pt(10)
    set_run_font(p_s.add_run(subtitle), size=10.0, color=MUTED)
    return doc


def build_ai_declaration() -> None:
    doc = new_doc_with_header(
        "GENERATIVE AI USAGE DECLARATION FORM",
        "Assurance of Learning (AoL) | COMP6065001 / COMP6056001 Artificial Intelligence | BINUS University",
    )
    add_table(
        doc,
        ["Field", "Details"],
        [
            ["Project Title", "AppSentry: Pemindai Risiko Keamanan Perangkat Lunak Luring Berbasis Analisis Statis PE dan TreeSHAP"],
            ["Group / Class", "Group 2 / LA07"],
            ["Lecturer", "Satriadi Putra Santika (D7271)"],
            ["AI Use Category", "**Partial Use (Assisted Drafting & Code Scaffolding, Total <= 50% Cap)**"],
            ["Student Members", "Timothy Sebastian Darmawan (2902578396), Nathan Jeremy Alexander Kurniawan (2902558021), Cornelius Nathanael Bedu (2902594033)"],
        ],
        [1.8, 4.75],
    )
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    add_rich(p, "**Log Penggunaan Generative AI (Diaudit dengan Verifikasi Manusia & Uji Lokal)**", size=10.5, color=NAVY)
    add_table(
        doc,
        ["Date", "Member", "Category", "AI Tool", "Purpose & Human Verification", "Est. Share"],
        [
            ["2026-12-09", "Timothy S. D.", "Writing & Code", "Gemini (Antigravity)", "Scaffolded ICM stages, refined PKM-KC proposal in Bahasa Indonesia, audited against rubric", "12%"],
            ["2026-12-10", "Nathan J. A. K.", "Data & Code", "Gemini (Antigravity)", "Colab Ultra notebook execution scripts (500K train / 150K temporal test), verified SHA-256 non-overlap", "10%"],
            ["2026-12-10", "Cornelius N. B.", "UI & Writing", "Gemini (Antigravity)", "Streamlit UI scaffolding, deterministic TreeSHAP Indonesian mapper, HTML/PDF templates, final report/slides", "13%"],
            ["2026-12-10", "Group 2 (All)", "Verification", "Human Review", "Manual inspection of EMBER2024 outputs, pytest (17/17), links check, and non-fabricated data slots", "65% (Human)"],
        ],
        [0.85, 1.0, 0.9, 1.05, 2.05, 0.7],
    )
    p_decl = doc.add_paragraph()
    p_decl.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_decl.paragraph_format.space_after = Pt(10)
    add_rich(
        p_decl,
        "Kami menyatakan bahwa seluruh klaim akurasi (`97,77%`), metrik uji temporal (`150.000` sampel), *Challenge Set* (`44,21%`), dan artefak model berasal dari eksekusi eksperimen nyata pada Google Colab Ultra serta pengujian lokal. Tidak ada data studi pengguna ataupun hasil pemindaian aplikasi bersih yang direkayasa.",
        size=10.0,
    )
    add_table(
        doc,
        ["Member Name", "NIM", "Signature & Date"],
        [
            ["Timothy Sebastian Darmawan", "2902578396", "________________________"],
            ["Nathan Jeremy Alexander Kurniawan", "2902558021", "________________________"],
            ["Cornelius Nathanael Bedu", "2902594033", "________________________"],
        ],
        [2.7, 1.4, 2.45],
    )
    doc.save(str(AI_DOC_PATH))
    lint_docx(AI_DOC_PATH)
    print(f"Built {AI_DOC_PATH} | w:shd=0 | lint=PASS")


def build_contributorship() -> None:
    doc = new_doc_with_header(
        "FORM OF CONTRIBUTORSHIP (GROUP 2)",
        "Assurance of Learning (AoL) | COMP6065001 / COMP6056001 Artificial Intelligence | Class LA07",
    )
    add_table(
        doc,
        ["Project Information", "Value"],
        [
            ["Project Title", "AppSentry (Offline Static Malware Risk Scanner for Indonesian SMEs, PKM-KC)"],
            ["SDG Alignment", "SDG 9 (Industry, Innovation and Infrastructure), Target 9.v"],
            ["Supervisor / Lecturer", "Satriadi Putra Santika (D7271)"],
            ["Repository Verification", "https://github.com/timsurrealedu/binus-ai-aol-appsentry (Git Commit History Verified)"],
        ],
        [2.0, 4.55],
    )
    add_table(
        doc,
        ["Student Name", "NIM", "Assigned Modules & Verified Contributions", "Share", "Signature"],
        [
            [
                "Timothy Sebastian Darmawan (Coordinator)",
                "2902578396",
                "System architecture, isolated PE extraction worker (`src/appsentry/extractor.py`), LightGBM + TreeSHAP inference pipeline, pytest suite, and PKM-KC technical narrative.",
                "33.4%",
                "_____________",
            ],
            [
                "Nathan Jeremy Alexander Kurniawan",
                "2902558021",
                "EMBER2024 temporal split audit (`Weeks 1-44` / `45-52` / `53-64`), Colab Ultra training & baseline benchmarking (`notebooks/01-04`), ablation & Challenge Set evaluation.",
                "33.3%",
                "_____________",
            ],
            [
                "Cornelius Nathanael Bedu",
                "2902594033",
                "Bahasa Indonesia Streamlit dashboard (`app/`), deterministic Indonesian explanation & HTML/PDF report generator, user study protocol, and executive presentation.",
                "33.3%",
                "_____________",
            ],
        ],
        [1.45, 0.95, 2.55, 0.6, 1.0],
    )
    p_note = doc.add_paragraph()
    p_note.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_rich(
        p_note,
        "Seluruh anggota Kelompok 2 telah meninjau hasil akhir, menyepakati pembagian kontribusi di atas, serta bertanggung jawab bersama atas keaslian kode dan laporan yang dikumpulkan.",
        size=10.0,
    )
    doc.save(str(CONTRIB_DOC_PATH))
    lint_docx(CONTRIB_DOC_PATH)
    print(f"Built {CONTRIB_DOC_PATH} | w:shd=0 | lint=PASS")


if __name__ == "__main__":
    build_ai_declaration()
    build_contributorship()
