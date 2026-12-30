#!/usr/bin/env python3
"""Verify global colemakp XKB variants against spec/colemakp.json using xkbcomp."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

from generate_xkb import CHAR_TO_KEYSYM, ROOT, SPEC_PATH, W3C_TO_XKB, generate

LINUX_DIR = Path(__file__).resolve().parent
KEYMAP_TEMPLATE = """xkb_keymap {{
    xkb_keycodes  {{ include "evdev+aliases(qwerty)" }};
    xkb_types     {{ include "complete" }};
    xkb_compat    {{ include "complete" }};
    xkb_symbols   {{ include "pc+colemakp({variant})+inet(evdev)" }};
    xkb_geometry  {{ include "pc(pc105)" }};
}};
"""

KEY_BLOCK_RE = re.compile(
    r"key\s+(<[A-Z0-9]+>)\s*\{(?:[^}]*?\bsymbols\[Group1\]\s*=)?[^}]*?\[\s*([^\]]+?)\s*\]",
    re.DOTALL,
)


def compile_xkb(variant: str) -> str:
    keymap = KEYMAP_TEMPLATE.format(variant=variant)
    proc = subprocess.run(
        ["xkbcomp", "-w0", f"-I{LINUX_DIR}", "-xkb", "-", "-"],
        input=keymap,
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"xkbcomp failed for variant {variant!r} (exit {proc.returncode}):\n{proc.stderr}"
        )
    return proc.stdout


def parse_symbols(xkb_dump: str) -> dict[str, list[str]]:
    sec_match = re.search(r"xkb_symbols\b.*?\{(.*?)\n\};", xkb_dump, re.DOTALL)
    body = sec_match.group(1) if sec_match else xkb_dump
    result: dict[str, list[str]] = {}
    for match in KEY_BLOCK_RE.finditer(body):
        key_name = match.group(1)
        syms = [tok.strip() for tok in match.group(2).split(",")]
        result[key_name] = syms
    return result


def verify_variant(spec: dict, variant: str) -> None:
    xkb_dump = compile_xkb(variant)
    symbols = parse_symbols(xkb_dump)

    for key in spec["keys"]:
        xkb_name = W3C_TO_XKB[key["code"]]
        expected_base = CHAR_TO_KEYSYM[key["colemakp"]["base"]]
        expected_shift = CHAR_TO_KEYSYM[key["colemakp"]["shift"]]
        actual = symbols.get(xkb_name)
        if not actual or len(actual) < 2:
            raise AssertionError(f"{variant}: missing symbols for {key['code']} ({xkb_name}): {actual}")
        if actual[0] != expected_base or actual[1] != expected_shift:
            raise AssertionError(
                f"{variant}: {key['code']} ({xkb_name}) got {actual[:2]}, "
                f"expected {[expected_base, expected_shift]}"
            )

    caps = symbols.get("<CAPS>")
    if variant == "basic":
        if caps != ["Caps_Lock"]:
            raise AssertionError(f"basic: expected <CAPS> to be ['Caps_Lock'], got {caps}")
    elif variant == "caps_bksp":
        if caps != ["BackSpace", "Caps_Lock"]:
            raise AssertionError(
                f"caps_bksp: expected <CAPS> to be ['BackSpace', 'Caps_Lock'], got {caps}"
            )

    ralt = symbols.get("<RALT>") or []
    if "ISO_Level3_Shift" in ralt or "Hangul" in ralt:
        raise AssertionError(f"{variant}: <RALT> must not map AltGr or Hangul, got {ralt}")

    print(
        f"OK: colemakp({variant}) verified via xkbcomp "
        f"(47/47 keys match spec, <CAPS>={caps}, <RALT>={ralt})"
    )


def main() -> int:
    if generate(check=True) != 0:
        print("FAIL: run implementations/linux/generate_xkb.py first", file=sys.stderr)
        return 1

    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    for variant in ("basic", "caps_bksp"):
        verify_variant(spec, variant)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
