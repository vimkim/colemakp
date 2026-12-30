/* Generated from spec/colemakp.json (v1.0.0, CapsLock -> Backspace) — do not edit manually. */
#include "kbd_abi.h"

static const VK_TO_BIT aVkToBit[] = {
    { VK_SHIFT,   KBDSHIFT },
    { VK_CONTROL, KBDCTRL  },
    { VK_MENU,    KBDALT   },
    { 0,          0        }
};

static const MODIFIERS CharModifiers = {
    aVkToBit,
    3,
    { 0, 1, 2, SHFT_INVALID }
};

static const VK_TO_WCHARS3 aVkToWch3[] = {
    /* Control keys */
    { VK_BACK,   0, { 0x0008, 0x0008, 0x007F } },
    { VK_ESCAPE, 0, { 0x001B, 0x001B, 0x001B } },
    { VK_RETURN, 0, { 0x000D, 0x000D, 0x000A } },
    { VK_CANCEL, 0, { 0x0003, 0x0003, 0x0003 } },
    { VK_SPACE,  0, { 0x0020, 0x0020, WCH_NONE } },
    { VK_OEM_102, 0, { 0x002D, 0x005F, WCH_NONE } },
    { VK_DECIMAL, 0, { 0x002E, 0x002E, WCH_NONE } },
    /* 47 ANSI-104 printable keys from spec/colemakp.json */
    { 0xC0, 0     , { 0x007E, 0x0060, WCH_NONE } }, /* Backquote (VK_OEM_3): '~' / '`' */
    { 0x31, 0     , { 0x0021, 0x0031, WCH_NONE } }, /* Digit1 ('1'): '!' / '1' */
    { 0x32, 0     , { 0x0040, 0x0032, WCH_NONE } }, /* Digit2 ('2'): '@' / '2' */
    { 0x33, 0     , { 0x0023, 0x0033, WCH_NONE } }, /* Digit3 ('3'): '#' / '3' */
    { 0x34, 0     , { 0x0024, 0x0034, WCH_NONE } }, /* Digit4 ('4'): '$' / '4' */
    { 0x35, 0     , { 0x0025, 0x0035, WCH_NONE } }, /* Digit5 ('5'): '%' / '5' */
    { 0x36, 0     , { 0x005E, 0x0036, WCH_NONE } }, /* Digit6 ('6'): '^' / '6' */
    { 0x37, 0     , { 0x0026, 0x0037, WCH_NONE } }, /* Digit7 ('7'): '&' / '7' */
    { 0x38, 0     , { 0x002A, 0x0038, WCH_NONE } }, /* Digit8 ('8'): '*' / '8' */
    { 0x39, 0     , { 0x0028, 0x0039, WCH_NONE } }, /* Digit9 ('9'): '(' / '9' */
    { 0x30, 0     , { 0x0029, 0x0030, WCH_NONE } }, /* Digit0 ('0'): ')' / '0' */
    { 0xBD, 0     , { 0x002D, 0x005F, WCH_NONE } }, /* Minus (VK_OEM_MINUS): '-' / '_' */
    { 0xBB, 0     , { 0x003D, 0x002B, WCH_NONE } }, /* Equal (VK_OEM_PLUS): '=' / '+' */
    { 0x51, CAPLOK, { 0x0071, 0x0051, WCH_NONE } }, /* KeyQ ('Q'): 'q' / 'Q' */
    { 0x57, CAPLOK, { 0x0077, 0x0057, WCH_NONE } }, /* KeyW ('W'): 'w' / 'W' */
    { 0x46, CAPLOK, { 0x0066, 0x0046, WCH_NONE } }, /* KeyE ('F'): 'f' / 'F' */
    { 0x50, CAPLOK, { 0x0070, 0x0050, WCH_NONE } }, /* KeyR ('P'): 'p' / 'P' */
    { 0x47, CAPLOK, { 0x0067, 0x0047, WCH_NONE } }, /* KeyT ('G'): 'g' / 'G' */
    { 0x4A, CAPLOK, { 0x006A, 0x004A, WCH_NONE } }, /* KeyY ('J'): 'j' / 'J' */
    { 0x4C, CAPLOK, { 0x006C, 0x004C, WCH_NONE } }, /* KeyU ('L'): 'l' / 'L' */
    { 0x55, CAPLOK, { 0x0075, 0x0055, WCH_NONE } }, /* KeyI ('U'): 'u' / 'U' */
    { 0x59, CAPLOK, { 0x0079, 0x0059, WCH_NONE } }, /* KeyO ('Y'): 'y' / 'Y' */
    { 0xBA, 0     , { 0x003B, 0x003A, WCH_NONE } }, /* KeyP (VK_OEM_1): ';' / ':' */
    { 0xDB, 0     , { 0x007B, 0x005B, 0x001B   } }, /* BracketLeft (VK_OEM_4): '{' / '[' */
    { 0xDD, 0     , { 0x007D, 0x005D, 0x001D   } }, /* BracketRight (VK_OEM_6): '}' / ']' */
    { 0xDC, 0     , { 0x005C, 0x007C, 0x001C   } }, /* Backslash (VK_OEM_5): '\\' / '|' */
    { 0x41, CAPLOK, { 0x0061, 0x0041, WCH_NONE } }, /* KeyA ('A'): 'a' / 'A' */
    { 0x52, CAPLOK, { 0x0072, 0x0052, WCH_NONE } }, /* KeyS ('R'): 'r' / 'R' */
    { 0x53, CAPLOK, { 0x0073, 0x0053, WCH_NONE } }, /* KeyD ('S'): 's' / 'S' */
    { 0x54, CAPLOK, { 0x0074, 0x0054, WCH_NONE } }, /* KeyF ('T'): 't' / 'T' */
    { 0x44, CAPLOK, { 0x0064, 0x0044, WCH_NONE } }, /* KeyG ('D'): 'd' / 'D' */
    { 0x48, CAPLOK, { 0x0068, 0x0048, WCH_NONE } }, /* KeyH ('H'): 'h' / 'H' */
    { 0x4E, CAPLOK, { 0x006E, 0x004E, WCH_NONE } }, /* KeyJ ('N'): 'n' / 'N' */
    { 0x45, CAPLOK, { 0x0065, 0x0045, WCH_NONE } }, /* KeyK ('E'): 'e' / 'E' */
    { 0x49, CAPLOK, { 0x0069, 0x0049, WCH_NONE } }, /* KeyL ('I'): 'i' / 'I' */
    { 0x4F, CAPLOK, { 0x006F, 0x004F, WCH_NONE } }, /* Semicolon ('O'): 'o' / 'O' */
    { 0xDE, 0     , { 0x0027, 0x0022, WCH_NONE } }, /* Quote (VK_OEM_7): "'" / '"' */
    { 0x5A, CAPLOK, { 0x007A, 0x005A, WCH_NONE } }, /* KeyZ ('Z'): 'z' / 'Z' */
    { 0x58, CAPLOK, { 0x0078, 0x0058, WCH_NONE } }, /* KeyX ('X'): 'x' / 'X' */
    { 0x43, CAPLOK, { 0x0063, 0x0043, WCH_NONE } }, /* KeyC ('C'): 'c' / 'C' */
    { 0x56, CAPLOK, { 0x0076, 0x0056, WCH_NONE } }, /* KeyV ('V'): 'v' / 'V' */
    { 0x42, CAPLOK, { 0x0062, 0x0042, WCH_NONE } }, /* KeyB ('B'): 'b' / 'B' */
    { 0x4B, CAPLOK, { 0x006B, 0x004B, WCH_NONE } }, /* KeyN ('K'): 'k' / 'K' */
    { 0x4D, CAPLOK, { 0x006D, 0x004D, WCH_NONE } }, /* KeyM ('M'): 'm' / 'M' */
    { 0xBC, 0     , { 0x002C, 0x003C, WCH_NONE } }, /* Comma (VK_OEM_COMMA): ',' / '<' */
    { 0xBE, 0     , { 0x002E, 0x003E, WCH_NONE } }, /* Period (VK_OEM_PERIOD): '.' / '>' */
    { 0xBF, 0     , { 0x002F, 0x003F, WCH_NONE } }, /* Slash (VK_OEM_2): '/' / '?' */
    { 0, 0, { 0, 0, 0 } }
};

