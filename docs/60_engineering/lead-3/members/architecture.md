# 덧칠 순서+ 웹 포털 아키텍처 A~Z + ADR 2건 초안 (6부서 팀장 3 · M3)

> 결론 1: 공유 로직 = **로직 코어 경계** 뒤 순수 함수 8개 (JSON 입출력·오류 코드·결정적) → JS 구현·Kotlin(KMP) 구현 교체 가능, 교체 판정 = 공통 적합 벡터 통과
> 결론 2: 판 생성 = **빌드 시점** (Python `gen_core.py` 재사용, 묶음 gzip 약 17 KB 동봉), 포털 SDK = **단일 `PortalPort` + 빌드별 어댑터 4종** (Poki·CrazyGames·GameDistribution·로컬 더미), 백엔드 = 없음
> 결론 3: 성능 예산 = 첫 화면 자체 자산 ≤ 60 KB(gzip), 첫 상호작용 ≤ 3초(Lighthouse 모바일 조건), 로딩 < 10초 / 빌드 총용량 < 10 MB(D13) / 자체 코드 개인정보 수집 0건, 앱 = D2 보류

- 대상: 6부서 팀장 3·부서장, 8팀(구현 단일 주체), 3팀(SDK 개인정보), 5부서(로딩·연속 판)
- 작성: 2026-12-08 / 범위: 체크리스트 `lead-3/_checklist.md` A1~A8, D1(생성기 위치·SDK 추상화)
- 범위 밖(다른 팀원): 레퍼런스 조사(M1), KMP 감사·Kotlin 번들 실측(M2), 테스트 전략(M4), 작업 분해(M5)
- 성격: 사양 문서. 코드 구현 착수 = E0-0 통과 + G0(IP-08) 완료 뒤 (`baseline-values.md` 1장 "구현 착수 조건", D6·D12-9)

## 목차

0. 표기·기준값 인용
1. 모듈 구성도
2. 로직 코어 인터페이스 계약
3. 판 묶음 JSON 스키마
4. 상태 기계
5. 빌드 시점 vs 실행 시점 생성
6. 성능 예산
7. 오프라인·저장
8. 백엔드 = 없음, 분석 = 포털 지표만
9. 보안·개인정보
10. 앱 경로
11. ADR 초안 2건
12. 측정 못 한 지점·발견 사항·미해결

## 0. 표기·기준값 인용

| 표기 | 뜻 |
|---|---|
| [확인: 열람] | 파일·웹 원문 읽음 (열람일 2026-12-08) |
| [확인: 실행] | 이 문서 작성 중 명령 실행, 출력 인용 |
| [추정] | 근거 있는 가정 |
| [미확인] | 확인 수단 없음 (설치 필요 또는 미공개) |

### 0.1 기준값 인용 (`docs/00_foundation/baseline-values.md`, v3)

| 키 (장) | 값 | 이 문서 반영 위치 |
|---|---|---|
| 사업 모델 (1장, D2) | 웹 포털 P1 (Poki → 거절 시 CrazyGames + GameDistribution), 자체 AdSense 금지, 앱·iOS 보류 | 1장 어댑터, 8장, 10장 |
| 게임 (1장, D4) | 덧칠 순서+ 잠정 채택, 연쇄 번짐 = 실험 대조군 | 1장, 2.6, 5.4 |
| 구현 착수 조건 (1장, D6·D12-9) | E0-0 통과 + G0 IP-08 완료 (2027-01-31 [추정]) | 머리, 11장 |
| G2 (2장) | 2027-01-04 ~ 2027-03-29, 소유자 40 h | 6.4 (소유자 h 추가 0) |
| 빌드 동결 / 제출 (2장, D12-8) | 동결 2027-02-23 = 등급분류 신청본 = 제출본, Poki 제출일 2027-03-30 | 5.4, 10장 |
| 6부서 사양 완료 (2장, D12-14) | 2027-01-04 | 이 문서 기한 |
| 현금 상한 (3장, D8) | ≤ 80.15 USD (2027-08-31까지) | 8장 (설계 현금 0 USD) |
| 설계 제약 (6장, D13) | 빌드 총용량 < 10 MB, 대전·실시간 네트워크 없음, 자체 서버 통신 없음 | 6장, 8장 |
| 개인정보 (6장, D13) | 자체 코드 수집 0, 저장 = localStorage | 7장, 9장 |
| 생성 조건 (4장, D12-11) | G2 덧칠+ 빌드에만: 월·화 5×5·방울 5, 월~목 need ≥ 1, 금~일 결정적 1회 + 찍기 ≥ 3 | 3장, 5장 |

### 0.2 전략 판정 반영 (`docs/85_strategy/03_strategy-verdict.md`)

| 판정 | 위치 | 이 문서 처리 |
|---|---|---|
| 6부서 = 포털 SDK·연속 판·로딩 **사양만** | 5.2 표 6부서 행 | 1·4·6장 |
| GA4·D1 DB 순위표 폐기 | 5.2 표 6부서 행 | 8장: 분석 = 포털 지표만, 순위표 없음 |
| 자체 AdSense 금지 | 기준값 3장 P0 행 (D12-4) | 광고 = 포털 SDK만, 자체 광고 모듈 0 |
| 포털 SDK 원격 스크립트 사용·로컬 테스트 = 메인 → 사용자 승인 | 7장 #4 | 11.2 ADR, 12장 (이 작업에서 스크립트 로드·실행 0건) |

## 1. 모듈 구성도

### 1.1 의존도

```mermaid
flowchart TB
  subgraph BUILD["빌드 시점 (PC, 출하물 밖)"]
    GEN["판 생성기<br/>tools/gen_core.py"]
    PIPE["일일 묶음 파이프라인<br/>생성→검증→해시→manifest"]
    GEN --> PIPE
  end
  subgraph CORE["로직 코어 경계 (JS 또는 Kotlin/KMP 교체)"]
    RULE["규칙 엔진<br/>overpaint + chain"]
  end
  subgraph APP["앱 계층 (JS, DOM 없음)"]
    SESS["세션·상태 기계"]
    PORTS["포트 정의<br/>StoragePort·PortalPort·I18nPort"]
  end
  subgraph UI["표현 계층 (JS, DOM)"]
    REN["렌더러<br/>DOM 격자 + Canvas 2D 번짐"]
    INP["입력<br/>Pointer Events"]
    AUD["오디오<br/>WebAudio 합성"]
  end
  subgraph ADP["어댑터 (빌드별 1개 선택)"]
    SAVE["저장<br/>localStorage / CG Data"]
    SDK["포털 SDK 어댑터<br/>Poki·CG·GD·로컬 더미"]
    I18N["i18n<br/>ko·en 문자열표"]
  end
  PIPE -- "boards/*.json (정적 자산)" --> SESS
  PIPE -. "적합 벡터 대조" .-> RULE
  SESS --> RULE
  SESS --> PORTS
  REN --> SESS
  INP --> SESS
  AUD --> SESS
  SAVE -. "구현" .-> PORTS
  SDK -. "구현" .-> PORTS
  I18N -. "구현" .-> PORTS
```

- 의존 방향 = 바깥 → 안쪽 한 방향 (UI → 앱 → 코어). 코어는 아무것도 참조 안 함
- 어댑터 = 앱 계층의 포트 구현 (의존 역전). 앱 계층은 포털 이름을 모름
- 빌드 시점 모듈 2개 = 출하물 0 KB. 출하물에는 결과 JSON만 포함

