# InkGrid 재사용 판정 + 테스트 전략 (설계 부서 lead-2, 팀원 m4)

> 목적: InkGrid Kotlin 코어 재사용 여부 판정 + 본 구현 TDD(테스트 주도 개발) 전략 + ADR 2건 초안
> 결론 1: InkGrid 코드 재사용 = **아니오** (이식 0줄, 설계 참고 3건만, 선택 시 2.5 h [추정])
> 결론 2: 시제품 테스트 157건 → 이전 55 / 재작성 26 / 폐기 76, 실행 명령은 `*.test.js` 글롭 형식 필수
> 작성 2026-12-08 / 독자: 설계 부서장, PRD·ADR 문서팀, 검수팀

## 목차

1. 결론 요약
2. 시제품 테스트 실행 결과 (원문 인용)
3. 테스트 파일 13개 분류
4. InkGrid 재사용 대조표·판정
5. 생성기 속성 테스트
6. 화면 검증 (360px, 렌더 명령 스냅샷 + 좌표 히트 테스트)
7. TDD 흐름·로컬 실행 명령
8. ADR 초안 2건
9. 미확인·후속 요청
10. 부록: 근거 파일

---

## 1. 결론 요약

| # | 항목 | 결론 | 근거 수준 |
|:---:|---|---|:---:|
| 1 | InkGrid Kotlin 코어 재사용 | 아니오 (코드·테스트 이식 0, 참고 3건) | [확인] 4장 |
| 2 | 시제품 테스트 157건 | 이전 55 / 재작성 26 / 폐기 76 | [확인] 3장 |
| 3 | 실행 명령 | 폴더 인자 = 실패 1건, 글롭 인자 = 157/0 | [확인] 2장 |
| 4 | 생성기 속성 테스트 | 9개 (P1~P9), mulberry32 시드 반복, 외부 라이브러리 0 | 설계 [미확인: 미구현] |
| 5 | 화면 검증 | 렌더 명령 JSON 스냅샷 + 좌표 히트 테스트 + 360px 수동 체크 10항목 | 설계 [미확인: 미구현] |
| 6 | 스냅샷 도구 | Node 24.11.1 내장 `t.assert.snapshot` 동작 | [확인] 스크래치 시험 1건 |

---

## 2. 시제품 테스트 실행 결과 (원문 인용)

### 2.1 실행 환경

- 작업 폴더: `C:\Project\UmanIdea`
- `node --version` 출력: `v24.11.1` [확인: 2026-12-08 실행]
- 설치·다운로드: 없음
- 실행 전후 `tests/` 폴더 목록 diff: 차이 0 (생성 파일 없음) [확인]
- 출력 보존: 스크래치 `test-out.txt`(폴더 인자), `test-out2.txt`(글롭 인자)

### 2.2 지시 명령 그대로 실행 → 실패

- 명령: `node --test docs/80_gameplay/prototypes/tests/`
- 종료 코드: 1
- 원인: Node 24 가 폴더 인자를 모듈 경로로 해석 → `MODULE_NOT_FOUND`

```text
Error: Cannot find module 'C:\Project\UmanIdea\docs\80_gameplay\prototypes\tests'
...
Node.js v24.11.1
✖ docs\80_gameplay\prototypes\tests (48.9373ms)
ℹ tests 1
ℹ pass 0
ℹ fail 1
```

> 주의: 테스트 결함 아님. `_dom-double.js` 2~4행 주석에 정식 명령이 글롭 형식으로 적혀 있음 [확인]

### 2.3 정식 명령 실행 → 157 통과 / 0 실패

- 명령: `node --test docs/80_gameplay/prototypes/tests/*.test.js` (Git Bash 글롭 확장)
- 종료 코드: 0

```text
✔ RT2 X1 E7b 연습: 안개 칸 3개, 안개 칸을 원판 내용으로 채우면 바탕 판과 같음 (0.2963ms)
ℹ tests 157
ℹ suites 0
ℹ pass 157
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 23065.5188
```

- `baseline-values.md` 4장 "8팀 테스트 157 통과 / 0 실패" 와 일치 [확인]
- 소요 23.1초 중 `dye-sim.test.js` 단독 24.0초 (병렬 실행이라 합계 초과 아님) [확인: 파일별 단독 실행]

