#!/usr/bin/env python3
"""Generate native Windows KbdLayerDescriptor C sources and .klc files from spec/colemakp.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC_PATH = ROOT / "spec" / "colemakp.json"
WIN_DIR = Path(__file__).resolve().parent
SRC_DIR = WIN_DIR / "src"
KLC_DIR = WIN_DIR / "klc"

# Windows Set-1 ScanCode -> Virtual-Key (matches Colemak / colemakp shortcut layout).
SCANCODE_TO_VK: dict[str, tuple[str, int]] = {
    "0x29": ("VK_OEM_3", 0xC0),
    "0x02": ("'1'", 0x31),
    "0x03": ("'2'", 0x32),
    "0x04": ("'3'", 0x33),
    "0x05": ("'4'", 0x34),
    "0x06": ("'5'", 0x35),
    "0x07": ("'6'", 0x36),
    "0x08": ("'7'", 0x37),
    "0x09": ("'8'", 0x38),
    "0x0a": ("'9'", 0x39),
    "0x0b": ("'0'", 0x30),
    "0x0c": ("VK_OEM_MINUS", 0xBD),
    "0x0d": ("VK_OEM_PLUS", 0xBB),
    "0x10": ("'Q'", 0x51),
    "0x11": ("'W'", 0x57),
    "0x12": ("'F'", 0x46),
    "0x13": ("'P'", 0x50),
    "0x14": ("'G'", 0x47),
    "0x15": ("'J'", 0x4A),
    "0x16": ("'L'", 0x4C),
    "0x17": ("'U'", 0x55),
    "0x18": ("'Y'", 0x59),
    "0x19": ("VK_OEM_1", 0xBA),
    "0x1a": ("VK_OEM_4", 0xDB),
    "0x1b": ("VK_OEM_6", 0xDD),
    "0x2b": ("VK_OEM_5", 0xDC),
    "0x1e": ("'A'", 0x41),
    "0x1f": ("'R'", 0x52),
    "0x20": ("'S'", 0x53),
    "0x21": ("'T'", 0x54),
    "0x22": ("'D'", 0x44),
    "0x23": ("'H'", 0x48),
    "0x24": ("'N'", 0x4E),
    "0x25": ("'E'", 0x45),
    "0x26": ("'I'", 0x49),
    "0x27": ("'O'", 0x4F),
    "0x28": ("VK_OEM_7", 0xDE),
    "0x2c": ("'Z'", 0x5A),
    "0x2d": ("'X'", 0x58),
    "0x2e": ("'C'", 0x43),
    "0x2f": ("'V'", 0x56),
    "0x30": ("'B'", 0x42),
    "0x31": ("'K'", 0x4B),
    "0x32": ("'M'", 0x4D),
    "0x33": ("VK_OEM_COMMA", 0xBC),
    "0x34": ("VK_OEM_PERIOD", 0xBE),
    "0x35": ("VK_OEM_2", 0xBF),
}

# Standard Ctrl output for ANSI-104 OEM keys (matches Windows US keyboard layout).
CTRL_OUTPUT_BY_VK: dict[int, int] = {
    0xDB: 0x001B,  # ESC
    0xDC: 0x001C,  # FS
    0xDD: 0x001D,  # GS
}

# Baseline 127-entry Set-1 ScanCode -> VK table (for non-47 system/numpad/F-keys).
BASE_VSC_TO_VK: list[int] = [
    0x00FF, 0x001B, 0x0031, 0x0032, 0x0033, 0x0034, 0x0035, 0x0036,
    0x0037, 0x0038, 0x0039, 0x0030, 0x00BD, 0x00BB, 0x0008, 0x0009,
    0x0051, 0x0057, 0x0045, 0x0052, 0x0054, 0x0059, 0x0055, 0x0049,
    0x004F, 0x0050, 0x00DB, 0x00DD, 0x000D, 0x00A2, 0x0041, 0x0053,
    0x0044, 0x0046, 0x0047, 0x0048, 0x004A, 0x004B, 0x004C, 0x00BA,
    0x00DE, 0x00C0, 0x00A0, 0x00DC, 0x005A, 0x0058, 0x0043, 0x0056,
    0x0042, 0x004E, 0x004D, 0x00BC, 0x00BE, 0x00BF, 0x01A1, 0x026A,
    0x00A4, 0x0020, 0x0014, 0x0070, 0x0071, 0x0072, 0x0073, 0x0074,
    0x0075, 0x0076, 0x0077, 0x0078, 0x0079, 0x0390, 0x0291, 0x0C24,
    0x0C26, 0x0C21, 0x006D, 0x0C25, 0x0C0C, 0x0C27, 0x006B, 0x0C23,
    0x0C28, 0x0C22, 0x0C2D, 0x0C2E, 0x002C, 0x00FF, 0x00E2, 0x007A,
    0x007B, 0x000C, 0x00EE, 0x00F1, 0x00EA, 0x00F9, 0x00F5, 0x00F3,
    0x00FF, 0x00FF, 0x00FB, 0x002F, 0x007C, 0x007D, 0x007E, 0x007F,
    0x0080, 0x0081, 0x0082, 0x0083, 0x0084, 0x0085, 0x0086, 0x00ED,
    0x00FF, 0x00E9, 0x00FF, 0x00C1, 0x00FF, 0x00FF, 0x0087, 0x00FF,
    0x00FF, 0x00FF, 0x00FF, 0x00EB, 0x0009, 0x00FF, 0x00C2,
]

KBD_ABI_H = """/* Generated from spec/colemakp.json — do not edit manually. */
#ifndef COLEMAKP_KBD_ABI_H
#define COLEMAKP_KBD_ABI_H

