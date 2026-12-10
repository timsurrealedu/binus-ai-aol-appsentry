"""AppSentry - Local Offline Windows PE Malware Risk Screener (Streamlit MVP).

Design Read:
Reading this as: offline local Windows PE malware risk screener (4-tab Streamlit 1.68
MVP + standalone HTML report) for non-technical Indonesian UMKM users in Operate mode,
palette Morning Fjord (with live Velvet Orbit twilight toggle), dials 4/3/7.
"""

from __future__ import annotations

import hashlib
import html
import json
from pathlib import Path
from typing import Any

import numpy as np
import streamlit as st

from appsentry.config import (
    APP_NAME,
    APP_VERSION,
    DEFAULT_RISK_THRESHOLDS,
    DISCLAIMER_ID,
    MODELS_DIR,
    SAMPLE_FIXTURES_DIR,
)
from appsentry.explainer import ExplanationReport, generate_indonesian_explanation
from appsentry.extractor import extract_features_isolated
from appsentry.feature_groups import GROUP_META_BY_KEY
from appsentry.history_db import clear_history, list_scans, save_scan
from appsentry.inference import AppSentryModel, ModelNotFoundError
from appsentry.report_gen import render_html_report, render_pdf_report
from appsentry.validator import validate_pe_bytes
from styles import inject_styles

SOLACE_HORIZON_SVG = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<path d="M7.5 13.5a4.5 4.5 0 0 1 9 0Z" fill="currentColor" '
    'fill-opacity="0.18" stroke="none"/>'
    '<circle cx="12" cy="12" r="8.5"/>'
    '<path d="M5.5 13.5h13"/>'
    '<path d="M8.2 13.5a3.8 3.8 0 0 1 7.6 0"/>'
    "</svg>"
)

SOLACE_SEAL_SVG = (
    '<svg class="icon-primary" width="15" height="15" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="12" cy="10.25" r="5.5" fill="currentColor" fill-opacity="0.18"/>'
    '<circle cx="12" cy="10.25" r="2.1"/>'
    '<path d="M9 15v4.75l3-1.6 3 1.6V15"/>'
    "</svg>"
)

SOLACE_TWIN_PILL_SVG = (
    '<svg class="icon-primary" width="15" height="15" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<rect x="5" y="5" width="9.5" height="9.5" rx="4.5" fill="currentColor" fill-opacity="0.18"/>'
    '<rect x="9.5" y="9.5" width="9.5" height="9.5" rx="4.5"/>'
    "</svg>"
)

SOLACE_CONFIRM_SVG = (
    '<svg class="icon-alt" width="15" height="15" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="12" cy="12" r="8.25" fill="currentColor" fill-opacity="0.18"/>'
    '<path d="M8.75 12.25l2.25 2.25 4.5-4.75"/>'
    "</svg>"
)

SOLACE_SELECT_ARC_SVG = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="1.85" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<path d="M6.75 9.75 12 14.5 17.25 9.75"/>'
    "</svg>"
)

SOLACE_GLIDE_EAST_SVG = (
    '<svg class="btn-trailing-arrow" width="15" height="15" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="6.5" cy="12" r="1.8" fill="currentColor" fill-opacity="0.24" stroke="none"/>'
    '<path d="M7.5 12h10.25"/>'
    '<path d="M13.5 7.75C15.1 9.6 16.7 11 18.25 12c-1.55 1-3.15 2.4-4.75 4.25"/>'
    "</svg>"
)


def _render_html(markup: str) -> None:
    """Render HTML/SVG markup via st.markdown without CommonMark code-block misparsing."""
    compact = "\n".join(line.lstrip() for line in markup.splitlines() if line.strip())
    st.markdown(compact, unsafe_allow_html=True)


def _tier_meta(risk_tier: str) -> tuple[str, str, str]:
    """Return (display_label, dot_class, fill_class) for a risk tier."""
    if risk_tier == "RISIKO TINGGI":
        return ("Risiko Tinggi", "dot-err", "fill-err")
    if risk_tier == "RISIKO SEDANG":
        return ("Risiko Sedang", "dot-warn", "fill-warn")
    return ("Risiko Rendah", "dot-ok", "fill-ok")


def _load_thresholds() -> dict[str, float]:
    """Load calibrated probability thresholds from model metadata if present."""
    meta_path = MODELS_DIR / "model_metadata.json"
    if meta_path.is_file():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            thr = meta.get("thresholds")
            if isinstance(thr, dict) and "low_max" in thr and "high_min" in thr:
                return {
                    "low_max": float(thr["low_max"]),
                    "high_min": float(thr["high_min"]),
                }
        except (OSError, ValueError, TypeError):
            pass
    return dict(DEFAULT_RISK_THRESHOLDS)


def _format_size(size_bytes: int) -> str:
    """Format byte size cleanly for Indonesian UMKM users."""
    if size_bytes <= 0:
        return "0 KB"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.2f} MB"


def _load_demo_fixtures() -> dict[str, Path]:
    mapping = {
        "Risiko Tinggi (Contoh Aman)": SAMPLE_FIXTURES_DIR / "demo_high_risk.json",
        "Risiko Sedang (Contoh Aman)": SAMPLE_FIXTURES_DIR / "demo_medium_risk.json",
        "Risiko Rendah (Contoh Aman)": SAMPLE_FIXTURES_DIR / "demo_low_risk.json",
    }
    return {k: v for k, v in mapping.items() if v.is_file()}


