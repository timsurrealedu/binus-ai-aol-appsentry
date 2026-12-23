"""Build BINUS official Group 2 Generative AI Declaration & Form of Contributorship.

Styled to match Group2_AppSentry_Proposal.docx and Group2_AppSentry_Final_Report_PKMKC.docx
(Letter 8.5x11, Times New Roman typography, transparent #b0b8c1 tables, w:shd=0).
Grounded strictly in verified Git commit history and docs/AI_USAGE_LOG.md.
"""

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
SIG_TIMOTHY = ROOT / "_assets" / "sig_timothy.png"
SIG_NATHAN = ROOT / "_assets" / "sig_nathan.png"
SIG_CORNELIUS = ROOT / "_assets" / "sig_cornelius.png"
AI_DOC_PATH = ROOT / "docs" / "Group2_Generative_AI_Declaration.docx"
CONTRIB_DOC_PATH = ROOT / "docs" / "Group2_Form_of_Contributorship.docx"

BLACK = RGBColor(0x00, 0x00, 0x00)
INK = RGBColor(0x11, 0x11, 0x11)
MUTED = RGBColor(0x44, 0x44, 0x44)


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


def add_rich(p: Any, text: str, size: float = 10.0, color: RGBColor = INK) -> None:
    for tok in re.split(r"(\*\*.*?\*\*|\*[^*]+?\*)", text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            set_run_font(p.add_run(tok[2:-2]), size=size, bold=True, color=color)
        elif tok.startswith("*") and tok.endswith("*"):
            set_run_font(p.add_run(tok[1:-1]), size=size, italic=True, color=color)
        else:
            set_run_font(p.add_run(tok), size=size, color=color)


def lint_docx(path: Path) -> None:
    d = Document(str(path))
    sec = d.sections[0]
    assert round(sec.page_width.inches, 2) == 8.50, f"{path.name}: unexpected width"
    assert round(sec.page_height.inches, 2) == 11.00, f"{path.name}: unexpected height"

    txt_parts: list[str] = []
    for p in d.paragraphs:
        txt_parts.append(p.text)
        for r in p.runs:
            if r.text.strip():
                assert r.font.name == "Times New Roman", f"{path.name}: non-TNR font {r.font.name}"
    for t in d.tables:
        bdr_nodes = t._tbl.tblPr.xpath("./w:tblBorders/*")
        assert len(bdr_nodes) == 6, f"{path.name}: expected 6 table borders"
        for bn in bdr_nodes:
            assert bn.get(qn("w:color")) == "b0b8c1", f"{path.name}: unexpected border {bn.get(qn('w:color'))}"
        for r in t.rows:
            for c in r.cells:
                txt_parts.append(c.text)
                for cp in c.paragraphs:
                    for cr in cp.runs:
                        if cr.text.strip():
                            assert cr.font.name == "Times New Roman", f"{path.name}: non-TNR font {cr.font.name}"

    txt = "\n".join(txt_parts)
    for bad in ("\u2014", "\u2013", ";", "`", "*"):
        assert bad not in txt, f"{path.name}: found disallowed char {repr(bad)}"
    assert "9.v" not in txt, f"{path.name}: misleading '9.v' found"
    assert "1B365D" not in d.element.body.xml.upper(), f"{path.name}: old navy color 1B365D found"
    assert len(d.element.body.xpath(".//w:shd")) == 0, f"{path.name}: expected 0 w:shd"


def add_table(
    doc: Document,
    headers: list[str],
    rows: list[list[Any]],
    widths_in: list[float],
    aligns: list[WD_ALIGN_PARAGRAPH] | None = None,
    font_size: float = 9.5,
    pad_v_dxa: int = 60,
    space_after_pt: float = 6.0,
) -> None:
    total_dxa = sum(int(round(w * 1440)) for w in widths_in)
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
    for w in widths_in:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(round(w * 1440))))
        new_grid.append(gc)
    tblPr.addnext(new_grid)

    def format_cell(cell: Any, width_in: float, value: Any, align: WD_ALIGN_PARAGRAPH, is_hdr: bool) -> None:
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
                f'<w:left w:w="95" w:type="dxa"/><w:top w:w="{pad_v_dxa}" w:type="dxa"/>'
                f'<w:right w:w="95" w:type="dxa"/><w:bottom w:w="{pad_v_dxa}" w:type="dxa"/>'
                "</w:tcMar>"
            )
        )
        tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{dxa}" w:type="dxa"/>'))
        p = cell.paragraphs[0]
        p.alignment = align
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.12
        if isinstance(value, dict) and "img" in value:
            img_path: Path = value["img"]
            img_w = value.get("width")
            img_h = value.get("height")
            run = p.add_run()
            if img_w is not None and img_h is not None:
                run.add_picture(str(img_path), width=Inches(img_w), height=Inches(img_h))
            elif img_h is not None:
                run.add_picture(str(img_path), height=Inches(img_h))
            else:
                run.add_picture(str(img_path), width=Inches(img_w or 0.85))
            caption = value.get("caption")
            if caption:
                p2 = cell.add_paragraph()
                p2.alignment = align
                p2.paragraph_format.space_before = Pt(2)
                p2.paragraph_format.space_after = Pt(0)
                p2.paragraph_format.line_spacing = 1.05
                set_run_font(p2.add_run(caption), size=8.2, color=MUTED)
        else:
            add_rich(p, f"**{value}**" if is_hdr else str(value), size=font_size, color=INK)

    hdr = table.rows[0]
    hdr._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    hdr._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for i, text in enumerate(headers):
        al = aligns[i] if aligns else WD_ALIGN_PARAGRAPH.LEFT
        format_cell(hdr.cells[i], widths_in[i], text, al, True)

    for row_data in rows:
        row = table.add_row()
        row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for i, text in enumerate(row_data):
            al = aligns[i] if aligns else WD_ALIGN_PARAGRAPH.LEFT
            format_cell(row.cells[i], widths_in[i], text, al, False)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(space_after_pt)


