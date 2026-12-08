# 덧칠 순서+ 테스트 전략 (6부서 팀장 3 확정본)

> 결론: JS 엔진 = 기준 구현, 테스트 = node 내장 러너 4종 (TDD 단위 / JSON 벡터 / 생성기 속성 P1~P8 / 360px 화면 검사), 157 테스트 = 그대로 58 · 수정 23 · 폐기 76
> 팀장 확정: Kotlin `commonTest` 열 = **폐기** (ADR-01·ADR-03 "KMP 미채택" → ADR-05 되돌림 조건 3 발동). JSON 벡터는 유지 (Python 생성기 ↔ JS 엔진 교차 검산 + 향후 재검토 대비)
> 원자료: `members/test-and-build.md` (M4) 1~8·12·13장. 빌드·배포·포털 점검표 = `build-and-deploy.md`

- 작성: 2026-12-08 / 대상: 8팀(구현), 부서장, 검수팀
- 팀장 정정
  1) 아래 본문의 "Kotlin `commonTest`"·"node 와 Kotlin 둘 다" 표현 = 참고 기록. 실행 대상 = node 만
  2) 실행 명령 = `node --test "docs/80_gameplay/prototypes/tests/*.test.js"` (폴더 인자 금지, 2장)
  3) InkGrid 반례 4건 → node 음성 테스트 1파일 추가 (`members/inkgrid-kmp-reuse-audit.md` 4장, ADR-03)
  4) 팀장 재실행 [확인: 실행 2026-12-08]: 덧칠 5파일 `tests 76 / pass 76 / fail 0 / duration_ms 2170.8`

## 목차

1. 결론 요약
2. 스파이크 실측
3. 테스트 전략 개요 (4종)
4. TDD 절차
5. 157 테스트 파일별 이식표
6. 언어 중립 테스트 벡터
7. 생성기 속성 테스트·난수
8. 화면 검사
9. 측정 못 한 지점
- ADR = `adr/ADR-05-testing.md`

## 1. 결론 요약

| # | 결론 | 근거 절 |
|:---:|---|---|
| 1 | 기존 157 테스트 실행: 157 통과 / 0 실패, 20.7초 (glob 명령). 폴더 인자 명령은 실패 | 2.1 |
| 2 | 이식: 그대로 58 / 수정 23 / 폐기 76 (C1 32 + V7 41 + C1 화면 3) | 5 |
| 3 | 벡터 공유 대상 = 엔진 단위 55건 (규칙 29 + 풀이기 21 + 클리어 3 + 재시험 2) | 5.3, 6 |
| 4 | 생성기 속성 테스트 8종 (P1~P8), 난수 = mulberry32 자체 구현 (Kotlin 표준 `Random(seed)` 사용 금지) | 7 |
| 5 | 화면 검사 = DOM 대역(설치 0) + Edge 헤드리스 360px iframe 캡처 (기존 설치본, 2회 해시 동일) | 8 |
| 6 | 호스팅: G2 = 없음 (계정 0), G3 이후 필요 시 Cloudflare Pages (정적 요청 무제한) → 계정 = 메인 승인 | 10 |
| 7 | ADR-T1: "JS 엔진 = 기준 구현, JSON 벡터 = 계약" 결정, KMP 실패 시 TS 단일 경로로 벡터 그대로 유지 | 12 |

## 2. 스파이크 실측 (실행 출력 인용)

### 2.1 node 테스트 전체 실행

- 작업 폴더: `C:\Project\UmanIdea` / 설치·`npm install` 0건 / 원본 테스트 수정 0건
- 실행일: 2026-12-08

1) 지시된 폴더 인자 형태 → **실패** (테스트 문제 아님, 러너 인자 해석 문제)

```text
$ node --test docs/80_gameplay/prototypes/tests/
Error: Cannot find module 'C:\Project\UmanIdea\docs\80_gameplay\prototypes\tests'
    code: 'MODULE_NOT_FOUND'
ℹ pass 0
ℹ fail 1
ℹ duration_ms 50.9154
```

