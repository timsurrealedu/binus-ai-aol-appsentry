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
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Laporan Pemeriksaan {{ app_name }} - {{ file_info.file_name }}</title>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400..600;1,9..40,400&family=Newsreader:ital,opsz,wght@0,6..72,400..500;1,6..72,400&display=swap');

    :root {
      color-scheme: light;
      --bg-0: #edf3f2;
      --bg-1: #e3ecea;
      --bg-elevated: #f7fbfa;
      --bg-well: #d8e4e2;
      --horizon-tint: oklch(0.82 0.05 215 / 0.32);
      --border-subtle: oklch(0.25 0.02 215 / 0.10);
      --fg-0: #14252c;
      --fg-1: #293d45;
      --fg-2: #465d66;
      --accent: #185d78;
      --plate-solid: #dfe9e8;
      --plate-ink: #14252c;
      --status-ok: #3d6953;
      --status-warn: #7a5526;
      --status-err: #9c353a;
      --shadow-card:
        0px 0px 0px 1px oklch(0.25 0.02 215 / 0.06),
        0px 1px 2px -1px oklch(0.25 0.02 215 / 0.06),
        0px 6px 14px -4px oklch(0.25 0.02 215 / 0.05);
      --font-display: "Newsreader", Georgia, serif;
      --font-sans: "DM Sans", system-ui, -apple-system, sans-serif;
      --font-mono: ui-monospace, "SFMono-Regular", "Cascadia Code", Menlo, monospace;
      --radius-pill: 9999px;
      --radius-control: 12px;
      --radius-card: 16px;
      --radius-housing: 24px;
    }

    * {
      box-sizing: border-box;
    }

    body {
      margin: 0;
      background-color: var(--bg-0);
      background-image: radial-gradient(110% 55% at 50% 0%, var(--horizon-tint), transparent 72%);
      background-repeat: no-repeat;
      color: var(--fg-0);
      font-family: var(--font-sans);
      line-height: 1.65;
    }

    .report-shell {
      width: 100%;
      max-width: 880px;
      margin-inline: auto;
      padding: clamp(1.25rem, 3vw, 2.5rem) clamp(1rem, 3.5vw, 2rem) 3rem;
    }

    .report-header {
      padding: 1.5rem;
      border-radius: var(--radius-housing);
      background-color: var(--bg-elevated);
      border: 1px solid transparent;
      box-shadow: var(--shadow-card);
      margin-bottom: 1.25rem;
    }

    .report-header-bar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.75rem;
      margin-bottom: 0.75rem;
    }

    .report-brand {
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      color: var(--accent);
      font-size: 0.9375rem;
      font-weight: 600;
    }

    .report-brand-name {
      color: var(--fg-0);
    }

    .report-title {
      font-family: var(--font-display);
      font-weight: 400;
      font-size: clamp(1.5rem, 2.8vw, 2rem);
      line-height: 1.18;
      letter-spacing: -0.02em;
      margin: 0 0 0.4rem 0;
      color: var(--fg-0);
    }

    .report-meta {
      font-size: 0.875rem;
      color: var(--fg-2);
      font-variant-numeric: tabular-nums;
      margin: 0;
    }

    .timmy-grid-2 {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      align-items: stretch;
      gap: 1.25rem;
      margin-bottom: 1.25rem;
    }

    .timmy-card {
      padding: 1.35rem;
      background-color: var(--bg-elevated);
      border: 1px solid transparent;
      border-radius: var(--radius-card);
      box-shadow: var(--shadow-card);
      margin-bottom: 1.25rem;
      min-width: 0;
    }

    .timmy-grid-2 > .timmy-card {
      margin-bottom: 0;
    }

    .card-kicker {
      font-size: 0.8125rem;
      font-weight: 500;
      color: var(--fg-2);
      margin: 0 0 0.65rem 0;
    }

    .tier-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
      margin-bottom: 0.5rem;
    }

    .tier-heading {
      font-family: var(--font-display);
      font-weight: 400;
      font-size: 1.4rem;
      line-height: 1.2;
      margin: 0;
      color: var(--fg-0);
    }

    .score-num {
      font-size: 1.85rem;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
      line-height: 1.1;
      margin: 0 0 0.75rem 0;
      color: var(--fg-0);
    }

    .timmy-status-badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 12px;
      border-radius: var(--radius-pill);
      border: 1px solid var(--border-subtle);
      background-color: var(--bg-1);
      color: var(--fg-0);
      font-size: 0.8125rem;
      font-weight: 500;
      white-space: nowrap;
    }

    .timmy-dot {
      width: 6px;
      height: 6px;
      border-radius: var(--radius-pill);
      flex-shrink: 0;
      background-color: var(--accent);
    }

    .dot-ok { background-color: var(--status-ok); }
    .dot-warn { background-color: var(--status-warn); }
    .dot-err { background-color: var(--status-err); }

    .timmy-ledger {
      margin: 0;
      padding: 0;
    }

    .timmy-ledger-row {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 1rem;
      padding: 0.5rem 0;
      border-bottom: 1px solid var(--border-subtle);
    }

    .timmy-ledger-row:last-child {
      border-bottom: 0;
      padding-bottom: 0;
    }

    .timmy-ledger-row dt {
      font-size: 0.875rem;
      color: var(--fg-2);
      flex-shrink: 0;
    }

    .timmy-ledger-row dd {
      margin: 0;
      font-variant-numeric: tabular-nums;
      font-size: 0.875rem;
      font-weight: 500;
      color: var(--fg-0);
      text-align: right;
      min-width: 0;
      overflow-wrap: anywhere;
    }

    .hash-label {
      font-size: 0.8125rem;
      color: var(--fg-2);
      margin: 0.75rem 0 0.35rem 0;
    }

    .timmy-hash-strip {
      padding: 0.55rem 0.75rem;
      background-color: var(--bg-well);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-control);
      overflow-x: auto;
    }

    code {
      font-family: var(--font-mono);
      font-size: 0.75rem;
      color: var(--fg-1);
      word-break: break-all;
    }

    .summary-copy {
      margin: 0;
      color: var(--fg-1);
      font-size: 0.9375rem;
      max-width: 68ch;
    }

    .report-guidance {
      display: flex;
      align-items: flex-start;
      gap: 0.65rem;
      margin-top: 1rem;
      padding: 0.9rem 1.1rem;
      border-radius: var(--radius-control);
      background-color: var(--plate-solid);
      border: 1px solid var(--border-subtle);
      color: var(--plate-ink);
      font-size: 0.925rem;
      font-weight: 500;
      line-height: 1.55;
    }

    .report-guidance .timmy-dot {
      margin-top: 0.45rem;
    }

    .timmy-table-wrap {
      width: 100%;
      overflow-x: auto;
    }

    .timmy-table {
      width: 100%;
      border-collapse: collapse;
      font-variant-numeric: tabular-nums;
      font-size: 0.875rem;
    }

    .timmy-table th {
      text-align: left;
      padding: 0.6rem 0.75rem;
      border-bottom: 1px solid var(--border-subtle);
      color: var(--fg-2);
      font-size: 0.8125rem;
      font-weight: 600;
    }

    .timmy-table td {
      padding: 0.65rem 0.75rem;
      border-bottom: 1px solid var(--border-subtle);
      color: var(--fg-0);
      vertical-align: top;
    }

    .timmy-table tr:last-child td {
      border-bottom: 0;
    }

    .report-footnote {
      border-top: 1px solid var(--border-subtle);
      padding-top: 0.9rem;
      margin-top: 1.25rem;
      font-size: 0.8125rem;
      color: var(--fg-2);
      max-width: 76ch;
    }

    @media (max-width: 720px) {
      .timmy-grid-2 {
        grid-template-columns: minmax(0, 1fr);
      }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 0.01ms !important;
        transition-duration: 0.01ms !important;
      }
    }

    @media print {
      body { background-image: none; }
      .timmy-card, .report-header { box-shadow: none; border-color: var(--border-subtle); }
    }
  </style>
