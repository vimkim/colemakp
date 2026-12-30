#!/usr/bin/env python3
"""Verify compiled Windows KbdLayerDescriptor DLLs against spec/colemakp.json."""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wintypes
import json
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC_PATH = ROOT / "spec" / "colemakp.json"
WIN_DIR = Path(__file__).resolve().parent


def get_pe_info(path: Path) -> dict:
    data = path.read_bytes()
    pe_off = struct.unpack_from("<I", data, 0x3C)[0]
    if data[pe_off : pe_off + 4] != b"PE\x00\x00":
        raise ValueError(f"{path}: invalid PE signature")
    coff = pe_off + 4
    num_sec = struct.unpack_from("<H", data, coff + 2)[0]
    opt_size = struct.unpack_from("<H", data, coff + 16)[0]
    opt_off = coff + 20
    magic = struct.unpack_from("<H", data, opt_off)[0]
    if magic == 0x20B:
        exp_dir_off = opt_off + 112
    elif magic == 0x10B:
        exp_dir_off = opt_off + 96
    else:
        raise ValueError(f"{path}: unexpected PE magic {magic:#x}")

    checksum = struct.unpack_from("<I", data, opt_off + 64)[0]
    subsystem = struct.unpack_from("<H", data, opt_off + 68)[0]
    exp_rva, exp_size = struct.unpack_from("<II", data, exp_dir_off)

    sec_off = opt_off + opt_size
    sections = []
    section_names: list[str] = []
    for i in range(num_sec):
        s = sec_off + i * 40
        sec_name = data[s : s + 8].rstrip(b"\x00").decode("ascii", "replace")
        vsize, va, raw_size, raw_ptr = struct.unpack_from("<IIII", data, s + 8)
        sections.append((va, vsize, raw_ptr, raw_size))
        section_names.append(sec_name)

    def rva_to_off(rva: int) -> int:
        for va, vsize, raw_ptr, raw_size in sections:
            if va <= rva < va + max(vsize, raw_size):
                return raw_ptr + (rva - va)
        raise ValueError(f"RVA {rva:#x} not in sections")

    names: set[str] = set()
    if exp_rva != 0 and exp_size != 0:
        exp_off = rva_to_off(exp_rva)
        num_names = struct.unpack_from("<I", data, exp_off + 24)[0]
        names_rva = struct.unpack_from("<I", data, exp_off + 32)[0]
        names_off = rva_to_off(names_rva)
        for i in range(num_names):
            nrva = struct.unpack_from("<I", data, names_off + i * 4)[0]
            noff = rva_to_off(nrva)
            end = data.index(b"\x00", noff)
            names.add(data[noff:end].decode("ascii"))
    return {
        "exports": names,
        "subsystem": subsystem,
        "checksum": checksum,
        "sections": section_names,
    }


def verify_pe_native(path: Path) -> set[str]:
    info = get_pe_info(path)
    if "KbdLayerDescriptor" not in info["exports"]:
        raise AssertionError(f"{path} missing KbdLayerDescriptor export ({info['exports']})")
    if info["subsystem"] != 1:
        raise AssertionError(
            f"{path} PE Subsystem must be 1 (IMAGE_SUBSYSTEM_NATIVE), got {info['subsystem']}"
        )
    if info["checksum"] == 0:
        raise AssertionError(f"{path} PE CheckSum must be non-zero (/RELEASE)")
    if ".data" not in info["sections"]:
        raise AssertionError(f"{path} missing .data section ({info['sections']})")
    return info["exports"]


if os.name == "nt":
    class VK_TO_WCHAR_TABLE(ctypes.Structure):
        _fields_ = [
            ("pVkToWchars", ctypes.c_void_p),
            ("nModifications", ctypes.c_ubyte),
            ("cbSize", ctypes.c_ubyte),
        ]

    class KBDTABLES(ctypes.Structure):
        _fields_ = [
            ("pCharModifiers", ctypes.c_void_p),
            ("pVkToWcharTable", ctypes.POINTER(VK_TO_WCHAR_TABLE)),
            ("pDeadKey", ctypes.c_void_p),
            ("pKeyNames", ctypes.c_void_p),
            ("pKeyNamesExt", ctypes.c_void_p),
            ("pKeyNamesDead", ctypes.c_void_p),
            ("pusVSCtoVK", ctypes.POINTER(ctypes.c_ushort)),
            ("bMaxVSCtoVK", ctypes.c_ubyte),
            ("pVSCtoVK_E0", ctypes.c_void_p),
            ("pVSCtoVK_E1", ctypes.c_void_p),
            ("fLocaleFlags", ctypes.c_uint32),
            ("nLgMax", ctypes.c_ubyte),
            ("cbLgEntry", ctypes.c_ubyte),
            ("pLigature", ctypes.c_void_p),
            ("dwType", ctypes.c_uint32),
            ("dwSubType", ctypes.c_uint32),
        ]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.LoadLibraryExW.argtypes = [wintypes.LPCWSTR, wintypes.HANDLE, wintypes.DWORD]
    kernel32.LoadLibraryExW.restype = wintypes.HMODULE
    kernel32.GetProcAddress.argtypes = [wintypes.HMODULE, ctypes.c_char_p]
    kernel32.GetProcAddress.restype = ctypes.c_void_p
    kernel32.FreeLibrary.argtypes = [wintypes.HMODULE]
    kernel32.FreeLibrary.restype = wintypes.BOOL


