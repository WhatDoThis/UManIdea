# 설계 부서 검수 3회차 정정 기록 (`docs/90_review/engineering/round-3.md` 6·7장)

> 결론: 재작업 9항목 (Q2·Q3·Q4·Q7·Q8·Q10·Q11·Q13·Q14) + 수정 목록 5항목 (Q1·Q5·Q6·Q9·Q12) **전 항목 반영**, 부분 반영 0, 이월 3건 (실측 대상 = 5장)
> 범위: 메인 지시 1회 정정 (새 검수 회차 없음) / 작성: 설계 부서장, 2026-12-08 / 팀원 4인 병렬 (A 본문 아키텍처, B ADR·빌드, C WBS·테스트, D 레퍼런스·스파이크) + 부서장 직접 (요약·채택·스파이크 결과)
> 행 번호 = 2026-12-08 정정 완료 시점, 증거 = 원문 `파일:행` 또는 실행 명령 + 출력 파일

## 목차

1. 항목별 처리 현황
2. 부서장 직접 정정
3. 부서장 판단 (팀원 간 충돌 해소)
4. 팀원 정정 기록 (A·B·C·D)
5. 미해결·이월
6. 재실행 증거

## 1. 항목별 처리 현황

| 항목 | 구분 | 핵심 정정 | 담당 | 상태 |
|:---:|---|---|---|:---:|
| Q1 | 수정 | "없음" 칸 출처·재계수 (일일 5/1/9, 포털 SDK 7/2/6)·구성 줄 18 = 15 + 3·A1·열람일 | D | 완료 |
| Q2 | 재작업 | 전이 1 init → loadingStart, 전이 24~27, L2·셸·CLI 시그니처, ClockPort, 형 이관 | A (+C 시험 M1) | 완료 |
| Q3 | 재작업 | **전이 20 = triesLeft 0 → 다시 하기 (시도 3회 복구)**, 자동 재시작 = 전이 25, SC1~SC9 | A | 완료 |
| Q4 | 재작업 | **ADR-004 h 131 / 139**, 수수료 [미확인: U-22], **CSP script-src 위험**·Inspector 위반 0, E2 1곳 | B (+부서장 D10 출처) | 완료 |
| Q5 | 수정 | ADR-002 3.1 puzzlegen 판정, ADR-003 머리 기초 문서 대체·기한, `_summary` 3a 근거 행 | B·부서장 | 완료 |
| Q6 | 수정 | ADR 결과·대가·위험 절, ADR-005 대가 절, 상태 줄 결정 기록 칸 | B | 완료 |
| Q7 | 재작업 | **0.94초 = 전송분 [계산] / 1.30초 = 실행분 [미확인]**, SDK init → 최악 5.24초 → 대응 4.69초 채택 | A·부서장 | 완료 |
| Q8 | 재작업 | **10.9 → 10.5 ms**, 12.5 ms = [미확인], 3회차 재실행 12.1 ms | 부서장 | 완료 |
| Q9 | 수정 | ST2 → ST1-b, SH1 신설 (합계 55 불변), Edge 없음 → skip + 기록, V-c 한계 | C·D | 완료 |
| Q10 | 재작업 | B5 처리방침 URL, 문구 표시 확정, R12 파일별 해시, Python 3.12.10, ExperimentalWarning 규칙 | A·B | 완료 |
| Q11 | 재작업 | **22 → 14작업일**, O-09 12주·1월 표, 02-12 과부하 해소, C-20 위험, 후속 ADR 3 h | C·부서장 | 완료 |
| Q12 | 수정 | 보안 판정 행, 스파이크 주석 5파일, HEAD 명령 위치·헤더 [미확인], Edge 옵션 [미확인] | D·부서장 | 완료 |
| Q13 | 재작업 | **K 근거 행 교정 (file:line)**, 5장 1) 재적용 = 총점 변동 0, K12 14작업일, G16·G17 | 부서장 | 완료 |
| Q14 | 재작업 | 모순 6건 해소 (확인 1·3·4·5·9·12), MD1~MD7, 결론 분할, 구판 표기 | 전원 | 완료 |

## 2. 부서장 직접 정정

