"""Tests for cross-platform HTML (Jinja2) and PDF (fpdf2) report generation."""

from __future__ import annotations

from appsentry.config import DISCLAIMER_ID
from appsentry.explainer import IndicatorRow
from appsentry.report_gen import render_html_report, render_pdf_report


def test_html_and_pdf_reports_contain_key_fields() -> None:
    record = {
        "file_info": {
            "file_name": "kasir_test.exe",
            "file_size": 1048576,
            "pe_format": "PE32+ (Win64)",
            "sha256": "abc123def456",
        },
        "risk_tier": "RISIKO SEDANG",
        "risk_score": 0.54,
        "model_version": "LightGBM-Test",
        "is_demo": True,
        "summary_id": "Berkas memiliki indikator campuran.",
        "action_guidance_id": "Periksa sumber resmi penerbit.",
        "indicators": [IndicatorRow(1, "Tanda Tangan Digital", "Tidak bertanda tangan")],
        "top_shap_groups": [("authenticode", "Tanda Tangan Digital (Authenticode)", 0.42)],
        "disclaimer_id": DISCLAIMER_ID,
    }

    html_out = render_html_report(record)
    assert "kasir_test.exe" in html_out
    assert "abc123def456" in html_out
    assert "RISIKO SEDANG" in html_out
    assert "bukan jaminan keamanan" in html_out.lower()

    pdf_bytes = render_pdf_report(record)
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 800