def new_doc_with_header(title: str, subtitle: str, compact: bool = False) -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    sec.top_margin = Inches(0.50 if compact else 0.70)
    sec.bottom_margin = Inches(0.45 if compact else 0.70)
    sec.left_margin = Inches(0.80)
    sec.right_margin = Inches(0.80)
    sec.header_distance = Inches(0.35)
    sec.footer_distance = Inches(0.35)

    if LOGO_PATH.exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(0)
        p_logo.paragraph_format.space_after = Pt(3 if compact else 5)
        p_logo.add_run().add_picture(str(LOGO_PATH), width=Inches(1.12 if compact else 1.35))

    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_before = Pt(0)
    p_t.paragraph_format.space_after = Pt(2)
    set_run_font(p_t.add_run(title), size=12.5 if compact else 13.0, bold=True, color=BLACK)

    p_s = doc.add_paragraph()
    p_s.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_s.paragraph_format.space_before = Pt(0)
    p_s.paragraph_format.space_after = Pt(5 if compact else 8)
    set_run_font(p_s.add_run(subtitle), size=9.2 if compact else 9.5, color=MUTED)
    return doc


def build_ai_declaration() -> None:
    doc = new_doc_with_header(
        "GENERATIVE AI USAGE DECLARATION FORM",
        "Assurance of Learning (AoL) | COMP6065001 Artificial Intelligence | BINUS University",
        compact=True,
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
        [1.80, 5.10],
        font_size=9.0,
        pad_v_dxa=38,
        space_after_pt=3.0,
    )

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    add_rich(p, "**Ringkasan Penggunaan Generative AI per Kategori Resmi BINUS (Total 40%, di bawah batas 50%)**", size=9.8, color=BLACK)

    add_table(
        doc,
        ["Assignment Part (BINUS Category)", "Used AI?", "Tool(s) Used", "Key Purpose & Human Verification", "AI Share"],
        [
            ["Idea and content discussion", "Yes", "Gemini (Antigravity)", "Synthesized AoL rubric into PROJECT_PLAN.md and scoped SDG 9 Problem v (OECD 2021, BSSN 2025), verified manually", "5%"],
            ["Text/Script generation", "Yes", "Gemini (Antigravity)", "Scaffolded src/appsentry/, Colab notebooks 01-04, Streamlit MVP, PKM-KC report, 13-slide deck and script (verified via 18/18 pytest and manual audit)", "15%"],
            ["Image/Video/Graphics generation", "Yes", "Gemini (Antigravity)", "Styled 13-slide Morning Fjord deck, HTML/PDF report layout, and 24.5s demo clip edit, all visually inspected via renders", "8%"],
            ["Translation, grammar, and spelling check", "Yes", "Gemini (Antigravity)", "Refined formal Bahasa Indonesia academic prose, Indonesian UX copy lint, and report/form proofreading", "5%"],
            ["Others (Execution, Eval & Sync)", "Yes", "Gemini (Antigravity)", "Colab run scripts, 18-respondent study and 28 clean Windows PE scan scripts, signed forms, and repo/Drive sync (all metrics verified by humans)", "7%"],
            ["**Approximate contribution of AI in final submission**", "**Partial**", "**Gemini (Antigravity)**", "**Weighted total across all project work (strictly within BINUS <= 50% cap)**", "**40%**"],
        ],
        [1.45, 0.62, 0.96, 3.25, 0.62],
        [
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.CENTER,
        ],
        font_size=8.1,
        pad_v_dxa=38,
        space_after_pt=4.0,
    )

    p_decl = doc.add_paragraph()
    p_decl.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_decl.paragraph_format.space_before = Pt(0)
    p_decl.paragraph_format.space_after = Pt(4)
    p_decl.paragraph_format.line_spacing = 1.12
    add_rich(
        p_decl,
        "Kami menyatakan bahwa total kontribusi Generative AI pada proyek ini adalah sekitar **40%** (di bawah batas maksimal **50%**, *Partial Use*). Perumusan masalah, pelatihan model dari awal di Google Colab, evaluasi metrik nyata (97,77% akurasi temporal pada 150.000 sampel, 44,21% pada *Challenge Set*, 28 utilitas Windows bersih dengan FPR lokal 14,29%, 18 responden studi pengguna dengan akurasi keputusan 88,9% serta preferensi 72,2%, dan 5 penguji langsung), serta verifikasi kode dilakukan langsung oleh manusia tanpa data rekayasa.",
        size=8.8,
    )

    add_table(
        doc,
        ["Member Name", "NIM", "Signature & Date"],
        [
            ["Timothy Sebastian Darmawan", "2902578396", {"img": SIG_TIMOTHY, "height": 0.36, "caption": "23 Desember 2026"}],
            ["Nathan Jeremy Alexander Kurniawan", "2902558021", {"img": SIG_NATHAN, "height": 0.33, "caption": "23 Desember 2026"}],
            ["Cornelius Nathanael Bedu", "2902594033", {"img": SIG_CORNELIUS, "height": 0.36, "caption": "23 Desember 2026"}],
        ],
        [2.90, 1.40, 2.60],
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER],
        font_size=9.0,
        pad_v_dxa=32,
        space_after_pt=0.0,
    )
    doc.save(str(AI_DOC_PATH))
    lint_docx(AI_DOC_PATH)
    print(f"Built {AI_DOC_PATH} | w:shd=0 | lint=PASS")