def verify_x64_runtime(dll_path: Path, spec: dict, capslock_to_backspace: bool) -> None:
    if os.name != "nt":
        raise RuntimeError("Runtime DLL verification requires Windows")

    DONT_RESOLVE_DLL_REFERENCES = 0x00000001
    hmod = kernel32.LoadLibraryExW(str(dll_path.resolve()), None, DONT_RESOLVE_DLL_REFERENCES)
    if not hmod:
        raise ctypes.WinError(ctypes.get_last_error())

    try:
        addr = kernel32.GetProcAddress(hmod, b"KbdLayerDescriptor")
        if not addr:
            raise AssertionError(f"{dll_path.name}: KbdLayerDescriptor export not found")
        fn = ctypes.CFUNCTYPE(ctypes.POINTER(KBDTABLES))(addr)
        kbd = fn().contents

        if kbd.fLocaleFlags & 0x00000001:
            raise AssertionError(f"{dll_path.name}: KLLF_ALTGR must not be set (fLocaleFlags={kbd.fLocaleFlags:#x})")

        if (kbd.fLocaleFlags >> 16) != 1:
            raise AssertionError(
                f"{dll_path.name}: KBD_VERSION in fLocaleFlags high word must be 1 (fLocaleFlags={kbd.fLocaleFlags:#x})"
            )

        if kbd.bMaxVSCtoVK <= 0x3A:
            raise AssertionError(f"{dll_path.name}: bMaxVSCtoVK={kbd.bMaxVSCtoVK} too small")

        caps_vk = kbd.pusVSCtoVK[0x3A] & 0xFF
        expected_caps_vk = 0x08 if capslock_to_backspace else 0x14
        if caps_vk != expected_caps_vk:
            raise AssertionError(
                f"{dll_path.name}: CapsLock scancode 0x3a mapped to {caps_vk:#x}, expected {expected_caps_vk:#x}"
            )

        vk_map: dict[int, tuple[int, str, str]] = {}
        idx = 0
        while True:
            tbl = kbd.pVkToWcharTable[idx]
            if not tbl.pVkToWchars:
                break
            if tbl.nModifications >= 2:
                ptr = tbl.pVkToWchars
                while True:
                    vk = ctypes.c_ubyte.from_address(ptr).value
                    attr = ctypes.c_ubyte.from_address(ptr + 1).value
                    if vk == 0:
                        break
                    w0 = ctypes.c_ushort.from_address(ptr + 2).value
                    w1 = ctypes.c_ushort.from_address(ptr + 4).value
                    vk_map[vk] = (attr, chr(w0), chr(w1))
                    ptr += tbl.cbSize
            idx += 1

        for key in spec["keys"]:
            sc = int(key["scancode"], 16)
            vk = kbd.pusVSCtoVK[sc] & 0xFF
            if vk not in vk_map:
                raise AssertionError(f"{dll_path.name}: {key['code']} (sc={sc:#x}, vk={vk:#x}) missing from pVkToWcharTable")
            attr, actual_base, actual_shift = vk_map[vk]
            exp_base = key["colemakp"]["base"]
            exp_shift = key["colemakp"]["shift"]
            if (actual_base, actual_shift) != (exp_base, exp_shift):
                raise AssertionError(
                    f"{dll_path.name}: {key['code']} got {(actual_base, actual_shift)}, expected {(exp_base, exp_shift)}"
                )
            is_alpha = exp_base.isalpha() and exp_shift == exp_base.upper()
            expected_caplok = 0x01 if is_alpha else 0x00
            if (attr & 0x01) != expected_caplok:
                raise AssertionError(
                    f"{dll_path.name}: {key['code']} CAPLOK={attr & 0x01:#x}, expected {expected_caplok:#x}"
                )

        print(
            f"OK: {dll_path.name} KbdLayerDescriptor verified "
            f"(47/47 keys, CAPLOK on 26 letters, AltGr=off, CapsLock_VK={caps_vk:#x})"
        )
    finally:
        kernel32.FreeLibrary(hmod)


def main() -> int:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    dist_x64 = WIN_DIR / "dist" / "x64"
    dist_wow64 = WIN_DIR / "dist" / "wow64"

    variants = [
        ("colemakp.dll", False),
        ("colemakp_caps_bksp.dll", True),
    ]

    for dll_name, caps_bksp in variants:
        x64_path = dist_x64 / dll_name
        if not x64_path.exists():
            print(f"FAIL: missing {x64_path}", file=sys.stderr)
            return 1
        exports = verify_pe_native(x64_path)
        print(f"OK: x64/{dll_name} PE native (subsystem=1, checksum!=0, .data) exports {sorted(exports)}")
        verify_x64_runtime(x64_path, spec, caps_bksp)

        wow64_path = dist_wow64 / dll_name
        if wow64_path.exists():
            w_exports = verify_pe_native(wow64_path)
            print(f"OK: wow64/{dll_name} PE native (subsystem=1, checksum!=0, .data) exports {sorted(w_exports)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
