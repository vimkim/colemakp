<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg">
    <img src="./assets/readme/hero-light.svg" width="100%" alt="colemakp — Shift 없이 프로그래밍 기호를 입력하는 Colemak 배열 명세">
  </picture>
</p>

<p align="center"><a href="./README.md">English</a> · <strong>한국어</strong></p>

`colemakp`(Colemak for Programmers)는 표준 ANSI-104 Colemak을 기반으로 숫자열과 괄호 키의 `base`/`shift` 레이어를 맞바꾼 키보드 배열 명세(SSOT)이자 글로벌 구현체 저장소입니다. `AltGr` 레이어를 의도적으로 비워 두어 한국어 IME 저장소에서 `Right Alt` 한영 전환과 충돌 없이 결합할 수 있습니다.

## 자판 배열

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/layout-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/layout-light.svg">
    <img src="./assets/readme/layout-light.svg" width="100%" alt="13개 Shift 반전 기호 키를 강조한 colemakp ANSI-104 자판 배열">
  </picture>
</p>

| 분류 | 대상 키 | Colemak 대비 변경 사항 |
| --- | --- | --- |
| 숫자열 기호 (11개) | `Backquote`, `Digit1`–`Digit0` | `` `1234567890 `` ↔ `` ~!@#$%^&*() `` |
| 괄호 키 (2개) | `BracketLeft`, `BracketRight` | `[]` ↔ `{}` |
| 영문자 및 기타 기호 (34개) | `colemak` 17개, `unchanged` 17개 | 표준 Colemak과 동일 (`-_`, `=+`, `\|` 유지) |
| `AltGr` 레이어 | 없음 (`"altgr": null`) | IME 한영 전환용 `Right Alt` 보존을 위해 제외 |

`CapsLock`→`Backspace`, `Ctrl`/`Win` 단축키 위치 정책, 한글 두벌식 `Right Alt` 전환 같은 선택 확장은 [`spec/SPEC.md`](./spec/SPEC.md)에 별도로 정리했습니다.

## 동작 구조

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/how-it-works-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/how-it-works-light.svg">
    <img src="./assets/readme/how-it-works-light.svg" width="100%" alt="spec/colemakp.json이 검증 스크립트, 생성기, 글로벌 구현체 및 한국어 IME 저장소로 이어지는 데이터 흐름">
  </picture>
</p>

`spec/colemakp.json`은 ANSI-104 인쇄 가능 키 47개를 W3C `KeyboardEvent.code`, USB HID Usage ID, Windows Set-1 ScanCode와 함께 기록합니다. 외부 의존성이 없는 Python 스크립트가 ASCII 94자 일대일 대응과 스키마·README 정합성을 검증하고, 라이트·다크 배열 SVG와 글로벌 Windows/Linux 구현 소스를 생성합니다. 별도 한국어 IME 저장소도 동일한 SSOT 명세를 소비합니다.

## 구현체

### 글로벌 (`Right Alt` 한영 전환 없는 `colemakp`)

한글 전환 없이 순수 영문 `colemakp`만 사용하는 글로벌 사용자를 위한 네이티브 구현체로, `CapsLock` 매핑 여부에 따라 두 가지 변형을 제공합니다.

| 플랫폼 | 변형 | `CapsLock` | 대상 | 안내 |
| --- | --- | --- | --- | --- |
| Windows | `colemakp` | 매핑 없음 (`VK_CAPITAL`) | 네이티브 `KbdLayerDescriptor` DLL (`colemakp.dll`) | [implementations/windows](./implementations/windows/README.md) |
| Windows | `colemakp-caps-bksp` | `Backspace` (`VK_BACK`) | 네이티브 `KbdLayerDescriptor` DLL (`colemakp_caps_bksp.dll`) | [implementations/windows](./implementations/windows/README.md) |
| Linux | `basic` | 매핑 없음 (`Caps_Lock`) | 순수 XKB `colemakp(basic)` (`symbols/colemakp`) | [implementations/linux](./implementations/linux/README.md) |
| Linux | `caps_bksp` | `Backspace` (`Shift+CapsLock`으로 Caps 토글) | 순수 XKB `colemakp(caps_bksp)` (`symbols/colemakp`) | [implementations/linux](./implementations/linux/README.md) |

### 한국어 (`Right Alt` 한영 전환)

Colemak 또는 `colemakp`와 두벌식 한글 입력(`Right Alt` 한영 전환)을 함께 쓰려는 한국어 사용자용 입력기 저장소입니다.

| 플랫폼 | 저장소 | 설명 | 상태 |
| --- | --- | --- | --- |
| Windows | [vimkim/colemak-hangul-win](https://github.com/vimkim/colemak-hangul-win) | 네이티브 Rust TSF IME (4개 불변 DLL, 한국어 기본 README) | 동작 중 (`main`) |
| Linux | [vimkim/colemak-hangul-linux](https://github.com/vimkim/colemak-hangul-linux) | XKB + `fcitx5` / `kime` CLI (4개 변형, 한국어 기본 README) | 동작 중 (`main`) |

### 기타 플랫폼

| 플랫폼 | 대상 | 상태 |
| --- | --- | --- |
| macOS | `.keylayout` + Karabiner-Elements ([issue #2](https://github.com/vimkim/colemakp/issues/2)) | 예정 |

## 빠른 시작

명세, SVG, 생성된 구현체 파일, 영·국문 README 정합성을 검증합니다.

```sh
python scripts/validate_spec.py
python scripts/generate_layout_svg.py --check
```

글로벌 Linux XKB 배열(`basic` / `caps_bksp`)을 설치합니다.

```sh
./implementations/linux/install.sh
```

또는 PowerShell에서 GitHub Releases의 글로벌 Windows 배열 DLL을 설치합니다.

```powershell
irm https://raw.githubusercontent.com/vimkim/colemakp/main/implementations/windows/scripts/install-release.ps1 | iex
```

규범 명세는 [`spec/SPEC.md`](./spec/SPEC.md)에서 읽을 수 있으며, 프로그램에서는 [`spec/colemakp.json`](./spec/colemakp.json)을 바로 파싱하면 됩니다.

## 저장소 구조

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

## 명세 및 라이선스

- 현재 명세 버전: `1.0.0`
- 설계 배경: [Shift key problem](https://wiki.c2.com/?ShiftKeyProblem)
