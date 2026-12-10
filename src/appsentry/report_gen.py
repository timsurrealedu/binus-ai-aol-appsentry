"""Cross-platform HTML (Jinja2) and PDF (fpdf2) security report generators."""

from __future__ import annotations

from datetime import datetime
from functools import lru_cache
from typing import Any

from fpdf import FPDF
from jinja2 import Template

from appsentry.config import APP_NAME, DISCLAIMER_ID, PROJECT_ROOT

ASSETS_DIR = PROJECT_ROOT / "app" / "assets"


@lru_cache(maxsize=1)
def _load_timmy_report_assets() -> tuple[str, str]:
    tokens_css = (ASSETS_DIR / "timmy-tokens.css").read_text(encoding="utf-8")
    timmy_ui_js = (ASSETS_DIR / "timmy-ui.js").read_text(encoding="utf-8")
    return tokens_css, timmy_ui_js


HTML_TEMPLATE = Template(
    """<!DOCTYPE html>
<html lang="id" data-theme="morning-fjord">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Laporan Pemeriksaan {{ app_name }} - {{ file_info.file_name }}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400..600;1,9..40,400&family=Newsreader:ital,opsz,wght@0,6..72,400..500;1,6..72,400&display=swap">
  <style>
    /* preflight-ignore-start */
    {{ timmy_tokens_css }}
    /* preflight-ignore-end */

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
      transition: background-color var(--dur-calm) var(--ease-silk), color var(--dur-calm) var(--ease-silk);
    }

    .report-shell {
      max-width: 920px;
      padding-block-start: max(1.5rem, var(--shell-pad-block));
      padding-block-end: var(--space-4);
    }

    .report-footer {
      max-width: 920px;
      padding-block: 0 var(--space-12);
    }

    .report-header {
      padding: var(--card-pad);
      border-radius: var(--radius-housing);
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

    .report-header-actions {
      display: inline-flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.6rem;
    }

    .report-theme-dock,
    .report-view-dock {
      display: inline-flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 4px;
      padding: 4px;
      background-color: var(--bg-well);
      border-radius: var(--radius-pill);
      box-shadow: var(--shadow-well);
      width: fit-content;
      max-width: 100%;
    }

    .report-theme-dock .timmy-pill-tab,
    .report-view-dock .timmy-pill-tab {
      position: relative;
      z-index: 1;
      min-height: 44px;
      padding: 0 0.95rem;
      border: 0;
      border-radius: var(--radius-pill);
      background: transparent;
      color: var(--fg-2);
      font-family: var(--font-sans);
      font-size: 0.84rem;
      font-weight: 500;
      outline: 2px solid transparent;
      outline-offset: 0px;
      white-space: nowrap;
      cursor: pointer;
      transition: color var(--dur-fast) var(--ease-silk), transform var(--dur-spring) var(--spring-pop);
    }

    .report-theme-dock .timmy-pill-tab:focus:not(:focus-visible),
    .report-view-dock .timmy-pill-tab:focus:not(:focus-visible) {
      outline: 2px solid transparent;
      box-shadow: none;
    }

    .report-theme-dock .timmy-pill-tab:focus-visible,
    .report-view-dock .timmy-pill-tab:focus-visible {
      outline: 2px solid var(--accent);
      outline-offset: -2px;
      box-shadow: none;
    }

    .report-theme-dock .timmy-pill-tab[aria-pressed="true"],
    .report-view-dock .timmy-pill-tab[aria-selected="true"] {
      color: var(--fg-0);
      font-weight: 600;
    }

    .report-panel {
      display: flex;
      flex-direction: column;
      gap: var(--group-gap);
      width: 100%;
    }

    .report-panel[hidden] {
      display: none;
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
      gap: var(--group-gap);
    }

    .timmy-card {
      padding: var(--card-pad);
      background-color: var(--bg-elevated);
      border: 1px solid transparent;
      border-radius: var(--radius-card);
      box-shadow: var(--shadow-card);
      min-width: 0;
      transition: background-color var(--dur-calm) var(--ease-silk), box-shadow var(--dur-calm) var(--ease-silk);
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
      background-color: var(--glass-well);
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
      display: flex;
      align-items: center;
      gap: 0.5rem;
      padding: 0.3rem 0.35rem 0.3rem 0.75rem;
      background-color: var(--bg-well);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-control);
    }

    .timmy-hash-code {
      font-family: var(--font-mono);
      font-size: 0.75rem;
      color: var(--fg-1);
      overflow-x: auto;
      white-space: nowrap;
      flex: 1 1 0%;
      min-width: 0;
    }

    .report-copy-btn {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      min-height: 44px;
      padding: 0 0.85rem;
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-pill);
      background-color: var(--bg-elevated);
      color: var(--fg-0);
      font-family: var(--font-sans);
      font-size: 0.8125rem;
      font-weight: 600;
      cursor: pointer;
      flex-shrink: 0;
      transition: transform var(--dur-spring) var(--spring-pop), background-color var(--dur-fast) var(--ease-silk), color var(--dur-fast) var(--ease-silk);
    }

    .report-copy-btn:active {
      transform: scale(var(--press-scale-subtle));
      transition-duration: var(--dur-press);
    }

    @media (hover: hover) and (pointer: fine) {
      .report-copy-btn:hover {
        background-color: var(--bg-3);
      }
    }

    .report-copy-btn[data-swapped="true"] {
      color: var(--status-ok);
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

    .report-shap-chart {
      display: grid;
      gap: 0.65rem;
      margin-bottom: 0.9rem;
    }

    .report-shap-row {
      display: grid;
      grid-template-columns: minmax(110px, 1.05fr) minmax(130px, 1.45fr) 64px;
      align-items: center;
      gap: 0.65rem;
    }

    .report-shap-label {
      font-size: 0.84rem;
      color: var(--fg-1);
      font-weight: 500;
      min-width: 0;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .report-shap-track {
      position: relative;
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
      height: 18px;
      border-radius: var(--radius-pill);
      background-color: var(--bg-well);
      overflow: hidden;
    }

    .report-shap-track::after {
      content: "";
      position: absolute;
      left: 50%;
      top: 2px;
      bottom: 2px;
      width: 1px;
      background-color: var(--border-control);
      opacity: 0.7;
    }

    .report-shap-half-neg {
      display: flex;
      justify-content: flex-end;
      align-items: center;
    }

    .report-shap-half-pos {
      display: flex;
      justify-content: flex-start;
      align-items: center;
    }

    .report-shap-bar {
      height: 10px;
    }

    .report-shap-bar.is-pos {
      background-color: var(--status-err);
      border-radius: 0 var(--radius-pill) var(--radius-pill) 0;
    }

    .report-shap-bar.is-neg {
      background-color: var(--accent);
      border-radius: var(--radius-pill) 0 0 var(--radius-pill);
    }

    .report-shap-val {
      font-variant-numeric: tabular-nums;
      font-size: 0.825rem;
      font-weight: 600;
      text-align: right;
      color: var(--fg-0);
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
      margin-top: 0.25rem;
      font-size: 0.8125rem;
      color: var(--fg-2);
      max-width: 76ch;
    }

    @media (max-width: 720px) {
      .timmy-grid-2 {
        grid-template-columns: minmax(0, 1fr);
      }
      .report-shap-row {
        grid-template-columns: minmax(90px, 1fr) minmax(100px, 1.2fr) 56px;
      }
    }

    @media print {
      body { background-image: none; }
      .report-view-dock,
      .report-theme-dock,
      .report-copy-btn { display: none !important; }
      [role="tabpanel"][hidden] { display: flex !important; }
      .timmy-card, .report-header { box-shadow: none; border-color: var(--border-subtle); }
    }
  </style>
</head>
<body>
  <main class="timmy-shell timmy-main report-shell">
    <header class="report-header timmy-frosted-glass">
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
        <div class="report-header-actions">
          <span class="timmy-status-badge"><span class="timmy-dot {{ tier_dot_class }}"></span>{{ tier_label_id }}</span>
          <div class="timmy-segmented report-theme-dock" data-timmy-dock role="group" aria-label="Tema tampilan">
            <button type="button" class="timmy-pill-tab" data-set-theme="morning-fjord" aria-pressed="true">Terang</button>
            <button type="button" class="timmy-pill-tab" data-set-theme="velvet-orbit" aria-pressed="false">Gelap</button>
          </div>
        </div>
      </div>
      <h1 class="report-title">Laporan pemeriksaan keamanan statis</h1>
      <p class="report-meta">Waktu laporan: {{ generated_at }}, versi model: {{ model_version }}, mode: {{ mode_label }}</p>
    </header>

    <div class="timmy-pill-dock report-view-dock" role="tablist" aria-label="Tampilan laporan">
      <button type="button" class="timmy-pill-tab" role="tab" aria-selected="true" aria-controls="panel-ringkasan">Ringkasan UMKM</button>
      <button type="button" class="timmy-pill-tab" role="tab" aria-selected="false" aria-controls="panel-teknis">Bukti Teknis &amp; TreeSHAP</button>
    </div>

    <div id="panel-ringkasan" class="report-panel" role="tabpanel" data-active="true">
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
        <div class="timmy-hash-strip">
          <code class="timmy-hash-code">{{ file_info.sha256 }}</code>
          <button type="button" class="report-copy-btn" data-copy-sha="{{ file_info.sha256 }}" aria-label="Salin sidik jari SHA-256">
            <span class="timmy-icon-swap">
              <svg class="icon-primary" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <rect x="5" y="5" width="9.5" height="9.5" rx="4.5" fill="currentColor" fill-opacity="0.18"/>
                <rect x="9.5" y="9.5" width="9.5" height="9.5" rx="4.5"/>
              </svg>
              <svg class="icon-alt" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <circle cx="12" cy="12" r="8.25" fill="currentColor" fill-opacity="0.18"/>
                <path d="M8.75 12.25l2.25 2.25 4.5-4.75"/>
              </svg>
            </span>
            <span data-copy-label>Salin</span>
          </button>
        </div>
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
    </div>

    <div id="panel-teknis" class="report-panel" role="tabpanel" hidden data-active="false">
    <section class="timmy-card">
      <div class="card-kicker">Kontribusi kelompok fitur (TreeSHAP)</div>
      <div class="report-shap-chart">
        {% for row in shap_bars %}
        <div class="report-shap-row">
          <span class="report-shap-label">{{ row.label }}</span>
          <div class="report-shap-track" aria-hidden="true">
            <div class="report-shap-half-neg">
              {% if not row.is_pos %}<span class="report-shap-bar is-neg" style="width: {{ row.pct }}%;"></span>{% endif %}
            </div>
            <div class="report-shap-half-pos">
              {% if row.is_pos %}<span class="report-shap-bar is-pos" style="width: {{ row.pct }}%;"></span>{% endif %}
            </div>
          </div>
          <span class="report-shap-val">{{ row.signed_val }}</span>
        </div>
        {% endfor %}
      </div>
      <details class="timmy-details">
        <summary>
          <span>Lihat tabel nilai TreeSHAP</span>
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M6.75 9.75 12 14.5 17.25 9.75"/>
          </svg>
        </summary>
        <div class="timmy-details-body">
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
        </div>
      </details>
    </section>

    <section class="timmy-card">
      <div class="card-kicker">Ringkasan parameter analisis</div>
      <dl class="timmy-ledger">
        <div class="timmy-ledger-row">
          <dt>Versi model</dt>
          <dd>{{ model_version }}</dd>
        </div>
        <div class="timmy-ledger-row">
          <dt>Mode analisis</dt>
          <dd>{{ mode_label }}</dd>
        </div>
        <div class="timmy-ledger-row">
          <dt>Waktu laporan</dt>
          <dd>{{ generated_at }}</dd>
        </div>
      </dl>
    </section>
    </div>
  </main>

  <footer class="timmy-shell report-footer">
    <div class="report-footnote">
      <strong>Batasan Analisis:</strong> {{ disclaimer_id }}
    </div>
  </footer>

  <script>
    /* preflight-ignore-start */
    {{ timmy_ui_js }}
    /* preflight-ignore-end */
    (() => {
      document.addEventListener("click", (e) => {
        const copyBtn = e.target?.closest?.("[data-copy-sha]");
        if (!copyBtn) return;
        const sha = copyBtn.getAttribute("data-copy-sha") || "";
        if (!sha) return;
        const finishCopy = () => {
          copyBtn.dataset.swapped = "true";
          const labelEl = copyBtn.querySelector("[data-copy-label]");
          if (labelEl) labelEl.textContent = "Tersalin";
          window.TimmyUI?.toast("SHA-256 disalin ke papan klip");
          window.setTimeout(() => {
            delete copyBtn.dataset.swapped;
            if (labelEl) labelEl.textContent = "Salin";
          }, 1600);
        };
        if (navigator.clipboard?.writeText) {
          navigator.clipboard.writeText(sha).then(finishCopy).catch(finishCopy);
        } else {
          finishCopy();
        }
      });
    })();
  </script>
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

    top_shap_groups = scan_record.get("top_shap_groups", [])
    max_abs = max((abs(float(item[2])) for item in top_shap_groups), default=0.5)
    scale_base = max(max_abs, 0.15)
    shap_bars = []
    for _key, label, val in top_shap_groups:
        v = float(val)
        pct = min(100.0, max(4.0, (abs(v) / scale_base) * 96.0))
        shap_bars.append(
            {
                "label": label,
                "is_pos": v >= 0,
                "pct": f"{pct:.1f}",
                "signed_val": f"{v:+.4f}",
            }
        )

    score = float(scan_record.get("risk_score", 0.0) or 0.0)
    tokens_css, timmy_ui_js = _load_timmy_report_assets()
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
        "top_shap_groups": top_shap_groups,
        "shap_bars": shap_bars,
        "disclaimer_id": scan_record.get("disclaimer_id", DISCLAIMER_ID),
        "timmy_tokens_css": tokens_css,
        "timmy_ui_js": timmy_ui_js,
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
