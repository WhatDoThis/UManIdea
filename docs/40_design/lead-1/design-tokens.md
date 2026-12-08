# 덧칠 순서+ 디자인 토큰 (팀장 1 통합본, 안B 먹판 형광)

> 목적: 5부서·6부서·8팀이 그대로 붙여 쓰는 색·기호·글자·간격·반경·모션 값 고정
> 결론: 안B 먹판 형광 확정 — 본문 대비 최소 5.37:1, 칸 경계·기호 최소 4.29:1, 색각 3유형 ΔE00 최소 13.0
> 작성: 2026-12-08, 디자인 부서 팀장 1 / 원자료 `members/m2_design-tokens.md` / 견본 `samples/tokens.html` / 유형: 레퍼런스
> 적용 범위: **G2 덧칠+ 빌드부터, E0-0 동결본 불변** (기준값 v3 5장 D9) / 적용 시점 해석 [추정: D9 해석, 등재 요청 R6]
> 검수 1회차 반영 (2026-12-08, 부서장): Q5 (4장 회색조·계산 조건·유형별 최소 쌍, 5장 목표판 축소판), Q8 (머리말 적용 범위), Q11 (3장 종이결 보조 대비), Q4 (3장 계산식 URL)
> 검수 2회차 반영 (2026-12-08, 부서장): Q8 (8장 근거 = 기준값 5장 동결본, 행 번호 → 12장 부록, 상한 [추정]), Q12 (8장 리듬 토큰 5종, 9장 CSS 블록 누락 토큰 병합), Q13 (5·7장 칸 크기 실측 표, 비표준 태그 정정)
> 검수 3회차 반영 (2026-12-08, 수정 팀장): Q3 (5장 캡처 현행 표기), Q4 (3장 `--hl-warn-text` 행), Q5 (4장 출처·자체 기준, 5장 E0-0 O·B 우선 시험), Q12 (9장 단일 원본·변수 수 대조, 10장 #3 잠정 사용) → `_correction-log.md`

## 목차

1. 사용 규칙
2. 색 토큰
3. 대비 (글자·칸)
4. 색각 구분
5. 색별 기호
6. 글자
7. 간격·반경
8. 모션
9. 공유 CSS 블록
10. 통합 시 정정 사항
11. 근거·한계
12. 부록: 동결본 열람 행

## 1. 사용 규칙

| 구분 | 규칙 |
|---|---|
| 글자 | 3장 허용 조합만, `--on-ink` = 먹 바탕 전용 |
| 판 | 칸 면 = `--ink-*` 불투명 + `--sym` 기호, `--op-*` 칸 안 금지 |
| 방울 링 | 링 양쪽 `--ring-sep` 먹 분리선 필수 |
| 아이콘 | 선 = `--fg` · `--icon-stroke`, `--icon-plate` = 장식 (paper 대비 1.84) |
| 강조 | `--hl-warn-text` 판 위 전용 (paper 위 1.23 금지) |
| 모션 | 시간값은 변수로만 → 움직임 줄이기 일괄 0 |

## 2. 색 토큰

| 토큰 | 값 | 용도 |
|---|---|---|
| `--paper` | `#f4efe4` | 화면 바탕 (동결본 유지) |
| `--surface` | `#fffdf8` | 카드·버튼 바탕 |
| `--note` | `#fff3c4` | 안내 상자 |
| `--fg` / `--fg-soft` | `#1d1b18` / `#5e574b` | 본문 / 보조 글자 |
| `--on-ink` | `#fbf7ee` | 먹 바탕 위 글자 |
| `--warn` / `--ok` / `--focus` | `#b3261e` / `#1f6f43` / `#1f64d8` | 실패 / 성공 / 포커스 링 3px |
| `--plate` / `--blank` / `--plate-line` | `#1d1b18` / `#2b2824` / `#8f877a` | 먹판 / 빈칸 / 빈칸 점선·중앙 점 |
| `--outline` / `--sym` | `#1d1b18` | 칸 외곽선 2px / 기호 |
| `--ink-r` `-b` `-y` | `#ff3d6e` `#4a86ff` `#fff04a` | 빨강 · 파랑 · 노랑 |
| `--ink-g` `-p` `-o` | `#2fd6b0` `#e9a6ff` `#ff8f1f` | 초록 · 보라 · 주황 |
| `--hl-key-outer` / `-inner` | `#fffdf8` / `#1d1b18` | 열쇠 방울 이중 고리 |
| `--hl-warn-text` | `#ffd54a` | 판 위 강조 노랑 |
| `--icon-plate` | `#aab4bd` | 아이콘 판 면 |
| `--op-alpha` / `--op-blend` | `.72` / `multiply` | 판 밖 오버프린트 장식 |
| `--op-shift-x` / `-y` | `2px` / `-1px` | 판 어긋남 (판 밖 기준값) |

## 3. 대비 (글자·칸)

| 글자 \ 배경 | paper | surface | note | 먹 버튼 |
|---|---:|---:|---:|---:|
| `--fg` | 14.98 | 16.90 | 15.44 | - |
| `--fg-soft` | 6.23 | 7.02 | 6.42 | 금지 2.41 |
| `--warn` | 5.70 | 6.43 | 5.87 | 금지 2.63 |
| `--ok` | 5.37 | 6.05 | 5.53 | 금지 2.79 |
| `--on-ink` | 금지 1.07 | 금지 1.05 | 금지 1.04 | 16.07 |

| 색 | ↔ 빈칸 | ↔ 외곽선·기호 |
|:---:|---:|---:|
| R | 4.29 | 5.03 |
| B | 4.29 | 5.03 |
| Y | 12.44 | 14.58 |
| G | 7.94 | 9.30 |
| P | 7.94 | 9.30 |
| O | 6.43 | 7.53 |

| 강조 글자 \ 판 배경 | plate `#1d1b18` | blank `#2b2824` | paper |
|---|---:|---:|---:|
| `--hl-warn-text` `#ffd54a` | 12.17 | 10.39 | 금지 1.23 |

- 출처: `adopted/tools/ring_contrast.py` → `ring_contrast_output.txt` [확인: 2026-12-08, 검수 3회차 검수자 계산 12.17·10.39 일치]
- 기준: 본문 ≥ 4.5 (https://www.w3.org/TR/WCAG21/#contrast-minimum), 비글자 ≥ 3 (https://www.w3.org/TR/WCAG21/#non-text-contrast)
- 계산식: WCAG 상대 휘도 (https://www.w3.org/TR/WCAG21/#dfn-relative-luminance), 스크립트 `members/m2_contrast.py`
- 13px 캡션 허용 조합: `--fg` / `--fg-soft` on paper·surface·note (≥ 6.23), `--on-ink` on 먹 버튼 (16.07)
- 판 내부: 판 ↔ 빈칸 1.17 → 빈칸 식별 = 점선 4.13 + 중앙 점
- 종이결 위 글자 (보호 영역 적용, 2026-12-08 부서장 재측정)
  - `paper-ink-bg.html`: 본문 ≥ 13.93 / 보조 5.79~5.90 (360·1280px × 배율 1·1.5·2, 시드 4종) [확인: `adopted/tools/paper_measure_output.txt`]
  - `stage-clear.html` 종이결: 본문 13.94~14.03 / 보조 5.79~5.83 [확인: `adopted/tools/stage_measure_output.json`]
  - 수정 전 기록 본문 12.56~ / 보조 5.22~5.54 = 섬유가 보호 영역 안까지 그려진 판본 (원 기록 6.66 = 재현 불가, 삭제)
  - 보조 < 4.5 시 pad 20 → 32 → 44px → 44px + 보호 영역 종이결 1/2 자동 단계 (발동 관측 0회)
- 출처: `members/m2_contrast.py` 실행 출력 `members/m2_contrast_output.txt` [확인: 2026-12-08]

## 4. 색각 구분

- 결론: 색각 3유형 ΔE00 최소 13.0 통과, **회색조(전색맹 근사)에서 R=B·G=P 같은 명도 → 기호가 유일 단서**
- 계산 조건: Machado 2009 행렬 **심도 1.0**, **선형 sRGB**에 적용, CIELAB **D65**, CIEDE2000 [확인: `adopted/tools/cvd_gray_check.py`]
  - Machado 2009: https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html
  - CIEDE2000: http://www2.ece.rochester.edu/~gsharma/ciede2000/

| 팔레트 | 정상 | 제1색각 | 제2색각 | 제3색각 |
|---|---:|---:|---:|---:|
| 현행 동결본 | 18.3 | 4.8 | 2.4 (B↔P) | 12.6 |
| 안A | 27.1 | 14.8 | 11.5 | 9.1 |
| **안B (확정)** | 28.8 | 13.0 | 13.6 | 13.0 |

- 값 = 6색 15쌍 ΔE00 최소, 출처 `members/m2_contrast_output.txt` [확인: 2026-12-08] (안B 행 재계산 = `adopted/tools/cvd_gray_check_output.txt`)
- 방울 링 ↔ 윗색 30순서쌍: 색각 ΔE00 최소 13.0 통과, 명도 대비 최소 1.00 → **먹 분리선 1px 필수** (적용 시 5.03)
- ΔE00 ≥ 10 = 4부서 자체 합격 기준 [추정: 외부 출처 없음, 사람 변별 미실측 → E0-0]

### 4.1 유형별 최소 3쌍 (안B, ΔE00)

| 유형 | 1위 | 2위 | 3위 |
|---|---|---|---|
| 정상 | B·P 28.8 | R·P 29.7 | Y·O 33.0 |
| 제1색각 | B·P 13.0 | Y·O 19.6 | G·O 22.7 |
| 제2색각 | Y·O 13.6 | R·O 16.1 | R·G 17.0 |
| 제3색각 | R·O 13.0 | B·G 18.4 | P·O 18.7 |
| 회색조 | **R·B 0.0** | **G·P 0.0** | P·O 5.2 |

- 출처: `adopted/tools/cvd_gray_check_output.txt` [확인: 2026-12-08 재실행 동일] (회색조 P·O·G·O 5.2 포함)

### 4.2 회색조 동일 명도 쌍과 대응

| 쌍 | 상대 휘도 | ↔ 빈칸 | 회색조 ΔE00 | 대응 |
|---|---|---:|---:|---|
| R·B | 0.2572 / 0.2573 | 4.29 / 4.29 | 0.0 | 기호 마름모 ↔ 물결 (먹, 대비 5.03) |
| G·P | 0.5183 / 0.5182 | 7.94 / 7.94 | 0.0 | 기호 반원 ↔ 점 네 개 (먹, 대비 9.30) |
| P·O, G·O | - | - | 5.2 | 근접, 기호 병기 |

1) 색이 나오는 모든 칸 = 기호 필수 (내 판·목표판·색 칩·결과 카드)
2) 목표판처럼 작은 칸도 기호 축소판 ≥ 10px (채택 견본 12px) → 5장
3) 방울 표식 = 모서리 순번 배지 → 칸 중앙 기호 가림 0
4) 회색조 확인 견본: `samples/tokens.html` 회색조 보기, 캡처 `adopted/captures/tokens_360_gray.jpg`
5) 명도 분리 팔레트 재탐색 = 후속 #6 (`_adoption.md` 5장), 기호 필수 규칙은 재탐색 결과와 무관하게 유지

