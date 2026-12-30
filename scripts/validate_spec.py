"""Zero-dependency validator for colemakp SSOT spec, SVGs, and bilingual READMEs."""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = ROOT / "spec" / "colemakp.json"
SCHEMA_PATH = ROOT / "spec" / "colemakp.schema.json"
ASSETS_DIR = ROOT / "assets" / "readme"

ASCII_PRINTABLE = {chr(c) for c in range(0x21, 0x7F)}
HEX_RE = re.compile(r"^0x[0-9a-f]{2,4}$")
SEMVER_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")


def fail(msg: str) -> None:
    print(f"FAIL: {msg}", file=sys.stderr)
    raise SystemExit(1)


def validate_spec() -> dict:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))

    # Basic schema conformance (top-level required keys & no unexpected extras)
    required_top = set(schema["required"])
    actual_top = set(spec.keys())
    if actual_top != required_top:
        missing = sorted(required_top - actual_top)
        extra = sorted(actual_top - required_top)
        fail(f"spec keys mismatch: missing={missing}, extra={extra}")

    if spec["name"] != "colemakp":
        fail(f"unexpected name: {spec['name']!r}")
    if not SEMVER_RE.match(spec["version"]):
        fail(f"invalid semver version: {spec['version']!r}")
    if spec["base_layout"] != "colemak":
        fail(f"unexpected base_layout: {spec['base_layout']!r}")
    if spec["geometry"] != "ANSI-104":
        fail(f"unexpected geometry: {spec['geometry']!r}")
    if spec["layers"] != ["base", "shift"]:
        fail(f"unexpected layers: {spec['layers']!r}")
    if spec["altgr"] is not None:
        fail("altgr must be null in v1.0")

    keys = spec["keys"]
    if len(keys) != 47:
        fail(f"expected 47 keys, found {len(keys)}")

    seen_codes: set[str] = set()
    seen_hid: set[str] = set()
    seen_sc: set[str] = set()
    seen_pos: set[tuple[int, int]] = set()
    counts = {"unchanged": 0, "colemak": 0, "colemakp_swap": 0}
    chars = {"qwerty": set(), "colemak": set(), "colemakp": set()}

    for k in keys:
        code = k["code"]
        hid = k["hid"]
        sc = k["scancode"]
        pos = (k["row"], k["col"])

        if code in seen_codes:
            fail(f"duplicate code: {code}")
        if hid in seen_hid:
            fail(f"duplicate hid: {hid}")
        if sc in seen_sc:
            fail(f"duplicate scancode: {sc}")
        if pos in seen_pos:
            fail(f"duplicate row/col position: {pos}")
        if not HEX_RE.match(hid):
            fail(f"{code}: invalid hid {hid!r}")
        if not HEX_RE.match(sc):
            fail(f"{code}: invalid scancode {sc!r}")

        seen_codes.add(code)
        seen_hid.add(hid)
        seen_sc.add(sc)
        seen_pos.add(pos)

        for layout_name in ("qwerty", "colemak", "colemakp"):
            pair = k[layout_name]
            if len(pair["base"]) != 1 or len(pair["shift"]) != 1:
                fail(f"{code}.{layout_name}: base/shift must be single characters")
            chars[layout_name].add(pair["base"])
            chars[layout_name].add(pair["shift"])

        origin = k["origin"]
        if origin not in counts:
            fail(f"{code}: invalid origin {origin!r}")
        counts[origin] += 1

        if origin == "colemakp_swap":
            if (
                k["colemakp"]["base"] != k["colemak"]["shift"]
                or k["colemakp"]["shift"] != k["colemak"]["base"]
            ):
                fail(f"{code}: colemakp_swap must swap colemak base and shift")
        elif origin == "colemak":
            if k["colemak"] == k["qwerty"]:
                fail(f"{code}: marked colemak but matches qwerty")
            if k["colemakp"] != k["colemak"]:
                fail(f"{code}: marked colemak but colemakp differs from colemak")
        else:
            if k["colemak"] != k["qwerty"] or k["colemakp"] != k["colemak"]:
                fail(f"{code}: marked unchanged but differs across layouts")

    for layout_name, seen in chars.items():
        if seen != ASCII_PRINTABLE:
            missing = sorted(ASCII_PRINTABLE - seen)
            extra = sorted(seen - ASCII_PRINTABLE)
            fail(f"{layout_name} is not a bijection over 94 ASCII chars: missing={missing}, extra={extra}")

    summary = spec["summary"]
    if (
        summary["total_keys"] != 47
        or summary["unchanged_from_qwerty"] != counts["unchanged"]
        or summary["colemak_remapped"] != counts["colemak"]
        or summary["colemakp_swapped"] != counts["colemakp_swap"]
    ):
        fail(f"summary mismatch: summary={summary}, actual={counts}")

    print(
        "OK: spec/colemakp.json valid "
        f"(47 keys, 94 ASCII bijection, unchanged={counts['unchanged']}, "
        f"colemak={counts['colemak']}, colemakp_swap={counts['colemakp_swap']})"
    )
    return spec