</head>
<body>
  <main class="report-shell">
    <header class="report-header">
      <div class="report-header-bar">
        <div class="report-brand">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M7.5 13.5a4.5 4.5 0 0 1 9 0Z" fill="currentColor" fill-opacity="0.18" stroke="none"/>
            <circle cx="12" cy="12" r="8.5"/>
            <path d="M5.5 13.5h13"/>
            <path d="M8.2 13.5a3.8 3.8 0 0 1 7.6 0"/>
          </svg>
          <span class="report-brand-name">{{ app_name }}</span>
        </div>
        <span class="timmy-status-badge"><span class="timmy-dot {{ tier_dot_class }}"></span>{{ risk_tier }}</span>
      </div>
      <h1 class="report-title">Laporan pemeriksaan keamanan statis</h1>
      <p class="report-meta">Waktu laporan: {{ generated_at }}, versi model: {{ model_version }}, mode: {{ mode_label }}</p>
    </header>

    <div class="timmy-grid-2" data-timmy-equal-row>
      <section class="timmy-card">
        <div class="card-kicker">Hasil analisis risiko</div>
        <div class="tier-row">
          <h2 class="tier-heading">{{ tier_label_id }}</h2>
        </div>
        <div class="score-num">{{ risk_score_pct }}%</div>
        <dl class="timmy-ledger">
          <div class="timmy-ledger-row">
            <dt>Kategori</dt>
            <dd>{{ risk_tier }}</dd>
          </div>
          <div class="timmy-ledger-row">
            <dt>Mode analisis</dt>
            <dd>{{ mode_label }}</dd>
          </div>
        </dl>
      </section>

      <section class="timmy-card">
        <div class="card-kicker">Informasi berkas</div>
        <dl class="timmy-ledger">
          <div class="timmy-ledger-row">
            <dt>Nama berkas</dt>
            <dd>{{ file_info.file_name }}</dd>
          </div>
          <div class="timmy-ledger-row">
            <dt>Format PE</dt>
            <dd>{{ file_info.pe_format }}</dd>
          </div>
          <div class="timmy-ledger-row">
            <dt>Ukuran berkas</dt>
            <dd>{{ file_info.file_size_display }}</dd>
          </div>
        </dl>
        <div class="hash-label">Sidik jari SHA-256</div>
        <div class="timmy-hash-strip"><code>{{ file_info.sha256 }}</code></div>
      </section>
    </div>

    <section class="timmy-card">
      <div class="card-kicker">Penjelasan dan saran tindakan</div>
      <p class="summary-copy">{{ summary_id }}</p>
      <div class="report-guidance">
        <span class="timmy-dot" aria-hidden="true"></span>
        <span>{{ action_guidance_id }}</span>
      </div>
    </section>

    <section class="timmy-card">
      <div class="card-kicker">Indikator utama dan bukti statis</div>
      <div class="timmy-table-wrap">
        <table class="timmy-table">
          <thead><tr><th>No.</th><th>Indikator</th><th>Keterangan</th></tr></thead>
          <tbody>
            {% for row in indicators %}
            <tr><td>{{ row.no }}</td><td><strong>{{ row.indicator }}</strong></td><td>{{ row.description }}</td></tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
    </section>

    <section class="timmy-card">
      <div class="card-kicker">Kontribusi kelompok fitur (TreeSHAP)</div>
      <div class="timmy-table-wrap">
        <table class="timmy-table">
          <thead><tr><th>Kelompok fitur</th><th>Kontribusi (Log-Odds)</th></tr></thead>
          <tbody>
            {% for key, label, val in top_shap_groups %}
            <tr><td>{{ label }}</td><td>{{ "%+.4f"|format(val) }}</td></tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
    </section>

    <footer class="report-footnote">
      <strong>Batasan Analisis:</strong> {{ disclaimer_id }}
    </footer>
  </main>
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
    if size_bytes <= 0:
        file_info["file_size_display"] = "0 KB"
    elif size_bytes < 1024 * 1024:
        file_info["file_size_display"] = f"{size_bytes / 1024:.1f} KB"
    else:
        file_info["file_size_display"] = f"{size_bytes / (1024 * 1024):.2f} MB"

    risk_tier = str(scan_record.get("risk_tier", "RISIKO SEDANG"))
    if risk_tier == "RISIKO TINGGI":
        tier_dot_class, tier_label_id = "dot-err", "Risiko Tinggi"
    elif risk_tier == "RISIKO SEDANG":
        tier_dot_class, tier_label_id = "dot-warn", "Risiko Sedang"
    else:
        tier_dot_class, tier_label_id = "dot-ok", "Risiko Rendah"

    score = float(scan_record.get("risk_score", 0.0) or 0.0)
    return {
        "app_name": APP_NAME,
        "generated_at": scan_record.get("generated_at") or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "model_version": scan_record.get("model_version", "LightGBM-EMBER2024"),
        "mode_label": "Mode Contoh Aman" if scan_record.get("is_demo") else "Pemindaian Berkas Lokal",
        "file_info": file_info,
        "risk_tier": risk_tier,
        "tier_dot_class": tier_dot_class,
        "tier_label_id": tier_label_id,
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
