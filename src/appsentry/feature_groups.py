"""EMBER2024 Feature Version 3 group definitions and TreeSHAP aggregation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from appsentry.config import FEATURE_DIM


@dataclass(frozen=True)
class FeatureGroupMeta:
    """Human-readable metadata for one thrember feature group."""

    key: str
    label_id: str
    description_id: str
    default_dim: int


# Canonical EMBER2024 PEFeatureExtractor order (total = 2,568 dimensions)
FEATURE_GROUPS: tuple[FeatureGroupMeta, ...] = (
    FeatureGroupMeta("general", "Informasi Umum Berkas", "Ukuran berkas dan ringkasan struktur dasar PE", 7),
    FeatureGroupMeta("histogram", "Distribusi Byte", "Sebaran frekuensi nilai byte 0-255 pada berkas", 256),
    FeatureGroupMeta("byteentropy", "Entropi Byte Lokal", "Pola keacakan byte yang sering terkait kompresi atau enkripsi", 256),
    FeatureGroupMeta("strings", "Statistik Teks & String", "Jumlah, panjang, dan pola teks yang dapat dibaca di dalam berkas", 177),
    FeatureGroupMeta("header", "Header PE (COFF & Optional)", "Metadata kompilasi, arsitektur target, dan flag sistem", 74),
    FeatureGroupMeta("section", "Struktur & Entropi Section", "Nama, ukuran, izin akses, dan tingkat entropi tiap bagian berkas", 224),
    FeatureGroupMeta("imports", "Impor Pustaka & API", "Daftar fungsi sistem Windows (DLL/API) yang dipanggil program", 1282),
    FeatureGroupMeta("exports", "Fungsi Ekspor", "Jumlah dan karakteristik fungsi yang diekspos oleh berkas DLL/EXE", 129),
    FeatureGroupMeta("datadirectories", "Direktori Data PE", "Tabel direktori internal seperti resource, relokasi, dan debug", 34),
    FeatureGroupMeta("richheader", "Rich Header Kompilator", "Jejak informasi perangkat lunak kompilator dan linker", 33),
    FeatureGroupMeta("authenticode", "Tanda Tangan Digital (Authenticode)", "Status keberadaan dan validitas sertifikat penerbit resmi", 8),
    FeatureGroupMeta("pefilewarnings", "Peringatan Parsing Format PE", "Anomali atau ketidaksesuaian struktur header saat pembacaan statis", 88),
)

GROUP_META_BY_KEY: dict[str, FeatureGroupMeta] = {g.key: g for g in FEATURE_GROUPS}


def default_group_slices() -> dict[str, tuple[int, int]]:
    """Return fallback [start, end) slices if extractor/metadata slices are absent."""
    slices: dict[str, tuple[int, int]] = {}
    offset = 0
    for g in FEATURE_GROUPS:
        slices[g.key] = (offset, offset + g.default_dim)
        offset += g.default_dim
    # Pad any minor version difference onto last group only if needed
    return slices


def resolve_group_slices(
    extractor: Any | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, tuple[int, int]]:
    """Resolve exact [start, end) feature slices from live extractor or model metadata."""
    if extractor is not None and hasattr(extractor, "features"):
        slices: dict[str, tuple[int, int]] = {}
        offset = 0
        for fe in extractor.features:
            dim = int(fe.dim)
            slices[str(fe.name)] = (offset, offset + dim)
            offset += dim
        if offset == FEATURE_DIM:
            return slices

    if metadata and isinstance(metadata.get("group_slices"), dict):
        parsed: dict[str, tuple[int, int]] = {}
        for k, bounds in metadata["group_slices"].items():
            if isinstance(bounds, (list, tuple)) and len(bounds) == 2:
                parsed[str(k)] = (int(bounds[0]), int(bounds[1]))
        if parsed and sum(e - s for s, e in parsed.values()) == FEATURE_DIM:
            return parsed

    return default_group_slices()


def aggregate_shap_by_group(
    contrib_row: np.ndarray,
    group_slices: dict[str, tuple[int, int]],
) -> tuple[dict[str, float], float]:
    """Sum 2,568 per-feature TreeSHAP values into human-readable feature groups."""
    arr = np.asarray(contrib_row, dtype=np.float64).ravel()
    if arr.shape[0] != FEATURE_DIM + 1:
        raise ValueError(f"Expected {FEATURE_DIM + 1} TreeSHAP values, got {arr.shape[0]}")

    shap_vals = arr[:FEATURE_DIM]
    base_value = float(arr[FEATURE_DIM])
    grouped: dict[str, float] = {}
    for key, (start, end) in group_slices.items():
        grouped[key] = float(shap_vals[start:end].sum())
    return grouped, base_value