## 5. 색별 기호

| 색 | 기호 | 그리기 | 기호 대비 | 12px 화소 |
|:---:|---|---|---:|---:|
| R | 마름모 | 채움 | 5.03 | 60 |
| B | 물결 두 줄 | 선 3 | 5.03 | 64 |
| Y | 세로 막대 | 채움 | 14.58 | 40 |
| G | 아래 반원 | 채움 | 9.30 | 44 |
| P | 점 네 개 | 채움 | 9.30 | 44 |
| O | 꺾쇠 | 선 4 | 7.53 | 32 |

- 형태 = 동결본 기존 단일안 경로 그대로 [확인: m2 8장]
- 변경 1건: 기호색 `inkOn` 흰/잉크 자동 → 먹 단일 (6색 모두 ≥ 5.03)
- 영향: `engine/symbols.js` 수정본 = 8팀 관할, 메인 승인 후
- 12px 판독 = 작성자 관찰 [미확인: 사람 변별 시험 전], 캡처 `docs/40_design/lead-1/samples/_shots/m2_symbols_12px.jpg` = **현행** (안B 6색·먹 단일 기호, 2026-12-08 수정 팀장 열람 대조 [확인])
- E0-0 우선 시험: O(꺾쇠, 12px 화소 32 = 최소)·B(물결 선 3) 12px → 판정 = 외부 6명 중 5명 이상 기호만 보고 색 이름 정답 시 통과, 미달 시 기호 굵기 +1 또는 14px [추정: 4부서 자체 기준]
- 최소 크기: 목표판 칸 18px (화면 폭 무관 고정) = 기호 12px, 하한 10px [확인: 실측 `adopted/tools/sizes_output.json`]