def _render_shap_bars_html(top_shap_groups: list[tuple[str, str, float]]) -> str:
    """Render theme-adaptive diverging TreeSHAP contribution bars."""
    if not top_shap_groups:
        return '<p class="appsentry-card-copy">Data kontribusi fitur tidak tersedia.</p>'

    max_abs = max((abs(float(item[2])) for item in top_shap_groups), default=0.5)
    scale_base = max(max_abs, 0.15)
    rows = []
    for _key, label, val in top_shap_groups:
        v = float(val)
        pct = min(100.0, max(4.0, (abs(v) / scale_base) * 96.0))
        if v >= 0:
            neg_bar = ""
            pos_bar = f'<span class="appsentry-shap-bar is-pos" style="width: {pct:.1f}%;"></span>'
        else:
            neg_bar = f'<span class="appsentry-shap-bar is-neg" style="width: {pct:.1f}%;"></span>'
            pos_bar = ""
        rows.append(
            '<div class="appsentry-shap-row">'
            f'<span class="appsentry-shap-label" title="{html.escape(label)}">{html.escape(label)}</span>'
            '<div class="appsentry-shap-track" aria-hidden="true">'
            f'<div class="appsentry-shap-half-neg">{neg_bar}</div>'
            f'<div class="appsentry-shap-half-pos">{pos_bar}</div>'
            "</div>"
            f'<span class="appsentry-shap-val">{v:+.2f}</span>'
            "</div>"
        )

    return (
        f'<div class="appsentry-shap-chart">{"".join(rows)}</div>'
        '<div class="appsentry-shap-legend">'
        '<span class="appsentry-shap-legend-item"><span class="timmy-dot dot-err"></span>Positif menaikkan skor risiko</span>'
        '<span class="appsentry-shap-legend-item"><span class="timmy-dot dot-accent"></span>Negatif menurunkan skor risiko</span>'
        "</div>"
    )


def _render_evidence_ledger_html(evidence: dict[str, Any], elapsed_ms: float) -> str:
    """Render human-readable PE factual evidence summary above the JSON details toggle."""
    has_sig = bool(evidence.get("has_signature"))
    sig_verified = bool(evidence.get("signature_verified"))
    if sig_verified:
        sig_text = "Bertanda tangan digital dan terverifikasi"
    elif has_sig:
        sig_text = "Terdapat blok tanda tangan (belum terverifikasi)"
    else:
        sig_text = "Tidak memiliki tanda tangan digital"

    max_entropy = evidence.get("max_section_entropy")
    entropy_text = f"{float(max_entropy):.2f}" if max_entropy is not None else "-"
    import_count = int(evidence.get("import_count", 0) or 0)
    warn_count = int(evidence.get("pefile_warning_count", 0) or 0)

    return (
        '<dl class="timmy-ledger">'
        f'<div class="timmy-ledger-row"><dt>Tanda tangan digital</dt><dd>{html.escape(sig_text)}</dd></div>'
        f'<div class="timmy-ledger-row"><dt>Entropi seksi tertinggi</dt><dd>{html.escape(entropy_text)}</dd></div>'
        f'<div class="timmy-ledger-row"><dt>Jumlah API impor</dt><dd>{import_count:,}</dd></div>'
        f'<div class="timmy-ledger-row"><dt>Peringatan struktur PE</dt><dd>{warn_count:,}</dd></div>'
        f'<div class="timmy-ledger-row"><dt>Durasi pemindaian</dt><dd>{elapsed_ms:.1f} ms</dd></div>'
        "</dl>"
    )


