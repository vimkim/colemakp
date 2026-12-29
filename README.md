<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg">
    <img src="./assets/readme/hero-light.svg" width="100%" alt="colemakp — Colemak with unshifted programming symbols">
  </picture>
</p>

<p align="center"><strong>English</strong> · <a href="./README.ko.md">한국어</a></p>

`colemakp` is an OS-agnostic ANSI-104 keyboard layout specification built on standard Colemak. It swaps the `base` and `shift` layers on the number row and bracket keys so programming symbols need no Shift, and omits `AltGr` so `Right Alt` remains free for Korean/CJK IME toggling.

## Layout

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/layout-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/layout-light.svg">
    <img src="./assets/readme/layout-light.svg" width="100%" alt="colemakp ANSI-104 keyboard layout highlighting the 13 Shift-swapped programming symbol keys">
  </picture>
</p>

| Category | Keys | Mapping relative to Colemak |
| --- | --- | --- |
| Number row symbols (11) | `Backquote`, `Digit1`–`Digit0` | `` `1234567890 `` ↔ `` ~!@#$%^&*() `` |
| Bracket keys (2) | `BracketLeft`, `BracketRight` | `[]` ↔ `{}` |
| Letters and other punctuation (34) | 17 `colemak`, 17 `unchanged` | Standard Colemak (`-_`, `=+`, `\|` unchanged) |
| `AltGr` layer | None (`"altgr": null`) | Omitted to keep `Right Alt` available for IME toggles |

Optional ergonomic extensions (`CapsLock` as `Backspace`, `Ctrl`/`Win` shortcut policy, and Korean Dubeolsik `Right Alt` toggle) are defined separately in [`spec/SPEC.md`](./spec/SPEC.md).

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/how-it-works-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/how-it-works-light.svg">
    <img src="./assets/readme/how-it-works-light.svg" width="100%" alt="Dataflow from spec/colemakp.json through validation and SVG generation to Windows, Linux, and macOS targets">
  </picture>
</p>

`spec/colemakp.json` stores all 47 ANSI-104 printable keys with W3C `KeyboardEvent.code`, USB HID Usage ID, and Windows Set-1 ScanCode identifiers. Zero-dependency Python scripts validate the 94-character ASCII bijection, check schema and README parity, and render the light and dark layout SVGs directly from the JSON. Downstream OS implementations consume the same specification without duplicating layout rules.

## Quickstart

Validate the specification, SVGs, and bilingual README parity, then check that layout SVGs match the JSON:

```sh
python scripts/validate_spec.py
python scripts/generate_layout_svg.py --check
```

Read the normative specification at [`spec/SPEC.md`](./spec/SPEC.md) or consume [`spec/colemakp.json`](./spec/colemakp.json) directly.

## Implementations

| Platform | Target | Status |
| --- | --- | --- |
| Windows | [vimkim/colemak-krw](https://github.com/vimkim/colemak-krw) (4 immutable Rust TSF IME DLLs with Korean Dubeolsik) | Working (`main`) |
| Windows (legacy) | MSKLC installer binaries (tag `v0.1.0-msklc`) | Archived |
| Linux | [vimkim/colemak-krl](https://github.com/vimkim/colemak-krl) (standard XKB + `fcitx5` / `kime` Python/`uv` CLI, [issue #1](https://github.com/vimkim/colemakp/issues/1)) | Initial (`main`, headless-verified) |
| macOS | `.keylayout` + Karabiner-Elements ([issue #2](https://github.com/vimkim/colemakp/issues/2), planned `colemak-kra`) | Planned |

## Repository structure

```text
spec/
  colemakp.json          # Machine-readable ANSI-104 SSOT (47 keys)
  colemakp.schema.json   # Draft 2020-12 JSON Schema
  SPEC.md                # Normative specification and conformance rules
scripts/
  generate_layout_svg.py # Generates assets/readme/layout-{light,dark}.svg
  validate_spec.py       # Zero-dependency spec, SVG, and README validator
assets/readme/
  hero-{light,dark}.svg
  layout-{light,dark}.svg
  how-it-works-{light,dark}.svg
  source/how-it-works.json
```

## Specification and license

- Current specification version: `1.0.0` (derived from and verified against `amd64/colemakp.dll` in `v0.1.0-msklc`).
- Motivation: [The Shift key problem](https://wiki.c2.com/?ShiftKeyProblem).
- Legacy MSKLC installers (`setup.exe`, `*.msi`, `*.dll`) remain preserved in Git history at tag `v0.1.0-msklc`.