- [확인: 실행] 8팀 문서 기록과 일치: "폴더 인자 … Node v24.11.1 에서 모듈로 읽혀 실패 → 위 명령으로 고정" (`docs/80_gameplay/01_core-rules-spec.md` 11장 끝)
- Node 공식 문서: 명령행 인자 = glob 패턴, 폴더 인자 언급 없음 [확인: https://nodejs.org/api/test.html "Running tests from the command line", 2026-12-08 열람]

2) glob 형태 → **157 통과 / 0 실패**

```text
$ time node --test "docs/80_gameplay/prototypes/tests/*.test.js"
✔ RT2 X1 E7b 연습: 안개 칸 3개, 안개 칸을 원판 내용으로 채우면 바탕 판과 같음 (0.2575ms)
ℹ tests 157
ℹ suites 0
ℹ pass 157
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 20717.2205

real	0m20.815s
```

- [확인: 실행] 기준값 "8팀 테스트 157 통과 / 0 실패" 와 일치 (`baseline-values.md` 4장)
- 소요 20.7초 = 8팀 기록 범위 "20~60초 (환경 따라)" 안 (`01_core-rules-spec.md` 11장) → 참고 크기, 판정은 건수로만

### 2.2 파일별 실행 (건수·소요)

- 명령: 파일마다 `node --test <파일>` 실행 + 셸 시계로 소요 측정 [확인: 실행 2026-12-08]
- 건수 = `ℹ tests` 출력값 / `test(` 줄 수 집계와 일치 (합계 157)

| 파일 | 대상 | 테스트(건) | 통과(건) | 소요(ms) |
|---|---|---:|---:|---:|
| `overpaint-rules.test.js` | 덧칠 규칙·상태 전이 | 29 | 29 | 2,240 |
| `overpaint-solver.test.js` | 덧칠 풀이기·힌트·판 목록 | 21 | 21 | 372 |
| `overpaint-html.test.js` | 덧칠 HTML 정적 점검 | 13 | 13 | 234 |
| `overpaint-clear.test.js` | 클리어 순간 CM1~CM11 | 11 | 11 | 283 |
| `proto-dom.test.js` | DOM 대역 화면 동작 | 8 | 8 | 278 |
| `retest-boards.test.js` | 재시험 판 독립 검산 | 2 | 2 | 264 |
| `dye-rules.test.js` | C1 염색 규칙 | 21 | 21 | 267 |
| `dye-html.test.js` | C1 HTML 점검 | 7 | 7 | 225 |
| `dye-sim.test.js` | C1 봇 모의 | 4 | 4 | 20,844 |
| `mix-rules.test.js` | V7 규칙 | 16 | 16 | 234 |
| `mix-solver.test.js` | V7 풀이기·생성기 | 14 | 14 | 394 |
| `mix-html.test.js` | V7 HTML 점검 | 11 | 11 | 250 |
| 합계 | 12개 파일 (+ 보조 `_dom-double.js`) | **157** | **157** | - |

- 파일 수 주의: 지시문 "11개 파일" ↔ 실제 `*.test.js` **12개** + 보조 1개 [확인: `ls`]. 2026-12-06 메인 기록 "11개 파일 145" 이후 파일 1개·테스트 12건 추가 (`commander-decisions.md` 2026-12-06 행, `01_core-rules-spec.md` 11장 "검수 3회차 추가 12건")
- 소요 편중: `dye-sim` 1개 = 20.8초 (전체의 대부분) → 폐기 대상 (5장) → 이식 뒤 예상 전체 ≈ 5초 [추정: 위 표 나머지 11개 합 5.0초]

### 2.3 Python 생성기·모의 테스트

| 명령 | 출력 끝줄 (인용) | 실측 소요 |
|---|---|---:|
| `python docs/80_gameplay/tools/gen_test.py` | `Ran 11 tests in 10.652s` / `OK (skipped=1)` | 10.9초 |
| `python docs/80_gameplay/tools/sim_test.py` | `Ran 35 tests in 0.703s` / `OK` | 0.9초 |