def _render_result_panel(scan_record: dict[str, Any]) -> None:
    fi = scan_record["file_info"]
    risk_tier = str(scan_record["risk_tier"])
    risk_score = float(scan_record["risk_score"])
    model_version = str(scan_record["model_version"])
    explanation: ExplanationReport = scan_record["explanation"]

    tier_label, dot_cls, fill_cls = _tier_meta(risk_tier)
    thresholds = _load_thresholds()
    low_pct = thresholds["low_max"] * 100.0
    high_pct = thresholds["high_min"] * 100.0
    score_pct = max(0.0, min(100.0, risk_score * 100.0))
    fill_width = max(4.0, score_pct)
    mode_tag = "Mode contoh aman" if scan_record.get("is_demo") else "Pemindaian lokal"
    elapsed_ms = float(scan_record.get("elapsed_ms", 0.0) or 0.0)
    sha256_str = str(fi.get("sha256", "-"))

    if scan_record.get("fixture_note"):
        _render_html(
            f'<div class="appsentry-notice">{html.escape(str(scan_record["fixture_note"]))}</div>'
        )

    # Band 3: 50/50 File Information (LEFT) | Risk Analysis Result (RIGHT)
    _render_html(
        f"""
        <div class="timmy-grid-2" data-timmy-equal-row>
          <section class="timmy-card">
            <div class="appsentry-card-head">
              <h2 class="appsentry-card-title">Informasi berkas</h2>
            </div>
            <dl class="timmy-ledger">
              <div class="timmy-ledger-row">
                <dt>Nama berkas</dt>
                <dd>{html.escape(str(fi.get("file_name", "-")))}</dd>
              </div>
              <div class="timmy-ledger-row">
                <dt>Ukuran berkas</dt>
                <dd>{html.escape(_format_size(int(fi.get("file_size", 0) or 0)))}</dd>
              </div>
              <div class="timmy-ledger-row">
                <dt>Format berkas</dt>
                <dd>{html.escape(str(fi.get("pe_format", "-")))}</dd>
              </div>
            </dl>
            <div class="appsentry-hash-box">
              <code class="appsentry-hash-code">{html.escape(sha256_str)}</code>
              <button type="button" class="appsentry-copy-btn" data-copy-sha="{html.escape(sha256_str)}" aria-label="Salin sidik jari SHA-256">
                <span class="timmy-icon-swap">{SOLACE_TWIN_PILL_SVG}{SOLACE_CONFIRM_SVG}</span>
                <span data-copy-label>Salin</span>
              </button>
            </div>
          </section>

          <section class="timmy-card">
            <div class="appsentry-card-head">
              <h2 class="appsentry-card-title">Hasil analisis risiko</h2>
              <span class="appsentry-card-meta">{html.escape(mode_tag)}</span>
            </div>
            <dl class="timmy-ledger">
              <div class="timmy-ledger-row">
                <dt>Indikator risiko</dt>
                <dd><span class="timmy-status-badge"><span class="timmy-dot {dot_cls}"></span>{html.escape(tier_label)}</span></dd>
              </div>
              <div class="timmy-ledger-row">
                <dt>Estimasi skor</dt>
                <dd><span class="appsentry-score-inline">{score_pct:.1f}%</span></dd>
              </div>
              <div class="timmy-ledger-row">
                <dt>Versi model</dt>
                <dd>{html.escape(model_version)}</dd>
              </div>
            </dl>
            <div class="appsentry-meter-track" aria-hidden="true">
              <div class="appsentry-meter-fill {fill_cls}" style="width: {fill_width:.1f}%;"></div>
              <span class="appsentry-meter-tick" style="left: {low_pct:.1f}%;"></span>
              <span class="appsentry-meter-tick" style="left: {high_pct:.1f}%;"></span>
            </div>
            <p class="appsentry-meter-note">Ambang kalibrasi: rendah &lt; {low_pct:.0f}%, tinggi &ge; {high_pct:.0f}%</p>
          </section>
        </div>
        """
    )

    payload_for_export = {
        "file_info": fi,
        "risk_tier": risk_tier,
        "risk_score": risk_score,
        "model_version": model_version,
        "is_demo": scan_record.get("is_demo", False),
        "summary_id": explanation.summary_id,
        "action_guidance_id": explanation.action_guidance_id,
        "indicators": explanation.indicators,
        "top_shap_groups": explanation.top_shap_groups,
        "disclaimer_id": explanation.disclaimer_id,
    }
    pdf_bytes = render_pdf_report(payload_for_export)
    html_str = render_html_report(payload_for_export)
    show_detail = bool(st.session_state.get("show_detailed_analysis", False))

    # Band 4: 50/50 Key Indicators & Evidence (LEFT) | Explanation + 2 Actions (RIGHT)
    col_ind, col_exp = st.columns(2, gap="large")
    with col_ind:
        with st.container(border=True, key="card_indicators", height="stretch"):
            rows_html = "".join(
                f"<tr><td>{int(r.no)}</td><td><strong>{html.escape(r.indicator)}</strong></td>"
                f"<td>{html.escape(r.description)}</td></tr>"
                for r in explanation.indicators
            )
            _render_html(
                f"""
                <div class="appsentry-card-head">
                  <h2 class="appsentry-card-title">Indikator utama dan bukti</h2>
                </div>
                <div class="timmy-table-wrap">
                  <table class="timmy-table">
                    <thead><tr><th>No.</th><th>Indikator</th><th>Nilai / Keterangan</th></tr></thead>
                    <tbody>{rows_html}</tbody>
                  </table>
                </div>
                """
            )

    with col_exp:
        with st.container(border=True, key="card_explanation", height="stretch"):
            _render_html(
                f"""
                <div class="appsentry-card-head">
                  <h2 class="appsentry-card-title">Penjelasan</h2>
                </div>
                <p class="appsentry-card-copy">{html.escape(explanation.summary_id)}</p>
                <div class="appsentry-guidance">
                  <span class="timmy-dot dot-accent" aria-hidden="true"></span>
                  <span>{html.escape(explanation.action_guidance_id)}</span>
                </div>
                """
            )
            with st.container(horizontal=True, gap="small"):
                st.download_button(
                    "Unduh Laporan PDF",
                    data=pdf_bytes,
                    file_name=f"appsentry_{fi.get('file_name', 'laporan')}.pdf",
                    mime="application/pdf",
                    type="primary",
                    width="stretch",
                )
                detail_label = (
                    "Sembunyikan Analisis Detail" if show_detail else "Lihat Analisis Detail"
                )
                if st.button(
                    detail_label,
                    key="toggle_detail_btn",
                    type="secondary",
                    width="stretch",
                ):
                    st.session_state["show_detailed_analysis"] = not show_detail
                    st.rerun()

    # Band 5: Expandable TreeSHAP & Technical Evidence
    if show_detail:
        d_left, d_right = st.columns([1.05, 0.95], gap="large")
        with d_left:
            with st.container(border=True, key="card_detail_shap", height="stretch"):
                _render_html(
                    f"""
                    <div class="appsentry-card-head">
                      <h2 class="appsentry-card-title">Kontribusi kelompok fitur (TreeSHAP)</h2>
                      <span class="appsentry-card-meta">Log-odds lokal pada 12 kelompok EMBER2024</span>
                    </div>
                    {_render_shap_bars_html(explanation.top_shap_groups)}
                    """
                )

        with d_right:
            with st.container(border=True, key="card_detail_tech", height="stretch"):
                tech_payload = {
                    "evidence": scan_record.get("evidence", {}),
                    "top_shap_groups": [
                        {"key": k, "label": lbl, "shap_log_odds": round(val, 5)}
                        for k, lbl, val in explanation.top_shap_groups
                    ],
                    "elapsed_ms": round(elapsed_ms, 2),
                }
                tech_json = html.escape(json.dumps(tech_payload, indent=2, ensure_ascii=False))
                evidence_ledger = _render_evidence_ledger_html(
                    scan_record.get("evidence", {}), elapsed_ms
                )
                _render_html(
                    f"""
                    <div class="appsentry-card-head">
                      <h2 class="appsentry-card-title">Bukti teknis PE dan ekspor HTML</h2>
                    </div>
                    {evidence_ledger}
                    <details class="timmy-details" style="margin-top: 0.85rem; margin-bottom: 0.85rem;">
                      <summary>
                        <span>Lihat bukti teknis lengkap (JSON)</span>
                        {SOLACE_SELECT_ARC_SVG}
                      </summary>
                      <div class="timmy-details-body">
                        <pre class="appsentry-code-block"><code>{tech_json}</code></pre>
                      </div>
                    </details>
                    """
                )
                st.download_button(
                    "Unduh Laporan HTML",
                    data=html_str.encode("utf-8"),
                    file_name=f"appsentry_{fi.get('file_name', 'laporan')}.html",
                    mime="text/html",
                    type="secondary",
                    width="stretch",
                )

    _render_html(
        f'<div class="appsentry-footnote"><strong>Batasan Analisis:</strong> {html.escape(DISCLAIMER_ID)}</div>'
    )


