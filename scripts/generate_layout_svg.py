"""Generate light and dark ANSI-104 layout SVGs from spec/colemakp.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = ROOT / "spec" / "colemakp.json"
OUT_DIR = ROOT / "assets" / "readme"

SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI Variable", "Segoe UI", "Noto Sans", "Liberation Sans", "Malgun Gothic", sans-serif'
MONO = 'ui-monospace, "Cascadia Mono", "Cascadia Code", Consolas, "SF Mono", SFMono-Regular, Menlo, "Liberation Mono", "DejaVu Sans Mono", "Malgun Gothic", monospace'

THEMES = {
    "light": {
        "surface": "#ffffff",
        "tint": "#f8fafc",
        "ink_strong": "#0f172a",
        "ink_body": "#334155",
        "ink_muted": "#64748b",
        "hairline": "#e2e8f0",
        "border_colemak": "#cbd5e1",
        "accent": "#0f766e",
        "swap_fill": "#f0fdfa",
        "mod_fill": "#f1f5f9",
    },
    "dark": {
        "surface": "#0d1117",
        "tint": "#161b22",
        "ink_strong": "#f0f6fc",
        "ink_body": "#c9d1d9",
        "ink_muted": "#8b949e",
        "hairline": "#30363d",
        "border_colemak": "#484f58",
        "accent": "#2dd4bf",
        "swap_fill": "#0f2926",
        "mod_fill": "#161b22",
    },
}


def xml_attr(value: str) -> str:
    return escape(value, {'"': "&quot;"})


def xml_text(value: str) -> str:
    return escape(value)


def render_svg(spec: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    keys_by_row: dict[int, list[dict]] = {1: [], 2: [], 3: [], 4: []}
    for k in spec["keys"]:
        keys_by_row[k["row"]].append(k)
    for row in keys_by_row:
        keys_by_row[row].sort(key=lambda item: item["col"])

    canvas_w = 1200
    canvas_h = 380
    left_x = 36.0
    right_x = 1164.0
    top_y = 80.0
    key_h = 60.0
    row_gap = 8.0
    gap = 6.0
    unit = 70.0

    # Row specs: list of ("mod", label, width_units) or ("row_keys", row_idx, slice)
    rows = [
        [("keys", 1, slice(0, 13)), ("mod_fill", "Bksp")],
        [("mod", "Tab", 1.5), ("keys", 2, slice(0, 12)), ("mod_fill", "\\ |", 2, 12)],
        [("mod", "Caps", 1.75), ("keys", 3, slice(0, 11)), ("mod_fill", "Enter")],
        [("mod", "Shift", 2.25), ("keys", 4, slice(0, 10)), ("mod_fill", "Shift")],
    ]

    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {canvas_w} {canvas_h}" width="{canvas_w}" height="{canvas_h}">',
        f"  <title>colemakp v{xml_text(spec['version'])} ANSI-104 keyboard layout ({theme_name})</title>",
        "  <desc>ANSI-104 keymap comparing unchanged keys, Colemak remapped keys, and the 13 colemakp Shift-swapped programming symbol keys.</desc>",
        f'  <rect x="1" y="1" width="{canvas_w - 2}" height="{canvas_h - 2}" rx="12" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1"/>',
        # Header title
        f'  <text x="36" y="50" font-family=\'{SANS}\' font-size="20" font-weight="600" fill="{t["ink_strong"]}">colemakp v{xml_text(spec["version"])} · ANSI-104</text>',
        # Legend (right aligned)
        f'  <rect x="652" y="34" width="16" height="16" rx="4" fill="{t["surface"]}" stroke="{t["hairline"]}" stroke-width="1"/>',
        f'  <text x="676" y="48" font-family=\'{SANS}\' font-size="14" fill="{t["ink_muted"]}">Unchanged ({spec["summary"]["unchanged_from_qwerty"]})</text>',
        f'  <rect x="796" y="34" width="16" height="16" rx="4" fill="{t["tint"]}" stroke="{t["border_colemak"]}" stroke-width="1"/>',
        f'  <text x="820" y="48" font-family=\'{SANS}\' font-size="14" fill="{t["ink_muted"]}">Colemak ({spec["summary"]["colemak_remapped"]})</text>',
        f'  <rect x="930" y="34" width="16" height="16" rx="4" fill="{t["swap_fill"]}" stroke="{t["accent"]}" stroke-width="1.5"/>',
        f'  <text x="954" y="48" font-family=\'{SANS}\' font-size="14" font-weight="600" fill="{t["accent"]}">colemakp Shift-swap ({spec["summary"]["colemakp_swapped"]})</text>',
    ]

    def emit_keycap(x: float, y: float, w: float, key: dict) -> None:
        origin = key["origin"]
        if origin == "colemakp_swap":
            fill = t["swap_fill"]
            stroke = t["accent"]
            sw = "1.5"
            base_color = t["accent"]
            shift_color = t["ink_body"]
        elif origin == "colemak":
            fill = t["tint"]
            stroke = t["border_colemak"]
            sw = "1"
            base_color = t["ink_strong"]
            shift_color = t["ink_muted"]
        else:
            fill = t["surface"]
            stroke = t["hairline"]
            sw = "1"
            base_color = t["ink_body"]
            shift_color = t["ink_muted"]

        base_ch = key["colemakp"]["base"]
        shift_ch = key["colemakp"]["shift"]
        is_alpha = base_ch.isalpha() and shift_ch == base_ch.upper()

        lines.append(
            f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{key_h:.1f}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        if is_alpha:
            lines.append(
                f'  <text x="{x + w / 2:.1f}" y="{y + 39:.1f}" text-anchor="middle" font-family=\'{MONO}\' font-size="22" font-weight="600" fill="{base_color}">{xml_text(shift_ch)}</text>'
            )
        else:
            lines.append(
                f'  <text x="{x + 11:.1f}" y="{y + 22:.1f}" font-family=\'{MONO}\' font-size="14" fill="{shift_color}">{xml_text(shift_ch)}</text>'
            )
            lines.append(
                f'  <text x="{x + 11:.1f}" y="{y + 49:.1f}" font-family=\'{MONO}\' font-size="21" font-weight="700" fill="{base_color}">{xml_text(base_ch)}</text>'
            )
        if origin == "colemakp_swap":
            lines.append(
                f'  <circle cx="{x + w - 11:.1f}" cy="{y + 12:.1f}" r="3" fill="{t["accent"]}"/>'
            )

    def emit_mod(x: float, y: float, w: float, label: str) -> None:
        lines.append(
            f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{key_h:.1f}" rx="6" fill="{t["mod_fill"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
        )
        lines.append(
            f'  <text x="{x + w / 2:.1f}" y="{y + 36:.1f}" text-anchor="middle" font-family=\'{SANS}\' font-size="14" font-weight="500" fill="{t["ink_muted"]}">{xml_text(label)}</text>'
        )

    for r_idx, segments in enumerate(rows):
        y = top_y + r_idx * (key_h + row_gap)
        x = left_x
        for seg in segments:
            kind = seg[0]
            if kind == "mod":
                _, label, units = seg
                w = units * unit
                emit_mod(x, y, w, label)
                x += w + gap
            elif kind == "keys":
                _, row_num, sl = seg
                for key in keys_by_row[row_num][sl]:
                    emit_keycap(x, y, unit, key)
                    x += unit + gap
            elif kind == "mod_fill":
                w = right_x - x
                if len(seg) == 4:
                    _, _lbl, row_num, key_idx = seg
                    emit_keycap(x, y, w, keys_by_row[row_num][key_idx])
                else:
                    _, label = seg
                    emit_mod(x, y, w, label)
                x = right_x

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def generate(check: bool = False) -> int:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stale: list[Path] = []
    for theme_name in ("light", "dark"):
        target = OUT_DIR / f"layout-{theme_name}.svg"
        content = render_svg(spec, theme_name)
        if check:
            if not target.exists() or target.read_text(encoding="utf-8") != content:
                stale.append(target)
        else:
            target.write_text(content, encoding="utf-8")
            print(f"Generated {target.relative_to(ROOT)}")
    if check and stale:
        for path in stale:
            print(f"STALE: {path.relative_to(ROOT)}", file=sys.stderr)
        return 1
    if check:
        print("OK: layout SVGs match spec/colemakp.json")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify on-disk SVGs match regenerated output without writing files.",
    )
    args = parser.parse_args()
    return generate(check=args.check)


if __name__ == "__main__":
    raise SystemExit(main())