### 1.2 모듈표 (9개 + 앱 계층)

| # | 모듈 | 계층 | 언어 | 원천 | 책임 |
|:---:|---|---|---|---|---|
| 1 | 규칙 엔진 | 코어 | JS 또는 Kotlin | `prototypes/engine/overpaint-engine.js` 686줄·`symbols.js` 40줄 [확인: 실행 `wc -l`] + 연쇄 번짐 샘플 인라인 규칙 | 전이·판정·되감기·힌트·등급·열쇠 방울(`ahaOf`)·클리어 순간 |
| 2 | 판 생성기 | 빌드 | Python 3 | `80_gameplay/tools/gen_core.py` (`02_…` 1장) | 사양·시드 → 유일·무추측 판, aha 필드 (12.2) |
| 3 | 일일 묶음 파이프라인 | 빌드 | Python + node | `gen_boards.py` + 신규 검증 단계 | 묶음 생성 → 코어 재판정 → sha256 → `manifest.json` |
| 4 | 렌더러 | UI | JS | 프로토타입 HTML 화면 코드 (재작성) | 격자·칩·기호 3종·클리어 연출, 360px |
| 5 | 입력 | UI | JS | 신규 | 탭 → 행동 객체(2.4) 변환, 연타 방지 |
| 6 | 오디오 | UI | JS | 코어 `clearMoment().tones` | 5음 음계 합성, 광고 중 음소거 |
| 7 | 저장 | 어댑터 | JS | 프로토타입 `v`·`sig` 방식 확장 | 키 스키마·이전·쿼터 (7장) |
| 8 | 포털 SDK 어댑터 | 어댑터 | JS | 신규 | `PortalPort` 1개 + 구현 4종 (11.2) |
| 9 | i18n | 어댑터 | JS | 5부서 `50_uiux/lead-1/members/03_ux-copy.md` 문구 키 205개 [확인: 열람 결론행] | 코드 → 문구, ko·en |
| - | 세션·상태 기계 | 앱 | JS | 신규 | 4장 상태 기계, 연속 판 대기열, 포털 이벤트 순서 보장 |

### 1.3 로직 코어 경계 규칙

1) 코어 = 순수 함수만: DOM·시계·난수·저장·네트워크 접근 0
2) 입출력 = JSON 직렬화 값만 (2.1 전송 규칙)
3) 화면 문구 반환 금지 → 코드만 반환, 문구는 i18n
4) 교체 단위 = 코어 전체 1개 (함수별 혼합 금지)
5) 교체 판정 = 적합 벡터(2.7) 전수 바이트 일치

## 2. 로직 코어 인터페이스 계약

### 2.1 전송 규칙 (언어 중립)