| 항목 | 정정 내용 | 파일:행 (수정 후) | 증거 |
|---|---|---|---|
| Q8-1 | `out-canvas-sketch.txt` 판정 줄 10.9 → 10.5 ms (판당 0.0287 ms), 정정 줄 추가 | `lead-1/spike/out-canvas-sketch.txt`:18·19 | 같은 파일 14행 출력 원문 [확인] |
| Q8-1 | `spike-results.md` 머리 인용 → 0장 재현 기록 표 (원문 11.6 / 1회차 12.5 / 2회차 10.5 / 3회차 12.1 ms) | `lead-1/spike-results.md`:10·13~22 | `out-canvas-sketch.txt` 4·14·26행 |
| Q8-1 | `_adoption.md` 7장 #1 10.9 → 10.5 ms + 3회차 12.1 ms | `_adoption.md`:186 | 같음 |
| Q8-2 | 1회차 12.5 ms = [미확인: 출력 원문 미보존] | `lead-1/spike-results.md`:18, `_adoption.md`:186 | round-3 1장 #2 |
| Q8 재실행 | 3회차 재실행 블록 추가: 바이트 값 전부 일치 (fillRect 26·호출 102·r3 c2·1,862/967/713·8,320·154,198/29,372 B), drawBoard 12.1 ms | `lead-1/spike/out-canvas-sketch.txt`:21~30 | `node canvas-sketch.cjs` (작업 폴더 `lead-1/spike`, node v24.11.1, exit 0) [확인: 재실행] |
| Q7-1 | `_summary` #10 = "전송분 0.94초 [계산] + 실행분 1.30초 [미확인: 가정, 파싱·컴파일 0.30 포함]", 최악 5.24초·대응 4.69초 | `_summary.md`:25 | 보완본 7.2 (355~362행) |
| Q7 판단 | 최악값 대응안 (init 대기 중 팩 검증·첫 그리기 계산 선수행) = **부서장 채택** | `adopted/architecture-addendum.md`:361·362, `lead-1/architecture.md`:609·747 | 0.94 + 0.30 + 3.00 + 0.45 = 4.69초 [계산: 부서장 검산] |
| Q7 재실행 | 파싱·컴파일 가정치 재실행 = compile 0.53 + run 0.31 + json 0.49 = 1.32 ms (보존 1.43 ms, 바이트 34,623·127,277 동일) | `lead-1/spike/out-parse-cost-sketch.txt` (덮어쓰기 0) | `node parse-cost-sketch.cjs` [확인: 재실행, 시간 = 측정 잡음] |
| Q11-1 | `_summary` #9·미해결 #3 = ≤ 14작업일 (여유 1일), 에이전트 합계 176 h | `_summary.md`:24·61 | `lead-1/work-breakdown.md` 9·116행 [계산] |
| Q11-1 | 체크리스트 K12 구현 창 22 → 14작업일 | `_adoption-checklist.md`:8·49 | 같음 |
| Q13-1 | K1 1안 근거 = `members/01_reference-implementations.md` 219·220·221·225·233·234·235행 (S23·S24·S25·S29·S37·S38·S39 = 7건), 3안 "19건" = `lead-3/reference-implementations.md` 270행 (구 268) | `_adoption.md`:29 | 해당 행 열람 [확인] |
| Q13-2 | K3 근거 = 판정 내용 행 (1안 247·248·290행, 2안 283·285·291행, 3안 265·281행 + draft grep 0건), K14 3안 22·34행 | `_adoption.md`:31·42 | 해당 행 열람·grep [확인] |
| Q13-3 | 5장 1) 규칙 재적용: K2 2안 = `lead-2/architecture.md` 96·143행, K2 3안 = `lead-3/architecture.md` 155·247행, K13 1안 = `out-canvas-sketch.txt` 2~7·12~17·24~29행 기입, K11 3안 = 상한 4 명기 → **총점 83 / 98 / 88 변동 0** | `_adoption.md`:30·39·41·54 | [확인: 계산] |
| Q13-4 | K12 기준 14작업일 재채점: 2안 임계 상한 13 ≤ 14 → 4 유지, 1·3안 3 유지 (3안 작업일 표 0건 grep) | `_adoption.md`:40 | `lead-2/work-breakdown.md` 48·113·117행 |
| Q13-5 | 기준안·본문 골격 정의 + 1안 골격 사용 사유 (비용·위험) | `_adoption.md`:55·56 | 2.1 #6 |
| Q13-6 | 5.2 G16 (reference-addendum, 3 / 2)·G17 (ADR-007, 2) 추가, 귀속 2안 11·3안 6·합 17, 1·2·3회차 증감표, 6.1 복원 결정 분리 | `_adoption.md`:149·150·156~162·176 | `adopted/reference-addendum.md` 9~17행, ADR-007 9행 [확인] |
| Q13-7 | K14 2안 재채점 = **검수팀 확인 대상** 표기 | `_adoption.md`:42 | round-3 4장 R4 |
| Q12 | 7장 #16 병합 자료 보안 판정 행 | `_adoption.md`:203 | `adopted/reference-addendum.md` 표 아래 줄, `vc-capture.cjs` |
| Q14-1 | `_summary` 정정 기록 표에 Q4·Q7·Q8·Q11·Q13 3회차 행 | `_summary.md`:143~147 | 이 문서 |
| Q14-3 | `_summary` 결론 3줄 = 한 줄 한 사실, 미해결 표 1~14 재번호 | `_summary.md`:5~9·55~72 | - |
| Q14-7 | `lead-1/_summary.md`·`_scorecard.md` 머리 "구판" 표기 | `lead-1/_summary.md`:3, `lead-1/_scorecard.md`:3 | - |
| 머리 채택 일치 | `_summary` 결론 1행 = "채택 = 기준안 팀장 2안 98 / 110, 본문 골격 = 1안 파일 위치 (결정 권한 없음)" (구 "1안 98/110" 표기 = 1회차 판정, `_adoption.md` 3.2 에만 기록으로 보존) | `_summary.md`:7 | `_adoption.md` 3행·1장 45행 총점 [확인] |
| MD 기호 | `_summary`·`_adoption` 메인 결정 M → MD (시험 ID M1~M18 유지) | `_summary.md` 전역, `_adoption.md`:230·240 | grep 잔여 결정용 `M[1-7]` 0건 [확인] |
| E2 충돌 | 보완본 4.1 #5 "셸에서도 강제" → `guard.ts` 1곳 (ADR-004 E2 정합) | `adopted/architecture-addendum.md`:107 | 팀원 B 연계 요청 |
| D10 출처 | ADR-004·build-and-deploy 수수료 출처 = 3팀 문서 직접 인용 → 기준값 3·6장 인용으로 교정, 목표 구분 33,000~49,500원 병기 | `lead-1/adr/ADR-004-portal-sdk-abstraction.md`:65·69, `lead-1/build-and-deploy.md`:132 | `baseline-values.md` 3·6장, D10·D13-2 [확인: 열람] |

