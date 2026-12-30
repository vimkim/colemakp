<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg">
    <img src="./assets/readme/hero-light.svg" width="100%" alt="colemakp — Colemak with unshifted programming symbols">
  </picture>
</p>

<p align="center"><strong>English</strong> · <a href="./README.ko.md">한국어</a></p>

`colemakp` (Colemak for Programmers) is the single source of truth (SSOT) specification and global implementation repository for an ANSI-104 Colemak layout that swaps the `base` and `shift` layers on the number row and bracket keys. Because `AltGr` is omitted, `Right Alt` remains free for Korean/CJK input method toggling in dedicated IME repositories.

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
    <img src="./assets/readme/how-it-works-light.svg" width="100%" alt="Dataflow from spec/colemakp.json through validation and asset generators into global implementations and Korean IME repositories">
  </picture>
</p>

`spec/colemakp.json` stores all 47 ANSI-104 printable keys with W3C `KeyboardEvent.code`, USB HID Usage ID, and Windows Set-1 ScanCode identifiers. Zero-dependency Python scripts validate the 94-character ASCII bijection, check schema and README parity, render the light and dark layout SVGs, and generate the global Windows and Linux layout sources directly from the JSON. Downstream Korean IME repositories consume the same SSOT specification without duplicating layout rules.

## Implementations

### Global (`colemakp` without `Right Alt` Hangul toggle)

For international users who want standard `en-US` `colemakp` without Korean input switching, both native implementations live in this repository with explicit `CapsLock` variants:

| Platform | Variant | `CapsLock` | Target | Guide |
| --- | --- | --- | --- | --- |
| Windows | `colemakp` | No mapping (`VK_CAPITAL`) | Native `KbdLayerDescriptor` DLL (`colemakp.dll`) | [implementations/windows](./implementations/windows/README.md) |
| Windows | `colemakp-caps-bksp` | `Backspace` (`VK_BACK`) | Native `KbdLayerDescriptor` DLL (`colemakp_caps_bksp.dll`) | [implementations/windows](./implementations/windows/README.md) |
| Linux | `basic` | No mapping (`Caps_Lock`) | Pure XKB `colemakp(basic)` (`symbols/colemakp`) | [implementations/linux](./implementations/linux/README.md) |
| Linux | `caps_bksp` | `Backspace` (`Shift+CapsLock` toggles Caps) | Pure XKB `colemakp(caps_bksp)` (`symbols/colemakp`) | [implementations/linux](./implementations/linux/README.md) |

### Korean (`Right Alt` Hangul/English toggle)

For Korean users who want Colemak or `colemakp` paired with Dubeolsik Hangul input and `Right Alt` switching:

| Platform | Repository | Description | Status |
| --- | --- | --- | --- |
| Windows | [vimkim/colemak-hangul-win](https://github.com/vimkim/colemak-hangul-win) | Native Rust TSF IME (4 immutable DLLs, Korean default README) | Working (`main`) |
| Linux | [vimkim/colemak-hangul-linux](https://github.com/vimkim/colemak-hangul-linux) | XKB + `fcitx5` / `kime` CLI (4 variants, Korean default README) | Working (`main`) |

### Other platforms

| Platform | Target | Status |
| --- | --- | --- |
| macOS | `.keylayout` + Karabiner-Elements ([issue #2](https://github.com/vimkim/colemakp/issues/2)) | Planned |

## Quickstart

Validate the specification, SVGs, generated implementation files, and bilingual README parity:

```sh
python scripts/validate_spec.py
python scripts/generate_layout_svg.py --check
```

Install the global Linux XKB layout (`basic` or `caps_bksp`):

```sh
./implementations/linux/install.sh
```

Or install the global Windows layout DLL from GitHub Releases in PowerShell:

```powershell
irm https://raw.githubusercontent.com/vimkim/colemakp/main/implementations/windows/scripts/install-release.ps1 | iex
```

Read the normative specification at [`spec/SPEC.md`](./spec/SPEC.md) or consume [`spec/colemakp.json`](./spec/colemakp.json) directly.

## Repository structure

```text
spec/
  colemakp.json                    # Machine-readable ANSI-104 SSOT (47 keys)
  colemakp.schema.json             # Draft 2020-12 JSON Schema
  SPEC.md                          # Normative specification and conformance rules
implementations/
  windows/                         # Global en-US KbdLayerDescriptor C/KLC + installers
  linux/                           # Global XKB symbols/evdev.xml + verifier + installer
scripts/
  generate_layout_svg.py           # Generates assets/readme/layout-{light,dark}.svg
  validate_spec.py                 # Zero-dependency spec, SVG, and README validator
assets/readme/
  hero-{light,dark}.svg
  layout-{light,dark}.svg
  how-it-works-{light,dark}.svg
  source/how-it-works.json
```

## Specification and license

- Current specification version: `1.0.0`.
- Motivation: [The Shift key problem](https://wiki.c2.com/?ShiftKeyProblem).
