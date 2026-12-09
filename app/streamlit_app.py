"""AppSentry - Local Offline Windows PE Malware Risk Screener (Streamlit MVP)."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from appsentry.config import (
    APP_NAME,
    APP_VERSION,
    DISCLAIMER_ID,
    MODELS_DIR,
    SAMPLE_FIXTURES_DIR,
)
from appsentry.explainer import ExplanationReport, IndicatorRow, generate_indonesian_explanation
from appsentry.extractor import extract_features_isolated
from appsentry.feature_groups import GROUP_META_BY_KEY
from appsentry.history_db import clear_history, list_scans, save_scan
from appsentry.inference import AppSentryModel, ModelNotFoundError
from appsentry.report_gen import render_html_report, render_pdf_report
from appsentry.validator import validate_pe_bytes
from styles import inject_styles


def _tier_css_class(risk_tier: str) -> str:
    if risk_tier == "RISIKO TINGGI":
        return "appsentry-tier-high"
    if risk_tier == "RISIKO SEDANG":
        return "appsentry-tier-med"
    return "appsentry-tier-low"


def _load_demo_fixtures() -> dict[str, Path]:
    mapping = {
        "Risiko Rendah (Contoh Aman)": SAMPLE_FIXTURES_DIR / "demo_low_risk.json",
        "Risiko Sedang (Contoh Aman)": SAMPLE_FIXTURES_DIR / "demo_medium_risk.json",
        "Risiko Tinggi (Contoh Aman)": SAMPLE_FIXTURES_DIR / "demo_high_risk.json",
    }
    return {k: v for k, v in mapping.items() if v.is_file()}


def _plot_shap_contributions(top_shap_groups: list[tuple[str, str, float]]) -> plt.Figure:
    labels = [item[1] for item in reversed(top_shap_groups)]
    values = [item[2] for item in reversed(top_shap_groups)]
    colors = ["#ff6b57" if v > 0 else "#78b0a0" for v in values]

    fig, ax = plt.subplots(figsize=(6.4, 2.8), facecolor="#201d19")
    ax.set_facecolor("#282419")
    ax.barh(labels, values, color=colors, edgecolor="#463f33", height=0.6)
    ax.axvline(0.0, color="#8c7d65", linewidth=1.0)
    ax.set_xlabel("Kontribusi Log-Odds (positif = menaikkan skor risiko)", color="#d5c4a1", fontsize=9)
    ax.tick_params(colors="#ebdbb2", labelsize=8.5)
    for spine in ax.spines.values():
        spine.set_color("#463f33")
    fig.tight_layout()
    return fig


def _render_result_panel(scan_record: dict[str, Any]) -> None:
    fi = scan_record["file_info"]
    risk_tier = scan_record["risk_tier"]
    risk_score = float(scan_record["risk_score"])
    model_version = scan_record["model_version"]
    explanation: ExplanationReport = scan_record["explanation"]

    col_left, col_right = st.columns(2)
    with col_left:
        size_mb = int(fi.get("file_size", 0)) / (1024 * 1024)
        st.markdown(
            f"""
            <div class="appsentry-bay">
              <div class="appsentry-bay-label">Informasi Berkas</div>
              <p><strong>Nama:</strong> <span class="appsentry-mono">{html.escape(str(fi.get("file_name", "-")))}</span></p>
              <p><strong>Format:</strong> {html.escape(str(fi.get("pe_format", "-")))}</p>
              <p><strong>Ukuran:</strong> <span class="appsentry-mono">{size_mb:.2f} MB</span></p>
              <p><strong>SHA-256:</strong><br><span class="appsentry-mono" style="font-size:12px;word-break:break-all;">{html.escape(str(fi.get("sha256", "-")))}</span></p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_right:
        tier_cls = _tier_css_class(risk_tier)
        mode_note = "Mode Contoh Aman" if scan_record.get("is_demo") else "Pemindaian Berkas Lokal"
        st.markdown(
            f"""
            <div class="appsentry-well">
              <div class="appsentry-bay-label">Hasil Analisis Risiko</div>
              <div class="{tier_cls}">{html.escape(risk_tier)}</div>
              <p style="margin-top:8px;"><strong>Estimasi Skor:</strong> <span class="appsentry-mono">{risk_score * 100:.1f}%</span></p>
              <p><strong>Model:</strong> <span class="appsentry-mono">{html.escape(str(model_version))}</span></p>
              <p><strong>Mode:</strong> {mode_note}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if scan_record.get("fixture_note"):
        st.info(str(scan_record["fixture_note"]))

    st.markdown(
        f"""
        <div class="appsentry-bay">
          <div class="appsentry-bay-label">Penjelasan dan Saran Tindakan (Bahasa Indonesia)</div>
          <p>{html.escape(explanation.summary_id)}</p>
          <p><strong>{html.escape(explanation.action_guidance_id)}</strong></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    ind_col, shap_col = st.columns(2)
    with ind_col:
        st.markdown("**Indikator Utama dan Bukti Statis**")
        ind_df = pd.DataFrame(
            [
                {"No": r.no, "Indikator": r.indicator, "Keterangan": r.description}
                for r in explanation.indicators
            ]
        )
        st.dataframe(ind_df, use_container_width=True, hide_index=True)

    with shap_col:
        st.markdown("**Kontribusi Kelompok Fitur (TreeSHAP)**")
        if explanation.top_shap_groups:
            fig = _plot_shap_contributions(explanation.top_shap_groups)
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)

    with st.expander("Lihat Analisis Detail (Teknis PE & TreeSHAP)"):
        st.json(
            {
                "evidence": scan_record.get("evidence", {}),
                "top_shap_groups": [
                    {"key": k, "label": lbl, "shap_log_odds": round(val, 5)}
                    for k, lbl, val in explanation.top_shap_groups
                ],
                "elapsed_ms": round(float(scan_record.get("elapsed_ms", 0.0)), 2),
            }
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

    dl1, dl2 = st.columns(2)
    with dl1:
        pdf_bytes = render_pdf_report(payload_for_export)
        st.download_button(
            "Unduh Laporan PDF",
            data=pdf_bytes,
            file_name=f"appsentry_{fi.get('file_name', 'laporan')}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    with dl2:
        html_str = render_html_report(payload_for_export)
        st.download_button(
            "Unduh Laporan HTML",
            data=html_str.encode("utf-8"),
            file_name=f"appsentry_{fi.get('file_name', 'laporan')}.html",
            mime="text/html",
            use_container_width=True,
        )

    st.markdown(
        f'<div class="appsentry-disclaimer"><strong>Batasan Analisis:</strong> {html.escape(DISCLAIMER_ID)}</div>',
        unsafe_allow_html=True,
    )


def _run_scan_tab() -> None:
    save_opt_in = st.checkbox(
        "Simpan ringkasan hash dan skor ke riwayat lokal (SQLite)",
        value=False,
        help="Berkas biner tidak pernah disimpan. Hanya metadata dan SHA-256 yang dicatat jika Anda menyetujui.",
    )

    uploaded = st.file_uploader(
        "Unggah berkas Windows PE (.exe atau .dll, maksimal 50 MB)",
        type=["exe", "dll"],
    )

    if uploaded is not None:
        raw_bytes = uploaded.getvalue()
        val = validate_pe_bytes(raw_bytes, uploaded.name)
        if not val.valid:
            st.error(f"Status: Tidak dapat dianalisis. {val.error_message}")
            return

        with st.spinner("Mengekstraksi fitur statis dalam proses terisolasi..."):
            ext_res = extract_features_isolated(raw_bytes, val.file_name)

        if not ext_res.ok or ext_res.feature_vector is None:
            st.error(f"Status: {ext_res.status}. {ext_res.error_message}")
            return

        try:
            model = AppSentryModel()
        except ModelNotFoundError as exc:
            st.warning(str(exc))
            return

        pred = model.predict_vector(ext_res.feature_vector, group_slices=ext_res.group_slices or None)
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

        _render_result_panel(
            {
                "file_info": file_info,
                "risk_tier": pred.risk_tier,
                "risk_score": pred.risk_score,
                "model_version": pred.model_version,
                "explanation": exp,
                "evidence": ext_res.evidence,
                "elapsed_ms": ext_res.elapsed_ms + pred.inference_ms,
                "is_demo": False,
            }
        )
        return

    st.markdown("---")
    st.markdown("**Mode Contoh Aman (Tanpa Malware Aktif)**")
    fixtures = _load_demo_fixtures()
    if not fixtures:
        st.info("Belum ada berkas contoh aman di folder sample_fixtures/.")
        return

    choice = st.selectbox("Pilih contoh hasil pemindaian aman untuk simulasi:", list(fixtures.keys()))
    if st.button("Tampilkan Contoh Pemindaian", type="primary"):
        data = json.loads(fixtures[choice].read_text(encoding="utf-8"))
        file_info = dict(data["file_info"])
        evidence = dict(data["evidence"])
        model_version = str(data.get("model_version", "Demo"))

        # If a trained local model AND a real feature_vector exist, score live; otherwise display safe fixture values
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

        _render_result_panel(
            {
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
        )


def _run_history_tab() -> None:
    st.markdown("**Riwayat Pemindaian Lokal (Opt-In SQLite)**")
    rows = list_scans(limit=100)
    if not rows:
        st.markdown(
            """
            <div class="appsentry-bay">
              <div class="appsentry-bay-label">Belum Ada Riwayat Tersimpan</div>
              <p>Riwayat hanya dicatat apabila Anda mencentang opsi penyimpanan pada tab Pindai. Tidak ada berkas .exe atau .dll yang pernah disimpan di basis data lokal.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    df = pd.DataFrame(rows)[
        ["created_at", "file_name", "pe_format", "risk_tier", "risk_score", "sha256", "model_version"]
    ]
    df["risk_score"] = df["risk_score"].map(lambda x: f"{float(x) * 100:.1f}%")
    st.dataframe(df, use_container_width=True, hide_index=True)

    if st.button("Hapus Semua Riwayat Lokal"):
        clear_history()
        st.rerun()


def _run_evaluation_tab() -> None:
    st.markdown("**Ringkasan Evaluasi Model pada Data Uji Temporal (EMBER2024)**")
    eval_path = MODELS_DIR / "eval_summary.json"
    if not eval_path.is_file():
        st.markdown(
            """
            <div class="appsentry-well">
              <div class="appsentry-bay-label">Hasil Evaluasi Belum Tersedia</div>
              <p>Jalankan Notebook 04 di Google Colab Ultra pada data uji temporal (Minggu 53-64), lalu salin berkas <code>eval_summary.json</code> ke folder <code>models/</code> untuk menampilkan perbandingan metrik nyata di halaman ini.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    summary = json.loads(eval_path.read_text(encoding="utf-8"))
    st.caption(f"Dataset: {summary.get('dataset', '-')} | Total sampel uji: {summary.get('test_samples', '-')}")
    models_df = pd.DataFrame(summary.get("models", []))
    if not models_df.empty:
        st.dataframe(models_df, use_container_width=True, hide_index=True)
    ablation = summary.get("ablation", [])
    if ablation:
        st.markdown("**Eksperimen Ablation Kelompok Fitur**")
        st.dataframe(pd.DataFrame(ablation), use_container_width=True, hide_index=True)


def _run_about_tab() -> None:
    st.markdown(
        f"""
        <div class="appsentry-bay">
          <div class="appsentry-bay-label">Tentang {APP_NAME} (v{APP_VERSION})</div>
          <p>AppSentry membantu pengguna Windows nonteknis dan pelaku UMKM memeriksa risiko berkas instalasi (.exe dan .dll) secara lokal sebelum pemasangan, mendukung SDG 9 terkait hambatan adopsi teknologi pada UMKM.</p>
          <p><strong>Privasi dan Keamanan:</strong> Ekstraksi fitur berjalan statis di dalam subprocess terisolasi tanpa mengeksekusi berkas, tanpa akses jaringan keluar, dan tanpa mengirim sampel ke cloud atau API AI eksternal.</p>
          <p><strong>Etika dan Batasan:</strong> False negative berisiko meloloskan berkas berbahaya, sedangkan false positive dapat menandai aplikasi kecil yang sah namun belum memiliki tanda tangan digital resmi. Analisis statis juga terbatas pada berkas yang mengalami packing atau obfuscation.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="appsentry-disclaimer"><strong>Batasan Analisis:</strong> {html.escape(DISCLAIMER_ID)}</div>',
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title=f"{APP_NAME} - Pemindai Statis PE Lokal",
        layout="wide",
    )
    inject_styles()

    st.markdown(
        f"""
        <div class="appsentry-masthead">
          <div class="appsentry-masthead-kicker">APPSENTRY v{APP_VERSION} // PEMINDAI STATIS PE LOKAL</div>
          <div class="appsentry-masthead-title">Deteksi Risiko Malware Windows dengan Penjelasan Bahasa Indonesia</div>
          <p class="appsentry-masthead-sub">Pemeriksaan statis offline untuk berkas .exe dan .dll bagi pengguna nonteknis dan UMKM.</p>
        </div>
        """,
        unsafe_allow_html=True,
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
