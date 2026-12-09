"""Deterministic local Bahasa Indonesia explanation generator (zero external LLM APIs)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from appsentry.config import DISCLAIMER_ID
from appsentry.feature_groups import GROUP_META_BY_KEY


@dataclass(frozen=True)
class IndicatorRow:
    """Single factual indicator row displayed in UI and PDF/HTML reports."""

    no: int
    indicator: str
    description: str


@dataclass(frozen=True)
class ExplanationReport:
    """Human-readable Bahasa Indonesia explanation for non-technical UMKM users."""

    summary_id: str
    action_guidance_id: str
    indicators: list[IndicatorRow]
    top_shap_groups: list[tuple[str, str, float]]
    disclaimer_id: str


def build_indicators(evidence: dict[str, Any], grouped_shap: dict[str, float]) -> list[IndicatorRow]:
    """Build factual PE evidence rows grounded in static parsing + TreeSHAP."""
    rows: list[IndicatorRow] = []

    flagged = evidence.get("flagged_apis") or []
    if flagged:
        preview = ", ".join(str(x) for x in flagged[:4])
        rows.append(IndicatorRow(1, "Impor API Sensitif", f"Memanggil fungsi sistem sensitif: {preview}"))
    else:
        rows.append(IndicatorRow(1, "Impor API Sistem", f"Total {int(evidence.get('total_imports', 0))} fungsi impor terdeteksi"))

    max_ent = float(evidence.get("max_section_entropy", 0.0) or 0.0)
    hi_secs = evidence.get("high_entropy_sections") or []
    if hi_secs:
        rows.append(IndicatorRow(2, "Entropi Section Tinggi", f"Section padat/terkompresi: {', '.join(hi_secs[:3])}"))
    else:
        rows.append(IndicatorRow(2, "Entropi Section", f"Entropi maksimum section tercatat {max_ent:.2f} (normal)"))

    unusual = evidence.get("unusual_sections") or []
    if unusual:
        rows.append(IndicatorRow(3, "Struktur Section Tidak Lazim", f"Nama section nonstandar: {', '.join(unusual[:4])}"))
    else:
        rows.append(IndicatorRow(3, "Struktur Section PE", "Nama section mengikuti standar umum Windows"))

    has_sig = bool(evidence.get("has_authenticode", False))
    rows.append(
        IndicatorRow(
            4,
            "Tanda Tangan Digital",
            "Memiliki sertifikat Authenticode" if has_sig else "Tidak memiliki tanda tangan digital resmi (unsigned)",
        )
    )

    warn_cnt = int(evidence.get("pe_warnings_count", 0) or 0)
    top_pos = sorted(grouped_shap.items(), key=lambda kv: kv[1], reverse=True)
    top_label = GROUP_META_BY_KEY.get(top_pos[0][0]).label_id if top_pos and top_pos[0][0] in GROUP_META_BY_KEY else "Fitur ML"
    if warn_cnt > 0:
        rows.append(IndicatorRow(5, "Peringatan Format PE", f"Ditemukan {warn_cnt} peringatan parsing header; kontributor utama model: {top_label}"))
    else:
        rows.append(IndicatorRow(5, "Kontributor Utama Model", f"Kelompok fitur paling berpengaruh: {top_label}"))

    return rows


def generate_indonesian_explanation(
    risk_tier: str,
    risk_score: float,
    grouped_shap: dict[str, float],
    evidence: dict[str, Any],
) -> ExplanationReport:
    """Generate plain Bahasa Indonesia summary and UMKM action guidance locally."""
    sorted_groups = sorted(grouped_shap.items(), key=lambda kv: abs(kv[1]), reverse=True)
    top_shap: list[tuple[str, str, float]] = []
    for key, val in sorted_groups[:5]:
        meta = GROUP_META_BY_KEY.get(key)
        label = meta.label_id if meta else key
        top_shap.append((key, label, float(val)))

    pct = risk_score * 100.0
    pos_drivers = [
        GROUP_META_BY_KEY[k].label_id
        for k, v in sorted(grouped_shap.items(), key=lambda kv: kv[1], reverse=True)
        if v > 0 and k in GROUP_META_BY_KEY
    ][:2]
    driver_txt = " dan ".join(pos_drivers) if pos_drivers else "kombinasi pola struktur PE"

    has_sig = bool(evidence.get("has_authenticode", False))
    max_ent = float(evidence.get("max_section_entropy", 0.0) or 0.0)

    if risk_tier == "RISIKO TINGGI":
        summary = (
            f"Berkas ini mendapat estimasi skor risiko {pct:.1f}% (Risiko Tinggi). "
            f"Model mendeteksi kesamaan pola statis dengan sampel berbahaya, terutama pada aspek {driver_txt}."
        )
        if not has_sig:
            summary += " Berkas ini juga belum memiliki tanda tangan digital resmi."
        if max_ent >= 7.2:
            summary += f" Entropi section mencapai {max_ent:.2f}, yang kerap muncul pada berkas terkompresi atau terenkripsi."
        guidance = (
            "Saran tindakan: Jangan langsung memasang atau menjalankan berkas ini di komputer usaha. "
            "Unduh ulang hanya dari situs resmi pengembang dan lakukan pemindaian tambahan dengan antivirus terpasang."
        )
    elif risk_tier == "RISIKO SEDANG":
        summary = (
            f"Berkas ini mendapat estimasi skor risiko {pct:.1f}% (Risiko Sedang). "
            f"Terdapat indikator campuran pada aspek {driver_txt}, yang bisa muncul pada aplikasi pihak ketiga yang belum bertanda tangan digital."
        )
        guidance = (
            "Saran tindakan: Periksa ulang keaslian sumber unduhan dan nama penerbit sebelum instalasi. "
            "Jika berasal dari pengembang kecil atau aplikasi kasir internal, pastikan berkas benar-benar dikirim oleh pihak resmi."
        )
    else:
        summary = (
            f"Berkas ini mendapat estimasi skor risiko {pct:.1f}% (Risiko Rendah). "
            "Karakteristik statis berkas cenderung menyerupai aplikasi Windows yang aman pada data pelatihan."
        )
        guidance = (
            "Saran tindakan: Risiko statis tergolong rendah, namun tetap pastikan berkas berasal dari sumber terpercaya "
            "dan pertahankan pembaruan sistem keamanan Windows Anda."
        )

    return ExplanationReport(
        summary_id=summary,
        action_guidance_id=guidance,
        indicators=build_indicators(evidence, grouped_shap),
        top_shap_groups=top_shap,
        disclaimer_id=DISCLAIMER_ID,
    )