typedef unsigned char      BYTE;
typedef unsigned short     WORD;
typedef unsigned short     USHORT;
typedef unsigned short     WCHAR;
typedef unsigned int       DWORD;

#if defined(BUILD_WOW6432)
#define KBD_PTR(T) T * __ptr64
#else
#define KBD_PTR(T) T *
#endif

#define CAPLOK       0x01
#define WCH_NONE     0xF000
#define SHFT_INVALID 0x0F

#define VK_BACK      0x08
#define VK_TAB       0x09
#define VK_RETURN    0x0D
#define VK_SHIFT     0x10
#define VK_CONTROL   0x11
#define VK_MENU      0x12
#define VK_CAPITAL   0x14
#define VK_ESCAPE    0x1B
#define VK_SPACE     0x20
#define VK_CANCEL    0x03
#define VK_DECIMAL   0x6E
#define VK_ADD       0x6B
#define VK_SUBTRACT  0x6D
#define VK_MULTIPLY  0x6A
#define VK_DIVIDE    0x6F
#define VK_NUMPAD0   0x60
#define VK_NUMPAD1   0x61
#define VK_NUMPAD2   0x62
#define VK_NUMPAD3   0x63
#define VK_NUMPAD4   0x64
#define VK_NUMPAD5   0x65
#define VK_NUMPAD6   0x66
#define VK_NUMPAD7   0x67
#define VK_NUMPAD8   0x68
#define VK_NUMPAD9   0x69
#define VK_OEM_102   0xE2

#define KBDSHIFT     0x01
#define KBDCTRL      0x02
#define KBDALT       0x04

#define KBD_VERSION  1
#define KLLF_VERSION ((DWORD)KBD_VERSION << 16)

typedef struct _VK_TO_BIT {
    BYTE Vk;
    BYTE ModBits;
} VK_TO_BIT, *PVK_TO_BIT;

typedef struct _MODIFIERS {
    KBD_PTR(const VK_TO_BIT) pVkToBit;
    WORD wMaxModBits;
    BYTE ModNumber[4];
} MODIFIERS, *PMODIFIERS;

typedef struct _VK_TO_WCHARS1 {
    BYTE VirtualKey;
    BYTE Attributes;
    WCHAR wch[1];
} VK_TO_WCHARS1;

typedef struct _VK_TO_WCHARS2 {
    BYTE VirtualKey;
    BYTE Attributes;
    WCHAR wch[2];
} VK_TO_WCHARS2;

typedef struct _VK_TO_WCHARS3 {
    BYTE VirtualKey;
    BYTE Attributes;
    WCHAR wch[3];
} VK_TO_WCHARS3;

