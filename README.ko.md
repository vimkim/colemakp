<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg">
    <img src="./assets/readme/hero-light.svg" width="100%" alt="colemakp — Shift 없이 프로그래밍 기호를 입력하는 Colemak 배열 명세">
  </picture>
</p>

<p align="center"><a href="./README.md">English</a> · <strong>한국어</strong></p>

`colemakp`는 표준 Colemak을 기반으로 만든 OS 중립적 ANSI-104 키보드 배열 명세입니다. 숫자열과 괄호 키의 `base`/`shift` 레이어를 맞바꿔 Shift 없이 프로그래밍 기호를 입력하도록 설계했고, 한국어 등 IME에서 `Right Alt` 한영 전환과 충돌하지 않도록 `AltGr` 레이어를 의도적으로 비워 두었습니다.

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
    <img src="./assets/readme/how-it-works-light.svg" width="100%" alt="spec/colemakp.json이 검증 스크립트, SVG 생성기, Windows/Linux/macOS 구현체로 이어지는 데이터 흐름">
  </picture>
</p>

`spec/colemakp.json`은 ANSI-104 인쇄 가능 키 47개를 W3C `KeyboardEvent.code`, USB HID Usage ID, Windows Set-1 ScanCode와 함께 기록합니다. 외부 의존성이 없는 Python 스크립트가 ASCII 94자 일대일 대응과 스키마·README 정합성을 검증하고, 같은 JSON에서 라이트·다크 배열 SVG를 생성합니다. 이후 OS별 구현체는 이 명세를 직접 소비하므로 배열 규칙이 중복되지 않습니다.

## 빠른 시작

명세, SVG, 영·국문 README 정합성을 검증하고 배열 SVG가 JSON과 일치하는지 확인합니다.

```sh
python scripts/validate_spec.py
python scripts/generate_layout_svg.py --check
```

규범 명세는 [`spec/SPEC.md`](./spec/SPEC.md)에서 읽을 수 있으며, 프로그램에서는 [`spec/colemakp.json`](./spec/colemakp.json)을 바로 파싱하면 됩니다.

## 구현체

| 플랫폼 | 대상 | 상태 |
| --- | --- | --- |
| Windows | [vimkim/colemak-krw](https://github.com/vimkim/colemak-krw) (한글 두벌식 포함 4-변형 불변 Rust TSF IME DLL) | 동작 중 (`main`) |
| Windows (레거시) | MSKLC 인스톨러 바이너리 (`v0.1.0-msklc` 태그) | 보관됨 |
| Linux | [vimkim/colemak-krl](https://github.com/vimkim/colemak-krl) (표준 XKB + `fcitx5` / `kime` Python/`uv` CLI, [issue #1](https://github.com/vimkim/colemakp/issues/1)) | 초기 구현 (`main`, 헤드리스 검증 완료) |
| macOS | `.keylayout` + Karabiner-Elements ([issue #2](https://github.com/vimkim/colemakp/issues/2), 예정 `colemak-kra`) | 예정 |

## 저장소 구조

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

## 명세 및 라이선스

- 현재 명세 버전: `1.0.0` (`v0.1.0-msklc`의 `amd64/colemakp.dll` 테이블과 대조 검증 완료)
- 설계 배경: [Shift key problem](https://wiki.c2.com/?ShiftKeyProblem)
- 기존 MSKLC 인스톨러(`setup.exe`, `*.msi`, `*.dll`)는 Git 이력의 `v0.1.0-msklc` 태그에 그대로 보존되어 있습니다.