def _run_scan_tab() -> None:
    fixtures = _load_demo_fixtures()

    # Band 2: Full-width centered Upload File card with integrated demo/opt-in bar
    with st.container(border=True, key="card_upload"):
        _render_html(
            '<div class="appsentry-card-head">'
            '<h2 class="appsentry-card-title">Unggah berkas</h2>'
            '<span class="appsentry-card-meta">Berkas Windows .exe atau .dll, maksimal 50 MB, diproses offline</span>'
            "</div>"
        )
        uploaded = st.file_uploader(
            "Unggah berkas Windows PE (.exe atau .dll, maksimal 50 MB)",
            type=["exe", "dll"],
            label_visibility="collapsed",
        )
        _render_html('<div class="appsentry-upload-divider"></div>')
        u1, u2, u3 = st.columns([1.45, 1.45, 1.0], gap="medium", vertical_alignment="center")
        with u1:
            save_opt_in = st.toggle(
                "Simpan ke riwayat lokal (SQLite)",
                value=False,
            )
        with u2:
            if fixtures:
                choice = st.selectbox(
                    "Mode contoh aman",
                    list(fixtures.keys()),
                    label_visibility="collapsed",
                )
            else:
                choice = ""
                st.caption("Berkas contoh tidak ditemukan.")
        with u3:
            demo_clicked = (
                st.button(
                    "Coba contoh aman",
                    type="primary",
                    width="stretch",
                )
                if fixtures
                else False
            )

    if uploaded is not None:
        raw_bytes = uploaded.getvalue()
        file_digest = hashlib.sha256(raw_bytes).hexdigest()
        upload_key = f"{uploaded.name}:{len(raw_bytes)}:{file_digest}"

        if st.session_state.get("last_uploaded_key") != upload_key:
            val = validate_pe_bytes(raw_bytes, uploaded.name)
            if not val.valid:
                st.session_state["last_uploaded_key"] = upload_key
                st.session_state.pop("active_scan_record", None)
                st.error(f"Status: Tidak dapat dianalisis. {val.error_message}")
                return

            with st.spinner("Mengekstraksi fitur statis dalam proses terisolasi..."):
                ext_res = extract_features_isolated(raw_bytes, val.file_name)

            if not ext_res.ok or ext_res.feature_vector is None:
                st.session_state["last_uploaded_key"] = upload_key
                st.session_state.pop("active_scan_record", None)
                st.error(f"Status: {ext_res.status}. {ext_res.error_message}")
                return

            try:
                model = AppSentryModel()
            except ModelNotFoundError as exc:
                st.warning(str(exc))
                return

            pred = model.predict_vector(
                ext_res.feature_vector,
                group_slices=ext_res.group_slices or None,
            )
            exp = generate_indonesian_explanation(
                pred.risk_tier,
                pred.risk_score,
                pred.group_contributions,
                ext_res.evidence,
            )
            file_info = {
                "file_name": val.file_name,
                "file_size": val.file_size,
                "pe_format": val.pe_format,
                "sha256": val.sha256,
            }
            if save_opt_in:
                save_scan(
                    file_name=val.file_name,
                    sha256=val.sha256,
                    file_size=val.file_size,
                    pe_format=val.pe_format,
                    risk_tier=pred.risk_tier,
                    risk_score=pred.risk_score,
                    model_version=pred.model_version,
                    is_demo=False,
                )

            st.session_state["last_uploaded_key"] = upload_key
            st.session_state["active_scan_record"] = {
                "file_info": file_info,
                "risk_tier": pred.risk_tier,
                "risk_score": pred.risk_score,
                "model_version": pred.model_version,
                "explanation": exp,
                "evidence": ext_res.evidence,
                "elapsed_ms": ext_res.elapsed_ms + pred.inference_ms,
                "is_demo": False,
            }

    if demo_clicked and fixtures and choice in fixtures:
        data = json.loads(fixtures[choice].read_text(encoding="utf-8"))
        file_info = dict(data["file_info"])
        evidence = dict(data["evidence"])
        model_version = str(data.get("model_version", "Demo"))

        if isinstance(data.get("feature_vector"), list) and (MODELS_DIR / "lightgbm_appsentry.txt").is_file():
            model = AppSentryModel()
            pred = model.predict_vector(np.asarray(data["feature_vector"], dtype=np.float32))
            risk_tier = pred.risk_tier
            risk_score = pred.risk_score
            grouped = pred.group_contributions
            model_version = pred.model_version
        else:
            risk_tier = str(data["risk_tier"])
            risk_score = float(data["risk_score"])
            grouped = {str(k): float(v) for k, v in data.get("group_contributions", {}).items()}

        exp = generate_indonesian_explanation(risk_tier, risk_score, grouped, evidence)
        if save_opt_in:
            save_scan(
                file_name=str(file_info["file_name"]),
                sha256=str(file_info["sha256"]),
                file_size=int(file_info["file_size"]),
                pe_format=str(file_info["pe_format"]),
                risk_tier=risk_tier,
                risk_score=risk_score,
                model_version=model_version,
                is_demo=True,
            )

        st.session_state.pop("last_uploaded_key", None)
        st.session_state["active_scan_record"] = {
            "file_info": file_info,
            "risk_tier": risk_tier,
            "risk_score": risk_score,
            "model_version": model_version,
            "explanation": exp,
            "evidence": evidence,
            "elapsed_ms": 0.0,
            "is_demo": True,
            "fixture_note": data.get("fixture_note", ""),
        }

    active = st.session_state.get("active_scan_record")
    if active is not None:
        _render_result_panel(active)
        return

    thresholds = _load_thresholds()
    low_pct = thresholds["low_max"] * 100.0
    high_pct = thresholds["high_min"] * 100.0
    _render_html(
        f"""
        <div class="timmy-grid-2" data-timmy-equal-row>
          <section class="timmy-card">
            <div class="appsentry-card-head">
              <h2 class="appsentry-card-title">Siap memeriksa berkas</h2>
            </div>
            <p class="appsentry-card-copy">
              Unggah aplikasi Windows (.exe atau .dll) atau tekan <strong>Coba contoh aman</strong> di atas untuk melihat hasil analisis. Pemeriksaan berjalan statis di proses terisolasi maksimal 25 detik tanpa menjalankan berkas.
            </p>
          </section>

          <section class="timmy-card">
            <div class="appsentry-card-head">
              <h2 class="appsentry-card-title">Tiga tingkatan risiko</h2>
            </div>
            <dl class="timmy-ledger">
              <div class="timmy-ledger-row">
                <dt><span class="timmy-status-badge"><span class="timmy-dot dot-ok"></span>Risiko Rendah</span></dt>
                <dd>Skor di bawah {low_pct:.0f}%, pola menyerupai aplikasi aman</dd>
              </div>
              <div class="timmy-ledger-row">
                <dt><span class="timmy-status-badge"><span class="timmy-dot dot-warn"></span>Risiko Sedang</span></dt>
                <dd>Skor {low_pct:.0f}% - {high_pct:.0f}%, indikator campuran</dd>
              </div>
              <div class="timmy-ledger-row">
                <dt><span class="timmy-status-badge"><span class="timmy-dot dot-err"></span>Risiko Tinggi</span></dt>
                <dd>Skor {high_pct:.0f}% ke atas, kemiripan sampel berbahaya</dd>
              </div>
            </dl>
          </section>
        </div>
        """
    )