typedef struct _VK_TO_WCHAR_TABLE {
    KBD_PTR(const VK_TO_WCHARS1) pVkToWchars;
    BYTE nModifications;
    BYTE cbSize;
} VK_TO_WCHAR_TABLE;

typedef struct _VSC_VK {
    BYTE Vsc;
    USHORT Vk;
} VSC_VK;

typedef struct _VSC_LPWSTR {
    BYTE vsc;
    KBD_PTR(const WCHAR) pwsz;
} VSC_LPWSTR;

typedef struct _KBDTABLES {
    KBD_PTR(const MODIFIERS) pCharModifiers;
    KBD_PTR(const VK_TO_WCHAR_TABLE) pVkToWcharTable;
    KBD_PTR(const void) pDeadKey;
    KBD_PTR(const VSC_LPWSTR) pKeyNames;
    KBD_PTR(const VSC_LPWSTR) pKeyNamesExt;
    KBD_PTR(const void) pKeyNamesDead;
    KBD_PTR(const USHORT) pusVSCtoVK;
    BYTE bMaxVSCtoVK;
    KBD_PTR(const VSC_VK) pVSCtoVK_E0;
    KBD_PTR(const VSC_VK) pVSCtoVK_E1;
    DWORD fLocaleFlags;
    BYTE nLgMax;
    BYTE cbLgEntry;
    KBD_PTR(const void) pLigature;
    DWORD dwType;
    DWORD dwSubType;
} KBDTABLES, *PKBDTABLES;

#endif
"""

KBD_DEF = """LIBRARY
EXPORTS
    KbdLayerDescriptor
"""


def build_vsc_to_vk(spec: dict, capslock_to_backspace: bool) -> list[int]:
    table = list(BASE_VSC_TO_VK)
    for key in spec["keys"]:
        sc = int(key["scancode"], 16)
        _, vk = SCANCODE_TO_VK[key["scancode"]]
        table[sc] = vk
    table[0x3A] = 0x08 if capslock_to_backspace else 0x14
    return table


def render_c(spec: dict, capslock_to_backspace: bool) -> str:
    keys = sorted(spec["keys"], key=lambda k: (k["row"], k["col"]))
    vsc_table = build_vsc_to_vk(spec, capslock_to_backspace)

    vsc_rows: list[str] = []
    for i in range(0, len(vsc_table), 8):
        chunk = ", ".join(f"0x{v:04X}" for v in vsc_table[i : i + 8])
        vsc_rows.append(f"    /* 0x{i:02X} */ {chunk},")

    char_rows: list[str] = []
    for key in keys:
        vk_name, vk_val = SCANCODE_TO_VK[key["scancode"]]
        base_ch = key["colemakp"]["base"]
        shift_ch = key["colemakp"]["shift"]
        is_alpha = base_ch.isalpha() and shift_ch == base_ch.upper()
        attr = "CAPLOK" if is_alpha else "0"
        ctrl_val = CTRL_OUTPUT_BY_VK.get(vk_val, 0xF000)
        ctrl_str = f"0x{ctrl_val:04X}" if ctrl_val != 0xF000 else "WCH_NONE"
        char_rows.append(
            f"    {{ 0x{vk_val:02X}, {attr:<6}, {{ 0x{ord(base_ch):04X}, 0x{ord(shift_ch):04X}, {ctrl_str:<8} }} }}, /* {key['code']} ({vk_name}): {base_ch!r} / {shift_ch!r} */"
        )

    variant_desc = (
        "CapsLock -> Backspace" if capslock_to_backspace else "CapsLock unmapped"
    )
    return f"""/* Generated from spec/colemakp.json (v{spec['version']}, {variant_desc}) — do not edit manually. */
#include "kbd_abi.h"

static const VK_TO_BIT aVkToBit[] = {{
    {{ VK_SHIFT,   KBDSHIFT }},
    {{ VK_CONTROL, KBDCTRL  }},
    {{ VK_MENU,    KBDALT   }},
    {{ 0,          0        }}
}};

static const MODIFIERS CharModifiers = {{
    aVkToBit,
    3,
    {{ 0, 1, 2, SHFT_INVALID }}
}};