---

## 3. 테스트 파일 13개 분류

### 3.1 분류 기준

| 분류 | 정의 |
|---|---|
| 이전 | 본 구현 `tests/` 로 옮김, 단언 유지, 대상 경로만 교체 |
| 재작성 | 의도는 유지, HTML 문자열·DOM 대역 의존 제거 후 새 방식(6장)으로 작성 |
| 폐기 | 대상 게임 모드 폐기(D4: C1 제외·V7 폐기) 또는 단일 HTML 시제품 전용 |

### 3.2 파일별 표 (테스트 수 = `test(` 개수, 합계 157)

| 파일 | 대상 모듈 | 수 | HTML·DOM 의존 | 단독 실행(ms) | 분류 | 사유 |
|---|---|---:|:---:|---:|:---:|---|
| `overpaint-rules.test.js` | `overpaint-engine.js` 규칙 R1~R11 | 29 | 없음 | 3,390 | 이전 | 순수 함수, 핵심 규칙 회귀 기준 |
| `overpaint-solver.test.js` | 같은 엔진 풀이기 S1~S7 | 21 | 없음 (외부 텍스트 1건) | 445 | 이전 | `10_idea/tools/experiment_boards_output.txt` → 본 구현 `fixtures/` 사본으로 고정 |
| `overpaint-clear.test.js` | 클리어 연출 CM1~CM11 | 11 | `_dom-double` + HTML 정규식 | 279 | 이전 3 / 재작성 8 | CM1~3 순수(`starsOf`·`ahaOf`·`clearMoment`), CM4~11 화면 → 렌더 명령 스냅샷 |
| `retest-boards.test.js` | `boards/retest_v1.json` + 엔진 | 2 | 없음 | 271 | 이전 | 판 묶음 검증 → 모든 묶음 JSON 공통 검사로 일반화 |
| `overpaint-html.test.js` | `overpaint-order.html` 정적 검사 H1~H13 | 13 | HTML 문자열 | 256 | 재작성 | 사본 대조(H1·H8) 불요, 원칙 H2(외부 주소 0)·H6(엔진 DOM 0)·H12(대비 3:1)는 빌드 산출물 검사로 |
| `proto-dom.test.js` | 덧칠 D1~D5, 염색 D6~D8 | 8 | `_dom-double` | 314 | 재작성 5 / 폐기 3 | D2 되감기 선택·D3 다시 보기·D4 정답 보기·D5 저장 서명 → 상태·저장 모듈 테스트, D6~8 = C1 |
| `_dom-double.js` | DOM 대역(테스트 아님) | 0 | 자체가 DOM 대역 | - | 폐기 | 본 구현은 렌더러가 명령 목록 반환 → DOM 대역 불요 |
| `dye-rules.test.js` | `dye-engine.js` (C1 염색 주문소) | 21 | 없음 | 247 | 폐기 | D4 C1 제외 |
| `dye-sim.test.js` | C1 봇 시뮬레이션 | 4 | 없음 | 24,038 | 폐기 | D4 C1 제외, 전체 소요의 대부분 |
| `dye-html.test.js` | `dye-orders.html` | 7 | HTML 문자열 | 196 | 폐기 | D4 C1 제외 |
| `mix-rules.test.js` | `mix-engine.js` (V7 단서 편지) | 16 | 없음 | 236 | 폐기 | D4 V7 폐기 |
| `mix-solver.test.js` | V7 유일성·생성기 | 14 | 없음 | 404 | 폐기 | D4 V7 폐기 (시드 반복 방식만 5장에 참고) |
| `mix-html.test.js` | `mix-solo.html` | 11 | HTML 문자열 | 220 | 폐기 | D4 V7 폐기 |

### 3.3 합계

| 분류 | 테스트 수 | 비율(%) |
|---|---:|---:|
| 이전 | 55 (29+21+3+2) | 35.0 |
| 재작성 | 26 (8+13+5) | 16.6 |
| 폐기 | 76 (C1 32 + V7 41 + proto D6~8 3) | 48.4 |
| 합계 | 157 | 100 |