- [확인: 실행 2026-12-08] 파일 쓰기 코드 0건 확인 후 실행 (`grep "open(…w" / write(` 0건), 두 파일 모두 `sys.dont_write_bytecode = True`
- skipped 1 = "깊이 2 사례 미발견" (`02_generator-and-difficulty.md` 11장 표 `gen_test.py` 행)

### 2.4 화면 캡처 스파이크 (기존 설치 Edge, 설치 0건)

| # | 명령 요지 | 결과 |
|:---:|---|---|
| 1 | `msedge --headless=new --window-size=360,800 --screenshot=… overpaint-order.html` | PNG 360×800 생성, **오른쪽 잘림** (다음 판 버튼·포기 버튼 가려짐) |
| 2 | `--window-size=600,800` + 360px `<iframe>` 감싼 하네스 페이지 | 잘림 없음, 360px 배치 정상 (다음 판 ▶·포기·안내 문장 전부 보임) |
| 3 | 2번 재실행 → `sha256sum` 비교 | 두 PNG 해시 앞 16자 `a681e9b27eaeefb5` **동일**, 1회 827ms |

- [확인: 실행·이미지 열람 2026-12-08] Edge 경로 `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe` (기존 설치본, Windows 기본)
- 1번 잘림 원인: 헤드리스 창 최소 폭 제약으로 배치 폭 > 360 [미확인: 공식 문서 미열람] → 실제 결함 아님 근거 = 2번 하네스 정상 + 메인 2026-12-07 내장 브라우저 360px 정상 기록 (`commander-decisions.md`)
- 결론: 360px 캡처는 **iframe 하네스 방식**으로 고정 (8장)
- 캡처 파일: 스크래치 폴더 (프로젝트 밖, 보존 안 함)

## 3. 테스트 전략 개요 (4종)

| # | 종류 | 도구 | 대상 | 실행 명령 | 실행 시점 |
|:---:|---|---|---|---|---|
| 1 | TDD 단위 테스트 | node 내장 `node:test` | 규칙 엔진, 풀이기, 클리어 순간 함수 | `node --test "tests/**/*.test.js"` | 저장마다·커밋 전 |
| 2 | 공용 벡터 테스트 | node + Kotlin `commonTest` | 엔진 단위 55건 → JSON 벡터 | node: 위와 같음 / Kotlin: `jsTest` [미확인: Gradle 미실행] | 커밋 전·빌드 |
| 3 | 생성기 속성 테스트 | Python `unittest` (현행) / 이식 시 node | 판 묶음 전 판 | `python tools/gen_test.py` + 묶음 재판정 | 묶음 생성 직후 |
| 4 | 화면 검사 | DOM 대역 + Edge 헤드리스 캡처 | 360px 배치, 클리어 연출 | `node --test` (DOM) + 캡처 스크립트 | 빌드 후·동결 전 |

