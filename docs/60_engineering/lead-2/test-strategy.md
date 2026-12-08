# 덧칠 순서+ 테스트 전략 (6부서 팀장 2 통합본)

> 목적: 본 구현 TDD(테스트 주도 개발) 방식·재사용·생성기 속성·화면 검증·빌드 검사 기준 확정
> 결론: `node:test` 내장만 사용 (설치 0), 시제품 157건 → 이전 55 / 재작성 26 / 폐기 76, 출하 판 = **묶음 JSON 속성 검사** (P1~P9), 화면 = 렌더 명령 스냅샷 + 히트 테스트 + 360px 수동
> 원자료: 팀원 m4 `members/m4_reuse-and-test-strategy.md` 2·3·5·6·7장 / 통합 2026-12-08 / 결정 = `adr/ADR-L2-04-testing.md`

## 목차

1. 테스트 층 구성
2. 시제품 테스트 실행 결과
3. 테스트 파일 13개 분류
4. 생성기·묶음 속성 테스트
5. 화면 검증
6. 포털 SDK·저장·빌드 검사
7. TDD 흐름·로컬 실행 명령
8. 통합 시 변경·미확인

## 1. 테스트 층 구성

| 층 | 대상 | 방식 | 자동 | 기준 문서 |
|---|---|---|:---:|---|
| 규칙 | `core/overpaint`·`core/chainbloom` | 단위 테스트 (이전 55건 + 신규) | 예 | 3장 |
| 묶음 | `daily_*.json`·`campaign_*.json` | JSON Schema 수작업 검사기 + 속성 P1~P9 | 예 | 4장 |
| 화면 계산 | `view/` (`layout`·`render`·`hitTest`·`seq*`) | 명령 스냅샷 + 좌표 단언 V1~V9 | 예 | 5장 |
| 셸·SDK | FSM 전이·SDK 호출 순서 | 로컬 더미 `calls[]` 단언 | 예 | 6.1 |
| 저장 | `ink.*` 키·마이그레이션 | 메모리 대역 저장소 | 예 | 6.2 |
| 빌드 산출물 | 용량·통신·외부 주소 | node 스크립트 검사 | 예 | 6.3 |
| 실행기·픽셀 | PixiJS / Canvas 2D 그리기 | 사람 눈 360px | 아니오 | 5.3 |

## 2. 시제품 테스트 실행 결과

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

## 3. 테스트 파일 13개 분류

### 3.1 분류 기준

| 분류 | 정의 |
|---|---|
| 이전 | 본 구현 `tests/` 로 옮김, 단언 유지, 대상 경로만 교체 |
| 재작성 | 의도는 유지, HTML 문자열·DOM 대역 의존 제거 후 새 방식(5장)으로 작성 |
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

## 4. 생성기·묶음 속성 테스트

### 4.1 전제 (통합 결정)

- 출하 생성기 = Python `docs/80_gameplay/tools/gen_core.py`·`gen_boards.py` 단일 원본 (`adr/ADR-L2-02`)
- 따라서 출하 검사 대상 = **Python 이 만든 묶음 JSON** (JS 생성기 이식 0)
- JS 생성기 (`members/spike/spike-generate.js`) = 속도 스파이크 도구 한정, 출하 검사에 사용 금지
- 생성 조건 변경(덧칠+) 착수 = E0-0 + G0 통과 뒤 (D6·D12-9)

### 4.2 속성 목록 (9개)