- 이전 후 예상 소요: 약 4.4초 (3,390+445+279+271 ms, 단독 실행 합) [추정: 파일 단위 실측 합]
- 엔진 `symbols.js` (테스트 아님): 색각 기호 단일 원본 → 본 구현 이전 (상태 잠정, E11 전 [미검증])
- 연쇄 번짐(대조군) 전용 테스트: 현재 0건 → 5장 P8 신규 작성 필요 [확인: tests 폴더에 없음]

---

## 4. InkGrid 재사용 대조표·판정

### 4.1 판정 (1줄)

**아니오** — 덧칠 규칙(순서 덮어쓰기·혼합 없음·색당 1개)과 InkGrid 규칙(동시 확산·감산 혼합·같은 색 여러 칸)이 달라 코드·테스트 이식 0줄, 설계 참고 3건(선택 2.5 h [추정])

### 4.2 규모 출처

| 범위 | 줄 수 | 테스트 | 출처 |
|---|---:|---:|---|
| `core-domain` main 전체 | 1,028 | - | [확인] `wc -l` 2026-12-08 (분석서 "약 1,000줄"과 일치) |
| ㄴ `engine` 4파일 | 249 | - | [확인] 같음 |
| ㄴ `model` | 324 | - | [확인] 같음 |
| ㄴ `usecase` 12파일 | 455 | - | [확인] 같음 |
| `core-domain` 테스트 14파일 | - | 48 | [확인] `@Test` 개수, 분석서 3.1 "14파일 48케이스" 일치 |
| 저장소 전체 `*Test.kt` 32파일 | - | 103 | [확인] `@Test` 개수, 분석서 4.7 Q1 일치 |
| `tools/puzzlegen` (main+test) | 1,038 | 4파일 | [확인] `wc -l` (분석서 807줄 = main 기준으로 추정 [미확인: 재계산 안 함]) |

- 근거 문서: `docs/00_foundation/inkgrid-analysis.md` 3.1·3.2·4.7
- InkGrid 폴더: 읽기만 수행, 수정 0

### 4.3 덧칠 규칙과의 핵심 차이

| 항목 | InkGrid | 덧칠 순서+ | 재사용 영향 |
|---|---|---|---|
| 확산 모양 | 십자 팔 ∪ 대각 팔 ∪ 블록 (반경 가변) | 십자 1칸 고정 | 상위 집합이라 기능 과잉, JS `cross()` 이미 존재 |
| 겹침 처리 | 색 혼합 (BASIC 7색 / RATIO 16색) | 나중 잉크가 덮음, 혼합 없음 | 핵심 로직 불일치 |
| 순서 | 없음 (동시) | 낙하 순서가 정답의 일부 | 검증기·생성기 불일치 |
| 색당 위치 | 같은 색 여러 칸 | 색당 1개 (`baseline-values.md` 1장) | 유일성 탐색 불일치 |
| 별 | 풀이 시간·힌트 | 되감기 횟수 (`starsOf`, CM1) | 불일치 |
| 플랫폼 의존 | `java.time` 2파일·`Locale` 1파일 | 웹 JS | 이식 시 교체 필요 |

### 4.4 구성요소별 대조표