def _run_history_tab() -> None:
    rows = list_scans(limit=100)
    if not rows:
        _render_html(
            """
            <section class="timmy-card">
              <div class="appsentry-card-head">
                <h2 class="appsentry-card-title">Riwayat pemindaian lokal</h2>
              </div>
              <p class="appsentry-card-copy">
                Belum ada catatan tersimpan. Riwayat hanya dicatat apabila Anda mengaktifkan opsi penyimpanan pada tab Pindai. Tidak ada berkas .exe atau .dll yang pernah disimpan di basis data lokal.
              </p>
            </section>
            """
        )
        return

    total_scans = len(rows)
    high_count = sum(1 for r in rows if r.get("risk_tier") == "RISIKO TINGGI")
    local_count = sum(1 for r in rows if not int(r.get("is_demo", 0) or 0))

    _render_html(
        f"""
        <div class="timmy-kpi-grid">
          <div class="timmy-card">
            <div class="appsentry-card-kicker">Total pemindaian</div>
            <div class="appsentry-kpi-value">{total_scans}</div>
            <p class="appsentry-kpi-sub">Catatan tersimpan di SQLite lokal</p>
          </div>
          <div class="timmy-card">
            <div class="appsentry-card-kicker">Terdeteksi risiko tinggi</div>
            <div class="appsentry-kpi-value">{high_count}</div>
            <p class="appsentry-kpi-sub">Perlu kehati-hatian sebelum pemasangan</p>
          </div>
          <div class="timmy-card">
            <div class="appsentry-card-kicker">Pemindaian berkas lokal</div>
            <div class="appsentry-kpi-value">{local_count}</div>
            <p class="appsentry-kpi-sub">Berasal dari unggahan .exe atau .dll</p>
          </div>
        </div>
        """
    )

    body_rows = []
    for r in rows:
        tier_label, dot_cls, _ = _tier_meta(str(r.get("risk_tier", "")))
        score_pct = float(r.get("risk_score", 0.0) or 0.0) * 100.0
        sha_short = str(r.get("sha256", "-"))[:16]
        body_rows.append(
            "<tr>"
            f"<td>{html.escape(str(r.get('created_at', '-')))}</td>"
            f"<td><strong>{html.escape(str(r.get('file_name', '-')))}</strong></td>"
            f"<td>{html.escape(str(r.get('pe_format', '-')))}</td>"
            f'<td><span class="timmy-status-badge"><span class="timmy-dot {dot_cls}"></span>{html.escape(tier_label)}</span></td>'
            f"<td>{score_pct:.1f}%</td>"
            f"<td><code>{html.escape(sha_short)}...</code></td>"
            f"<td>{html.escape(str(r.get('model_version', '-')))}</td>"
            "</tr>"
        )

    _render_html(
        f"""
        <section class="timmy-card">
          <div class="appsentry-card-head">
            <h2 class="appsentry-card-title">Riwayat pemindaian lokal (opt-in SQLite)</h2>
          </div>
          <div class="timmy-table-wrap">
            <table class="timmy-table">
              <thead>
                <tr>
                  <th>Waktu</th>
                  <th>Nama berkas</th>
                  <th>Format</th>
                  <th>Kategori</th>
                  <th>Skor</th>
                  <th>SHA-256</th>
                  <th>Model</th>
                </tr>
              </thead>
              <tbody>{"".join(body_rows)}</tbody>
            </table>
          </div>
        </section>
        """
    )

    if st.button("Hapus semua riwayat lokal", key="clear_history_btn", type="secondary"):
        clear_history()
        st.rerun()