| # | 속성 | 판정식 | 대상 사양 | 근거 |
|:---:|---|---|---|---|
| P1 | 유일해 | 위치 조합 수 = 1 (`solveAll`) | 전 판 | 02 문서 1장, S2 |
| P2 | need ≥ 1 | `needOrderCount(board) ≥ 1` | 월~목 (덧칠+) | `baseline-values.md` 4장 |
| P3 | 색당 위치 1개 | 정답 색 목록 중복 0, 정답 칸 중복 0, 판 밖 0 | 전 판 | `baseline-values.md` 1장, R3 |
| P4 | 시드 결정성 | Python 같은 (사양, 시드) 2회 생성 → 묶음 sha256 동일 | 전 사양 | 02 문서 11장 (sha256 동일 관행) |
| P5 | 생성 조건 | 월·화 n=5·K=5, 수·목 6×6·6, 전 색 노출, cover ≤ 85% | 요일별 | `baseline-values.md` 4장, 02 문서 12.1 |
| P6 | 무추측 풀이 + 재현 | 무추측 풀이기 통과 ∧ 정답 순서 낙하 결과 = 목표판 | 전 판 | S5·S7, 01 문서 5장 |
| P7 | 금~일 깨달음 조건 | `keystone` = 1 ∧ `guess` ≥ 3 | 금·토·일 | `baseline-values.md` 4장, 02 문서 12.2 |
| P8 | 연쇄 번짐 불변식 | 알당 터짐 ≤ 1, 연쇄 단계 ≤ 알 수, 종료, 같은 탭 → 같은 결과 | 대조군 모드 | `chain-bloom.html` 규칙 문구 [확인: 열람] |
| P9 | Python ↔ JS 교차 | 묶음 `aha_color`·`aha_cells` = JS `ahaOf()` 결과, Python 판정 = JS `verifyBoard` | 묶음 전 판 (365) | 02 문서 12.2 T1·T3 |

- P8 단서: 연쇄 번짐 규칙 원본 = 1팀 샘플 HTML, 규칙 명세 문서 없음 → 명세 확정 후 판정식 확정 [미확인]

### 4.3 검사 방식 (외부 라이브러리 0)

1) 묶음 전수: 365판마다 P1·P3·P5·P6 (+ 금~일 P7, 월~목 P2) 단언, 실패 메시지 = 판 `id`
2) 교차 (P9): 묶음 `aha_*` ↔ JS `ahaOf()`, 묶음 정답 ↔ JS `verifyBoard().pass`
3) 결정성 (P4): 빌드 스크립트가 Python 2회 실행 → sha256 앞 12자 비교 (`bundle_sig`)
4) 연쇄 번짐 (P8): 손 제작 6판 묶음 + mulberry32 시드 탭 위치 20개 (`PROP_N=200` 확장)
5) 실패 판 = `fixtures/regression-boards.json` 에 추가 → 상시 검사

```js
// tests/bundle.property.test.js (초안, API 이름 = 예정 [미확인])
const test = require('node:test');
const assert = require('node:assert/strict');
const E = require('../src/core/overpaint.js');
const B = require('../dist/boards/daily_2027.json');

test('P1·P3·P6·P9 묶음 전수', () => {
  for (const e of B.boards) {
    const b = toCoreBoard(e), v = E.verifyBoard(b), tag = e.id;
    assert.equal(v.unique, true, `P1 ${tag}`);
    assert.equal(v.pass, true, `P6 ${tag}`);
    const cols = e.answer.split(' ').map(t => t[0]);
    assert.equal(new Set(cols).size, cols.length, `P3 ${tag}`);
    if (e.aha_color) assert.equal(E.ahaOf(b).color, e.aha_color, `P9 ${tag}`);
  }
});
```

- 현 근거: 2027 묶음 `verifyBoard` 365/365 통과, 1회 391.7ms (팀장 재실행 2026-12-08) [확인: 실행 `members/spike/m3_runtime_verify.js`]
- 실행 비용: 묶음 1년분 전수 약 0.3~0.4초 → 기본 실행에 상시 포함

## 5. 화면 검증

### 5.1 방식

```mermaid
flowchart LR
    A([상태 + 화면 크기]) --> B[레이아웃 계산]
    B --> C[렌더 명령 목록]
    C --> D[스냅샷 비교]
    B --> E[좌표 → 칸 히트 테스트]
    C --> F[실행기 PixiJS / Canvas 2D]
    F --> G([수동 확인 360px])
```

| 층 | 검사 | 도구 | 자동 |
|---|---|---|:---:|
| 레이아웃 | 360×640 에서 칸 크기·여백·버튼 위치 수치 | `node:test` 단언 | 예 |
| 렌더 명령 | `[{op, x, y, w, h, fill, glyph}]` JSON 스냅샷 | `t.assert.snapshot` (Node 24 내장) | 예 |
| 히트 테스트 | 좌표 (x, y) → 칸 (r, c) 또는 버튼 id | 순수 함수 단언 | 예 |
| 픽셀 | 실제 색·번짐 연출 | 사람 눈 (6.3) | 아니오 |

