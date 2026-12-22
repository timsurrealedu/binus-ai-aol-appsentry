"""Isolated subprocess worker that extracts EMBER2024 static PE features.

Runs with outbound network sockets disabled and read-only byte access.
"""

from __future__ import annotations

import json
import socket
import sys
from pathlib import Path
from typing import Any

from appsentry.feature_groups import resolve_group_slices
from appsentry.validator import validate_pe_bytes

STANDARD_SECTION_NAMES = {".text", ".rdata", ".data", ".pdata", ".rsrc", ".reloc", ".idata", ".bss", ".edata"}
SUSPICIOUS_API_KEYWORDS = (
    "VirtualAlloc",
    "VirtualProtect",
    "WriteProcessMemory",
    "CreateRemoteThread",
    "ShellExecute",
    "WinExec",
    "URLDownloadToFile",
    "InternetOpen",
    "RegSetValue",
    "IsDebuggerPresent",
    "CryptEncrypt",
)


def _disable_outbound_network() -> None:
    """Prevent any accidental outbound socket creation during static parsing."""

    class _BlockedSocket:
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            raise PermissionError("Akses jaringan keluar dinonaktifkan selama ekstraksi statis.")

    socket.socket = _BlockedSocket  # type: ignore[misc]
    if hasattr(socket, "create_connection"):
        def _blocked_conn(*args: Any, **kwargs: Any) -> Any:
            raise PermissionError("Akses jaringan keluar dinonaktifkan selama ekstraksi statis.")

        socket.create_connection = _blocked_conn  # type: ignore[assignment]


def _apply_resource_limits() -> None:
    """Apply conservative CPU and memory bounds on POSIX systems."""
    try:
        import resource

        mem_limit = 4 * 1024 * 1024 * 1024  # 4 GB virtual address cap for large PE arrays
        resource.setrlimit(resource.RLIMIT_AS, (mem_limit, mem_limit))
        resource.setrlimit(resource.RLIMIT_CPU, (25, 25))
    except Exception:
        pass


def summarize_raw_evidence(raw_features: dict[str, Any]) -> dict[str, Any]:
    """Extract concise factual PE indicators from thrember raw_features."""
    sections = raw_features.get("section", {}).get("sections", []) or []
    max_entropy = 0.0
    high_entropy_sections: list[str] = []
    unusual_sections: list[str] = []

    for sec in sections:
        name = str(sec.get("name", "")).strip("\x00 ")
        ent = float(sec.get("entropy", 0.0) or 0.0)
        if ent > max_entropy:
            max_entropy = ent
        if ent >= 7.2:
            high_entropy_sections.append(f"{name or '(tanpa nama)'} ({ent:.2f})")
        if name and name.lower() not in STANDARD_SECTION_NAMES:
            unusual_sections.append(name)

    imports = raw_features.get("imports", {}) or {}
    flagged_apis: list[str] = []
    total_imports = 0
    for dll_funcs in imports.values():
        if isinstance(dll_funcs, list):
            total_imports += len(dll_funcs)
            for fn in dll_funcs:
                fn_str = str(fn)
                if any(kw.lower() in fn_str.lower() for kw in SUSPICIOUS_API_KEYWORDS):
                    flagged_apis.append(fn_str)

    auth = raw_features.get("authenticode", {}) or {}
    has_signature = bool(auth.get("num_certs", 0) or auth.get("certs_present", 0))

    warnings = raw_features.get("pefilewarnings", []) or []
    return {
        "max_section_entropy": round(max_entropy, 3),
        "high_entropy_sections": high_entropy_sections[:5],
        "unusual_sections": unusual_sections[:6],
        "total_imports": total_imports,
        "flagged_apis": sorted(set(flagged_apis))[:8],
        "has_authenticode": has_signature,
        "pe_warnings_count": len(warnings) if isinstance(warnings, list) else int(warnings or 0),
    }


def main(argv: list[str]) -> int:
    _disable_outbound_network()
    _apply_resource_limits()

    if len(argv) != 2:
        print(json.dumps({"ok": False, "error": "Argumen berkas tidak valid."}))
        return 2

    target = Path(argv[1])
    if not target.is_file():
        print(json.dumps({"ok": False, "error": "Berkas sementara tidak ditemukan."}))
        return 2

    try:
        import thrember
    except ImportError as exc:
        print(json.dumps({"ok": False, "error": f"Pustaka thrember belum terpasang: {exc}"}))
        return 3

    try:
        bytez = target.read_bytes()
        val = validate_pe_bytes(bytez, target.name)
        if not val.valid:
            print(json.dumps({"ok": False, "error": val.error_message}))
            return 1
        extractor = thrember.PEFeatureExtractor()
        raw = extractor.raw_features(bytez)
        vec = extractor.process_raw_features(raw)
        slices = {k: list(v) for k, v in resolve_group_slices(extractor=extractor).items()}
        payload = {
            "ok": True,
            "vector": [float(x) for x in vec.tolist()],
            "evidence": summarize_raw_evidence(raw),
            "group_slices": slices,
        }
        print(json.dumps(payload))
        return 0
    except Exception as exc:
        print(json.dumps({"ok": False, "error": f"Ekstraksi PE gagal: {exc}"}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
