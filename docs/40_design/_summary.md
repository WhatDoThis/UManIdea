# 디자인 부서 요약

## 결론 (3줄 이내)

- 채택 = 팀장 1 "겹찍기 공방" (먹판 + 형광 6색 + 종이결), **65 / 75 vs 팀장 2 62 / 75** (검수 2회차 같은 잣대 재채점, 1회차 65 / 60), 채택 불변
- 클리어 A: 계획 1,900ms / 화면 표시 실측 1,901~1,920ms, 소리 정렬 계획 0ms + 실측 화면 지연 최대 55ms, 끝 36/36, 열쇠 칸 1칸 (내 판 = 목표판 같은 칸) [확인] / 보상감 [추정]
- 검수 3회차 재작업 4항목 (Q3·Q8·Q10·Q12) + 수정 목록 반영 (검수 상한, 재검수 없음) → `_correction-log.md` / 메인 질의 → `_main-requests.md`

## 결정 사항

| # | 결정 | 근거 | 확인 수준 |
|:---:|---|---|:---:|
| 1 | 팀장 1 채택 | 14항목 65 > 62, K01 4 > 3 | [확인: `_adoption.md` 1장 계산] |
| 2 | 팔레트 = 안B 먹판 형광, G2 빌드부터 / E0-0 동결본 불변 | 6색↔빈칸 ≥ 4.29, 색각 ΔE00 ≥ 13.0 | 값 [확인] / 적용 시점 [추정: D9 해석, R6] |
| 3 | 색 나오는 모든 칸 = 기호 필수 (목표판 칸 18px·기호 12px ≥ 10px, 화면 폭 무관) | 회색조 R=B·G=P 동일 명도 (ΔE00 0.0) | [확인: `adopted/tools/cvd_gray_check_output.txt`, `sizes_output.json`] |
| 4 | 클리어 = A 판 맞춤 + 물결 1회 (G2 강화안), C = D5 수정 반영 동결본 연출 (대조군), 1회 한정, 움직임 줄이기 = 결과 즉시·소리 유지 | 보상 부족 대응 (기준값 미등재, R8) | 길이·끝·움직임 줄이기·1회 한정 [확인: 실측] / 보상감 [추정] |
| 5 | 열쇠 강조 = 내 판·목표판 **같은 칸 1칸** 이중 고리 + 낙하 칸 배지 반전, 배지 가림 0 | 6색 `ringEqTarget` 6/6·36/36·가림 0/171점 | [확인: `stage_measure_output.json` `keys`] |
| 6 | 캐릭터 없음 (안 1, 반동 없음·판 눌림 3px), 아동 지향 회피 6기준 | 법률 결정 7 | 견본 [확인] / 결정 [미확인: 미등재, R5] |
| 7 | 워드마크 = 이름 없는 자리표시 W1 (겹침부 윗색 불투명) | 법률 결정 4·16, 이름 미정 | [확인: 캡처] / 상표 검색 [미확인] |
| 8 | `--dur-fall` = 180ms 잠정 고정 (260ms 후보는 #3 결론 뒤에만 교체) | 견본 미검증 | [추정: 4부서 자체 값] |

## 산출물

| 파일 | 내용 |
|---|---|
| `docs/40_design/_adoption-checklist.md` | 채택 기준 14항목, 판본 v1·v2·v3 (측정 잣대·결함 보완 조건·사후 규칙 표시) |
| `docs/40_design/_adoption.md` | 점수표 (2회차 재채점)·근거 (결함 건별)·병합·검증 (4.1 양측 19파일 = 팀장 1 측 9 + 팀장 2 측 10·4.2 12조건)·후속 지시·정정 기록 |
| `docs/40_design/lead-1/art-direction.md` | 컨셉·참조·대안·클리어 타임라인 (토큰명 열)·열쇠 칸 규칙 7.1 (내 판 강조 칸 열)·실측 7.2 |
| `docs/40_design/lead-1/design-tokens.md` | 색·대비·색각·기호 (칸 크기 표)·글자·간격·모션 (리듬 토큰) + CSS 블록 (병합 13종) + 부록 동결본 행 |
| `docs/40_design/adopted/art-direction-addendum.md` | 병합: 아동 지향 회피·캐릭터·색 적용 범위·토큰 5종 (CSS 블록 병합 완료) |
| `docs/40_design/adopted/samples/stage-clear.html` | 클리어 순간 (우선, 병합본, 2회차 고리 규칙·배지 z-index·리듬 토큰) |
| `docs/40_design/adopted/samples/character-options.svg` | 캐릭터 방침 견본 (병합, 출처 sha 주석) |
| `docs/40_design/lead-1/samples/` 6개 + 원본 1 | 판·번짐, 배경, 토큰, 아이콘, 워드마크, 대조군 + 대체 보존 원본 |
| `docs/40_design/adopted/samples/_index.md` · `lead-1/samples/_index.md` | 파일·확인 기록·캡처 (현행 / 수정 전 구분) |
| `docs/40_design/adopted/captures/` | 현행 캡처 (2회차: 열쇠 2 끝·360×640 연출 중·팀장 1 견본 12장) |
| `docs/40_design/adopted/tools/` | 측정 도구 `*.mjs`·`*.py` + 출력 (`*_output.json` UTF-8, `tag_grep_output.txt`) |

## 미해결·위험

| # | 항목 | 담당 · 기한 |
|:---:|---|---|
| 1 | (해소, 검수 3회차) 360×640 연출 중 별·열쇠 문구 버튼 밑 → `fitStage()` 1회 스크롤, 카드 아래끝 564px [확인: `stage_measure_output.json` `h640`] / 사람 평가 [추정] | 팀장 1 · E0-0 관찰 (2027-01-04) |
| 2 | 3팀 IP-08 제출 (W1 + W4 십자 타일안, 아이콘 20종, 캐릭터 견본·기각 예 얼굴 도안) | 부서장 → 3팀 · 2027-01-31 [추정] |
| 3 | 낙하 `--dur-fall` 180ms [미확인: 근거] ↔ 후보 260ms → 견본 추가 완료 (`lead-1/samples/board-drop-bloom.html` 전환, 25/25·36/36 불변), 체감 판정 남음 (그때까지 180ms 잠정 고정) | 팀장 1 · 2026-12-22 |
| 4 | 판 어긋남 px 1벌 통일 (칸 안 1px·링 1.5px·판 밖 2/−1px·배경 3px) [미확인: 화면 설계 전] / **6부서 인계 = `--misreg` 1px·판 밖 2/−1px 잠정 사용** (2027-01-04 사양에 명시) | 5부서 · 2027-02-15 (잠정값 변경 시 6부서 재통지) |
| 5 | 착지음 후보 A (사인 196Hz 기준 색별 5음, 90ms, 0.22) / B (종이 찍힘 잡음 1,400Hz, 60ms, 0.30) 견본 설계, 계획 음−착지 0ms [확인: 코드 `scheduleLand()` 같은 시계] / 화면 착지 첫 프레임 지연 실측 [확인: `adopted/tools/land_output.json`] / 청취 평가·채택 [추정] | 팀장 1 · 2027-01-04 |
| 6 | 안B 팔레트 재탐색 (회색조 동일 명도 쌍 개선, 합격 = 회색조 쌍 대비 ≥ 1.3 또는 ΔE00 ≥ 10) | 팀장 1 · 2027-01-04 |
| 7 | (삭제) 1회차 "`--ease-ink` 미등재" = 사실 오류 → `design-tokens.md` 8장 표·9장 CSS 등재 확인, 값 근거만 [미확인] | - |
| 8 | `engine/symbols.js` 기호색 먹 단일 수정본 | 부서장 요청 2026-12-15 (메인 승인 = `_main-requests.md` M1) → 8팀: **2027-01-04 = 사양 문서 인계만**, 코드 반영 = D6 충족 (E0-0 통과 + IP-08 완료 2027-01-31 [추정], 기준값 1장) 뒤 |
| 9 | 8팀에 `--audio-offset` 0ms (동결본 −100ms 대체) 요청 | 부서장 → 8팀: **2027-01-04 = 사양 문서 인계만**, 코드 반영 = D6 충족 뒤 / 견본 = `plan()` 이 `--audio-offset` 읽음 [확인: `adopted/samples/stage-clear.html` 513행], 구현 연결 [미확인] |
| 10 | 사람 변별 (색각·12px 기호) = E0-0 / 실기기 소리·OS 움직임 줄이기·`outputLatency` = E0 1차 | E0-0 운영 · 2027-01-04 / 8팀 · 2027-03-09 (기준값 2장) |
| 11 | 대조군 공정성: 덧칠 쪽 장식 많음 → E0 평가 편향 가능 | 부서장 → E0-0 평가표 담당 · 2026-12-28 (K1 모집 기한) |
| 12 | 320px 폭에서 클리어 시안 판 칸 39.2px < 44px (`sizes_output.json`) | **5부서 단독** · 2027-01-04 (화면 설계 소관, 팀장 1 = 값 제공만) |
| 13 | 클리어 리듬·착지 토큰 값 검증 (`--dur-land`·`--clear-snap`·`--clear-star-step`·`--clear-star`·`--clear-ripple-lag`·`--ease-ink`) [추정: 4부서 자체 값] | 팀장 1 · E0-0 관찰 (2027-01-04), 미달 시 2027-02-15 전 조정 |
| 14 | SVG 360px 판독 불가 (`character-options.svg` 글자 약 5px) → 증빙 = 1280·패널 확대본만 / 배포 자산 아님 (방침 견본) | 부서장 · 2026-12-22 (필요 시 360 전용 세로 배치판) |
| 15 | 움직임 줄이기 소리 정렬 단절 (음 9개 ↔ 정지 화면) → 대안 2개 (`art-direction.md` 7.3) [추정] | 팀장 1 · E0-0 관찰 (2027-01-04) |

### 메인 등재 요청 (기준값 v3 미등재 값, D10)

> 담당 = 부서장 (요청 제출 2026-12-15) → 메인 (등재 판단 기한 2027-01-04 = 6부서 사양 완료, D12-14)
> 질의 표 (선택지·추천·사유·기한) = `docs/40_design/_main-requests.md` / 우선 등재 = R3·R4·R7 (6부서 사양 의존)

| # | 값 | 현재 표기 | 사용 위치 |
|:---:|---|---|---|
| R1 | 규칙 문구 "혼합 없음·나중 색이 덮음" | [미확인] | `art-direction.md` 4·5장 |
| R2 | 동결본 클리어·모션 값 (첫 120ms·간격 220ms·번짐 220ms·배지 500ms·깜빡임 700ms·음 180/20ms) | [확인: 동결본 열람, `design-tokens.md` 12장 부록] / 값 미등재 | `design-tokens.md` 8장, `art-direction.md` 7.3 |
| R3 | 클리어 연출 상한 2.0초, **적용 조건 = 화면 표시 중 (`visibilityState = visible`)** | [추정: 4부서 자체 값·자체 해석] | `_adoption.md` 4.2, `art-direction.md` 1·5·7장, `design-tokens.md` 8장 |
| R4 | `--audio-offset` 0ms (G2 빌드부터) | 계획 0ms [확인: 코드] / 기준 미등재 | addendum 3장, `design-tokens.md` 8·9장 |
| R5 | 법률 결정 4·5·7·16 (이름·자산 라이선스·아동 지향·근접작) | [미확인] | addendum 1장, `art-direction.md` 5·8·9장, 체크리스트 |
| R6 | 안B 적용 시점 = G2 빌드부터 + 질의: **E0 1차 (동결본 사용, 기준값 2장) 자극물 색 = 동결본 / 안B?** | [추정: D9 해석] | addendum 2장, `design-tokens.md` 머리말 |
| R7 | 열쇠 칸 1칸 규칙 (내 판·목표판 같은 칸, G2 빌드, 동결본 = 전 칸) | [확인: 견본] | `art-direction.md` 7.1, `_adoption.md` 5장 #7 |
| R8 | D5 "덧칠 클리어 연출 부재 = 즉시 수정" (현재 `commander-decisions.md` 에만 있음) | [미확인: 기준값 미등재] | `art-direction.md` 7장, `_adoption.md` 2.2, 체크리스트 머리말 |
| R9 | 병합 G1·G5·G6 = 사후 규칙(v2) 적용 승인 여부 | [확인: 체크리스트 4장] / 승인 대기 | `_adoption.md` 3장 |

## 다음 팀에 넘기는 입력

- 5부서(UI/UX): `lead-1/design-tokens.md` 9장 CSS 블록 **하나만** (단일 원본, `tokens.html` = 동기화 사본 88 ↔ 88 [확인: `token_sync_output.txt`]) (addendum 토큰·`--misreg`·`--band`·리듬 토큰 병합 완료) + 4.2 기호 필수 규칙 + 5장 칸 크기 표, 아이콘 20종 `lead-1/samples/icons.html`
- 5부서 화면 요구: **연출 중 결과 카드 전체 ≤ 화면 높이 − 고정 버튼 높이(52px) − 간격(12px)** (견본 = `fitStage()` 1회 스크롤로 충족, 화면 설계에서 스크롤 없는 배치 검토, #1) / 칸 ≥ 44px (320px 포함, #12)
- **등재 전 잠정** (기준값 미등재, R3·R4·R7 우선 등재 요청): 상한 2.0초·리듬 토큰 4종·`--audio-offset` 0ms·열쇠 1칸 규칙 → 메인 등재 전 변경 가능
- 6부서·8팀 인계 범위: **2027-01-04 = 사양 문서만**, 코드 반영 = D6 충족 (E0-0 통과 + IP-08 완료, 기준값 1장) 뒤
- 6부서: 판 어긋남 = `--misreg` 1px·판 밖 2/−1px **잠정 사용** (1벌 통일 = 5부서 2027-02-15, #4)
- 6부서·8팀: 클리어 타임라인 `art-direction.md` 7장 (토큰명 열), 열쇠 칸 규칙 7.1 (`keyCellIdx` = 내 판 고리·목표판 같은 칸, 낙하 칸 = 배지 반전만), 단일 시계 `nowMs()`·`plan()`·`checkFinal()`·`__m4badge()` = `adopted/samples/stage-clear.html`
- 6부서·8팀 소리·화면 지연: 계획 음−화면 차 0ms 유지, 화면 지연 허용치 단계당 ≤ 1프레임 + 50ms [추정: 실측 최대 55ms 기준], `outputLatency` 보정 = 하지 않음 (G2 빌드 기본) → 실기기 측정 후 결정 (#10)
- 6부서·8팀: `--dur-fall` = 180ms 잠정 고정, 260ms 후보는 #3 결론(2026-12-22) 뒤에만 교체
- 3팀: 워드마크 `GAME_NAME` 한 줄 교체 (`wordmark-placeholder.html` 101행), W1 + W4, 캐릭터 견본 → IP-08
- 메인: 등재 요청 R1~R9 + M1~M5 (`_main-requests.md`)
- 검수팀: `_adoption.md` 1·4·8장, `adopted/samples/_index.md`, 아래 반영 표

## 검수 1회차 반영 (2026-12-08, `docs/90_review/design/round-1.md`)

| 항목 | 요구 | 변경 내용 | 파일 |
|---|---|---|---|
| Q1 | 열쇠 칸 1칸·`.lede`·저장 키·보상감 분리·실측 범위 | `keyCellIdx` 1칸 규칙 (6색 모두 1칸), 열쇠 변경 시 `.lede` 갱신, 저장 키 `...-adopted` 분리 / 2.2 2)·7장 "길이·정렬·끝 [확인] / 보상감 [추정]" / 끝 1,900~1,968ms·10조건·여유 32ms·CPU 4배 2조건 재실행 | `adopted/samples/stage-clear.html`, `_adoption.md`, `lead-1/art-direction.md` |
| Q3 | 병합본 재촬영·판독 캡처·가림 주석 | mid-bloom·key-yellow·1280 final 병합본 재촬영 (10:33~10:35), character-options 1280px + 패널 4장, 캡처 목록 "다음 판 버튼 가림 = 후속 #1" | `adopted/captures/*`, `adopted/samples/_index.md` |
| Q5 | 목표판 기호·배지·회색조 쌍 | 목표판 기호 12px, 표식 = 모서리 순번 배지, 4장에 R=B·G=P 쌍·대응 5개·계산 조건 (심도 1.0·선형 sRGB·D65)·유형별 최소 3쌍, 회색조 견본 | `stage-clear.html`, `lead-1/design-tokens.md`, `lead-1/samples/tokens.html`, `adopted/tools/cvd_gray_check.py` |
| Q8 | D10 인용 교체·판본·견본 반동·확인 수준 | 80_gameplay·30_legal·동결본 행 직접 인용 → 기준값 장 인용 + 등재 요청 R1~R7, `_baseline-notice.md` v3, SVG 안 1 "반동 없음·판 눌림 3px", addendum 2장 [추정: D9 해석], 토큰 머리말 "G2 빌드부터, E0-0 동결본 불변" | `art-direction.md`, addendum, `_adoption-checklist.md`, `character-options.svg`, `design-tokens.md`, `_baseline-notice.md` |
| Q10 | 병합 규칙·재채점·확정 시각 | 체크리스트 v2 (결함 보완 병합 규칙 2) 명문화), G1·G5·G6 사유 기록, K01·K04·K06·K12·K13 같은 잣대 재채점 71/64 → 65/60 채택 불변, K03 13조합, K13 감점 행 특정, v1 06:23:27 `a1948508f44c` / v2 확정 2026-12-08 10:40:01 `d6d3f0d4cc90` | `_adoption-checklist.md`, `_adoption.md` |
| Q11 | 보조 대비 재측정·pad 규칙·생성 시간·36/36·`--gold` | 360/1280 × 배율 1/1.5/2 표 (수정 후 최저 5.79), 6.66 삭제, pad 20→32→44px→종이결 1/2 자동 단계, 생성 32.4~347.9ms 조건별, `__runTest` 6×6 36/36 추가, `--gold` 3곳 토큰 교체 | `lead-1/samples/paper-ink-bg.html`, `board-drop-bloom.html`, `chain-bloom-tokens.html`, `_adoption.md` 4.3, `design-tokens.md` 3장 |
| Q13 | 샘플 수·끝 시각 표기·비표준 태그 | "채택 8 + 대체 보존 원본 1" (_index·_summary·K14 통일), 끝 시각 "계획 1,900ms / 실측 1,900~1,968ms", `[제안]`·`[계산]` → `[추정]`·`[확인: 계산]`, `_adoption` 1장 근거 1.1·1.2 분리 | `adopted/samples/_index.md`, `_adoption.md`, `lead-1/samples/_index.md`, 이 파일 |
| Q2·Q4·Q6·Q7·Q9·Q12 (패스 수정) | 수정 목록 8장 | 1280px 부서장 측정 (`all_output.txt`), WCAG 휘도 URL·13px 캡션 조합, W1 불투명, chain-bloom 원본 sha·기호 출처, 캐릭터 A~D ↔ 안 1~3·열쇠 강조 대안 행·11장 사유, 미해결 #2·#4·#6~#9·인계 3행 | 위 파일 |

- 측정 재실행: `adopted/tools/stage.mjs`·`stage2.mjs`·`all.mjs` (2026-12-08 10:33~10:36, Edge 헤드리스 CDP, 설치·외부 요청 0) / `cdp.mjs` = Edge 158 기동 지연 대응 (대기 30초·about:blank 선택)
- 4.2 원 기록 횟수 (30·10·10·6회) = 출력 파일과 불일치 → 재실행 파일 기준 정정

### 부서장 반영 점검 (0~5점, 5 = 요구 전부 + 재실행 증빙)

| 항목 | 점수 | 근거 |
|---|--:|---|
| Q1 | ~~5~~ → **4** (2회차 정정) | `keys` 6색 1칸·`.lede` 6종·저장 키 분리 [확인] / 열쇠 2 내 판 14 ↔ 목표판 13 불일치 미발견 (2회차 Q1) |
| Q3 | ~~5~~ → **4** (2회차 정정) | 병합본 캡처 [확인] / lead-1 구판 캡처 현행 등재 잔존 (2회차 Q3) |
| Q5 | 4 | 기호 12px·배지·4장 표 [확인] / 사람 변별 [미확인] |
| Q8 | ~~4~~ → **3** (2회차 정정) | R1~R7 [확인] / `design-tokens.md` 8장 동결본 행 인용·D5 직접 인용 잔존 (2회차 Q8) |
| Q10 | ~~4~~ → **3** (2회차 정정) | v2·재채점 [확인] / v1 채점 전 확정 증빙 없음, K12 잣대 모순·K05·K09·K10 근거 누락 (2회차 Q10) |
| Q11 | 5 | 6조건 표·36/36 재현 [확인: `paper_measure_output.txt`, `all_output.txt`] |
| Q13 | ~~5~~ → **3** (2회차 정정) | 9파일 표기 3곳 일치 [확인] / 비표준 태그 = `design-tokens.md` 172행 `[계산:` 1건 잔존 → "0 [확인: grep]" = 거짓 확인 (grep 미실행), 1회차 Q13-3 미이행 [확인: `adopted/tools/tag_grep_output.txt` 수정 전 절] |

## 검수 2회차 반영 (2026-12-08, `docs/90_review/design/round-2.md`)

| 항목 | 요구 | 변경 내용 | 파일 |
|---|---|---|---|
| Q1-1 | 덮임 사례 내 판 강조 규칙 | 내 판 이중 고리 = 목표판 열쇠 칸과 **같은 칸** (`ringCellIdx = keyCellIdx`), 낙하 칸 = 배지 반전만, 열쇠색 0칸 = 고리 없음 / 7.1 표에 "내 판 강조 칸"·"배지 가림" 열 / 6색 `ringEqTarget` 6/6 | `adopted/samples/stage-clear.html`, `lead-1/art-direction.md` 7.1 |
| Q1-2 | 173행 덮임 오기 | "14 = 이후 방울에 덮여 최종 초록" + 14번 칸 이력 (R→Y→B→G) | `lead-1/art-direction.md` 7.1 |
| Q1-3 | 소리 정렬 계획/실측 분리 | "계획 음−화면 차 0ms [확인: 코드]" / "실측 화면 지연 최대 55ms" 열 → 7.2·`_adoption` 4.2, 1장·7장 결론 문구 | `art-direction.md`, `_adoption.md`, addendum 3장 |
| Q1-4 | 움직임 줄이기·1회 한정 측정 | `stage.mjs`에 OS 설정 에뮬레이션(끝 0ms·음 9개·36/36)·새로고침 검사(재생 0회·결과만) 추가, `__m4.tones` 기록 | `adopted/tools/stage.mjs` → `stage_measure_output.json` |
| Q1-5 | 배지 가림 0·R3 조건 | 배지 z-index 5·6, 번짐·물결 중 배지 칸 4 → 정지 0/171점·연출 중 3시점 0 (`__m4badge`) / R3 = "화면 표시 중" 조건 포함 | `stage-clear.html`, 이 파일 R3 |
| Q3-1 | 구판 캡처 교체 | lead-1 `_index` 3장 = 현행 `adopted/captures/l1_*` 12장 + "수정 전" 열 분리 (W1 혼색 캡처 = 수정 전 명기), chain-bloom-tokens 재촬영 | `lead-1/samples/_index.md`, `adopted/captures/l1_*` |
| Q3-2 | character-options_360 설명 | "배율 2 캡처, 실기기 배율 1에서 글자 약 5px" | `adopted/samples/_index.md` 2·3장 |
| Q3-3 | 추가 캡처 2장 | `stage-clear_360x640_mid.jpg` (연출 1.7초), `stage-clear_360_key2-final.jpg` (고리 13 = 목표판 13) / mid-bloom·key-yellow·1280 재촬영 | `adopted/captures/` |
| Q8-1 | 8장 근거 D10 | 근거 열 = "기준값 5장 동결본 (등재 요청 R2)", 행 번호 = 12장 부록 (63·65·147·823·1051·1069~1071행, 대조군 26·31행 재열람) | `lead-1/design-tokens.md` 8·12장 |
| Q8-2 | 상한 2.0초 표기 | "[추정: 4부서 자체 값, 등재 요청 R3]" | `lead-1/design-tokens.md` 8장 |
| Q8-3 | D5 직접 인용 | 등재 요청 R8 신설, 7장·2.2·체크리스트 머리말 = "기준값 미등재, R8" | `art-direction.md`, `_adoption.md`, `_adoption-checklist.md`, 이 파일 |
| Q10-1 | 팀장 2 재측정 | 10파일 × 360·1280 `all.mjs` 같은 조건, 전부 콘솔 0·외부 0·넘침 0 (요소 끝 기준 포함) | `adopted/tools/all.mjs` → `all_output.json`, `_adoption.md` 4.1 |
| Q10-2 | K12 잣대 | 체크리스트 1장(부서장 직접 측정)으로 통일, `_adoption` "부서장 측정 채점 근거 아님" 삭제, v3 판본 (`1cb699b3c136`, 2026-12-08 11:09:05) | `_adoption-checklist.md`, `_adoption.md` |
| Q10-3 | K05·K09·K10 근거 | 팀장 2 K05·K10 = 결함 0 → 5점 정정, K09 = 결함 "생성 시간 실측 없음" 4점 유지 / 팀장 1 K09 5 → 4 (6.66), K12 4 → 5 / 합계 65 / 62, 채택 불변 | `_adoption.md` 1·8장 |
| Q10-4 | 로그 경로·사후 규칙 | 2,107ms → `all_output.json` `lead2ClearEnd` (2,105~2,113ms), G1·G5·G6 "사후 규칙" + 메인 확인 R9, 결함 보완 조건 a (1.1 기재 결함만)·상한 1건당 1건 | `_adoption.md` 1.2·3장, `_adoption-checklist.md` 3·4장 |
| Q12-1 | CSS 블록 누락 토큰 | `--misreg`·`--band`·`--band-shade`·`--font-num`·`--focus-w/gap`·`--audio-offset`·`--dur-land` 병합, 후보값 `[추정]` 주석, 움직임 줄이기 블록 갱신 | `lead-1/design-tokens.md` 9장, addendum 3장 |
| Q12-2 | #7 사실 오류 | 삭제 표기 + "등재됨, 값 근거 [미확인]" | 이 파일 미해결 #7 |
| Q12-3 | 리듬 토큰 | `--clear-snap` 320·`--clear-star-step` 140·`--clear-star` 160·`--clear-ripple-lag` 25ms, 견본이 CSS 변수에서 읽음 (계획 1,900ms 불변), 7장 토큰명 열 | `design-tokens.md` 8·9장, `stage-clear.html`, `art-direction.md` 7장 |
| Q12-4 | 담당·기한·[미확인] | #8·#10·#11·R1~R9 담당·날짜, #3~#5 [미확인], `--dur-fall` 기한 2026-12-22 + 180ms 잠정 고정 | 이 파일, `_adoption.md` 5장, addendum 3장 |
| Q12-5 | 인계 요구 | 5부서 "연출 중 결과 카드 전체 ≤ 화면 높이 − 52 − 12px", 6부서·8팀 화면 지연 허용치·`outputLatency` 보정 안 함 | 이 파일 인계 절, `art-direction.md` 7.3 |
| Q13-1 | 172행 태그·grep 보존 | `[확인: 계산, m3 11장 3)]`, 수정 전·후 grep 전체 결과 보존 (부서 확정 문서 백틱 밖 사용 0건) | `design-tokens.md` 7장, `adopted/tools/tag_grep_output.txt` |
| Q13-2 | 목표판 칸 크기 | 18px 실측으로 통일 (art 4장 "22~27px" 삭제), 화면 폭 6종 표 (320~1280, 목표판 18·기호 12 고정) | `design-tokens.md` 5장, `art-direction.md` 4장, `adopted/tools/sizes.mjs` → `sizes_output.json` |
| Q13-3 | 반영 점검 재산정 | 1회차 자기 점검 Q13 5 → 3, Q1·Q3 5 → 4, Q8·Q10 4 → 3 (거짓 확인·미발견 반영) | 이 파일 1회차 점검 표 |
| Q13-4 | JSON 한글·4.2 데이터 | 측정 스크립트가 `fs.writeFileSync(..., 'utf8')`로 직접 기록 (U+FFFD 0건), 4.2 "열쇠 3 5회" = 1,909~1,920ms 데이터 기재 | `adopted/tools/*_output.json`, `_adoption.md` 4.2 |
| 패스 수정 | 8장 일부 | SVG 출처 sha·외부 href 0, `overflow-x: hidden` 보완 측정, 대조군 모션 불변 사유, 360px `mobile=true` 재측정, 배경 생성 시간 조건, 결함 #1 설명 정정 | `character-options.svg`, `chain-bloom-tokens.html`, `art-direction.md` 10장, `_adoption.md` 4.3 |

- 측정 재실행: `adopted/tools/stage.mjs`·`stage2.mjs`·`all.mjs`·`sizes.mjs`·`over_probe.mjs` (2026-12-08 10:5x~11:05, Edge 헤드리스 CDP, 설치·외부 요청 0)
- 1회차 `all_output.txt` = 구판 기록 보존, 현행 = `all_output.json`
- 미반영 패스 수정 (재검수 없음, 팀장 후속): Q4 `--hl-warn-text` 판 위 대비 행, Q5 "G·O 5.2" 출처, Q6 IP-08 행 분리, Q9 11장 비추천 사유·클리어 A/B/C 비교 → 팀장 1 · 2026-12-22

### 부서장 반영 점검 (2회차, 0~5점, 5 = 요구 전부 + 재실행 증빙)

| 항목 | 점수 | 근거 |
|---|--:|---|
| Q1 | 5 | 5요구 전부, `stage_measure_output.json` `keys`·`key2BadgeMid`·`reducedMotion`·`reload` [확인: 재실행] |
| Q3 | 5 | 캡처 14장 신규·재촬영, 구판 "수정 전" 분리 [확인: 캡처 직접 열람 3장] |
| Q8 | 4 | 3요구 반영 [확인: grep `commander-decisions` 부서 확정 문서 = R8 설명 1건뿐, 근거 인용 0건] / R2·R8 메인 등재 대기 |
| Q10 | 4 | 4요구 반영·재검산 [확인: 계산] / G1·G5·G6 = 메인 판단 대기 (R9), v1 사전 확정 증빙은 여전히 없음 |
| Q12 | 4 | 6요구 반영 [확인] / 리듬 토큰 값 근거 [추정: 4부서 자체 값] |
| Q13 | 5 | 4요구 반영, grep 출력 파일 보존 (백틱 밖 0건) [확인: `tag_grep_output.txt` 2절] |