static const VK_TO_WCHARS3 aVkToWch3[] = {{
    /* Control keys */
    {{ VK_BACK,   0, {{ 0x0008, 0x0008, 0x007F }} }},
    {{ VK_ESCAPE, 0, {{ 0x001B, 0x001B, 0x001B }} }},
    {{ VK_RETURN, 0, {{ 0x000D, 0x000D, 0x000A }} }},
    {{ VK_CANCEL, 0, {{ 0x0003, 0x0003, 0x0003 }} }},
    {{ VK_SPACE,  0, {{ 0x0020, 0x0020, WCH_NONE }} }},
    {{ VK_OEM_102, 0, {{ 0x002D, 0x005F, WCH_NONE }} }},
    {{ VK_DECIMAL, 0, {{ 0x002E, 0x002E, WCH_NONE }} }},
    /* 47 ANSI-104 printable keys from spec/colemakp.json */
{chr(10).join(char_rows)}
    {{ 0, 0, {{ 0, 0, 0 }} }}
}};

static const VK_TO_WCHARS2 aVkToWch2[] = {{
    {{ VK_TAB,      0, {{ 0x0009, 0x0009 }} }},
    {{ VK_ADD,      0, {{ 0x002B, 0x002B }} }},
    {{ VK_DIVIDE,   0, {{ 0x002F, 0x002F }} }},
    {{ VK_MULTIPLY, 0, {{ 0x002A, 0x002A }} }},
    {{ VK_SUBTRACT, 0, {{ 0x002D, 0x002D }} }},
    {{ 0, 0, {{ 0, 0 }} }}
}};

static const VK_TO_WCHARS1 aVkToWch1[] = {{
    {{ VK_NUMPAD0, 0, {{ 0x0030 }} }},
    {{ VK_NUMPAD1, 0, {{ 0x0031 }} }},
    {{ VK_NUMPAD2, 0, {{ 0x0032 }} }},
    {{ VK_NUMPAD3, 0, {{ 0x0033 }} }},
    {{ VK_NUMPAD4, 0, {{ 0x0034 }} }},
    {{ VK_NUMPAD5, 0, {{ 0x0035 }} }},
    {{ VK_NUMPAD6, 0, {{ 0x0036 }} }},
    {{ VK_NUMPAD7, 0, {{ 0x0037 }} }},
    {{ VK_NUMPAD8, 0, {{ 0x0038 }} }},
    {{ VK_NUMPAD9, 0, {{ 0x0039 }} }},
    {{ 0, 0, {{ 0 }} }}
}};

static const VK_TO_WCHAR_TABLE aVkToWcharTable[] = {{
    {{ (KBD_PTR(const VK_TO_WCHARS1))aVkToWch3, 3, sizeof(aVkToWch3[0]) }},
    {{ (KBD_PTR(const VK_TO_WCHARS1))aVkToWch2, 2, sizeof(aVkToWch2[0]) }},
    {{ (KBD_PTR(const VK_TO_WCHARS1))aVkToWch1, 1, sizeof(aVkToWch1[0]) }},
    {{ 0, 0, 0 }}
}};

static const USHORT ausVSCtoVK[] = {{
{chr(10).join(vsc_rows)}
}};

static const VSC_VK aE0VscToVk[] = {{
    {{ 0x10, 0x01B1 }}, {{ 0x19, 0x01B0 }}, {{ 0x1D, 0x01A3 }}, {{ 0x20, 0x01AD }},
    {{ 0x21, 0x01B7 }}, {{ 0x22, 0x01B3 }}, {{ 0x24, 0x01B2 }}, {{ 0x2E, 0x01AE }},
    {{ 0x30, 0x01AF }}, {{ 0x32, 0x01AC }}, {{ 0x35, 0x016F }}, {{ 0x37, 0x012C }},
    {{ 0x38, 0x01A5 }}, {{ 0x47, 0x0124 }}, {{ 0x48, 0x0126 }}, {{ 0x49, 0x0121 }},
    {{ 0x4B, 0x0125 }}, {{ 0x4D, 0x0127 }}, {{ 0x4F, 0x0123 }}, {{ 0x50, 0x0128 }},
    {{ 0x51, 0x0122 }}, {{ 0x52, 0x012D }}, {{ 0x53, 0x012E }}, {{ 0x5B, 0x015B }},
    {{ 0x5C, 0x015C }}, {{ 0x5D, 0x015D }}, {{ 0x5F, 0x015F }}, {{ 0x65, 0x01AA }},
    {{ 0x66, 0x01AB }}, {{ 0x67, 0x01A8 }}, {{ 0x68, 0x01A9 }}, {{ 0x69, 0x01A7 }},
    {{ 0x6A, 0x01A6 }}, {{ 0x6B, 0x01B6 }}, {{ 0x6C, 0x01B4 }}, {{ 0x6D, 0x01B5 }},
    {{ 0x1C, 0x010D }}, {{ 0x46, 0x0103 }},
    {{ 0, 0 }}
}};