- 범위 밖: GA4·D1 DB 순위표 = 폐기 항목 → 테스트 대상 아님 (`85_strategy/03_strategy-verdict.md` 5장 6부서 행)
- 포털 SDK: 원격 스크립트 로드 = 메인→사용자 승인 대기 (`03_strategy-verdict.md` 7장 #4) → 테스트는 **가짜 SDK 대역**만 사용, 원격 로드 0건
- InkGrid 교훈: 테스트 103케이스 전부 JVM 단위, 화면 테스트 0 → "GREEN = 완료" 가 문제를 못 잡음 (`inkgrid-analysis.md` 4.7 Q1·Q2) → 4번 화면 검사를 완료 조건에 포함

## 4. TDD 절차 (node 내장 러너)

### 4.1 한 사이클

```mermaid
flowchart LR
    A([명세 조항 선택]) --> B[테스트 작성]
    B --> C{실행 결과 실패?}
    C -->|아니오| B2[단언 강화 또는 조항 재확인]
    B2 --> B
    C -->|예 = 빨강| D[최소 구현]
    D --> E{전체 통과?}
    E -->|아니오| D
    E -->|예 = 초록| F[정리: 중복 제거·이름]
    F --> G{전체 통과 유지?}
    G -->|예| H([커밋 + 실패 기록 보존])
    G -->|아니오| F
```

### 4.2 규칙

1) 테스트 이름 = 명세 조항 번호 접두어 (예: `R4`, `CM3`, `P1`) → 조항 ↔ 테스트 1:1 추적
2) 빨강 기록 필수: "0 / N 실패" 출력을 작업 기록에 인용 (8팀 선례: CM1~CM10 "0 / 10 실패 확인 → 구현 → 통과", `01_core-rules-spec.md` 11장)
3) 단언 검증: 새 단언은 기대값 뒤바꾼 사본에서 실패 1건 확인 후 원복 (8팀 CM5 선례, 같은 절)
4) 의존성 0: `node:test`, `node:assert/strict`, `node:fs`, `node:vm` 만 사용 (현행 12개 파일과 같음 [확인: 각 파일 `require` 줄])
5) 고정 명령: `node --test "<폴더>/*.test.js"` (폴더 인자 금지, 2.1)
6) 판정 = 건수 (통과·실패), 소요 시간 = 참고 크기
7) 완료 조건 ≠ "초록": 초록 + 화면 검사(8장) + 검수팀 통과 (CLAUDE.md 1장 4)

### 4.3 덧칠+ 신규 명세 → 첫 빨강 목록

| 순서 | 테스트 | 명세 | 기대 첫 결과 |
|:---:|---|---|---|
| 1 | T1 `aha_trace` ↔ `solve_noguess` 6값 일치 (고정 26판 + 사양별 200판) | `02_generator-and-difficulty.md` 12.2 | 실패 (함수 없음) |
| 2 | T2 수율이 1팀 값 95% 구간 안 | 같음 | 실패 |
| 3 | T3 Python `aha_color` ↔ JS `ahaOf` 13판 일치 | 같음 + 12.3 | 실패 (필드 없음) |
| 4 | T4 묶음 전 판 조건 재판정 위반 0 | 같음 | 실패 (묶음 미생성) |

- 착수 조건: E0-0 통과 + G0 IP-08 완료 (D6, D12-9) → 12.5 1번 "E0-0 통과 + 1일"

## 5. 157 테스트 파일별 이식표

### 5.1 판정 기준

| 판정 | 정의 |
|---|---|
| 그대로 | 출하 엔진·자료에 그대로 적용, 코드 수정 0 (경로만 변경 가능) |
| 수정 | 단언 의도 유지, 프로토타입 단일 HTML·화면 id·판 목록 의존부 교체 |
| 폐기 | 대상 게임 제외·폐기(D4: C1 제외, V7 폐기) → 실행 목록에서 제거, 원본은 보존 |

### 5.2 파일별 표