static const VK_TO_WCHARS2 aVkToWch2[] = {
    { VK_TAB,      0, { 0x0009, 0x0009 } },
    { VK_ADD,      0, { 0x002B, 0x002B } },
    { VK_DIVIDE,   0, { 0x002F, 0x002F } },
    { VK_MULTIPLY, 0, { 0x002A, 0x002A } },
    { VK_SUBTRACT, 0, { 0x002D, 0x002D } },
    { 0, 0, { 0, 0 } }
};

static const VK_TO_WCHARS1 aVkToWch1[] = {
    { VK_NUMPAD0, 0, { 0x0030 } },
    { VK_NUMPAD1, 0, { 0x0031 } },
    { VK_NUMPAD2, 0, { 0x0032 } },
    { VK_NUMPAD3, 0, { 0x0033 } },
    { VK_NUMPAD4, 0, { 0x0034 } },
    { VK_NUMPAD5, 0, { 0x0035 } },
    { VK_NUMPAD6, 0, { 0x0036 } },
    { VK_NUMPAD7, 0, { 0x0037 } },
    { VK_NUMPAD8, 0, { 0x0038 } },
    { VK_NUMPAD9, 0, { 0x0039 } },
    { 0, 0, { 0 } }
};

static const VK_TO_WCHAR_TABLE aVkToWcharTable[] = {
    { (KBD_PTR(const VK_TO_WCHARS1))aVkToWch3, 3, sizeof(aVkToWch3[0]) },
    { (KBD_PTR(const VK_TO_WCHARS1))aVkToWch2, 2, sizeof(aVkToWch2[0]) },
    { (KBD_PTR(const VK_TO_WCHARS1))aVkToWch1, 1, sizeof(aVkToWch1[0]) },
    { 0, 0, 0 }
};

