# colemakp for Linux (Global XKB)

Pure XKB implementation of `colemakp` (`spec/colemakp.json`) for Linux X11 and Wayland desktops without Korean/CJK IME switching.

> Looking for Korean Dubeolsik Hangul input with `Right Alt` toggling? See [vimkim/colemak-hangul-linux](https://github.com/vimkim/colemak-hangul-linux).

## Variants

Both variants share the `colemakp` XKB layout file (`symbols/colemakp`) and omit `AltGr`:

| Variant | Description | `CapsLock` behavior |
| --- | --- | --- |
| `basic` (default) | `English (Colemakp)` | Untouched (`Caps_Lock`) |
| `caps_bksp` | `English (Colemakp, Caps->Bksp)` | `BackSpace` (`Shift+CapsLock` toggles `Caps_Lock`) |

## Install

```sh
./implementations/linux/install.sh
```

Select a variant explicitly in your desktop environment or pass `--variant caps_bksp` for activation hints:

```sh
./implementations/linux/install.sh --variant caps_bksp
```

The installer copies `symbols/colemakp` to `~/.config/xkb/symbols/colemakp` and merges the `colemakp` layout entry into `~/.config/xkb/rules/evdev.xml` without overwriting unrelated custom layouts.

## Activate

- **KDE Plasma (Wayland / X11)**: Open **System Settings -> Keyboard -> Layouts -> Add**, then search for `English (Colemakp)` or `English (Colemakp, Caps->Bksp)`.
- **GNOME (Wayland / X11)**: Open **Settings -> Keyboard -> Input Sources -> Add -> English**, then select `English (Colemakp)` or `English (Colemakp, Caps->Bksp)`.
- **Hyprland**: Add to `~/.config/hypr/hyprland.conf`:

```ini
input {
    kb_layout = colemakp
    kb_variant = basic # or caps_bksp
}
```

- **X11 (`setxkbmap`)**:

```sh
setxkbmap -I"$HOME/.config/xkb" colemakp -variant basic
# or
setxkbmap -I"$HOME/.config/xkb" colemakp -variant caps_bksp
```

## Verify and regenerate

```sh
python3 implementations/linux/verify.py
python3 implementations/linux/generate_xkb.py --check
```

## Uninstall

```sh
./implementations/linux/install.sh --uninstall
```