| 구성요소 | 줄 | 덧칠 해당 | 처리 | 이식 h | 근거 |
|---|---:|:---:|:---:|---:|---|
| `DiffusionEngine.kt` | 68 | 부분 (십자만) | 불요 | 0 | JS `cross`·`paint`·`layerGrid` 존재, R1·R2 테스트 통과 |
| `ColorMixer.kt` | 86 | 아니오 | 불요 | 0 | 덧칠은 혼합 없음 (R2) |
| `CellVisual.kt` | 64 | 아니오 | 참고만 | 0 | 거리 기반 알파 = 잉크 번짐 연출 기법 참고 (디자인 부서) |
| `SolutionVerifier.kt` | 31 | 부분 (판 비교) | 불요 | 0 | JS `sameGrid`·`feedback` 존재 |
| `model/*` (Puzzle·Geometry 등) | 324 | 아니오 | 불요 | 0 | 판 형식 = `overpaint-boards-v1` (02 문서 12.3) |
| `VerifySolution`·`PlaceInk` | 60 | 아니오 | 불요 | 0 | 재탭 제거 ≠ 되감기 (R6) |
| `ScoreStars` | 30 | 아니오 | 불요 | 0 | 시간 기준 등급 금지 (H5), 되감기 기준 |
| `InterstitialPolicy` | 37 | 아니오 | 불요 | 0 | AdMob 앱 전용, 웹 포털 SDK 가 광고 결정 (D2) |
| `Percentile` | 43 | 아니오 | 불요 | 0 | Firestore 의존, 순위표 범위 밖 (체크리스트 F4) |
| `DailyRules`·`BuildCampaign`·`CheckChapterReward` | 130 | 아니오 | 불요 | 0 | 요일 사양·캠페인 60판 형식이 다름 (02 문서 7·8장) |
| `DailyDateUseCase` | 50 | 부분 | 참고만 | 1.0 | UTC+9 일자 경계 → 데일리 판 번호 계산 발상 [추정] |
| `UpdateStreak`·`StreakReward` | 68 | 미정 | 참고만 | 1.0 | 연속 출석 기능 범위 미결정 [미확인] |
| `UnlockNextUseCase` | 37 | 부분 | 참고만 | 0.5 | 캠페인 순차 해금 규칙 [추정] |
| 테스트 벡터 48건 | - | 아니오 | 불요 | 0 | 혼합·대각·블록 기준값 → 덧칠 기대값과 다름 |
| `tools/puzzlegen` (`Uniqueness` 116줄 포함) | 1,038 | 아니오 | 불요 | 0 | 8팀 `tools/gen_core.py` + JS `solveAll` 이 대체 |
| 합계 | - | - | - | **2.5 (선택)** | 필수 이식 0 h |

- 이식 h 산정: 참고 대상 = 50줄 이하 순수 함수 + JS 재작성 + 테스트 3건 기준 1 h [추정: 근거 = 분석서 3.2 "분량이 작아 며칠 규모" 를 줄 수 비례로 환산]
- 데일리 판 번호 계산은 판 묶음 `daily_2027.json` 사용 시에만 필요 [미확인: 설계 부서 m1~m3 결정]

---

## 5. 생성기 속성 테스트

### 5.1 전제

- 현 생성기 = Python `docs/80_gameplay/tools/gen_core.py` (02 문서 1장) [확인: 문서]
- 본 구현 = JS 생성기 이식 또는 Python 출력 묶음 사용 [미확인: 결정 전]
- 아래 속성은 두 경우 모두 적용: JS 이식 → 생성 결과 검사 / 묶음 사용 → 묶음 JSON 검사
- 단서: 생성 조건 변경(덧칠+) 착수 = E0-0 통과 다음 날 (D6, 02 문서 12장)

### 5.2 속성 목록 (9개)

| # | 속성 | 판정식 | 대상 사양 | 근거 |
|:---:|---|---|---|---|
| P1 | 유일해 | 위치 조합 수 = 1 (`solveAll`) | 전 판 | 02 문서 1장, S2 |
| P2 | need ≥ 1 | `needOrderCount(board) ≥ 1` | 월~목 (덧칠+) | `baseline-values.md` 4장 |
| P3 | 색당 위치 1개 | 정답 색 목록 중복 0, 정답 칸 중복 0, 판 밖 0 | 전 판 | `baseline-values.md` 1장, R3 |
| P4 | 시드 결정성 | 같은 (사양, 시드) 2회 생성 → `JSON.stringify` 동일 | 전 사양 | 02 문서 11장 (sha256 동일 관행) |
| P5 | 생성 조건 | 월·화 n=5·K=5, 수·목 6×6·6, 전 색 노출, cover ≤ 85% | 요일별 | `baseline-values.md` 4장, 02 문서 12.1 |
| P6 | 무추측 풀이 + 재현 | 무추측 풀이기 통과 ∧ 정답 순서 낙하 결과 = 목표판 | 전 판 | S5·S7, 01 문서 5장 |
| P7 | 금~일 깨달음 조건 | `keystone` = 1 ∧ `guess` ≥ 3 | 금·토·일 | `baseline-values.md` 4장, 02 문서 12.2 |
| P8 | 연쇄 번짐 불변식 | 알당 터짐 ≤ 1, 연쇄 단계 ≤ 알 수, 종료, 같은 탭 → 같은 결과 | 대조군 모드 | `chain-bloom.html` 규칙 문구 [확인: 열람] |
| P9 | Python ↔ JS 교차 | 같은 시드 → 같은 판 / `aha_color` = `ahaOf().color` | 26판 + 사양별 200판 | 02 문서 12.2 T1·T3 |

