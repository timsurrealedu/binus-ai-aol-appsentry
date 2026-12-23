"""Build 13-slide 16:9 Timmy's Touch v6.4.3 (Morning Fjord) deck for AppSentry.

Design Read:
Reading this as: 13-slide 16:9 university PKM-KC technical presentation deck for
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
BENIGN_PATH = ROOT / "stages" / "06_evaluation-study" / "output" / "benign_pe_results.json"
STUDY_PATH = ROOT / "stages" / "06_evaluation-study" / "output" / "user_study_summary.json"
PLOTS_DIR = ROOT / "stages" / "06_evaluation-study" / "output" / "plots"

# Timmy's Touch v6.4.3: Morning Fjord (same-polarity light tonal plates)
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

PLATE_SOLID = RGBColor(0xDF, 0xE9, 0xE8)
PLATE_INK = FG_0
PLATE_MUTED = FG_1
PLATE_DIVIDER = BORDER_TRAY

WARN_BG = RGBColor(0xEF, 0xE3, 0xD2)
WARN_FG = RGBColor(0x4F, 0x2E, 0x04)

FONT_DISPLAY = "Newsreader"
FONT_SANS = "DM Sans"

SLIDE_W = 13.333
SLIDE_H = 7.5

AI_CLICHES = (
    "krusial",
    "vital",
    "holistik",
    "komprehensif",
    "menggarisbawahi",
    "menyoroti",
    "di era digital",
    "bukan sekadar",
    "hadir sebagai",
    "tak dapat dipungkiri",
)


def fmt_id_num(val: float, decimals: int = 4) -> str:
    return f"{val:.{decimals}f}".replace(".", ",")


def fmt_id_int(val: int) -> str:
    return f"{val:,}".replace(",", ".")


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
    lang: str = "id-ID",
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


def set_slide_notes(slide: Any, text: str) -> None:
    """Attach clean paragraph-formatted presenter notes directly under the slide."""
    tf = slide.notes_slide.notes_text_frame
    tf.clear()
    blocks = [b.strip() for b in text.strip().split("\n\n") if b.strip()]
    for idx, block in enumerate(blocks):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = block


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
    total_slides: int = 12,
    *,
    show_footer: bool = True,
) -> Any:
    """Create a blank 16:9 slide with Morning Fjord canvas, title, and quiet footer."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    apply_canvas_gradient(slide)

    if title:
        tf_t = add_textbox(slide, 0.75, 0.48, 11.83, 0.68)
        p_t = tf_t.paragraphs[0]
        p_t.line_spacing = 1.12
        set_run(p_t.add_run(), title, font=FONT_DISPLAY, size=27, bold=True, color=FG_0)

    if subtitle:
        tf_s = add_textbox(slide, 0.75, 1.12, 11.6, 0.42)
        p_s = tf_s.paragraphs[0]
        set_run(p_s.add_run(), subtitle, font=FONT_SANS, size=14.0, color=FG_2)

    if show_footer:
        add_hairline(slide, 0.75, 6.92, 11.83, BORDER_DIVIDER, 0.6)
        tf_fl = add_textbox(slide, 0.75, 7.00, 7.5, 0.30)
        p_fl = tf_fl.paragraphs[0]
        set_run(p_fl.add_run(), "AppSentry, Kelompok 2 LA07", font=FONT_SANS, size=10.5, color=FG_2)

        tf_fr = add_textbox(slide, 9.50, 7.00, 3.08, 0.30)
        p_fr = tf_fr.paragraphs[0]
        p_fr.alignment = PP_ALIGN.RIGHT
        set_run(p_fr.add_run(), f"Slide {slide_num} dari {total_slides}", font=FONT_SANS, size=10.5, color=FG_2)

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
    head_size: float = 16.0,
    body_size: float = 14.5,
) -> None:
    """Render clean numbered rows separated by subtle horizontal hairlines."""
    for idx, (head, desc) in enumerate(items):
        y = top + idx * row_height
        tf_n = add_textbox(slide, left, y + 0.02, 0.40, 0.40)
        p_n = tf_n.paragraphs[0]
        set_run(p_n.add_run(), f"{idx + 1}", font=FONT_SANS, size=17.5, bold=True, color=num_color)

        tf_b = add_textbox(slide, left + 0.42, y, width - 0.42, row_height - 0.12)
        p_h = tf_b.paragraphs[0]
        p_h.space_after = Pt(3)
        set_run(p_h.add_run(), head, font=FONT_SANS, size=head_size, bold=True, color=title_color)

        p_d = tf_b.add_paragraph()
        p_d.line_spacing = 1.22
        set_run(p_d.add_run(), desc, font=FONT_SANS, size=body_size, color=body_color)

        if idx < len(items) - 1:
            add_hairline(slide, left, y + row_height - 0.10, width, divider_color, 0.6)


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
    benign_data = json.loads(BENIGN_PATH.read_text(encoding="utf-8")) if BENIGN_PATH.exists() else None
    study_data = json.loads(STUDY_PATH.read_text(encoding="utf-8")) if STUDY_PATH.exists() else None

    m_by_name = {item["model"]: item for item in eval_data["models"]}
    lgb = m_by_name["LightGBM (AppSentry 500K)"]
    lgb_cm = lgb["confusion_matrix"]
    ablation_map = {item["ablated_group"]: item for item in eval_data["ablation"]}

    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    total = 13

    # ------------------------------------------------------------------
    # Slide 1: Blueprint 1 - Open Horizon Cover
    # ------------------------------------------------------------------
    s1 = new_slide(prs, slide_num=1, total_slides=total, show_footer=False)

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

    tf_title = add_textbox(s1, 0.85, 2.20, 10.7, 1.95)
    p_t = tf_title.paragraphs[0]
    p_t.line_spacing = 1.12
    set_run(
        p_t.add_run(),
        "AppSentry: Pemindai risiko malware PE luring dengan penjelasan Bahasa Indonesia",
        font=FONT_DISPLAY,
        size=40,
        bold=True,
        color=FG_0,
    )

    tf_sub = add_textbox(s1, 0.85, 4.28, 9.2, 0.85)
    p_sub = tf_sub.paragraphs[0]
    p_sub.line_spacing = 1.28
    set_run(
        p_sub.add_run(),
        "Membantu UMKM Indonesia memeriksa berkas installer Windows secara lokal tanpa unggahan cloud atau istilah keamanan teknis.",
        font=FONT_SANS,
        size=18.5,
        color=FG_2,
    )

    add_hairline(s1, 0.85, 5.45, 11.63, BORDER_TRAY, 0.8)

    meta_cols = [
        ("Skema dan SDG", "PKM-KC Karsa Cipta\nSDG 9, Adopsi teknologi UMKM (AoL v)", 0.85, 3.3),
        (
            "Kelompok 2, Kelas LA07",
            "Timothy S. Darmawan (2902578396)\nNathan J. A. Kurniawan (2902558021)\nCornelius N. Bedu (2902594033)",
            4.35,
            4.8,
        ),
        ("Mata Kuliah", "Artificial Intelligence (COMP6065001)\nUniversitas Bina Nusantara, Slide 1 dari 13", 9.45, 3.03),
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
    # Slide 2: Latar Belakang (Blueprint 2)
    # ------------------------------------------------------------------
    s2 = new_slide(
        prs,
        "Latar belakang: risiko malware bagi UMKM Indonesia",
        "Usaha kecil memasang perangkat lunak pihak ketiga tanpa tim IT khusus atau pemindai yang menjaga privasi.",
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
                "Tanpa tim keamanan IT khusus",
                "UMKM memasang aplikasi kasir, akuntansi, dan pajak langsung dari situs pihak ketiga karena keterbatasan biaya keamanan (OECD, 2021).",
            ),
            (
                "Pemindai cloud berisiko membocorkan data",
                "Mengunggah installer internal ke layanan publik seperti VirusTotal berisiko membuka konfigurasi dan aset usaha ke server luar.",
            ),
            (
                "Peringatan antivirus sulit dipahami",
                "Keluaran pemindai konvensional dipenuhi istilah teknis berbahasa Inggris sehingga pengguna nonteknis tidak tahu langkah aman berikutnya.",
            ),
        ],
        body_size=14.0,
    )

    add_rounded_card(s2, 8.28, 1.72, 4.30, 2.52, fill=PLATE_SOLID, border=BORDER_TRAY, radius_in=0.17, shadow=True)
    tf_p2 = add_textbox(s2, 8.60, 2.00, 3.66, 2.00)
    p2_0 = tf_p2.paragraphs[0]
    p2_0.space_after = Pt(6)
    set_run(p2_0.add_run(), "330,5 juta", font=FONT_DISPLAY, size=34, bold=True, color=ACCENT)
    p2_1 = tf_p2.add_paragraph()
    p2_1.line_spacing = 1.25
    set_run(
        p2_1.add_run(),
        "Anomali trafik siber di Indonesia sepanjang 2024, termasuk 514.508 aktivitas ransomware dan 26,7 juta phishing (BSSN, 2025).",
        font=FONT_SANS,
        size=14.0,
        color=PLATE_MUTED,
    )

    add_rounded_card(s2, 8.28, 4.46, 4.30, 2.18, fill=BG_WELL, border=BORDER_TRAY, radius_in=0.13, shadow=False)
    tf_w2 = add_textbox(s2, 8.60, 4.72, 3.66, 1.72)
    pw2_0 = tf_w2.paragraphs[0]
    pw2_0.space_after = Pt(6)
    set_run(pw2_0.add_run(), "SDG 9 (Poin v)", font=FONT_DISPLAY, size=28, bold=True, color=FG_0)
    pw2_1 = tf_w2.add_paragraph()
    pw2_1.line_spacing = 1.25
    set_run(
        pw2_1.add_run(),
        "Mengatasi hambatan adopsi teknologi pada UMKM dengan pemindai pra-instalasi 100% luring dan gratis.",
        font=FONT_SANS,
        size=14.0,
        color=FG_1,
    )

    # ------------------------------------------------------------------
    # Slide 3: Rumusan Masalah dan Tujuan (Balanced 2-Column)
    # ------------------------------------------------------------------
    s3 = new_slide(
        prs,
        "Rumusan masalah dan tujuan proyek AppSentry",
        "Menjawab akurasi klasifikasi temporal, keunggulan LightGBM, dan keterpahaman laporan Bahasa Indonesia.",
        slide_num=3,
        total_slides=total,
    )
    add_rounded_card(s3, 0.75, 1.72, 5.75, 4.92, fill=BG_ELEVATED, radius_in=0.17)
    tf_rm_h = add_textbox(s3, 1.08, 1.98, 5.10, 0.40)
    set_run(tf_rm_h.paragraphs[0].add_run(), "Rumusan masalah", font=FONT_DISPLAY, size=21, bold=True, color=FG_0)
    add_numbered_rows(
        s3,
        1.08,
        2.50,
        5.10,
        1.32,
        [
            ("Akurasi klasifikasi statis", "Seberapa baik model machine learning membedakan berkas PE aman dan berbahaya dari 2.568 fitur statis?"),
            ("Keunggulan temporal split", "Apakah LightGBM mengungguli baseline aturan, Logistic Regression, dan Random Forest tanpa kebocoran data?"),
            ("Keterpahaman pengguna UMKM", "Apakah ringkasan TreeSHAP berbahasa Indonesia membantu pengguna nonteknis dibanding metrik teknis mentah?"),
        ],
        head_size=15.0,
        body_size=13.5,
    )

    add_rounded_card(s3, 6.83, 1.72, 5.75, 4.92, fill=PLATE_SOLID, border=BORDER_TRAY, radius_in=0.17)
    tf_tj_h = add_textbox(s3, 7.16, 1.98, 5.10, 0.40)
    set_run(tf_tj_h.paragraphs[0].add_run(), "Tujuan proyek", font=FONT_DISPLAY, size=21, bold=True, color=PLATE_INK)
    add_numbered_rows(
        s3,
        7.16,
        2.50,
        5.10,
        1.32,
        [
            ("Pipeline isolasi lokal", "Membangun ekstraktor thrember v3 dalam subprocess terpisah dengan batas 50 MB dan 25 detik."),
            ("Model LightGBM dari awal", "Melatih model pada 500.000 sampel EMBER2024 di bawah 15 MB dengan akurasi minimal 85%."),
            ("Aplikasi MVP dan laporan", "Menyediakan antarmuka Streamlit Bahasa Indonesia, Safe Demo Mode, ekspor HTML/PDF, dan dokumen AoL."),
        ],
        divider_color=PLATE_DIVIDER,
        num_color=ACCENT,
        title_color=PLATE_INK,
        body_color=PLATE_MUTED,
        head_size=15.0,
        body_size=13.5,
    )

    # ------------------------------------------------------------------
    # Slide 4: Solusi yang Ditawarkan (Blueprint 4)
    # ------------------------------------------------------------------
    s4 = new_slide(
        prs,
        "Solusi yang ditawarkan: pemindai PE luring dalam tiga tahap terisolasi",
        "Jalur tengah antara pemindai cloud yang berisiko bocor dan antivirus teknis yang sulit dipahami.",
        slide_num=4,
        total_slides=total,
    )
    add_rounded_card(s4, 0.75, 1.72, 11.83, 3.85, fill=BG_1, border=BORDER_TRAY, radius_in=0.25, shadow=False)

    stage_cards = [
        (
            "1",
            "Validasi dan isolasi",
            "Memeriksa ekstensi .exe atau .dll, header MZ/PE, dan batas 50 MB di dalam worker subprocess berdurasi maksimal 25 detik dengan soket jaringan diblokir.",
        ),
        (
            "2",
            "Ekstraksi 2.568 fitur statis",
            "Menghitung vektor fitur EMBER2024 thrember v3 di 12 grup semantik tanpa pernah mengeksekusi berkas, lalu langsung menghapus salinan sementara.",
        ),
        (
            "3",
            "Skor dan penjelasan lokal",
            "LightGBM memetakan probabilitas ke Risiko Rendah, Sedang, atau Tinggi, lalu TreeSHAP dan fakta parser PE dirangkum ke Bahasa Indonesia.",
        ),
    ]
    for i, (num, head, desc) in enumerate(stage_cards):
        cx = 0.97 + i * 3.84
        add_rounded_card(s4, cx, 1.94, 3.68, 3.41, fill=BG_ELEVATED, radius_in=0.17)
        tf_c = add_textbox(s4, cx + 0.28, 2.20, 3.12, 2.95)
        pc0 = tf_c.paragraphs[0]
        pc0.space_after = Pt(10)
        set_run(pc0.add_run(), f"Tahap {num}", font=FONT_SANS, size=13, bold=True, color=ACCENT)
        pc1 = tf_c.add_paragraph()
        pc1.space_after = Pt(10)
        set_run(pc1.add_run(), head, font=FONT_DISPLAY, size=20.5, bold=True, color=FG_0)
        pc2 = tf_c.add_paragraph()
        pc2.line_spacing = 1.28
        set_run(pc2.add_run(), desc, font=FONT_SANS, size=14.0, color=FG_1)

    add_rounded_card(s4, 0.75, 5.76, 11.83, 0.88, fill=BG_WELL, border=BORDER_TRAY, radius_in=0.13, shadow=False)
    guarantees = [
        ("Batas waktu worker", "Maksimal 25 detik"),
        ("Batas unggahan", "50 MB per berkas PE"),
        ("API LLM eksternal", "Nol (100% deterministik)"),
    ]
    for i, (g_k, g_v) in enumerate(guarantees):
        gx = 1.05 + i * 3.92
        tf_g = add_textbox(s4, gx, 5.93, 3.55, 0.56)
        pg0 = tf_g.paragraphs[0]
        set_run(pg0.add_run(), f"{g_k}: ", font=FONT_SANS, size=13.5, color=FG_2)
        set_run(pg0.add_run(), g_v, font=FONT_SANS, size=14, bold=True, color=FG_0)

    # ------------------------------------------------------------------
    # Slide 5: Keterbaruan (Novelty) Proyek (Blueprint 3 + Bottom Pillar Strip)
    # ------------------------------------------------------------------
    s5 = new_slide(
        prs,
        "Keterbaruan proyek dibanding pemindai keamanan yang ada",
        "Menggabungkan privasi lokal, model LightGBM EMBER2024 dari awal, dan penjelasan Bahasa Indonesia tanpa LLM.",
        slide_num=5,
        total_slides=total,
    )
    add_rounded_card(s5, 0.75, 1.72, 11.83, 3.42, fill=BG_ELEVATED, radius_in=0.17)

    rows_nov = [
        ["Pendekatan", "Privasi Luring", "Fokus Windows PE", "Penjelasan Bahasa Indonesia", "Tanpa API LLM"],
        ["VirusTotal (Cloud)", "Tidak (Unggah luar)", "Ya (.exe/.dll)", "Tidak (Skor vendor)", "Ya"],
        ["Antivirus Umum", "Ya (Lokal)", "Ya", "Terbatas (Istilah teknis)", "Ya"],
        ["MobSF", "Ya (Lokal)", "Tidak (Android/iOS)", "Tidak (Inggris)", "Ya"],
        ["Model Riset EMBER", "Variatif", "Ya", "Tidak (Probabilitas saja)", "Ya"],
        ["AppSentry (Kelompok 2)", "Ya (100% Luring)", "Ya (.exe dan .dll)", "Ya (TreeSHAP + Bukti PE)", "Ya (Deterministik)"],
    ]
    tbl_nov_shp = s5.shapes.add_table(len(rows_nov), 5, Inches(1.05), Inches(1.88), Inches(11.23), Inches(3.08))
    tbl_nov = tbl_nov_shp.table
    nov_w = [2.65, 2.05, 2.05, 2.55, 1.93]
    for j, w in enumerate(nov_w):
        tbl_nov.columns[j].width = Inches(w)

    for r_idx, row_vals in enumerate(rows_nov):
        is_hdr = r_idx == 0
        is_best = r_idx == len(rows_nov) - 1
        for c_idx, val in enumerate(row_vals):
            cell = tbl_nov.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = ACCENT_SOFT if is_best else BG_ELEVATED
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.10)
            cell.margin_top = Inches(0.05)
            cell.margin_bottom = Inches(0.05)

            if is_hdr:
                set_cell_borders_horizontal(cell, None, "C9D7D5", sz_emu=12700)
            elif is_best:
                set_cell_borders_horizontal(cell, "B6CED6", "185D78", sz_emu=12700)
            else:
                set_cell_borders_horizontal(cell, None, "D5E1DF", sz_emu=9525)

            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            color = ACCENT if (is_best and c_idx > 0) else (FG_0 if is_best else (FG_2 if is_hdr else FG_1))
            set_run(p.add_run(), val, font=FONT_SANS, size=13.0 if is_hdr else 13.5, bold=(is_hdr or is_best), color=color)

    add_rounded_card(s5, 0.75, 5.34, 11.83, 1.30, fill=PLATE_SOLID, border=BORDER_TRAY, radius_in=0.17, shadow=False)
    nov_pillars = [
        ("Tanpa API LLM", "Narasi TreeSHAP 12 grup dirangkai secara deterministik tanpa halusinasi atau internet."),
        ("Kalibrasi 3 tingkat", "Zona Risiko Sedang (0,45 sampai 0,50) mencegah salah blokir utilitas UMKM tanpa sertifikat."),
        ("Safe Demo Mode", "Menguji 3 vektor asli EMBER2024 di antarmuka tanpa menyimpan biner malware di repositori."),
    ]
    for i, (nh, nd) in enumerate(nov_pillars):
        nx = 1.05 + i * 3.88
        tf_np = add_textbox(s5, nx, 5.50, 3.55, 0.98)
        pnp0 = tf_np.paragraphs[0]
        pnp0.space_after = Pt(2)
        set_run(pnp0.add_run(), nh, font=FONT_SANS, size=13.5, bold=True, color=ACCENT)
        pnp1 = tf_np.add_paragraph()
        pnp1.line_spacing = 1.18
        set_run(pnp1.add_run(), nd, font=FONT_SANS, size=12.0, color=PLATE_MUTED)

    # ------------------------------------------------------------------
    # Slide 6: Metodologi dan Pelaksanaan (Blueprint 4 Variant)
    # ------------------------------------------------------------------
    s6 = new_slide(
        prs,
        "Metodologi: alur 7 tahap ICM dan partisi temporal EMBER2024",
        "Pemisahan data mengikuti urutan minggu kemunculan pertama agar tidak ada kebocoran data.",
        slide_num=6,
        total_slides=total,
    )
    add_rounded_card(s6, 0.75, 1.72, 11.83, 2.65, fill=BG_1, border=BORDER_TRAY, radius_in=0.25, shadow=False)

    splits = [
        (fmt_id_int(split_data["train_count"]), "Partisi latih (Train)", "Minggu 1 sampai 44 (45,45% malware)", False),
        (fmt_id_int(split_data["val_count"]), "Validasi dan kalibrasi", "Minggu 45 sampai 52 (45,37% malware)", False),
        (fmt_id_int(split_data["test_count"]), "Uji masa depan (Test)", "Minggu 53 sampai 64 (42,64% malware)", True),
    ]
    for i, (val, title_s, sub_s, is_plate) in enumerate(splits):
        sx = 0.97 + i * 3.84
        add_rounded_card(
            s6,
            sx,
            1.94,
            3.68,
            2.21,
            fill=PLATE_SOLID if is_plate else BG_ELEVATED,
            border=BORDER_TRAY if is_plate else BORDER_WHISPER,
            radius_in=0.17,
        )
        tf_sp = add_textbox(s6, sx + 0.28, 2.22, 3.12, 1.70)
        ps0 = tf_sp.paragraphs[0]
        ps0.space_after = Pt(6)
        set_run(ps0.add_run(), val, font=FONT_DISPLAY, size=32, bold=True, color=ACCENT)
        ps1 = tf_sp.add_paragraph()
        ps1.space_after = Pt(4)
        set_run(ps1.add_run(), title_s, font=FONT_SANS, size=15.5, bold=True, color=FG_0)
        ps2 = tf_sp.add_paragraph()
        set_run(ps2.add_run(), sub_s, font=FONT_SANS, size=13.5, color=FG_1 if is_plate else FG_2)

    add_rounded_card(s6, 0.75, 4.58, 11.83, 2.06, fill=BG_ELEVATED, radius_in=0.17)
    proofs = [
        ("0% duplikasi SHA-256", "Terverifikasi tidak ada irisan hash antara partisi latih, validasi, uji temporal, dan Challenge Set."),
        ("Pelatihan mandiri Colab", f"4 algoritma dibandingkan (Rule, LogReg, RF, LightGBM leaf-wise GBDT + TreeSHAP), dilatih dari awal di Colab (iterasi {meta_data['best_iteration']})."),
        ("Kalibrasi ambang validasi", f"Ambang < {fmt_id_num(meta_data['thresholds']['low_max'], 2)} (Rendah), {fmt_id_num(meta_data['thresholds']['low_max'], 2)} sampai < {fmt_id_num(meta_data['thresholds']['high_min'], 2)} (Sedang), dan >= {fmt_id_num(meta_data['thresholds']['high_min'], 2)} (Tinggi)."),
    ]
    for i, (p_head, p_desc) in enumerate(proofs):
        px = 1.05 + i * 3.88
        tf_pr = add_textbox(s6, px, 4.86, 3.55, 1.55)
        pp0 = tf_pr.paragraphs[0]
        pp0.space_after = Pt(8)
        set_run(pp0.add_run(), p_head, font=FONT_SANS, size=15.5, bold=True, color=FG_0)
        pp1 = tf_pr.add_paragraph()
        pp1.line_spacing = 1.25
        set_run(pp1.add_run(), p_desc, font=FONT_SANS, size=13.5, color=FG_1)

    # ------------------------------------------------------------------
    # Slide 7: Hasil Eksperimen - Perbandingan 5 Model (Blueprint 3)
    # ------------------------------------------------------------------
    s7 = new_slide(
        prs,
        "Hasil dan pembahasan: LightGBM 500K meraih akurasi 97,77%",
        "Algoritma histogram leaf-wise GBDT unggul pada 2.568 fitur PE jarang (150.000 uji temporal, 12,07 MB) dibanding linear dan RF.",
        slide_num=7,
        total_slides=total,
    )
    add_rounded_card(s7, 0.75, 1.72, 11.83, 4.92, fill=BG_ELEVATED, radius_in=0.17)

    model_order = [
        ("Rule Heuristic (Baseline)", "Rule Heuristic", False),
        ("Logistic Regression", "Logistic Regression", False),
        ("Random Forest (50K)", "Random Forest", False),
        ("LightGBM Stage A (50K)", "LightGBM (Stage A 50K)", False),
        ("LightGBM AppSentry (500K)", "LightGBM (AppSentry 500K)", True),
    ]
    rows_s7: list[list[str]] = [["Model", "Akurasi", "Precision", "Recall", "ROC-AUC", "FPR", "Ukuran"]]
    for lbl, key, _ in model_order:
        rm = m_by_name[key]
        rows_s7.append([
            lbl,
            fmt_id_num(rm["accuracy"] * 100, 2) + "%",
            fmt_id_num(rm["precision_malicious"] * 100, 2) + "%",
            fmt_id_num(rm["recall_malicious"] * 100, 2) + "%",
            fmt_id_num(rm["roc_auc"], 4),
            fmt_id_num(rm["fpr"] * 100, 2) + "%",
            fmt_id_num(rm["model_size_mb"], 2) + " MB",
        ])

    tbl_shape = s7.shapes.add_table(len(rows_s7), 7, Inches(1.05), Inches(1.98), Inches(11.23), Inches(4.40))
    tbl = tbl_shape.table
    col_w = [3.55, 1.28, 1.28, 1.24, 1.32, 1.22, 1.34]
    for j, w in enumerate(col_w):
        tbl.columns[j].width = Inches(w)

    for r_idx, row_vals in enumerate(rows_s7):
        is_hdr = r_idx == 0
        is_best = r_idx == len(rows_s7) - 1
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
                size=14 if is_hdr else 15.0,
                bold=(is_hdr or is_best),
                color=color,
            )

    # ------------------------------------------------------------------
    # Slide 8: Hasil Eksperimen - Kurva ROC & Confusion Matrix (Blueprint 5)
    # ------------------------------------------------------------------
    s8 = new_slide(
        prs,
        "Pemisahan kelas kuat dengan tingkat positif palsu 1,13%",
        "Diskriminasi ROC-AUC 0,9976 berpasangan dengan jumlah prediksi tepat pada 150.000 sampel uji.",
        slide_num=8,
        total_slides=total,
    )
    add_rounded_card(s8, 0.75, 1.72, 6.45, 4.92, fill=BG_ELEVATED, radius_in=0.17)
    s8.shapes.add_picture(
        tint_plot_background(PLOTS_DIR / "roc_curves.png"),
        Inches(0.95),
        Inches(1.88),
        width=Inches(6.05),
    )

    add_rounded_card(s8, 7.45, 1.72, 5.13, 4.92, fill=BG_ELEVATED, radius_in=0.17)
    tf_cm_h = add_textbox(s8, 7.75, 1.96, 4.55, 0.40)
    set_run(tf_cm_h.paragraphs[0].add_run(), "Confusion matrix LightGBM 500K", font=FONT_SANS, size=16.5, bold=True, color=FG_0)

    tf_pred = add_textbox(s8, 8.65, 2.40, 3.55, 0.30)
    p_pr = tf_pred.paragraphs[0]
    p_pr.alignment = PP_ALIGN.CENTER
    set_run(p_pr.add_run(), "Kelas prediksi", font=FONT_SANS, size=12.5, bold=True, color=FG_2)

    for idx, lbl in enumerate(("Aman", "Berbahaya")):
        tf_c_lbl = add_textbox(s8, 8.65 + idx * 1.82, 2.70, 1.72, 0.30)
        p_cl = tf_c_lbl.paragraphs[0]
        p_cl.alignment = PP_ALIGN.CENTER
        set_run(p_cl.add_run(), lbl, font=FONT_SANS, size=13, color=FG_1)

    for idx, lbl in enumerate(("Aktual\nAman", "Aktual\nBerbahaya")):
        tf_r_lbl = add_textbox(s8, 7.62, 3.25 + idx * 1.38, 0.96, 0.90, anchor=MSO_ANCHOR.MIDDLE)
        p_rl = tf_r_lbl.paragraphs[0]
        p_rl.alignment = PP_ALIGN.RIGHT
        set_run(p_rl.add_run(), lbl, font=FONT_SANS, size=12.0, color=FG_1)

    cm_cells = [
        (0, 0, fmt_id_int(lgb_cm["tn"]), "True Negative", PLATE_SOLID, FG_0, FG_1),
        (0, 1, fmt_id_int(lgb_cm["fp"]), "False Positive", BG_WELL, FG_0, FG_2),
        (1, 0, fmt_id_int(lgb_cm["fn"]), "False Negative", BG_WELL, FG_0, FG_2),
        (1, 1, fmt_id_int(lgb_cm["tp"]), "True Positive", ACCENT, ACCENT_INK, ACCENT_SOFT),
    ]
    for r_i, c_i, val_s, cap_s, bg_c, val_c, cap_c in cm_cells:
        bx = 8.65 + c_i * 1.82
        by = 3.06 + r_i * 1.38
        add_rounded_card(s8, bx, by, 1.72, 1.26, fill=bg_c, border=BORDER_TRAY if bg_c == PLATE_SOLID else None, radius_in=0.13, shadow=False)
        tf_cell = add_textbox(s8, bx + 0.10, by + 0.18, 1.52, 0.92, anchor=MSO_ANCHOR.MIDDLE)
        p_v = tf_cell.paragraphs[0]
        p_v.alignment = PP_ALIGN.CENTER
        p_v.space_after = Pt(2)
        set_run(p_v.add_run(), val_s, font=FONT_DISPLAY, size=24, bold=True, color=val_c)
        p_c = tf_cell.add_paragraph()
        p_c.alignment = PP_ALIGN.CENTER
        set_run(p_c.add_run(), cap_s, font=FONT_SANS, size=11.5, color=cap_c)

    tf_cm_f = add_textbox(s8, 7.75, 5.92, 4.55, 0.50)
    p_cf = tf_cm_f.paragraphs[0]
    p_cf.line_spacing = 1.2
    set_run(
        p_cf.add_run(),
        f"PR-AUC {fmt_id_num(lgb['pr_auc'], 4)}, FNR {fmt_id_num(lgb['fnr'] * 100, 2)}%, FPR {fmt_id_num(lgb['fpr'] * 100, 2)}% di 150.000 sampel.",
        font=FONT_SANS,
        size=12.5,
        color=FG_2,
    )

    # ------------------------------------------------------------------
    # Slide 9: Hasil Eksperimen - Uji Ablasi & TreeSHAP (Blueprint 5)
    # ------------------------------------------------------------------
    s9 = new_slide(
        prs,
        "Struktur section PE dan impor API Windows menentukan prediksi",
        "Uji ablasi zero-masking memastikan kelompok sinyal statis mana yang paling menjaga akurasi.",
        slide_num=9,
        total_slides=total,
    )
    add_rounded_card(s9, 0.75, 1.72, 7.10, 4.92, fill=BG_ELEVATED, radius_in=0.17)
    s9.shapes.add_picture(
        tint_plot_background(PLOTS_DIR / "shap_group_importance.png"),
        Inches(0.95),
        Inches(2.00),
        width=Inches(6.70),
    )

    add_rounded_card(s9, 8.10, 1.72, 4.48, 1.58, fill=PLATE_SOLID, border=BORDER_TRAY, radius_in=0.17)
    tf_p9 = add_textbox(s9, 8.38, 1.94, 3.92, 1.20)
    p9_0 = tf_p9.paragraphs[0]
    p9_0.space_after = Pt(5)
    set_run(p9_0.add_run(), "Penjelasan Bahasa Indonesia", font=FONT_DISPLAY, size=19.5, bold=True, color=PLATE_INK)
    p9_1 = tf_p9.add_paragraph()
    p9_1.line_spacing = 1.22
    set_run(
        p9_1.add_run(),
        "Tiga grup TreeSHAP terbesar digabung dengan bukti parser PE faktual menjadi narasi tindakan yang lugas.",
        font=FONT_SANS,
        size=13.0,
        color=PLATE_MUTED,
    )

    add_rounded_card(s9, 8.10, 3.50, 4.48, 3.14, fill=BG_ELEVATED, radius_in=0.17)
    tf_ab_h = add_textbox(s9, 8.38, 3.70, 3.92, 0.34)
    set_run(tf_ab_h.paragraphs[0].add_run(), "Penurunan akurasi saat grup dinihilkan", font=FONT_SANS, size=13.5, bold=True, color=FG_0)

    base_acc = lgb["accuracy"]
    ab_rows = [
        ("Struktur section PE", ablation_map["section"]["accuracy"]),
        ("Impor API Windows", ablation_map["imports"]["accuracy"]),
        ("Tanda tangan Authenticode", ablation_map["authenticode"]["accuracy"]),
        ("Peringatan parser PE", ablation_map["pefilewarnings"]["accuracy"]),
    ]
    for idx, (label_ab, acc_ab) in enumerate(ab_rows):
        ay = 4.14 + idx * 0.60
        drop_pct = (acc_ab - base_acc) * 100
        tf_al = add_textbox(s9, 8.38, ay, 2.85, 0.42)
        set_run(tf_al.paragraphs[0].add_run(), label_ab, font=FONT_SANS, size=13.5, color=FG_1)

        tf_ar = add_textbox(s9, 11.25, ay, 1.05, 0.42)
        p_ar = tf_ar.paragraphs[0]
        p_ar.alignment = PP_ALIGN.RIGHT
        set_run(p_ar.add_run(), f"{fmt_id_num(drop_pct, 2)}%", font=FONT_SANS, size=14.0, bold=True, color=ACCENT)

        if idx < len(ab_rows) - 1:
            add_hairline(s9, 8.38, ay + 0.48, 3.92, BORDER_DIVIDER, 0.6)

    # ------------------------------------------------------------------
    # Slide 10: Hasil Eksperimen - Challenge Set & Batas Statis (Blueprint 2 Reversed)
    # ------------------------------------------------------------------
    s10 = new_slide(
        prs,
        "Recall 44,21% pada sampel evasif menegaskan batas analisis statis",
        "AppSentry melaporkan keterbatasan secara terbuka dan memadukannya dengan isolasi proses.",
        slide_num=10,
        total_slides=total,
    )
    add_rounded_card(s10, 0.75, 1.72, 4.30, 4.92, fill=PLATE_SOLID, border=BORDER_TRAY, radius_in=0.17)
    tf_p10_top = add_textbox(s10, 1.08, 2.02, 3.64, 1.95)
    p10_0 = tf_p10_top.paragraphs[0]
    p10_0.space_after = Pt(6)
    set_run(p10_0.add_run(), f"{fmt_id_num(eval_data['challenge_set']['accuracy'] * 100, 2)}%", font=FONT_DISPLAY, size=40, bold=True, color=ACCENT)
    p10_1 = tf_p10_top.add_paragraph()
    p10_1.line_spacing = 1.25
    set_run(
        p10_1.add_run(),
        f"Recall pada {fmt_id_int(eval_data['challenge_set']['samples'])} biner Challenge Set yang dikemas dan disamarkan agresif.",
        font=FONT_SANS,
        size=14.0,
        color=PLATE_MUTED,
    )

    add_hairline(s10, 1.08, 4.22, 3.64, PLATE_DIVIDER, 0.8)

    tf_p10_bot = add_textbox(s10, 1.08, 4.46, 3.64, 1.85)
    p10_2 = tf_p10_bot.paragraphs[0]
    p10_2.space_after = Pt(6)
    set_run(
        p10_2.add_run(),
        f"{fmt_id_num(meta_data['thresholds']['low_max'], 2)} sampai {fmt_id_num(meta_data['thresholds']['high_min'], 2)}",
        font=FONT_DISPLAY,
        size=28,
        bold=True,
        color=PLATE_INK,
    )
    p10_3 = tf_p10_bot.add_paragraph()
    p10_3.line_spacing = 1.25
    set_run(
        p10_3.add_run(),
        "Zona Risiko Sedang mendorong pengguna memeriksa penerbit resmi sebelum memasang aplikasi.",
        font=FONT_SANS,
        size=14.0,
        color=PLATE_MUTED,
    )

    add_rounded_card(s10, 5.33, 1.72, 7.25, 4.92, fill=BG_ELEVATED, radius_in=0.17)
    add_numbered_rows(
        s10,
        5.68,
        1.96,
        6.55,
        1.14,
        [
            (
                "Penyebab penurunan pada Challenge Set",
                "Packer agresif dan enkripsi menyembunyikan payload berbahaya sampai program dieksekusi.",
            ),
            (
                "Peringatan entropi tinggi berbahasa Indonesia",
                "Entropi section yang tinggi memicu peringatan verifikasi manual alih-alih kepastian palsu.",
            ),
            (
                "Pengaman perangkat lokal UMKM",
                "Batas waktu subprocess 25 detik dan unggahan 50 MB melindungi komputer pengguna.",
            ),
            (
                "Pelengkap antivirus waktu-nyata",
                "Dirancang sebagai penyaring pra-instalasi bersama Windows Defender, bukan penggantinya.",
            ),
        ],
        head_size=15.0,
        body_size=13.5,
    )

    # ------------------------------------------------------------------
    # Slide 11: Implementasi Purwarupa & Validasi Lapangan
    # ------------------------------------------------------------------
    has_study = bool(study_data and study_data.get("n_participants", 0) > 0)
    s11 = new_slide(
        prs,
        "Purwarupa luring terverifikasi dan kesiapan validasi lapangan",
        (
            (
                f"18/18 uji otomatis, {study_data['n_participants']} responden kuesioner, 5 penguji langsung, dan {benign_data['valid_scanned']} utilitas Windows bersih selesai."
                if benign_data and benign_data.get("valid_scanned", 0) > 0
                else f"18/18 uji otomatis, {study_data['n_participants']} responden kuesioner, dan 5 penguji langsung purwarupa selesai. Uji biner bersih siap dijalankan."
            )
            if has_study
            else "Seluruh modul lolos uji otomatis, sedangkan pengumpulan data lapangan disiapkan tanpa angka buatan."
        ),
        slide_num=11,
        total_slides=total,
    )
    add_rounded_card(s11, 0.75, 1.72, 11.83, 2.08, fill=BG_1, border=BORDER_TRAY, radius_in=0.25, shadow=False)

    proto_cards = [
        ("Pemindaian PE lokal", "Unggah berkas .exe atau .dll untuk skor LightGBM sub-detik, TreeSHAP, dan ekspor HTML/PDF."),
        ("Safe Demo Mode", "Tiga vektor uji asli EMBER2024 (Rendah, Sedang, Tinggi) berjalan aman tanpa biner malware."),
        ("18/18 uji otomatis", "Kontrol isolasi subprocess, validator MZ/PE, dan 49/49 tautan repositori terverifikasi."),
    ]
    for i, (head, desc) in enumerate(proto_cards):
        px = 0.97 + i * 3.84
        add_rounded_card(s11, px, 1.92, 3.68, 1.68, fill=BG_ELEVATED, radius_in=0.17)
        tf_pc = add_textbox(s11, px + 0.24, 2.10, 3.20, 1.35)
        ppc0 = tf_pc.paragraphs[0]
        ppc0.space_after = Pt(6)
        set_run(ppc0.add_run(), head, font=FONT_DISPLAY, size=17.5, bold=True, color=FG_0)
        ppc1 = tf_pc.add_paragraph()
        ppc1.line_spacing = 1.22
        set_run(ppc1.add_run(), desc, font=FONT_SANS, size=13.0, color=FG_1)

    if benign_data and benign_data.get("valid_scanned", 0) > 0:
        benign_status = "Data terkumpul"
        benign_pill_bg, benign_pill_fg = ACCENT_SOFT, ACCENT
        b_med = int(benign_data.get("medium_flags", 0))
        b_fp_txt = (
            f"{fmt_id_num((benign_data.get('false_positive_rate') or 0.0) * 100, 2)}% ({benign_data.get('false_positives_high', 0)} Tinggi, {b_med} Sedang)"
            if b_med > 0
            else f"{fmt_id_num((benign_data.get('false_positive_rate') or 0.0) * 100, 2)}% ({benign_data.get('false_positives_high', 0)} positif palsu)"
        )
        benign_rows = [
            ("Jumlah sampel", f"{benign_data['valid_scanned']} utilitas Windows bersih", "id-ID"),
            ("FPR lokal terukur", b_fp_txt, "id-ID"),
            ("Rata-rata latensi", f"{fmt_id_num(benign_data.get('avg_total_ms') or 0.0, 1)} ms per berkas", "id-ID"),
        ]
    else:
        benign_status = "Belum ada data"
        benign_pill_bg, benign_pill_fg = WARN_BG, WARN_FG
        benign_rows = [
            ("Target sampel", "20 sampai 30 utilitas Windows bersih UMKM", "id-ID"),
            ("Skrip pengujian", "_tools/run_benign_pe_test.py", "zxx"),
            ("Metrik diukur", "False Positive Rate lokal dan latensi milidetik", "id-ID"),
        ]

    if has_study:
        n_st = int(study_data["n_participants"])
        roles_st = study_data.get("roles", {})
        sa_pct = fmt_id_num(study_data.get("sample_accuracy", {}).get("overall", {}).get("pct", 0.0), 1)
        pref_pct_s = fmt_id_num(study_data["appsentry_preference_pct"], 1)
        u_r = fmt_id_num(study_data["understandability_raw_mean"], 2)
        u_a = fmt_id_num(study_data["understandability_appsentry_mean"], 2)
        u_d = fmt_id_num(study_data["understandability_delta"], 2)
        a_r = fmt_id_num(study_data["actionability_raw_mean"], 2)
        a_a = fmt_id_num(study_data["actionability_appsentry_mean"], 2)
        a_d = fmt_id_num(study_data["actionability_delta"], 2)
        study_status = f"{n_st} responden"
        study_pill_bg, study_pill_fg = ACCENT_SOFT, ACCENT
        study_rows = [
            (
                "Profil (100% setuju)",
                f"{n_st} dewasa: {roles_st.get('Mahasiswa Non-IT', 0)} mhs non-IT, {roles_st.get('Karyawan Umum', 0)} karyawan, {roles_st.get('Pemilik UMKM', 0)} UMKM, {roles_st.get('Lainnya', 0)} lainnya",
                "id-ID",
            ),
            (
                "Keterpahaman & tindakan",
                f"Paham {u_r} ke {u_a} (+{u_d}) | Aksi {a_r} ke {a_a} (+{a_d})",
                "id-ID",
            ),
            (
                "Akurasi & preferensi",
                f"{sa_pct}% tepat (100% Risiko Tinggi) | {pref_pct_s}% pilih AppSentry",
                "id-ID",
            ),
        ]
    else:
        study_status = "Menunggu data nyata"
        study_pill_bg, study_pill_fg = WARN_BG, WARN_FG
        study_rows = [
            ("Target responden", "10 sampai 15 responden dewasa nonteknis", "id-ID"),
            ("Perangkat studi", "docs/study_samples/ + analyze_user_study.py", "zxx"),
            ("Metrik diukur", "Keterpahaman dan kejelasan langkah tindak lanjut", "id-ID"),
        ]

    field_cards = [
        ("Audit biner Windows bersih", benign_status, benign_pill_bg, benign_pill_fg, benign_rows),
        ("Studi pemahaman pengguna", study_status, study_pill_bg, study_pill_fg, study_rows),
    ]
    for i, (f_title, f_pill, p_bg, p_fg, rows) in enumerate(field_cards):
        fx = 0.75 + i * 6.08
        add_rounded_card(s11, fx, 3.98, 5.75, 2.66, fill=BG_ELEVATED, radius_in=0.17)
        pill = add_rounded_card(s11, fx + 0.30, 4.18, 2.05, 0.34, fill=p_bg, border=None, radius_in=0.17, shadow=False)
        tf_pl = pill.text_frame
        tf_pl.vertical_anchor = MSO_ANCHOR.MIDDLE
        p_pl = tf_pl.paragraphs[0]
        p_pl.alignment = PP_ALIGN.CENTER
        set_run(p_pl.add_run(), f_pill, font=FONT_SANS, size=11.5, bold=True, color=p_fg)

        tf_fh = add_textbox(s11, fx + 2.50, 4.18, 3.00, 0.38, anchor=MSO_ANCHOR.MIDDLE)
        p_fh = tf_fh.paragraphs[0]
        set_run(p_fh.add_run(), f_title, font=FONT_SANS, size=14.0, bold=True, color=FG_0)

        for r_idx, row_item in enumerate(rows):
            ry = 4.66 + r_idx * 0.64
            k_txt, v_txt, v_lang = row_item[0], row_item[1], row_item[2]
            tf_rk = add_textbox(s11, fx + 0.30, ry, 5.15, 0.24)
            set_run(tf_rk.paragraphs[0].add_run(), k_txt, font=FONT_SANS, size=11.5, color=FG_2)
            tf_rv = add_textbox(s11, fx + 0.30, ry + 0.23, 5.15, 0.30)
            set_run(tf_rv.paragraphs[0].add_run(), v_txt, font=FONT_SANS, size=13.0, bold=True, color=FG_0, lang=v_lang)
            if r_idx < len(rows) - 1:
                add_hairline(s11, fx + 0.30, ry + 0.56, 5.15, BORDER_DIVIDER, 0.5)

    # ------------------------------------------------------------------
    # Slide 12: Testimoni Uji Coba Langsung Purwarupa (5 Penguji)
    # ------------------------------------------------------------------
    s12 = new_slide(
        prs,
        "Testimoni uji coba langsung purwarupa dari 5 penguji",
        "Difasilitasi Nathan secara terpisah dari kuesioner daring untuk menilai instalasi dan pemakaian nyata.",
        slide_num=12,
        total_slides=total,
    )
    add_rounded_card(s12, 0.75, 1.72, 11.83, 3.08, fill=BG_1, border=BORDER_TRAY, radius_in=0.25, shadow=False)

    testers_row1 = [
        (
            "Michael",
            "Setup, batas 50 MB",
            "\"Setup Git/Python agak susah bagi pengguna non-komputer, ukuran unggah kurang besar, selain itu bagus.\"",
        ),
        (
            "Hugo",
            "Alur harian manual",
            "\"Pemakaian harian agak repot karena harus membuka aplikasi manual, namun berpotensi berguna bagi developer.\"",
        ),
        (
            "Devon",
            "Setup, manfaat nyata",
            "\"Setup rumit bagi yang tidak paham komputer, berguna bagi pengguna yang sering mengunduh dari Google.\"",
        ),
    ]
    for i, (t_name, t_tag, t_quote) in enumerate(testers_row1):
        tx = 0.97 + i * 3.84
        tw, th, ty = 3.68, 1.32, 1.89
        add_rounded_card(s12, tx, ty, tw, th, fill=BG_ELEVATED, radius_in=0.17)
        tf_tn = add_textbox(s12, tx + 0.22, ty + 0.14, 1.36, 0.30, anchor=MSO_ANCHOR.MIDDLE)
        set_run(tf_tn.paragraphs[0].add_run(), t_name, font=FONT_DISPLAY, size=15.5, bold=True, color=FG_0)
        pill_w = 1.88
        tp = add_rounded_card(s12, tx + tw - pill_w - 0.20, ty + 0.14, pill_w, 0.28, fill=ACCENT_SOFT, border=None, radius_in=0.14, shadow=False)
        tf_tp = tp.text_frame
        tf_tp.vertical_anchor = MSO_ANCHOR.MIDDLE
        ptp = tf_tp.paragraphs[0]
        ptp.alignment = PP_ALIGN.CENTER
        set_run(ptp.add_run(), t_tag, font=FONT_SANS, size=9.5, bold=True, color=ACCENT)
        tf_tq = add_textbox(s12, tx + 0.22, ty + 0.48, tw - 0.44, 0.80)
        ptq = tf_tq.paragraphs[0]
        ptq.line_spacing = 1.18
        set_run(ptq.add_run(), t_quote, font=FONT_SANS, size=11.8, color=FG_1)

    testers_row2 = [
        (
            "Joel",
            "Batas 50 MB, manfaat nyata",
            "\"Menarik untuk mengecek unduhan dari situs meragukan, namun batas ukuran file terlalu kecil untuk gim besar.\"",
        ),
        (
            "Anto",
            "Laporan jelas, batas 50 MB",
            "\"Laporan pemindaian cukup jelas dan mudah dibaca, batas unggah terasa kecil, berguna untuk keseharian.\"",
        ),
    ]
    for i, (t_name, t_tag, t_quote) in enumerate(testers_row2):
        tx = 0.97 + i * 5.76
        tw, th, ty = 5.60, 1.24, 3.37
        add_rounded_card(s12, tx, ty, tw, th, fill=BG_ELEVATED, radius_in=0.17)
        tf_tn = add_textbox(s12, tx + 0.22, ty + 0.14, 2.50, 0.30, anchor=MSO_ANCHOR.MIDDLE)
        set_run(tf_tn.paragraphs[0].add_run(), t_name, font=FONT_DISPLAY, size=15.5, bold=True, color=FG_0)
        pill_w = 2.25
        tp = add_rounded_card(s12, tx + tw - pill_w - 0.20, ty + 0.14, pill_w, 0.28, fill=ACCENT_SOFT, border=None, radius_in=0.14, shadow=False)
        tf_tp = tp.text_frame
        tf_tp.vertical_anchor = MSO_ANCHOR.MIDDLE
        ptp = tf_tp.paragraphs[0]
        ptp.alignment = PP_ALIGN.CENTER
        set_run(ptp.add_run(), t_tag, font=FONT_SANS, size=9.5, bold=True, color=ACCENT)
        tf_tq = add_textbox(s12, tx + 0.22, ty + 0.48, tw - 0.44, 0.80)
        ptq = tf_tq.paragraphs[0]
        ptq.line_spacing = 1.18
        set_run(ptq.add_run(), t_quote, font=FONT_SANS, size=12.5, color=FG_1)

    add_rounded_card(s12, 0.75, 4.98, 5.75, 1.66, fill=PLATE_SOLID, border=BORDER_TRAY, radius_in=0.17)
    tf_syn_lbl = add_textbox(s12, 1.02, 5.14, 5.20, 0.28)
    set_run(tf_syn_lbl.paragraphs[0].add_run(), "Sintesis temuan (n = 5 penguji langsung)", font=FONT_SANS, size=11.5, bold=True, color=ACCENT)
    tf_syn_b = add_textbox(s12, 1.02, 5.44, 5.20, 1.02)
    ps0 = tf_syn_b.paragraphs[0]
    ps0.space_after = Pt(6)
    ps0.line_spacing = 1.18
    set_run(ps0.add_run(), "5/5 penguji menilai purwarupa berguna dan Anto menyebut laporan jelas dibaca.", font=FONT_SANS, size=12.2, bold=True, color=FG_0)
    ps1 = tf_syn_b.add_paragraph()
    ps1.line_spacing = 1.18
    set_run(ps1.add_run(), "3/5 catat batas 50 MB, 2/5 catat setup Git/Python, dan 1/5 catat alur buka manual.", font=FONT_SANS, size=12.2, color=FG_1)

    add_rounded_card(s12, 6.83, 4.98, 5.75, 1.66, fill=BG_ELEVATED, radius_in=0.17)
    tf_rm_lbl = add_textbox(s12, 7.10, 5.14, 5.20, 0.28)
    set_run(tf_rm_lbl.paragraphs[0].add_run(), "Tindak lanjut pengembangan (BAB 5.2)", font=FONT_SANS, size=11.5, bold=True, color=ACCENT)
    tf_rm_b = add_textbox(s12, 7.10, 5.44, 5.20, 1.02)
    pr0 = tf_rm_b.paragraphs[0]
    pr0.space_after = Pt(6)
    pr0.line_spacing = 1.18
    set_run(pr0.add_run(), "1. Installer Windows satu klik tanpa instalasi Git atau Python manual.", font=FONT_SANS, size=12.2, color=FG_1)
    pr1 = tf_rm_b.add_paragraph()
    pr1.line_spacing = 1.18
    set_run(pr1.add_run(), "2. Pemindaian path lokal melewati batas 50 MB dan pintasan klik kanan.", font=FONT_SANS, size=12.2, color=FG_1)

    # ------------------------------------------------------------------
    # Slide 13: Kesimpulan dan Kontribusi Kelompok 2 (Blueprint 6)
    # ------------------------------------------------------------------
    s13 = new_slide(
        prs,
        "Kesimpulan dan pembagian kontribusi Kelompok 2",
        (
            f"Purwarupa PKM-KC luring selesai dibangun, teruji otomatis, dan divalidasi {study_data['n_participants']} responden nonteknis."
            if has_study
            else "Purwarupa PKM-KC luring selesai dibangun, teruji otomatis, dan siap untuk tahap validasi lapangan."
        ),
        slide_num=13,
        total_slides=total,
    )
    add_rounded_card(s13, 0.75, 1.72, 5.85, 4.92, fill=PLATE_SOLID, border=BORDER_TRAY, radius_in=0.17)
    tf_c12 = add_textbox(s13, 1.12, 2.04, 5.10, 1.40)
    p12_0 = tf_c12.paragraphs[0]
    p12_0.line_spacing = 1.18
    set_run(
        p12_0.add_run(),
        "Deteksi risiko malware berakurasi tinggi tanpa mengorbankan privasi UMKM.",
        font=FONT_DISPLAY,
        size=23.5,
        bold=True,
        color=PLATE_INK,
    )
    outcomes = [
        "LightGBM 500K meraih akurasi 97,77%, ROC-AUC 0,9976, dan FPR 1,13% pada uji masa depan.",
        "Isolasi subprocess 25 detik dan TreeSHAP menghasilkan panduan Bahasa Indonesia luring.",
        (
            f"Studi {study_data['n_participants']} responden ({fmt_id_num(study_data.get('sample_accuracy', {}).get('overall', {}).get('pct', 0.0), 1)}% tepat, {fmt_id_num(study_data['appsentry_preference_pct'], 1)}% pilih AppSentry) & uji {benign_data['valid_scanned']} PE bersih (FPR {fmt_id_num((benign_data.get('false_positive_rate') or 0.0) * 100, 2)}%)."
            if has_study and benign_data and benign_data.get("valid_scanned", 0) > 0
            else (
                f"Studi {study_data['n_participants']} responden: {fmt_id_num(study_data.get('sample_accuracy', {}).get('overall', {}).get('pct', 0.0), 1)}% tepat dan {fmt_id_num(study_data['appsentry_preference_pct'], 1)}% pilih AppSentry, sisa uji biner bersih."
                if has_study
                else "Langkah berikutnya: lengkapi 20 sampai 30 uji biner bersih UMKM dan 10 sampai 15 respons studi pengguna."
            )
        ),
    ]
    for idx, line in enumerate(outcomes):
        oy = 3.74 + idx * 0.92
        add_hairline(s13, 1.12, oy - 0.14, 5.10, PLATE_DIVIDER, 0.6)
        tf_o = add_textbox(s13, 1.12, oy, 5.10, 0.72)
        po = tf_o.paragraphs[0]
        po.line_spacing = 1.22
        set_run(po.add_run(), line, font=FONT_SANS, size=14.0, color=PLATE_MUTED)

    add_rounded_card(s13, 6.88, 1.72, 5.70, 4.92, fill=BG_ELEVATED, radius_in=0.17)
    team = [
        ("Timothy S. Darmawan (50%)", "Arsitektur sistem, notebook Colab LightGBM dan TreeSHAP, isolasi PE, MVP Streamlit, laporan akhir, dan dek"),
        ("Nathan J. A. Kurniawan (25%)", "Perbaikan Windows (PR #1), perumusan SDG 9, tinjauan metrik/ablasi, review 5 penguji & uji PE Stage 06, serta tanya jawab"),
        (
            "Cornelius N. Bedu (25%)",
            (
                f"Tinjauan UX UMKM, studi pemahaman {study_data['n_participants']} responden, rekaman demo 60 sampai 90 detik, dan penyampaian"
                if has_study
                else "Tinjauan UX UMKM, studi pemahaman 10 sampai 15 responden, rekaman demo 60 sampai 90 detik, dan penyampaian"
            ),
        ),
    ]
    add_numbered_rows(s13, 7.22, 2.04, 5.02, 1.50, team, head_size=15.5, body_size=13.5)

    # ------------------------------------------------------------------
    # Speaker notes (Bahasa Indonesia, Timmy's spoken voice)
    # ------------------------------------------------------------------
    slide_notes: list[tuple[Any, str]] = [
        (
            s1,
            "AppSentry adalah pemindai risiko malware offline untuk aplikasi Windows yang menjelaskan hasilnya dalam Bahasa Indonesia sederhana. Anggap saja alat ini seperti mesin X-ray sekaligus penerjemah di pintu depan sebelum pemilik UMKM mengklik file installer pihak ketiga, jadi tidak ada file yang diunggah ke internet.\n\n"
            "Proyek ini kami bangun dalam skema PKM-KC untuk mendukung SDG 9 poin v soal hambatan adopsi teknologi pada UMKM, dikerjakan oleh Kelompok 2 kelas LA07 beranggotakan saya Timothy, Nathan, dan Cornelius. Setelah ini saya mulai dari masalah nyata yang dihadapi usaha kecil di lapangan.",
        ),
        (
            s2,
            "UMKM di Indonesia makin bergantung pada aplikasi kasir, akuntansi, PDF, dan pajak, tapi hampir semuanya jalan tanpa tim IT keamanan khusus. Menurut laporan OECD 2021, keterbatasan biaya dan tenaga teknis bikin adopsi digital jadi rawan, sementara data BSSN 2025 mencatat 330,5 juta anomali trafik siber sepanjang 2024 termasuk 514.508 aktivitas ransomware dan 26,7 juta phishing.\n\n"
            "Masalahnya makin rumit karena dua opsi yang ada sama-sama kurang cocok. Mengunggah installer internal ke layanan cloud seperti VirusTotal berisiko membocorkan konfigurasi atau data usaha ke server luar, sedangkan peringatan antivirus biasa dipenuhi istilah teknis berbahasa Inggris yang membingungkan pengguna awam. Kekhawatiran ini masuk akal, sehingga kita butuh cara yang tetap aman di lokal sekaligus gampang dibaca.",
        ),
        (
            s3,
            "Ada tiga pertanyaan utama yang ingin dijawab oleh proyek ini. Pertama, seberapa akurat machine learning membedakan file Windows aman dan berbahaya dari 2.568 fitur statis. Kedua, apakah LightGBM memang mengungguli baseline aturan, Logistic Regression, dan Random Forest saat diuji memakai pembagian waktu tanpa kebocoran data. Ketiga, apakah penjelasan TreeSHAP berbahasa Indonesia membantu orang awam mengambil keputusan lebih tepat dibanding angka teknis mentah.\n\n"
            "Dari sana kita turunkan tiga target luaran konkret yang bisa langsung diaudit. Pertama, pipeline ekstraksi terisolasi berbatas 50 MB dan 25 detik. Kedua, model LightGBM yang dilatih dari awal pada 500.000 sampel EMBER2024 dengan ukuran di bawah 15 MB dan akurasi minimal 85 persen. Ketiga, aplikasi Streamlit lengkap dengan Safe Demo Mode, ekspor laporan HTML atau PDF, serta seluruh dokumen AoL.",
        ),
        (
            s4,
            "Biar gampang dibayangkan, file Windows seperti .exe atau .dll itu disebut Portable Executable atau PE, semacam cetak biru rumah yang punya header metadata, ruangan section berisi kode, daftar imports atau alat sistem Windows yang dipanggil, teks strings, dan tanda tangan digital Authenticode. AppSentry memakai analisis statis, artinya kita cukup membaca cetak birunya tanpa pernah menjalankan programnya sama sekali, beda dengan analisis dinamis yang harus mengeksekusi file di sandbox.\n\n"
            "Alurnya jalan dalam tiga tahap terisolasi. File masuk lalu divalidasi ekstensi, header MZ/PE, dan ukuran maksimal 50 MB di dalam worker subprocess terpisah dengan waktu maksimal 25 detik dan soket jaringan diblokir, lalu thrember v3 menghitung 2.568 fitur statis sambil menghapus file sementara begitu selesai, kemudian LightGBM mengeluarkan skor risiko dan TreeSHAP menerjemahkannya ke Bahasa Indonesia tanpa memanggil API LLM eksternal.\n\n"
            "Kalau dosen bertanya bedanya dengan Windows Defender atau McAfee, jawabannya simpel. Antivirus biasa adalah satpam di dalam ruangan yang memantau program saat sudah berjalan dan sering mengirim sampel ke cloud, sementara AppSentry adalah mesin X-ray sekaligus penerjemah di pintu depan sebelum installer diklik, sehingga keduanya saling melengkapi.",
        ),
        (
            s5,
            "Tabel ini menunjukkan posisi AppSentry dibanding pendekatan yang sudah umum dipakai. VirusTotal akurat tapi butuh unggah cloud, antivirus konvensional jalan di lokal tapi peringatannya terlalu teknis, MobSF fokus ke aplikasi seluler Android dan iOS bukan Windows PE, sedangkan model riset EMBER cuma mengeluarkan angka probabilitas tanpa penjelasan.\n\n"
            "Kita ambil jalur tengah lewat tiga hal baru yang praktis buat UMKM. Pertama, penjelasan TreeSHAP dirangkai secara deterministik ke Bahasa Indonesia tanpa API LLM sehingga gratis, jalan luring, dan bebas halusinasi. Kedua, kalibrasi tiga tingkat memberi zona tengah Risiko Sedang di 0,45 sampai kurang dari 0,50 supaya aplikasi kasir lokal sah tanpa sertifikat digital mahal tidak langsung diblokir. Ketiga, Safe Demo Mode memakai tiga vektor angka asli EMBER2024 sehingga kita bisa demo aman tanpa menyimpan malware aktif di repositori.",
        ),
        (
            s6,
            "Dataset yang kita pakai adalah EMBER2024 dari riset KDD 2025 dengan ekstraktor resmi thrember v3 yang mengubah tiap file PE menjadi 2.568 angka dalam 12 kelompok fitur, seperti imports, histogram, byteentropy, section, strings, sampai authenticode. Pemisahan datanya sengaja memakai temporal split berdasarkan minggu kemunculan pertama, yaitu 500.000 data latih di Minggu 1 sampai 44, 100.000 data validasi di Minggu 45 sampai 52, dan 150.000 data uji masa depan di Minggu 53 sampai 64, dengan nol persen duplikasi hash SHA-256.\n\n"
            "Kenapa pembagian waktu ini penting? Kalau data diacak begitu saja, salinan keluarga malware yang mirip bisa bocor ke data latih dan data uji sehingga akurasinya kelihatan tinggi secara semu. Temporal split itu seperti belajar pakai soal 2024 lalu diuji pakai soal baru 2025. Di sini kita membandingkan empat algoritma yang semuanya dilatih dari awal di Colab tanpa unduh bobot siap pakai, yaitu Rule Heuristic, Logistic Regression, Random Forest, dan LightGBM leaf-wise GBDT plus TreeSHAP yang berhenti otomatis di iterasi 875.",
        ),
        (
            s7,
            "Di 150.000 data uji masa depan, selisih antar algoritma kelihatan jelas. Rule Heuristic cuma dapat akurasi 58,68 persen dengan false positive rate 68,24 persen, artinya terlalu sering salah menuduh aplikasi aman sebagai berbahaya. Logistic Regression terlalu kaku dengan recall 64,98 persen sehingga banyak malware lolos, sedangkan Random Forest memang kuat di 95,82 persen tapi ukurannya berat mencapai 22,58 MB.\n\n"
            "LightGBM menang karena cara kerjanya memang pas untuk 2.568 fitur tabular yang jarang. Model ini membangun pohon keputusan secara bertahap supaya tiap pohon baru menutup kesalahan pohon sebelumnya, memakai histogram dan pertumbuhan leaf-wise sehingga tetap akurat tapi ramping. Hasil akhirnya pada skala 500.000 sampel mencapai akurasi 97,77 persen jauh di atas batas minimal 85 persen, precision 98,45 persen, recall 96,29 persen, ROC-AUC 0,9976, FPR cuma 1,13 persen, ukuran file hanya 12,07 MB, dan waktu inferensi 0,039 milidetik per berkas.",
        ),
        (
            s8,
            "Grafik kiri adalah kurva ROC yang mengukur seberapa rapi model memisahkan file aman dan berbahaya di berbagai ambang batas. Kurva LightGBM 500K menempel tajam di pojok kiri atas dengan nilai ROC-AUC 0,9976 dan PR-AUC 0,9971, artinya pemisahan kedua kelas sangat tegas.\n\n"
            "Supaya angkanya lebih kebayang, lihat empat kotak confusion matrix di sebelah kanan dari total 150.000 berkas uji. Ada 85.067 berkas aman yang ditebak benar dan 61.593 malware yang berhasil tertangkap. Kesalahan salah tuduh atau false positive cuma 968 berkas atau 1,13 persen, sementara yang lolos atau false negative ada 2.372 berkas atau 3,71 persen. Angka false negative itulah alasan kita selalu menegaskan AppSentry sebagai penyaring awal, bukan satu-satunya benteng keamanan.",
        ),
        (
            s9,
            "Untuk tahu sinyal mana yang paling berpengaruh, kita melakukan dua pengecekan yaitu grafik TreeSHAP global di kiri dan uji ablasi zero-masking di kanan. Di uji ablasi, tiap kelompok fitur dimatikan menjadi nol satu per satu lalu kita lihat seberapa besar akurasi turun. Ketika struktur section PE dimatikan, akurasi turun paling tajam sebesar minus 2,05 persen, diikuti imports API Windows minus 1,53 persen, tanda tangan authenticode minus 0,53 persen, dan peringatan parser PE minus 0,23 persen.\n\n"
            "Di sisi pengguna, TreeSHAP lewat fungsi bawaan LightGBM pred_contrib=True menghitung kontribusi matematis tiap fitur terhadap skor risiko, lalu kita jumlahkan ke dalam 12 kelompok fitur. Tiga kelompok pendorong terbesar digabung dengan fakta asli dari parser PE seperti tidak adanya tanda tangan digital atau entropi section yang tinggi, lalu diterjemahkan secara deterministik ke Bahasa Indonesia agar pengguna tahu alasan skor tersebut.",
        ),
        (
            s10,
            "Bagian ini sengaja kita tampilkan secara jujur sebagai batas ilmiah dari analisis statis. Saat diuji pada 6.315 sampel Challenge Set yang sengaja dibungkus packer agresif atau dienkripsi, recall model turun ke 44,21 persen. Penurunan ini masuk akal karena kode berbahaya baru terbuka saat program benar-benar dijalankan di memori, sesuatu yang memang tidak bisa dilihat oleh pembacaan statis tanpa sandbox.\n\n"
            "Karena itu AppSentry tidak pernah menjanjikan keamanan seratus persen. Saat entropi section tinggi terdeteksi, laporan otomatis memberi peringatan verifikasi manual dan zona Risiko Sedang 0,45 sampai 0,50 mendorong pemilik usaha mengecek penerbit resmi terlebih dulu. Jadi posisinya jelas sebagai penyaring awal pra-instalasi yang berdampingan dengan antivirus waktu-nyata seperti Windows Defender.",
        ),
        (
            s11,
            "Seluruh kontrol keamanan dan kode sudah lolos 18 dari 18 pengujian pytest serta 49 tautan repositori tanpa ada yang rusak. Menariknya, meski file yang dipindai adalah installer Windows PE, aplikasi AppSentry sendiri murni Python sehingga jalan lintas OS dan bisa langsung saya demo di laptop Arch Linux lewat perintah streamlit run app/streamlit_app.py. Saat demo 60 sampai 90 detik nanti, tunjukkan badge offline, jalankan Mode Demo Aman untuk sampel Risiko Tinggi lalu Risiko Rendah, buka grafik TreeSHAP, lalu tunjukkan ekspor HTML atau PDF serta riwayat SQLite opsional.\n\n"
            "Untuk validasi manusia, studi pemahaman terhadap 18 responden dewasa lewat Google Forms dengan 100 persen persetujuan mencatat akurasi keputusan 88,9 persen, termasuk 100 persen tepat di Risiko Tinggi dan 94,4 persen di Risiko Sedang. Skor keterpahaman naik dari 2,33 ke 3,56 atau plus 1,22 poin, kejelasan langkah naik dari 2,67 ke 3,39, dan 72,2 persen memilih format AppSentry. Sementara 27,8 persen yang memilih format mentah sejalan dengan keberadaan 3 responden berlatar teknik yang memang terbiasa membaca angka probabilitas serta tampilan Google Forms yang masih berupa teks polos. "
            + (
                f"Selain itu, uji lapangan lokal pada {benign_data['valid_scanned']} utilitas Windows bersih resmi juga sudah selesai dengan FPR lokal {fmt_id_num((benign_data.get('false_positive_rate') or 0.0) * 100, 2)} persen ({benign_data.get('false_positives_high', 0)} positif palsu Risiko Tinggi) dan rata-rata waktu pemindaian {fmt_id_num(benign_data.get('avg_total_ms') or 0.0, 1)} milidetik per berkas. Setelah ini saya tampilkan testimoni dari 5 penguji yang mencoba purwarupa secara langsung."
                if benign_data and benign_data.get("valid_scanned", 0) > 0
                else "Adapun uji lapangan 20 sampai 30 file Windows bersih masih berstatus belum ada data karena tidak ada angka yang kami rekayasa. Setelah ini saya tampilkan testimoni dari 5 penguji yang mencoba purwarupa secara langsung."
            ),
        ),
        (
            s12,
            "Secara terpisah dari kuesioner daring 18 responden, Nathan mengumpulkan testimoni pemakaian langsung dari 5 penguji yaitu Michael, Hugo, Devon, Joel, dan Anto. Michael dan Devon menilai aplikasi ini bagus untuk cek unduhan dari Google, tetapi mencatat setup Git dan Python masih rumit untuk pengguna non-komputer. Hugo mencatat pemakaian harian agak repot karena aplikasi harus dibuka manual, namun berpotensi berguna bagi developer. Joel menilai alat ini menarik untuk memeriksa unduhan dari situs meragukan, meski batas 50 MB terasa terlalu kecil untuk gim besar. Sementara Anto menyebut laporan pemindaian cukup jelas dan mudah dibaca untuk keseharian, dengan catatan batas unggah terasa kecil.\n\n"
            "Kalau dirangkum, 5 dari 5 penguji menilai purwarupa ini berguna dan Anto secara khusus mengapresiasi keterbacaan laporannya. Masukan mereka terbagi menjadi 3 dari 5 mencatat batas unggah 50 MB, 2 dari 5 mencatat setup Git dan Python, serta 1 dari 5 mencatat alur buka manual harian. Ketiga temuan ini kami jawab langsung pada rencana pengembangan BAB 5.2, yaitu installer Windows satu klik tanpa Git atau Python manual, pemindaian path lokal untuk melewati batas unggah 50 MB, serta pintasan klik kanan.",
        ),
        (
            s13,
            "AppSentry membuktikan bahwa deteksi risiko malware statis berakurasi tinggi tetap bisa jalan 100 persen luring di laptop biasa tanpa mengorbankan privasi data UMKM. Model LightGBM 500K meraih akurasi 97,77 persen, ROC-AUC 0,9976, dan FPR 1,13 persen pada 150.000 sampel uji masa depan, sementara studi 18 responden membuktikan laporan Bahasa Indonesia meningkatkan keterpahaman secara nyata.\n\n"
            "Pembagian kontribusi Kelompok 2 adalah 50 persen saya Timothy untuk arsitektur, pipeline ML Colab, isolasi PE, aplikasi Streamlit, laporan akhir, dan dek, 25 persen Nathan untuk perbaikan kompatibilitas Windows di PR nomor 1 pada .gitattributes serta extractor.py, pengumpulan review langsung dari 5 penguji, perumusan SDG 9, tinjauan metrik, uji biner bersih, dan sesi tanya jawab, serta 25 persen Cornelius untuk tinjauan UX UMKM, fasilitasi studi 18 responden, video demo, dan penyampaian. Kalau nanti ada pertanyaan Q&A soal kenapa tidak pakai Deep Learning, ingatkan bahwa di data tabular jarang 2.568 fitur, LightGBM lebih akurat, cuma 12,07 MB, jalan 0,039 milidetik, dan punya TreeSHAP bawaan, seluruh model dilatih mandiri dari awal tanpa bobot unduhan, dan penggunaan Generative AI tetap dijaga di kategori Partial Use maksimal 50 persen sesuai log. Terima kasih, silakan jika ada pertanyaan.",
        ),
    ]
    for sl, note_txt in slide_notes:
        set_slide_notes(sl, note_txt)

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
    assert len(prs.slides) == 13, f"Expected 13 slides, got {len(prs.slides)}"
    assert "\u2014" not in joined and "\u2013" not in joined, "Banned dash found in pptx"
    assert ";" not in joined, "Banned semicolon found in pptx"
    assert "> " not in joined, "Banned chevron bullet found in pptx"
    low = joined.lower()
    for word in AI_CLICHES:
        assert word not in low, f"AI cliche found in pptx: {word}"
    for banned in ("Calibri", "Carlito", "Arial", "Inter", "Space Grotesk"):
        assert banned not in used_fonts, f"Banned font {banned} found in pptx"
    xml_dump = "".join(slide._element.xml for slide in prs.slides).upper()
    assert "18323D" not in xml_dump, "Old dark inverted plate #18323D still present"

    # Lint presenter notes across all slides
    notes_count = 0
    for idx, slide in enumerate(prs.slides, 1):
        ntxt = slide.notes_slide.notes_text_frame.text.strip()
        assert len(ntxt) > 0, f"Slide {idx} missing presenter notes"
        assert "\u2014" not in ntxt and "\u2013" not in ntxt, f"Banned dash in slide {idx} notes"
        assert ";" not in ntxt, f"Banned semicolon in slide {idx} notes"
        assert "colab ultra" not in ntxt.lower(), f"'Colab Ultra' found in slide {idx} notes"
        nlow = ntxt.lower()
        for word in AI_CLICHES:
            assert word not in nlow, f"AI cliche '{word}' found in slide {idx} notes"
        notes_count += 1

    print(f"Built {OUT_PATH} | slides={len(prs.slides)} | notes={notes_count}/{len(prs.slides)} | fonts={sorted(used_fonts)} | lint=PASS")


if __name__ == "__main__":
    build_deck()