| 화면 폭(px) | 배율 | 목표판 칸(px) | 목표판 기호(px) | 내 판 칸(px) | 내 판 기호(px) |
|---:|---:|---:|---:|---:|---:|
| 320 | 2 | 18 | 12 | 39.2 | 20.4 |
| 360 | 2 | 18 | 12 | 45.8 | 23.8 |
| 375 | 2 | 18 | 12 | 45.8 | 23.8 |
| 412 | 2 | 18 | 12 | 45.8 | 23.8 |
| 768 | 1 | 18 | 12 | 45.8 | 23.8 |
| 1280 | 1 | 18 | 12 | 45.8 | 23.8 |

- 출처: `adopted/samples/stage-clear.html` 실측, 도구 `adopted/tools/sizes.mjs` (2026-12-08) [확인]
- 내 판 = 클리어 시안 판 (최대 폭 336px, 6×6) / 게임 판 칸 크기 = 7장 아래 행 (5×5·6×6 계산값)
- 320px 내 판 칸 39.2px < `--tap-min` 44px → 미해결 #12 (`_summary.md`)

## 6. 글자

- `--font-sans`: `system-ui, -apple-system, "Segoe UI", "Malgun Gothic", "Apple SD Gothic Neo", "Noto Sans KR", sans-serif`
- `--font-mono`: `ui-monospace, "Cascadia Mono", Consolas, "D2Coding", monospace`
- 원격 글꼴 0, 설치된 경우만 사용

