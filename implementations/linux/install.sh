#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SYMBOLS_SRC="${SCRIPT_DIR}/symbols/colemakp"
CONFIG_HOME="${XDG_CONFIG_HOME:-${HOME}/.config}"
VARIANT="basic"
DRY_RUN=false
UNINSTALL=false

usage() {
    cat <<'EOF'
Usage: install.sh [options]

Install or uninstall the global colemakp XKB layout (no Hangul/IME toggle)
into $XDG_CONFIG_HOME/xkb (default: ~/.config/xkb).

Options:
  --variant <basic|caps_bksp>  Variant to highlight after install (default: basic)
  --config-home <dir>          Override XDG config directory (default: ~/.config)
  --dry-run                    Validate and print planned actions without writing
  --uninstall                  Remove colemakp symbols and evdev.xml entry
  -h, --help                   Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --variant)
            VARIANT="${2:-}"
            shift 2
            ;;
        --config-home)
            CONFIG_HOME="${2:-}"
            shift 2
            ;;
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --uninstall)
            UNINSTALL=true
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "Unknown option: $1" >&2
            usage >&2
            exit 2
            ;;
    esac
done

case "${VARIANT}" in
    basic|caps_bksp) ;;
    *)
        echo "Invalid --variant '${VARIANT}'; expected 'basic' or 'caps_bksp'" >&2
        exit 2
        ;;
esac

if [[ ! -f "${SYMBOLS_SRC}" ]]; then
    echo "Missing source file: ${SYMBOLS_SRC}" >&2
    exit 1
fi

XKB_DIR="${CONFIG_HOME}/xkb"
TARGET_SYMBOLS="${XKB_DIR}/symbols/colemakp"
TARGET_EVDEV="${XKB_DIR}/rules/evdev.xml"

if [[ "${UNINSTALL}" == true ]]; then
    if [[ "${DRY_RUN}" == true ]]; then
        echo "[dry-run] Would remove ${TARGET_SYMBOLS} and colemakp entry from ${TARGET_EVDEV}"
        exit 0
    fi
    if [[ -e "${TARGET_SYMBOLS}" || -L "${TARGET_SYMBOLS}" ]]; then
        rm -f "${TARGET_SYMBOLS}"
        echo "Removed ${TARGET_SYMBOLS}"
    fi
    if [[ -f "${TARGET_EVDEV}" ]]; then
        python3 - "${TARGET_EVDEV}" <<'PY'
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

evdev_path = Path(sys.argv[1])
tree = ET.parse(evdev_path)
root = tree.getroot()
layout_list = root.find("layoutList")
if layout_list is not None:
    for layout in list(layout_list.findall("layout")):
        name_el = layout.find("./configItem/name")
        if name_el is not None and (name_el.text or "").strip() == "colemakp":
            layout_list.remove(layout)
    if len(list(layout_list)) == 0:
        evdev_path.unlink()
        print(f"Removed empty {evdev_path}")
        raise SystemExit(0)
ET.indent(tree, space="  ")
tree.write(evdev_path, encoding="utf-8", xml_declaration=True)
print(f"Updated {evdev_path} (removed colemakp entry)")
PY
    fi
    exit 0
fi

# Validate both variants with xkbcli or xkbcomp before touching user config.
if command -v xkbcli >/dev/null 2>&1; then
    for v in basic caps_bksp; do
        xkbcli compile-keymap --include "${SCRIPT_DIR}" --include-defaults --layout colemakp --variant "${v}" --test >/dev/null
    done
elif command -v xkbcomp >/dev/null 2>&1; then
    for v in basic caps_bksp; do
        printf 'xkb_keymap { xkb_keycodes { include "evdev+aliases(qwerty)" }; xkb_types { include "complete" }; xkb_compat { include "complete" }; xkb_symbols { include "pc+colemakp(%s)+inet(evdev)" }; xkb_geometry { include "pc(pc105)" }; };\n' "${v}" \
            | xkbcomp -w0 -I"${SCRIPT_DIR}" -xkb - - >/dev/null
    done
else
    echo "Warning: neither xkbcli nor xkbcomp found; skipping keymap compile check" >&2
fi

if [[ "${DRY_RUN}" == true ]]; then
    echo "[dry-run] Would install ${TARGET_SYMBOLS}"
    echo "[dry-run] Would merge colemakp layout into ${TARGET_EVDEV}"
    exit 0
fi

mkdir -p "${XKB_DIR}/symbols" "${XKB_DIR}/rules"
cp "${SYMBOLS_SRC}" "${TARGET_SYMBOLS}"

python3 - "${TARGET_EVDEV}" <<'PY'
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

evdev_path = Path(sys.argv[1])
if evdev_path.exists():
    tree = ET.parse(evdev_path)
    root = tree.getroot()
else:
    root = ET.Element("xkbConfigRegistry", {"version": "1.1"})
    tree = ET.ElementTree(root)

layout_list = root.find("layoutList")
if layout_list is None:
    layout_list = ET.SubElement(root, "layoutList")

for existing in list(layout_list.findall("layout")):
    name_el = existing.find("./configItem/name")
    if name_el is not None and (name_el.text or "").strip() == "colemakp":
        layout_list.remove(existing)

colemakp_xml = ET.fromstring(
    """<layout>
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
    </layout>"""
)
layout_list.append(colemakp_xml)
ET.indent(tree, space="  ")
tree.write(evdev_path, encoding="utf-8", xml_declaration=True)
PY

echo "Installed ${TARGET_SYMBOLS}"
echo "Updated ${TARGET_EVDEV}"
echo ""
echo "Activation examples (selected variant: ${VARIANT}):"
echo "  X11:       setxkbmap -I\"${XKB_DIR}\" colemakp -variant ${VARIANT}"
echo "  Hyprland:  kb_layout = colemakp / kb_variant = ${VARIANT}"
echo "  KDE/GNOME: Select 'English (Colemakp)' or 'English (Colemakp, Caps->Bksp)' in Keyboard settings"