def _run_evaluation_tab() -> None:
    eval_path = MODELS_DIR / "eval_summary.json"
    if not eval_path.is_file():
        _render_html(
            """
            <section class="timmy-card">
              <div class="appsentry-card-head">
                <h2 class="appsentry-card-title">Evaluasi model temporal</h2>
              </div>
              <p class="appsentry-card-copy">
                Jalankan Notebook 04 di Google Colab Ultra pada data uji temporal (Minggu 53 sampai 64), lalu salin berkas <code>eval_summary.json</code> ke folder <code>models/</code> untuk menampilkan perbandingan metrik di halaman ini.
              </p>
            </section>
            """
        )
        return

    summary = json.loads(eval_path.read_text(encoding="utf-8"))
    models = summary.get("models", [])
    test_samples = int(summary.get("test_samples", 0) or 0)
    dataset_label = str(summary.get("dataset", "EMBER2024"))

    primary = next(
        (m for m in models if "500K" in str(m.get("model", ""))),
        models[-1] if models else {},
    )

    if primary:
        acc_pct = float(primary.get("accuracy", 0.0)) * 100.0
        auc_val = float(primary.get("roc_auc", 0.0))
        fpr_pct = float(primary.get("fpr", 0.0)) * 100.0
        size_mb = float(primary.get("model_size_mb", 0.0))
        _render_html(
            f"""
            <div class="timmy-kpi-grid">
              <div class="timmy-card">
                <div class="appsentry-card-kicker">Akurasi uji temporal</div>
                <div class="appsentry-kpi-value">{acc_pct:.2f}%</div>
                <p class="appsentry-kpi-sub">{test_samples:,} sampel Minggu 53 sampai 64</p>
              </div>
              <div class="timmy-card">
                <div class="appsentry-card-kicker">ROC-AUC</div>
                <div class="appsentry-kpi-value">{auc_val:.4f}</div>
                <p class="appsentry-kpi-sub">Pemisahan aplikasi aman dan berbahaya</p>
              </div>
              <div class="timmy-card">
                <div class="appsentry-card-kicker">False positive rate</div>
                <div class="appsentry-kpi-value">{fpr_pct:.2f}%</div>
                <p class="appsentry-kpi-sub">Peringatan keliru pada aplikasi aman</p>
              </div>
              <div class="timmy-card">
                <div class="appsentry-card-kicker">Ukuran model</div>
                <div class="appsentry-kpi-value">{size_mb:.2f} MB</div>
                <p class="appsentry-kpi-sub">Berjalan lokal tanpa GPU atau cloud</p>
              </div>
            </div>
            """
        )

    if models:
        model_rows = []
        for m in models:
            name = str(m.get("model", "-"))
            acc_val = float(m.get("accuracy", 0.0)) * 100.0
            row_cls = ' class="is-primary-row"' if m is primary else ""
            model_rows.append(
                f"<tr{row_cls}>"
                f"<td>{html.escape(name)}</td>"
                f'<td>{acc_val:.2f}%<span class="appsentry-acc-bar" aria-hidden="true"><span class="appsentry-acc-fill" style="width: {acc_val:.1f}%;"></span></span></td>'
                f"<td>{float(m.get('precision_malicious', 0.0)) * 100.0:.2f}%</td>"
                f"<td>{float(m.get('recall_malicious', 0.0)) * 100.0:.2f}%</td>"
                f"<td>{float(m.get('macro_f1', 0.0)) * 100.0:.2f}%</td>"
                f"<td>{float(m.get('roc_auc', 0.0)):.4f}</td>"
                f"<td>{float(m.get('fpr', 0.0)) * 100.0:.2f}%</td>"
                f"<td>{float(m.get('model_size_mb', 0.0)):.2f} MB</td>"
                "</tr>"
            )
        _render_html(
            f"""
            <section class="timmy-card">
              <div class="appsentry-card-head">
                <h2 class="appsentry-card-title">Perbandingan model pada data uji temporal</h2>
                <span class="appsentry-card-meta">{html.escape(dataset_label)}</span>
              </div>
              <div class="timmy-table-wrap">
                <table class="timmy-table">
                  <thead>
                    <tr>
                      <th>Model</th>
                      <th>Akurasi</th>
                      <th>Presisi</th>
                      <th>Recall</th>
                      <th>Macro-F1</th>
                      <th>ROC-AUC</th>
                      <th>FPR</th>
                      <th>Ukuran</th>
                    </tr>
                  </thead>
                  <tbody>{"".join(model_rows)}</tbody>
                </table>
              </div>
            </section>
            """
        )

    ablation = summary.get("ablation", [])
    cm = primary.get("confusion_matrix", {}) if primary else {}
    challenge = summary.get("challenge_set", {})

    ablation_rows = []
    for item in ablation:
        key = str(item.get("ablated_group", "-"))
        meta = GROUP_META_BY_KEY.get(key)
        label = meta.label_id if meta else key
        ablation_rows.append(
            "<tr>"
            f"<td>{html.escape(label)}</td>"
            f"<td>{float(item.get('accuracy', 0.0)) * 100.0:.2f}%</td>"
            f"<td>{float(item.get('roc_auc', 0.0)):.4f}</td>"
            "</tr>"
        )

    c_samples = int(challenge.get("samples", 0) or 0)
    c_recall = float(challenge.get("recall_malicious", 0.0) or 0.0) * 100.0

    _render_html(
        f"""
        <div class="timmy-grid-2" data-timmy-equal-row>
          <section class="timmy-card">
            <div class="appsentry-card-head">
              <h2 class="appsentry-card-title">Eksperimen ablation kelompok fitur</h2>
            </div>
            <div class="timmy-table-wrap">
              <table class="timmy-table">
                <thead>
                  <tr><th>Kelompok fitur yang dihilangkan</th><th>Akurasi</th><th>ROC-AUC</th></tr>
                </thead>
                <tbody>{"".join(ablation_rows)}</tbody>
              </table>
            </div>
          </section>

          <section class="timmy-card">
            <div class="appsentry-card-head">
              <h2 class="appsentry-card-title">Confusion matrix dan challenge set</h2>
            </div>
            <dl class="timmy-ledger">
              <div class="timmy-ledger-row">
                <dt>True Negative (aman tepat)</dt>
                <dd>{int(cm.get("tn", 0)):,}</dd>
              </div>
              <div class="timmy-ledger-row">
                <dt>False Positive (keliru ditandai)</dt>
                <dd>{int(cm.get("fp", 0)):,}</dd>
              </div>
              <div class="timmy-ledger-row">
                <dt>True Positive (berbahaya tepat)</dt>
                <dd>{int(cm.get("tp", 0)):,}</dd>
              </div>
              <div class="timmy-ledger-row">
                <dt>False Negative (lolos deteksi)</dt>
                <dd>{int(cm.get("fn", 0)):,}</dd>
              </div>
              <div class="timmy-ledger-row">
                <dt>Challenge set ({c_samples:,} sampel evasif)</dt>
                <dd>Recall {c_recall:.2f}%</dd>
              </div>
            </dl>
          </section>
        </div>
        """
    )