## 3. 부서장 판단 (팀원 간 충돌 해소)

| # | 충돌 | 판단 | 근거 |
|:---:|---|---|---|
| 1 | 처리방침: 본문 "링크 숨김" ↔ ADR-004 "숨김 대신 문구 표시" | 문구 표시로 통일 | 법률 조건 ② (표시 의무) 쪽 보수안, 3팀 확인 대기 |
| 2 | E2 위치: ADR-004 `guard.ts` ↔ 보완본 "셸에서도 강제" | `guard.ts` 1곳 | 중복 구현 = 연속 2회 호출 판정 불일치 위험 |
| 3 | 첫 상호작용 최악 5.24초 > 5초 | 대응안 4.69초 채택 | 전이 1 순서 유지, 추가 h 0 [추정] |
| 4 | 수수료 출처: 3팀 문서 직접 인용 ↔ D10 단일 원본 | 기준값 3·6장 인용 | D10 |
| 5 | 에이전트 합계 173 → 176 h (후속 ADR 3 h) | 수용, 코드 h 131 / 139 불변 | 팀원 C 계산, ADR-004 영향 0 |

## 4. 팀원 정정 기록

### 4.1 팀원 A (`lead-1/architecture.md`, `adopted/architecture-addendum.md`, `schema-check`)

| 항목 | 정정 내용 | 파일:행 (수정 후) | 증거 |
|---|---|---|---|
| 공통 | 머리 "검수 3회차 정정 (2026-12-08)" 줄 추가 | 본문:7, 보완본:5, `schema-check.cjs`:2, `out-schema-check.txt`:1 | - |
| Q2-1 | 전이 1 부수 동작 = ① `await portal.init()` (≤ 3초) ② `loadingStart()` ③ 빈 격자, 시험 M1 순서 단언 추가 요구 명기, 전이 2·3 = init 대기 전이 1 에서 끝남 명시, 상태도 라벨 갱신 | 본문:463·464·465, 424 | round-3.md 1장 #7, 6장 Q2 1) / 시험 M1 정의 `lead-1/test-strategy.md` 142행 (본 파일 수정 범위 밖 → 단언 추가 = 해당 담당) |
| Q2-2 | L2 `GameDeps`·`GameCmd`·`Game`·`createGame(deps)`·`dispatch(cmd)`·`start()`, 셸 `BootEnv`·`boot(env)` 순서 5단, 2.5.3 CLI 표 (셸 boot·`gen_boards.py` 현행/확장·`tools/pack`·재현 검사: 인자·출력·종료 코드) | 본문:234~268, 322~330 | `docs/80_gameplay/tools/gen_boards.py` 3·203~215행 (`--out`·`--criterion-e`·`sys.exit`) [확인: 열람], 나머지 [제안] |
| Q2-3 | 전이 24 광고 미자격 통과, 25 chain 자동 재시작, 26 비플레이 상태 숨김, 27 플레이 중 런타임 오류 + 상태도 3줄 | 본문:486~489, 447~449, 457 | round-3.md 6장 Q2 3) |
| Q2-4 | 2.2 구조도 `ClockPort` 노드 + 설명 줄, 2.1 앱 셸 행 `src/shell/index.html` | 본문:73~75·85, 63 | round-3.md 6장 Q2 4) |
| Q2-5 | `Command`·`Frame` 형 + view 함수 5종 → 본문 2.5 "L2 game/view" 블록, 보완본 3장 = "본문 2.5 이관" 표기 (구 정의 줄 → 이관 주석) | 본문:253~262, 보완본:82·86 | 보완본 구 3장 84~86행 |
| Q3-1 | 전이 20 정정: chain = triesLeft 0 → "다시 하기" = 시도 3회 복구·used 0 (구 "chain = 시도 남음"), 시도 남음 = 전이 25 별도 | 본문:482, 487, 320 | `10_idea/fun-audit/samples/frozen/chain-bloom-e00.html` 191·193·122·218·219행 [확인: 열람] |
| Q3-2 | `ChainAction` = tap / autoRestart / retry 분리, apply 규칙 주석 갱신 | 본문:176~179, 187 | 같은 원문 122·193·218·219행 |
| Q3-3 | 2.5.1 대응표 `rewind` `returned` 행, `newGame` S 인자 행 | 본문:303·304 | `80_gameplay/prototypes/engine/overpaint-engine.js` 137·208~217·227~229행 [확인: 열람] |
| Q3-4 | `Pack` overpaint 분기에 `answer_format?: string` | 본문:195·197 (Pack 196~197행) | `spike/overpaint-pack-v2.schema.json` 26행, `gen_boards.py` 220행 부근 head [확인: 열람] |
| Q3-5 | 2.5.2 `E_CHAIN_OUT_OF_BOARD`·`E_CHAIN_ENDED` [제안] 표기 + 사유 줄 | 본문:313·315·317 | 원문 228행 = `return` 만 |
| Q3-6 | 스크립트 라벨 C1~C9 → SC1~SC9, 재실행 → out 재생성: 시험 9 / 실패 0, 구 방식 오류 114 재확인 | `schema-check.cjs`:2·113~121·124, `out-schema-check.txt`:1~11·23 | `node docs/60_engineering/lead-1/spike/schema-check.cjs > docs/60_engineering/lead-1/spike/out-schema-check.txt` (작업 폴더 `C:\Project\UmanIdea`, node v24.11.1, exit 0) |
| Q7-2 | 보완본 7.2: SDK 로드 0.58초 [계산]·init ≤ 3.00초 행, 로딩 init 대기 여부 행 (전이 1 대기·전이 2 재대기 0), 일반 2.24초 / 최악 5.24초 > 5초 [계산] 재판정, 대응안 4.69초 [제안], 구 판정 행 보존 | 보완본:355~362 | CG br 25,876 B (본문 6.1 S37), 5부서 02 L01 3초, Lighthouse 1,638.4 Kbps·RTT 150 ms (보완본 346행) |
| Q7-2 (본문) | 6.1 첫 상호작용 행·6.3 SDK 행·합계·정정 줄을 같은 수치로 | 본문:578, 605~609 (606·607 = SDK·합계) | 보완본 7.2 |
| Q7-3 | 배수 근거 1개 = gzip 비율 (100 KB ÷ 29,372 B = 3.40), 원본 비례 미사용, 구성 차 약 5% [미확인] | 보완본:351 | `spike/out-parse-cost-sketch.txt` js 34,623 + json 127,277 B, 본문 6.2 29,372 B |
| Q7-4 | 미측정 70.6 KB ↔ B1 경보값 3단 (모듈 할당 초과 경고·합 > 80 KB 경보·> 100 KB 중단), 구 "70 KB 초과 경고" 정정 흔적, 본문 6.2·10장 #2 연결 | 보완본:375·376, 본문:595·738 | 보완본 7.1 할당표 |
| Q7 표기 | 전송분 0.94초 = [계산], 실행분 1.30초 = [미확인: 가정, 파싱·컴파일 0.30 포함] 통일 | 보완본:355, 본문:578·605 | 지시 표기 원칙 |
| Q10-2 | 8.2 "링크 숨김" → "링크 숨김 대신 처리방침 주소 문구 표시" (정정 흔적), "법률 조건 ② 정합 = 3팀 확인 대기 [미확인]" 행, 보완본 2.1 ② 같은 내용, 10장 #12 | 본문:681·682·748, 보완본:41 | `lead-1/adr/ADR-004-portal-sdk-abstraction.md` 87·95행 [확인: 열람] |
| Q14-2 | 보완본 머리 "96점" → "98점" (정정 흔적) | 보완본:7 | round-3.md 1장 #12 |
| MD | 메인 결정 기호 M5 → MD5 (시험 M1~M18 유지, 전이 21 "(M1)" = 시험이라 유지) | 본문:9·41·265·364·520·746, 보완본:4·334 | `grep -nE "\bM[1-7]\b"` 잔존 = 정정 흔적 문구만 |
| 추가 | 10장 #11 최악값 위험 행 | 본문:747 | 보완본 7.2 |
| 미반영 | 시험 M1 순서 단언 자체 (test-strategy.md 142행) | - | 담당 파일 밖 → 본문 전이 1 에 요구만 명기 |
| 미반영 | 최악값 대응안 채택 여부 | - | 결정 = 부서장 ([제안] 표기) |