| 단계 | 토큰 | 크기(px) | 굵기 | 줄간 |
|---|---|---:|---:|---:|
| 제목 1 | `--fs-h1` | 28 | 800 | 1.5 |
| 제목 2 | `--fs-h2` | 23 | 800 | 1.5 |
| 제목 3 | `--fs-h3` | 19 | 700 | 1.5 |
| 본문 | `--fs-body` | 16 | 400 | 1.6 |
| 보조 | `--fs-sm` | 14 | 400 | 1.6 |
| 캡션 | `--fs-cap` | 13 | 400 | 1.6 |

## 7. 간격·반경

| 토큰 | 값 | 용도 |
|---|---|---|
| `--sp-1` ~ `--sp-8` | 2 / 4 / 8 / 12 / 16 / 24 / 32 / 48 px | 4px 기반 |
| `--tap-min` | 44px | 누름 대상 최소 |
| `--board-gap` / `--board-pad` | 3px / 5px | 칸 틈 / 판 안쪽 여백 |
| `--cell-outline` | 2px | 색 칸 외곽선 |
| `--ring-w` / `--ring-sep` | 3px / 1px | 방울 링 / 먹 분리선 |
| `--icon-stroke` | 2 | 아이콘 선 (24 격자) |
| `--r-cell` / `--r-plate` / `--r-btn` / `--r-card` | 3 / 10 / 10 / 14 px | 칸 < 판·버튼 < 카드 |
| `--r-round` | 50% | 방울 표식 |