static const VSC_VK aE1VscToVk[] = {{
    {{ 0x1D, 0x0013 }},
    {{ 0, 0 }}
}};

static const VSC_LPWSTR aKeyNames[] = {{
    {{ 0x01, L"Esc" }}, {{ 0x0E, L"Backspace" }}, {{ 0x0F, L"Tab" }}, {{ 0x1C, L"Enter" }},
    {{ 0x1D, L"Ctrl" }}, {{ 0x2A, L"Shift" }}, {{ 0x36, L"Right Shift" }}, {{ 0x37, L"Num *" }},
    {{ 0x38, L"Alt" }}, {{ 0x39, L"Space" }}, {{ 0x3A, L"Caps Lock" }},
    {{ 0x3B, L"F1" }}, {{ 0x3C, L"F2" }}, {{ 0x3D, L"F3" }}, {{ 0x3E, L"F4" }},
    {{ 0x3F, L"F5" }}, {{ 0x40, L"F6" }}, {{ 0x41, L"F7" }}, {{ 0x42, L"F8" }},
    {{ 0x43, L"F9" }}, {{ 0x44, L"F10" }}, {{ 0x45, L"Pause" }}, {{ 0x46, L"Scroll Lock" }},
    {{ 0x47, L"Num 7" }}, {{ 0x48, L"Num 8" }}, {{ 0x49, L"Num 9" }}, {{ 0x4A, L"Num -" }},
    {{ 0x4B, L"Num 4" }}, {{ 0x4C, L"Num 5" }}, {{ 0x4D, L"Num 6" }}, {{ 0x4E, L"Num +" }},
    {{ 0x4F, L"Num 1" }}, {{ 0x50, L"Num 2" }}, {{ 0x51, L"Num 3" }}, {{ 0x52, L"Num 0" }},
    {{ 0x53, L"Num Del" }}, {{ 0x54, L"Sys Req" }}, {{ 0x57, L"F11" }}, {{ 0x58, L"F12" }},
    {{ 0, 0 }}
}};

static const VSC_LPWSTR aKeyNamesExt[] = {{
    {{ 0x1C, L"Num Enter" }}, {{ 0x1D, L"Right Ctrl" }}, {{ 0x35, L"Num /" }},
    {{ 0x37, L"Prnt Scrn" }}, {{ 0x38, L"Right Alt" }}, {{ 0x45, L"Num Lock" }},
    {{ 0x46, L"Break" }}, {{ 0x47, L"Home" }}, {{ 0x48, L"Up" }},
    {{ 0x49, L"Page Up" }}, {{ 0x4B, L"Left" }}, {{ 0x4D, L"Right" }},
    {{ 0x4F, L"End" }}, {{ 0x50, L"Down" }}, {{ 0x51, L"Page Down" }},
    {{ 0x52, L"Insert" }}, {{ 0x53, L"Delete" }}, {{ 0x5B, L"Left Windows" }},
    {{ 0x5C, L"Right Windows" }}, {{ 0x5D, L"Application" }},
    {{ 0, 0 }}
}};

static const KBDTABLES KbdTables = {{
    &CharModifiers,
    aVkToWcharTable,
    0,
    aKeyNames,
    aKeyNamesExt,
    0,
    ausVSCtoVK,
    (BYTE)(sizeof(ausVSCtoVK) / sizeof(ausVSCtoVK[0])),
    aE0VscToVk,
    aE1VscToVk,
    KLLF_VERSION, /* fLocaleFlags: MAKELONG(0, KBD_VERSION) (no AltGr) */
    0,
    0,
    0,
    0, /* dwType */
    0  /* dwSubType */
}};