| 항목 | 규칙 | 사유 |
|---|---|---|
| 값 형식 | JSON 값만 (객체·배열·문자열·정수·bool·null). 함수·Map·`undefined`·`BigInt`·Kotlin `Long` 금지 | JS ↔ Kotlin/JS 경계 손실 방지 [추정] |
| 정수 범위 | 0 ~ 2^31−1 | Kotlin `Int` 범위 = JS 안전 정수 안 |
| 실수 | 오디오 주파수만 허용, 소수 2자리 반올림 | 현 엔진 `Math.round(… * 100) / 100` [확인: 열람 `overpaint-engine.js` 596행대] |
| 키 순서 | 계약 표 순서로 고정 | 적합 벡터 바이트 비교 |
| 좌표 | 0부터 `{r, c}` / 칸 번호 = `r·n + c` | 엔진 주석 1~8행 [확인: 열람] |
| 색 | `R B Y G P O` 1글자 | 묶음 `colors` [확인: 실행] |
| 오류 | `{ ok: false, error: "E_…" }` 코드만 | 현 엔진 = 한글 문장 반환 → 계약 위반 (12.2 #2) |
| KMP 노출 | `@JsExport` 함수가 JSON **문자열** 입출력 [추정], JS 쪽 얇은 래퍼가 `JSON.parse` | 객체 상호 운용 차이 회피. 크기·속도 = M2 실측 대상 [미확인] |
| 버전 | `core.version().api` = semver, 주 버전 다르면 앱이 기동 거부 | 2.5 |

### 2.2 함수 시그니처 (IDL)

```text
core.version()                              -> CoreInfo
core.loadBoard(mode, rawBoard)              -> { ok, board } | { ok:false, error }
core.newGame(mode, board, opts)             -> GameState
core.apply(mode, board, state, action)      -> { ok, state, events[] } | { ok:false, error }
core.view(mode, board, state)               -> ViewModel
core.clearMoment(mode, board, state)        -> ClearMoment | null
core.aha(board)                             -> { color, cells[], rule }   (overpaint 전용)
core.verify(board)                          -> Verdict                    (빌드·디버그 전용)
```

| 함수 | 입력 | 출력 | 현 엔진 대응 [확인: 열람] |
|---|---|---|---|
| `version` | - | `{api, impl, modes[]}` | 없음 (신규) |
| `loadBoard` | `mode` = `"overpaint"`/`"chain"`, 묶음 1판 | 정규화 판 `{id, n, K, colors[], target[]}` | `parseBoard` (형식 다름) |
| `newGame` | 판, `{spare}` (`null` = 무제한) | 상태 (2.3) | `newGame(board, S)` |
| `apply` | 판, 상태, 행동 (2.4) | 새 상태 + 이벤트 | `drop`·`rewind`·`giveUp`·`retry`·`viewAnswer`·`useHint` 6개 통합 |
| `view` | 판, 상태 | 국면·허용 행동·남은 칩·결과판·피드백·등급·별 | `phase`·`allowedActions`·`chipsLeft`·`paint`·`feedback`·`grade`·`starsOf` |
| `clearMoment` | 판, 상태 | 재번짐 순서·열쇠 번호·별·음 | `clearMoment` |
| `aha` | 판 | 묶음 `aha_*` 와 같은 값 | `ahaOf` (칸 = `[r,c]` → 계약 = 칸 번호) |
| `verify` | 판 | `{unique, noGuess, need, depth, …}` | `verifyBoard` |

### 2.3 상태 JSON (overpaint)

```json
{ "sv": 1, "S": 3, "s": 3, "u": 0, "drops": [{ "color": "B", "r": 2, "c": 3 }],
  "attempt": 1, "gaveUp": false, "hintsLeft": 1, "hintUsed": false,
  "answerViewed": false, "last": null }
```

- 필드 = 현 엔진 상태 그대로 + `sv`(상태 스키마 버전) 1개 추가 (`01_core-rules-spec.md` 1장 상태 변수표)
- 저장 모듈은 이 객체를 그대로 직렬화 (7장)

### 2.4 행동·이벤트·오류 코드

| 행동 `type` | 추가 필드 | 모드 |
|---|---|---|
| `drop` | `color, r, c` | overpaint |
| `rewind` | `color` | overpaint |
| `hint` | - | overpaint |
| `giveUp` | - | 공통 |
| `retry` | - | 공통 |
| `viewAnswer` | - | overpaint |
| `tap` | `r, c` | chain |

| 국면 코드 | 현 엔진 문자열 |
|---|---|
| `progress` | 진행 |
| `nospare` | 진행(여분 없음) |
| `mismatch` | 불일치 표시 |
| `success` | 성공 |
| `fail` | 실패 |

| 이벤트 코드 | 발생 | 소비자 |
|---|---|---|
| `placed` | 방울 놓음 | 렌더러·오디오 |
| `rewound` | 되감기 (`returned[]` 포함) | 렌더러 |
| `judged` | n = K 판정 (`phase` 포함) | 세션 (4장) |
| `hintShown` | 힌트 사용 | 렌더러 |
| `ended` | 성공·실패 진입 | 세션 → `gameplayStop` |

| 오류 코드 | 조건 (`01_…` 2.2 낙하 거부·전이표) |
|---|---|
| `E_PHASE` | 허용되지 않는 국면 |
| `E_COLOR_ABSENT` | 판에 없는 색 |
| `E_OUT_OF_BOARD` | 판 밖 |
| `E_COLOR_USED` | 색당 방울 1개 초과 |
| `E_CELL_OCCUPIED` | 방울 있는 칸 |
| `E_NOT_PLACED` | 놓지 않은 방울 되감기 |
| `E_TERMINAL` | 끝난 판 포기 |
| `E_BAD_BOARD` / `E_STATE_VERSION` | 판 형식 오류 / `sv` 불일치 |

### 2.5 입출력 예시 (overpaint, 판 D2027-01-04)

```json
// 입력: core.apply("overpaint", board, state, action)
{ "action": { "type": "drop", "color": "R", "r": 4, "c": 4 } }
// 출력
{ "ok": true,
  "state": { "sv": 1, "S": 3, "s": 3, "u": 0,
             "drops": [{ "color": "B", "r": 2, "c": 3 }, { "color": "R", "r": 4, "c": 4 }],
             "attempt": 1, "gaveUp": false, "hintsLeft": 1, "hintUsed": false,
             "answerViewed": false, "last": null },
  "events": [{ "type": "placed", "color": "R", "r": 4, "c": 4 }] }
// 거부
{ "ok": false, "error": "E_COLOR_USED" }
```

- 버전 규칙: 함수 추가·선택 필드 추가 = 부 버전 ↑ / 필드 의미 변경·삭제 = 주 버전 ↑ → 앱·코어 동시 출하

### 2.6 연쇄 번짐 모드 (대조군)

| 항목 | 값 | 출처 |
|---|---|---|
| 규칙 | 빈 칸 1회 탭 → 십자 번짐 → 닿은 알이 터지며 연쇄, 시도 3회 | `10_idea/fun-audit/samples/frozen/chain-bloom-e00.html` footer·136·191행 [확인: 열람] |
| 판 | 손 제작 6판, E0 C군 = 1·4·6판 | 같은 파일 / `fun-audit/05_verdict.md` 335행 [확인: 열람] |
| 상태 | `{sv, tries, used, taps[], …}` (필드 확정 = 8팀 추출 시) | [추정] |
| 계약 | 같은 8함수, `mode = "chain"`, 행동 `tap`·`retry`만 | - |
| 생성기 | 없음 (고정 6판) | 5.4 |

### 2.7 적합 벡터 (교체 판정 기준, 형식만)

- 형식: `core-vectors/*.json` = `{ call, args, expect }` 배열, `expect` = 출력 JSON 바이트 그대로
- 원천: 현 node 테스트 157건 중 코어 대상분 + 묶음 전 판 `aha` 재계산 (테스트 계획·이식표 = M4 담당)
- 판정: JS 구현·Kotlin 구현 모두 전수 일치 → 교체 허용. 1건이라도 불일치 → 교체 불가

## 3. 판 묶음 JSON 스키마

### 3.1 최상위 필드표 (`overpaint-boards-v1`)

| 필드 | 형식 | 필수 | 값 예 | 비고 |
|---|---|:---:|---|---|
| `format` | 문자열 | ○ | `"overpaint-boards-v1"` | 주 버전 식별 |
| `rev` | 정수 | - | `2` | **신규 선택**: 추가 개정 번호 (없음 = 1) |
| `colors` | 문자열 | ○ | `"RBYGPO"` | |
| `blank` | 문자열 | ○ | `"."` | |
| `shape` | 문자열 | ○ | `"cross"` | |
| `answer_format` | 문자열 | ○ | 설명문 | 사람용 |
| `kind` | 문자열 | ○ | `"daily"` / `"campaign"` | |
| `year` | 정수 | daily만 | `2027` | |
| `boards` | 배열 | ○ | 3.2 | daily_2027 = 365개 |

- 출처: `boards/daily_2027.json` 최상위 키 8개 = `format, colors, blank, shape, answer_format, kind, year, boards` [확인: 실행 node `Object.keys`]

### 3.2 판 필드표

| 필드 | 형식 | 필수 | 정의 | 출처 |
|---|---|:---:|---|---|
| `id` | 문자열 | ○ | `D2027-01-04` / `C01` | 9.1 |
| `n` | 정수 | ○ | 격자 한 변 3~6 | `01_…` 1장 |
| `k` | 정수 | ○ | 방울 수 | 9.1 |
| `S` | 정수 / null | ○ | 여분 (null = 무제한) | campaign C01 `null` [확인: 실행] |
| `target` | 문자열 n² | ○ | 행 우선, `.` = 빈칸 | 9.1 |
| `answer` | 문자열 | ○ | 정답 한 예 | 9.1 |
| `m` | 객체 | ○ | 지표 `need, depth, cover, steps, contra, min_vis, pairs, sig, prof` | 9.1 |
| `m.keystone` | 0 / 1 | 덧칠+ | 결정적 1회 | `02_…` 12.3 |
| `m.guess` | 정수 | 덧칠+ | 찍기 경우 수 | `02_…` 12.3 |
| `aha_color` | 색 1글자 | 덧칠+ | 열쇠 방울 색 | `02_…` 12.3 |
| `aha_cells` | 정수 배열 | 덧칠+ | 칸 번호 `r·n + c` | `02_…` 12.3 |
| `aha_rule` | `"순서"` / `"마지막 확정"` | 덧칠+ | 구분 | `02_…` 12.3 |
| `seed`·`serial` | 정수 | ○ | 재현 | 9.1 |
| `date`·`weekday`·`spec` | 문자열 | daily만 | 날짜·요일·사양 | 9.1 |

- 현 묶음(`daily_2027.json`) = `aha_*`·`keystone`·`guess` 없음 (현행 조건 묶음) [확인: 실행, 판 객체 키 목록]

### 3.3 예시 1판 (덧칠+ 필드 추가 형식)

```json
{ "id": "D2027-01-04", "n": 5, "k": 4, "S": 3,
  "target": "........BG..BGGY..BGYY.RR",
  "answer": "B34 R55 G35 Y51",
  "m": { "need": 0, "depth": 2, "cover": 12, "steps": 5, "contra": 0,
         "min_vis": 2, "pairs": 2, "sig": 68, "prof": [1, 0, 0, 0],
         "keystone": 0, "guess": 0 },
  "aha_color": "R", "aha_cells": [23, 24], "aha_rule": "마지막 확정",
  "seed": 20262027, "serial": 1, "date": "2027-01-04", "weekday": "월", "spec": "월·화" }
```

- 원 필드 = `daily_2027.json` D2027-01-04 행 그대로 [확인: 실행]
- `aha_*` = 현 JS `ahaOf` 실행값 `{"color":"R","cells":[[4,3],[4,4]],"rule":"마지막 확정"}` → 칸 번호 4·5+3 = 23, 24 [확인: 실행]
- `keystone`·`guess` = **형식 예시 값** (재생성 전, 판정식 미구현) [미확인]
- 이 판 = need 0 → 덧칠+ 월요일 조건(need ≥ 1) 미충족. 재생성 뒤 다른 판으로 교체됨 (`02_…` 12.5 "출하·실험용 아님")

### 3.4 버전 규칙·하위 호환

| 변경 종류 | 처리 | 예 |
|---|---|---|
| 선택 필드 추가 | `format` 유지, `rev` +1 | `aha_*`·`keystone`·`guess` → `rev: 2` |
| 필드 의미·형식 변경 | `format` = `overpaint-boards-v2`, 읽기 측 v1·v2 둘 다 지원 1년 | `aha_cells` 를 `[r,c]` 로 바꾸는 경우 |
| 필드 삭제 | 주 버전 변경과 같음 | - |

1) 읽기 측: 모르는 필드 무시 (전방 호환)
2) `aha_*` 없음 → 코어 `aha(board)` 로 실행 시 계산 (365판 85 ms [확인: 실행 node v24.11.1, PC], 저사양 미측정 [미확인])
3) `rev` 없음 = 1
4) 묶음 무결성: 파이프라인이 `manifest.json` = `{file, sha256, boards, rev, coreApi}` 기록 → 앱 기동 시 `coreApi` 주 버전 대조
5) 연쇄 번짐 = 별도 형식 `chain-boards-v1` (6판, 2.6), 덧칠 묶음과 섞지 않음

