# 덧칠 순서+ 테스트 전략 보완본 (기준안 = 2안 재판정)

> 구분: **보완본 (기준안 = 2안 재판정)** / 통합 본문 = `lead-1/test-strategy.md`, 충돌 시 이 문서 우선 ※ 예외: 형·시그니처 = `lead-1/architecture.md` 2.5 우선
> 결론: 통합 본문 5계층·157 판정(재사용 17·이식 49·재작성 14·폐기 77) 유지, 화면 검사 V-c 를 **Edge 헤드리스 + 360px iframe 하네스**로 확정 ([확인: 2회차 재실행·산출물 보존 `lead-1/spike/out-vc-capture.txt`])
> 검수 2회차 (2026-12-08): 1·2장 산출물 보존 (하네스 HTML·스크립트·출력), 5장 잔여 줄 삭제, 6장 ST7·CL1 추가 → 55건, ST1 = 전이 1~23, C-14 V-a 기준 갱신 h 명시
> 검수 3회차 정정 (2026-12-08) (Q9): 1장 V-c 한계 = Canvas 경로 C-14 첫 실행 + Edge 경로 없음 → skip + 기록 규칙, 6.3 ST2 → ST1 하위 단언 (ST1-b), 셸 부팅 SH1 신설 → 합계 **55 불변** [계산] (ST 7 → 6, SH +1)
> 병합 출처: 팀장 3 (캡처 하네스·JSON 벡터·Python 테스트), 팀장 2 (내장 스냅샷·SDK 단언·빌드 검사)
> 작성: 설계 부서장, 2026-12-08 / 착수 = E0-0 통과 + IP-08 완료 후
> 검수 1회차 (2026-12-08): 6장 신설 = 모듈별 시험 ID 정의 (입력·i18n·오디오·팩 로더·chain·오류 13종·상태 기계·mock M16~M18) → `lead-1/architecture.md` 2.7 추적표의 시험 ID 원본, 0.5% 기준 결정 시점 명기

## 목차

1. V-c 360px 캡처 확정
2. V-a 기록 비교 = 내장 스냅샷
3. Python ↔ JS 교차 벡터
4. 추가 단언 (SDK·저장·빌드)
5. 팀장 간 157 판정 차이 기록
6. 모듈별 시험 ID 정의 (검수 1회차)

## 1. V-c 360px 캡처 확정 (출처: 팀장 3 2.4·8.1)

| 단계 | 내용 |
|:---:|---|
| 1 | 하네스 HTML: `<iframe style="width:360px;height:800px" src="<dist/index.html>">` (보존본 = `lead-1/spike/vc-harness.html`, 현 대상 = 시제품 `overpaint-order.html`) |
| 2 | 기존 설치 Edge: `msedge --headless=new --disable-gpu --no-first-run --user-data-dir=<스크래치> --window-size=600,800 --screenshot=<png> <하네스>` (재현 스크립트 = `lead-1/spike/vc-capture.cjs`, PNG 기록 대기 포함) |
| 3 | 1차 비교 = PNG sha256 (같은 기기 기준 캡처) |
| 4 | 2차 비교 (해시 불일치) = node `zlib` PNG 해독 → 화소 차이 ≤ 0.5% [미확인: 근거 없음, 결정 시점 = C-14 첫 기준 캡처 10회 반복 차이 분포 측정 후 확정] → 초과 = 사람 확인 |