### 4.2 팀원 B (`lead-1/adr/`, ADR-007, `build-and-deploy`)

| 항목 | 정정 내용 | 파일:행 (수정 후) | 증거 |
|---|---|---|---|
| Q4-1 | h 127/135 → 131 (안 B) / 139 (안 A), "구" 값 병기, 근거 줄 추가 | `adr/ADR-004`:59·68 | `adopted/work-breakdown-addendum.md`:25·26·30, `lead-1/work-breakdown.md`:104·108 (127 = C-20 +4 누락) |
| Q4-2 | 수수료 "≤ 90,000원 [확인]" → [미확인: U-22] 45,000~90,000 / 540,000~1,080,000원 병기, 3팀 06 재계산 차이 참고 줄 | `adr/ADR-004`:65·69, `bd`:132 | `docs/30_legal/03_distribution-compliance.md`:153, `docs/30_legal/04_risk-register.md`:997 (U-22 부분·2027-01-31), `docs/30_legal/06_free-path-reclass.md`:26 (396,000~594,000 VAT 포함) |
| Q4-3 | 8.2 #7 에 CSP `script-src` 차단 → 광고·init 실패, 허용 시 B5 확대 추가 / Inspector 검사 = `script-src`·`connect-src` 위반 0 / R14 동일 항목 | `adr/ADR-004`:196·134, `bd`:219 | round-3.md:118 |
| Q4-4 | 8.2 #1 = "승인 #4 미취득 → 전 포털 제출 불가, 가능 산출물 = mock 빌드" (구 문구 보존), `bd` 4장·8장 위험 동기화 | `adr/ADR-004`:190, `bd`:116·242 | round-3.md:118 |
| Q4-5 | E2 위치 = 어댑터 공통 래퍼 1곳 `src/ports/portal/guard.ts` [제안], 근거 1줄 | `adr/ADR-004`:109·114 | ADR-004 G1 가드·mock `playing` (7장) / **부분**: `adopted/architecture-addendum.md`:107 "셸에서도 강제" 충돌 → 담당 외, 정정 요청만 기재 |
| Q4-6 | CG·GD 열 칸별 출처 ID·열람일 (C1·C2·G1·G2 재사용, 새 웹 열람 0), G2 열람일·출처 없는 칸 = [미확인] | `adr/ADR-004`:33~44·46 | ADR-004 9장 출처 표 (C2 "열람 2026-12-08 취합 당시", G2 일자 없음) |
| Q10-1 | B5 예외 표에 처리방침 URL 1건 (`src/ports/render/settings.ts` [제안]) 행, B5 행, 3.1 #3 계수식 = 3N + 1, #7 신설, R16 갱신 | `bd`:86·99·103·107·221 | `lead-1/architecture.md`:55 (렌더러 = DOM 버튼·문구)·611 (외부 링크 = 처리방침 1개) |
| Q10-2 | 표시 방식 = "숨김 대신 문구 표시" 확정 (부서장 결정), 인터페이스 주석 "링크 숨김" 정정, 3팀 확인 대기 U10 행 | `adr/ADR-004`:93·102, `bd`:234 | round-3.md:39 (확인 9) / `architecture.md`:611 = 다른 팀원 담당 (미수정) |
| Q10-3 | R12 = zip 해제 후 파일별 sha256 = 동결 `SHA256SUMS` 전 행 일치 | `bd`:217 | round-3.md:41 (확인 11) |
| Q10-4 | 머리 = 허용 목록 안 B 1출처 / 안 A 3출처 + 처리방침 1 / 3장 제목·목차 = "빌드 7단계 중 6단계, 검사 B1~B9" / 5장 용도 = G3 이후 보조 | `bd`:9·16·78·136 | round-3.md:90 (R1·R5) |
| Q10-5 | 1장 Python 행 = Python 3.12.10 [확인: 실행] / 2장 = "node 내장 + 기존 Python", 결론 줄 동기화 / ExperimentalWarning = `node --disable-warning=ExperimentalWarning` 고정 | `bd`:32·35·58·8 | 실행: `python --version` → Python 3.12.10 / `node -e "require('module').stripTypeScriptTypes(...)"` 경고 1줄 ↔ `node --disable-warning=ExperimentalWarning -e ...` 0줄 (node v24.11.1) |
| Q5 | ADR-002 3.1 InkGrid puzzlegen 판정 표 (미재사용) / ADR-003 머리 "기초 문서 3.1 대체" + 기한 2027-01-04 [제안] | `adr/ADR-002`:37~46, `adr/ADR-003`:9 | 실행 (읽기 전용): `find src/main -name '*.kt'` 13파일·807줄, 전체 17파일·1,038줄 / `docs/00_foundation/inkgrid-analysis.md`:46·67 |
| Q6 | ADR-003 6장 → 6 결정·결과 + 6.1 대가·위험 (대가 2행) / ADR-004 8장 → 8.1 결과·대가 + 8.2 위험 / ADR-005 "대가" 절 신설 (대가 3행) / ADR-006 = 이미 충족, 상태 칸만 / ADR-001~007 상태 줄 "메인 결정 기록: -" | `adr/ADR-003`:86·94, `adr/ADR-004`:174·176, `adr/ADR-005`:35, 각 ADR 4행 (ADR-007 4행) | `adr/README.md`:7 템플릿 |
| Q14-5 | 메인 결정 M5 → MD5 (구 M5 병기), 시험 ID M1~M18·출처 ID M1(MDN)·M7(ADR-006) 유지, R3 = "시험 M1~M18 × 메인 결정 MD5" | `adr/README`:4·7·14, `adr/ADR-004`:3·14·53·113·172·201, `bd`:4·8·112·208·229, `bda`:5·47 | round-3.md:74 (R3 혼동 지점) / grep 잔존 = 시험·출처 ID 만 |
| Q14-6 | ADR-007 머리 우선 규칙 1줄 (보완본 우선, 형 정의 = 본문 2.5 우선) | `A7`:5 | `_adoption.md` 2장 (기존 README 3행 같은 규칙) |
| Q14-2 (보완본 점수) | **미반영 (해당 없음)**: `bda` 머리에 "96" 표기 0건 → 변경 0, 머리에 사유 기록 | `bda`:6 | `grep -n 96 adopted/build-and-deploy-addendum.md` → 0건 (지적 대상 = `adopted/architecture-addendum.md`:6, 담당 외) |
| 공통 | 수정 10파일 머리 "검수 3회차 정정 (2026-12-08)" 줄 각 1개 | 각 파일 4~8행 | `grep -c` = 파일당 1 |

