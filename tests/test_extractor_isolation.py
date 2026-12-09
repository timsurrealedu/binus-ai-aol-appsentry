"""Tests for isolated subprocess extraction, timeout, cleanup, and thrember parity."""

from __future__ import annotations

import glob
import os
import socket
import struct
import tempfile
import thrember
import numpy as np

from appsentry.config import FEATURE_DIM
from appsentry.extractor import extract_features_isolated
from appsentry.extractor_worker import _disable_outbound_network
from appsentry.feature_groups import resolve_group_slices


def _make_minimal_pe_with_section() -> bytes:
    """Construct a minimal valid PE32 buffer with 1 section header for pefile."""
    buf = bytearray(1024)
    buf[0:2] = b"MZ"
    e_lfanew = 0x80
    struct.pack_into("<I", buf, 0x3C, e_lfanew)
    buf[e_lfanew : e_lfanew + 4] = b"PE\x00\x00"
    # COFF header: Machine=x86, NumberOfSections=1, SizeOfOptionalHeader=224
    struct.pack_into("<HHIIIHH", buf, e_lfanew + 4, 0x014C, 1, 0, 0, 0, 224, 0x0102)
    # Optional header magic = PE32 (0x10B)
    opt_off = e_lfanew + 24
    struct.pack_into("<H", buf, opt_off, 0x010B)
    # Section header immediately after optional header (224 bytes)
    sec_off = opt_off + 224
    buf[sec_off : sec_off + 8] = b".text\x00\x00\x00"
    struct.pack_into("<IIII", buf, sec_off + 8, 0x100, 0x1000, 0x200, 0x200)
    buf[0x200:0x400] = b"\x90" * 0x200
    return bytes(buf)


def test_corrupt_pe_returns_tidak_dapat_dianalisis_and_cleans_temp() -> None:
    before = set(glob.glob(os.path.join(tempfile.gettempdir(), "appsentry_*")))
    res = extract_features_isolated(b"not a valid pe binary", "corrupt.exe")
    after = set(glob.glob(os.path.join(tempfile.gettempdir(), "appsentry_*")))
    assert res.ok is False
    assert res.status == "Tidak dapat dianalisis"
    assert before == after


def test_timeout_returns_tidak_dapat_dianalisis() -> None:
    # Force an immediate 0-second timeout to verify subprocess timeout handling
    res = extract_features_isolated(b"MZ" + b"\x00" * 128, "slow.exe", timeout_seconds=0)
    assert res.ok is False
    assert res.status == "Tidak dapat dianalisis"


def test_worker_disables_outbound_sockets() -> None:
    orig_socket = socket.socket
    try:
        _disable_outbound_network()
        try:
            socket.socket()
            raise AssertionError("Socket creation should have been blocked")
        except PermissionError:
            pass
    finally:
        socket.socket = orig_socket


def test_thrember_feature_extractor_parity_and_slices() -> None:
    pe_bytes = _make_minimal_pe_with_section()
    ext = thrember.PEFeatureExtractor()
    slices = resolve_group_slices(extractor=ext)
    assert sum(e - s for s, e in slices.values()) == FEATURE_DIM

    res = extract_features_isolated(pe_bytes, "minimal_clean.exe")
    assert res.ok is True
    assert res.feature_vector is not None
    assert res.feature_vector.shape == (FEATURE_DIM,)
    assert res.feature_vector.dtype == np.float32
    assert np.isfinite(res.feature_vector).all()

    direct_vec = ext.feature_vector(pe_bytes)
    assert np.allclose(res.feature_vector, direct_vec, atol=1e-6)