static const USHORT ausVSCtoVK[] = {
    /* 0x00 */ 0x00FF, 0x001B, 0x0031, 0x0032, 0x0033, 0x0034, 0x0035, 0x0036,
    /* 0x08 */ 0x0037, 0x0038, 0x0039, 0x0030, 0x00BD, 0x00BB, 0x0008, 0x0009,
    /* 0x10 */ 0x0051, 0x0057, 0x0046, 0x0050, 0x0047, 0x004A, 0x004C, 0x0055,
    /* 0x18 */ 0x0059, 0x00BA, 0x00DB, 0x00DD, 0x000D, 0x00A2, 0x0041, 0x0052,
    /* 0x20 */ 0x0053, 0x0054, 0x0044, 0x0048, 0x004E, 0x0045, 0x0049, 0x004F,
    /* 0x28 */ 0x00DE, 0x00C0, 0x00A0, 0x00DC, 0x005A, 0x0058, 0x0043, 0x0056,
    /* 0x30 */ 0x0042, 0x004B, 0x004D, 0x00BC, 0x00BE, 0x00BF, 0x01A1, 0x026A,
    /* 0x38 */ 0x00A4, 0x0020, 0x0008, 0x0070, 0x0071, 0x0072, 0x0073, 0x0074,
    /* 0x40 */ 0x0075, 0x0076, 0x0077, 0x0078, 0x0079, 0x0390, 0x0291, 0x0C24,
    /* 0x48 */ 0x0C26, 0x0C21, 0x006D, 0x0C25, 0x0C0C, 0x0C27, 0x006B, 0x0C23,
    /* 0x50 */ 0x0C28, 0x0C22, 0x0C2D, 0x0C2E, 0x002C, 0x00FF, 0x00E2, 0x007A,
    /* 0x58 */ 0x007B, 0x000C, 0x00EE, 0x00F1, 0x00EA, 0x00F9, 0x00F5, 0x00F3,
    /* 0x60 */ 0x00FF, 0x00FF, 0x00FB, 0x002F, 0x007C, 0x007D, 0x007E, 0x007F,
    /* 0x68 */ 0x0080, 0x0081, 0x0082, 0x0083, 0x0084, 0x0085, 0x0086, 0x00ED,
    /* 0x70 */ 0x00FF, 0x00E9, 0x00FF, 0x00C1, 0x00FF, 0x00FF, 0x0087, 0x00FF,
    /* 0x78 */ 0x00FF, 0x00FF, 0x00FF, 0x00EB, 0x0009, 0x00FF, 0x00C2,
};