- P8 단서: 연쇄 번짐 규칙 원본 = 1팀 샘플 HTML, 규칙 명세 문서 없음 → 명세 확정 후 판정식 확정 [미확인]

### 5.3 시드 반복 방식 (외부 라이브러리 0)

1) 난수 = mulberry32 (시제품 `mix-engine.js` `rng(seed)`, `dye-engine.js` `hash32` 와 같은 계열) [확인: 코드]
2) 시드 목록 = 고정 기준 시드 + 0..N−1 (기본 N = 20)
3) 확장 실행 = 환경 변수 `PROP_N=200` → 같은 테스트로 표본 확대
4) 실패 시 = 메시지에 `(사양, 시드)` 출력 → 그 시드로 단독 재현
5) 실패 시드 = `fixtures/regression-seeds.json` 에 추가 → 이후 상시 검사

```js
// tests/generator.property.test.js (초안, API 이름 = 예정 [미확인])
const test = require('node:test');
const assert = require('node:assert/strict');
const G = require('../src/generator.js');
const E = require('../src/overpaint-engine.js');

const BASE = 20261204;                         // 1팀·8팀 기준 시드
const N = Number(process.env.PROP_N || 20);
const SPECS = { mon: { n: 5, K: 5, need: 1 }, wed: { n: 6, K: 6, need: 1 } };

for (const [day, spec] of Object.entries(SPECS)) {
  test(`P1~P5 ${day} 시드 ${N}개`, () => {
    for (let i = 0; i < N; i++) {
      const seed = BASE + i, tag = `${day} seed=${seed}`;
      const b = G.generate({ ...spec, seed });
      assert.equal(E.solveAll(b).length, 1, `P1 ${tag}`);
      assert.ok(E.needOrderCount(b) >= spec.need, `P2 ${tag}`);
      const cols = b.answer.map(d => d.color), cells = b.answer.map(d => d.r * b.n + d.c);
      assert.equal(new Set(cols).size, cols.length, `P3 색 ${tag}`);
      assert.equal(new Set(cells).size, cells.length, `P3 칸 ${tag}`);
      assert.equal(JSON.stringify(G.generate({ ...spec, seed })), JSON.stringify(b), `P4 ${tag}`);
      assert.equal(b.n, spec.n, `P5 ${tag}`); assert.equal(b.K, spec.K, `P5 ${tag}`);
    }
  });
}
```

### 5.4 실행 비용 추정

| 사양 | 판/초 (1팀 값) | 시드 20개 | 시드 200개 |
|---|---:|---:|---:|
| 월·화 5×5·5 | 144.4 | 0.14초 | 1.4초 |
| 수·목 6×6·6 | 84.2 | 0.24초 | 2.4초 |
| 토 (최저) | 7.2 | 2.8초 | 27.8초 |

- 출처: 02 문서 12.1 표 (1팀 `members/06_aha-generator.md` 값, Python 기준) → JS 값 [미확인]
- 기본 실행 = 시드 20개 (전 사양 합 약 5초 [추정]), 확장 200개 = 수동

---

## 6. 화면 검증 (360px, 렌더 명령 스냅샷 + 좌표 히트 테스트)

### 6.1 방식

```mermaid
flowchart LR
    A([상태 + 화면 크기]) --> B[레이아웃 계산]
    B --> C[렌더 명령 목록]
    C --> D[스냅샷 비교]
    B --> E[좌표 → 칸 히트 테스트]
    C --> F[Canvas 그리기]
    F --> G([수동 확인 360px])
```

| 층 | 검사 | 도구 | 자동 |
|---|---|---|:---:|
| 레이아웃 | 360×640 에서 칸 크기·여백·버튼 위치 수치 | `node:test` 단언 | 예 |
| 렌더 명령 | `[{op, x, y, w, h, fill, glyph}]` JSON 스냅샷 | `t.assert.snapshot` (Node 24 내장) | 예 |
| 히트 테스트 | 좌표 (x, y) → 칸 (r, c) 또는 버튼 id | 순수 함수 단언 | 예 |
| 픽셀 | 실제 색·번짐 연출 | 사람 눈 (6.3) | 아니오 |