def _run_about_tab() -> None:
    thresholds = _load_thresholds()
    low_pct = thresholds["low_max"] * 100.0
    high_pct = thresholds["high_min"] * 100.0

    _render_html(
        f"""
        <div class="timmy-grid-2" data-timmy-equal-row>
          <section class="timmy-card">
            <div class="appsentry-card-head">
              <h2 class="appsentry-card-title">Tentang {html.escape(APP_NAME)} (v{html.escape(APP_VERSION)})</h2>
            </div>
            <p class="appsentry-card-copy">
              AppSentry membantu pengguna Windows nonteknis dan pelaku UMKM memeriksa risiko berkas instalasi (.exe dan .dll) secara lokal sebelum pemasangan, mendukung SDG 9 terkait hambatan adopsi teknologi pada UMKM. Penjelasan diringkas dalam Bahasa Indonesia yang mudah dipahami bersama bukti statis TreeSHAP.
            </p>
          </section>

          <section class="timmy-card">
            <div class="appsentry-card-head">
              <h2 class="appsentry-card-title">Privasi, isolasi, dan etika</h2>
            </div>
            <p class="appsentry-card-copy">
              Ekstraksi fitur berjalan statis di dalam subprocess terisolasi selama maksimal 25 detik tanpa menjalankan berkas, tanpa akses jaringan keluar, dan tanpa mengirim sampel ke cloud atau API AI eksternal. False negative berisiko meloloskan berkas berbahaya, sedangkan false positive dapat menandai aplikasi kecil yang sah namun belum memiliki tanda tangan digital resmi.
            </p>
          </section>
        </div>

        <section class="timmy-card">
          <div class="appsentry-card-head">
            <h2 class="appsentry-card-title">Panduan membaca tiga tingkatan risiko</h2>
          </div>
          <dl class="timmy-ledger">
            <div class="timmy-ledger-row">
              <dt><span class="timmy-status-badge"><span class="timmy-dot dot-ok"></span>Risiko Rendah (&lt; {low_pct:.0f}%)</span></dt>
              <dd>Pola statis menyerupai aplikasi aman pada data latih, tetap pastikan unduhan berasal dari situs resmi</dd>
            </div>
            <div class="timmy-ledger-row">
              <dt><span class="timmy-status-badge"><span class="timmy-dot dot-warn"></span>Risiko Sedang ({low_pct:.0f}% - {high_pct:.0f}%)</span></dt>
              <dd>Indikator campuran seperti aplikasi utilitas tanpa tanda tangan digital, verifikasi penerbit sebelum pemasangan</dd>
            </div>
            <div class="timmy-ledger-row">
              <dt><span class="timmy-status-badge"><span class="timmy-dot dot-err"></span>Risiko Tinggi (&ge; {high_pct:.0f}%)</span></dt>
              <dd>Kemiripan statis kuat dengan sampel berbahaya, jangan jalankan di komputer usaha tanpa pemeriksaan lanjutan</dd>
            </div>
          </dl>

          <div class="appsentry-sim-box" data-appsentry-sim data-low-pct="{low_pct:.1f}" data-high-pct="{high_pct:.1f}">
            <div class="appsentry-sim-head">
              <span class="appsentry-sim-title">Simulasi skor risiko terkalibrasi</span>
              <div class="appsentry-sim-readout">
                <span class="appsentry-score-inline" data-sim-score>48%</span>
                <span class="timmy-status-badge"><span class="timmy-dot dot-warn" data-sim-dot></span><span data-sim-tier>Risiko Sedang</span></span>
              </div>
            </div>
            <input type="range" id="appsentry-risk-sim" min="0" max="100" step="1" value="48" aria-label="Simulasi skor risiko statis">
            <div class="appsentry-meter-track" aria-hidden="true">
              <div class="appsentry-meter-fill fill-warn" data-sim-fill style="width: 48%;"></div>
              <span class="appsentry-meter-tick" style="left: {low_pct:.1f}%;"></span>
              <span class="appsentry-meter-tick" style="left: {high_pct:.1f}%;"></span>
            </div>
            <p class="appsentry-sim-note" data-sim-note>Indikator campuran (misalnya utilitas tanpa tanda tangan digital). Verifikasi penerbit sebelum pemasangan.</p>
          </div>

          <details class="timmy-details" style="margin-top: 0.9rem;">
            <summary>
              <span>Cara kerja analisis statis (4 tahap)</span>
              {SOLACE_SELECT_ARC_SVG}
            </summary>
            <div class="timmy-details-body">
              <dl class="timmy-ledger">
                <div class="timmy-ledger-row"><dt>1. Validasi berkas</dt><dd>Memeriksa ekstensi .exe/.dll, batas ukuran 50 MB, header MZ/PE, dan hash SHA-256</dd></div>
                <div class="timmy-ledger-row"><dt>2. Ekstraksi terisolasi</dt><dd>Subprocess baca-saja maksimal 25 detik mengekstrak 2.568 fitur EMBER2024 tanpa eksekusi</dd></div>
                <div class="timmy-ledger-row"><dt>3. Inferensi lokal</dt><dd>Model LightGBM lokal (12,07 MB) menghitung skor risiko terkalibrasi</dd></div>
                <div class="timmy-ledger-row"><dt>4. Penjelasan TreeSHAP</dt><dd>Menghitung kontribusi 12 kelompok fitur dan menyusun laporan Bahasa Indonesia serta PDF/HTML</dd></div>
              </dl>
            </div>
          </details>
        </section>

        <section class="timmy-card">
          <div class="appsentry-card-head">
            <h2 class="appsentry-card-title">Daftar periksa sebelum memasang aplikasi</h2>
            <span class="appsentry-card-meta">Ketuk setiap langkah verifikasi UMKM</span>
          </div>
          <div class="switch-list" role="group" aria-label="Daftar periksa sebelum memasang aplikasi">
            <button type="button" class="switch-row" data-check-row role="checkbox" aria-checked="false">
              <span>
                <span class="appsentry-check-title">Unduhan berasal dari situs resmi penerbit</span>
                <span class="appsentry-check-sub">Hindari tautan pihak ketiga atau penginstal ulang tidak dikenal</span>
              </span>
              <span class="appsentry-check-pill"><span class="timmy-icon-swap">{SOLACE_SEAL_SVG}{SOLACE_CONFIRM_SVG}</span></span>
            </button>
            <button type="button" class="switch-row" data-check-row role="checkbox" aria-checked="false">
              <span>
                <span class="appsentry-check-title">Tanda tangan digital dan indikator utama telah diperiksa</span>
                <span class="appsentry-check-sub">Pastikan nama penerbit cocok dengan aplikasi kasir atau kantor yang dibutuhkan</span>
              </span>
              <span class="appsentry-check-pill"><span class="timmy-icon-swap">{SOLACE_SEAL_SVG}{SOLACE_CONFIRM_SVG}</span></span>
            </button>
            <button type="button" class="switch-row" data-check-row role="checkbox" aria-checked="false">
              <span>
                <span class="appsentry-check-title">Tidak menjalankan berkas Risiko Tinggi di komputer usaha</span>
                <span class="appsentry-check-sub">Minta pemeriksaan ahli atau lingkungan uji terpisah jika skor &ge; {high_pct:.0f}%</span>
              </span>
              <span class="appsentry-check-pill"><span class="timmy-icon-swap">{SOLACE_SEAL_SVG}{SOLACE_CONFIRM_SVG}</span></span>
            </button>
          </div>
        </section>

        <div class="appsentry-footnote">
          <strong>Batasan Analisis:</strong> {html.escape(DISCLAIMER_ID)}
        </div>
        """
    )