- 원칙: 화면 계산 = `render(vm, viewport) → commands[]` 순수 함수, 엔진 호출 = 실행기 1곳 (`architecture.md` 3.1)
- 픽셀 비교 미채택 사유: 브라우저·글꼴별 안티앨리어싱 차이, 헤드리스 브라우저 설치 필요 (보안 4장 설치 금지)
- 스냅샷 갱신: `node --test --test-update-snapshots tests/render/` → 갱신 diff 는 사람 검토 후 반영
- 내장 스냅샷 동작: Node 24.11.1 에서 플래그 없이 `t.assert.snapshot` 통과 1건 [확인: 스크래치 시험]

### 5.2 자동 검사 항목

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

### 5.3 수동 확인 절차 (360px)

1) 브라우저 개발자 도구 → 기기 모드 360×640 (설치 없음)
2) 연습 판 1개 진행: 낙하 3회 → 되감기 1회 → 성공
3) 6×6 판 1개 열기: 가로 스크롤 유무 확인
4) 목표판 크게 보기 → 원래 크기 복귀
5) 실패 → 정답 보기 → 재도전
6) 기기 설정 "동작 줄이기" 켜고 성공 연출 확인
7) 확인 기록 = 화면 캡처 4장 (`docs/90_review/` 해당 회차 폴더) + 체크 표

### 5.4 실패 기준

| # | 실패 조건 | 처리 |
|:---:|---|---|
| X1 | 자동 검사 V1~V9 중 1건 실패 | 병합 금지 |
| X2 | 스냅샷 diff 가 의도 변경 아닌데 발생 | 원인 수정 후 재실행 |
| X3 | 360px 가로 스크롤 발생 | 실패 |
| X4 | 탭 위치 ≠ 반응 칸 (수동 10회 중 1회 이상) | 실패 |
| X5 | 버튼·판 겹침, 글자 잘림 1건 이상 | 실패 |
| X6 | 화면 캡처 누락 | 완료 처리 금지 (CLAUDE.md 1장 4)) |

- 실증 (팀장 스파이크, V1·V3·멱등) [확인: 실행 2026-12-08, `spike/lead_render-contract.txt`]

```text
boards=365 viewport=360x640 commands_total=16479
idempotent_fail=0 hit_checks=30807 hit_fail=0 overflow_cells=0 min_cell_px=56
```

- 실행기 교체 검사: PixiJS ↔ Canvas 2D 전환 시 `render`·`seq*` 스냅샷 불변 + 5.3 수동 절차를 실행기별 1회

## 6. 포털 SDK·저장·빌드 검사

### 6.1 SDK 호출 순서 (로컬 더미 `calls[]`)

| # | 단언 | 근거 |
|:---:|---|---|
| S1 | `gameplayStart` 직전 상태 = 판 표시 + 판 조작 입력 | `architecture.md` 6.2 #4, Poki 첫 입력 규칙 |
| S2 | `gameplayStart`·`gameplayStop` 교대, 같은 이벤트 연속 0 | `architecture.md` 6.2 `sdkPlaying` |
| S3 | 광고 휴식 중 SDK 게임 이벤트 0 | `architecture.md` 6.2 #12 |
| S4 | 첫 판 클리어 전 `commercialBreak` 0 | `architecture.md` 6.3 1) |
| S5 | 메뉴·재도전·설정 버튼 = `commercialBreak` 0 | `architecture.md` 6.3 4) |
| S6 | 광고 시작 신호 → 음소거·실행기 정지·입력 해제, 종료 → 이전 음소거 복원 | `architecture.md` 7.3 |

### 6.2 저장

| # | 단언 | 근거 |
|:---:|---|---|
| T1 | 키 = `ink.v`·`ink.progress`·`ink.play`·`ink.settings`·`ink.bak` 외 0 | `architecture.md` 8.1 |
| T2 | `migrate[v→v+1]` 함수마다 1건 이상 | `architecture.md` 8.2 |
| T3 | `setItem` 예외·접근 예외 → 메모리 모드, 게임 진행 | `architecture.md` 8.3 |
| T4 | `bundleSig` 불일치 → 진행 중 판만 폐기 | 시제품 D5 재작성 (3.2) |
| T5 | 저장 값에 개인 식별 값 0 (아이디·기기 ID·광고 ID) | `architecture.md` 9.1 |

