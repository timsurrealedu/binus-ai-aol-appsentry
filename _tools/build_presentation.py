"""Build 11-slide 16:9 Timmy's Touch v4.2.0 (Morning Fjord) deck for AppSentry.

Design Read:
Reading this as: 11-slide 16:9 university PKM-KC technical presentation deck for
BINUS AI lecturers and peers in Deck mode, palette Morning Fjord, dials 6/1/4.

Output: docs/Group2_AppSentry_Presentation.pptx
"""

from __future__ import annotations

import io
import json
from collections import deque
from pathlib import Path
from typing import Any

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "docs" / "Group2_AppSentry_Presentation.pptx"
LOGO_PATH = ROOT / "_assets" / "binus_logo.png"
EVAL_PATH = ROOT / "models" / "eval_summary.json"
META_PATH = ROOT / "models" / "model_metadata.json"
SPLIT_PATH = ROOT / "stages" / "01_data-audit" / "output" / "split_manifest.json"
PLOTS_DIR = ROOT / "stages" / "06_evaluation-study" / "output" / "plots"

# Timmy's Touch v4.2.0: Morning Fjord tokens
BG_TOP = "F5F9F8"
BG_BOTTOM = "E6EFED"
BG_0 = RGBColor(0xED, 0xF3, 0xF2)
BG_1 = RGBColor(0xE3, 0xEC, 0xEA)
BG_ELEVATED = RGBColor(0xF7, 0xFB, 0xFA)
BG_WELL = RGBColor(0xD8, 0xE4, 0xE2)

BORDER_WHISPER = RGBColor(0xCD, 0xDB, 0xD9)
BORDER_DIVIDER = RGBColor(0xD5, 0xE1, 0xDF)
BORDER_TRAY = RGBColor(0xC9, 0xD7, 0xD5)

FG_0 = RGBColor(0x14, 0x25, 0x2C)
FG_1 = RGBColor(0x29, 0x3D, 0x45)
FG_2 = RGBColor(0x46, 0x5D, 0x66)

ACCENT = RGBColor(0x18, 0x5D, 0x78)
ACCENT_SOFT = RGBColor(0xDC, 0xE8, 0xEC)
ACCENT_INK = RGBColor(0xF5, 0xFA, 0xF9)

PLATE_SOLID = RGBColor(0x18, 0x32, 0x3D)
PLATE_INK = RGBColor(0xEF, 0xF6, 0xF5)
PLATE_MUTED = RGBColor(0xB8, 0xCE, 0xD4)
PLATE_DIVIDER = RGBColor(0x31, 0x50, 0x5C)

WARN_BG = RGBColor(0xEF, 0xE3, 0xD2)
WARN_FG = RGBColor(0x4F, 0x2E, 0x04)

FONT_DISPLAY = "Newsreader"
FONT_SANS = "DM Sans"

SLIDE_W = 13.333
SLIDE_H = 7.5


def apply_canvas_gradient(slide: Any) -> None:
    """Apply subtle Morning Fjord atmospheric top-to-bottom canvas gradient."""
    c_sld = slide._element.cSld
    old_bg = c_sld.find(qn("p:bg"))
    if old_bg is not None:
        c_sld.remove(old_bg)
    bg_xml = parse_xml(
        f'<p:bg {nsdecls("p", "a")}>'
        "<p:bgPr>"
        '<a:gradFill flip="none" rotWithShape="1">'
        "<a:gsLst>"
        f'<a:gs pos="0"><a:srgbClr val="{BG_TOP}"/></a:gs>'
        f'<a:gs pos="55000"><a:srgbClr val="EDF3F2"/></a:gs>'
        f'<a:gs pos="100000"><a:srgbClr val="{BG_BOTTOM}"/></a:gs>'
        "</a:gsLst>"
        '<a:lin ang="5400000" scaled="1"/>'
        "</a:gradFill>"
        "<a:effectLst/>"
        "</p:bgPr>"
        "</p:bg>"
    )
    c_sld.insert(0, bg_xml)


def apply_no_shadow(shape: Any) -> None:
    """Explicitly clear default PowerPoint shape shadow."""
    sp_pr = shape._element.spPr
    old_eff = sp_pr.find(qn("a:effectLst"))
    if old_eff is not None:
        sp_pr.remove(old_eff)
    sp_pr.append(parse_xml(f'<a:effectLst {nsdecls("a")}/>'))


def apply_whisper_shadow(shape: Any) -> None:
    """Attach a whisper-light DrawingML outer shadow (#14252c at 6% alpha)."""
    sp_pr = shape._element.spPr
    old_eff = sp_pr.find(qn("a:effectLst"))
    if old_eff is not None:
        sp_pr.remove(old_eff)
    eff_xml = parse_xml(
        f'<a:effectLst {nsdecls("a")}>'
        '<a:outerShdw blurRad="114300" dist="25400" dir="5400000" algn="ctr" rotWithShape="0">'
        '<a:srgbClr val="14252C"><a:alpha val="6000"/></a:srgbClr>'
        "</a:outerShdw>"
        "</a:effectLst>"
    )
    sp_pr.append(eff_xml)


def set_run(
    run: Any,
    text: str,
    *,
    font: str = FONT_SANS,
    size: float = 16.0,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = FG_0,
    lang: str = "en-US",
) -> Any:
    """Configure run text, font, color, and explicit spellcheck language."""
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    r_pr = run._r.get_or_add_rPr()
    r_pr.set("lang", lang)
    return run