- 직접 360 창 캡처 = 오른쪽 잘림 (헤드리스 창 최소 폭 [미확인]) → iframe 방식 고정 [확인: 팀장 3 실행]
- 1회차 기록 "sha256 앞 16자 `1e9b00ce3dd76662` 2회 동일" = 하네스·출력 미보존 → **[미확인: 미보존]** 강등 (검수 2회차 Q8)
- 2회차 재실행 (2026-12-08, 보존): `node docs/60_engineering/lead-1/spike/vc-capture.cjs <스크래치>` → PNG 600×800, 25,714 B, sha256 `2db5011243804ce8…` **2회 동일**, 판·버튼 잘림 없음 [확인: 실행·이미지 열람, 원문 `lead-1/spike/out-vc-capture.txt`]
- 경로·대기 주의: `--screenshot`·`--user-data-dir` = Windows 경로 형식 / `msedge.exe` 런처가 먼저 종료되고 PNG 는 약 1.6초 뒤 기록 → 대기 없이 확인하면 "산출 0" [확인: 2회차 실행] (채택안 m5 실패 원인 후보 2개)
- 한계 (검수 3회차 Q9): 실증 범위 = 시제품 **DOM 경로** (`overpaint-order.html`) 1화면만 → **Canvas 렌더 경로 V-c = C-14 첫 실행** (그 전 = [미확인])
- Edge 부재 규칙 (C-14, 검수 3회차 Q9): `msedge` 실행 경로 없음 → V-c **skip + 기록** (사유·기기·시각·탐색 경로, 실패 아님) → 판정 = V-a·V-b, 동결 전 Edge 있는 기기 1회 [제안] (`spike/vc-capture.cjs` 반영 = 별도 담당)
- 한계: 로드 직후 1장 → 클리어 화면 = V-a 기록 비교 + 하네스 URL 인자로 상태 지정 (`?board=…&state=…`, 동결본 제외 = 빌드 B6 debug 경로 0 규칙과 충돌 없게 테스트 빌드 한정)

## 2. V-a 기록 비교 = 내장 스냅샷 (출처: 팀장 2 5.1)

- 대상: `render(vm, vp)`·`seqClear(…)` 명령 배열 (`adopted/architecture-addendum.md` 3장)
- 도구: `t.assert.snapshot` (node 24 내장) → 갱신 `node --test --test-update-snapshots <파일>`
- 1회차 기록 "pass 1 / fail 0" = 시험 파일·출력 미보존 → [미확인: 미보존] 강등
- 2회차 재실행 (보존): `lead-1/spike/snapshot-sketch.test.cjs` → `--test-update-snapshots` 1회 pass 1 → 재실행 pass 1 / fail 0 → 스냅샷 1글자 변조 시 fail 1 → 복원 후 pass 1 [확인: 실행 node v24.11.1, 원문 `lead-1/spike/out-snapshot-sketch.txt`, 스냅샷 `snapshot-sketch.test.cjs.snapshot` sha256 앞 16자 `063ddafaa9fd0514`]
- 갱신 diff = 사람 검토 후 반영 (채택안 V-a 흐름도 "의도한 변경" 분기 그대로)
- 채택안 Canvas 기록 대역(Proxy ctx) = 실행기 `exec` 검사용으로 유지

## 3. Python ↔ JS 교차 벡터 (출처: 팀장 3 6·7장)

| 항목 | 내용 |
|---|---|
| 목적 | Python 생성기(빌드) ↔ TS 엔진(실행) 이중 구현 불일치 검출 |
| 형식 | `vectors/overpaint/v1/*.json` = `{suite, source, cases:[{id, fn, in, out}]}` |
| 생성 | 현 JS 엔진에서 추출 스크립트로만 (손 수정 금지), 재생성 sha256 비교 |
| 대상 | 엔진 단위 55건 (rules 29 + solver 21 + clear 3 + retest 2) |
| 예 | `paint(4, [G30,R11,B22]) = ".R..RRB.GBBBGGB."`, `ahaOf` = `{G, [[2,0],[3,0],[3,1]], 마지막 확정}` [확인: 팀장 3 실행] |
| 관계 | 채택안 P11·P13 (aha 일치) 의 입력 고정본 |

- Kotlin `commonTest` 열 = 폐기 (ADR-003 미재사용)
- Python 테스트 현행 실행 [확인: 팀장 3 실행 2026-12-08]: `gen_test.py` 11건 OK (skipped 1), `sim_test.py` 35건 OK → 빌드 2단계(생성 시) 포함

## 4. 추가 단언 (출처: 팀장 2 6장)

