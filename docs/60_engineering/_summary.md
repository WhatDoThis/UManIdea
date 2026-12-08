# 설계 부서 요약 (덧칠 순서+ 웹 우선 기술 설계, 검수 3회차 정정 반영본)

> 검수 3회차 정정 (2026-12-08): 재검수 없음, 메인 지시 1회 정정 → 기록 `_correction-log.md`, 메인 요청 `_main-requests.md`

## 결론 (3줄 이내)

- 채택 = **기준안 팀장 2안 98 / 110** (3안 88, 1안 83, 격차 10, ±1점 민감도 안정) / 본문 골격 = 1안 파일 위치 (`lead-1/`, 결정 권한 없음) [확인: `_adoption.md` 3행·1장]
- 스택 = vanilla TS + Canvas 2D 의존성 0, 동결본 범위 = 메인 결정 **MD5** (권고 안 B: Poki + mock)
- 미해결 핵심 = MD5·승인 #4 (2027-01-04), 구현 창 ≤ 14작업일 (IP-08 01-31 기준, 여유 1일) ↔ 임계 경로 13작업일 (올림)

## 결정 사항

| # | 결정 | 근거 | 확인 수준 |
|:---:|---|---|---|
| 1 | 스택 = vanilla TS(지울 수 있는 형 문법) + Canvas 2D 판 + DOM UI, 의존성 0 | 코어+1년 팩+캠페인 gzip 29,372 B (ADR-001, 3회차 재실행 동일 `lead-1/spike/out-canvas-sketch.txt` 29행) | [확인: 재실행] |
| 2 | 판 = 빌드 시 Python 생성 → v2 팩 내장, 기기 생성 0 | 365판 31.5초·토 판당 294 ms (ADR-002) | [확인: 실행] |
| 3 | **InkGrid core-domain 미재사용** (코드·테스트 이식 0, 생성 위치 = ADR-002 참조) | main 1,028줄 (249 + 324 + 455)·test 741·`@Test` 48, 코드 재사용률 0.0% = 0 / 1,028 (ADR-003 3.1) / ※ 4.3% = 팀장 3 산식 (분모 = 덧칠 필요 로직 513줄) | [확인: 재실행 `lead-1/spike/out-inkgrid-wc.txt`] / 테스트 103건 = 32파일 (`out-inkgrid-test-count.txt`) |
| 3a | 생성 위치 = 빌드 시 Python (ADR-002), InkGrid puzzlegen = 미재사용·대조 자료만 | ADR-002 3.1 puzzlegen 판정 (37~46행, main 13파일 807줄) + 4장 #1 = 대조 (검수 3회차 근거 행 정정) | [확인: 열람·실행] |
| 4 | 포털 = `PortalAdapter` + 자기 출처 판별, 동결본 포함 어댑터 = MD5 (권고 B poki·mock / 안 A 4종), E2 가드 = `src/ports/portal/guard.ts` 1곳 | D12-8 성립 조건, C-12 모순 해소 (ADR-004 3장) | [제안] / 메인 결정 대기 |
| 5 | 공개 형 = `architecture.md` 2.5 단일 블록 (`ErrorCode` 13종·`ChainRules`·`HitTarget`·L2 `createGame`·`dispatch`·`Command`·`Frame` 포함), 추적표 2.7, CLI 표 2.5.3 | 엔진 fail 13건 grep | [확인: 실행] / L2·CLI 일부 [제안] |
| 6 | 판 묶음 스키마 = 최상위 `mode` 분기 (overpaint / chain), `tap` 필수 0~5, `answer_format?` | 시험 SC1~SC9 = 9 / 실패 0, 구 방식 오류 114건 재현 (3회차 재실행) | [확인: 실행] |
| 7 | 빌드 = node 내장 7단계 + 기존 Python 3.12.10, 모듈 IIFE 결합 (X6·X7), 예외 = **B5 만** (포털 SDK 허용 목록 안 B 1출처 / 안 A 3출처·어댑터 파일·셸 CSP meta·처리방침 URL 1건, V10 = 예외 없음) | 결합 스케치 PASS, `python --version` | [확인: 실행] |
| 8 | 테스트 = `node:test` 5계층 + 시험 ID 55건 (ST1~ST6·SH1·CL1 포함, ST2 → ST1-b), 360px = Edge 헤드리스 + iframe (경로 없음 → skip + 기록) | `test-strategy-addendum.md` 6장 | 정의 [확인] / 실행 0 |
| 9 | 코드 h 131 (안 B) / 139 (안 A), 에이전트 합계 176 h (안 A 184, 후속 ADR 3 h 포함), 임계 경로 71 h = 13작업일 (올림) / 9.4작업일 (연속 h) ≤ 구현 창 **14작업일** (IP-08 01-31 기준, 여유 1일) | `work-breakdown-addendum.md` 1장, `lead-1/work-breakdown.md` 9·116행 | h [추정] / 작업일 [계산] |
| 10 | 성능 예산 = 초기 ≤ 100 KB gzip, 첫 상호작용 ≤ 5초: 일반 약 2.24초 = 전송분 0.94초 [계산] + 실행분 1.30초 [미확인: 가정, 파싱·컴파일 0.30 포함] / 최악 5.24초 (SDK init 상한 3초) → 대응안 4.69초 부서장 채택 | 보완본 7.2 = 본문 6.3, `out-parse-cost-sketch.txt` | 크기 [확인] / 시간 [계산]+[미확인] |
| 11 | D13 = 빌드 < 10 MB·자체 네트워크 API 0 → B7·B8, 백엔드 0 | `baseline-values.md` 6장 | [확인: 열람] |
| 12 | 앱 = 보류, 재개 시 TWA 1순위 (Play 1회 25 USD), iOS = 4.2 조건 + Apple 연 99 USD > 80.15 USD | ADR-007 | [확인: 공식 문서 열람 2026-12-08] |
| 13 | G2 호스팅 없음, Poki 업로드 = Poki Inspector (승인 #4 범위), 승인 #4 미취득 → 전 포털 제출 불가 (mock 빌드만) | developers.poki.com/guide/sdk-html5, ADR-004 8.2 #1 | [확인: 열람] |
| 14 | 처리방침 표시 = 링크 숨김 대신 문구 표시 (본문 8.2 = ADR-004 통일) | 법률 조건 ② 정합 = 3팀 확인 대기 | [미확인] |

## 산출물 (최종)

| 파일 | 내용 |
|---|---|
| `docs/60_engineering/_adoption-checklist.md` | 채택 기준 15항목 + 보강 규칙 6개 + 재작업 검증 R1~R20·S1~S14 |
| `docs/60_engineering/_adoption.md` | 재채점표(원문 위치)·민감도·재판정·결정별 출처·병합 17건 귀속·재작업 채점 |
| `docs/60_engineering/_correction-log.md` | 검수 3회차 정정 기록 (항목 → 정정 → 파일:행 → 증거) |
| `docs/60_engineering/_main-requests.md` | 메인 결정 대기 전수 (MD1~MD7·승인 #4·기타) |
| `docs/60_engineering/lead-1/architecture.md` | 공개 형 전부·추적표·CLI 표·mode 분기 스키마·통합 상태도 (전이 1~27)·포털 매핑·앱 경로 |
| `docs/60_engineering/lead-1/adr/README.md` + `ADR-001`~`006` | ADR-003 수치 정정·puzzlegen 판정, ADR-004 안 A·B·가드·판별·mock·CSP script-src |
| `docs/60_engineering/lead-1/test-strategy.md` | 5계층, 157 판정 |
| `docs/60_engineering/lead-1/build-and-deploy.md` | 7단계·IIFE 결합·허용 목록·동결본 MD5·R12 파일별 해시 |
| `docs/60_engineering/lead-1/work-breakdown.md` | C-01~C-20, 131 h, 작업일 간트 (02-12 과부하 해소), D6 표 |
| `docs/60_engineering/lead-1/spike-results.md` + `spike/` | 크기·속도·스키마·결합·fail·wc 원문 + 재현 기록 표 (0장) |
| `docs/60_engineering/adopted/architecture-addendum.md` | 스키마 전문·오류 13행·법률·CSP·렌더 계약·첫 상호작용 산식 |
| `docs/60_engineering/adopted/test-strategy-addendum.md` | 캡처·스냅샷·벡터·시험 ID 55건 |
| `docs/60_engineering/adopted/build-and-deploy-addendum.md` | 호스팅 없음·B7~B9·동결본 쟁점 5건 |
| `docs/60_engineering/adopted/work-breakdown-addendum.md` | 임계 경로·절감 h·1~3월 주별 소유자 h·MD1~MD7 |
| `docs/60_engineering/adopted/adr/ADR-007-web-app-single-codebase.md` | 앱 경로 대안·위험·출처 |
| `docs/60_engineering/adopted/reference-addendum.md` | 탈락안 근거 7건 (행별 열람일) |

- 적용 규칙: 통합 본문 + 보완본 함께, 충돌 시 보완본 우선, **예외 = 형 정의는 본문 2.5 우선** (본문 ADR-001~007·spike-results 포함 머리 안내)
- 탈락 원자료 `lead-2/`·`lead-3/` = 보존 (수정 0) / `lead-1/_summary.md`·`_scorecard.md` = 팀장 1 구판 (참고만)

## 미해결·위험

| # | 항목 | 영향 | 처리 |
|:---:|---|---|---|
| 1 | MD5 동결본 범위 (안 A / 안 B 권고) | D12-8·계정 생성 | 메인 2027-01-04 |
| 2 | 승인 #4 (원격 SDK·Inspector 업로드) 미취득 | **전 포털 제출 불가** (mock 빌드만) | 메인 → 사용자 2027-01-04 |
| 3 | IP-08 2027-01-31 시 ≤ 14작업일, 지연 ≥ 4작업일 (올림 기준, 착수 ≥ 2027-02-05) | 동결 02-23 | MD2·MD4 (2027-01-31) |
| 4 | 소유자 h 최대 38.60 (버퍼 1.40), W07 6.75~9.75 h | 40 h·주 상한 | MD3 |
| 5 | 법률 ① ↔ Poki init, CSP `script-src`·광고 도메인 차단 | 등급·광고·init | 3팀 2027-01-04, Inspector 위반 0 검사 |
| 6 | 처리방침 문구 표시 ↔ 법률 조건 ② | 출시 문구 | 3팀 2027-01-04 |
| 7 | 부모 출처 판별 (ancestorOrigins Baseline 2026) | 안 A 시 판별 실패 | Inspector 검증 2027-02-15 [제안] |
| 8 | GD Inspector 계정·판별 실패 | 안 A 시 제출 | 6부서 D-06 2027-01-04, 판별 실패 시 C-10 +2 h·O-08 재검증 2027-02-17 |
| 9 | 연쇄 번짐 규칙 명세 없음 | `ChainRules` | 1팀 + 8팀 [미확인: 수락 전] 2027-01-04 [제안] |
| 10 | 첫 상호작용 최악 5.24초 > 5초 | 예산 | 대응안 4.69초 채택, C-15 실측 2027-02-16 |
| 11 | 360px 저사양 Android 실측 0 | 예산 검증 | C-15 |
| 12 | 수수료 기준값 내부 2값 (3장 540,000~1,080,000 ↔ 6장 396,000~594,000 VAT 포함) | 결론 불변 (상한 초과) | 메인 확인 |
| 13 | `inkgrid-analysis.md` 3.1 ↔ 미재사용 | 기초 문서 | 메인 판정 갱신 |
| 14 | 실 Edge 재캡처 미재현 (백그라운드 통신 차단 옵션 없음) | V-c 해시 | C-14 [미확인] |

## 다음 팀에 넘기는 입력

| 대상 | 입력 |
|---|---|
| 검수팀 | 재검수 없음 (메인 지시), 표본 확인용 `_correction-log.md` |
| 메인 | `_main-requests.md` (MD1~MD7, 승인 #4, 기타) |
| 8팀 (E0-0 + IP-08 후) | 본문 2~4장 + 보완본 3~6장, 시험 ID 55건, WBS C-01~C-20 (D6 표), 스파이크 코드 재사용 금지, 연쇄 번짐 명세 (2027-01-04 [제안]) |
| 1팀 | 연쇄 번짐 규칙 명세 공동 (8팀과), aha_rule 1종 ('순서'/'마지막 확정') 확인 |
| 3팀 | 법률 ①·② (처리방침 문구 표시)·CSP·비네트워크 해석, 필증 표시 위치, 안 B 재신청·내용수정 신고 질의 (U-22) |
| 4·5부서 | 칸 ≥ 44px, i18n 키 (`err.*` 16종·`chain.goal.*`), 광고 시간 초과 8초 [잠정], SDK init 상한 3초 (L01) 유지 / 실측 > 5초 시 2.7초 협의 |

## 검수 3회차 정정 (2026-12-08, `docs/90_review/engineering/round-3.md` 6·7장, 상세 `_correction-log.md`)

| 항목 | 정정 | 파일 |
|:---:|---|---|
| Q2 | 전이 1 = init → loadingStart 순서, 전이 24~27, L2·셸·CLI 시그니처, ClockPort·`src/shell/index.html`, Command·Frame 본문 이관 | `lead-1/architecture.md`, `adopted/architecture-addendum.md` |
| Q3 | 전이 20 = triesLeft 0 → 다시 하기 (시도 3회 복구), 자동 재시작 = 전이 25, ChainAction 3분리, 대응표 2행, `answer_format?`, [제안] 2건, SC1~SC9 | 같음, `lead-1/spike/schema-check.cjs` |
| Q4 | ADR-004 h 131/139, 수수료 [미확인: U-22], CSP script-src, 승인 #4 미취득 = 전 포털 제출 불가, E2 1곳, 칸별 출처 | `lead-1/adr/ADR-004`, `build-and-deploy.md` |
| Q7 | 0.94초 = 전송분 [계산] / 1.30초 = 실행분 [미확인], SDK init 행 → 최악 5.24초 → 대응 4.69초, 배수 = gzip 비율 3.40, B1 경보 3단 | `adopted/architecture-addendum.md` 7장, 본문 6장 |
| Q8 | drawBoard 10.9 → 10.5 ms, 12.5 ms = [미확인], 3회차 재실행 12.1 ms | `lead-1/spike/out-canvas-sketch.txt`, `spike-results.md`, `_adoption.md` 7장 |
| Q10 | B5 처리방침 URL, 문구 표시 확정, R12 파일별 해시, 머리 1/3출처, Python 3.12.10, ExperimentalWarning 규칙 | `lead-1/build-and-deploy.md`, `lead-1/adr/ADR-004` |
| Q11 | 22 → 14작업일, O-09 12주 + 1월 표, 02-12 과부하 해소 (임계 경로 불변), C-20 위험, 설 연휴 [미확인], 후속 ADR 3 h | `lead-1/work-breakdown.md`, `adopted/work-breakdown-addendum.md` |
| Q13 | K1·K3 근거 행 교정, K2·K13 행 기입 (총점 변동 0), K12 14작업일, 기준안 정의·골격 사유, G16·G17 + 증감표, 6.1 복원 분리, K14 검수팀 확인 대상 | `_adoption.md`, `_adoption-checklist.md` |
| Q14 | 정정 기록 행 (아래), 보완본 98점, 결론 줄 분할·미해결 재번호, spike-results 0장 표, MD1~MD7, ADR-007 우선 규칙, `lead-1/_summary.md` 구판 표기 | 각 파일 |
| Q1·Q5·Q6·Q9·Q12 (수정 목록) | "없음" 칸 출처·재계수·A1·열람일 / puzzlegen 판정·ADR-003 머리 / ADR 절 구성·결정 기록 칸 / ST1-b·SH1·skip 규칙·V-c 한계 / 보안 판정·주석·HEAD 기록 | `_correction-log.md` |

## 검수 1회차 반영 (2026-12-08, `docs/90_review/engineering/round-1.md` 6·7장)

| 항목 | 요구 | 변경 내용 | 파일 |
|:---:|---|---|---|
| Q2 | 형 6종·Chain 시그니처·추적표·상태도·hitTest | 2.5 블록에 `ViewModel`·`UiCommand`·`UiState`·`Layout`·`Pack`·`PackBoard`·`SaveData`·`ErrorCode`(13종)·`ChainRules`·`ChainAction` 정의, `HitTarget` 단일화 / 2.7 추적표 13행 + 시험 ID 53건 정의 / 상태도 전이 3종 추가·보완본 4.2 통합 | `lead-1/architecture.md` 2.5·2.7·4.1, `adopted/test-strategy-addendum.md` 6장 |
| Q3 | 오류 코드표 13행·스키마 분기·tap·aha·명세 담당 | grep 13건 전수 표 (행·원문·코드·매개변수), 최상위 `mode` 분기 스키마 전문 + 실행 검증 9/9 (구 방식 114 오류 재현), `tap` 필수 0~5, aha = 생성 Python·대조 TS, 8팀 기한 2027-01-04 [제안] | `adopted/architecture-addendum.md` 5·6장, `lead-1/spike/schema-check.cjs`·`overpaint-pack-v2.schema.json`·`out-*.txt` |
| Q4 | C-12 모순·mock·이벤트 규칙·판별·미승인·매핑·위험 | 안 A·B 비교 상신 (권고 B, MD5), mock `delayMs`·`skipped`, E1~E4·가드 G1~G3, `openExternalLink`, 자기 출처 판별 + 2027-02-15 Inspector 검증 (C-10·O-08), 미승인 = Poki 제출 불가, `onPause`·`lang`·`storage` 행, 법률 ①·CSP 위험 행, G2 h 127/135 정합 | `lead-1/adr/ADR-004-…md`, `lead-1/architecture.md` 4.3·4.4 |
| Q5 | 455·1,028·741 + 원문 + 산식 + 수치 전파 | ADR-003 3장 정정 + 명령·파일별 출력 원문, 재사용률 산식 표 (0.0% = 0/1,028, 4.3% = 팀장 3 분모 513), 1,084 → 1,028 전파 (README·`lead-1/_summary.md`·`_scorecard.md` D3 5 → 3·이 파일) | `lead-1/adr/ADR-003-…md`, `lead-1/spike/out-inkgrid-wc.txt`, `lead-1/_scorecard.md`, `lead-1/_summary.md` |
| Q10 | B5 예외·결합 방식·결론줄·업로드 출처·비용·동결본 범위 | 3.1 허용 목록 3출처·어댑터 파일 한정, IIFE 결합 채택 + X6·X7 + 실행 스케치 PASS, 결론·흐름도 B1~B9·호스팅 없음, Inspector 출처 [확인]·승인 #4 범위, 대역폭 판정 제외·Apple 99·Play 25 USD [확인], 4장 = MD5 | `lead-1/build-and-deploy.md` 2.1·3.1·4·5장, `lead-1/spike/bundle-iife-sketch.cjs`, `adopted/build-and-deploy-addendum.md`, `adopted/adr/ADR-007` |
| Q11 | C-12·C-18 h·임계 경로·절감 h·작업일 간트·주별 h·O-01/02·D12-11 | 109 → 127 h (병합 +10·C-18 +8), 임계 경로 71 h 표, 축소 7개 절감 h 표, 작업일 간트 (설 02-08·09 [추정]), 2월 W05~W08 소유자 h (병목 W07), O-01·O-02 = G1 수행·G2 계상, ⑤⑦ → MD6·MD7, 5.0~7.5주 차이 사유 | `lead-1/work-breakdown.md`, `adopted/work-breakdown-addendum.md` |
| Q13 | K 원문 위치 재채점·민감도·재판정·K1 7·귀속 규칙 | K1·K2·K9·K11·K12·K15 재채점 (원문 행) → 1안 83·2안 96·3안 88 **순위 역전 → 재판정 (2안 기준)**, ±1 민감도표 (재채점 기준 안정 / 1회차 기준 ★ 11개 역전점), K1 = 7건, 혼합 = 주 출처 1건 규칙 (2안 10·3안 5) | `_adoption.md` 1~5장, `_adoption-checklist.md` 5·6장 |
| Q1·Q6·Q8·Q9·Q12·Q14 (후속) | 통과 항목 수정 | 보완본 7건·A5 [미확인]·U1 해소, ADR-005 출처 절·ADR-007 위험·출처 절, spike-results 재현·사용처, 0.5% [미확인]+결정 시점·M1~M18, 승인 #4 범위 명기, ADR-001~006·spike-results 머리 안내 | 각 파일 머리 "검수 1회차" 줄 |

- 미반영 (후속): Q1 G13 로딩 칸·검색 요약 비율 재계산·PixiJS 압축 기준, Q7 42,737 B 이외 측정 기기 담당, Q8 Edge 하네스 HTML 보존 (C-14 로 이관)

## 검수 2회차 반영 (2026-12-08, `docs/90_review/engineering/round-2.md`)

| 항목 | 요구 | 변경 내용 | 파일 |
|:---:|---|---|---|
| Q1 | 검색 요약 등급·G13·압축 기준·I1·PixiJS 1개 | S18·S41~S44 = 검색 요약 등급 → 1차 33 / 2차 6 / 검색 요약 5 (1차 75.0%, 구 80%), G13 로딩 = [미확인] (CtP = 전환율 주석), 압축 기준 열, I1 = gzip 끼리, PixiJS = gzip 282,430 B 1개 | `lead-1/reference-implementations.md`, `lead-1/adr/ADR-001` |
| Q2 | hitTest·selectVM·전이·ClockPort·SavePort·C-13 | 보완본 `hitTest(...): HitTarget`, `selectVM(Board\|ChainBoard, PlayState\|ChainState, UiState)`, 전이 18~23 (판표시·일시정지 → 메뉴), 2.1 13행 `ClockPort`, `createSavePort(store: KeyValueStore)`, C-13 선행 + C-18·mock 단독 통합 | `lead-1/architecture.md` 2.1·2.5·4.1·4.2, `adopted/architecture-addendum.md` 3·4장, `lead-1/work-breakdown.md` C-13 |
| Q3 | 원문 → TS 대응표·대조·aha_rule·5.5 담당·chain 오류 대조 | 2.5.1 대응표 (aha_rule = '순서'/'마지막 확정' 1종, 보완본 6장 #4 폐기), ADR-002 4장 #1 = 대조, 5.5 담당 = 1팀 + 8팀 [미확인], 2.5.2 chain 오류 3종 ↔ 원문 행 | `lead-1/architecture.md` 2.5.1·2.5.2·10장, `adopted/architecture-addendum.md` 5.5·6장, `lead-1/adr/ADR-002` |
| Q4 | GD 신호·CSP 예외·위험 행·원문·판별 실패 | GD 행 = 플레이 신호 없음·광고 신호 = onPause, CSP meta = B5 예외 + 계수식 (N + 2N), 8장 #9 5순위 범위·#10 Poki 사전 광고 ↔ E4·#11 판별 실패 C-10 +2 h·O-08 재검증 02-17·#12 GD 업로드, `openExternalLink` 원문 인용, Inspector 계정 [미확인] (6부서 D-06, 2027-01-04) | `lead-1/adr/ADR-004`, `lead-1/build-and-deploy.md` 3.1·6장 |
| Q5 (후속) | ADR-003 머리·결정 문구 | ADR-003 머리 "정정 있음", 범위 = core-domain, 결정 #3 = "InkGrid core-domain 미재사용" + ADR-002 참조 행 3a, 103건 = 32파일 보존 | `lead-1/adr/ADR-003`, 이 파일 결정 #3 |
| Q6 (후속) | README 후속·ADR-006 대가 | README 후속 후보 3행 (IIFE 결합·mode 분기 스키마·오류 코드 계약), ADR-006 "4. 대가 · 위험" 절 | `lead-1/adr/README.md`, `lead-1/adr/ADR-006` |
| Q7 | 6.3 산식·가정치·C-15·B1·0.7 KB | 6.3 = 7.2 산식 표 (첫 상호작용 약 2.2초, 파싱·컴파일 0.94초 / 1.3초 가정, 실행 1.43 ms 근거), C-15 측정 조건 표 (기기·담당·회선·기한 2027-02-16), B1 조기 측정 (C-01), view 0.7 KB = 670 B 출처 | `lead-1/architecture.md` 6.1~6.3, `adopted/architecture-addendum.md` 7장, `lead-1/spike/out-parse-cost-sketch.txt`·`out-lead2-render-contract.txt` |
| Q8 | 출력 보존·경로·명령·__dirname | 하네스 `vc-harness.html`·`vc-capture.cjs` (sha256 2회 동일 `2db5011243804ce8`), 스냅샷 `snapshot-sketch.test.cjs`, lead-2 재실행 → `lead-1/spike/out-*.txt` (C-14 이관 철회), 1회차 1e9b00ce·스냅샷 = [미확인: 미보존], `_adoption.md` 7장 전 행 경로·명령, `schema-check.cjs` ROOT = `__dirname` 기준 | `lead-1/spike/`, `adopted/test-strategy-addendum.md` 1·2장, `_adoption.md` 7장 |
| Q9 | ST7·CL1·M1~M18·X1~X7·어댑터 문구·쿼터·잔여 줄·V-a | ST1~ST7·CL1 정의, 합계 55건, M1~M18·X1~X7, "M5 결정 포함 어댑터 + mock", 쿼터 4단계, 잔여 줄 삭제, C-14 V-a 1.5 h | `adopted/test-strategy-addendum.md`, `lead-1/test-strategy.md`, `adopted/architecture-addendum.md` 8장, `lead-1/architecture.md` 2.7 |
| Q10 | B5 단독 예외·GD 원문·R3·R13·U4·도메인 출처·후퇴 h | V10 예외 = 없음, 예외 = B5 만 (머리·3.1·R16·이 파일 결정 #7), GD 외부 호스팅 원문 구절, R3 = M1~M18, R13, U4 해소 시점, ADR-007 도메인 = `20_business/01_market-and-benchmarks.md` 294행, stripTypeScriptTypes 후퇴 = C-01 +3 h | `lead-1/build-and-deploy.md`, `adopted/build-and-deploy-addendum.md`, `adopted/adr/ADR-007` |
| Q11 | 의존·C-05·간트·올림·자산·W08·3월 | C-18 → C-13, C-05 = 18 h, 간트 트랙 C 2일 분리, 2.2 올림 열·문턱 ≥ 4작업일, C-20 (02-15~17 자산 반영 4 h), W08 = 7.05 × 4/10 = 2.82 (작업일 배분), 흐름도 22·14작업일, 3월 주별 h (W09 3.07·W10 1.66·W11~13 0.25) | `lead-1/work-breakdown.md`, `adopted/work-breakdown-addendum.md` |
| Q12 (후속) | D6 표·C-01 선행·스파이크 금지·보안 기록 | D6 표 C-01~C-20, C-01 선행 E0-0·IP-08, 스파이크 코드 재사용 금지 줄, 보안 기록 = 부서장 열람 전수 목록 + 1회차 미보존 범위 명시 | `lead-1/work-breakdown.md`, `lead-1/spike-results.md`, `_adoption.md` 7장 |
| Q13 | 원문 위치·K14·판정 경로·민감도·귀속·해시·K12 | "1회차와 같음" 전 행 → `파일:행`, 2안 K14 3 → 4 (ADR-L2-01 3행, 총점 96 → 98), 규칙 4 비발동·규칙 5 병합·스택 출처 재기록, 민감도 98 기준 재작성 + 구 표 격차 8 → 6 정정, G0 "기준안 = 2안 / 본문 골격 = 1안", 원 제출본 해시 `out-submission-hashes.txt` (1안 = 미보존 → members 해시), K12 기준 = 작업일, 2회차 검증 채점 68 / 70 | `_adoption.md` 1·2·3·5·6·7·10장, `_adoption-checklist.md` 2·6·7장 |
| Q14 | 머리 1종·2.5 예외·정정 행·작업일 기준 | 각 파일 머리·제목 = "통합 본문/보완본 (기준안 = 2안 재판정)", 우선 규칙 예외 = 형 정의는 본문 2.5 우선, 아래 정정 기록 5행, "9.4작업일" 옆 "연속 h 기준" 병기 | `lead-1/` 전 파일 머리, `adopted/` 전 파일 머리, 이 파일 |

### 정정 기록 (1회차 반영 표 대비 + 검수 3회차 추가)

| 항목 | 1회차 기재 | 정정 |
|:---:|---|---|
| Q2 | 보완본 `hit` 반환형·`selectVM(PlayState)` 유지 | 보완본도 `HitTarget`·`PlayState\|ChainState` 로 통일, KeyValueStore 정의 = 본문 2.5 단일 |
| Q3 | aha = 생성 Python·대조 TS, 8팀 단독 | aha_rule 1종 ('순서'/'마지막 확정'), ADR-002 = 대조, 담당 1팀 + 8팀 [미확인] |
| Q7 | 첫 상호작용 시간 = [미확인] 만 | 산식 약 2.2초 + 가정치 실행 출력, 측정 = C-15 (기한 2027-02-16) |
| Q9 | 시험 ID 53건·쿼터 3단계 | 55건 (ST7·CL1 추가)·쿼터 4단계 |
| Q10 | B5·V10 허용 목록 예외 | 예외 = B5 만, V10 = 예외 없음 |
| Q4 (3회차) | ADR-004 G2 h 127 / 135, 수수료 ≤ 90,000원 [확인] | 131 (안 B) / 139 (안 A), 수수료 [미확인: U-22] |
| Q7 (3회차) | #10 "파싱·컴파일 가정 0.94초" | 0.94초 = 전송분 [계산], 실행분 1.30초 [미확인], 최악 5.24초 |
| Q8 (3회차) | 2회차 재실행 drawBoard 10.9 ms | 10.5 ms (원문 14행) |
| Q11 (3회차) | #9 "≤ 구현 창 22작업일" | ≤ 14작업일 (22 = IP-08 01-19 이전 시나리오만) |
| Q13 (3회차) | K1 근거 "`lead-1/reference-implementations.md` 176~192행" | 원자료 `members/01_…` 219~235행 S23·S24·S25·S29·S37·S38·S39 |

- 1회차 "미반영 (후속)" 3건 (Q1 G13·비율·압축 기준, Q7 측정 담당, Q8 하네스 보존) = 위 Q1·Q7·Q8 행으로 해소