### 4.3 팀원 C (`work-breakdown`, `test-strategy`)

| 항목 | 정정 내용 | 파일:행 (수정 후) | 증거 |
|---|---|---|---|
| 머리 줄 | "검수 3회차 정정 (2026-12-08)" 줄 추가 | WBS:6, WBS-A:5, TS:6, TS-A:6 | - |
| 머리 점수 96 | 4파일 "96" 0건 → 변경 없음 | - | [확인: grep `96`] |
| Q11 1) 14작업일 | "≤ 14작업일 (IP-08 01-31 기준, 여유 1일)" [계산] = 02-01~02-22 평일 16 − 설 평일 2 | WBS:6·9·115, WBS-A:4·5·24 | [계산: `date` 명령 계수 = 14] |
| Q11 1) 22작업일 | 22작업일 = 01-19 이전 완료 → 01-20 착수 시나리오만 (평일 24 − 2) / 기준값 "22일" = 달력일 명기 | WBS:116·210·226(흐름도), WBS-A:23·25 | [계산: 01-20~02-22 = 22] |
| Q11 1) 흐름도 | D 노드 "22작업일 확보 = 01-20 착수 시나리오만", E 노드 "≤ 14작업일 여유 1일·지연 4일 이상 = 메인 MD2" | WBS:226~227 | - |
| Q11 1) 민감도 | 설 평일이 02-05·02-08 인 대안 가정도 14작업일 → 작업일 수 불변 | WBS:119, WBS-A:82 | [계산], 대안 가정 [미확인] |
| Q11 2) O-09 | 12주 확정 (W01~W12 = 01-04~03-28, G2 84일), W13 03-29 = 0 → 3.0 h 유지 | WBS:102, WBS-A:101~114·136 | [계산: 84일 ÷ 7 = 12] |
| Q11 2) 1월 표 | WBS-A 3.0 신설 W01~W04 (0.25~2.25 / 0.25 / 1.25 / 0.25), 1월 합 4.0 | WBS-A:101~114 | U-22 W03 배치 = [추정] |
| Q11 2) 합계·버퍼 | 1월 4.0 + 2월 17.32~22.32 + 3월 5.23 = 26.55~31.55 = 확정 합 일치 → 최대 38.60·버퍼 1.40 **불변** / 3월 합 5.48 → 5.23 (S2 12.53 → 12.28) | WBS-A:113·138 | [계산] / W13 0.25 유지 시 26.80 불일치 = 정정 근거 |
| Q11 3) 간트 | C-16 → 02-15 (트랙 A), C-09 → 트랙 A (02-12) → 일별 1트랙 1작업, 02-12 = 3작업 | WBS:144~145·159~166 | [계산: 작업일 목록] |
| Q11 3) 임계 경로 | 재계산 결과 71 h / 13작업일 (올림) / 9.4작업일 (연속) / 여유 1일 **불변** (이동 작업 = 임계 경로 밖) | WBS:168, WBS-A:52 | [계산] |
| Q11 3) 트랙 구성 | 1.1 병렬 트랙 = A (C-03·C-04·C-09·C-16) / C (C-06·07·08·10·11·15·20) | WBS-A:26 | - |
| Q11 4) C-20 위험 | R10 신설: 1작업일 지연 흡수, ≥ 2 = 현행 토큰 동결 + 메인 보고, 02-12 중간 자산 선수령 | WBS:219 | 흡수 [계산: 간트] / 대응 [추정] |
| Q11 5) 설 연휴 출처 | docs 내 공식 출처 0건 → "[미확인: 공식 출처 미열람, 2027-02-06~09 추정]", 구 "검색 요약" = 원문 미보존 명기 | WBS:117~118, WBS-A:24·82 | [확인: grep `설 연휴`·`설날`·`대체공휴일`·`월력요항`·`2027-02-0[5-9]`] |
| Q11 6) 후속 ADR h | D-08 신설: IIFE 결합·mode 분기 스키마·오류 코드 계약 각 1 h = 3 h [추정] → 문서 35 → 38, 합계 173 → 176, 안 A 181 → 184, 코드 h·임계 경로 영향 0 | WBS:7·28·53·91·106·109·111 | `lead-1/adr/README.md` 39~41행 [확인] |
| Q11 부수 | R7 Poki 거절 누계 55.80~60.80 → 56.00~61.00 (기준값 2.1 현행, 구값 = [구판]) | WBS:216 | `baseline-values.md` 52행 [확인] |
| Q4 1) | WBS 코드 h = 131 (안 B) / 139 (안 A) 정합 [확인], 이번 정정으로 변동 없음 | WBS:110~111, WBS-A:27~28 | - |
| ADR-004 반영 필요 | **없음** (코드 h 131 / 139 불변). 단 `_summary`·`_adoption-checklist` 의 에이전트 합계 173 인용 시 176 반영 필요 (부서장) | - | grep: ADR-004 내 173·131·139 = 0건 [확인] |
| Q9 ST2 | ST2 → ST1 하위 단언 ST1-b (ID 보존·계수 제외) | TS-A:139~140 | - |
| Q9 셸 부팅 | SH1 신설 (init → loadingStart → 팩 → 첫 화면 → loadingFinished 1회, 예외 0, 외부 요청 0), L5, C-13 | TS-A:147, TS:9 | - |
| Q9 재계수 | ST 7 → 6, SH +1 → 합계 **55 불변** | TS-A:6·154 | [계산: 1+6+9+5+3+5+4+5+4+6+1+1+3+2 = 55] |
| Q9 V-c 한계 | 실증 = 시제품 DOM 경로만, Canvas 렌더 경로 = C-14 첫 실행 [미확인] | TS:173, TS-A:33, WBS:74 | - |
| Q9 Edge 규칙 | C-14 "Edge 경로 없음 → skip + 기록 (실패 아님, V-a·V-b 판정)" + 흐름도 분기 | TS:176·189~191, TS-A:34, WBS:74 | `vc-capture.cjs` = 별도 담당 |
| Q9 타 파일 영향 | `architecture.md` 2.7 ST2 참조 0건 → 영향 없음 | TS-A:155 | [확인: grep] |
| Q14 5) 기호 | 메인 결정 M1~M7 → MD1~MD7 (WBS-A 4장 + 본문 MD2·MD4·MD5·MD6·MD7 참조), 시험 ID M1~M18 유지, 출처 열 "팀장 2 M1" = 원자료 번호 유지 | WBS-A:144~157, WBS:4·27·72·89·177·179·210, TS:5·138 | grep 잔여 결정용 `M[1-7]` 0건 [확인] |
| Q14 5) 4장 열 | 선택지·권고 열 추가 (원문 권고 = MD5 만, 나머지 [제안] 또는 "-") | WBS-A:147~155 | - |
| Q2 1 연동 | 시험 M1 = `portal.init()` 완료 → `loadingStart()` → `loadingFinished()` 순서 단언 | TS:143 | `architecture.md` 4.2 정정 = 별도 담당 |