def add_rounded_card(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    *,
    fill: RGBColor = BG_ELEVATED,
    border: RGBColor | None = BORDER_WHISPER,
    border_pt: float = 0.75,
    radius_in: float = 0.17,
    shadow: bool = True,
) -> Any:
    """Create a concentric rounded-rectangle surface."""
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    shp.adjustments[0] = min(0.5, radius_in / min(width, height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if border is not None:
        shp.line.color.rgb = border
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    if shadow:
        apply_whisper_shadow(shp)
    else:
        apply_no_shadow(shp)
    return shp


def add_hairline(
    slide: Any,
    left: float,
    top: float,
    width: float,
    color: RGBColor = BORDER_DIVIDER,
    pt: float = 0.75,
) -> Any:
    """Add a clean horizontal connector hairline."""
    line = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT,
        Inches(left),
        Inches(top),
        Inches(left + width),
        Inches(top),
    )
    line.line.color.rgb = color
    line.line.width = Pt(pt)
    apply_no_shadow(line)
    return line


def add_textbox(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    *,
    anchor: MSO_ANCHOR = MSO_ANCHOR.TOP,
) -> Any:
    """Create a clean margin-free textbox with word wrap enabled."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    return tf


def new_slide(
    prs: Presentation,
    title: str | None = None,
    subtitle: str | None = None,
    slide_num: int = 1,
    total_slides: int = 11,
    *,
    show_footer: bool = True,
) -> Any:
    """Create a blank 16:9 slide with Morning Fjord canvas, title, and quiet footer."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    apply_canvas_gradient(slide)

    if title:
        tf_t = add_textbox(slide, 0.75, 0.52, 11.83, 0.72)
        p_t = tf_t.paragraphs[0]
        p_t.line_spacing = 1.12
        set_run(p_t.add_run(), title, font=FONT_DISPLAY, size=29, bold=True, color=FG_0)

    if subtitle:
        tf_s = add_textbox(slide, 0.75, 1.16, 11.4, 0.42)
        p_s = tf_s.paragraphs[0]
        set_run(p_s.add_run(), subtitle, font=FONT_SANS, size=14.5, color=FG_2)

    if show_footer:
        add_hairline(slide, 0.75, 6.92, 11.83, BORDER_DIVIDER, 0.6)
        tf_fl = add_textbox(slide, 0.75, 7.00, 7.5, 0.30)
        p_fl = tf_fl.paragraphs[0]
        set_run(p_fl.add_run(), "AppSentry, Group 2 LA07", font=FONT_SANS, size=10.5, color=FG_2)

        tf_fr = add_textbox(slide, 9.50, 7.00, 3.08, 0.30)
        p_fr = tf_fr.paragraphs[0]
        p_fr.alignment = PP_ALIGN.RIGHT
        set_run(p_fr.add_run(), f"Slide {slide_num} of {total_slides}", font=FONT_SANS, size=10.5, color=FG_2)

    return slide


def transparent_binus_logo() -> io.BytesIO:
    """Flood-fill outer near-white background pixels of BINUS logo to alpha=0."""
    img = Image.open(LOGO_PATH).convert("RGBA")
    w, h = img.size
    px = img.load()
    visited = [[False] * h for _ in range(w)]
    queue: deque[tuple[int, int]] = deque()

    def is_bg(r: int, g: int, b: int) -> bool:
        return r >= 238 and g >= 238 and b >= 238

    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if is_bg(r, g, b):
                visited[x][y] = True
                queue.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not visited[x][y]:
                r, g, b, _ = px[x, y]
                if is_bg(r, g, b):
                    visited[x][y] = True
                    queue.append((x, y))

    while queue:
        cx, cy = queue.popleft()
        px[cx, cy] = (255, 255, 255, 0)
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[nx][ny]:
                r, g, b, _ = px[nx, ny]
                if is_bg(r, g, b):
                    visited[nx][ny] = True
                    queue.append((nx, ny))

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


def tint_plot_background(img_path: Path, target_rgb: tuple[int, int, int] = (0xF7, 0xFB, 0xFA)) -> io.BytesIO:
    """Remap pure/near-white plot canvas pixels to #f7fbfa so charts sit seamlessly on cards."""
    img = Image.open(img_path).convert("RGB")
    px = img.load()
    w, h = img.size
    tr, tg, tb = target_rgb
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if r >= 248 and g >= 248 and b >= 248:
                px[x, y] = (tr, tg, tb)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


def add_numbered_rows(
    slide: Any,
    left: float,
    top: float,
    width: float,
    row_height: float,
    items: list[tuple[str, str]],
    *,
    divider_color: RGBColor = BORDER_DIVIDER,
    num_color: RGBColor = ACCENT,
    title_color: RGBColor = FG_0,
    body_color: RGBColor = FG_1,
    body_size: float = 15.0,
) -> None:
    """Render clean numbered rows separated by subtle horizontal hairlines."""
    for idx, (head, desc) in enumerate(items):
        y = top + idx * row_height
        tf_n = add_textbox(slide, left, y + 0.02, 0.42, 0.42)
        p_n = tf_n.paragraphs[0]
        set_run(p_n.add_run(), f"{idx + 1}", font=FONT_SANS, size=18, bold=True, color=num_color)

        tf_b = add_textbox(slide, left + 0.44, y, width - 0.44, row_height - 0.14)
        p_h = tf_b.paragraphs[0]
        p_h.space_after = Pt(3)
        set_run(p_h.add_run(), head, font=FONT_SANS, size=16.5, bold=True, color=title_color)

        p_d = tf_b.add_paragraph()
        p_d.line_spacing = 1.22
        set_run(p_d.add_run(), desc, font=FONT_SANS, size=body_size, color=body_color)

        if idx < len(items) - 1:
            add_hairline(slide, left, y + row_height - 0.11, width, divider_color, 0.6)


def set_cell_borders_horizontal(cell: Any, top_hex: str | None, bottom_hex: str | None, sz_emu: int = 9525) -> None:
    """Set horizontal-only borders on a DrawingML table cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        old = tc_pr.find(qn(tag))
        if old is not None:
            tc_pr.remove(old)

    def make_ln(name: str, hex_val: str | None) -> Any:
        if hex_val is None:
            return parse_xml(f'<a:{name} {nsdecls("a")} w="0"><a:noFill/></a:{name}>')
        return parse_xml(
            f'<a:{name} {nsdecls("a")} w="{sz_emu}" cap="flat" cmpd="sng" algn="ctr">'
            f'<a:solidFill><a:srgbClr val="{hex_val}"/></a:solidFill>'
            f"</a:{name}>"
        )

    tc_pr.append(make_ln("lnL", None))
    tc_pr.append(make_ln("lnR", None))
    tc_pr.append(make_ln("lnT", top_hex))
    tc_pr.append(make_ln("lnB", bottom_hex))


def build_deck() -> None:
    eval_data = json.loads(EVAL_PATH.read_text(encoding="utf-8"))
    meta_data = json.loads(META_PATH.read_text(encoding="utf-8"))
    split_data = json.loads(SPLIT_PATH.read_text(encoding="utf-8"))
    m_by_name = {item["model"]: item for item in eval_data["models"]}
    lgb = m_by_name["LightGBM (AppSentry 500K)"]
    lgb_cm = lgb["confusion_matrix"]
    ablation_map = {item["ablated_group"]: item for item in eval_data["ablation"]}

    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    total = 11

    # ------------------------------------------------------------------
    # Slide 1: Blueprint 1 - Open Horizon Cover
    # ------------------------------------------------------------------
    s1 = new_slide(prs, slide_num=1, total_slides=total, show_footer=False)

    # Subtle sea-glass concentric orbital cushion in upper right
    orb_outer = s1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.35), Inches(-1.15), Inches(5.15), Inches(5.15))
    orb_outer.fill.solid()
    orb_outer.fill.fore_color.rgb = BG_1
    orb_outer.line.color.rgb = BORDER_TRAY
    orb_outer.line.width = Pt(1.0)
    apply_no_shadow(orb_outer)

    orb_inner = s1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10.35), Inches(-0.15), Inches(3.15), Inches(3.15))
    orb_inner.fill.solid()
    orb_inner.fill.fore_color.rgb = ACCENT_SOFT
    orb_inner.line.fill.background()
    apply_no_shadow(orb_inner)

    s1.shapes.add_picture(transparent_binus_logo(), Inches(0.85), Inches(0.72), width=Inches(1.55))

    tf_title = add_textbox(s1, 0.85, 2.25, 10.6, 1.95)
    p_t = tf_title.paragraphs[0]
    p_t.line_spacing = 1.12
    set_run(
        p_t.add_run(),
        "AppSentry: Offline PE malware risk scanner with Indonesian explanations",
        font=FONT_DISPLAY,
        size=42,
        bold=True,
        color=FG_0,
    )

    tf_sub = add_textbox(s1, 0.85, 4.30, 8.9, 0.90)
    p_sub = tf_sub.paragraphs[0]
    p_sub.line_spacing = 1.28
    set_run(
        p_sub.add_run(),
        "Protecting Indonesian SMEs from unverified Windows installers without cloud uploads or security jargon.",
        font=FONT_SANS,
        size=19,
        color=FG_2,
    )

    add_hairline(s1, 0.85, 5.45, 11.63, BORDER_TRAY, 0.8)

    meta_cols = [
        ("Program and SDG", "PKM-KC Karsa Cipta\nSDG 9, SME tech adoption (AoL v)", 0.85, 3.1),
        (
            "Group 2, Class LA07",
            "Timothy S. Darmawan (2902578396)\nNathan J. A. Kurniawan (2902558021)\nCornelius N. Bedu (2902594033)",
            4.35,
            4.8,
        ),
        ("Course and Session", "Artificial Intelligence\nBINUS University, Slide 1 of 11", 9.65, 2.83),
    ]
    for label, val, left, w in meta_cols:
        tf_m = add_textbox(s1, left, 5.65, w, 1.35)
        pm0 = tf_m.paragraphs[0]
        pm0.space_after = Pt(4)
        set_run(pm0.add_run(), label, font=FONT_SANS, size=12, bold=True, color=ACCENT)
        pm1 = tf_m.add_paragraph()
        pm1.line_spacing = 1.25
        set_run(pm1.add_run(), val, font=FONT_SANS, size=13, color=FG_1)

    # ------------------------------------------------------------------
    # Slide 2: Blueprint 2 - Asymmetric 62/38 Split + Rounded Polarity Plate
    # ------------------------------------------------------------------
    s2 = new_slide(
        prs,
        "Indonesian SMEs face malware exposure without local guardrails",
        "Small enterprises install third-party Windows tools directly without IT teams or private scanning.",
        slide_num=2,
        total_slides=total,
    )
    add_rounded_card(s2, 0.75, 1.72, 7.25, 4.92, fill=BG_ELEVATED, radius_in=0.17)
    add_numbered_rows(
        s2,
        1.10,
        2.02,
        6.55,
        1.52,
        [
            (
                "Zero dedicated IT security staff",
                "SMEs install Windows POS, accounting, and tax tools straight from third-party sites (OECD, 2021).",
            ),
            (
                "Cloud scanners risk business privacy",
                "Uploading proprietary installers to external services can expose sensitive company files.",
            ),
            (
                "Opaque English security alerts",
                "Raw antivirus detection ratios give non-technical owners no clear Bahasa Indonesia next step.",
            ),
        ],
        body_size=14.5,
    )

    # Right 38%: Top Polarity Plate + Bottom Recessed Well
    add_rounded_card(s2, 8.28, 1.72, 4.30, 2.52, fill=PLATE_SOLID, border=None, radius_in=0.17, shadow=True)
    tf_p2 = add_textbox(s2, 8.60, 2.00, 3.66, 2.00)
    p2_0 = tf_p2.paragraphs[0]
    p2_0.space_after = Pt(6)
    set_run(p2_0.add_run(), "SDG 9", font=FONT_DISPLAY, size=36, bold=True, color=PLATE_INK)
    p2_1 = tf_p2.add_paragraph()
    p2_1.line_spacing = 1.25
    set_run(
        p2_1.add_run(),
        "Overcoming SME technology adoption barriers (AoL Problem v) amid 330.5M cyber anomalies in 2024 (BSSN, 2025).",
        font=FONT_SANS,
        size=14.5,
        color=PLATE_MUTED,
    )

    add_rounded_card(s2, 8.28, 4.46, 4.30, 2.18, fill=BG_WELL, border=BORDER_TRAY, radius_in=0.13, shadow=False)
    tf_w2 = add_textbox(s2, 8.60, 4.72, 3.66, 1.72)
    pw2_0 = tf_w2.paragraphs[0]
    pw2_0.space_after = Pt(6)
    set_run(pw2_0.add_run(), "100% offline", font=FONT_DISPLAY, size=30, bold=True, color=ACCENT)
    pw2_1 = tf_w2.add_paragraph()
    pw2_1.line_spacing = 1.25
    set_run(
        pw2_1.add_run(),
        "Zero network calls, zero file execution, and local TreeSHAP guidance in plain Bahasa Indonesia.",
        font=FONT_SANS,
        size=14.5,
        color=FG_1,
    )

    # ------------------------------------------------------------------
    # Slide 3: Blueprint 4 - Stage Flow Plate inside Concentric Tray
    # ------------------------------------------------------------------
    s3 = new_slide(
        prs,
        "Turning Windows PE binaries into Indonesian guidance",
        "Three isolated stages move from raw .exe or .dll validation to plain-language recommendations.",
        slide_num=3,
        total_slides=total,
    )
    add_rounded_card(s3, 0.75, 1.72, 11.83, 3.85, fill=BG_1, border=BORDER_TRAY, radius_in=0.25, shadow=False)

    stage_cards = [
        (
            "1",
            "Validate and isolate",
            "Verify .exe or .dll extensions, MZ/PE headers, and 50 MB size cap inside a 25-second subprocess worker so malformed files cannot crash the host UI.",
        ),
        (
            "2",
            "Extract 2,568 static features",
            "Compute exact EMBER2024 thrember v3 static vectors across 12 semantic PE feature groups without ever executing the uploaded binary.",
        ),
        (
            "3",
            "Score and explain locally",
            "LightGBM scores calibrated risk (Low, Medium, High), while TreeSHAP and factual PE evidence map deterministically to Indonesian actions.",
        ),
    ]
    for i, (num, head, desc) in enumerate(stage_cards):
        cx = 0.97 + i * 3.84
        add_rounded_card(s3, cx, 1.94, 3.68, 3.41, fill=BG_ELEVATED, radius_in=0.17)
        tf_c = add_textbox(s3, cx + 0.28, 2.20, 3.12, 2.95)
        pc0 = tf_c.paragraphs[0]
        pc0.space_after = Pt(10)
        set_run(pc0.add_run(), f"Step {num}", font=FONT_SANS, size=13, bold=True, color=ACCENT)
        pc1 = tf_c.add_paragraph()
        pc1.space_after = Pt(10)
        set_run(pc1.add_run(), head, font=FONT_DISPLAY, size=21, bold=True, color=FG_0)
        pc2 = tf_c.add_paragraph()
        pc2.line_spacing = 1.28
        set_run(pc2.add_run(), desc, font=FONT_SANS, size=14.5, color=FG_1)

    add_rounded_card(s3, 0.75, 5.76, 11.83, 0.88, fill=BG_WELL, border=BORDER_TRAY, radius_in=0.13, shadow=False)
    guarantees = [
        ("Subprocess timeout", "25 seconds max"),
        ("Upload ceiling", "50 MB per PE file"),
        ("External LLM APIs", "Zero (deterministic)"),
    ]
    for i, (g_k, g_v) in enumerate(guarantees):
        gx = 1.05 + i * 3.92
        tf_g = add_textbox(s3, gx, 5.93, 3.55, 0.56)
        pg0 = tf_g.paragraphs[0]
        set_run(pg0.add_run(), f"{g_k}: ", font=FONT_SANS, size=13.5, color=FG_2)
        set_run(pg0.add_run(), g_v, font=FONT_SANS, size=14, bold=True, color=FG_0)

    # ------------------------------------------------------------------
    # Slide 4: Blueprint 4 Variant - Chronological Split Band + Proof Card
    # ------------------------------------------------------------------
    s4 = new_slide(
        prs,
        "Chronological EMBER2024 split prevents temporal data leakage",
        "All training, validation, and testing partitions follow strict first-seen week order.",
        slide_num=4,
        total_slides=total,
    )
    add_rounded_card(s4, 0.75, 1.72, 11.83, 2.65, fill=BG_1, border=BORDER_TRAY, radius_in=0.25, shadow=False)

    splits = [
        (f"{split_data['train_count']:,}", "Training set", "Weeks 1 to 44 (45.45% malware)", False),
        (f"{split_data['val_count']:,}", "Validation and calibration", "Weeks 45 to 52 (45.37% malware)", False),
        (f"{split_data['test_count']:,}", "Untouched future test", "Weeks 53 to 64 (42.64% malware)", True),
    ]
    for i, (val, title_s, sub_s, is_plate) in enumerate(splits):
        sx = 0.97 + i * 3.84
        add_rounded_card(
            s4,
            sx,
            1.94,
            3.68,
            2.21,
            fill=PLATE_SOLID if is_plate else BG_ELEVATED,
            border=None if is_plate else BORDER_WHISPER,
            radius_in=0.17,
        )
        tf_sp = add_textbox(s4, sx + 0.28, 2.22, 3.12, 1.70)
        ps0 = tf_sp.paragraphs[0]
        ps0.space_after = Pt(6)
        set_run(ps0.add_run(), val, font=FONT_DISPLAY, size=34, bold=True, color=PLATE_INK if is_plate else ACCENT)
        ps1 = tf_sp.add_paragraph()
        ps1.space_after = Pt(4)
        set_run(ps1.add_run(), title_s, font=FONT_SANS, size=16, bold=True, color=PLATE_INK if is_plate else FG_0)
        ps2 = tf_sp.add_paragraph()
        set_run(ps2.add_run(), sub_s, font=FONT_SANS, size=13.5, color=PLATE_MUTED if is_plate else FG_2)

    add_rounded_card(s4, 0.75, 4.58, 11.83, 2.06, fill=BG_ELEVATED, radius_in=0.17)
    proofs = [
        ("Zero SHA-256 overlap", "Verified 0% hash duplication across train, validation, and future test partitions."),
        ("Bit-exact extractor parity", "Local Python thrember v3 extractor matches Colab Ultra training vectors across all 2,568 dimensions."),
        ("Evasive stress test", f"Evaluated separately on {split_data['challenge_count']:,} packed and obfuscated Challenge Set binaries."),
    ]
    for i, (p_head, p_desc) in enumerate(proofs):
        px = 1.05 + i * 3.88
        tf_pr = add_textbox(s4, px, 4.86, 3.55, 1.55)
        pp0 = tf_pr.paragraphs[0]
        pp0.space_after = Pt(8)
        set_run(pp0.add_run(), p_head, font=FONT_SANS, size=16, bold=True, color=FG_0)
        pp1 = tf_pr.add_paragraph()
        pp1.line_spacing = 1.25
        set_run(pp1.add_run(), p_desc, font=FONT_SANS, size=14, color=FG_1)

    # ------------------------------------------------------------------
    # Slide 5: Blueprint 3 - Clean Comparison Table
    # ------------------------------------------------------------------
    s5 = new_slide(
        prs,
        "LightGBM 500K reaches 97.77% accuracy in a 12.07 MB artifact",
        "Evaluated once on 150,000 untouched EMBER2024 temporal test samples (Weeks 53 to 64).",
        slide_num=5,
        total_slides=total,
    )
    add_rounded_card(s5, 0.75, 1.72, 11.83, 4.92, fill=BG_ELEVATED, radius_in=0.17)

    rows_s5 = [
        ["Model", "Accuracy", "Precision", "Recall", "ROC-AUC", "FPR", "Size"],
        ["Rule Heuristic (Baseline)", "58.68%", "50.83%", "94.88%", "0.7857", "68.24%", "0.01 MB"],
        ["Logistic Regression", "84.14%", "96.78%", "64.98%", "0.9585", "1.61%", "0.07 MB"],
        ["Random Forest (50K)", "95.82%", "96.63%", "93.46%", "0.9931", "2.42%", "22.58 MB"],
        ["LightGBM Stage A (50K)", "96.26%", "96.83%", "94.31%", "0.9947", "2.29%", "3.24 MB"],
        [
            "LightGBM AppSentry (500K)",
            f"{lgb['accuracy'] * 100:.2f}%",
            f"{lgb['precision_malicious'] * 100:.2f}%",
            f"{lgb['recall_malicious'] * 100:.2f}%",
            f"{lgb['roc_auc']:.4f}",
            f"{lgb['fpr'] * 100:.2f}%",
            f"{lgb['model_size_mb']:.2f} MB",
        ],
    ]
    tbl_shape = s5.shapes.add_table(len(rows_s5), 7, Inches(1.05), Inches(1.98), Inches(11.23), Inches(4.40))
    tbl = tbl_shape.table
    col_w = [3.55, 1.28, 1.28, 1.24, 1.32, 1.22, 1.34]
    for j, w in enumerate(col_w):
        tbl.columns[j].width = Inches(w)

    for r_idx, row_vals in enumerate(rows_s5):
        is_hdr = r_idx == 0
        is_best = r_idx == len(rows_s5) - 1
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = ACCENT_SOFT if is_best else BG_ELEVATED
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.10)
            cell.margin_top = Inches(0.06)
            cell.margin_bottom = Inches(0.06)

            if is_hdr:
                set_cell_borders_horizontal(cell, None, "C9D7D5", sz_emu=12700)
            elif is_best:
                set_cell_borders_horizontal(cell, "B6CED6", "185D78", sz_emu=12700)
            else:
                set_cell_borders_horizontal(cell, None, "D5E1DF", sz_emu=9525)

            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.RIGHT
            color = ACCENT if (is_best and c_idx > 0) else (FG_0 if is_best else (FG_2 if is_hdr else FG_1))
            set_run(
                p.add_run(),
                val,
                font=FONT_SANS,
                size=14 if is_hdr else 15.5,
                bold=(is_hdr or is_best),
                color=color,
            )

    # ------------------------------------------------------------------
    # Slide 6: Blueprint 5 Variant - ROC Curve + Native High-Contrast Confusion Matrix
    # ------------------------------------------------------------------
    s6 = new_slide(
        prs,
        "Strong class separation with a 1.13% false positive rate",
        "ROC discrimination (0.9976 AUC) paired with exact 150,000-sample confusion counts.",
        slide_num=6,
        total_slides=total,
    )
    add_rounded_card(s6, 0.75, 1.72, 6.45, 4.92, fill=BG_ELEVATED, radius_in=0.17)
    s6.shapes.add_picture(
        tint_plot_background(PLOTS_DIR / "roc_curves.png"),
        Inches(0.95),
        Inches(1.88),
        width=Inches(6.05),
    )

    add_rounded_card(s6, 7.45, 1.72, 5.13, 4.92, fill=BG_ELEVATED, radius_in=0.17)
    tf_cm_h = add_textbox(s6, 7.75, 1.96, 4.55, 0.40)
    set_run(tf_cm_h.paragraphs[0].add_run(), "LightGBM 500K confusion matrix", font=FONT_SANS, size=16.5, bold=True, color=FG_0)

    tf_pred = add_textbox(s6, 8.65, 2.40, 3.55, 0.30)
    p_pr = tf_pred.paragraphs[0]
    p_pr.alignment = PP_ALIGN.CENTER
    set_run(p_pr.add_run(), "Predicted class", font=FONT_SANS, size=12.5, bold=True, color=FG_2)

    for idx, lbl in enumerate(("Benign", "Malicious")):
        tf_c_lbl = add_textbox(s6, 8.65 + idx * 1.82, 2.70, 1.72, 0.30)
        p_cl = tf_c_lbl.paragraphs[0]
        p_cl.alignment = PP_ALIGN.CENTER
        set_run(p_cl.add_run(), lbl, font=FONT_SANS, size=13, color=FG_1)

    for idx, lbl in enumerate(("Actual\nBenign", "Actual\nMalicious")):
        tf_r_lbl = add_textbox(s6, 7.68, 3.25 + idx * 1.38, 0.90, 0.90, anchor=MSO_ANCHOR.MIDDLE)
        p_rl = tf_r_lbl.paragraphs[0]
        p_rl.alignment = PP_ALIGN.RIGHT
        set_run(p_rl.add_run(), lbl, font=FONT_SANS, size=12.5, color=FG_1)

    cm_cells = [
        (0, 0, f"{lgb_cm['tn']:,}", "True Negative", PLATE_SOLID, PLATE_INK, PLATE_MUTED),
        (0, 1, f"{lgb_cm['fp']:,}", "False Positive", BG_WELL, FG_0, FG_2),
        (1, 0, f"{lgb_cm['fn']:,}", "False Negative", BG_WELL, FG_0, FG_2),
        (1, 1, f"{lgb_cm['tp']:,}", "True Positive", ACCENT, ACCENT_INK, ACCENT_SOFT),
    ]
    for r_i, c_i, val_s, cap_s, bg_c, val_c, cap_c in cm_cells:
        bx = 8.65 + c_i * 1.82
        by = 3.06 + r_i * 1.38
        add_rounded_card(s6, bx, by, 1.72, 1.26, fill=bg_c, border=None, radius_in=0.13, shadow=False)
        tf_cell = add_textbox(s6, bx + 0.10, by + 0.18, 1.52, 0.92, anchor=MSO_ANCHOR.MIDDLE)
        p_v = tf_cell.paragraphs[0]
        p_v.alignment = PP_ALIGN.CENTER
        p_v.space_after = Pt(2)
        set_run(p_v.add_run(), val_s, font=FONT_DISPLAY, size=24, bold=True, color=val_c)
        p_c = tf_cell.add_paragraph()
        p_c.alignment = PP_ALIGN.CENTER
        set_run(p_c.add_run(), cap_s, font=FONT_SANS, size=11.5, color=cap_c)

    tf_cm_f = add_textbox(s6, 7.75, 5.92, 4.55, 0.50)
    p_cf = tf_cm_f.paragraphs[0]
    p_cf.line_spacing = 1.2
    set_run(
        p_cf.add_run(),
        f"PR-AUC {lgb['pr_auc']:.4f}, FNR {lgb['fnr'] * 100:.2f}%, FPR {lgb['fpr'] * 100:.2f}% across 150,000 samples.",
        font=FONT_SANS,
        size=13,
        color=FG_2,
    )

    # ------------------------------------------------------------------
    # Slide 7: Blueprint 5 - 60/38 Evidence Chart + Takeaway Stack
    # ------------------------------------------------------------------
    s7 = new_slide(
        prs,
        "PE section structure and Windows API imports drive predictions",
        "Zero-masking ablation confirms which static signals carry final classification accuracy.",
        slide_num=7,
        total_slides=total,
    )
    add_rounded_card(s7, 0.75, 1.72, 7.10, 4.92, fill=BG_ELEVATED, radius_in=0.17)
    s7.shapes.add_picture(
        tint_plot_background(PLOTS_DIR / "shap_group_importance.png"),
        Inches(0.95),
        Inches(2.00),
        width=Inches(6.70),
    )

    add_rounded_card(s7, 8.10, 1.72, 4.48, 1.58, fill=PLATE_SOLID, border=None, radius_in=0.17)
    tf_p7 = add_textbox(s7, 8.38, 1.94, 3.92, 1.20)
    p7_0 = tf_p7.paragraphs[0]
    p7_0.space_after = Pt(5)
    set_run(p7_0.add_run(), "Deterministic Bahasa Indonesia", font=FONT_DISPLAY, size=19.5, bold=True, color=PLATE_INK)
    p7_1 = tf_p7.add_paragraph()
    p7_1.line_spacing = 1.22
    set_run(
        p7_1.add_run(),
        "Top 3 TreeSHAP groups combine with factual PE parser evidence to explain risk in plain language.",
        font=FONT_SANS,
        size=13.5,
        color=PLATE_MUTED,
    )

    add_rounded_card(s7, 8.10, 3.50, 4.48, 3.14, fill=BG_ELEVATED, radius_in=0.17)
    tf_ab_h = add_textbox(s7, 8.38, 3.70, 3.92, 0.34)
    set_run(tf_ab_h.paragraphs[0].add_run(), "Accuracy drop when group is masked", font=FONT_SANS, size=14, bold=True, color=FG_0)

    base_acc = lgb["accuracy"]
    ab_rows = [
        ("Section structure", ablation_map["section"]["accuracy"]),
        ("Windows API imports", ablation_map["imports"]["accuracy"]),
        ("Authenticode signature", ablation_map["authenticode"]["accuracy"]),
        ("PE parser warnings", ablation_map["pefilewarnings"]["accuracy"]),
    ]
    for idx, (label_ab, acc_ab) in enumerate(ab_rows):
        ay = 4.14 + idx * 0.60
        drop_pct = (acc_ab - base_acc) * 100
        tf_al = add_textbox(s7, 8.38, ay, 2.75, 0.42)
        set_run(tf_al.paragraphs[0].add_run(), label_ab, font=FONT_SANS, size=14, color=FG_1)

        tf_ar = add_textbox(s7, 11.15, ay, 1.15, 0.42)
        p_ar = tf_ar.paragraphs[0]
        p_ar.alignment = PP_ALIGN.RIGHT
        set_run(p_ar.add_run(), f"{drop_pct:.2f}%", font=FONT_SANS, size=14.5, bold=True, color=ACCENT)

        if idx < len(ab_rows) - 1:
            add_hairline(s7, 8.38, ay + 0.48, 3.92, BORDER_DIVIDER, 0.6)

    # ------------------------------------------------------------------
    # Slide 8: Blueprint 2 Reversed - Left Polarity Plate + Right Guardrails
    # ------------------------------------------------------------------
    s8 = new_slide(
        prs,
        "44.21% recall on evasive files defines static analysis limits",
        "AppSentry reports boundaries honestly and pairs calibrated warnings with host isolation.",
        slide_num=8,
        total_slides=total,
    )
    add_rounded_card(s8, 0.75, 1.72, 4.30, 4.92, fill=PLATE_SOLID, border=None, radius_in=0.17)
    tf_p8_top = add_textbox(s8, 1.08, 2.02, 3.64, 1.95)
    p8_0 = tf_p8_top.paragraphs[0]
    p8_0.space_after = Pt(6)
    set_run(p8_0.add_run(), f"{eval_data['challenge_set']['accuracy'] * 100:.2f}%", font=FONT_DISPLAY, size=42, bold=True, color=PLATE_INK)
    p8_1 = tf_p8_top.add_paragraph()
    p8_1.line_spacing = 1.25
    set_run(
        p8_1.add_run(),
        f"Recall on {eval_data['challenge_set']['samples']:,} evasive Challenge Set binaries that use aggressive packing.",
        font=FONT_SANS,
        size=14.5,
        color=PLATE_MUTED,
    )

    add_hairline(s8, 1.08, 4.22, 3.64, PLATE_DIVIDER, 0.8)

    tf_p8_bot = add_textbox(s8, 1.08, 4.46, 3.64, 1.85)
    p8_2 = tf_p8_bot.paragraphs[0]
    p8_2.space_after = Pt(6)
    set_run(
        p8_2.add_run(),
        f"{meta_data['thresholds']['low_max']:.2f} to {meta_data['thresholds']['high_min']:.2f}",
        font=FONT_DISPLAY,
        size=32,
        bold=True,
        color=PLATE_INK,
    )
    p8_3 = tf_p8_bot.add_paragraph()
    p8_3.line_spacing = 1.25
    set_run(
        p8_3.add_run(),
        "Calibrated Medium Risk band flags uncertain binaries for manual publisher verification.",
        font=FONT_SANS,
        size=14.5,
        color=PLATE_MUTED,
    )

    add_rounded_card(s8, 5.33, 1.72, 7.25, 4.92, fill=BG_ELEVATED, radius_in=0.17)
    add_numbered_rows(
        s8,
        5.68,
        1.96,
        6.55,
        1.14,
        [
            (
                "Why Challenge Set recall drops",
                "Aggressive packing and runtime encryption conceal payloads until execution.",
            ),
            (
                "High-entropy Indonesian caution",
                "Elevated section entropy triggers a clear verification warning instead of false certainty.",
            ),
            (
                "Isolated host guardrails",
                "25-second subprocess timeout and 50 MB upload cap protect local SME machines.",
            ),
            (
                "Complements Windows Defender",
                "Designed for pre-install screening alongside real-time OS antivirus protection.",
            ),
        ],
        body_size=14.0,
    )

    # ------------------------------------------------------------------
    # Slide 9: Concentric Bento Tray + Verification Proof Row
    # ------------------------------------------------------------------
    s9 = new_slide(
        prs,
        "Verified offline Streamlit prototype with Safe Demo Mode",
        "Stage 05 deliverable tested end-to-end across PE validation, TreeSHAP, and export.",
        slide_num=9,
        total_slides=total,
    )
    add_rounded_card(s9, 0.75, 1.72, 11.83, 2.75, fill=BG_1, border=BORDER_TRAY, radius_in=0.25, shadow=False)

    proto_cards = [
        ("Direct local PE scan", "Upload .exe or .dll files for sub-second LightGBM scoring and TreeSHAP evidence."),
        ("Safe Demo Mode", "Three real EMBER2024 test vectors (Low, Medium, High) run safely with zero malware binaries."),
        ("HTML/PDF and SQLite", "Export Indonesian audit reports in one click and store scan history locally on consent."),
    ]
    for i, (head, desc) in enumerate(proto_cards):
        px = 0.97 + i * 3.84
        add_rounded_card(s9, px, 1.94, 3.68, 2.31, fill=BG_ELEVATED, radius_in=0.17)
        tf_pc = add_textbox(s9, px + 0.28, 2.22, 3.12, 1.80)
        ppc0 = tf_pc.paragraphs[0]
        ppc0.space_after = Pt(8)
        set_run(ppc0.add_run(), head, font=FONT_DISPLAY, size=20, bold=True, color=FG_0)
        ppc1 = tf_pc.add_paragraph()
        ppc1.line_spacing = 1.25
        set_run(ppc1.add_run(), desc, font=FONT_SANS, size=14.5, color=FG_1)

    add_rounded_card(s9, 0.75, 4.70, 5.75, 1.94, fill=PLATE_SOLID, border=None, radius_in=0.17)
    tf_v1 = add_textbox(s9, 1.10, 4.98, 5.05, 1.40)
    pv1_0 = tf_v1.paragraphs[0]
    pv1_0.space_after = Pt(6)
    set_run(pv1_0.add_run(), "17 of 17 tests passing", font=FONT_DISPLAY, size=30, bold=True, color=PLATE_INK)
    pv1_1 = tf_v1.add_paragraph()
    pv1_1.line_spacing = 1.25
    set_run(
        pv1_1.add_run(),
        "Automated pytest suite covering PE validator, subprocess isolation, LightGBM inference, TreeSHAP, and report export.",
        font=FONT_SANS,
        size=14,
        color=PLATE_MUTED,
    )

    add_rounded_card(s9, 6.83, 4.70, 5.75, 1.94, fill=BG_ELEVATED, radius_in=0.17)
    tf_v2 = add_textbox(s9, 7.18, 4.98, 5.05, 1.40)
    pv2_0 = tf_v2.paragraphs[0]
    pv2_0.space_after = Pt(6)
    set_run(pv2_0.add_run(), "43 of 43 links verified", font=FONT_DISPLAY, size=30, bold=True, color=ACCENT)
    pv2_1 = tf_v2.add_paragraph()
    pv2_1.line_spacing = 1.25
    set_run(
        pv2_1.add_run(),
        "Workspace integrity verified by _tools/links.py with zero external LLM APIs or cloud dependencies.",
        font=FONT_SANS,
        size=14,
        color=FG_1,
    )

    # ------------------------------------------------------------------
    # Slide 10: Balanced 2-Column Field Validation Cards
    # ------------------------------------------------------------------
    s10 = new_slide(
        prs,
        "Field validation toolkits ready for real data collection",
        "Zero fabricated numbers. Stage 06 field measurements remain open until live collection completes.",
        slide_num=10,
        total_slides=total,
    )
    field_cards = [
        (
            "Benign Indonesian SME PE audit",
            "Awaiting real data",
            [
                ("Target sample", "20 to 30 clean Windows utilities"),
                ("Runner script", "_tools/run_benign_pe_test.py", "zxx"),
                ("Measures", "Local false positive rate and latency"),
            ],
        ),
        (
            "Non-technical user comprehension study",
            "Awaiting real data",
            [
                ("Target sample", "10 to 15 consented adult respondents"),
                ("Study kit", "docs/study_samples/ + analyze_user_study.py", "zxx"),
                ("Measures", "Understandability vs raw output"),
            ],
        ),
    ]
    for i, (f_title, f_pill, rows) in enumerate(field_cards):
        fx = 0.75 + i * 6.08
        add_rounded_card(s10, fx, 1.72, 5.75, 4.92, fill=BG_ELEVATED, radius_in=0.17)
        pill = add_rounded_card(s10, fx + 0.34, 2.02, 1.95, 0.38, fill=WARN_BG, border=None, radius_in=0.19, shadow=False)
        tf_pl = pill.text_frame
        tf_pl.vertical_anchor = MSO_ANCHOR.MIDDLE
        p_pl = tf_pl.paragraphs[0]
        p_pl.alignment = PP_ALIGN.CENTER
        set_run(p_pl.add_run(), f_pill, font=FONT_SANS, size=12, bold=True, color=WARN_FG)

        tf_fh = add_textbox(s10, fx + 0.34, 2.54, 5.05, 0.72)
        p_fh = tf_fh.paragraphs[0]
        p_fh.line_spacing = 1.15
        set_run(p_fh.add_run(), f_title, font=FONT_DISPLAY, size=22, bold=True, color=FG_0)

        for r_idx, row_item in enumerate(rows):
            ry = 3.50 + r_idx * 0.96
            k_txt, v_txt = row_item[0], row_item[1]
            v_lang = row_item[2] if len(row_item) > 2 else "en-US"
            tf_rk = add_textbox(s10, fx + 0.34, ry, 5.05, 0.30)
            set_run(tf_rk.paragraphs[0].add_run(), k_txt, font=FONT_SANS, size=12.5, color=FG_2)
            tf_rv = add_textbox(s10, fx + 0.34, ry + 0.28, 5.05, 0.42)
            set_run(tf_rv.paragraphs[0].add_run(), v_txt, font=FONT_SANS, size=14.0, bold=True, color=FG_0, lang=v_lang)
            if r_idx < len(rows) - 1:
                add_hairline(s10, fx + 0.34, ry + 0.80, 5.05, BORDER_DIVIDER, 0.6)

    # ------------------------------------------------------------------
    # Slide 11: Blueprint 6 - Closing Polarity Plate + Team Ownership Card
    # ------------------------------------------------------------------
    s11 = new_slide(
        prs,
        "Key outcomes and Group 2 ownership",
        "Delivered as a verified offline PKM-KC prototype ready for field validation.",
        slide_num=11,
        total_slides=total,
    )
    add_rounded_card(s11, 0.75, 1.72, 5.85, 4.92, fill=PLATE_SOLID, border=None, radius_in=0.17)
    tf_c11 = add_textbox(s11, 1.12, 2.08, 5.10, 1.45)
    p11_0 = tf_c11.paragraphs[0]
    p11_0.line_spacing = 1.18
    set_run(
        p11_0.add_run(),
        "High-accuracy malware screening without surrendering SME privacy.",
        font=FONT_DISPLAY,
        size=24,
        bold=True,
        color=PLATE_INK,
    )
    outcomes = [
        "97.77% temporal test accuracy and 0.9976 ROC-AUC in 12.07 MB.",
        "100% offline LightGBM and deterministic Bahasa Indonesia TreeSHAP.",
        "Next: complete 20 to 30 benign PE scans and 10 to 15 user study responses.",
    ]
    for idx, line in enumerate(outcomes):
        oy = 3.88 + idx * 0.88
        add_hairline(s11, 1.12, oy - 0.14, 5.10, PLATE_DIVIDER, 0.6)
        tf_o = add_textbox(s11, 1.12, oy, 5.10, 0.68)
        po = tf_o.paragraphs[0]
        po.line_spacing = 1.22
        set_run(po.add_run(), line, font=FONT_SANS, size=14.5, color=PLATE_MUTED)

    add_rounded_card(s11, 6.88, 1.72, 5.70, 4.92, fill=BG_ELEVATED, radius_in=0.17)
    team = [
        ("Timothy S. Darmawan (50%)", "Lead architecture, Colab LightGBM + TreeSHAP, PE isolation, Streamlit MVP, report and deck"),
        ("Nathan J. A. Kurniawan (25%)", "Problem scoping, metric/ablation review, Stage 06 benign PE testing and Q&A"),
        ("Cornelius N. Bedu (25%)", "UMKM UX review, 10 to 15 user study, 60 to 90s demo clip and presentation"),
    ]
    add_numbered_rows(s11, 7.22, 2.04, 5.02, 1.50, team, body_size=14.0)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PATH))

    # Built-in lint
    all_txt: list[str] = []
    used_fonts: set[str] = set()
    for slide in prs.slides:
        for shp in slide.shapes:
            if shp.has_text_frame:
                all_txt.append(shp.text_frame.text)
                for p in shp.text_frame.paragraphs:
                    for r in p.runs:
                        if r.font.name:
                            used_fonts.add(r.font.name)
            if shp.has_table:
                for row in shp.table.rows:
                    for cell in row.cells:
                        all_txt.append(cell.text)
                        for p in cell.text_frame.paragraphs:
                            for r in p.runs:
                                if r.font.name:
                                    used_fonts.add(r.font.name)

    joined = "\n".join(all_txt)
    assert "\u2014" not in joined and "\u2013" not in joined, "Banned dash found in pptx"
    assert "> " not in joined, "Banned chevron bullet found in pptx"
    for banned in ("Calibri", "Carlito", "Arial", "Inter", "Space Grotesk"):
        assert banned not in used_fonts, f"Banned font {banned} found in pptx"
    print(f"Built {OUT_PATH} | slides={len(prs.slides)} | fonts={sorted(used_fonts)} | lint=PASS")


if __name__ == "__main__":
    build_deck()