def validate_svgs() -> None:
    svgs = sorted(ASSETS_DIR.glob("*.svg"))
    if not svgs:
        fail("no SVGs found in assets/readme/")

    forbidden_substrings = (
        "<script",
        "<foreignObject",
        "<image",
        "linearGradient",
        "radialGradient",
        "filter=",
        "@import",
    )

    for svg_path in svgs:
        text = svg_path.read_text(encoding="utf-8")
        try:
            root = ET.fromstring(text)
        except ET.ParseError as exc:
            fail(f"{svg_path.relative_to(ROOT)}: invalid XML ({exc})")

        if "viewBox" not in root.attrib:
            fail(f"{svg_path.relative_to(ROOT)}: missing viewBox")

        local_tags = {el.tag.split("}")[-1] for el in root.iter()}
        if "title" not in local_tags or "desc" not in local_tags:
            fail(f"{svg_path.relative_to(ROOT)}: missing <title> or <desc>")

        for needle in forbidden_substrings:
            if needle in text:
                fail(f"{svg_path.relative_to(ROOT)}: forbidden SVG feature {needle!r}")

        # Reject any network fetch references while allowing font license URLs in CSS/metadata comments.
        for match in re.finditer(r"""(?:href|src|url)\s*(?:=|\()\s*["']?(https?://[^\s"')>]+)""", text):
            url = match.group(1)
            if url != "http://www.w3.org/2000/svg":
                fail(f"{svg_path.relative_to(ROOT)}: forbidden external fetch URL {url!r}")

    print(f"OK: {len(svgs)} SVGs pass XML, accessibility, and purity checks")


def validate_readmes() -> None:
    en_path = ROOT / "README.md"
    ko_path = ROOT / "README.ko.md"
    en = en_path.read_text(encoding="utf-8")
    ko = ko_path.read_text(encoding="utf-8")

    if "./README.ko.md" not in en:
        fail("README.md missing switcher link to ./README.ko.md")
    if "./README.md" not in ko:
        fail("README.ko.md missing switcher link to ./README.md")

    h2_en = re.findall(r"^##\s+.+$", en, flags=re.MULTILINE)
    h2_ko = re.findall(r"^##\s+.+$", ko, flags=re.MULTILINE)
    if len(h2_en) != len(h2_ko):
        fail(f"README ## heading count mismatch: en={len(h2_en)} vs ko={len(h2_ko)}")

    fenced_en = re.findall(r"```[\s\S]*?```", en)
    fenced_ko = re.findall(r"```[\s\S]*?```", ko)
    if fenced_en != fenced_ko:
        fail("README fenced code blocks differ between README.md and README.ko.md")

    for name, text in (("README.md", en), ("README.ko.md", ko)):
        refs = re.findall(r"\./assets/readme/[A-Za-z0-9._-]+\.svg", text)
        if not refs:
            fail(f"{name}: no ./assets/readme/*.svg references found")
        for ref in refs:
            target = ROOT / ref[2:]
            if not target.exists():
                fail(f"{name}: missing referenced SVG {ref}")

    print(f"OK: README.md and README.ko.md pass parity checks ({len(h2_en)} sections)")


def main() -> int:
    validate_spec()

    sys.path.insert(0, str(ROOT / "scripts"))
    import generate_layout_svg

    if generate_layout_svg.generate(check=True) != 0:
        fail("layout SVGs are out of sync with spec/colemakp.json; run scripts/generate_layout_svg.py")

    sys.path.insert(0, str(ROOT / "implementations" / "linux"))
    import generate_xkb

    if generate_xkb.generate(check=True) != 0:
        fail("implementations/linux XKB files are out of sync with spec/colemakp.json")

    sys.path.insert(0, str(ROOT / "implementations" / "windows"))
    import generate_kbd

    if generate_kbd.generate(check=True) != 0:
        fail("implementations/windows KBD files are out of sync with spec/colemakp.json")

    validate_svgs()
    validate_readmes()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