### 4.4 팀원 D (`reference-implementations`, `reference-addendum`, 스파이크 주석)

| 항목 | 정정 내용 | 파일:행 (수정 후) | 증거 |
|---|---|---|---|
| 머리 줄 | "검수 3회차 정정 (2026-12-08)" 줄 추가 | `lead-1/reference-implementations.md`:5 / `adopted/reference-addendum.md`:7 | 파일 열람 [확인] |
| Q1-1 "없음" 칸 | 2.2 "없음" 18칸 → 출처 있는 4칸 = G1 [확인·2차 S20]·G5 [확인 S30]·G6 [확인·2차 S32]·G8 [확인 S16], 나머지 14칸 (일일 8·포털 SDK 6) = [미확인: 부재 근거 출처 미기록] | `reference-implementations.md`:62~76 | 원자료 `members/01_reference-implementations.md` 68~82행 (출처 기재 칸만 승계) [확인] |
| Q1-1 재계수 | 일일 14/0/1 → 5/1/9 (구 = "없음" 8·G1 2차를 [확인] 계수), 포털 SDK 15/0 → 7/2/6, 계수 규칙에 "없음" 규칙 추가 | `reference-implementations.md`:87~88, 90~91 | 2.2 칸 표기 직접 계수, 각 행 합 15 [확인: 계산] |
| Q1-2 구성 줄 | "분류 합 18 = 고유 15 + 중복 3 (G14 포털·일일, G5·G2 일일·앱)" 명기 | `reference-implementations.md`:30 | 원자료 `members/01_…` 30~33행 "합계 (중복 제외) 15" [확인] |
| Q1-3 A1 반영 | 2.3 로딩 행 = "14 (참고: 보완본 A1 = G7 운영 사이트 1건, 별도)", 로딩 주석에 A1 1,155 ms + 저장소판 G7 과 구성 다름 단서, U4 14 → 13건 | `reference-implementations.md`:85, 92, 142 / `reference-addendum.md`:11 (보강 대상 칸) | `lead-3/reference-implementations.md` 333행 B-1 (광고 포함·`canvas` 1개) [확인] |
| Q1-4 열람일 | A1~A7 행별 "열람일 (원 기록)" 열 추가, 전 행 2026-12-08 + 원 기록 파일:행 (추정 표기 불필요) | `reference-addendum.md`:9~17 | A1·A2 = `lead-3/…` 333·334행, A3·A4·A5 = `lead-3/…` 316·288·311행 + 281행 "전부 열람일 2026-12-08", A6·A7 = `lead-2/…` 231·242행 + 215행, A7 = `lead-3/…` 289행 [확인] |
| Q12-1 HEAD 명령 | 명령 = `curl -sI <URL>` 기록 위치 명기 | `reference-implementations.md`:154 (6장 보안 행) | `members/01_reference-implementations.md` 161행 [확인] |
| Q12-2 헤더 원문 | 응답 헤더 원문 = [미확인: 원문 미보존], 웹 재요청 안 함 | `reference-implementations.md`:154 | docs/60_engineering 전체 grep `content-length`·`curl -sI` → 원문 0건, 명령 1건 [확인] |
| Q12-3 A1·A2 보안 판정 | 브라우저 열람 계측 = 다운로드·설치·계정 0 [판단], 원시 기록(HAR 등) = [미확인: 원문 미보존] | `reference-addendum.md`:20 | `90_review/engineering/round-3.md` 3장 R5 처리 [확인] |
| Q12-4 Edge 옵션 | vc-capture Edge 인자 = `--headless=new --disable-gpu --no-first-run --user-data-dir --window-size --screenshot` → 백그라운드 통신 차단 옵션 없음 → [미확인: 백그라운드 통신 차단 미적용] 주석 기록 (인자 변경 0) | `lead-1/spike/vc-capture.cjs`:13 | 스크립트 원문 24~25행(수정 후) [확인] |
| Q9 skip 규칙 | Edge 경로 없음 → "skip: …" + `same_sha256=skip` 출력 후 종료 코드 0 | `lead-1/spike/vc-capture.cjs`:12, 14~18 | 스크래치 사본(경로만 `__none__.exe` 치환) 실행 → 종료 0, skip 2줄 출력 [확인: 실행 node v24.11.1] / `node --check` 통과 [확인] |
| Q12 주석 | "// 스파이크 전용 — 제품 코드 아님 (재사용 금지)" 1줄 추가 | `bundle-iife-sketch.cjs`:1, `parse-cost-sketch.cjs`:1, `snapshot-sketch.test.cjs`:1, `vc-capture.cjs`:1, `vc-harness.html`:2 (HTML 주석, doctype 뒤) | 파일 열람 [확인] |
| 제외 | `schema-check.cjs` = 팀원 A 소관 (주석 미추가), `canvas-sketch.cjs` = 부서장 소관, `render-sketch.js` = 제외 규칙 | - | 지시 |