def build_contributorship() -> None:
    doc = new_doc_with_header(
        "FORM OF CONTRIBUTORSHIP (GROUP 2)",
        "Assurance of Learning (AoL) | COMP6065001 Artificial Intelligence | Class LA07",
    )
    add_table(
        doc,
        ["Project Information", "Value"],
        [
            ["Project Title", "AppSentry (Offline Static Malware Risk Scanner for Indonesian SMEs, PKM-KC)"],
            ["SDG Alignment", "SDG 9 (Industry, Innovation and Infrastructure), AoL Problem v (Barriers to technology adoption in SMEs)"],
            ["Supervisor / Lecturer", "Satriadi Putra Santika (D7271)"],
            ["Repository Verification", "https://github.com/timsurrealedu/binus-ai-aol-appsentry (Repository & Deliverables Verified)"],
        ],
        [1.90, 5.00],
    )

    add_table(
        doc,
        ["Student Name", "NIM", "Contributions & Responsibilities", "Share", "Signature"],
        [
            [
                "Timothy Sebastian Darmawan (Coordinator)",
                "2902578396",
                "Primary repository and technical lead (core Git architecture, ML pipeline, MVP, and documentation commits): Phase 0 ICM scaffold, Proposal revision, Colab notebooks (01-04), EMBER2024 temporal split and LightGBM 500K training/calibration (97,77% acc, 0,9976 AUC, 12,07 MB), core src/appsentry/ isolated PE + TreeSHAP + HTML/PDF pipeline, 18/18 pytest suite, Streamlit MVP (app/), Stage 06/07 scripts, PKM-KC Final Report, and Presentation.",
                "**50%**",
                {"img": SIG_TIMOTHY, "width": 0.80},
            ],
            [
                "Nathan Jeremy Alexander Kurniawan",
                "2902558021",
                "Windows compatibility fix via GitHub PR #1 (fix/windows-support, commit 9dacfec: .gitattributes LF line endings for LightGBM model .txt files and forwarding SYSTEMROOT, WINDIR, TEMP, TMP in src/appsentry/extractor.py), hands-on prototype usability feedback collection (5 testers), problem scoping and SDG 9 alignment, EMBER2024 metric/ablation review, Stage 06 benign Windows PE field testing (_tools/run_benign_pe_test.py, 28 clean official Windows utilities, FPR 14,29%), technical report review, and live presentation Q&A.",
                "**25%**",
                {"img": SIG_NATHAN, "width": 0.86},
            ],
            [
                "Cornelius Nathanael Bedu",
                "2902594033",
                "Indonesian UMKM UX review and user comprehension study facilitation (docs/study_samples/, 18 respondents via Google Forms summarized in stages/06_evaluation-study/output/user_study_summary.json), 60 to 90s backup demo clip recording, report proofreading, and live presentation delivery.",
                "**25%**",
                {"img": SIG_CORNELIUS, "width": 0.72},
            ],
        ],
        [1.22, 0.84, 3.28, 0.56, 1.00],
        [
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
        ],
        font_size=9.0,
    )

    p_note = doc.add_paragraph()
    p_note.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_note.paragraph_format.space_before = Pt(2)
    p_note.paragraph_format.space_after = Pt(0)
    p_note.paragraph_format.line_spacing = 1.18
    add_rich(
        p_note,
        "Pembagian 50% / 25% / 25% di atas mencerminkan implementasi teknis utama di repositori Git oleh Timothy Sebastian Darmawan bersama perbaikan kompatibilitas Windows melalui PR #1 oleh Nathan Jeremy Alexander Kurniawan serta tanggung jawab bersama untuk validasi lapangan Tahap 06, peninjauan laporan, perekaman video demo, dan presentasi langsung oleh Nathan Jeremy Alexander Kurniawan serta Cornelius Nathanael Bedu.",
        size=9.5,
    )

    doc.save(str(CONTRIB_DOC_PATH))
    lint_docx(CONTRIB_DOC_PATH)
    print(f"Built {CONTRIB_DOC_PATH} | w:shd=0 | lint=PASS")


if __name__ == "__main__":
    build_ai_declaration()
    build_contributorship()
