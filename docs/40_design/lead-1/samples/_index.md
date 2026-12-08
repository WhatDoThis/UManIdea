# 디자인 부서 팀장 1 샘플 목록

> 목적: 샘플 파일·목적·상태·라이선스·확인 기록을 한 표로 조회
> 결론: 단일 HTML 7개, 외부 요청 0 · 콘솔 오류 0 · 360px·1280px 가로 넘침 0 (부서장 재측정 2026-12-08 12:20~12:21, 검수 3회차)
> 채택 후 상태: `stage-clear.html` = 병합본 `docs/40_design/adopted/samples/stage-clear.html` 로 대체 (이 파일 = 대조용 보존, 채택 수 제외) → 채택 8 + 대체 보존 원본 1 (`docs/40_design/adopted/samples/_index.md`)
> 검수 1회차 반영 (부서장): 5개 파일 수정 (아래 1장 상태 열), 용량 갱신
> 검수 2회차 반영 (부서장): 3장 캡처 = 현행본 `adopted/captures/l1_*` 로 교체, 구판 = "수정 전" 표기 (Q3)
> 검수 3회차 반영 (수정 팀장): 3장 전체 경로, 1장 용량 = 실측 바이트·라이선스 열, 2장 1280px 열 = 부서장 측정 (Q2·Q3·Q7·Q13)
> 열람: 내장 브라우저, 로컬 서버 `http://127.0.0.1:8805/40_design/lead-1/samples/<파일>` (`.claude/launch.json` `docs-static-usability`)

## 1. 파일 목록

| 파일 | 목적 | 상태 | 용량(B) | 라이선스·출처 | 담당 |
|---|---|---|---:|---|---|
| `stage-clear.html` | 클리어 순간 (대안 A·B·C) | 대체됨 (보존) / 규칙상 열쇠색 칸 전부 강조 (KEY 2 고정 → 실제 1칸) → 병합본 1칸 규칙 | 45,314 | 자작 + 기호 경로 = 동결본 712770cedb8e SYMBOLS 사본 | m4 |
| `board-drop-bloom.html` | 5×5·6×6 먹판, 6색 방울 + 기호, 낙하 → 십자 번짐 | 채택 A / 3회차: 착지음 A·B·끔, `--dur-fall` 180/260 전환 | 43,727 | 자작 + 기호 경로 = 동결본 712770cedb8e SYMBOLS 사본 | m3 |
| `paper-ink-bg.html` | 절차적 종이·잉크 배경 생성기 (시드·파라미터 8개, 대안 3) | 채택 A 리소 | 21,046 | 자작 | m3 |
| `tokens.html` | 토큰 견본 (색·기호·대비·글자·간격·모션·색각 4보기) | 채택 (안B) / 3회차: `:root` = `design-tokens.md` 9장 동기화 사본 | 28,944 | 자작 | m2 |
| `icons.html` | 아이콘 20종 24px 격자, 18·24·48px, 대안 4안 | 채택 B | 26,385 | 자작 | m5 |
| `wordmark-placeholder.html` | 이름 없는 워드마크 자리표시 3안, `GAME_NAME` 교체 | 채택 W1 (겹침부 불투명, 혼합 층 0 [확인: `misc3_output.json`]) | 10,022 | 자작 | m5 |
| `chain-bloom-tokens.html` | 연쇄 번짐 대조군 경량 토큰 적용 사본 | 대조군 | 19,325 | 사본 (원본 `docs/10_idea/fun-audit/samples/chain-bloom.html` sha 7b54d5113127) + 토큰 | m2 |

- 라이선스 집계: 7개 중 **6 자작 + 1 사본** (chain-bloom-tokens), 외부 자산·글꼴·이미지 0, 유료 도구 0
- 용량 출처: `docs/40_design/adopted/tools/sizes_bytes_output.txt` (2026-12-08 12:24) [확인]
- 원본·동결본 수정 0: `overpaint-order-e00-712770.html` = 712770cedb8e, `chain-bloom-e00.html` = 375e3b32c8c7 [확인: 2026-12-08 sha256]

## 2. 확인 기록

| 파일 | 콘솔 오류 | 외부 요청 | 360px 넘침 | 1280px 넘침 (부서장 측정) | 팀원 기록 (1280px) |
|---|---:|---:|:---:|:---:|---|
| `stage-clear.html` | 0 | 0 | 없음 | 없음 | 0 (m4) |
| `board-drop-bloom.html` | 0 | 0 | 없음 | 없음 | 0 (m3) |
| `paper-ink-bg.html` | 0 | 0 | 없음 | 없음 | 0 (m3) |
| `tokens.html` | 0 | 0 | 없음 (표 스크롤 상자 안만) | 없음 | 0 (m2) |
| `icons.html` | 0 | 0 | 없음 | 없음 | 0 (m5) |
| `wordmark-placeholder.html` | 0 | 0 | 없음 | 없음 | 0 (m5) |
| `chain-bloom-tokens.html` | 0 | 0 | 없음 | 없음 | 0 (m2) |

