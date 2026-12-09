"""Build 11-slide 16:9 Gruvbox Phosphor executive presentation for AppSentry.

Output: docs/Group2_AppSentry_Presentation.pptx
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "docs" / "Group2_AppSentry_Presentation.pptx"
EVAL_PATH = ROOT / "models" / "eval_summary.json"
SPLIT_PATH = ROOT / "stages" / "01_data-audit" / "output" / "split_manifest.json"
PLOTS_DIR = ROOT / "stages" / "06_evaluation-study" / "output" / "plots"

# Gruvbox Phosphor palette
BG = RGBColor(0x17, 0x15, 0x12)
BAY = RGBColor(0x20, 0x1D, 0x19)
WELL = RGBColor(0x28, 0x24, 0x19)
BORDER = RGBColor(0x46, 0x3E, 0x34)
INK = RGBColor(0xEB, 0xDB, 0xB2)
MUTED = RGBColor(0xD5, 0xC4, 0xA1)
AMBER = RGBColor(0xFA, 0xBD, 0x2F)
TERRA = RGBColor(0xE8, 0x6A, 0x2C)
TEAL = RGBColor(0x78, 0xB0, 0xA0)
WHITE = RGBColor(0xFF, 0xFD, 0xF8)


def new_slide(prs: Presentation, kicker: str, title: str, slide_num: int) -> Any:
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = BG

    # Top 4px terracotta signal bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TERRA
    bar.line.fill.background()

    # Kicker
    if kicker:
        tb_k = slide.shapes.add_textbox(Inches(0.75), Inches(0.32), Inches(10.5), Inches(0.35))
        tf_k = tb_k.text_frame
        tf_k.margin_left = tf_k.margin_top = tf_k.margin_right = tf_k.margin_bottom = 0
        p_k = tf_k.paragraphs[0]
        r_k = p_k.add_run()
        r_k.text = kicker.upper()
        r_k.font.name = "Calibri"
        r_k.font.size = Pt(13)
        r_k.font.bold = True
        r_k.font.color.rgb = TEAL

    # Title (>= 28pt)
    if title:
        tb_t = slide.shapes.add_textbox(Inches(0.75), Inches(0.68), Inches(11.8), Inches(0.75))
        tf_t = tb_t.text_frame
        tf_t.word_wrap = True
        tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
        p_t = tf_t.paragraphs[0]
        r_t = p_t.add_run()
        r_t.text = title
        r_t.font.name = "Calibri"
        r_t.font.size = Pt(30)
        r_t.font.bold = True
        r_t.font.color.rgb = INK

    # Footer
    tb_f = slide.shapes.add_textbox(Inches(0.75), Inches(7.02), Inches(11.83), Inches(0.32))
    tf_f = tb_f.text_frame
    tf_f.margin_left = tf_f.margin_top = tf_f.margin_right = tf_f.margin_bottom = 0
    p_f = tf_f.paragraphs[0]
    p_f.alignment = PP_ALIGN.RIGHT
    r_f = p_f.add_run()
    r_f.text = f"AppSentry | Group 2 LA07 BINUS AoL AI   |   {slide_num} / 11"
    r_f.font.name = "Calibri"
    r_f.font.size = Pt(12)
    r_f.font.color.rgb = MUTED
    return slide


def add_card(slide: Any, left: float, top: float, width: float, height: float, fill_color: RGBColor = BAY, accent_color: RGBColor | None = None) -> Any:
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = fill_color
    box.line.color.rgb = BORDER
    box.line.width = Pt(1.2)
    if accent_color is not None:
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(0.08), Inches(height))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent_color
        strip.line.fill.background()
    return box


def add_bullets(slide: Any, left: float, top: float, width: float, height: float, items: list[tuple[str, str]], font_size: int = 19) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(12)
        p.line_spacing = 1.2
        r0 = p.add_run()
        r0.text = "> "
        r0.font.name = "Calibri"
        r0.font.size = Pt(font_size)
        r0.font.bold = True
        r0.font.color.rgb = AMBER

        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name = "Calibri"
        r1.font.size = Pt(font_size)
        r1.font.bold = True
        r1.font.color.rgb = INK

        r2 = p.add_run()
        r2.text = body
        r2.font.name = "Calibri"
        r2.font.size = Pt(font_size)
        r2.font.color.rgb = MUTED


def add_kpi_tile(slide: Any, left: float, top: float, width: float, height: float, value: str, label: str, accent: RGBColor = AMBER) -> None:
    add_card(slide, left, top, width, height, WELL, accent)
    tb = slide.shapes.add_textbox(Inches(left + 0.24), Inches(top + 0.22), Inches(width - 0.36), Inches(height - 0.36))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p1 = tf.paragraphs[0]
    p1.space_after = Pt(4)
    r1 = p1.add_run()
    r1.text = value
    r1.font.name = "Calibri"
    r1.font.size = Pt(34)
    r1.font.bold = True
    r1.font.color.rgb = accent

    p2 = tf.add_paragraph()
    r2 = p2.add_run()
    r2.text = label
    r2.font.name = "Calibri"
    r2.font.size = Pt(18)
    r2.font.color.rgb = INK


def build_deck() -> None:
    eval_data = json.loads(EVAL_PATH.read_text(encoding="utf-8"))
    split_data = json.loads(SPLIT_PATH.read_text(encoding="utf-8"))
    m_by_name = {item["model"]: item for item in eval_data["models"]}
    lgb = m_by_name["LightGBM (AppSentry 500K)"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1: Cover
    s1 = new_slide(prs, "", "", 1)
    add_card(s1, 0.85, 1.3, 11.63, 4.75, BAY, TERRA)
    tb1 = s1.shapes.add_textbox(Inches(1.25), Inches(1.65), Inches(10.8), Inches(4.1))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p0 = tf1.paragraphs[0]
    p0.space_after = Pt(10)
    r0 = p0.add_run()
    r0.text = "PKM-KC  |  SDG 9 TARGET 9.v  |  OFFLINE AI SECURITY"
    r0.font.name = "Calibri"
    r0.font.size = Pt(16)
    r0.font.bold = True
    r0.font.color.rgb = AMBER

    p1 = tf1.add_paragraph()
    p1.space_after = Pt(14)
    r1 = p1.add_run()
    r1.text = "AppSentry: Offline PE Malware Risk Scanner with Indonesian TreeSHAP Explanations"
    r1.font.name = "Calibri"
    r1.font.size = Pt(36)
    r1.font.bold = True
    r1.font.color.rgb = INK

    p2 = tf1.add_paragraph()
    p2.space_after = Pt(20)
    r2 = p2.add_run()
    r2.text = "Protecting Indonesian SMEs from unverified Windows installers without cloud uploads or security jargon."
    r2.font.name = "Calibri"
    r2.font.size = Pt(20)
    r2.font.color.rgb = MUTED

    p3 = tf1.add_paragraph()
    r3 = p3.add_run()
    r3.text = "Group 2 (LA07): Timothy Sebastian Darmawan (2902578396) | Nathan Jeremy A. K. (2902558021) | Cornelius Nathanael Bedu (2902594033)"
    r3.font.name = "Calibri"
    r3.font.size = Pt(18)
    r3.font.color.rgb = TEAL

    # Slide 2: Problem & SDG 9.v
    s2 = new_slide(prs, "01 / Problem & SDG 9 Alignment", "Indonesian SMEs Face High Malware Exposure Without Local Guardrails", 2)
    add_card(s2, 0.75, 1.65, 5.75, 4.95, BAY, TERRA)
    add_bullets(s2, 1.05, 1.95, 5.2, 4.4, [
        ("Zero IT security staff:", "SMEs install POS, accounting, and tax Windows binaries directly from unverified sources (OECD, 2021)."),
        ("Cloud scanners leak privacy:", "Uploading proprietary installers to external services risks exposing business assets."),
        ("Opaque English alerts:", "Raw detection ratios give SME owners no actionable Bahasa Indonesia next step."),
    ], font_size=19)
    add_kpi_tile(s2, 6.85, 1.65, 5.73, 2.3, "SDG 9.v", "Resilient technology adoption & digital safety for small enterprises (BSSN, 2025)", AMBER)
    add_kpi_tile(s2, 6.85, 4.30, 5.73, 2.3, "100% Offline", "Zero network calls, zero file execution, local TreeSHAP explanation in Bahasa Indonesia", TEAL)

    # Slide 3: Solution Overview
    s3 = new_slide(prs, "02 / Solution Overview (PKM-KC)", "How AppSentry Turns Raw PE Binaries into Plain-Indonesian Guidance", 3)
    steps = [
        ("1. Validate & Isolate", "Check MZ/PE headers (<50 MB) inside a 25s subprocess worker so malformed files never crash the UI.", TERRA),
        ("2. Extract 2,568 Features", "Compute exact EMBER2024 thrember v3 static vectors across 12 semantic PE feature groups.", AMBER),
        ("3. Score & Explain", "LightGBM predicts risk tier (Low / Medium / High); TreeSHAP + evidence map to clear Indonesian actions.", TEAL),
    ]
    for i, (head, desc, col) in enumerate(steps):
        left = 0.75 + i * 4.05
        add_card(s3, left, 1.75, 3.78, 4.75, BAY, col)
        tb = s3.shapes.add_textbox(Inches(left + 0.25), Inches(2.05), Inches(3.3), Inches(4.2))
        tf = tb.text_frame
        tf.word_wrap = True
        p_h = tf.paragraphs[0]
        p_h.space_after = Pt(14)
        rh = p_h.add_run()
        rh.text = head
        rh.font.name = "Calibri"
        rh.font.size = Pt(22)
        rh.font.bold = True
        rh.font.color.rgb = col
        p_b = tf.add_paragraph()
        p_b.line_spacing = 1.25
        rb = p_b.add_run()
        rb.text = desc
        rb.font.name = "Calibri"
        rb.font.size = Pt(19)
        rb.font.color.rgb = INK

    # Slide 4: Dataset & Temporal Split Audit
    s4 = new_slide(prs, "03 / Data Integrity & Leakage Prevention", "Chronological EMBER2024 Split with Zero SHA-256 Overlap", 4)
    add_kpi_tile(s4, 0.75, 1.65, 3.75, 2.2, f"{split_data['train_count']:,}", "Train Set (Weeks 1 to 44)", AMBER)
    add_kpi_tile(s4, 4.79, 1.65, 3.75, 2.2, f"{split_data['val_count']:,}", "Validation Set (Weeks 45 to 52)", TEAL)
    add_kpi_tile(s4, 8.83, 1.65, 3.75, 2.2, f"{split_data['test_count']:,}", "Untouched Future Test (Weeks 53 to 64)", TERRA)
    add_card(s4, 0.75, 4.2, 11.83, 2.4, BAY, AMBER)
    add_bullets(s4, 1.05, 4.42, 11.2, 2.0, [
        ("Zero hash overlap:", "Verified 0% SHA-256 duplication between training, validation, and future test partitions."),
        ("Bit-exact extractor parity:", "Local Python thrember extractor matches Colab Ultra training vectors across all 2,568 dimensions."),
        ("Honest stress test included:", f"Evaluated separately on {split_data['challenge_count']:,} evasive Challenge Set binaries."),
    ], font_size=19)

    # Slide 5: Model Selection & Compact Artifact
    s5 = new_slide(prs, "04 / Quantitative Results (150,000 Temporal Test Samples)", "LightGBM 500K Delivers 97.77% Accuracy in a 12.07 MB Artifact", 5)
    add_card(s5, 0.75, 1.65, 11.83, 4.95, BAY, AMBER)
    rows_s5 = [
        ["Model", "Accuracy", "Precision", "Recall", "ROC-AUC", "FPR", "Size"],
        ["Rule Heuristic (Baseline)", "58.68%", "50.83%", "94.88%", "0.7857", "68.24%", "0.01 MB"],
        ["Logistic Regression", "84.14%", "96.78%", "64.98%", "0.9585", "1.61%", "0.07 MB"],
        ["Random Forest (50K)", "95.82%", "96.63%", "93.46%", "0.9931", "2.42%", "22.58 MB"],
        ["LightGBM Stage A (50K)", "96.26%", "96.83%", "94.31%", "0.9947", "2.29%", "3.24 MB"],
        ["LightGBM AppSentry (500K)", f"{lgb['accuracy']*100:.2f}%", f"{lgb['precision_malicious']*100:.2f}%", f"{lgb['recall_malicious']*100:.2f}%", f"{lgb['roc_auc']:.4f}", f"{lgb['fpr']*100:.2f}%", f"{lgb['model_size_mb']:.2f} MB"],
    ]
    tbl = s5.shapes.add_table(len(rows_s5), 7, Inches(0.98), Inches(1.9), Inches(11.35), Inches(4.45)).table
    col_w = [3.35, 1.3, 1.35, 1.3, 1.35, 1.3, 1.4]
    for j, w in enumerate(col_w):
        tbl.columns[j].width = Inches(w)
    for r_idx, row_vals in enumerate(rows_s5):
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WELL if (r_idx == 0 or r_idx == len(rows_s5) - 1) else BAY
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.RIGHT
            run = p.add_run()
            run.text = val
            run.font.name = "Calibri"
            run.font.size = Pt(18)
            run.font.bold = (r_idx == 0 or r_idx == len(rows_s5) - 1)
            run.font.color.rgb = AMBER if r_idx == len(rows_s5) - 1 else (TEAL if r_idx == 0 else INK)

    # Slide 6: ROC & Confusion Matrix Plots
    s6 = new_slide(prs, "05 / Discrimination & Error Profile", "Strong Separation with Low False Positive Rate (1.13%)", 6)
    add_card(s6, 0.75, 1.65, 5.75, 5.05, WHITE, TEAL)
    s6.shapes.add_picture(str(PLOTS_DIR / "roc_curves.png"), Inches(0.92), Inches(1.82), width=Inches(5.4))
    add_card(s6, 6.83, 1.65, 5.75, 5.05, WHITE, AMBER)
    s6.shapes.add_picture(str(PLOTS_DIR / "confusion_matrix_lgb.png"), Inches(7.18), Inches(1.82), width=Inches(5.05))

    # Slide 7: Explainability & Ablation
    s7 = new_slide(prs, "06 / Explainability & Feature Ablation", "Section Structure & Windows API Imports Drive Decisions", 7)
    add_card(s7, 0.75, 1.65, 6.35, 5.0, WHITE, AMBER)
    s7.shapes.add_picture(str(PLOTS_DIR / "shap_group_importance.png"), Inches(0.92), Inches(2.05), width=Inches(6.0))
    add_card(s7, 7.35, 1.65, 5.23, 5.0, BAY, TEAL)
    add_bullets(s7, 7.6, 1.95, 4.75, 4.4, [
        ("Section ablation (-2.05%):", "Masking section entropy drops accuracy from 97.77% to 95.72%."),
        ("Imports ablation (-1.53%):", "Masking Windows API imports drops accuracy to 96.24%."),
        ("Authenticode (-0.53%):", "Missing or invalid publisher signatures shift risk sharply upward."),
        ("Deterministic mapping:", "Top 3 TreeSHAP groups translate directly into Bahasa Indonesia guidance."),
    ], font_size=18)

    # Slide 8: Honest Limits & Challenge Set
    s8 = new_slide(prs, "07 / Honest Boundaries & Risk Mitigation", "44.21% Recall on Evasive Challenge Set Highlights Static Limits", 8)
    add_kpi_tile(s8, 0.75, 1.65, 4.2, 2.35, f"{eval_data['challenge_set']['accuracy']*100:.2f}%", f"Challenge Set ({eval_data['challenge_set']['samples']:,} evasive binaries)", TERRA)
    add_kpi_tile(s8, 0.75, 4.25, 4.2, 2.35, "0.45 / 0.50", "Calibrated Medium Risk Band for manual verification", AMBER)
    add_card(s8, 5.25, 1.65, 7.33, 4.95, BAY, TEAL)
    add_bullets(s8, 5.55, 1.95, 6.75, 4.4, [
        ("Why Challenge Set drops:", "Aggressive packing and encryption hide static payloads until runtime execution."),
        ("Transparent user warning:", "High section entropy triggers an explicit Indonesian caution instead of false certainty."),
        ("Safe engineering guardrails:", "25s isolated subprocess timeout and 50 MB limit protect local hosts."),
        ("Never a replacement:", "AppSentry complements, not replaces, Windows Defender real-time protection."),
    ], font_size=19)

    # Slide 9: Dashboard & Safe Demo Mode
    s9 = new_slide(prs, "08 / Working Prototype (Stage 05 Verified)", "Offline Bahasa Indonesia Dashboard, HTML/PDF Reports & SQLite History", 9)
    add_card(s9, 0.75, 1.65, 5.75, 4.95, BAY, AMBER)
    add_bullets(s9, 1.05, 1.95, 5.2, 4.4, [
        ("Direct PE upload:", "Drop any .exe or .dll locally for sub-second LightGBM + TreeSHAP scoring."),
        ("Safe Demo Mode:", "Three real EMBER2024 test-set feature vectors (Low / Medium / High) run without malware binaries."),
        ("One-click reports:", "Export Bahasa Indonesia HTML/PDF audit sheets and track scans in local SQLite."),
    ], font_size=19)
    add_kpi_tile(s9, 6.85, 1.65, 5.73, 2.3, "17 / 17 Passed", "Automated pytest suite covering validator, extractor, model, TreeSHAP & reports", TEAL)
    add_kpi_tile(s9, 6.85, 4.30, 5.73, 2.3, "43 / 43 Links OK", "Verified workspace integrity & offline operation with zero external API keys", AMBER)

    # Slide 10: Field Validation Slots (Honest Reporting)
    s10 = new_slide(prs, "09 / Ongoing Human & Benign-App Validation (Stage 06)", "Ready-to-Run Toolkits Awaiting Real Field Collection (Zero Fabricated Data)", 10)
    add_card(s10, 0.75, 1.65, 5.75, 4.95, BAY, TERRA)
    add_bullets(s10, 1.05, 1.95, 5.2, 4.4, [
        ("Benign PE evaluation:", "[MENUNGGU DATA NYATA] 20 to 30 Indonesian SME Windows utilities."),
        ("Automated script ready:", "_tools/run_benign_pe_test.py logs local FPR and millisecond latency."),
    ], font_size=19)
    add_card(s10, 6.83, 1.65, 5.75, 4.95, BAY, AMBER)
    add_bullets(s10, 7.13, 1.95, 5.2, 4.4, [
        ("Non-technical user study:", "[MENUNGGU DATA NYATA] 10 to 15 respondents comparing raw metrics vs. AppSentry."),
        ("Paired samples exported:", "docs/study_samples/ + _tools/analyze_user_study.py ready for scoring."),
    ], font_size=19)

    # Slide 11: Conclusion & Team Contributions
    s11 = new_slide(prs, "10 / Summary & Next Steps", "Key Takeaways & Balanced Group 2 Ownership", 11)
    add_card(s11, 0.75, 1.65, 11.83, 2.35, WELL, AMBER)
    add_bullets(s11, 1.05, 1.85, 11.2, 2.0, [
        ("Measurable AI impact:", "97.77% temporal accuracy and 0.9976 ROC-AUC in 12.07 MB offline package."),
        ("Human-centered explainability:", "Deterministic Indonesian TreeSHAP reports empower SMEs to act safely."),
    ], font_size=19)
    add_card(s11, 0.75, 4.25, 3.75, 2.35, BAY, TERRA)
    add_card(s11, 4.79, 4.25, 3.75, 2.35, BAY, TEAL)
    add_card(s11, 8.83, 4.25, 3.75, 2.35, BAY, AMBER)
    team = [
        ("Timothy S. D. (33.4%)", "Architecture, PE isolation, LightGBM + TreeSHAP, pytest"),
        ("Nathan J. A. K. (33.3%)", "EMBER2024 audit, Colab Ultra training & evaluation"),
        ("Cornelius N. B. (33.3%)", "Streamlit UI, Indonesian reports, study & deck"),
    ]
    for i, (name, role) in enumerate(team):
        tb = s11.shapes.add_textbox(Inches(1.0 + i * 4.04), Inches(4.5), Inches(3.3), Inches(1.9))
        tf = tb.text_frame
        tf.word_wrap = True
        p_n = tf.paragraphs[0]
        p_n.space_after = Pt(8)
        rn = p_n.add_run()
        rn.text = name
        rn.font.name = "Calibri"
        rn.font.size = Pt(20)
        rn.font.bold = True
        rn.font.color.rgb = INK
        p_r = tf.add_paragraph()
        rr = p_r.add_run()
        rr.text = role
        rr.font.name = "Calibri"
        rr.font.size = Pt(18)
        rr.font.color.rgb = MUTED

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PATH))

    # Lint slides
    all_txt = []
    for slide in prs.slides:
        for shp in slide.shapes:
            if shp.has_text_frame:
                all_txt.append(shp.text_frame.text)
    joined = "\n".join(all_txt)
    assert "\u2014" not in joined and "\u2013" not in joined, "Banned dash found in pptx"
    print(f"Built {OUT_PATH} | slides={len(prs.slides)} | lint=PASS")


if __name__ == "__main__":
    build_deck()
