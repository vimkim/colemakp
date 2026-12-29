# colemakp Specification (v1.0.0)

`colemakp` is an OS-agnostic keyboard layout specification built on standard ANSI-104 Colemak. It reduces Shift chording during programming by swapping the `base` and `shift` symbols on the number row and square/curly bracket keys.

The machine-readable single source of truth (SSOT) is [`colemakp.json`](./colemakp.json), validated against [`colemakp.schema.json`](./colemakp.schema.json).

## 1. Purpose and motivation

Standard US layouts place frequently used programming symbols behind `Shift`, which contributes to the [Shift key problem](https://wiki.c2.com/?ShiftKeyProblem). `colemakp` keeps standard Colemak alphabetic muscle memory intact and swaps only 13 keys so common delimiters and operators are typed unshifted.

## 2. Scope and physical key identifiers

- **Geometry**: `ANSI-104` (47 printable non-space keys across 4 rows).
- **Primary key ID**: W3C `KeyboardEvent.code` (e.g., `Backquote`, `Digit1`, `KeyE`, `BracketLeft`).
- **Secondary hardware IDs**: USB HID Usage ID (Keyboard/Keypad page `0x07`) and Windows Set-1 ScanCode.
- **Character set**: Exact bijection over all 94 printable non-space ASCII characters (`0x21` through `0x7e`).

## 3. Core layers

`colemakp` v1.0 defines exactly two mandatory layers:

- `base`: unshifted output.
- `shift`: output when `Shift` is active.

`AltGr` (`Right Alt` modifier layer) is intentionally omitted (`"altgr": null`). This prevents conflicts with CJK input methods such as Korean Dubeolsik, where `Right Alt` serves as the Hangul/English toggle key.

## 4. Normative key table

Key origin classification:

- `unchanged` (**17** keys): identical to both QWERTY and Colemak.
- `colemak` (**17** keys): remapped by standard Colemak relative to QWERTY.
- `colemakp_swap` (**13** keys): `base` and `shift` swapped relative to standard Colemak.

### Row 1 (number row, 13 keys)

| Code | HID | ScanCode | QWERTY | Colemak | colemakp | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| `Backquote` | `0x35` | `0x29` | `` ` `` / `~` | `` ` `` / `~` | `~` / `` ` `` | `colemakp_swap` |
| `Digit1` | `0x1e` | `0x02` | `1` / `!` | `1` / `!` | `!` / `1` | `colemakp_swap` |
| `Digit2` | `0x1f` | `0x03` | `2` / `@` | `2` / `@` | `@` / `2` | `colemakp_swap` |
| `Digit3` | `0x20` | `0x04` | `3` / `#` | `3` / `#` | `#` / `3` | `colemakp_swap` |
| `Digit4` | `0x21` | `0x05` | `4` / `$` | `4` / `$` | `$` / `4` | `colemakp_swap` |
| `Digit5` | `0x22` | `0x06` | `5` / `%` | `5` / `%` | `%` / `5` | `colemakp_swap` |
| `Digit6` | `0x23` | `0x07` | `6` / `^` | `6` / `^` | `^` / `6` | `colemakp_swap` |
| `Digit7` | `0x24` | `0x08` | `7` / `&` | `7` / `&` | `&` / `7` | `colemakp_swap` |
| `Digit8` | `0x25` | `0x09` | `8` / `*` | `8` / `*` | `*` / `8` | `colemakp_swap` |
| `Digit9` | `0x26` | `0x0a` | `9` / `(` | `9` / `(` | `(` / `9` | `colemakp_swap` |
| `Digit0` | `0x27` | `0x0b` | `0` / `)` | `0` / `)` | `)` / `0` | `colemakp_swap` |
| `Minus` | `0x2d` | `0x0c` | `-` / `_` | `-` / `_` | `-` / `_` | `unchanged` |
| `Equal` | `0x2e` | `0x0d` | `=` / `+` | `=` / `+` | `=` / `+` | `unchanged` |

### Row 2 (top alpha row, 13 keys)

| Code | HID | ScanCode | QWERTY | Colemak | colemakp | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| `KeyQ` | `0x14` | `0x10` | `q` / `Q` | `q` / `Q` | `q` / `Q` | `unchanged` |
| `KeyW` | `0x1a` | `0x11` | `w` / `W` | `w` / `W` | `w` / `W` | `unchanged` |
| `KeyE` | `0x08` | `0x12` | `e` / `E` | `f` / `F` | `f` / `F` | `colemak` |
| `KeyR` | `0x15` | `0x13` | `r` / `R` | `p` / `P` | `p` / `P` | `colemak` |
| `KeyT` | `0x17` | `0x14` | `t` / `T` | `g` / `G` | `g` / `G` | `colemak` |
| `KeyY` | `0x1c` | `0x15` | `y` / `Y` | `j` / `J` | `j` / `J` | `colemak` |
| `KeyU` | `0x18` | `0x16` | `u` / `U` | `l` / `L` | `l` / `L` | `colemak` |
| `KeyI` | `0x0c` | `0x17` | `i` / `I` | `u` / `U` | `u` / `U` | `colemak` |
| `KeyO` | `0x12` | `0x18` | `o` / `O` | `y` / `Y` | `y` / `Y` | `colemak` |
| `KeyP` | `0x13` | `0x19` | `p` / `P` | `;` / `:` | `;` / `:` | `colemak` |
| `BracketLeft` | `0x2f` | `0x1a` | `[` / `{` | `[` / `{` | `{` / `[` | `colemakp_swap` |
| `BracketRight` | `0x30` | `0x1b` | `]` / `}` | `]` / `}` | `}` / `]` | `colemakp_swap` |
| `Backslash` | `0x31` | `0x2b` | `\` / `\|` | `\` / `\|` | `\` / `\|` | `unchanged` |

### Row 3 (home row, 11 keys)

| Code | HID | ScanCode | QWERTY | Colemak | colemakp | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| `KeyA` | `0x04` | `0x1e` | `a` / `A` | `a` / `A` | `a` / `A` | `unchanged` |
| `KeyS` | `0x16` | `0x1f` | `s` / `S` | `r` / `R` | `r` / `R` | `colemak` |
| `KeyD` | `0x07` | `0x20` | `d` / `D` | `s` / `S` | `s` / `S` | `colemak` |
| `KeyF` | `0x09` | `0x21` | `f` / `F` | `t` / `T` | `t` / `T` | `colemak` |
| `KeyG` | `0x0a` | `0x22` | `g` / `G` | `d` / `D` | `d` / `D` | `colemak` |
| `KeyH` | `0x0b` | `0x23` | `h` / `H` | `h` / `H` | `h` / `H` | `unchanged` |
| `KeyJ` | `0x0d` | `0x24` | `j` / `J` | `n` / `N` | `n` / `N` | `colemak` |
| `KeyK` | `0x0e` | `0x25` | `k` / `K` | `e` / `E` | `e` / `E` | `colemak` |
| `KeyL` | `0x0f` | `0x26` | `l` / `L` | `i` / `I` | `i` / `I` | `colemak` |
| `Semicolon` | `0x33` | `0x27` | `;` / `:` | `o` / `O` | `o` / `O` | `colemak` |
| `Quote` | `0x34` | `0x28` | `'` / `"` | `'` / `"` | `'` / `"` | `unchanged` |

### Row 4 (bottom alpha row, 10 keys)

| Code | HID | ScanCode | QWERTY | Colemak | colemakp | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| `KeyZ` | `0x1d` | `0x2c` | `z` / `Z` | `z` / `Z` | `z` / `Z` | `unchanged` |
| `KeyX` | `0x1b` | `0x2d` | `x` / `X` | `x` / `X` | `x` / `X` | `unchanged` |
| `KeyC` | `0x06` | `0x2e` | `c` / `C` | `c` / `C` | `c` / `C` | `unchanged` |
| `KeyV` | `0x19` | `0x2f` | `v` / `V` | `v` / `V` | `v` / `V` | `unchanged` |
| `KeyB` | `0x05` | `0x30` | `b` / `B` | `b` / `B` | `b` / `B` | `unchanged` |
| `KeyN` | `0x11` | `0x31` | `n` / `N` | `k` / `K` | `k` / `K` | `colemak` |
| `KeyM` | `0x10` | `0x32` | `m` / `M` | `m` / `M` | `m` / `M` | `unchanged` |
| `Comma` | `0x36` | `0x33` | `,` / `<` | `,` / `<` | `,` / `<` | `unchanged` |
| `Period` | `0x37` | `0x34` | `.` / `>` | `.` / `>` | `.` / `>` | `unchanged` |
| `Slash` | `0x38` | `0x35` | `/` / `?` | `/` / `?` | `/` / `?` | `unchanged` |

## 5. Optional extensions

Extensions are intentionally separated from the core 47-key character map so implementations can tailor OS-specific ergonomics without breaking compatibility:

| Extension | Status | Default / Recommendation | Notes |
| --- | --- | --- | --- |
| `capslock_as_backspace` | Optional | Recommended (`base`: `Backspace`, `shift`: `CapsLock`) | `CapsLock` (`0x39` / `0x3a`). Should be user-toggleable. |
| `shortcut_mapping` | Optional | `colemak` (`options`: `colemak`, `qwerty`) | Controls whether `Ctrl`/`Alt`/`Win` chords follow Colemak or physical QWERTY positions. |
| `korean_dubeolsik_toggle` | Optional | `AltRight` (`0xe6` / `0xe038`) | Supported cleanly because `AltGr` is omitted. |

## 6. Conformance requirements

An implementation claiming `colemakp v1.0` compliance must:

1. Produce the exact `base` and `shift` outputs specified in `spec/colemakp.json` for all 47 ANSI-104 printable keys.
2. Not remap `Right Alt` to an `AltGr` symbol layer when running in a configuration targeting CJK/Korean IME switching.
3. Document clearly which optional extensions from section 5 are enabled by default and whether they can be toggled.
4. Keep `CapsLock` behavior explicit if remapped, since `v0.1.0-msklc` did not remap `CapsLock`.

## 7. Versioning and legacy archive

- **`v1.0.0`**: Current OS-agnostic JSON SSOT specification.
- **`v0.1.0-msklc`**: Git tag archiving the original Windows MSKLC installer binaries (`setup.exe`, `*.msi`, `*.dll`). The 47-key `base`/`shift` mapping in `spec/colemakp.json` matches the verified `KBDTABLES` descriptor from `amd64/colemakp.dll` in `v0.1.0-msklc`.