| 파일 | 건수 | 그대로 | 수정 | 폐기 | 사유 |
|---|---:|---:|---:|---:|---|
| `overpaint-rules.test.js` | 29 | 29 | 0 | 0 | R1~R11 규칙·전이 = 출하 엔진 계약 그대로 |
| `overpaint-solver.test.js` | 21 | 18 | 3 | 0 | S7 ×3 = 프로토타입 13판 전용 → 덧칠+ 판 교체(12.5 #4) 뒤 판 목록 재지정 |
| `overpaint-clear.test.js` | 11 | 3 | 8 | 0 | CM1~CM3 = 엔진 함수 그대로 / CM4~CM11 = 프로토타입 화면 id·CSS 의존 → 새 UI 선택자로 |
| `overpaint-html.test.js` | 13 | 6 | 7 | 0 | 수정 H1·H3·H8(단일 파일 사본 일치 → 번들 해시 일치), H2(외부 주소 0 → 포털 SDK 1건 허용목록), H4·H7·H11(화면 요소 id) / 그대로 H5·H6·H9·H10·H12·H13 |
| `proto-dom.test.js` | 8 | 0 | 5 | 3 | D1~D5 덧칠 화면 = 선택자 교체 / D6~D8 = C1 화면 → 폐기 |
| `retest-boards.test.js` | 2 | 2 | 0 | 0 | 재시험 판 JSON 검산, 실험 자료 유지 |
| `dye-rules.test.js` | 21 | 0 | 0 | 21 | C1 제외 (D4) |
| `dye-html.test.js` | 7 | 0 | 0 | 7 | C1 제외 (D4) |
| `dye-sim.test.js` | 4 | 0 | 0 | 4 | C1 제외 (D4), 실행 시간 20.8초 제거 효과 |
| `mix-rules.test.js` | 16 | 0 | 0 | 16 | V7 폐기 (D4) |
| `mix-solver.test.js` | 14 | 0 | 0 | 14 | V7 폐기 (D4) |
| `mix-html.test.js` | 11 | 0 | 0 | 11 | V7 폐기 (D4), MX-D4 폐기 표시 테스트 포함 |
| 합계 | **157** | **58** | **23** | **76** | 검산 58 + 23 + 76 = 157 |

- 근거: 각 파일 테스트 이름 전수 열람 [확인: `grep "test("` 2026-12-08] / 판정 = M4 판단 [추정: 구현 시 8팀 재확인]
- 폐기 파일에서 **패턴만 재사용**: `dye-rules` R12·R14(시드 재현·행동 기록 재현), R18(상태 JSON 왕복), R19(엔진 DOM·시계·내장 난수 비의존) → 덧칠+ 속성 P5·P6 (7장)
- 연쇄 번짐(대조군, D4): 현행 테스트 0건 [확인: `tests/` 목록] → E0 대조군을 빌드에 넣으면 같은 4종 전략으로 신규 작성, 범위 결정 = M3·M5

### 5.3 공용 벡터 대상 (엔진 단위)

| 출처 | 건수 | 벡터 묶음 이름 (안) |
|---|---:|---|
| `overpaint-rules` R1~R11 | 29 | `rules.paint`, `rules.transition`, `rules.marks`, `rules.diverge`, `rules.grade` |
| `overpaint-solver` S1~S7 | 21 | `solver.unique`, `solver.trace`, `solver.hint`, `solver.fixed26` |
| `overpaint-clear` CM1~CM3 | 3 | `clear.stars`, `clear.aha`, `clear.moment` |
| `retest-boards` RT1~RT2 | 2 | `boards.retest` |
| 합계 | **55** | → Kotlin `commonTest` 이식 경로 (6장) |

- 나머지 26건(그대로 6 HTML + 수정 20 화면) = 화면 코드 = JS 전용 (KMP 여부와 무관, UI는 웹)

### 5.4 Python 테스트 46건 (참고)

| 파일 | 건수 | 판정 | 사유 |
|---|---:|---|---|
| `tools/gen_test.py` | 11 | 그대로 | 생성기 = 빌드 시점 Python 도구 유지 시 (위치 결정 = M3) |
| `tools/sim_test.py` | 35 | 그대로 | 모의 엔진 규칙 검사, 출하 무관 |

- InkGrid 103 테스트·48 케이스 대응 = M2 담당 (K3 일부) → 이 문서는 8팀 157건 측 경로만

## 6. 언어 중립 테스트 벡터 (node ↔ Kotlin `commonTest`)

### 6.1 구조

```mermaid
flowchart LR
    A[JS 엔진 = 기준 구현] --> B[벡터 추출 스크립트]
    B --> C[(vectors/*.json)]
    C --> D[node 벡터 러너]
    C --> E[Gradle 생성 작업: JSON → Kotlin 상수]
    E --> F[Kotlin commonTest]
    D --> G{둘 다 통과?}
    F --> G
    G -->|예| H([빌드 진행])
    G -->|아니오| I([빌드 중단])
```

### 6.2 벡터 형식 (안)

- 위치: `vectors/overpaint/v1/<묶음>.json` / 인코딩 UTF-8 / 좌표 = 0부터 (엔진 표기)
- 판 표기 = `overpaint-boards-v1` 의 `target` 문자열 (`n×n` 글자, 빈칸 `.`) 그대로 재사용 [확인: `boards/daily_2027.json` 첫 판 열람]

```json
{
  "schema": "overpaint-vectors-v1",
  "suite": "rules.paint",
  "source": "overpaint-rules.test.js R2",
  "cases": [
    {
      "id": "paint-p3",
      "fn": "paint",
      "in": { "n": 4, "drops": [["G",3,0],["R",1,1],["B",2,2]] },
      "out": { "grid": ".R..RRB.GBBBGGB." }
    },
    {
      "id": "aha-p3",
      "fn": "ahaOf",
      "in": { "n": 4, "target": ".R..RRB.GBBBGGB." },
      "out": { "color": "G", "cells": [[2,0],[3,0],[3,1]], "rule": "마지막 확정" }
    }
  ]
}
```

- 위 두 `out` = 현행 JS 엔진 실제 출력 [확인: 실행 `E.paint(4, …)`, `E.ahaOf(LEVELS[2])` 2026-12-08] / 판 = `LEVELS[2]` "연습 3: 세 방울" (`answer` 1부터 표기 → 0부터 변환)
- 상태 전이 벡터: `in` = 초기 상태 + 행동 목록, `out` = 단계별 `phase`·`s`·`n`·`marks` → 순수 자료(JSON 왕복 가능, R8 직렬화 테스트로 보장)

### 6.3 공유 방식

| 단계 | node | Kotlin `commonTest` |
|---|---|---|
| 읽기 | `fs.readFileSync` + `JSON.parse` | `commonTest` 는 파일 입출력 없음 → 빌드 시 JSON → `Vectors.kt` 문자열 상수 생성 [미확인: Gradle 미실행] |
| 해석 | 내장 JSON | `kotlinx.serialization` 또는 자체 최소 해석기 [미확인: 의존 추가 여부 M2·M3 결정] |
| 실행 | 벡터 러너 1개 (`fn` 이름 → 엔진 함수 표) | 같은 구조 `when (fn)` |
| 판정 | `assert.deepStrictEqual` | `assertEquals` |
| 기준 | JS 엔진 출력 = 정답 | 차이 1건 = Kotlin 결함으로 간주 |

- 벡터 생성 규칙
  1) 벡터는 JS 엔진에서 **추출 스크립트로만** 생성 (손 수정 금지)
  2) 재생성 시 `sha256` 비교 → 변경 = 명세 변경 PR 에서만 허용
  3) 55건 외 새 규칙 = TDD(4장) 로 JS 테스트 먼저 → 벡터 재추출