def main() -> None:
    st.set_page_config(
        page_title=f"{APP_NAME} - Pemindai Statis PE Lokal",
        layout="wide",
    )
    inject_styles()

    _render_html(
        f"""
        <header class="appsentry-topbar timmy-frosted-glass">
          <div class="appsentry-brand">
            {SOLACE_HORIZON_SVG}
            <h1 class="appsentry-brand-title">{html.escape(APP_NAME)}</h1>
            <span class="appsentry-brand-tagline">Pemindai statis PE Windows lokal</span>
          </div>
          <div class="appsentry-topbar-actions">
            <button type="button" class="appsentry-status-btn" data-dialog-open="appsentry-isolation-dialog">
              <span class="timmy-dot dot-ok" aria-hidden="true"></span>
              <span>Offline lokal</span>
              {SOLACE_GLIDE_EAST_SVG}
            </button>
            <div class="timmy-segmented appsentry-theme-dock" data-timmy-dock role="group" aria-label="Tema tampilan">
              <button type="button" class="timmy-pill-tab" data-set-theme="morning-fjord" aria-pressed="true">Terang</button>
              <button type="button" class="timmy-pill-tab" data-set-theme="velvet-orbit" aria-pressed="false">Gelap</button>
            </div>
          </div>
        </header>

        <dialog id="appsentry-isolation-dialog" class="timmy-dialog timmy-frosted-glass" aria-labelledby="appsentry-dialog-title">
          <div class="appsentry-dialog-inner">
            <div class="appsentry-dialog-head">
              <h2 id="appsentry-dialog-title" class="appsentry-dialog-title">Jaminan isolasi dan privasi lokal</h2>
              {SOLACE_SEAL_SVG}
            </div>
            <dl class="timmy-ledger">
              <div class="timmy-ledger-row">
                <dt>Eksekusi berkas</dt>
                <dd>Tidak pernah dijalankan (analisis statis baca-saja)</dd>
              </div>
              <div class="timmy-ledger-row">
                <dt>Isolasi proses</dt>
                <dd>Subprocess terpisah dengan batas waktu 25 detik</dd>
              </div>
              <div class="timmy-ledger-row">
                <dt>Koneksi jaringan</dt>
                <dd>Nol panggilan keluar dan nol API AI eksternal</dd>
              </div>
              <div class="timmy-ledger-row">
                <dt>Validasi unggahan</dt>
                <dd>Hanya .exe atau .dll maksimal 50 MB (header MZ/PE)</dd>
              </div>
              <div class="timmy-ledger-row">
                <dt>Model lokal</dt>
                <dd>LightGBM EMBER2024 (12,07 MB) + TreeSHAP lokal</dd>
              </div>
            </dl>
            <p class="appsentry-card-copy" style="font-size: 0.84rem; color: var(--fg-2);">
              {html.escape(DISCLAIMER_ID)}
            </p>
            <div class="appsentry-dialog-foot">
              <button type="button" class="timmy-btn timmy-btn-primary" data-dialog-close>Tutup</button>
            </div>
          </div>
        </dialog>
        """
    )

    tab_scan, tab_hist, tab_eval, tab_about = st.tabs(
        ["Pindai", "Riwayat", "Evaluasi Model", "Tentang & Batasan"]
    )
    with tab_scan:
        _run_scan_tab()
    with tab_hist:
        _run_history_tab()
    with tab_eval:
        _run_evaluation_tab()
    with tab_about:
        _run_about_tab()


if __name__ == "__main__":
    main()