- 원칙: 렌더러 = `render(state, viewport) → commands[]` 순수 함수, Canvas 호출은 명령 실행기 1곳
- 픽셀 비교 미채택 사유: 브라우저·글꼴별 안티앨리어싱 차이, 헤드리스 브라우저 설치 필요 (보안 4장 설치 금지)
- 스냅샷 갱신: `node --test --test-update-snapshots tests/render/` → 갱신 diff 는 사람 검토 후 반영
- 내장 스냅샷 동작: Node 24.11.1 에서 플래그 없이 `t.assert.snapshot` 통과 1건 [확인: 스크래치 시험]

### 6.2 자동 검사 항목 (시제품 재작성 대상 포함)

| # | 검사 | 기준 | 출처 |
|:---:|---|---|---|
| V1 | 360px 판 전체 표시 | 6×6 판 오른쪽 끝 x ≤ 360 − 여백 | 체크리스트 D3 |
| V2 | 칸 최소 크기 | 칸 한 변 ≥ 44px [미확인: UI/UX 부서 기준값 대기] | WCAG 2.5.5 관행 |
| V3 | 히트 테스트 | 칸 중심·네 모서리 내측 1px → 같은 칸, 칸 경계 밖 → null | 신규 |
| V4 | 다음 판 버튼 고정 | 폭 ≤ 759px 에서 하단 고정, 본문과 겹침 0 | CM8 |
| V5 | 기호 대비 | 칸 색 6종 위 기호 대비 ≥ 3:1 | H12, WCAG 1.4.11 |
| V6 | 색 외 구분 | 모든 색 칸 명령에 `glyph` 존재 | H10, `symbols.js` |
| V7 | 불일치 표식 | 판정 뒤에만 표식 명령 존재, 진행 중 0 | R9 |
| V8 | 움직임 줄이기 | 설정 시 재번짐 단계 명령 0, 결과 명령만 | CM10 |
| V9 | 외부 주소 | 빌드 산출물 http·https·`//` 자원 0 | H2 |

### 6.3 수동 확인 절차 (360px)

1) 브라우저 개발자 도구 → 기기 모드 360×640 (설치 없음)
2) 연습 판 1개 진행: 낙하 3회 → 되감기 1회 → 성공
3) 6×6 판 1개 열기: 가로 스크롤 유무 확인
4) 목표판 크게 보기 → 원래 크기 복귀
5) 실패 → 정답 보기 → 재도전
6) 기기 설정 "동작 줄이기" 켜고 성공 연출 확인
7) 확인 기록 = 화면 캡처 4장 (`docs/90_review/` 해당 회차 폴더) + 체크 표

### 6.4 실패 기준

| # | 실패 조건 | 처리 |
|:---:|---|---|
| X1 | 자동 검사 V1~V9 중 1건 실패 | 병합 금지 |
| X2 | 스냅샷 diff 가 의도 변경 아닌데 발생 | 원인 수정 후 재실행 |
| X3 | 360px 가로 스크롤 발생 | 실패 |
| X4 | 탭 위치 ≠ 반응 칸 (수동 10회 중 1회 이상) | 실패 |
| X5 | 버튼·판 겹침, 글자 잘림 1건 이상 | 실패 |
| X6 | 화면 캡처 누락 | 완료 처리 금지 (CLAUDE.md 1장 4)) |

---

## 7. TDD 흐름·로컬 실행 명령

### 7.1 흐름

```mermaid
flowchart LR
    A([명세 1항목]) --> B[빨강: 실패 테스트 작성]
    B --> C{실행 결과 실패}
    C -->|아니오| B
    C -->|예| D[초록: 최소 구현]
    D --> E{전체 통과}
    E -->|아니오| D
    E -->|예| F[정리: 중복 제거]
    F --> G{전체 통과 유지}
    G -->|아니오| F
    G -->|예| H([화면 항목이면 6.3 수동 확인])
```

1) 빨강: 명세 표 1행 → 테스트 1개, 실패 출력 확인 기록
2) 초록: 통과시키는 최소 코드
3) 정리: 동작 변경 없이 구조 정리, 전체 재실행
4) 화면 관련 변경: 스냅샷 갱신 diff 검토 + 6.3 수동 확인
5) 완료 조건: 테스트 통과만으로 완료 아님 → 검수팀 통과 (CLAUDE.md 1장 4))