- KMP 경로 실패 시 (M2 판정, D6 후 E0-0 통과 뒤 착수): Kotlin 열 삭제, node 열만 유지 → 벡터·테스트 손실 0

## 7. 생성기 속성 테스트·의존성 없는 난수

### 7.1 속성 목록 (묶음 전 판 대상)

| # | 속성 | 판정식 | 현행 근거 |
|:---:|---|---|---|
| P1 | 위치 유일해 | 전수 탐색 위치 조합 = 1 | `overpaint-solver` S2, `gen_test.py` Rejects |
| P2 | 무추측 풀이 | 허용 추론(깊이 ≤ 1)으로 전 색 확정 | S4, S5 |
| P3 | 정답 재현 | 정답 순서 낙하 결과 = `target` | S5, RT1, `sim_test` 40 |
| P4 | 요일 조건 need | 월~목 `need ≥ 1`, 금·토 `need ≥ 1`(+토 층 ≥ 4), 일 `need ≥ 2` | `02_…` 12.1 / 기준값 4장 "생성 조건" |
| P5 | 덧칠+ 금~일 조건 | `keystone = 1` ∧ `guess ≥ 3` | `02_…` 12.2 안B' |
| P6 | aha 필드 재판정 | 묶음 `aha_color`·`aha_cells`·`aha_rule` = JS `ahaOf(target)` 재계산값 | `02_…` 12.3, T3 |
| P7 | 시드 재현성 | 같은 시드·같은 사양 → 바이트 동일 묶음 (`sha256`) | `02_…` 12.6 "sha256 전부 OK" |
| P8 | 크기·형식 | 월·화 5×5·방울 5, 수·목 6×6·6, 금~일 5×5·6, `S` 값 = 12.1 표 | 기준값 4장, `02_…` 12.1 |

