/* Generated from spec/colemakp.json — do not edit manually. */
#ifndef COLEMAKP_KBD_ABI_H
#define COLEMAKP_KBD_ABI_H

typedef unsigned char      BYTE;
typedef unsigned short     WORD;
typedef unsigned short     USHORT;
typedef unsigned short     WCHAR;
typedef unsigned int       DWORD;

#if defined(BUILD_WOW6432)
#define KBD_PTR(T) T * __ptr64
#else
#define KBD_PTR(T) T *
#endif

#define CAPLOK       0x01
#define WCH_NONE     0xF000
#define SHFT_INVALID 0x0F

#define VK_BACK      0x08
#define VK_TAB       0x09
#define VK_RETURN    0x0D
#define VK_SHIFT     0x10
#define VK_CONTROL   0x11
#define VK_MENU      0x12
#define VK_CAPITAL   0x14
#define VK_ESCAPE    0x1B
#define VK_SPACE     0x20
#define VK_CANCEL    0x03
#define VK_DECIMAL   0x6E
#define VK_ADD       0x6B
#define VK_SUBTRACT  0x6D
#define VK_MULTIPLY  0x6A
#define VK_DIVIDE    0x6F
#define VK_NUMPAD0   0x60
#define VK_NUMPAD1   0x61
#define VK_NUMPAD2   0x62
#define VK_NUMPAD3   0x63
#define VK_NUMPAD4   0x64
#define VK_NUMPAD5   0x65
#define VK_NUMPAD6   0x66
#define VK_NUMPAD7   0x67
#define VK_NUMPAD8   0x68
#define VK_NUMPAD9   0x69
#define VK_OEM_102   0xE2

#define KBDSHIFT     0x01
#define KBDCTRL      0x02
#define KBDALT       0x04

#define KBD_VERSION  1
#define KLLF_VERSION ((DWORD)KBD_VERSION << 16)

typedef struct _VK_TO_BIT {
    BYTE Vk;
    BYTE ModBits;
} VK_TO_BIT, *PVK_TO_BIT;

typedef struct _MODIFIERS {
    KBD_PTR(const VK_TO_BIT) pVkToBit;
    WORD wMaxModBits;
    BYTE ModNumber[4];
} MODIFIERS, *PMODIFIERS;

typedef struct _VK_TO_WCHARS1 {
    BYTE VirtualKey;
    BYTE Attributes;
    WCHAR wch[1];
} VK_TO_WCHARS1;

typedef struct _VK_TO_WCHARS2 {
    BYTE VirtualKey;
    BYTE Attributes;
    WCHAR wch[2];
} VK_TO_WCHARS2;

typedef struct _VK_TO_WCHARS3 {
    BYTE VirtualKey;
    BYTE Attributes;
    WCHAR wch[3];
} VK_TO_WCHARS3;

typedef struct _VK_TO_WCHAR_TABLE {
    KBD_PTR(const VK_TO_WCHARS1) pVkToWchars;
    BYTE nModifications;
    BYTE cbSize;
} VK_TO_WCHAR_TABLE;

typedef struct _VSC_VK {
    BYTE Vsc;
    USHORT Vk;
} VSC_VK;

typedef struct _VSC_LPWSTR {
    BYTE vsc;
    KBD_PTR(const WCHAR) pwsz;
} VSC_LPWSTR;

typedef struct _KBDTABLES {
    KBD_PTR(const MODIFIERS) pCharModifiers;
    KBD_PTR(const VK_TO_WCHAR_TABLE) pVkToWcharTable;
    KBD_PTR(const void) pDeadKey;
    KBD_PTR(const VSC_LPWSTR) pKeyNames;
    KBD_PTR(const VSC_LPWSTR) pKeyNamesExt;
    KBD_PTR(const void) pKeyNamesDead;
    KBD_PTR(const USHORT) pusVSCtoVK;
    BYTE bMaxVSCtoVK;
    KBD_PTR(const VSC_VK) pVSCtoVK_E0;
    KBD_PTR(const VSC_VK) pVSCtoVK_E1;
    DWORD fLocaleFlags;
    BYTE nLgMax;
    BYTE cbLgEntry;
    KBD_PTR(const void) pLigature;
    DWORD dwType;
    DWORD dwSubType;
} KBDTABLES, *PKBDTABLES;

#endif