- 팀원 표의 "미반영"·"부분" 행 = 3장 판단으로 해소 (시험 M1 단언 = 팀원 C `lead-1/test-strategy.md` 143행, 최악값 대응 = 3장 #3, E2 = 3장 #2, 보완본 96점 = 팀원 A 처리)

## 5. 미해결·이월 (정정 범위 밖 = 실측·외부 확인)

| # | 항목 | 사유 | 이월 |
|:---:|---|---|---|
| 1 | 실 Edge 360px 재캡처 sha256 재현 | `vc-capture.cjs` 백그라운드 통신 차단 옵션 없음 → 외부 연결 금지 규칙상 보류 | C-14, `_main-requests.md` MR-13 |
| 2 | 설 연휴 공식 출처 | 웹 열람 금지, docs 내 출처 0건 → [미확인: 2027-02-06~09 추정], 대안 가정도 14작업일 불변 | 메인 공지 시 |
| 3 | 첫 상호작용 실측 (360px 저사양 Android) | 실기기 없음 | C-15 (2027-02-16) |

## 6. 재실행 증거 (2026-12-08, node v24.11.1, 설치·다운로드 0)

| 스크립트 | 결과 | 출력 | 확인 |
|---|---|---|:---:|
| `lead-1/spike/canvas-sketch.cjs` | 바이트 값 전부 일치, drawBoard 12.1 ms | `out-canvas-sketch.txt` 21~30행 | [확인] |
| `lead-1/spike/parse-cost-sketch.cjs` | 1.32 ms (보존 1.43), 바이트 동일 | 콘솔 (보존본 유지) | [확인] |
| `lead-1/spike/schema-check.cjs` | 9 / 실패 0, 구 방식 114 | `out-schema-check.txt` (팀원 A 재생성) | [확인] |
| `bundle-iife-sketch.cjs`·`snapshot-sketch.test.cjs` | 출력 동일, 스냅샷 `063ddafaa9fd0514` | 스크래치 비교 (팀원 D) | [확인] |
| `python --version` | 3.12.10 | `build-and-deploy.md` 1장 | [확인] |
| `vc-capture.cjs` (실 Edge) | 미실행 | - | [미확인] |

## 7. 정정 검증 채점 (부서장, 20항목 × 0~5점, 기준 미달 = 3점 이하)

| # | 점검 | 점수 | 근거 1줄 |
|:---:|---|---:|---|
| V1 | Q1 요구 4건 반영 | 5 | 4.4 표, 재계수 행 합 15 [확인] |
| V2 | Q2 요구 5건 반영 | 5 | 본문 전이 1·24~27, 2.5·2.5.3 열람 [확인: 부서장 460~490행] |
| V3 | Q3 전이 20 원문 일치 | 5 | 원문 191·193행 대조 (팀원 A), 본문 482행 |
| V4 | Q4 h·수수료·CSP·#1·E2·출처 | 5 | ADR-004 56~69행 열람 [확인] |
| V5 | Q5 puzzlegen·머리·3a | 5 | ADR-002 37~46행, `_summary` 3a |
| V6 | Q6 절 구성·결정 칸 | 5 | 4.2 표 Q6 행 |
| V7 | Q7 의미 정정·SDK 행·최악값 | 5 | 보완본 355~362행 열람·검산 |
| V8 | Q8 10.5 ms 3곳 정정 | 5 | out 18행·spike-results 0장·`_adoption` 186행 |
| V9 | Q9 ST1-b·SH1·skip | 4 | 정의 [확인], 실 Edge 동작 [미확인] |
| V10 | Q10 5건 | 5 | `build-and-deploy.md`·ADR-004, Python 실행 |
| V11 | Q11 14작업일 전 파일 | 5 | grep "22작업일" = 시나리오 한정 문구만 [확인] |
| V12 | Q12 보안 기록 | 4 | 헤더 원문 [미확인: 미보존] 잔존 |
| V13 | Q13 K 근거 행·재계산 | 5 | 1장 전 행 `파일:행`, 총점 변동 0 [계산] |
| V14 | Q14 모순 6건 | 5 | 확인 1·3·4·5·9·12 = V8·V7·V11·V4·V10·보완본 98점 |
| V15 | 채택 머리 일치 (2안 98 기준안) | 5 | `_summary` 7행 = `_adoption` 3행 |
| V16 | MD 기호 분리 | 5 | 결정용 `M[1-7]` grep 잔여 = 정정 흔적만 |
| V17 | D10 단일 원본 인용 | 5 | 수수료 = 기준값 3·6장 |
| V18 | 기준값 v3 제약 위반 0 | 5 | `_main-requests.md` 4장 |
| V19 | 재실행 증거 보존 | 4 | canvas·schema 보존, parse-cost = 콘솔만 |
| V20 | 보안 (설치·다운로드·계정·웹 0) | 5 | 전원 node 내장·기존 Python·로컬 읽기만 |
| - | 합계 (100) | **97** | 기준 미달 0 → 재작업 지시 0, 4점 3건 = [미확인] 이월 (5장) |