### 7.2 로컬 실행 명령 (CI 없음, 설치 없음)

| 용도 | 명령 (Git Bash, 저장소 루트) |
|---|---|
| 전체 | `node --test "tests/**/*.test.js"` |
| 파일 1개 | `node --test tests/rules.test.js` |
| 이름 필터 | `node --test --test-name-pattern="R6" tests/rules.test.js` |
| 속성 확장 | `PROP_N=200 node --test tests/generator.property.test.js` |
| 스냅샷 갱신 | `node --test --test-update-snapshots tests/render/*.test.js` |
| 커버리지 | `node --test --experimental-test-coverage "tests/**/*.test.js"` |
| 시제품 (현행) | `node --test docs/80_gameplay/prototypes/tests/*.test.js` |

- 주의: 폴더 인자 형식(`tests/`) 금지 → 2.2 실패 재현됨
- 따옴표 글롭(`"tests/**/*.test.js"`) = Node 자체 글롭 해석 (Node 21+) [미확인: 이 PC 에서 따옴표 형식 미실행]
- 커밋 전 규칙: 전체 실행 통과 출력의 끝 9줄(`ℹ tests` ~ `ℹ duration_ms`)을 작업 기록에 붙임

---

## 8. ADR 초안 2건

### 8.1 ADR-m4-01: InkGrid Kotlin 코어 재사용

| 항목 | 내용 |
|---|---|
| 상태 | 제안 |
| 날짜 | 2026-12-08 |
| 작성 | 설계 부서 lead-2 m4 |

맥락

- InkGrid `core-domain` main 1,028줄, 테스트 48건 (저장소 전체 103건) [확인: 4.2]
- 덧칠 순서+ 규칙 = 순서 덮어쓰기·혼합 없음·색당 1개 → InkGrid 혼합 규칙과 다름 [확인: 4.3]
- 덧칠 JS 엔진 686줄 + 테스트 157건 이미 존재 [확인: 2장]
- 웹 포털 우선 (D2), 앱 보류

선택지

| # | 선택지 | 장점 | 단점 |
|:---:|---|---|---|
| A | Kotlin Multiplatform(KMP) JS 타깃으로 코어 재사용 | 기존 테스트 48건 유지 | 규칙 불일치 → 대부분 재작성, Gradle·Kotlin 도구 설치 필요 |
| B | Kotlin 코어를 JS 로 1:1 재작성 | 구조 친숙 | 혼합·대각 등 불필요 기능 이식, 2.5 h 초과 작업 |
| C | 덧칠 JS 엔진 확장, InkGrid 는 설계 참고만 | 이식 0 h, 157 테스트 기반 | InkGrid 출석·해금 로직 새로 작성 |
| D | InkGrid 퍼즐 생성기(JVM)로 판 생성 | 검증된 도구 | 덧칠 규칙 미지원, Python 생성기 존재 |

결정

- C 채택 제안: InkGrid 코드·테스트 이식 0, 참고 3건(`DailyDate`·`UpdateStreak`·`UnlockNext`)만 필요 시 JS 신규 작성

결과

- 긍정: 이식 비용 0 h, 단일 언어(JS), 설치 0
- 부정: 출석·해금 기능 도입 시 약 2.5 h 신규 작성 [추정]
- 중립: InkGrid 렌더 기법(`CellVisual` 거리 알파)은 디자인 부서 참고 자료로 전달

되돌림 조건

1) 게임 규칙이 혼합 방식으로 변경 (D4 재결정)
2) 앱(Android) 출시가 주목표로 승격 + KMP 채택 결정
3) 덧칠 JS 엔진 테스트 이전분 55건 중 10건 이상 재작성 필요 판명

### 8.2 ADR-m4-02: 테스트 방식 (node 내장 테스트)

| 항목 | 내용 |
|---|---|
| 상태 | 제안 |
| 날짜 | 2026-12-08 |
| 작성 | 설계 부서 lead-2 m4 |

맥락