- 부서장 측정: `docs/40_design/adopted/tools/all.mjs` → `all_output.json` (시작 2026-12-08T03:20:39Z = 12:20:39 KST, 종료 12:21:26), 360 × 900 배율 2 모바일 / 1280 × 900 배율 1 [확인]
- `board-drop-bloom` 5×5 25/25·6×6 36/36 (`--dur-fall` 260ms 에서도 불변) [확인: `all_output.json`, `land_output.json`]
- 넘침 판정: `scrollWidth` + 요소 오른쪽 끝, 표 가로 스크롤 상자 안 = 넘침 아님 [확인: `over_probe_output.json`]
- 팀원 기록 = 비교용 보존 열, 판정 근거 = 부서장 측정 열

## 3. 캡처

> 경로 기준: 모든 셀 = `docs/40_design/` 아래 전체 경로

| 파일 | 현행 캡처 (360 · 1280) | 수정 전 캡처 (비교용, 현행 증빙 아님) |
|---|---|---|
| `stage-clear.html` (원본) | `lead-1/samples/captures/stage-clear_360_final_v2.jpg` (원본 불변 → 현행) | `lead-1/samples/captures/stage-clear_360_final.jpg`·`lead-1/samples/captures/stage-clear_360_keystep.jpg` (구 팔레트) |
| `board-drop-bloom.html` | `adopted/captures/l1_board-drop-bloom_360.jpg` · `adopted/captures/l1_board-drop-bloom_1280.jpg`, 착지 조절부 `adopted/captures/l1_board-drop-bloom_360_land-controls.jpg` | `lead-1/captures/m3_board_360_5x5_A_v2.jpg`·`lead-1/captures/m3_board_360_6x6_A_v2.jpg` (1회차 수정 전) |
| `paper-ink-bg.html` | `adopted/captures/l1_paper-ink-bg_360.jpg` · `adopted/captures/l1_paper-ink-bg_1280.jpg` | `lead-1/captures/m3_paper_360_riso_v2.jpg` (섬유 보호 수정 전) |
| `tokens.html` | `adopted/captures/l1_tokens_360.jpg` · `adopted/captures/l1_tokens_1280.jpg`, 회색조 `adopted/captures/tokens_360_gray.jpg` (12:26 재촬영) | `lead-1/samples/_shots/m2_tokens_360.jpg` (회색조 보기 추가 전) |
| `icons.html` | `adopted/captures/l1_icons_360.jpg` · `adopted/captures/l1_icons_1280.jpg` | `lead-1/captures/m5_icons_360_set.jpg`·`lead-1/captures/m5_icons_360_alts.jpg` (견본 불변, 참고) |
| `wordmark-placeholder.html` | `adopted/captures/l1_wordmark-placeholder_360.jpg` · `adopted/captures/l1_wordmark-placeholder_1280.jpg`, `adopted/captures/wordmark_360_w1-opaque.jpg` | `lead-1/captures/m5_wordmark_360.jpg` (**수정 전: W1 겹침부 혼색**) |
| `chain-bloom-tokens.html` | `adopted/captures/l1_chain-bloom-tokens_360.jpg` · `adopted/captures/l1_chain-bloom-tokens_1280.jpg` (12:20 재촬영, HTML 11:08 이후) | `lead-1/samples/_shots/m2_chain-bloom-tokens_360.jpg` (`--gold` 교체 전) |

- 현행 캡처 촬영: 2026-12-08 12:20~12:26 (`all.mjs`·`gray3.mjs`·`misc3.mjs`), 모든 견본 최종 수정 시각 이후 [확인: 파일 시각 대조]
- 접미사 없는 `lead-1/captures/m3_*` = 구 팔레트 v1 기록, 비교용 보존
- 기호 12px 확대 `lead-1/samples/_shots/m2_symbols_12px.jpg` = 현행 (안B·먹 단일 기호) [확인: 열람 대조]

## 4. 검토 도구 (콘솔 함수)

| 파일 | 함수 | 값 |
|---|---|---|
| `stage-clear.html` | `window.__m4`, `window.__grain` | 끝 시각·지연·소리 정렬·`checkFinal` 결과 / 종이결 생성 ms |
| `board-drop-bloom.html` | `__runTest()`, `__ringCheck()`, `__bench(n)` | 번짐 칸 수·화소 일치 / 링 대비 / 그리기 비용 |
| `paper-ink-bg.html` | `__gen()` | 생성 ms·본문 대비 |
