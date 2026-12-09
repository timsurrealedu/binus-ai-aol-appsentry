"""Tests for PE input validation (extension, size, MZ/PE headers, SHA-256)."""

from __future__ import annotations

import hashlib
import struct

from appsentry.config import MAX_FILE_SIZE_BYTES
from appsentry.validator import validate_pe_bytes


def _make_minimal_pe(pe32_plus: bool = False) -> bytes:
    """Build a minimal synthetic MZ + PE header buffer (no executable code)."""
    buf = bytearray(256)
    buf[0:2] = b"MZ"
    e_lfanew = 0x80
    struct.pack_into("<I", buf, 0x3C, e_lfanew)
    buf[e_lfanew : e_lfanew + 4] = b"PE\x00\x00"
    magic = 0x20B if pe32_plus else 0x10B
    struct.pack_into("<H", buf, e_lfanew + 24, magic)
    return bytes(buf)


def test_valid_pe32_and_pe32_plus() -> None:
    pe32 = _make_minimal_pe(pe32_plus=False)
    res32 = validate_pe_bytes(pe32, "kasir.exe")
    assert res32.valid is True
    assert res32.pe_format == "PE32 (Win32)"
    assert res32.sha256 == hashlib.sha256(pe32).hexdigest()

    pe64 = _make_minimal_pe(pe32_plus=True)
    res64 = validate_pe_bytes(pe64, "helper.dll")
    assert res64.valid is True
    assert res64.pe_format == "PE32+ (Win64)"


def test_rejects_wrong_extension_empty_and_non_pe() -> None:
    assert validate_pe_bytes(b"MZ" + b"\x00" * 100, "notes.txt").valid is False
    assert validate_pe_bytes(b"", "empty.exe").valid is False
    assert validate_pe_bytes(b"NOT_A_PE_FILE" * 10, "fake.exe").valid is False


def test_rejects_oversized_file() -> None:
    oversized = b"MZ" + b"\x00" * MAX_FILE_SIZE_BYTES
    res = validate_pe_bytes(oversized, "huge.exe")
    assert res.valid is False
    assert "50 MB" in res.error_message