- 설치·다운로드 금지 (CLAUDE.md 4장) → 외부 테스트 도구 도입 불가
- 시제품 157건이 `node:test` + `node:assert/strict` 만으로 통과 [확인: 2.3]
- InkGrid 실패 원인 = 화면 테스트 0, 단위 테스트 통과만으로 완료 처리 (분석서 4.7 Q1·Q2)
- CI 없음, 로컬 실행만

선택지

| # | 선택지 | 장점 | 단점 |
|:---:|---|---|---|
| A | `node:test` 내장 + 렌더 명령 스냅샷 + 수동 360px 확인 | 설치 0, 157건 그대로 이전 | 픽셀 회귀 자동 검출 불가 |
| B | Jest·Vitest 도입 | 생태계, 스냅샷 편의 | 설치 필요 → 보안 규칙 위반 |
| C | Playwright 픽셀 비교 | 실제 화면 검증 | 브라우저 설치 필요, 환경별 픽셀 차이 |
| D | 현행 유지 (HTML 문자열 정규식 + DOM 대역) | 추가 작업 0 | 단일 HTML 전제, 구조 변경 시 깨짐 |

결정

- A 채택 제안
- 구성: 규칙·풀이기 단위 테스트 + 생성기 속성 테스트(P1~P9) + 렌더 명령 스냅샷 + 히트 테스트 + 360px 수동 체크

결과

- 긍정: 설치 0, 157건 중 55건 즉시 이전, 화면 검증 절차 강제
- 부정: 색·번짐 연출의 픽셀 품질은 사람 확인에 의존
- 부정: 렌더러를 명령 목록 반환 구조로 설계해야 함 (설계 제약)

되돌림 조건

1) 사용자 승인으로 설치 허용 + 수동 확인에서 놓친 화면 결함 2회 이상 발생 → C 재검토
2) Node 내장 스냅샷 기능이 사용 버전에서 제거·변경 → JSON 파일 직접 비교로 대체
3) 전체 실행 시간 60초 초과 → 속성 테스트 기본 시드 수 축소

---

## 9. 미확인·후속 요청

| # | 항목 | 상태 | 요청 대상 |
|:---:|---|:---:|---|
| 1 | 본 구현 생성기 = JS 이식 / Python 묶음 사용 | [미확인] | 설계 부서장 |
| 2 | 연쇄 번짐 규칙 명세 문서 | [미확인] | 1팀 (P8 판정식 확정용) |
| 3 | 칸 최소 크기 기준값 (V2) | [미확인] | UI/UX 부서 |
| 4 | 출석·해금 기능 범위 (참고 3건 필요 여부) | [미확인] | PRD 문서팀 |
| 5 | JS 생성 속도 (5.4 표는 Python 값) | [미확인] | 구현 착수 후 실측 |
| 6 | 따옴표 글롭 명령 실행 확인 | [미확인] | 구현 착수 시 |
| 7 | `puzzlegen` 807줄(분석서) ↔ 1,038줄(main+test 실측) 차이 | [미확인] | 메인 (영향 없음, 판정 불변) |

---

## 10. 부록: 근거 파일

| 파일 | 용도 | 열람 |
|---|---|:---:|
| `docs/00_foundation/inkgrid-analysis.md` 1·3·4.6·4.7·8.6장 | InkGrid 규모·판정 | [확인] |
| `docs/00_foundation/baseline-values.md` | 157/0, 생성 조건, D4 | [확인] |
| `docs/80_gameplay/02_generator-and-difficulty.md` 1·8·11·12장 | 생성기·속성 근거 | [확인] |
| `docs/80_gameplay/01_core-rules-spec.md` | 규칙 원본 | [미확인: 4·5장 참조만, 전문 미열람] |
| `docs/80_gameplay/prototypes/engine/*.js` 4개 | 머리 주석·내보내기·난수 | [확인] |
| `docs/80_gameplay/prototypes/tests/*.js` 13개 | 테스트 이름·의존 | [확인] |
| `docs/60_engineering/lead-2/_checklist.md` C3·D1~D3·F4 | 완료 기준 | [확인] |
| `docs/10_idea/fun-audit/samples/chain-bloom.html` | 연쇄 번짐 규칙 문구 | [확인: 머리·문구 검색만] |
| `C:\Project\InkGrid\core-domain`, `tools/puzzlegen` | 줄 수·테스트 수·함수 머리 | [확인: 읽기 전용] |