- 360px 게임 판 칸 크기 (토큰 5/3px 적용): 5×5 62.8px · 6×6 51.8px [확인: 계산, m3 11장 3)]
- 클리어 시안 판·목표판 칸 = 5장 화면 폭별 표 (실측, 목표판 18px)

## 8. 모션

| 토큰 | 값 | 용도 | 근거 |
|---|---|---|---|
| `--dur-fast` | 150ms | 칸 배경 전환 | 기준값 5장 동결본 대조군 (등재 요청 R2) |
| `--dur-fall` | 180ms **잠정 고정** | 방울 낙하 | 팀장 결정 L5 [추정: 4부서 자체 값, 동결본에 낙하 연출 없음] / 260ms 후보 = 미해결 #3 |
| `--dur-land` | 180ms | 착지 눌림 3px (반동 없음) | [추정: addendum 3장, 견본 검증 전] |
| `--dur-spread` | 220ms | 칸 번짐 | 기준값 5장 동결본 (등재 요청 R2) |
| `--dur-pop` | 320ms | 터짐 (대조군) | 기준값 5장 동결본 대조군 (등재 요청 R2) |
| `--dur-keypop` | 500ms | 열쇠 배지 튀어나옴 | 기준값 5장 동결본 (등재 요청 R2) |
| `--dur-blink` | 700ms | 힌트 깜빡임 | 기준값 5장 동결본 (등재 요청 R2) |
| `--clear-first` / `--clear-step` | 120 / 220ms | 재번짐 첫 단계 / 간격 | 기준값 5장 동결본 (등재 요청 R2) |
| `--clear-tone` / `--tone-lead` | 180 / 20ms | 상승음 길이 / 공격 | 기준값 5장 동결본 (등재 요청 R2) |
| `--clear-snap` | 320ms | 열쇠 맞춤 (백 고리·맞춤표·완성 문구) | [추정: 4부서 자체 값, m4] |
| `--clear-star-step` / `--clear-star` | 140 / 160ms | 별 도장 간격 / 도장 길이 | [추정: 4부서 자체 값, m4] |
| `--clear-ripple-lag` | 25ms | 판 물결 대각선 1칸당 지연 | [추정: 4부서 자체 값, m4] |
| `--audio-offset` | 0ms | 착지 = 음 시작 (동결본 −100ms 대체) | [확인: 코드] / 기준 미등재 (등재 요청 R4) |
| `--ease-out` / `--ease-in-out` | 표준 | 번짐 / 깜빡임 | 기준값 5장 동결본 (등재 요청 R2) |
| `--ease-ink` | `cubic-bezier(.3,1.35,.5,1)` | 열쇠 튀어나옴·맞춤 | 표·CSS 등재됨 / 값 근거 [미확인: 사람 평가 전] |

- 동결본 열람 행 번호 = 12장 부록 (근거 열에는 기준값 장만 인용, D10)
- 클리어 연출 상한 2.0초 = [추정: 4부서 자체 값, 등재 요청 R3] / 추천 A 계획 1,900ms [확인: 코드 `plan()`]
- 클리어 A 계획 = `--clear-first` + 5 × `--clear-step` + 220 + 20 + 2 × `--clear-star-step` + `--clear-star` = 1,900ms [확인: 계산]
- 움직임 줄이기: `--dur-*`·`--clear-*` 시간 = 0, 소리 시간 유지 (`--clear-tone` 제외)

## 9. 공유 CSS 블록

- **단일 원본 = 이 9장 CSS 블록** (검수 3회차 Q12-1). `samples/tokens.html` `:root`·움직임 줄이기 블록 = 동기화 사본
- 대조: `:root` 변수 88 ↔ 88, 움직임 줄이기 14 ↔ 14, 차집합 0·값 불일치 0 [확인: `adopted/tools/token_sync.mjs` → `token_sync_output.txt`, 2026-12-08]
- 5부서는 이 블록 하나만 붙여 씀 (addendum 3장 토큰 포함, 별도 병합 불필요)
- 등재 전 잠정: 상한 2.0초·리듬 토큰 4종·`--audio-offset`·열쇠 1칸 규칙 = 기준값 미등재 (R3·R4·R7 우선 등재 요청, `_main-requests.md`)