## 4. 상태 기계

### 4.1 화면·세션 상태도

```mermaid
stateDiagram-v2
  [*] --> 부팅
  부팅 --> 로딩: 코어·어댑터 생성
  로딩 --> 타이틀: 첫 판·문구 준비 / loadingFinished
  로딩 --> 로딩실패: 10초 초과
  로딩실패 --> 로딩: 새로 고침
  타이틀 --> 판선택: 시작 탭
  판선택 --> 플레이대기: 판 고름 (저장 상태 복원)
  플레이대기 --> 플레이: 첫 입력 / gameplayStart
  플레이 --> 일시정지: 메뉴·탭 숨김 / gameplayStop
  일시정지 --> 광고: 계속 탭 / commercialBreak
  광고 --> 플레이대기: 광고 끝·오류
  플레이 --> 판정: n = K (judged)
  판정 --> 플레이: 불일치 표시 (같은 판 계속)
  판정 --> 클리어: success / gameplayStop
  판정 --> 실패: fail / gameplayStop
  실패 --> 플레이대기: 재도전
  클리어 --> 클리어연출: clearMoment 1회
  클리어연출 --> 광고: 다음 판 탭 / commercialBreak
  광고 --> 판선택: 연속 판 대기열 비었음
```

- 광고 상태 진입 경로 = 2개만: ① 일시정지 → 계속 ② 클리어 → 다음 판 (Poki 규칙 "pause 종료 후 게임 복귀 시에만" 대응 [확인: 열람 W-P3])
- 판 중간(플레이·판정) 광고 = 0회

### 4.2 전이 조건·포털 이벤트

| 전이 | 조건 | 포털 이벤트 | 근거 |
|---|---|---|---|
| 로딩 → 타이틀 | 코어 로드 + 첫 판 + 문구표 준비 | `loadingFinished` (Poki `gameLoadingFinished` / CG `loadingStop`) | Poki SDK 개요, CG game 모듈 [확인: 열람] |
| 플레이대기 → 플레이 | 판 위 **첫 입력** | `gameplayStart` | Poki "첫 입력에서, 로드 시 아님" [확인: 열람 W-P3] |
| 플레이 → 일시정지 | 메뉴 열기·`visibilitychange` hidden | `gameplayStop` | W-P3 |
| 판정 → 클리어/실패 | `ended` 이벤트 | `gameplayStop` | W-P3 "level end" |
| 일시정지/클리어 → 광고 | 사용자 탭 | `commercialBreak` (CG `requestAd("midgame")`, GD `showAd()`) | 11.2 매핑표 |
| 광고 → 다음 | 광고 끝 **또는 오류·광고 차단** | 없음 (다음 첫 입력에서 `gameplayStart`) | CG: `adFinished`·`adError` 모두 재개 [확인: 열람] |

### 4.3 불변식 (어댑터 공통 감시기가 강제)

1) `gameplayStart` 연속 2회 금지, `gameplayStop` 연속 2회 금지 (W-P3)
2) 광고 중 SDK 이벤트 0회 (W-P3 "midroll·rewarded 중 이벤트 금지")
3) 광고 중: 입력 차단 + 오디오 음소거 + 상태 즉시 저장 (CG "adStarted 에서 음소거·일시정지" [확인: 열람])
4) 광고 차단기·SDK 실패 → 광고 상태를 즉시 통과, 차단 안내 문구 0 (W-P3 "ad blocker 시 플레이 가능·자체 안내 금지")
5) `rewardedBreak` = 미사용 (보상형 = 포털 선택 사항, 힌트 1회 규칙 유지, `01_…` 1장 `hintsLeft` 1)

### 4.4 연속 판 대기열 (사양, 5부서 화면 확정 전 초안)

| 순서 | 대상 | 조건 |
|:---:|---|---|
| 1 | 오늘 데일리 | 미클리어 |
| 2 | 캠페인 다음 판 | 미클리어 첫 판 (60판, `campaign_v1.json`) |
| 3 | 지난 데일리 | 오늘 이전·미클리어, 최신 순 [추정: 세션 길이 목적, 5부서 확인 대상] |

