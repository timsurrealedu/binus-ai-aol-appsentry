"""Cross-platform HTML (Jinja2) and PDF (fpdf2) security report generators."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fpdf import FPDF
from jinja2 import Template

from appsentry.config import APP_NAME, DISCLAIMER_ID

HTML_TEMPLATE = Template(
    """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <title>Laporan Pemeriksaan {{ app_name }} - {{ file_info.file_name }}</title>
  <style>
    body { font-family: Arial, sans-serif; color: #1f1c18; background: #f8f5ee; margin: 28px; line-height: 1.5; }
    .frame { max-width: 860px; margin: 0 auto; background: #fffdf8; border: 2px solid #463e34; padding: 24px; }
    .signal { height: 4px; background: #962f0b; margin: -24px -24px 18px -24px; }
    h1 { font-size: 20px; margin: 0 0 4px 0; }
    .meta { color: #50473c; font-size: 13px; margin-bottom: 18px; }
    .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 18px; }
    .box { border: 1px solid #b39d7c; padding: 12px; background: #f4efe4; }
    .box h2 { font-size: 14px; margin: 0 0 8px 0; border-bottom: 1px solid #b39d7c; padding-bottom: 4px; }
    table { width: 100%; border-collapse: collapse; margin-bottom: 16px; font-size: 13px; }
    th, td { border: 1px solid #b39d7c; padding: 7px 9px; text-align: left; }
    th { background: #e8decb; }
    .badge { font-weight: bold; font-size: 16px; color: #962f0b; }
    .disclaimer { font-size: 12px; color: #50473c; border-top: 1px solid #b39d7c; padding-top: 10px; margin-top: 16px; }
    code { font-family: Consolas, monospace; font-size: 12px; word-break: break-all; }
  </style>
</head>
<body>
  <div class="frame">
    <div class="signal"></div>
    <h1>{{ app_name }} | Laporan Pemeriksaan Keamanan Statis</h1>
    <div class="meta">Waktu laporan: {{ generated_at }} | Versi model: {{ model_version }}</div>

    <div class="grid">
      <div class="box">
        <h2>Informasi Berkas</h2>
        <p><strong>Nama Berkas:</strong> {{ file_info.file_name }}</p>
        <p><strong>Format:</strong> {{ file_info.pe_format }}</p>
        <p><strong>Ukuran:</strong> {{ file_info.file_size_mb }} MB</p>
        <p><strong>SHA-256:</strong><br><code>{{ file_info.sha256 }}</code></p>
      </div>
      <div class="box">
        <h2>Hasil Analisis Risiko</h2>
        <p><strong>Kategori:</strong> <span class="badge">{{ risk_tier }}</span></p>
        <p><strong>Estimasi Skor:</strong> {{ risk_score_pct }}%</p>
        <p><strong>Mode:</strong> {{ mode_label }}</p>
      </div>
    </div>

    <div class="box" style="margin-bottom: 16px;">
      <h2>Penjelasan dan Saran Tindakan</h2>
      <p>{{ summary_id }}</p>
      <p><strong>{{ action_guidance_id }}</strong></p>
    </div>

    <h2>Indikator Utama dan Bukti Statis</h2>
    <table>
      <thead><tr><th>No.</th><th>Indikator</th><th>Keterangan</th></tr></thead>
      <tbody>
        {% for row in indicators %}
        <tr><td>{{ row.no }}</td><td>{{ row.indicator }}</td><td>{{ row.description }}</td></tr>
        {% endfor %}
      </tbody>
    </table>

    <h2>Kontribusi Kelompok Fitur (TreeSHAP)</h2>
    <table>
      <thead><tr><th>Kelompok Fitur</th><th>Nilai Kontribusi (Log-Odds)</th></tr></thead>
      <tbody>
        {% for key, label, val in top_shap_groups %}
        <tr><td>{{ label }}</td><td>{{ "%+.4f"|format(val) }}</td></tr>
        {% endfor %}
      </tbody>
    </table>

    <div class="disclaimer"><strong>Batasan Analisis:</strong> {{ disclaimer_id }}</div>
  </div>
</body>
</html>
"""
)


def _latin1_safe(text: str) -> str:
    """Sanitize text for built-in fpdf2 core fonts (Helvetica/Courier)."""
    replacements = {
        "\u2014": "-",
        "\u2013": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text.encode("latin-1", errors="replace").decode("latin-1")


def _normalize_payload(scan_record: dict[str, Any]) -> dict[str, Any]:
    file_info = dict(scan_record.get("file_info", {}))
    size_bytes = int(file_info.get("file_size", 0) or 0)
    file_info.setdefault("file_name", "unknown.exe")
    file_info.setdefault("pe_format", "PE32/PE32+")
    file_info.setdefault("sha256", "-")
    file_info["file_size_mb"] = f"{size_bytes / (1024 * 1024):.2f}" if size_bytes else "0.00"

    score = float(scan_record.get("risk_score", 0.0) or 0.0)
    return {
        "app_name": APP_NAME,
        "generated_at": scan_record.get("generated_at") or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "model_version": scan_record.get("model_version", "LightGBM-EMBER2024"),
        "mode_label": "Mode Contoh Aman" if scan_record.get("is_demo") else "Pemindaian Berkas Lokal",
        "file_info": file_info,
        "risk_tier": scan_record.get("risk_tier", "RISIKO SEDANG"),
        "risk_score_pct": f"{score * 100.0:.1f}",
        "summary_id": scan_record.get("summary_id", ""),
        "action_guidance_id": scan_record.get("action_guidance_id", ""),
        "indicators": scan_record.get("indicators", []),
        "top_shap_groups": scan_record.get("top_shap_groups", []),
        "disclaimer_id": scan_record.get("disclaimer_id", DISCLAIMER_ID),
    }


def render_html_report(scan_record: dict[str, Any]) -> str:
    """Render a standalone HTML security report."""
    ctx = _normalize_payload(scan_record)
    return HTML_TEMPLATE.render(**ctx)


def render_pdf_report(scan_record: dict[str, Any]) -> bytes:
    """Render a cross-platform PDF security report using pure-Python fpdf2."""
    ctx = _normalize_payload(scan_record)
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 9, _latin1_safe(f"{ctx['app_name']} - Laporan Pemeriksaan Statis"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 5, _latin1_safe(f"Waktu: {ctx['generated_at']} | Model: {ctx['model_version']} | {ctx['mode_label']}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "1. Informasi Berkas & Hasil Risiko", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    fi = ctx["file_info"]
    for line in (
        f"Nama Berkas : {fi['file_name']}",
        f"Format PE   : {fi['pe_format']} ({fi['file_size_mb']} MB)",
        f"SHA-256     : {fi['sha256']}",
        f"Kategori    : {ctx['risk_tier']} (Estimasi Skor: {ctx['risk_score_pct']}%)",
    ):
        pdf.multi_cell(0, 5.5, _latin1_safe(line), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "2. Penjelasan & Saran Tindakan", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5.5, _latin1_safe(ctx["summary_id"]), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1.5)
    pdf.set_font("Helvetica", "B", 10)
    pdf.multi_cell(0, 5.5, _latin1_safe(ctx["action_guidance_id"]), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "3. Indikator Utama Statis", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9.5)
    for row in ctx["indicators"]:
        no = row.no if hasattr(row, "no") else row.get("no", "")
        ind = row.indicator if hasattr(row, "indicator") else row.get("indicator", "")
        desc = row.description if hasattr(row, "description") else row.get("description", "")
        pdf.multi_cell(0, 5, _latin1_safe(f"{no}. {ind}: {desc}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    if ctx["top_shap_groups"]:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, "4. Kontribusi Kelompok Fitur (TreeSHAP)", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 9.5)
        for _k, label, val in ctx["top_shap_groups"]:
            pdf.cell(0, 5, _latin1_safe(f"- {label}: {val:+.4f}"), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)

    pdf.set_font("Helvetica", "I", 8.5)
    pdf.multi_cell(0, 4.5, _latin1_safe(f"Batasan Analisis: {ctx['disclaimer_id']}"), new_x="LMARGIN", new_y="NEXT")

    return bytes(pdf.output())