- 적용 범위: G2 덧칠+ 빌드 묶음에만 (E0-0 자극물 a2 = 방울 4 그대로, D12-11)
- 실행 위치: 묶음 생성 직후 1회 + 출하 번들 검사 1회 (같은 JSON 을 node 가 독립 재판정 → Python·JS 이중 구현 교차 검산, RT1 방식)

### 7.2 난수 방식

| 안 | 내용 | 언어 간 같은 수열 | 판정 |
|---|---|:---:|---|
| Python `random` (현행 생성기) | 메르센 트위스터 | 아니오 (Python 전용) | 빌드 시점 생성 유지 시 허용 |
| Kotlin `Random(seed)` | 표준 라이브러리 | 아니오 | **금지**: "같은 Kotlin 런타임 버전 안에서만" 같은 수열, 향후 알고리즘 변경 가능 [확인: https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.random/-random.html 2026-12-08 열람] |
| mulberry32 자체 구현 | 32비트 정수 연산 8줄 | 예 [추정: JS `Math.imul`·`>>>` ↔ Kotlin `Int` 곱 overflow·`ushr` 동치] | **채택** (실행 시점 생성이 필요할 때) |

- 현행 JS 구현 존재: `engine/mix-engine.js` `rng(seed)` 258행, `engine/dye-engine.js` 34행 [확인: 열람]
- 교차 벡터 (언어 간 동치 검증용): `rng(1)` 앞 3값 = `0.6270739405881613`, `0.002735721180215478`, `0.5274470399599522` [확인: 실행 `node -e` 2026-12-08] → `vectors/rng/mulberry32.json` 에 시드 5개 × 앞 10값 고정, Kotlin 은 `UInt` 결과 정수로 비교 (부동소수 나눗셈 오차 회피)
- 현행 묶음 `seed` 필드 (예 `20262029`) = Python 시드 → 언어 간 재현 아님 → 언어 간 계약은 **판 결과 JSON** (P7은 Python 내부 재현)
- 생성기 위치(빌드 시점 vs 실행 시점) = M3 결정 (A4) → 이 절은 두 경우 모두 지원

## 8. 화면 검사 (360px 캡처, 클리어 연출 CM1~CM10)

### 8.1 360px 캡처 비교 (설치 0)

1) 하네스 페이지: `<iframe style="width:360px;height:800px" src="<빌드 index.html>">` (2.4 #2)
2) 캡처: 기존 Edge `--headless=new --window-size=600,800 --screenshot=<png>` (1회 827ms)
3) 비교 1단계: `sha256` 기준 캡처와 동일 여부 (같은 기기 2회 동일 [확인: 2.4 #3])
4) 비교 2단계 (해시 불일치 시): Python 표준 라이브러리 `zlib`·`struct` PNG 해독 → 화소 차이 비율 [미확인: 스크립트 미작성, 임계값 미정 → 구현 시 측정]
5) 사람 확인: 불일치 PNG 2장 나란히 → 소유자·검수자 판정

- 한계: 첫 화면만 캡처 (헤드리스 `--screenshot` = 로드 직후 1장) → 클리어 순간 같은 상태 화면은 8.2 경로
- 기기 차이: 글꼴·안티앨리어싱 → 기준 캡처는 기기별 보관 [추정]

### 8.2 클리어 연출 CM1~CM10 확인 방법