| # | 단언 | 계층 | 채택안 대응 |
|:---:|---|:---:|---|
| M13 | `gameplayStart` 직전 상태 = 판표시 + 판 조작 입력 | L5 | M2 구체화 (검수 R3 기재 "M1~M12" → 전체 = M1~M18) |
| M14 | 첫 판 클리어 전 `interstitial` 0 | L5 | 신규 |
| M15 | 일시정지 복귀 직후 SDK 0, 다음 첫 입력에서 start | L5 | 신규 |
| T5 | 저장 값에 식별자(계정·기기 ID·광고 ID) 0 | L1 | 신규 |
| X5 | 코어 반환 오류 = `E_*` 코드만 (한글 0) | L1 | 신규 (`architecture-addendum.md` 6장) |
| B7 | 빌드 비압축 합계 < 10 MB | 빌드 | 신규 (D13) |
| B8 | `fetch`·`XMLHttpRequest`·`WebSocket`·`RTCPeerConnection`·`sendBeacon` 포털 어댑터 밖 0 | 빌드 | 신규 (D13) |
| B9 | `eval`·`new Function` 0 | 빌드 | 채택안 8.4 보안표 → 자동화 |

## 5. 팀장 간 157 판정 차이 기록

| 판정 | 팀장 1 (채택) | 팀장 2 | 팀장 3 |
|---|---:|---:|---:|
| 재사용 / 이전 / 그대로 | 17 | 55 | 58 |
| TS 이식 / 수정 | 49 | - | 23 |
| 재작성 | 14 | 26 | - |
| 폐기 | 77 | 76 | 76 |

- 차이 원인: 분류 정의 다름 (팀장 1 = TS 이식을 별도 분류, 2·3 = 경로 교체만이면 이전·그대로)
- 폐기 76 ↔ 77: 팀장 1 = H1·H13 2건을 "빌드로 불필요" 추가 폐기, `mix-solver` S9 1건 이식 → 75 + 2 = 77 (채택안 ADR-005 4장)
- 실행 대상 합 (폐기 제외) = 팀장 1 80 / 2 81 / 3 81 → 1건 차 = H 계열 판정 차, 기능 손실 0

## 6. 모듈별 시험 ID 정의 (검수 1회차 신설, `lead-1/architecture.md` 2.7 추적표 원본)

- 계층 = 채택안 2장 L1~L5 / 착수 = C-xx 작업 안에서 실패 먼저 작성 (TDD) / 실행 0회 [미확인: 구현 = D6 후]
- 기존 ID (R·S·P·V·M1~M15·X1~X5·B·T5·V-a~c) = 채택안 3~8장·이 문서 4장 그대로

### 6.1 규칙 엔진·대조군·팩

| ID | 대상 | 단언 | 계층 | WBS |
|---|---|---|:---:|---|
| ER1 | 오류 13종 | `architecture-addendum.md` 6장 13행 각각 1회 이상 발생 → `error` = 표 코드, 188·210행 = `phase` 필드 존재 | L1 | C-02 |
| CH1 | `ChainRules.simulate` | 1팀 B01~B06 `tap` 재생 → 전 알 터짐, 파동 수 = `m.chain_len` | L1 | C-18 |
| CH2 | `ChainRules.solutions` | 6판 정답 칸 수 = 2·6·3·1·1·1 (`schema-check.cjs` 의미 검사와 같은 값) | L1 | C-18 |
| CH3 | `apply` 오류 | 판 밖 = `E_CHAIN_OUT_OF_BOARD`, 알 칸 = `E_CHAIN_ON_BLOB` + `triesLeft` 불변, 종료 후 = `E_CHAIN_ENDED` | L1 | C-18 |
| CH4 | 시도·별 | 3회 실패 = `fail`, used 1·2·3 = 별 3·2·1 | L1 | C-18 |
| CH5 | chain 팩 스키마 | SC1·SC3·SC5~SC7·SC9 (mode 분기) 통과·불합격 기대값 | L3 | C-04·C-18 |
| CH6 | chain 화면 | 360px 에서 알 기호·파동 그리기 기록 = 기준 스냅샷 | L4 | C-18 |
| SC1~SC9 | 판 묶음 v2 스키마 | `architecture-addendum.md` 5.3 표 9건 = 빌드 팩 검증 고정 시험 | L3 | C-04 |
| PL1 | 팩 로더 정상 | v2 overpaint·chain 팩 → `ok: true`, `mode` 일치 | L1 | C-04 |
| PL2 | 스키마 불합격 | 필드 누락 팩 → `P_SCHEMA`, 판 진입 0 → 오류 상태 (전이 4) | L1 | C-04 |
| PL3 | 해시 불일치 | `content_sha256` 1바이트 변경 → `P_HASH` | L1 | C-04 |
| PL4 | 오늘 판 재생 | `paint(answer) ≠ target` 조작 판 → `P_REPLAY` | L1 | C-04 |
| PL5 | 날짜 조회 | `boardForDate` 범위 밖 날짜 → `null` → 캠페인 이어하기 | L1 | C-04 |