- 날짜 = 기기 현지 날짜 (서버 없음). 묶음 범위 밖 날짜 → 지난 데일리·캠페인만 제공
- 클리어 → 다음 판 버튼 = 360px 화면 안 고정 (`01_…` 12장 05 #7 "구현")
- 목적: Poki Player Fit 평균 > 3분 + 3분 초과 ≥ 25% (`03_strategy-verdict.md` 2장) → 판 사이 끊김 최소화

## 5. 빌드 시점 vs 실행 시점 생성

### 5.1 결정

- **빌드 시점 생성 + 정적 묶음 동봉** (ADR-1, 11.1)

### 5.2 수치 근거

| 항목 | 값 | 출처 |
|---|---|---|
| 전체 묶음 생성 시간 (PC, 791판) | 166~276초 (참고 크기) | `02_…` 3장 [확인: 열람] |
| 덧칠+ 최저 생성 속도 | 토 7.2판/초 (PC Python, 6프로세스 중 1) | `02_…` 12.1 [확인: 열람] |
| 덧칠+ 토 수율 | 0.155% (≈ 645회 시도당 1판) | `02_…` 12.1 |
| 묶음 크기 365판 | 110,036 B / gzip 17,475 B | `02_…` 9.2 / 재측정 gzip -9 17,382 B [확인: 실행] |
| 캠페인 60판 | 17,241 B / gzip 3,216 B | `02_…` 9.2 |
| 손 검수 대상 | 44판 (약 3.7 h [추정]) | `02_…` 9.3 |
| 실행 시 `ahaOf` 365판 | 85 ms (PC) | [확인: 실행] |
| 모바일 CPU 감속 가정 | 4배 | Lighthouse 모바일 기본값 [확인: 열람 L1] |

### 5.3 비교

| 기준 | 빌드 시점 | 실행 시점 (기기 안) |
|---|---|---|
| 토요일 1판 시간 | 0 (미리 생성) | PC 약 0.14초 × 감속 4배 = 약 0.56초 + JS↔Python 속도 차 [미확인] |
| 손 검수 44판 | 가능 | 불가 (판이 기기마다 생성) |
| 기준 C (전날 구성 동일 금지) | 묶음 전체에서 검사 | 전날 판 재생성 필요 |
| 같은 날 같은 판 (공유 줄) | 보장 | 난수·구현 차이 시 깨짐 (Python ↔ JS 난수 다름) |
| 출하 크기 | +17 KB gzip/년 | 생성기 코드 추가 (Python → 이식 필요) |
| 외부 요청 | 0 (동봉) | 0 |
| 규칙 변경 대응 | 재생성 3~5분 + 재출하 | 재출하 |

- 판정: 실행 시점의 이점 = 크기 17 KB 절약뿐, 손 검수·공유 동일성·기준 C 3개 상실 → 빌드 시점 채택

### 5.4 연쇄 번짐 대조군·빌드 산출물

| 항목 | 처리 |
|---|---|
| 연쇄 번짐 판 | 생성기 없음, 손 제작 6판 → `chain-boards-v1.json` (빌드 시점 고정) |
| 산출물 | 동결 커밋 1개 → 빌드 2종: ① 포털 빌드 (덧칠+ 단독) ② 실험 빌드 (A 현행·B 덧칠+·C 연쇄 번짐, 로컬 더미 어댑터) |
| 실험 빌드 배포 | 대면 실험 기기 로컬만, 공개 URL 0 (3팀 결정 19 "배포 0" 조건 [확인: 열람 `30_legal/_summary.md`]) |
| 동결본 정합 | 기준값 2장 "E0 1차 = 동결본 사용" ↔ 같은 커밋·다른 산출물 해석 [추정] → 메인 확인 요청 (12.3 #1) |
| 방향 전환(K-C) 시 | 연쇄 번짐이 같은 계약(2.6) → 포털 빌드 모드 교체만 |

## 6. 성능 예산

### 6.1 포털·기준 요구값

| 요구 | 값 | 출처 URL / 키 | 확인 |
|---|---|---|:---:|
| 빌드 총용량 | < 10 MB | `baseline-values.md` 6장 (D13) | [확인: 열람] |
| Poki 로딩 | 10초 초과 시 이탈 경향, "작은 파일 크기" (MB 상한 미기재) | https://developers.poki.com/guide/requirements-quality | [확인: 열람] |
| Poki 화면 비 | 640×360·836×470·1031×580 비례 확대 | 같은 URL | [확인: 열람] |
| Poki 외부 요청 | 기본 전부 차단 → 글꼴·자산 동봉 | 같은 URL | [확인: 열람] |
| CG 첫 다운로드 | ≤ 50 MB, 모바일 홈 ≤ 20 MB, 총 250 MB, 파일 1,500개 | https://docs.crazygames.com/requirements/technical/ | [확인: 열람] |
| CG 측정 정의 | 로드 시작 → 첫 `gameplayStart`, 외부 호스팅 시 20초 안 게임플레이 | 같은 URL | [확인: 열람] |
| GD 크기 요구 | - (공식 요구 미열람) | - | [미확인] |
| 5부서 로딩 문구 | 10초 초과 시 `err.load.slow` | `50_uiux/lead-1/members/03_ux-copy.md` 392행 | [확인: 열람] |
| TTI 권장 | 평균 모바일 기기 5초 미만 | https://web.dev/articles/tti | [확인: 열람] |

### 6.2 모듈별 KB 할당 (gzip, 자체 코드·자산)

| 모듈 | 예산(KB) | 첫 화면 포함 | 현재 근거값(KB) |
|---|---:|:---:|---|
| 규칙 엔진 (JS 구현) | 12 | ○ | `overpaint-engine.js` 9.0 + `symbols.js` 1.3 (gzip -9) [확인: 실행] |
| 규칙 엔진 (Kotlin/JS 구현) | ≤ 100 (상한) | ○ | [미확인] M2 실측 대상, 초과 시 JS 구현 (11.1 되돌림 조건과 별도) |
| 연쇄 번짐 규칙 | 3 | 실험 빌드만 | 샘플 HTML 전체 6.4 [확인: 실행] |
| 렌더러 + 화면 껍데기·CSS | 18 | ○ | 프로토타입 HTML 전체 21.6 (엔진 제외 아님) [확인: 실행] |
| 입력 | 2 | ○ | [추정] |
| 오디오 (합성, 음원 파일 0) | 2 | ○ | [추정] |
| 저장 | 2 | ○ | [추정] |
| 포털 어댑터 (자체 코드) | 3 | ○ | [추정] |
| i18n ko+en 문구 205키 | 8 | ○ (현재 언어만 4) | [추정] |
| 첫 판 1개 (묶음에서 추출 인라인) | 0.3 | ○ | 1판 약 300 B [계산: 110,036 ÷ 365] |
| 데일리 묶음 2027 | 17.5 | 첫 입력 뒤 지연 로드 | 17.4 [확인: 실행] |
| 캠페인 묶음 | 3.3 | 지연 로드 | 3.2 [확인: 실행] |
| 글꼴 | 0 | - | 시스템 글꼴 (외부 요청 차단, 동봉 글꼴 = 크기 ↑) |
| **첫 화면 합계 (JS 구현)** | **≤ 60** | - | 위 ○ 예산 합 43.3 [계산: 12+18+2+2+2+3+4+0.3] + 여유 16.7 |
| **전체 합계 (JS 구현)** | **≤ 100** | - | 10 MB 대비 1% 미만 |
| 포털 SDK 원격 스크립트 | 예산 밖 | - | 크기 [미확인], 로드 금지 상태 (12장) |

### 6.3 첫 상호작용 시간 (360px 저사양 Android)

| 항목 | 목표 | 산식·근거 |
|---|---|---|
| 측정 조건 | Lighthouse 모바일 기본 (150 ms RTT, 1,638.4 Kbps, CPU 4배 감속), 화면 360×640 | https://github.com/GoogleChrome/lighthouse/blob/main/docs/throttling.md [확인: 열람] |
| 첫 화면 전송 | ≤ 0.3초 | 60 KB × 8 ÷ 1,638.4 Kbps = 0.29초 [계산] |
| 첫 상호작용 (자체 자산) | ≤ 3초 | 연결 수립 RTT 3회 0.45초 + 전송 0.29초 + 실행 여유 [추정] |
| 로딩 (SDK 포함, 첫 `gameplayStart` 가능 시점) | < 10초 | Poki·5부서 기준 |
| SDK 초기화 대기 상한 | 5초 → 초과 시 더미 통과 (광고 없음) | 불변식 4 [추정 값] |

### 6.4 측정 방법 (구현 단계, G2)

1) 빌드 산출물 gzip 크기: `node -e` + `zlib.gzipSync` (이 문서와 같은 방법), 모듈별 표 자동 출력 → 예산 초과 시 빌드 실패
2) Chrome DevTools Lighthouse 모바일 프리셋 (브라우저 내장, 설치 0) → TTI·첫 상호작용 3회 중앙값
3) 실기기 1대 (저사양 Android, 360px) 수동 확인 = 8팀 구현 시 [미확인: 기기 미정]
4) 소유자 시간 추가 = 0 h (측정 = 에이전트, 결과 읽기는 G2 40 h 안 검토 시간)

