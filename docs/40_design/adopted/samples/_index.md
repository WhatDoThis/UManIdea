# 디자인 부서 채택본 샘플 목록

> 목적: 채택안(팀장 1) + 부서장 병합 샘플의 파일·목적·상태·라이선스 단일 목록
> 결론: **채택 8 + 대체 보존 원본 1 = 9파일** (채택 8 = 병합본 2 + 팀장 1 원본 6, 이 중 대조군 1), 콘솔 0·외부 요청 0·360px·1280px 넘침 0
> 열람: `http://127.0.0.1:8805/40_design/<경로>` (`.claude/launch.json` `docs-static-usability`) / 측정 도구: `adopted/tools/`
> 검수 2회차 반영 (2026-12-08): Q1 열쇠 고리 칸 = 목표판 칸, Q3 캡처 현행본·설명 정정·추가 2장, Q2·Q7 SVG 출처·외부 요청 측정
> 검수 3회차 반영 (2026-12-08, 수정 팀장): 결함 #1 해소 (낮은 화면 맞춤), `--audio-offset` 연결, 착지음·`--dur-fall` 260 후보, 캡처 전부 재촬영 (12:16~12:26), SVG 기호 출처 1개 통일

## 1. 파일 목록

| 파일 (`docs/40_design/` 기준) | 목적 | 상태 | 라이선스·출처 |
|---|---|:---:|---|
| `adopted/samples/stage-clear.html` | 클리어 순간 A·B·C + 열쇠 순번 선택 (우선) | **채택 (병합본)** / 3회차: 낮은 화면 맞춤 `fitStage()`·`plan()` = `--audio-offset` / 현 sha256 `2861472e4130`, 55,408B | 자작 코드, 기호 경로 = 동결본 712770cedb8e SYMBOLS 사본 |
| `adopted/samples/character-options.svg` | 캐릭터 방침 3안 + 기각 예, 안B 색 | 채택 (병합) | 자작, 출처 `lead-2/samples/character-options.svg` `d295426e3c4d` → 색 hex 1:1 치환·기호 먹 단일·안 1 정지 (현 `1433ae3b2c8c`, 3회차 주석만 변경·렌더 불변, 9,977B), 기호 경로 출처 = 동결본 712770cedb8e |
| `lead-1/samples/board-drop-bloom.html` | 먹판·방울·십자 번짐, 규칙 검산, 착지음 A·B (3회차) | 채택 | 자작 코드, 기호 경로 = 동결본 SYMBOLS 사본 |
| `lead-1/samples/paper-ink-bg.html` | 절차적 종이·잉크 배경 (리소 입자 A) | 채택 | 자작 코드 |
| `lead-1/samples/tokens.html` | 토큰 견본 (팔레트 3안·색각 5보기·CSS 변수) | 채택 | 자작 코드 |
| `lead-1/samples/icons.html` | 아이콘 20종, 24px 격자 | 채택 | 자작 코드 |
| `lead-1/samples/wordmark-placeholder.html` | 이름 없는 워드마크 3안 | 채택 (W1 혼색 제거, IP-08 제출 남음) | 자작 코드 |
| `lead-1/samples/chain-bloom-tokens.html` | 연쇄 번짐 대조군 경량 적용 | 채택 (대조군) | 원본 `10_idea` `chain-bloom.html` 작업본 sha 7b54d5113127 사본 / 동결본 375e3b32c8c7 과 별개 |
| `lead-1/samples/stage-clear.html` | 병합 전 원본 | 대체됨 (보존, 채택 수 제외) | 자작 코드 |

- 동결본 = `baseline-values.md` 5장 등재 파일 (712770cedb8e), 수정 0 [확인: sha256 2026-12-08]
- 표기 통일: `_summary.md`·`_adoption.md` K14 = "채택 8 + 대체 보존 원본 1"

## 2. 부서장 확인 (2026-12-08 검수 3회차 재측정 12:14~12:26)

| 파일 | 콘솔 오류 | 외부 요청 | 360px | 1280px |
|---|---:|---:|:---:|:---:|
| `adopted/samples/stage-clear.html` | 0 | 0 | 넘침 0 | 넘침 0 |
| `adopted/samples/character-options.svg` | 0 | 0 (외부 href 0) | 표시 360 × 225, 글자 약 5px | 1280 × 800, 글자 약 17px |
| `lead-1/samples/*.html` 7개 | 0 | 0 | 넘침 0 | 넘침 0 |