### 6.2 렌더·입력·오디오·저장·i18n

| ID | 대상 | 단언 | 계층 | WBS |
|---|---|---|:---:|---|
| RD1 | `layout` | 5해상도 칸 ≥ 44px, `hit` = `HitTarget` (칸·칩·ui·null) 4종 반환 | L4 | C-05 |
| RD2 | 순수 view | 같은 `ViewModel` 2회 → 명령 배열 동일 (내장 스냅샷) | L4 | C-05 |
| RD3 | 감속 모션 | `reducedMotion` = 참 → 클리어 연출 프레임 0, 결과시트 즉시 | L4 | C-05 |
| IN1 | 누름·뗌 | 같은 칸 누름 → 뗌 = `drop` 명령 1개 | L1 | C-06 |
| IN2 | 취소 | 칸 밖 뗌·`pointercancel` = 명령 0 | L1 | C-06 |
| IN3 | 키 | `Z`·`H`·`T`·`Escape` → `UiCommand.key` 4종 | L1 | C-06 |
| IN4 | 광고 중 차단 | `setEnabled(false)` 동안 명령 0 (가드 G2) | L1 | C-06 |
| IN5 | 다중 포인터 | 두 번째 포인터 무시 (첫 포인터만) | L1 | C-06 |
| AU1 | 잠금 해제 | 첫 입력 전 `tones` 호출 = 무음·예외 0 | L1 | C-07 |
| AU2 | 음계 | 5음 = C5 523.25 Hz 기준 주파수 배열, 열쇠 이득 0.2 / 나머지 0.1 | L1 | C-07 |
| AU3 | 음소거 3경로 | 설정·광고 시작·숨김 → `setMuted(true)`·`stopAll` | L1 | C-07 |
| AU4 | 미지원 | `AudioContext` 없음 → 무음 진행, 오류 0 | L1 | C-07 |
| SV1 | 왕복 | `write` → `read` = 같은 `SaveData` (v 2) | L1 | C-08 |
| SV2 | 이전 | v1 저장 → v2 변환, 원본 보존 키 | L1 | C-08 |
| SV3 | 손상 | JSON 깨짐 → `overpaint-plus-broken` 보관 + 새 저장 | L1 | C-08 |
| SV4 | 쿼터 | `QuotaExceededError` → `architecture-addendum.md` 8장 4단계 순서 | L1 | C-08 |
| SV5 | 사용 불가 | `available()` = 거짓 → 메모리 진행 (M12 와 같은 경로) | L1 | C-08 |
| N1 | 언어 결정 | 저장 설정 → `lang()` → `navigator.language` → ko 순서 | L1 | C-09 |
| N2 | 키 완전성 | ko·en 키 집합 동일, 누락 0 | L1 | C-09 |
| N3 | 오류 문구 | `err.` + ErrorCode 소문자 13 + 3 키 존재 | L1 | C-09 |
| N4 | 매개변수 | `{phase}` 치환 = `phase.<code>` 문구 | L1 | C-09 |

### 6.3 상태 기계·포털 mock 추가