## 7. 오프라인·저장

### 7.1 키 스키마 (접두어 `dso.`)

| 키 | 값 | 최대 크기 [추정] |
|---|---|---:|
| `dso.ver` | 저장 스키마 버전 정수 (현재 1) | 4 B |
| `dso.settings` | `{lang, sound, reduceMotion}` | 100 B |
| `dso.results` | `{ "D2027-01-04": {g, st, at}, "C01": {…} }` (등급·별·시도) | 365 × 40 B ≈ 15 KB/년 |
| `dso.play.<boardId>` | 진행 중 상태 (2.3) + `sig` (판 target 해시) | 판당 약 400 B, 최대 3개 보존 |
| `dso.streak` | 계산 캐시 `{last, count}` (원본 = `dso.results`) | 50 B |
| `dso.corrupt` | 손상 원본 1부 (최근 1건만) | ≤ 20 KB |

- 합계 상한 = 64 KB 자체 예산 (CG Data 모듈 1 MB 상한 [확인: 열람 https://docs.crazygames.com/sdk/data/], localStorage 출처당 5 MiB [확인: 열람 MDN]) 의 안쪽
- 실험 빌드 = 접두어 `dso-e0.` 분리 (포털 빌드 기록과 섞임 방지)
- 공유 줄·스트릭 = `dso.results` 에서 계산 (5부서 `03_ux-copy.md` 6장 형식)

### 7.2 저장 시점

1) `apply` 성공마다 `dso.play.<id>` 저장 → 새로고침으로 여분 되돌리기 차단 (`01_…` 1장 테스트 R8)
2) 판 종료 → `dso.results` 갱신, `dso.play.<id>` 삭제
3) 광고 진입 직전 즉시 저장 (불변식 3)

### 7.3 이전(migration)·손상 복구

```mermaid
flowchart LR
  A([기동]) --> B{읽기 성공·JSON 정상}
  B -->|아니오| C[원본을 dso.corrupt 로 이동 → 초기화 + 안내]
  B -->|예| D{dso.ver = 현재}
  D -->|작음| E[이전 함수 v→v+1 순차 실행]
  D -->|큼| F[읽기 전용 실행, 저장 중지]
  D -->|같음| G{play.sig = 판 해시}
  E --> G
  G -->|다름| H[그 판 진행만 폐기 + 안내]
  G -->|같음| I([이어서])
```

- `sig` 규칙 = 프로토타입 `v`·`sig` 방식 확장 (`01_…` 1장 "저장 기록 판", 테스트 D5)
- 결과 기록(`dso.results`)은 판 내용 변경과 무관하게 유지 (id 기준)

### 7.4 쿼터 초과·저장 불가

| 상황 | 처리 | 근거 |
|---|---|---|
| `QuotaExceededError` | ① `dso.corrupt` 삭제 → ② 오래된 `dso.play.*` 삭제 → ③ 400일 지난 결과 삭제 → 재시도 1회 | MDN: 출처당 5 MiB, 초과 시 `QuotaExceededError` [확인: 열람 M1] |
| 재시도 실패 | 메모리 전용 모드 + 안내 1줄, 플레이 지속 | - |
| 비공개 창 등 localStorage 예외 | 모든 접근 `try/catch`, 메모리 전용 모드 | Poki: 시크릿 모드 제한 → try/catch, 플레이 가능 유지 [확인: 열람 W-P3] |
| CG 빌드 | `SDK.data.getItem/setItem` 사용 (게스트 = localStorage, 로그인 = 계정 동기화) | CG Data 문서 [확인: 열람] |

### 7.5 오프라인

- 포털 빌드: 서비스 워커 **미사용** (포털 도메인·iframe 범위, 캐시 정책 = 포털 소관 [추정])
- 한 번 로드 후 = 네트워크 없이 끝까지 플레이 가능 (묶음 지연 로드 완료 후, 광고만 불가)
- 묶음 지연 로드 실패 → 첫 판 + 이미 받은 묶음으로 계속, 재시도 버튼

## 8. 백엔드 = 없음, 분석 = 포털 지표만

### 8.1 백엔드 없음 근거

| 기능 | 서버 필요 여부 | 처리 |
|---|:---:|---|
| 데일리 판 배포 | 불필요 | 묶음 동봉 (5장) |
| 진행 저장 | 불필요 | localStorage / CG Data (7장) |
| 순위표 | - | **폐기** (D1 DB 순위표, `03_strategy-verdict.md` 5.2) |
| 광고 | 불필요 | 포털 SDK만, 자체 AdSense 금지 (D2·D12-4) |
| 분석 | 불필요 | 포털 대시보드만, GA4 폐기 (5.2) |
| 등급분류 제약 | 서버 통신 금지 | D13: 자체 서버 통신 없음·비네트워크 |
| 포털 정책 | 외부 요청 차단 | Poki W-P3, GD 데이터 추적 소프트웨어 금지 (`30_legal/05_…` 2.3) |

- 설계 현금 = 0 USD (서버·DB·분석 유료 서비스 0) → 현금 상한 80.15 USD (D8) 안, 남는 지출 = 도메인·등급분류 (기준값 3장)

### 8.2 분석 = 포털 제공 지표

| 포털 | 지표 | 출처 |
|---|---|---|
| Poki | 플레이테스트 녹화 10개, Player Fit (500명, 평균 > 3분 + 3분 초과 ≥ 25%) | `03_strategy-verdict.md` 2장 |
| CrazyGames | 500 플레이·D1·평균 플레이 시간 (Basic Launch) | 같은 장 2.2 |
| 사람 실험 E0 | 진행자 기록지 (자체 분석 코드 아님) | 1팀 `05_verdict.md` 6장 |

- 자체 계측 이벤트 0, 외부 전송 0. CG `loadingStart/Stop`(선택) = 포털 측 로딩 지표 용도로만 호출

## 9. 보안·개인정보

### 9.1 수집 데이터 표 (자체 코드 0건 증명)

| 데이터 | 생성 주체 | 저장 위치 | 외부 전송 | 개인정보 |
|---|---|---|---|:---:|
| 진행·결과·설정 | 자체 코드 | 기기 localStorage | 없음 | 아님 [추정: `30_legal/02_…` 4장 1행 "개발자 처리 아님"] |
| CG 로그인 사용자 진행 | CG SDK | CG 계정 | CG (포털 처리) | 3팀 검토 대상 |
| 광고 식별자·쿠키·IP | 포털 SDK | 포털 | 포털·광고 사업자 | **해당** → "미수집" 표기 금지 (`30_legal/02_…` 489행) |
| 계정·이름·이메일 | - | - | - | 0 (가입 없음) |
| 자체 분석·오류 보고 | - | - | - | 0 (도구 없음) |