const KBDTABLES * __stdcall KbdLayerDescriptor(void)
{{
    return &KbdTables;
}}
"""


def klc_vk_token(vk_name: str) -> str:
    if vk_name.startswith("'") and vk_name.endswith("'"):
        return vk_name[1:-1]
    return vk_name.removeprefix("VK_")


def klc_char_token(ch: str) -> str:
    if ch.isalnum():
        return ch
    return f"{ord(ch):04x}"


def render_klc(spec: dict, capslock_to_backspace: bool) -> bytes:
    keys = sorted(spec["keys"], key=lambda k: (k["row"], k["col"]))
    kbd_name = "colemkpb" if capslock_to_backspace else "colemakp"
    desc = "Colemakp (Caps->Bksp)" if capslock_to_backspace else "Colemakp"

    lines = [
        f'KBD\t{kbd_name}\t"{desc}"',
        "",
        'COPYRIGHT\t"(c) vimkim/colemakp"',
        "",
        'COMPANY\t"vimkim"',
        "",
        'LOCALENAME\t"en-US"',
        "",
        'LOCALEID\t"00000409"',
        "",
        "VERSION\t1.0",
        "",
        "SHIFTSTATE",
        "",
        "0\t//Column 4",
        "1\t//Column 5 : Shft",
        "2\t//Column 6 :       Ctrl",
        "",
        "LAYOUT\t\t;an extra '@' at the end is a dead key",
        "",
        "//SC\tVK_\t\tCap\t0\t1\t2",
        "//--\t----\t\t----\t----\t----\t----",
        "",
    ]

    for key in keys:
        sc_hex = f"{int(key['scancode'], 16):02x}"
        vk_name, vk_val = SCANCODE_TO_VK[key["scancode"]]
        vk_tok = klc_vk_token(vk_name)
        base_ch = key["colemakp"]["base"]
        shift_ch = key["colemakp"]["shift"]
        cap = "1" if (base_ch.isalpha() and shift_ch == base_ch.upper()) else "0"
        c0 = klc_char_token(base_ch)
        c1 = klc_char_token(shift_ch)
        c2 = f"{CTRL_OUTPUT_BY_VK[vk_val]:04x}" if vk_val in CTRL_OUTPUT_BY_VK else "-1"
        lines.append(f"{sc_hex}\t{vk_tok:<12}\t{cap}\t{c0}\t{c1}\t{c2}\t// {key['code']}")

    if capslock_to_backspace:
        lines.append("3a\tBACK        \t0\t0008\t0008\t007f\t// CapsLock -> Backspace")
    else:
        lines.append("3a\tCAPITAL     \t0\t-1\t-1\t-1\t// CapsLock unmapped")

    lines.extend(["", "ENDKBD", ""])
    return ("\r\n".join(lines)).encode("utf-16")


def generate(check: bool = False) -> int:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    text_targets = {
        SRC_DIR / "kbd_abi.h": KBD_ABI_H,
        SRC_DIR / "kbd.def": KBD_DEF,
        SRC_DIR / "colemakp.c": render_c(spec, capslock_to_backspace=False),
        SRC_DIR / "colemakp_caps_bksp.c": render_c(spec, capslock_to_backspace=True),
    }
    byte_targets = {
        KLC_DIR / "colemakp.klc": render_klc(spec, capslock_to_backspace=False),
        KLC_DIR / "colemakp_caps_bksp.klc": render_klc(spec, capslock_to_backspace=True),
    }

    stale: list[Path] = []
    for path, content in text_targets.items():
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                stale.append(path)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            print(f"Generated {path.relative_to(ROOT)}")

    for path, data in byte_targets.items():
        if check:
            if not path.exists() or path.read_bytes() != data:
                stale.append(path)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            print(f"Generated {path.relative_to(ROOT)}")

    if check and stale:
        for path in stale:
            print(f"STALE: {path.relative_to(ROOT)}", file=sys.stderr)
        return 1
    if check:
        print("OK: implementations/windows C and KLC files match spec/colemakp.json")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify generated files are in sync with spec/colemakp.json.",
    )
    args = parser.parse_args()
    return generate(check=args.check)


if __name__ == "__main__":
    raise SystemExit(main())