| ID | 대상 | 단언 | 계층 | WBS |
|---|---|---|:---:|---|
| ST1 | 전이 1~23 | `architecture.md` 4.2 표 전이 23개 각 1회 통과 (검수 2회차 18~23 추가) + **하위 단언 ST1-b (구 ST2)**: 결과시트 → 메뉴, 실패시트 → 정답보기·메뉴, 오류 → 메뉴 | L2 | C-13 |
| ~~ST2~~ | 누락 전이 3종 → **ST1 하위 단언 ST1-b 로 이관** (검수 3회차 Q9, 전이 1~23 과 중복 계수 해소, ID = 추적용 보존·계수 제외) | 결과시트 → 메뉴, 실패시트 → 정답보기·메뉴, 오류 → 메뉴 | L2 | C-13 |
| ST3 | 불가 전이 | 플레이 중 광고지점 진입 0 | L2 | C-13 |
| ST4 | 이어하기 | 저장 `cur` 있음 → 로딩 → 판표시 | L2 | C-13 |
| ST5 | 일시정지 | 숨김 → 즉시 저장 + stop, 복귀 = SDK 0 | L2 | C-13 |
| ST6 | chain 모드 | 실패시트에서 정답보기 전이 0 | L2 | C-13·C-18 |
| ST7 | 실패 진입·재도전 | 플레이 → 실패시트 (`phase` 실패·포기) 시 `gameplayStop` 1회·`happy` 0·광고 0 → 재도전 = 판표시 + SDK 0 → 다음 첫 입력에서 `gameplayStart` 1회 (전이 19·20, mock 로그 대조) | L2·L5 | C-13 |
| CL1 | `ClockPort` | 가짜 시계 주입: 23:59:59 → 00:00:00 경계에서 `localDate()` 변경 → 일일 판 `boardForDate` 다음 판, L1·L2 소스 `Date` 직접 참조 0 (X1 과 같은 검사) | L1 | C-13 |
| SH1 | 셸 부팅 (검수 3회차 신설) | 테스트 빌드 `dist/index.html` 을 DOM 대역 (`_dom-double.js` 확장) 으로 로드 → `src/shell` boot = 저장 읽기 → `portal.init()` → `loadingStart()` → 팩 로드 → 첫 화면 → `loadingFinished()` 1회, 미처리 예외 0, mock 밖 외부 요청 0 | L5 | C-13 |
| M16 | mock `delayMs` | `adResult` 3종 × `delayMs` 0·1,000·9,000 → 전이 10, 9,000 = 시간 초과 `error` | L5 | C-10 |
| M17 | 광고 중 가드 | `adActive` 중 start·stop·happy 로그 0, 재호출 = `skipped` (ADR-004 G1·G3) | L5 | C-10 |
| M18 | 판별 | `detectPortal` 5순서 (URL·자기 출처·부모·referrer·미식별) 각 1건 | L5 | C-10 |
| X6 | 결합 허용 문법 | 금지 import/export 형태 = 빌드 중단 (`build-and-deploy.md` 2.1) | 빌드 | C-01 |
| X7 | 결합 후 검사 | 줄 머리 `import`·`export` 0, 순환 0 (`spike/bundle-iife-sketch.cjs` 재현) | 빌드 | C-01 |

- 합계 신규 = ER 1 + CH 6 + SC 9 + PL 5 + RD 3 + IN 5 + AU 4 + SV 5 + N 4 + ST 6 + SH 1 + CL 1 + M 3 + X 2 = **55** [계산] (검수 2회차 +2: ST7·CL1 / 검수 3회차: ST2 → ST1-b −1, SH1 +1 = 불변, 구 식 "ST 7" = ST2 중복 계수)
- `architecture.md` 2.7 추적표 ST2 참조 = 0건 [확인: grep 2026-12-08] → 타 파일 영향 없음
- C-14 V-a 기준 갱신 h (검수 2회차): 4·5부서 최종 자산 수령(2027-02-15) 후 V-a 스냅샷·V-b 배치 기준 재생성·사람 검토 = **C-14 10 h 중 1.5 h** [추정], 자산 반영 코드 = WBS C-20
- 오류 문자열 단언 변환량 = 157 중 `fail` 문자열 단언 수 [미확인: C-02 착수 시 `grep` 계수] → C-02 18 h 안 (병합 +2 h)