```css
:root {
  --paper:#f4efe4; --surface:#fffdf8; --note:#fff3c4;
  --fg:#1d1b18; --fg-soft:#5e574b; --on-ink:#fbf7ee; --warn:#b3261e; --ok:#1f6f43; --focus:#1f64d8;
  --plate:#1d1b18; --blank:#2b2824; --plate-line:#8f877a; --outline:#1d1b18;
  --ink-r:#ff3d6e; --ink-b:#4a86ff; --ink-y:#fff04a; --ink-g:#2fd6b0; --ink-p:#e9a6ff; --ink-o:#ff8f1f; --sym:#1d1b18;
  --hl-key-outer:#fffdf8; --hl-key-inner:#1d1b18; --hl-warn-text:#ffd54a;
  --ring-w:3px; --ring-sep:1px;
  --icon-plate:#aab4bd; --icon-stroke:2;
  --op-alpha:.72; --op-blend:multiply; --op-shift-x:2px; --op-shift-y:-1px; --op-in-cell:0;
  --font-sans:system-ui,-apple-system,"Segoe UI","Malgun Gothic","Apple SD Gothic Neo","Noto Sans KR",sans-serif;
  --font-mono:ui-monospace,"Cascadia Mono",Consolas,"D2Coding",monospace;
  --fs-cap:13px; --fs-sm:14px; --fs-body:16px; --fs-h3:19px; --fs-h2:23px; --fs-h1:28px;
  --fw-regular:400; --fw-bold:700; --fw-heavy:800; --lh-body:1.6; --lh-tight:1.5;
  --sp-1:2px; --sp-2:4px; --sp-3:8px; --sp-4:12px; --sp-5:16px; --sp-6:24px; --sp-7:32px; --sp-8:48px;
  --r-cell:3px; --r-plate:10px; --r-btn:10px; --r-card:14px; --r-round:50%;
  --tap-min:44px; --board-gap:3px; --board-pad:5px; --cell-outline:2px;
  --dur-fast:150ms; --dur-fall:180ms; --dur-spread:220ms; --dur-pop:320ms; --dur-keypop:500ms; --dur-blink:700ms;
  --clear-first:120ms; --clear-step:220ms; --clear-tone:180ms; --tone-lead:20ms;
  --ease-out:ease-out; --ease-in-out:ease-in-out; --ease-ink:cubic-bezier(.3,1.35,.5,1); --motion:1;
  /* 검수 2회차 Q12 병합 — 아래 [추정] = 4부서 자체 후보값, 견본·사람 평가 전 */
  --misreg:1px;          /* 칸 안 같은색 어긋남 (10장 #3) [추정] */
  --band:6%;             /* 칸 가장자리 같은색 띠 폭, 칸 ≥ 32px 만 (10장 #4) [추정] */
  --band-shade:16%;      /* 띠 어둡게 (4장 3)) [추정] */
  --font-num:var(--font-sans); /* + font-variant-numeric: tabular-nums (addendum 3장) [추정] */
  --focus-w:3px; --focus-gap:3px;  /* 초점 고리 (addendum 3장) [추정] */
  --audio-offset:0ms;    /* 착지 = 음 시작, 동결본 −100ms 대체, G2 빌드부터 (등재 요청 R4) */
  --dur-land:180ms;      /* 착지 눌림 3px, 반동 없음 (addendum 3장) [추정] */
  /* --dur-fall 180ms = 잠정 고정, 260ms 후보는 미해결 #3 검증 뒤에만 교체 */
  --clear-snap:320ms; --clear-star-step:140ms; --clear-star:160ms; --clear-ripple-lag:25ms; /* 클리어 리듬 [추정: 4부서 자체 값] */
}
@media (prefers-reduced-motion: reduce) {
  :root { --dur-fast:0ms; --dur-fall:0ms; --dur-land:0ms; --dur-spread:0ms; --dur-pop:0ms; --dur-keypop:0ms; --dur-blink:0ms; --clear-first:0ms; --clear-step:0ms;
    --clear-snap:0ms; --clear-star-step:0ms; --clear-star:0ms; --clear-ripple-lag:0ms; --motion:0; }
}
.num { font-family:var(--font-num); font-variant-numeric:tabular-nums; }
```

