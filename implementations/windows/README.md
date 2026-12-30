# colemakp for Windows (Global en-US Keyboard Layout)

Native Windows `KbdLayerDescriptor` (`KBDTABLES`) keyboard layout DLLs generated from `spec/colemakp.json` for global `en-US` use without Hangul/CJK IME switching or `AltGr`.

> Looking for Korean Dubeolsik Hangul input with `Right Alt` toggling? See [vimkim/colemak-hangul-win](https://github.com/vimkim/colemak-hangul-win).

## Variants

| Variant | DLL | Windows display name | `CapsLock` behavior |
| --- | --- | --- | --- |
| `colemakp` (default) | `colemakp.dll` | `Colemakp` | Untouched (`VK_CAPITAL`) |
| `colemakp-caps-bksp` | `colemakp_caps_bksp.dll` | `Colemakp (Caps->Bksp)` | `Backspace` (`VK_BACK`) |

> Note: Native Windows `KBDTABLES` scancode-to-VK tables map `CapsLock` (`0x3a`) directly to `VK_BACK` without a separate `Shift+CapsLock` toggle.

## Quick install (GitHub Release)

Install `colemakp` (no `CapsLock` mapping) in PowerShell:

```powershell
irm https://raw.githubusercontent.com/vimkim/colemakp/main/implementations/windows/scripts/install-release.ps1 | iex
```

To install the `CapsLock -> Backspace` variant from a downloaded release zip, run:

```powershell
.\scripts\install.ps1 -Variant colemakp-caps-bksp
```

## Build from source (MSVC)

Requires Visual Studio Build Tools (C/C++ x64 & x86 toolset) and Python 3.10+:

```powershell
python implementations\windows\generate_kbd.py --check
pwsh -File implementations\windows\build.ps1
python implementations\windows\verify_dll.py
pwsh -File implementations\windows\scripts\install.ps1 -Variant colemakp
```

The C source (`src/*.c`, `src/kbd_abi.h`) compiles cleanly with zero CRT dependencies (`/NOENTRY /DLL`). Standard `.klc` files are also generated under `klc/`.

## Uninstall

```powershell
pwsh -File implementations\windows\scripts\uninstall.ps1 -All
```