- 결론: **자체 코드 수집 0건** (기준값 6장 D13) / 포털 SDK 처리분 = 3팀 SDK 개인정보 검토 (기한 2027-01-04, `03_strategy-verdict.md` 5.2 3팀 행)
- 정적 검사 규칙 (구현 시): 출하물에서 `fetch`·`XMLHttpRequest`·`WebSocket`·`navigator.sendBeacon` 호출 = 포털 어댑터 밖 0건

### 9.2 CSP (빌드별 `<meta http-equiv>` 초안)

```text
default-src 'self';
script-src 'self' <포털 SDK 출처 1개>;
connect-src 'self' <포털 SDK 요구 출처>;
img-src 'self' data:;
style-src 'self';
font-src 'self';
media-src 'self';
object-src 'none'; base-uri 'none'; form-action 'none'
```

- `<포털 SDK 출처>` = 포털 공식 문서 값으로 빌드 시 주입 [미확인: SDK 승인 전 미열람, 12장]
- 로컬 더미 빌드 = `script-src 'self'` 만
- `eval`·`new Function` 금지 (`unsafe-eval` 없음). Kotlin/JS 출력물 호환 = M2 확인 [미확인]
- 한계: `frame-ancestors` 는 `<meta>` 로 적용 불가 → 포털 호스팅 헤더 소관 [추정]

### 9.3 미성년자·대상 연령

| 항목 | 설계 | 근거 |
|---|---|---|
| 대상 | 일반 대상, 아동 지향 연출 금지, 비개인화 기본 | `30_legal/_summary.md` 결정 7 |
| 첫 화면 동의 | 0개 (자체), 포털 SDK 동의 기준 | 같은 문서 결정 6, 조건 ①~④ (`02_…` 6.3) |
| 조건 ① SDK 첫 판 뒤 초기화 | 포털 요구와 충돌 가능 (Poki 로드 시 SDK 필요 [추정]) → 3팀·포털 문서 대조 대상 | `02_…` 43행 [확인: 열람], 12.3 #3 |
| CG 연령 | 이용자 13세 이상, PEGI 12 | `30_legal/05_…` 2.3 (W-C4·W-C6) |
| 공유 줄 | 클립보드 텍스트만, 외부 링크 = `openExternalLink` 경유 | Poki W-P3, `30_legal/05_…` 2.3 |
| 채팅·사용자 생성물·결제 | 0 | D2 (결제 미도입) |

## 10. 앱 경로

### 10.1 단계 (현재 = 0단계 보류)