### 6.3 빌드 산출물

| # | 검사 | 실패 기준 | 근거 |
|:---:|---|---|---|
| B1 | 비압축 원본 총합 | ≥ 10MB | `baseline-values.md` 6장 |
| B2 | 첫 다운로드 gzip | > 500KB | `architecture.md` 12.2 |
| B3 | `fetch`·`XMLHttpRequest`·`WebSocket`·`RTCPeerConnection` (포털 SDK 제외) | ≥ 1 | `baseline-values.md` 6장 |
| B4 | http·https·`//` 외부 자원 (SDK `<script>` 1개 제외) | ≥ 1 | V9, Poki 외부 요청 차단 |
| B5 | SDK 종류 | ≥ 2 | `adr/ADR-L2-05` |
| B6 | `eval`·`new Function` | ≥ 1 | `architecture.md` 9.3 |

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
    G -->|예| H([화면 항목이면 5.3 수동 확인])
```

1) 빨강: 명세 표 1행 → 테스트 1개, 실패 출력 확인 기록
2) 초록: 통과시키는 최소 코드
3) 정리: 동작 변경 없이 구조 정리, 전체 재실행
4) 화면 관련 변경: 스냅샷 갱신 diff 검토 + 5.3 수동 확인
5) 완료 조건: 테스트 통과만으로 완료 아님 → 검수팀 통과 (CLAUDE.md 1장 4))

### 7.2 로컬 실행 명령 (CI 없음, 설치 없음)

| 용도 | 명령 (Git Bash, 저장소 루트) |
|---|---|
| 전체 | `node --test "tests/**/*.test.js"` |
| 파일 1개 | `node --test tests/rules.test.js` |
| 이름 필터 | `node --test --test-name-pattern="R6" tests/rules.test.js` |
| 속성 확장 (연쇄 번짐) | `PROP_N=200 node --test tests/bundle.property.test.js` |
| 스냅샷 갱신 | `node --test --test-update-snapshots tests/render/*.test.js` |
| 커버리지 | `node --test --experimental-test-coverage "tests/**/*.test.js"` |
| 시제품 (현행) | `node --test docs/80_gameplay/prototypes/tests/*.test.js` |

- 주의: 폴더 인자 형식(`tests/`) 금지 → 2.2 실패 재현됨
- 따옴표 글롭(`"tests/**/*.test.js"`) = Node 자체 글롭 해석 (Node 21+) [미확인: 이 PC 에서 따옴표 형식 미실행]
- 커밋 전 규칙: 전체 실행 통과 출력의 끝 9줄(`ℹ tests` ~ `ℹ duration_ms`)을 작업 기록에 붙임

## 8. 통합 시 변경·미확인

| # | 원본 (m4) | 통합 결정 | 사유 |
|:---:|---|---|---|
| 1 | 5.1 "JS 이식 또는 Python 묶음 [미확인]" | Python 묶음 확정 | `adr/ADR-L2-02` |
| 2 | 5.3 `G.generate` 예시 | 묶음 전수 검사 예시로 교체 (4.3) | JS 생성기 출하 미사용 |
| 3 | 5.4 실행 비용 (Python 판/초) | 폐기 → 묶음 전수 약 0.4초 | 생성 = 빌드 시 1회 |
| 4 | P9 "같은 시드 → 같은 판" | 묶음 ↔ JS 판정 교차로 축소 | 난수 수열 상이 (mulberry32 ≠ Python `random`) |
| 5 | SDK·저장·빌드 검사 없음 | 6장 신규 17항목 | `architecture.md` 6~9장 대응 |

| # | 미확인 | 요청 대상 |
|:---:|---|---|
| 1 | 연쇄 번짐 규칙 명세 문서 (P8 판정식) | 1팀 |
| 2 | 칸 최소 크기 기준값 (V2 44px) | UI/UX 부서 |
| 3 | 따옴표 글롭 `"tests/**/*.test.js"` 실행 확인 | 구현 착수 시 |
| 4 | 출석·해금 기능 범위 | PRD 문서팀 |
