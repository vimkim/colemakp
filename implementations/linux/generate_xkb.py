#!/usr/bin/env python3
"""Generate global XKB symbols and evdev.xml from spec/colemakp.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC_PATH = ROOT / "spec" / "colemakp.json"
OUT_DIR = Path(__file__).resolve().parent
SYMBOLS_PATH = OUT_DIR / "symbols" / "colemakp"
EVDEV_XML_PATH = OUT_DIR / "rules" / "evdev.xml"

W3C_TO_XKB: dict[str, str] = {
    # Row 1
    "Backquote": "<TLDE>",
    "Digit1": "<AE01>",
    "Digit2": "<AE02>",
    "Digit3": "<AE03>",
    "Digit4": "<AE04>",
    "Digit5": "<AE05>",
    "Digit6": "<AE06>",
    "Digit7": "<AE07>",
    "Digit8": "<AE08>",
    "Digit9": "<AE09>",
    "Digit0": "<AE10>",
    "Minus": "<AE11>",
    "Equal": "<AE12>",
    # Row 2
    "KeyQ": "<AD01>",
    "KeyW": "<AD02>",
    "KeyE": "<AD03>",
    "KeyR": "<AD04>",
    "KeyT": "<AD05>",
    "KeyY": "<AD06>",
    "KeyU": "<AD07>",
    "KeyI": "<AD08>",
    "KeyO": "<AD09>",
    "KeyP": "<AD10>",
    "BracketLeft": "<AD11>",
    "BracketRight": "<AD12>",
    "Backslash": "<BKSL>",
    # Row 3
    "KeyA": "<AC01>",
    "KeyS": "<AC02>",
    "KeyD": "<AC03>",
    "KeyF": "<AC04>",
    "KeyG": "<AC05>",
    "KeyH": "<AC06>",
    "KeyJ": "<AC07>",
    "KeyK": "<AC08>",
    "KeyL": "<AC09>",
    "Semicolon": "<AC10>",
    "Quote": "<AC11>",
    # Row 4
    "KeyZ": "<AB01>",
    "KeyX": "<AB02>",
    "KeyC": "<AB03>",
    "KeyV": "<AB04>",
    "KeyB": "<AB05>",
    "KeyN": "<AB06>",
    "KeyM": "<AB07>",
    "Comma": "<AB08>",
    "Period": "<AB09>",
    "Slash": "<AB10>",
}

CHAR_TO_KEYSYM: dict[str, str] = {
    **{chr(c): chr(c) for c in range(ord("0"), ord("9") + 1)},
    **{chr(c): chr(c) for c in range(ord("A"), ord("Z") + 1)},
    **{chr(c): chr(c) for c in range(ord("a"), ord("z") + 1)},
    "!": "exclam",
    '"': "quotedbl",
    "#": "numbersign",
    "$": "dollar",
    "%": "percent",
    "&": "ampersand",
    "'": "apostrophe",
    "(": "parenleft",
    ")": "parenright",
    "*": "asterisk",
    "+": "plus",
    ",": "comma",
    "-": "minus",
    ".": "period",
    "/": "slash",
    ":": "colon",
    ";": "semicolon",
    "<": "less",
    "=": "equal",
    ">": "greater",
    "?": "question",
    "@": "at",
    "[": "bracketleft",
    "\\": "backslash",
    "]": "bracketright",
    "^": "asciicircum",
    "_": "underscore",
    "`": "grave",
    "{": "braceleft",
    "|": "bar",
    "}": "braceright",
    "~": "asciitilde",
}


def render_symbols(spec: dict) -> str:
    keys = sorted(spec["keys"], key=lambda k: (k["row"], k["col"]))
    lines: list[str] = [
        f"// Generated from spec/colemakp.json (v{spec['version']}) — do not edit manually.",
        "// Global colemakp XKB layout without AltGr or Korean IME bindings.",
        "",
        'default partial alphanumeric_keys',
        'xkb_symbols "basic" {',
        '    include "us(basic)"',
        '    name[Group1] = "English (Colemakp)";',
        "",
    ]

    current_row = 0
    for key in keys:
        if key["row"] != current_row:
            if current_row != 0:
                lines.append("")
            current_row = key["row"]
            lines.append(f"    // Row {current_row}")
        xkb_key = W3C_TO_XKB[key["code"]]
        base_sym = CHAR_TO_KEYSYM[key["colemakp"]["base"]]
        shift_sym = CHAR_TO_KEYSYM[key["colemakp"]["shift"]]
        lines.append(f"    key {xkb_key:<6} {{ [ {base_sym:<14}, {shift_sym:<14} ] }};")

    lines.extend(
        [
            "};",
            "",
            "partial alphanumeric_keys",
            'xkb_symbols "caps_bksp" {',
            '    include "colemakp(basic)"',
            '    name[Group1] = "English (Colemakp, Caps->Bksp)";',
            "",
            "    key <CAPS> { [ BackSpace, Caps_Lock ] };",
            "};",
            "",
        ]
    )
    return "\n".join(lines)


def render_evdev_xml() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xkbConfigRegistry SYSTEM "xkb.dtd">
<!-- Generated from spec/colemakp.json — do not edit manually. -->
<xkbConfigRegistry version="1.1">
  <layoutList>
    <layout>
      <configItem>
        <name>colemakp</name>
        <shortDescription>en</shortDescription>
        <description>English (Colemakp)</description>
        <languageList>
          <iso639Id>eng</iso639Id>
        </languageList>
      </configItem>
      <variantList>
        <variant>
          <configItem>
            <name>basic</name>
            <description>English (Colemakp)</description>
          </configItem>
        </variant>
        <variant>
          <configItem>
            <name>caps_bksp</name>
            <description>English (Colemakp, Caps-&gt;Bksp)</description>
          </configItem>
        </variant>
      </variantList>
    </layout>
  </layoutList>
</xkbConfigRegistry>
"""


def generate(check: bool = False) -> int:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    targets = {
        SYMBOLS_PATH: render_symbols(spec),
        EVDEV_XML_PATH: render_evdev_xml(),
    }

    stale: list[Path] = []
    for path, content in targets.items():
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                stale.append(path)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            print(f"Generated {path.relative_to(ROOT)}")

    if check and stale:
        for path in stale:
            print(f"STALE: {path.relative_to(ROOT)}", file=sys.stderr)
        return 1
    if check:
        print("OK: implementations/linux XKB files match spec/colemakp.json")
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