| 단계 | 내용 | 착수 조건 | 위험 (3팀 근거) |
|:---:|---|---|---|
| 0 | 포털 웹만 (현재) | - | - |
| 1 | PWA (자체 도메인, manifest + 서비스 워커) | D2 보류 해제 + Poki 독점 범위 확인 | Poki 웹 독점 기본 5년 = 자체 웹 공개 충돌 [확인: `30_legal/_summary.md` 결정 15] |
| 2 | Android TWA (Play) | 1단계 + A 재채점 통과 | Play 12명·14일 테스트, merchant 주소 공개 (`03_…` 결론 8) |
| 3 | iOS 래퍼 | 2단계 + 4.2 대응 기능 확정 | **4.2 웹 래퍼 거절**: "재포장 웹사이트 이상 기능" 필요 → 오프라인·햅틱·판 데이터 내장 (`30_legal/03_…` 4.2, https://developer.apple.com/app-store/review/guidelines/) |

- 보류 사유: D2 "앱·iOS·유료 유입 보류" (기준값 1장)
- 아키텍처 대비: 코어·묶음·저장 포트 분리 → 앱 단계에서 바꾸는 것 = 어댑터(저장·광고)만 [추정]
- 등급분류: PWA = 웹 등급 1건에 포함 [추정], TWA = Play 설문 경로 (`30_legal/03_…` 169행)

## 11. ADR 초안 2건

### 11.1 ADR-6-3-01 판 생성기 위치

| 항목 | 내용 |
|---|---|
| 상태 | 제안 (2026-12-08), 확정 = 부서장 채택 + E0-0 통과 |
| 맥락 | 덧칠+ 생성 조건 = 토 수율 0.155%·7.2판/초 (`02_…` 12.1), 손 검수 44판 (9.3), 등급분류 = 자체 서버 통신 없음 (D13), Poki 외부 요청 차단 |
| 결정 | 빌드 시점 Python 생성 (`gen_core.py`) → 파이프라인이 코어로 전 판 재판정 → 정적 묶음 동봉 |
| 대안 1 | 기기 안 실행 시점 생성 (시드 = 날짜): 손 검수 불가·공유 동일성 위험·저사양 0.56초/판 [계산] → 기각 |
| 대안 2 | 서버 생성·배포: D13 자체 서버 통신 금지·현금 발생 → 기각 |
| 대안 3 | 생성기를 코어 언어(JS/Kotlin)로 이식 후 빌드 시점 실행: 구현 1개로 통일되나 이식 비용, G2 22일 [기준값 4장 RAT-02] 안 위험 → 보류 (되돌림 조건 ②) |
| 결과 (+) | 출하 +17 KB/년, 외부 요청 0, 손 검수 가능, 같은 날 같은 판 |
| 결과 (−) | 규칙 구현 2벌 (Python 생성기 + 코어) → 적합 벡터 필요 (`02_…` 12.2 T3 = Python `aha_color` ↔ JS `ahaOf` 대조) |
| 되돌림 조건 | ① 묶음 범위 밖 날짜 운영 필요 + 재출하 불가 ② Python ↔ 코어 재판정 불일치 해소 불가 → 대안 3 |
| 근거 | 이 문서 5장, `02_…` 3·9·12장 |

### 11.2 ADR-6-3-02 포털 SDK 추상화

| 항목 | 내용 |
|---|---|
| 상태 | 제안 (2026-12-08). SDK 스크립트 사용 = 메인 → 사용자 승인 후 (`03_strategy-verdict.md` 7장 #4) |
| 맥락 | 경로 = Poki → 거절 시 CG + GD (D2), 포털마다 SDK·호출 규칙 다름, Poki 이벤트 규칙 엄격 (W-P3) |
| 결정 | 단일 `PortalPort` + 어댑터 4종, **빌드 시점 선택** (포털별 산출물 1개), 공통 감시기가 4.3 불변식 강제 |
| 대안 1 | 단일 빌드 + 실행 시 호스트 감지: 쓰지 않는 SDK 코드 동봉·오감지 위험 → 기각 |
| 대안 2 | SDK 직접 호출 분산: 포털 교체 시 전 화면 수정, 불변식 강제 불가 → 기각 |
| 결과 (+) | 포털 교체 = 어댑터 1개 + 빌드 설정, 로컬 더미로 SDK 없이 전 흐름 시험 |
| 결과 (−) | 포털별 빌드 3개 관리, 포털 고유 기능(CG 로그인 등)은 공통 인터페이스 밖 |
| 되돌림 조건 | 포털 1곳만 남고 6개월 변경 없음 → 어댑터 1개로 축소 (인터페이스 유지) |
| 근거 | 4장, 아래 매핑표 |

```text
interface PortalPort {
  id: "poki" | "crazygames" | "gamedistribution" | "local"
  init(): Promise<{ ok: boolean }>          // 5초 초과 → ok:false, 더미 동작
  loadingStart(): void
  loadingFinished(): void
  gameplayStart(): void
  gameplayStop(): void
  commercialBreak(onPause, onResume): Promise<{ shown: boolean }>
  rewardedBreak(onPause, onResume): Promise<{ rewarded: boolean }>   // 미사용
  openExternalLink(url): void
  storage: { get(key): string|null, set(key, value): void, remove(key): void }
}
```

| `PortalPort` | Poki | CrazyGames | GameDistribution | 로컬 더미 |
|---|---|---|---|---|
| `loadingFinished` | `gameLoadingFinished()` | `SDK.game.loadingStop()` | 없음 (no-op) | 기록 |
| `gameplayStart/Stop` | `gameplayStart/Stop()` | `SDK.game.gameplayStart/Stop()` | 없음 (no-op) [미확인] | 기록 + 불변식 단언 |
| `commercialBreak` | `commercialBreak()` | `SDK.ad.requestAd("midgame", {adStarted, adFinished, adError})` | `gdsdk.showAd()` + `SDK_GAME_PAUSE`/`SDK_GAME_START` | 0~2초 가짜 광고 |
| `storage` | localStorage | `SDK.data.getItem/setItem` | localStorage | localStorage |
| `openExternalLink` | `PokiSDK.openExternalLink()` | 외부 링크 금지 (교차 홍보 금지) → no-op | [미확인] → no-op | 새 창 |
| 출처 | https://developers.poki.com/guide/sdk-overview · requirements-quality [확인: 열람] | https://docs.crazygames.com/sdk/game/ · /sdk/video-ads/ · /sdk/data/ [확인: 열람] | https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation [확인: 검색 요약, 원문 미열람] | - |

- 초기화 함수명(`PokiSDK.init`·CG `SDK.init`)·Poki `commercialBreak` 콜백 인자 = [미확인] (해당 쪽 미열람)
- 광고 빈도 = 포털 제어 (CG 중간 광고 최대 3분당 1회, `30_legal/05_…` 2.3) → 앱은 기회만 신호

## 12. 측정 못 한 지점·발견 사항·미해결

### 12.1 측정 못 한 지점 (설치·승인 필요)

| 항목 | 막힌 사유 | 대체 근거 |
|---|---|---|
| Kotlin/JS 코어 번들 크기·속도 | Kotlin 컴파일러·Gradle 설치·실행 금지 | 예산 상한 100 KB만 설정, M2 공식 URL |
| 포털 SDK 크기·초기화 시간·CSP 출처 | SDK 원격 스크립트 로드 = 승인 #4 전 | 예산 밖 처리, 5초 대기 상한 |
| 저사양 Android 실측 | 기기·Lighthouse 실행 = 구현 단계 | Lighthouse 기본 감속 4배 + 산식 |
| Python 생성기 실행 시간 재측정 | 이 작업 범위 밖 (8팀 보존 출력 인용) | `02_…` 3장 |

- 이번 작업 중 설치·다운로드·계정 생성·커넥터·SDK 로드: 0건. 실행 = node 내장 모듈만 (gzip 크기·`ahaOf` 시간)

### 12.2 발견 사항 (다른 팀 전달)

| # | 내용 | 대상 | 확인 |
|:---:|---|---|---|
| 1 | `02_…` 9.1 "D2027-01-04 = `daily_2027.json` 실제 1행" ↔ 실제 1행 = `D2027-01-01` (금), D2027-01-04 = 4번째 판 (`serial` 1) | 8팀 | [확인: 실행] |
| 2 | 현 엔진 오류·국면 = 한글 문장 반환 → 계약(2.4 코드) 위반, 이식 시 코드화 필요 | 8팀·M2 | [확인: 열람 `overpaint-engine.js` 186~243행] |
| 3 | `ahaOf().cells` = `[r,c]` 쌍 ↔ 묶음 `aha_cells` = 칸 번호 (12.3) → 파이프라인 변환 1곳 | 8팀 | [확인: 실행] |
| 4 | `aha_rule` 값 = 한글 문자열 → 묶음 호환 위해 유지, 코어 내부 코드 `order`/`last_fixed` 대응 | 8팀 | [추정] |

### 12.3 미해결 (메인·다른 팀 판단)

| # | 항목 | 대상 | 기한 |
|:---:|---|---|---|
| 1 | "E0 1차 = 동결본" ↔ 동결 커밋 1개·빌드 2종 해석 승인 | 메인 | 2027-01-04 |
| 2 | 포털 SDK 원격 스크립트 사용·로컬 테스트 승인 (#4) | 메인 → 사용자 | G2 착수 전 |
| 3 | 3팀 조건 ① "SDK 첫 판 뒤 초기화" ↔ Poki 로드 시점 SDK 요구 정합 | 3팀 | 2027-01-04 |
| 4 | 연속 판 대기열 3순위 (지난 데일리 개방) | 5부서 | 2027-01-04 |
| 5 | GD 크기·이벤트 요구 원문 | M1 또는 3팀 | Poki 거절 시 |

## 부록 A. 웹 출처 (열람 2026-12-08)

| ID | 내용 | URL | 확인 |
|---|---|---|---|
| W-P3 | Poki 요구사항 (10초·이벤트 규칙·외부 요청·localStorage) | https://developers.poki.com/guide/requirements-quality | [확인: 열람] |
| W-P5 | Poki SDK 개요 (호출 순서) | https://developers.poki.com/guide/sdk-overview | [확인: 열람] |
| CG-T | CG 기술 요구 (50·20 MB, 20초) | https://docs.crazygames.com/requirements/technical/ | [확인: 열람] |
| CG-G | CG game 모듈 | https://docs.crazygames.com/sdk/game/ | [확인: 열람] |
| CG-A | CG 광고 콜백 | https://docs.crazygames.com/sdk/video-ads/ | [확인: 열람] |
| CG-D | CG Data 모듈 (1 MB) | https://docs.crazygames.com/sdk/data/ | [확인: 열람] |
| GD-1 | GD SDK 구현 위키 | https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation | [확인: 검색 요약] |
| M1 | MDN 저장 한도 (5 MiB, QuotaExceededError) | https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria | [확인: 열람] |
| L1 | Lighthouse 감속 기본값 | https://github.com/GoogleChrome/lighthouse/blob/main/docs/throttling.md | [확인: 열람] |
| T1 | TTI 5초 권장 | https://web.dev/articles/tti | [확인: 열람] |
| A01 | Apple 심사 지침 4.2 | https://developer.apple.com/app-store/review/guidelines/ | 3팀 [확인-원문], 이 문서 미열람 |

## 부록 B. 실행 기록

```text
명령: node -e (zlib.gzipSync level 9, 작업 폴더 docs/80_gameplay)
overpaint-engine.js 30310 → 9249 / symbols.js 2445 → 1359
daily_2027.json 110036 → 17382 / campaign_v1.json 17241 → 3219
overpaint-order.html 73269 → 22136 / chain-bloom-e00.html 17503 → 6599
D2027-01-04 ahaOf = {"color":"R","cells":[[4,3],[4,4]],"rule":"마지막 확정"}
ahaOf 365판 = 85 ms (Node v24.11.1)
```