> 구 이름 C1~C10 = 현 CM1~CM10 (`01_core-rules-spec.md` 처음·11장, 컨셉명 C1 과 혼동 방지)

| 테스트 | 확인 내용 | 방법 | 설치 |
|---|---|---|:---:|
| CM1 | 별: 되감기 0 = 3, 1 = 2, ≥ 2 = 1 | 엔진 단위 (벡터 `clear.stars`) | 0 |
| CM2 | 열쇠 방울 `ahaOf` | 엔진 단위 (벡터 `clear.aha`) | 0 |
| CM3 | `clearMoment` 순서·음 높이 단조·2초 이내 | 엔진 단위 (벡터 `clear.moment`) | 0 |
| CM4 | 재번짐 단계별 방울 1개 → 열쇠 강조 + 별 문구 | DOM 대역 (`_dom-double.js`, 가짜 타이머) | 0 |
| CM5 | 상승음 발진기 수·주파수·시작 시각 | DOM 대역 + 가짜 Web Audio | 0 |
| CM6 | 되감기 1번 뒤 별 2, 오디오 없는 환경 무오류 | DOM 대역 | 0 |
| CM7 | 재번짐 중 이동 → 타이머 정리 | DOM 대역 | 0 |
| CM8 | 360px 다음 판 버튼 고정 (759px 이하 `position: fixed`) | CSS 규칙 정적 검사 + 8.1 캡처 | 0 |
| CM9 | 시험용 버튼 `?debug=1` 에서만 표시 | DOM 대역 + 캡처 2장 (주소 인자 유무) | 0 |
| CM10 | 움직임 줄이기 → 단계 생략, 소리 유지 | DOM 대역 (`matchMedia` 대역) | 0 |

- 움직이는 연출 실제 화면 (재번짐 진행·소리): 헤드리스 스크립트 조작 = CDP·Playwright 필요 [미확인: 설치 필요 → 미사용]
- 대체 경로: 에이전트 내장 브라우저 + `tools/playthrough/overpaint.js` 완주 드라이버 (페이지 안 실행, 설치 0) [확인: 파일 열람] → 메인 2026-12-07 360px 확인 선례 (`commander-decisions.md`)
- 사람 확인: E0 1차 (2027-02-23 ~ 2027-03-09, 동결본) 관찰 기록 → 화면 검사의 최종 근거

## 9. 설치·계정이 필요해 측정 못 한 지점

| # | 지점 | 필요한 것 | 처리 |
|:---:|---|---|---|
| 1 | Kotlin `commonTest` 벡터 실행 | Gradle·Kotlin 툴체인 (Gradle 래퍼 실행 금지) | [미확인] 6.3, 공식 근거 = M2 |
| 2 | 움직이는 클리어 연출 헤드리스 자동 조작 | CDP 클라이언트·Playwright | [미확인] 8.2 대체 경로 |
| 3 | 저사양 Android 360px 실기기 로딩 시간 | 실기기 | [미확인] 11.1 #2 |
| 4 | Safari 동작 | macOS·iOS 기기 | [미확인] 11.2 #5 |
| 5 | 포털 SDK 실제 동작 | 원격 스크립트 로드 승인 | 승인 대기 (`03_strategy-verdict.md` 7장 #4), 가짜 SDK 만 사용 |
| 6 | GD 대시보드 Checklist 원문 | GD 계정 | [미확인] 11.3 #4 |
| 7 | 호스팅 실제 배포 | 호스팅 계정 | G2 불필요 결정 (10.2) |

- 이번 작업 보안 기록: 설치 0, `npm install` 0, 다운로드 0, 계정 0, 커넥터 0, 원본 테스트 수정 0, InkGrid 접근 0 / 웹 열람 8건 + 검색 2회 (15장)
- Edge 헤드리스 실행 = 기존 설치본 실행 (신규 설치 아님), 프로필 = 스크래치 폴더, 외부 주소 0 페이지(H2) 대상