static const VSC_VK aE0VscToVk[] = {
    { 0x10, 0x01B1 }, { 0x19, 0x01B0 }, { 0x1D, 0x01A3 }, { 0x20, 0x01AD },
    { 0x21, 0x01B7 }, { 0x22, 0x01B3 }, { 0x24, 0x01B2 }, { 0x2E, 0x01AE },
    { 0x30, 0x01AF }, { 0x32, 0x01AC }, { 0x35, 0x016F }, { 0x37, 0x012C },
    { 0x38, 0x01A5 }, { 0x47, 0x0124 }, { 0x48, 0x0126 }, { 0x49, 0x0121 },
    { 0x4B, 0x0125 }, { 0x4D, 0x0127 }, { 0x4F, 0x0123 }, { 0x50, 0x0128 },
    { 0x51, 0x0122 }, { 0x52, 0x012D }, { 0x53, 0x012E }, { 0x5B, 0x015B },
    { 0x5C, 0x015C }, { 0x5D, 0x015D }, { 0x5F, 0x015F }, { 0x65, 0x01AA },
    { 0x66, 0x01AB }, { 0x67, 0x01A8 }, { 0x68, 0x01A9 }, { 0x69, 0x01A7 },
    { 0x6A, 0x01A6 }, { 0x6B, 0x01B6 }, { 0x6C, 0x01B4 }, { 0x6D, 0x01B5 },
    { 0x1C, 0x010D }, { 0x46, 0x0103 },
    { 0, 0 }
};

static const VSC_VK aE1VscToVk[] = {
    { 0x1D, 0x0013 },
    { 0, 0 }
};

static const VSC_LPWSTR aKeyNames[] = {
    { 0x01, L"Esc" }, { 0x0E, L"Backspace" }, { 0x0F, L"Tab" }, { 0x1C, L"Enter" },
    { 0x1D, L"Ctrl" }, { 0x2A, L"Shift" }, { 0x36, L"Right Shift" }, { 0x37, L"Num *" },
    { 0x38, L"Alt" }, { 0x39, L"Space" }, { 0x3A, L"Caps Lock" },
    { 0x3B, L"F1" }, { 0x3C, L"F2" }, { 0x3D, L"F3" }, { 0x3E, L"F4" },
    { 0x3F, L"F5" }, { 0x40, L"F6" }, { 0x41, L"F7" }, { 0x42, L"F8" },
    { 0x43, L"F9" }, { 0x44, L"F10" }, { 0x45, L"Pause" }, { 0x46, L"Scroll Lock" },
    { 0x47, L"Num 7" }, { 0x48, L"Num 8" }, { 0x49, L"Num 9" }, { 0x4A, L"Num -" },
    { 0x4B, L"Num 4" }, { 0x4C, L"Num 5" }, { 0x4D, L"Num 6" }, { 0x4E, L"Num +" },
    { 0x4F, L"Num 1" }, { 0x50, L"Num 2" }, { 0x51, L"Num 3" }, { 0x52, L"Num 0" },
    { 0x53, L"Num Del" }, { 0x54, L"Sys Req" }, { 0x57, L"F11" }, { 0x58, L"F12" },
    { 0, 0 }
};

static const VSC_LPWSTR aKeyNamesExt[] = {
    { 0x1C, L"Num Enter" }, { 0x1D, L"Right Ctrl" }, { 0x35, L"Num /" },
    { 0x37, L"Prnt Scrn" }, { 0x38, L"Right Alt" }, { 0x45, L"Num Lock" },
    { 0x46, L"Break" }, { 0x47, L"Home" }, { 0x48, L"Up" },
    { 0x49, L"Page Up" }, { 0x4B, L"Left" }, { 0x4D, L"Right" },
    { 0x4F, L"End" }, { 0x50, L"Down" }, { 0x51, L"Page Down" },
    { 0x52, L"Insert" }, { 0x53, L"Delete" }, { 0x5B, L"Left Windows" },
    { 0x5C, L"Right Windows" }, { 0x5D, L"Application" },
    { 0, 0 }
};

static const KBDTABLES KbdTables = {
    &CharModifiers,
    aVkToWcharTable,
    0,
    aKeyNames,
    aKeyNamesExt,
    0,
    ausVSCtoVK,
    (BYTE)(sizeof(ausVSCtoVK) / sizeof(ausVSCtoVK[0])),
    aE0VscToVk,
    aE1VscToVk,
    KLLF_VERSION, /* fLocaleFlags: MAKELONG(0, KBD_VERSION) (no AltGr) */
    0,
    0,
    0,
    0, /* dwType */
    0  /* dwSubType */
};

const KBDTABLES * __stdcall KbdLayerDescriptor(void)
{
    return &KbdTables;
}
