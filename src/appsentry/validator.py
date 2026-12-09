"""Safe input validation for uploaded Windows PE (.exe / .dll) files."""

from __future__ import annotations

import hashlib
import struct
from dataclasses import dataclass
from pathlib import Path

from appsentry.config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_BYTES


@dataclass(frozen=True)
class ValidationResult:
    """Outcome of static pre-extraction validation."""

    valid: bool
    error_message: str
    file_name: str
    file_size: int
    sha256: str
    pe_format: str


def validate_pe_bytes(data: bytes, file_name: str) -> ValidationResult:
    """Validate extension, size limit, MZ/PE headers, and compute SHA-256 without executing."""
    clean_name = Path(file_name).name or "unknown.bin"
    ext = Path(clean_name).suffix.lower()
    size = len(data)
    digest = hashlib.sha256(data).hexdigest() if size > 0 else ""

    if ext not in ALLOWED_EXTENSIONS:
        return ValidationResult(
            valid=False,
            error_message="Ekstensi berkas harus .exe atau .dll.",
            file_name=clean_name,
            file_size=size,
            sha256=digest,
            pe_format="Tidak dikenal",
        )

    if size == 0:
        return ValidationResult(
            valid=False,
            error_message="Berkas kosong dan tidak dapat dianalisis.",
            file_name=clean_name,
            file_size=0,
            sha256="",
            pe_format="Tidak valid",
        )

    if size > MAX_FILE_SIZE_BYTES:
        max_mb = MAX_FILE_SIZE_BYTES // (1024 * 1024)
        return ValidationResult(
            valid=False,
            error_message=f"Ukuran berkas melebihi batas maksimum {max_mb} MB.",
            file_name=clean_name,
            file_size=size,
            sha256=digest,
            pe_format="Terlalu besar",
        )

    if size < 64 or data[:2] != b"MZ":
        return ValidationResult(
            valid=False,
            error_message="Berkas bukan format Windows PE (.exe/.dll) yang valid (header MZ tidak ditemukan).",
            file_name=clean_name,
            file_size=size,
            sha256=digest,
            pe_format="Bukan PE",
        )

    e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
    if e_lfanew + 26 > size or data[e_lfanew : e_lfanew + 4] != b"PE\x00\x00":
        return ValidationResult(
            valid=False,
            error_message="Struktur header PE rusak atau tidak lengkap.",
            file_name=clean_name,
            file_size=size,
            sha256=digest,
            pe_format="PE Tidak Valid",
        )

    opt_magic = struct.unpack_from("<H", data, e_lfanew + 24)[0]
    if opt_magic == 0x10B:
        pe_format = "PE32 (Win32)"
    elif opt_magic == 0x20B:
        pe_format = "PE32+ (Win64)"
    else:
        return ValidationResult(
            valid=False,
            error_message="Arsitektur header opsional PE tidak dikenali.",
            file_name=clean_name,
            file_size=size,
            sha256=digest,
            pe_format="PE Tidak Dikenal",
        )

    return ValidationResult(
        valid=True,
        error_message="",
        file_name=clean_name,
        file_size=size,
        sha256=digest,
        pe_format=pe_format,
    )