- 병합 변수 수: **12변수** (`--misreg`·`--band`·`--band-shade` 3 + addendum 5변수 `--font-num`·`--focus-w`·`--focus-gap`·`--audio-offset`·`--dur-land` + 리듬 4) + `.num` 규칙 1 [확인: `token_sync_output.txt` 병합 목록 12행] / 구 "13종" = `.num` 규칙 포함 셈, 표기 정정
- `--clear-tone`·`--tone-lead`·`--audio-offset` = 움직임 줄이기에서도 유지 (소리 유지 규칙)

## 10. 통합 시 정정 사항

| # | 대상 | 팀원 원문 | 통합 결정 |
|:---:|---|---|---|
| 1 | 판 여백·칸 틈 | m3 샘플 6px / 4px | 토큰 `--board-pad 5` / `--board-gap 3` 채택, 샘플 값 = 시안 차이로 기록 |
| 2 | `--dur-fall` 표기 | m3 3.2 "m2 표에 없음" | m2 r2 추가 완료 → 토큰 존재, 근거만 [미확인] |
| 3 | 판 어긋남 값 | 띠 1px · 링 1.5px · 장식 2/−1px · 배경 3px | 칸 안 = `--misreg 1px` (9장 CSS 등재) / 링 1.5px / 판 밖 = `--op-shift-*` 기준, 배경 생성기 3px = 조절값 / **6부서 인계 = `--misreg` 1px·판 밖 2/−1px 잠정 사용** (1벌 통일 = 5부서 2027-02-15, 잠정값 변경 시 6부서 재통지) |
| 4 | 칸 가장자리 띠 | m2 "권장 = 띠 없음" ↔ m3 띠 6% | 6% 유지, 칸 ≥ 32px 만 (팀장 결정 L4, m3 중앙 88% 화소 일치) |

## 11. 근거·한계

- 행렬의 선형 RGB 적용 = 관행 선택 [미확인]
- 형광 = sRGB 고채도 근사, 실제 형광 잉크 재현 불가
- 인쇄 키트(종이)는 먹 소모 큼 → 인쇄용 = 안A 계열 별도 검토 [추정]
- 실제 OS 움직임 줄이기 설정 실측 없음 (코드 경로만 [확인])
- 동결본·`symbols.js`·인쇄 키트 색값 변경 = 8팀 수정본, 메인 승인 후

## 12. 부록: 동결본 열람 행 (근거 상세)

> 동결본 = 기준값 5장 `overpaint-order-e00-712770.html` (712770cedb8e) · 대조군 `chain-bloom-e00.html` (375e3b32c8c7), 수정 0
> 값 자체 = 기준값 미등재 → 등재 요청 R2 (`_summary.md`), 본문 근거 열은 이 부록 대신 기준값 장만 인용

| 토큰 | 열람 위치 | 확인 |
|---|---|---|
| `--dur-spread` 220ms | 덧칠 동결본 63행 `spread .22s` | [확인: 2026-12-08 재열람] |
| `--dur-blink` 700ms | 덧칠 동결본 65행 `blink .7s` | [확인: 2026-12-08 재열람] |
| `--dur-keypop` 500ms | 덧칠 동결본 147~148행 `.5s` | [확인: 2026-12-08 열람] |
| `--clear-step` / `--clear-tone` | 덧칠 동결본 823행 `CLEAR_STEP_MS 220`·`CLEAR_TONE_MS 180` | [확인: 2026-12-08 열람] |
| `--tone-lead` 20ms | 덧칠 동결본 1051행 | [확인: 2026-12-08 열람] |
| `--clear-first` 120ms | 덧칠 동결본 1069~1071행 | [확인: 2026-12-08 열람] |
| `--dur-fast` 150ms / `--dur-pop` 320ms | 대조군 동결본 26행 `.15s` / 31행 `pop .32s` | [확인: 2026-12-08 재열람] |
