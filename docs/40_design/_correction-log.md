# 디자인 부서 검수 3회차 수정 기록 (1회 수정, 재검수 없음)

> 목적: 검수 3회차 재작업 4항목·수정 목록·후속 6건의 반영 위치와 증빙을 한 표로 조회
> 결론: 재작업 Q3·Q8·Q10·Q12 요구 19건 전부 반영, 수정 목록 20건 중 18건 반영·2건 부분, 후속 6건 중 4건 처리·2건 잔여 / 자체 채점 22항목 101/110
> 작성: 2026-12-08, 디자인 부서 수정 팀장 / 근거: `docs/90_review/design/round-3.md` 7·8장, `_summary.md` 미해결 / 팀원 1인 (샘플·측정, 산출물 원문·캡처·출력 직접 열람 후 채점)

## 목차

1. 재작업 4항목 (7장)
2. 수정 목록 (8장)
3. 후속 6건 (`_summary.md`·`_adoption.md` 5장)
4. 샘플 변경·렌더 확인
5. 자체 채점 (22항목 × 0~5)
6. 잔여·위험

> 경로 기준: `docs/40_design/` / 행 번호 = 2026-12-08 수정 후

## 1. 재작업 4항목 (7장)

| 항목 | 수정 | 파일:행 | 증빙 |
|---|---|---|---|
| Q3-1 | 4장 증빙 → `adopted/captures/l1_board-drop-bloom_360.jpg`·`stage-clear_360_key2-final.jpg` (구판 = 수정 전 표기) | `lead-1/art-direction.md:96` | 캡처 12:16·12:20 재촬영 [확인: 파일 시각] |
| Q3-2 | 3장 모든 셀 `docs/40_design/` 기준 전체 경로, 원본 행 포함 | `lead-1/samples/_index.md:49~61` | 원문 |
| Q3-3 | `m2_symbols_12px.jpg` = 현행 표기 (안B·먹 단일 기호) | `lead-1/design-tokens.md:149` | 캡처 직접 열람 [확인] |
| Q3-4 | `character-options_*` 6장·`l1_*` 12장·`tokens_360_gray.jpg` 재촬영 (모든 견본 최종 수정 이후) | `adopted/samples/_index.md:45~53` | `all_output.json` 12:20~12:21, `svgcap_output.json`, `gray3_output.json` |
| Q8-1 | #8·#9·5장 #7: 2027-01-04 = 사양 문서 인계만, 코드 = D6 충족 뒤 | `_summary.md:49~50·80`, `_adoption.md:236` | 기준값 1장 구현 착수 조건 |
| Q8-2 | "등재 전 잠정" (상한 2.0초·리듬 4종·`--audio-offset`·열쇠 1칸), R3·R4·R7 우선 | `_summary.md:61·79`, `lead-1/design-tokens.md:227` | `_main-requests.md` 1장 |
| Q8-3 | R6에 "E0 1차 자극물 색 = 동결본 / 안B" 질의 | `_summary.md:70`, `_main-requests.md` R6 | 기준값 2장 D12-8 |
| Q8-4 | "E11" → "E0 1차 (8팀, 2027-03-09, 기준값 2장)", "R1~R7" → "R1~R9" | `lead-1/art-direction.md:6·225`, `lead-1/_summary.md:45`, `_baseline-notice.md:28` | grep 잔존 0 (현행 서술) [확인: `adopted/tools/tag_grep_output.txt` 3회차 절] |
| Q8-5 | C = D5 수정 반영 동결본 연출 (대조군), A = G2 강화안 | `lead-1/art-direction.md:168·301`, `_adoption.md:117`, `_summary.md:16` | 기준값 5장 "클리어 연출 포함" |
| Q10-1 | 중복 머리행 삭제 | `_adoption.md:21~22` | 원문 |
| Q10-2 | "65 > 62", K12 "9파일 (채택 8 + 원본 1)" | `_adoption.md:115·60` | 4.1 표 팀장 1 측 9행 [확인] |
| Q10-3 | K01 문구 = 규칙상 전부 (KEY 2 고정 → 실제 1칸), 감점 폭 재검토·재검산 3안 | `_adoption.md:50·83~94` | 원본 241·243·528행 [확인], 65/62·67/62·64/62 [확인: 계산] |
| Q10-4 | G1·G5·G6 = "반영됨, R9 승인 대기 (부서장 자체 보완)" | `_adoption.md:129·133·134`, `_adoption-checklist.md:88~90` | 원문 |
| Q10-5 | 체크리스트 sha256 사전 기록 절차 명문화 | `_adoption-checklist.md:19~25` | 원문 |
| Q10-6 | 2.1 화면 정체성 [추정] | `_adoption.md:111` | 원문 |
| Q12-1 | 단일 원본 = 9장 CSS 블록, `tokens.html` 동기화 (88 ↔ 88, 14 ↔ 14, 차집합 0) | `lead-1/design-tokens.md:224~226`, `lead-1/samples/tokens.html:51~65` | `adopted/tools/token_sync_output.txt` [확인] |
| Q12-2 | 6부서 인계 = `--misreg` 1px·판 밖 2/−1px 잠정 사용 | `lead-1/design-tokens.md:276`, `_summary.md:45·81`, `_adoption.md:233` | 원문 |
| Q12-3 | 견본 `plan()` = `ms('--audio-offset', 0)` (C = −100 고정) | `adopted/samples/stage-clear.html:42·513`, `lead-1/art-direction.md:234` | 원문 열람 [확인], 재실행 끝 1,901~1,920ms 불변 |
| Q12-4 | 미해결 #13 리듬·착지 토큰 검증 담당·기한 | `_summary.md:54` | 원문 |
| Q12-5 | #12 담당 = 5부서 단독 | `_summary.md:53` | 원문 |