- 출처: `adopted/tools/all.mjs` → `all_output.json` (시작 12:20:39·종료 12:21:26 KST), `svgcap.mjs` → `svgcap_output.json` (주석 수정 뒤 재실행), `stage.mjs` → `stage_measure_output.json` (12:19) [확인]
- 넘침 = `scrollWidth` + 요소 오른쪽 끝 최대값 (`overflow-x: hidden` 무력화 보완), 화면 폭 밖 요소 = 표 가로 스크롤 상자 안만 [확인: `over_probe_output.json`]
- SVG 360px 조건: `mobile=true` 에서는 SVG에 viewport 메타가 없어 980px 배치 → SVG 판독 기준 = `svgcap.mjs` (360 × 225, 배율 2)
- 클리어 A 끝 시각: 계획 1,900ms / 화면 표시 실측 1,901~1,920ms (여유 80ms), 누적 1,900~1,968ms → `_adoption.md` 4.2

## 3. 캡처 (`docs/40_design/adopted/captures/`)

| 파일 | 내용 | 촬영 |
|---|---|---|
| `stage-clear_360_mid-bloom.jpg` | 병합본 재번짐 중간 (0.7초), 열쇠 2 고리 = 13번 칸 | 3회차 재촬영 (`stage.mjs` 12:16) |
| `stage-clear_360_key2-final.jpg` | **열쇠 2 끝 상태 (Q1 수정 후)**: 내 판 고리 13 = 목표판 13, 낙하 칸 14 = 배지 2 반전만, 배지 가림 0 | 3회차 재촬영 (12:16) |
| `stage-clear_360x640_mid.jpg` | **360×640 연출 중 (1.7초, 3회차 수정 후)**: 1회 스크롤 169px → 카드 아래끝 564px·열쇠 문구 552px ≤ 버튼 위 576 − 12 (결함 #1 해소) | 3회차 재촬영 |
| `stage-clear_360_key-yellow.jpg` | 열쇠 3번째 노랑 끝 상태, 목표판 열쇠 칸 1칸·기호 12px·모서리 배지 | 3회차 재촬영 (12:16) |
| `stage-clear_1280_final.jpg` | 1280px 끝 상태 | 3회차 재촬영 (12:19) |
| `character-options_360.jpg` | 360px 전체, **배율 2 캡처** (캡처 화소로는 판독 가능), 실기기 배율 1에서 글자 약 5px → 판독은 1280·패널 확대본 | 3회차 재촬영 (12:22 + 주석 수정 뒤 재실행) |
| `character-options_1280.jpg` | 1280px 전체 (글자 약 17px) | 3회차 재촬영 |
| `character-options_1280_panel1-no-character.jpg` ~ `panel4-rejected.jpg` | 패널별 1.5배 확대 4장 | 3회차 재촬영 |
| `tokens_360_gray.jpg` | 회색조 보기 (R=B·G=P 같은 회색, 기호로 구분) | 3회차 재촬영 (`gray3.mjs`, tokens.html 동기화 뒤) |
| `wordmark_360_w1-opaque.jpg` | W1 겹침부 윗색 불투명 (혼색 없음) | 1회차 (견본 불변) |
| `l1_<견본>_360.jpg` / `l1_<견본>_1280.jpg` × 6 | 팀장 1 견본 6개 현행본 (board-drop-bloom·paper-ink-bg·tokens·icons·wordmark-placeholder·chain-bloom-tokens) | 3회차 재촬영 (`all.mjs` 12:20~12:21) + `l1_board-drop-bloom_360_land-controls.jpg` (`misc3.mjs`) |

- 결함 #1 (2회차 상태): 카드 안 별·열쇠 문구(676px)가 버튼 밑 → **3회차 해소**: 카드 아래끝 564px, 다시 재생 3회·열쇠 6종도 564px [확인: `stage_measure_output.json` `h640`·`h640_replays`] / 1회 스크롤 방식 = 사람 평가 전 [추정]
- 원본 캡처를 병합본 증빙으로 쓴 1회차 오류 정정 유지, 팀장 1 원 캡처 = `lead-1/samples/_index.md` 3장 ("수정 전" 표기)