- 부수 발견: 9장 "13종" = 실제 12변수 + `.num` 규칙 → 정정 (`lead-1/design-tokens.md:267`)
- K01 재검산: 검수 3장 4) "+1 → 66" = 가중 ×2 미반영, 실제 67/62 (결론 동일) → `_adoption.md:93`

## 2. 수정 목록 (8장)

| 항목 | 수정 | 파일:행 | 상태 |
|---|---|---|:---:|
| Q1-a | 움직임 줄이기 행 → "해당 없음 (낙하 단계 없음, offset null)" | `lead-1/art-direction.md:217`, `_adoption.md:188` | 반영 |
| Q1-b | 360×640 연출 중 재촬영 (카드 아래끝 564 ≤ 576 − 12) | `adopted/captures/stage-clear_360x640_mid.jpg` | 반영 [확인: 캡처 열람] |
| Q1-c | 움직임 줄이기 소리 대안 2개 + [추정] | `lead-1/art-direction.md:237~241` | 반영 |
| Q1-d | 지연 "내장 브라우저 약 54ms" 조건 병기 | `lead-1/art-direction.md:222`, `_adoption.md` 4.2 주석 | 반영 |
| Q2-a | `chain-bloom-tokens`·`character-options` 최종본 재측정, 시각 기재 | `lead-1/samples/_index.md:39`, `adopted/samples/_index.md:34` | 반영 |
| Q2-b | SVG 360px 판독 불가 담당·기한 | `_summary.md:55` (#14) | 반영 |
| Q2-c | lead-1 `_index` 2장 1280 열 = 부서장 측정, 팀원 기록 별도 열 | `lead-1/samples/_index.md:29~42` | 반영 ("171" 원값 특정 불가 → 열 분리로 대체) |
| Q4 | `--hl-warn-text` × plate 12.17·blank 10.39 | `lead-1/design-tokens.md:76~80` | 반영 [확인: `ring_contrast_output.txt`] |
| Q5-a | 6색별 고리 ↔ 칸 대비 표 (Y 바깥 1.16 / 안쪽 14.58) | `lead-1/art-direction.md:147~158` | 반영 [확인: 같은 출력] |
| Q5-b | 4장 출처 `m2_contrast_output.txt`, ΔE00 ≥ 10 = 자체 기준, G·O 5.2 출처 | `lead-1/design-tokens.md:105·107·119` | 반영 |
| Q5-c | E0-0 O·B 12px 우선 시험·판정 기준 | `lead-1/design-tokens.md:150` | 반영 (기준 = [추정], M3 승인 요청) |
| Q6-a | IP-08 행 분리 (자산·담당·기한), 기각 예 = 의도된 반례 | `adopted/art-direction-addendum.md:38·44~52` | 반영 |
| Q6-b | 공유 아이콘·W1 관용형, 안 2 눈 ↔ Y 기호 충돌 | `adopted/art-direction-addendum.md:39~42` | 반영 |
| Q7 | SVG 기호 출처 동결본 712770cedb8e 1개 통일, lead-1 라이선스 열, "6 자작 + 1 사본" | `adopted/samples/character-options.svg:10`, `lead-1/samples/_index.md:14~24` | 반영 |
| Q9 | 클리어 A/B/C 비교 표, 11장 비추천 사유 5행 | `lead-1/art-direction.md:244~253·305~309` | 부분 (B·C 끝 ms = [미확인], 견본 없음) |
| Q11 | 6장 생성 시간 → `_adoption.md` 4.3 인용 | `lead-1/art-direction.md:141` | 반영 |
| Q13-a | 용량 = 실측 바이트 (9,900~55,408B), 출력 파일 보존 | `lead-1/art-direction.md:122`, `adopted/tools/sizes_bytes_output.txt` | 반영 |
| Q13-b | 7.1 칸 번호 기준 주석 | `lead-1/art-direction.md:184` | 반영 |
| Q13-c | 셀 여러 정보 묶음 → 행 분리 | `_adoption.md` 1.3 표, addendum 2.1 표 | 부분 (기존 표 전체 분해는 미실시) |
| Q13-d | `65 > 60`·`8파일`·`E11` grep 잔존 → `tag_grep_output.txt` | `adopted/tools/tag_grep_output.txt` 끝 절 | 반영 (잔존 = 정정 기록 원 기재 열·이력만) |

## 3. 후속 6건

| # | 항목 | 처리 | 파일:행 | 증빙 |
|:---:|---|---|---|---|
| 1 | 360×640 "다음 판" 버튼 겹침 | `fitStage()` 높이 < 760 화면 1회 스크롤 169px → 카드 아래끝 564, 열쇠 문구 552, 판 위끝 23 | `adopted/samples/stage-clear.html:584·663` | `stage_measure_output.json` `h640`·`h640_replays` (열쇠 6종 564) [확인] |
| 2 | 워드마크 W1 혼색 | 겹침부 혼합 층 0·윗색 빨강 불투명 확인 (수정 불필요), IP-08 행 분리 | addendum 2.1 #1 | `misc3_output.json` [확인] |
| 3 | `--dur-fall` 260 후보 | 180/260 전환 견본, 25/25·36/36 불변 | `lead-1/samples/board-drop-bloom.html:39·135·570` | `land_output.json`, `all_output.json` [확인] |
| 4 | 판 어긋남 px | 6부서 잠정값 인계 (통일 = 5부서 2027-02-15) | 1장 Q12-2 | 원문 |
| 5 | 착지음 미설계 | 후보 A 사인 196Hz 색별 5음 90ms 0.22 / B 잡음 1,400Hz 60ms 0.30 / 소리 끔 / 움직임 줄이기 유지 | `lead-1/samples/board-drop-bloom.html:42~48·425~453·461` | 계획 음−착지 0 = 코드 산식 [확인] / 화면 착지 지연 실측 0.8~13.5ms [확인: `land_output.json`] / 청취 [추정] |
| 6 | 안B 팔레트 재탐색 | 미처리 (이번 1회 수정 범위 밖) | `_adoption.md:235` | 기한 2027-01-04 유지 |

## 4. 샘플 변경·렌더 확인

| 파일 | 변경 | 360px 렌더 | 용량(B) |
|---|---|---|---:|
| `adopted/samples/stage-clear.html` | `fitStage()`, `--audio-offset` 연결 | 콘솔 0·외부 0·넘침 0, 36/36 [확인: 헤드리스 Edge + 캡처 열람] | 55,408 |
| `lead-1/samples/board-drop-bloom.html` | 착지음 A/B/끔, 낙하 180/260 | 같음, 25/25·36/36 [확인: 캡처 열람] | 43,727 |
| `lead-1/samples/tokens.html` | `:root`·움직임 줄이기 동기화 | 같음 [확인: 회색조 캡처 열람] | 28,944 |
| `adopted/samples/character-options.svg` | 주석 1행 (렌더 불변) | 재촬영 [확인: `svgcap_output.json` errs 0] | 9,977 |

- 측정: Edge 헤드리스 + CDP (`adopted/tools/*.mjs`, 설치 0·외부 패키지 0), 내장 브라우저 직접 열람 = [미확인: 이번 회차 미사용]
- 신규 도구: `land.mjs`·`token_sync.mjs`·`sizes_bytes.mjs`·`misc3.mjs`·`gray3.mjs`·`ring_contrast.py` (`cdp.mjs` = 포트 재사용 보완)

## 5. 자체 채점 (22항목 × 0~5, 5 = 요구 전부 + 원문·출력 대조)

| # | 항목 | 점수 | 근거 |
|:---:|---|--:|---|
| 1 | Q3-1 증빙 교체 | 5 | 현행 캡처·재촬영 시각 |
| 2 | Q3-2 전체 경로 | 5 | 3장 전 셀 |
| 3 | Q3-3 12px 캡처 표기 | 5 | 직접 열람 |
| 4 | Q3-4 캡처 최신성 | 5 | 견본 수정 시각 < 캡처 시각 |
| 5 | Q8-1 D6 정합 | 5 | 3곳 동일 문구 |
| 6 | Q8-2 등재 전 잠정 | 5 | 인계 절·9장 |
| 7 | Q8-3 R6 질의 | 5 | 요청표 선택지 포함 |
| 8 | Q8-4 E11·R1~R9 | 5 | grep 현행 0 |
| 9 | Q8-5 A/C 위치 | 5 | 4곳 |
| 10 | Q10-1·2 표·수치 | 5 | 원문 |
| 11 | Q10-3 K01 재검토 | 4 | 재검산 3안 / 점수 유지 판단 = 팀장 재량 |
| 12 | Q10-4·5·6 | 5 | 원문 |
| 13 | Q12-1 토큰 동기화 | 5 | 88 ↔ 88 출력 |
| 14 | Q12-2~5 인계 | 5 | 원문 |
| 15 | Q1 수정 목록 | 5 | 4건 |
| 16 | Q2·Q4·Q5 수정 목록 | 5 | 계산 출력 보존 |
| 17 | Q6·Q7 수정 목록 | 5 | addendum 2.1 |
| 18 | Q9·Q13 수정 목록 | 3 | Q9 B·C 실측 없음, Q13 셀 분해 일부 |
| 19 | 후속 #1 버튼 겹침 | 4 | 측정 통과 / 스크롤 방식 사람 평가 전 |
| 20 | 후속 #3·#5 견본 | 4 | 계획 동기 [확인] / 청취·체감 [추정] |
| 21 | 후속 #6 팔레트 | 1 | 미처리 |
| 22 | 메인 요청표 | 5 | 14건 × 선택지·추천·사유·기한 |
| | **합계 (만점 110)** | **101** | 기준 미달 (≤ 3) = #18·#21 → 6장 잔여 |

## 6. 잔여·위험

- 안B 팔레트 재탐색 (#6) = 팀장 1 · 2027-01-04
- 클리어 B·C 끝 시각 실측 없음 (Q9) = 팀장 1 · 2026-12-22
- 낮은 화면 1회 스크롤 = 화면 위 조작 버튼 일부 화면 밖 (판 위끝 23px) → 5부서 화면 설계 검토 [추정]
- 착지음: 움직임 줄이기 + "시연 순서 넣기" 시 6음 동시 재생 (실제 조작은 1개씩) [확인: 팀원 보고]
- 내장 브라우저 360px 직접 열람 = 이번 회차 미실시 [미확인], 헤드리스 측정·캡처만
- 메인 판단 대기 14건 = `_main-requests.md`
