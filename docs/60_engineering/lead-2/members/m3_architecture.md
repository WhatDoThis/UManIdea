# 덧칠 순서+ 웹 클라이언트 A~Z 아키텍처 초안 (6부서 팀장 2 · m3-아키텍처)

> 목적: 덧칠 순서+ (본 모드) + 연쇄 번짐 (실험 대조 모드) 웹 우선 클라이언트의 모듈·데이터·상태·포털 어댑터 설계
> 결론: **코어(규칙·판 검증) = 엔진·DOM import 0 순수 JS**, 렌더링 = 순수 `render(vm, viewport) → commands[]` + 어댑터 명령 실행기 1곳(PixiJS/Canvas2D, m2 선택), `gameplayStart` = 첫 판 조작 입력 시, 포털 SDK = 단일 인터페이스 + 빌드 시 1구현 주입(ADR-L2-05), 판 = **빌드 시 생성 + 정적 JSON 묶음**, 백엔드 0, 외부 요청 = 포털 SDK 1개뿐
> 대상: 6부서 팀장 2(채점), 8팀(구현, E0-0 통과 후 = D6), 3팀(개인정보 대조) / 작성 2026-12-08 / 기준값 = `docs/00_foundation/baseline-values.md` 만 인용

- 확인 표기: `[확인: 열람]` 파일·웹 원문 읽음 / `[확인: 실행]` 이 문서 작성 중 명령 실행 / `[미확인]` 미열람·추정·충돌 / `[추정]` 설계 판단
- 웹 열람일 = 2026-12-08 (전 URL 공통)
- 약어: SDK(포털 연동 코드) / CG(CrazyGames) / GD(GameDistribution) / FSM(유한 상태 기계) / SW(서비스워커) / PWA(설치형 웹 앱) / TWA(Trusted Web Activity, 안드로이드 웹 래퍼) / VM(화면용 자료 객체)

## 목차

1. 전제·범위
2. 모듈 구성도·공개 API (B1·B2)
3. 렌더러 어댑터·교체 비용 (B2)
4. 판 묶음 JSON Schema (B3)
5. 빌드 시 생성 vs 실행 시 생성 (B5 보조)
6. 화면 상태도·SDK 호출 지점 (B4)
7. 포털 SDK 어댑터 (B7)
8. 저장·오프라인 (B8)
9. 보안·개인정보 (B8)
10. 웹+앱 단일 코드베이스 대안 (B9·B8)
11. 백엔드 0·분석 (B9)
12. 성능 예산 연결 (B6, m2 인계)
13. 체크리스트 B1~B9 자기 대조
14. 미확인·위험·인계
15. 부록: 출처
16. ADR 초안 2건 (ADR-L2-05 포털 SDK 추상화 · ADR-L2-06 오디오)

## 1. 전제·범위

| 항목 | 값 | 출처 |
|---|---|---|
| 게임 | 덧칠 순서+ 잠정 채택, 연쇄 번짐 = 실험 대조군 | `baseline-values.md` 1장 (D4) |
| 사업 모델 | 웹 포털 수익 배분 P1 (Poki → 거절 시 CG + GD), 자체 AdSense 금지, 앱·iOS·유료 유입 보류 | `baseline-values.md` 1장 (D2) |
| 구현 착수 | ① E0-0 (외부 6명) 통과 + ② G0 지재권 점검 IP-08 완료 (2027-01-31 [추정]), 기획 문서·샘플은 즉시 | `baseline-values.md` 1장 (D6, D12-9) |
| 구현 가능 기간 | G0 2027-01-31 ~ 구현 종료 2027-02-22 = 22일 | `baseline-values.md` 4장 |
| 설계 제약 (D13-2) | **빌드 총용량 < 10MB**, 대전·실시간 네트워크 기능 0, **자체 서버 통신 0** (등급분류 기타 구분 = 10MB 미만·비네트워크) | `baseline-values.md` 6장 (D13-2) |
| 일정 | G2 2027-01-04 ~ 2027-03-29, Poki 제출 2027-03-30 | `baseline-values.md` 2장 |
| 현금 상한 | ≤ 80.15 USD (2027-08-31까지) | `baseline-values.md` 3장 (D8) |
| 색 규칙 | 색당 위치 1개 유지 | `baseline-values.md` 1장 |
| 6부서 범위 | 포털 SDK·연속 판·로딩 사양만, GA4·D1 DB 순위표 폐기, 앱·iOS 보류 | `docs/85_strategy/03_strategy-verdict.md` 295행 [확인: 열람] |
| 법률 | 첫 화면 동의 0 (조건 ①~④), 비개인화 기본, 아동 지향 연출 금지 | `docs/30_legal/_summary.md` 결정 6·7 [확인: 열람] |

- 범위 밖: 앱 출시, iOS, 자체 AdSense, GA4, 서버 순위표, 결제
- 이 문서 = 설계 사양만, 코드 구현 = 8팀 (E0-0 + G0 IP-08 둘 다 통과 후)
- D13-2 제약의 설계 반영 위치: 용량 = 12장, 네트워크·서버 통신 0 = 9.1·9.4, 백엔드 0 = 11.1

## 2. 모듈 구성도·공개 API (B1·B2)

### 2.1 구성도 (의존 = 화살표 방향, 단방향)

```mermaid
flowchart TD
    SHELL[10 앱 셸<br/>FSM·화면 흐름] --> CORE[1 규칙 엔진<br/>overpaint·chainbloom]
    SHELL --> BUNDLE_RT[3b 묶음 로더]
    SHELL --> VIEW[4a 화면 계산<br/>layout·render 순수]
    SHELL --> REND[4b 렌더러 어댑터<br/>명령 실행기]
    SHELL --> INPUT[5 입력]
    INPUT --> VIEW
    SHELL --> AUDIO[6 오디오]
    SHELL --> SAVE[7 저장]
    SHELL --> PORTAL[8 포털 SDK 어댑터]
    SHELL --> I18N[9 i18n]
    BUNDLE_RT --> CORE
    REND --> LIB[(Phaser 또는 PixiJS<br/>외부 라이브러리)]
    PORTAL --> SDK[(포털 SDK 원격 스크립트)]
    SAVE --> LS[(localStorage)]
    GEN[2 판 생성기<br/>빌드 시] --> PIPE[3a 묶음 파이프라인<br/>빌드 시]
    PIPE -->|정적 JSON| BUNDLE_RT
    GEN --> CORE
```

- 규칙: 코어(1)는 **아무 모듈도 import 하지 않음** (진입 차수 > 0, 진출 차수 0)
- 규칙: 엔진 라이브러리를 아는 모듈 = 렌더러 어댑터(4b) **1개**
- 규칙: 화면 계산(4a)·입력(5) ↔ 렌더러 어댑터(4b) import 0 → 둘 사이 전달물 = 명령 배열(순수 데이터)뿐
- 규칙: 원격 스크립트를 아는 모듈 = 포털 SDK 어댑터(8) **1개**
- 규칙: 브라우저 저장소를 아는 모듈 = 저장(7) **1개**
- 순환 금지: 셸 → 모듈 방향만, 모듈 → 셸 호출은 콜백·이벤트(구독)로만
- 빌드 시 모듈(2·3a)은 배포물에 미포함

### 2.2 모듈별 책임·공개 API

| # | 모듈 | 책임 | 공개 API (시그니처) | 엔진·DOM 참조 |
|:---:|---|---|---|:---:|
| 1 | 규칙 엔진 `core/overpaint` | 판·상태·전이·판정·힌트·클리어 자료 | 아래 2.3 표 | **0** |
| 1 | 규칙 엔진 `core/chainbloom` | 연쇄 번짐 탭 → 파동 목록·판정 | `newBloom(board) → state` / `tap(board, st, r, c) → {ok, state, waves}` / `phaseOf(board, st) → 'play'∣'clear'∣'fail'` | **0** |
| 2 | 판 생성기 (빌드 시) | 사양·시드 → 판, 유일해·무추측·aha 계산 | Python `gen_core.py` (8팀 기존) / JS 검증 `verifyBoard(board) → {unique, noGuess, need, pass}` | **0** |
| 3a | 묶음 파이프라인 (빌드 시) | 판 → JSON 묶음 + 스키마 검사 + sha256 | `buildBundle(spec, seed) → file` / `validate(bundle, schema) → errors[]` | **0** (Node만) |
| 3b | 묶음 로더 (실행 시) | 정적 JSON 읽기·형식 판별·오늘 판 선택 | `parseBundle(json) → Bundle` / `boardFor(bundle, dateISO) → Board∣null` / `toCoreBoard(entry) → {n, K, colors, target}` | **0** (JSON 문자열 입력) |
| 4a | 화면 계산 `view/` (순수) | VM → 배치·그리기 명령·히트 테스트 | 3.1 ① 표 (`layout`·`render`·`hitTest`·`seq*`) | **0** |
| 4b | 렌더러 어댑터 (명령 실행기) | 명령 배열을 PixiJS/Canvas2D 로 그리기·재생 | 3.1 ② 표 (`mount`·`exec`·`play`) | 엔진 **유일 참조** |
| 5 | 입력 | 포인터·키 → 칸·명령 | `bindInput(target, hitTest, onCommand) → unbind()` (hitTest = 4a 순수 함수 + 현재 layout 부분 적용) / 명령 = `{type:'drop'∣'rewind'∣'hint'∣'undo'∣'pause', r?, c?, color?}` | DOM 이벤트만 |
| 6 | 오디오 | 합성음(WebAudio)·음소거 (16.2 ADR-L2-06) | `play(cueId, opts)` / `setMuted(flag)` / `isMuted() → bool` / `suspend()` / `resume()` | WebAudio만 |
| 7 | 저장 | 진행·설정 기록, 버전·마이그레이션 | `load() → SaveV1` / `save(data) → {ok, reason?}` / `clearAll()` / `available() → bool` | localStorage만 |
| 8 | 포털 SDK 어댑터 | 포털별 SDK 차이 흡수 | 7.1 인터페이스 | 원격 SDK만 |
| 9 | i18n | 문자열 키 → 문구, 수·날짜 형식 | `t(key, params?) → string` / `setLocale(code)` / `locale() → string` | **0** |
| 10 | 앱 셸 | FSM, 모듈 연결, 연속 판 순서 | `boot(config)` / `dispatch(event)` / `state() → FsmState` | DOM 최상위만 |

### 2.3 규칙 엔진 `core/overpaint` 공개 API (현행 시제품 그대로 승계)

- 원본: `docs/80_gameplay/prototypes/engine/overpaint-engine.js` 686줄, 반환 객체 672~685행 [확인: 열람]
- `document`·`window`·`localStorage`·`require` 문자열 = 엔진 4개 파일에서 0건 (모듈 머리 UMD 래퍼만) [확인: 실행 grep 2026-12-08]

| 함수 | 시그니처 | 반환 | 엔진 객체 |
|---|---|---|:---:|
| `parseBoard` | `(rows: string[])` | `{n, K, colors, target}` | 없음 |
| `newGame` | `(board, S: int∣null)` | 상태 `{S, s, u, drops, attempt, gaveUp, hintsLeft, hintUsed, answerViewed, last}` | 없음 |
| `phase` | `(board, st)` | `PHASE` 값 | 없음 |
| `allowedActions` | `(board, st)` | 행동 목록 | 없음 |
| `drop` | `(board, st, color, r, c)` | `{ok, state}` / `{ok:false, error}` | 없음 |
| `rewind` / `rewindPreview` | `(board, st, color)` / `(st, color)` | 새 상태 / 지워질 색 목록 | 없음 |
| `giveUp` / `retry` / `viewAnswer` | `(board, st)` | 새 상태 | 없음 |
| `feedback` / `mismatchMarks` / `diverge` | `(board, st)` / `(n, target, mine)` / `(n, target, drops)` | 기호·갈린 지점 자료 | 없음 |
| `useHint` / `hint` | `(board, st)` | `{ok, state, hint:{cell, rule}}` | 없음 |
| `starsOf` / `grade` | `(board, st)` | 별 1~3 / 등급 | 없음 |
| `ahaOf` | `(board)` | `{color, cells, rule}` | 없음 |
| `clearMoment` | `(board, st)` | `{seq, key, keyColor, keyCells, stars, tones, stepMs, toneMs}` | 없음 |
| `verifyBoard` | `(board)` | `{positions, orders, unique, need, noGuess, pass}` | 없음 |

- 이식 형태: UMD → ES 모듈 `export` 로 형식만 변경, 함수 본문 불변 → 8팀 테스트 157 건수 유지 (`baseline-values.md` 4장)
- 셸 ↔ 코어 계약: 상태 = JSON 직렬화 가능 객체, 코어는 새 상태 반환(입력 변경 없음)

### 2.4 연쇄 번짐 코어 (대조 모드, 신규 추출 사양)

- 현황: 규칙이 샘플 HTML 인라인 script 안에만 존재, 엔진 파일 없음 [확인: 열람 `docs/10_idea/fun-audit/samples/frozen/chain-bloom-e00.html` 72~195행]
- 추출 대상 (화면 코드에서 분리)

| 샘플 요소 | 코어로 이동 | 셸·렌더러에 남김 |
|---|---|---|
| `COL[k].shape` 번짐 모양 5종 (K 십자, R 십자, B 가로 2, Y 세로 2, G 대각 1) | `SHAPES` 상수 | 색 hex·기호 SVG |
| `spreadCells(r, c, k)` | 그대로 | - |
| `run` 파동 루프 (`wave → next`) | `tap()` 이 파동 배열 전체를 한 번에 계산해 반환 | `setTimeout` 260ms 재생 |
| 시도 3회·`done` 판정 | `phaseOf` | 문구 |
| `STAGES` 6판 | 묶음 JSON `mode: chain_bloom` | - |

- 결과: `waves[]` → `seqWaves` (순수) → `Frame[]` → 실행기 `play` → 덧칠과 같은 "코어 계산 → VM → 명령 → 재생" 구조
- 샘플의 `setTimeout` 260ms = `seqWaves` 의 `stepMs` 인자로 이동

## 3. 렌더러 어댑터·교체 비용 (B2)

### 3.1 렌더 계약 (m4 6.1 과 통일)

- 결론: **그리기 = 순수 함수 `render(vm, viewport) → commands[]`**, 엔진 호출 = 어댑터 안 명령 실행기 1곳
- 근거: m4 6.1 "렌더러 = `render(state, viewport) → commands[]` 순수 함수, Canvas 호출은 명령 실행기 1곳" [확인: 열람 `m4_reuse-and-test-strategy.md` 6.1]

```mermaid
flowchart LR
    A([코어 상태]) --> B[selectVM 순수]
    B --> C[layout 순수]
    C --> D[render 순수 → commands]
    C --> E[hitTest 순수]
    D --> F[스냅샷 비교 node:test]
    D --> G[명령 실행기 PixiJS/Canvas2D]
```

① 화면 계산 `view/` (순수, 엔진·DOM import 0)

| 함수 | 시그니처 | 반환 | 엔진 객체 |
|---|---|---|:---:|
| `selectVM` | `(board, st, ui) → BoardVM` | `{n, cells:(color∣null)[], target, drops, chips, phase, marks, ui}` | 없음 |
| `layout` | `(vm: BoardVM, viewport: {w, h, dpr}) → Layout` | 칸·버튼 사각형 `{cells:[{r,c,x,y,w,h}], buttons:[{id,x,y,w,h}], scale}` | 없음 |
| `render` | `(vm: BoardVM, viewport) → Command[]` | 정지 화면 명령 (멱등, 스냅샷 대상) | 없음 |
| `hitTest` | `(layout: Layout, x, y) → {r, c}∣{ui: id}∣null` | 좌표 → 칸·버튼 | 없음 |
| `seqDrops` | `(vm, viewport, drops: Drop[], stepMs) → Frame[]` | 낙하·번짐 연출 = 명령 시퀀스 | 없음 |
| `seqWaves` | `(vm, viewport, waves: Wave[], stepMs) → Frame[]` | 연쇄 번짐 파동 재생 시퀀스 | 없음 |
| `seqClear` | `(vm, viewport, moment: ClearMoment, reducedMotion) → Frame[]` | 재번짐·열쇠 방울·별 시퀀스 (움직임 줄이기 = 결과 프레임 1개, m4 V8) | 없음 |

- `Command` = `{op: 'rect'∣'glyph'∣'text'∣'line'∣'circle', x, y, w?, h?, fill?, glyph?, text?, alpha?}` (m4 6.1 `[{op, x, y, w, h, fill, glyph}]` 의 상위 집합)
- `Frame` = `{atMs: int, commands: Command[], tone?: cueId}` → 시퀀스 = 시간축 명령 목록, **연출 로직도 순수·스냅샷 대상**
- 불일치 기호 = `render` 안 `marks` → `glyph` 명령 (판정 뒤에만 존재, m4 V7)
- hitTest = 그린 결과가 아니라 **같은 `layout` 결과**를 사용 → 엔진 없이 Node 에서 시험 (m4 V3)

② 렌더러 어댑터 = 명령 실행기 (엔진 유일 참조)

| 메서드 | 시그니처 | 설명 |
|---|---|---|
| `mount` | `(host: HTMLElement, opts: {width, height, dpr}) → Promise<void>` | 캔버스 생성·글꼴·기호 텍스처 준비 |
| `resize` | `(viewport: {w, h, dpr})` | 캔버스 크기만 변경 (배치 계산 = `layout`) |
| `exec` | `(commands: Command[])` | 명령 배열 그리기 (전체 다시 그림) |
| `play` | `(frames: Frame[]) → Promise<void>` | `atMs` 순서로 `exec` 재생, `tone` 은 콜백으로 셸에 통지 |
| `pause` / `resume` | `()` | 재생 시계 정지·재개 (광고·탭 숨김) |
| `destroy` | `()` | 해제 |

- 어댑터 입력 = `Command`·`Frame` 순수 데이터만 → 코어 상태·`board` 객체 미전달
- 어댑터 → 코어 호출 0, 어댑터 → 셸 = `play` 약속 해소·`tone` 통지만
- 구현체: `render/pixi/exec.js` (주), `render/canvas2d/exec.js` (대체·시험), Phaser 선택 시 `render/phaser/exec.js` (m2 결정)

### 3.2 구현체 교체 비용 [추정]

| 구현 | 바뀌는 파일 | 추정 규모 | 코어 테스트 영향 |
|---|---|---|---|
| PixiJS 명령 실행기 | `render/pixi/*` | 150~250줄 [추정] (op 5종 × 그리기 + 재생 시계) | 0건 |
| Canvas 2D 명령 실행기 | `render/canvas2d/*` | 100~200줄 [추정] | 0건 |
| Phaser 명령 실행기 | `render/phaser/*` | 150~250줄 [추정] | 0건 |
| 화면 계산 `view/` (공통) | 교체 대상 아님 | 엔진과 무관, 1벌 | 0건 (스냅샷 그대로) |

- 교체 = 셸 설정 1줄 (`createRenderer: pixi∣canvas2d∣phaser`) + 실행기 파일군만
- 공통 검사: ① `render`·`seq*` 스냅샷 = 실행기 교체 시 불변 ② `hitTest(layout, x, y)` 표 = 360px 칸 중심 n×n 점 일치 (m4 V3)
- 실행기 고유 검사 = 사람 눈 360px 확인 (m4 6.3), 픽셀 비교 미채택 (m4 6.1)
- 엔진 최종 선택·크기·라이선스 = m2 담당 [미확인: 이 문서 범위 밖]

## 4. 판 묶음 JSON Schema (B3)

### 4.1 형식 결정

| 항목 | 결정 |
|---|---|
| 새 형식 이름 | `inkboards-v2` |
| 버전 필드 | `schema_version` (정수, 2) + `format` (문자열) |
| 하위 호환 | 로더가 `format: overpaint-boards-v1` (버전 필드 없음) 도 읽음 → 내부에서 v2 로 승격 (`mode = overpaint_plus` 아님, `overpaint` 로 표기) |
| 모드 | `overpaint` (현행 조건) / `overpaint_plus` (D4 조건) / `chain_bloom` (대조군) |
| 묶음 1개 = 모드 1개 | 섞지 않음 (A/B 실험 묶음 교체 쉬움) |
| 무결성 | 빌드 시 sha256 앞 12자 → 셸 설정 `bundleSig` 로 저장 기록 무효 판단 (8.3) |

### 4.2 기존 `daily_2027.json` 실측 구조

- 최상위 8키: `format`, `colors`, `blank`, `shape`, `answer_format`, `kind`, `year`, `boards` [확인: 실행 2026-12-08]
- 값: `format = overpaint-boards-v1`, `colors = RBYGPO`, `blank = "."`, `shape = cross`, `kind = daily`, `year = 2027`, 판 365
- 판 12키: `id, n, k, S, target, answer, m, seed, serial, date, weekday, spec` / `m` 9키: `need, depth, cover, steps, contra, min_vis, pairs, sig, prof`
- 실측 범위: (n, k, S) = (5,6,2) 105 · (5,4,3) 104 · (6,6,3) 104 · (5,6,1) 52, `cover` 9~25, `prof` 길이 4, 시드 20262027~20262031 5종
- `aha_color`·`aha_cells` = 현 묶음에 없음 (덧칠+ 재생성 시 추가 = 8팀 02 12.3 명세)

### 4.3 필드 대응표 (v1 → v2)

| v1 필드 | v2 필드 | 형 | 변화 |
|---|---|---|---|
| `format` | `format` | 문자열 | 값 `inkboards-v2` |
| - | `schema_version` | 정수 | 신규 (2) |
| `kind` | `kind` | enum | 유지 (`daily`·`campaign`·`retest`·`fog`·`sample`) |
| - | `mode` | enum | 신규 |
| `year` | `year` | 정수 | 유지 (데일리만) |
| `colors` / `blank` / `shape` | 같음 | 문자열 | 유지, `shape` enum 에 `per_color` 추가 (연쇄 번짐) |
| `answer_format` | `answer_format` | 문자열 | 유지 (설명용) |
| `boards[].id` | 같음 | 문자열 | 유지 (`D2027-01-01`) |
| `boards[].date` / `weekday` / `spec` | `date` / `weekday` / `spec` | 문자열 | 유지 (`weekday` 한글 1자) |
| `boards[].n` / `k` / `S` | `n` / `k` / `S` (크기·색 수·여분) | 정수 | 이름 유지 (호환 우선), `S` = 0~3 또는 null |
| `boards[].target` | `target` | 문자열 길이 n² | 유지 |
| `boards[].answer` | `answer` | 문자열 | 유지 (`B14 R33 …`) |
| - | `aha_color` | 색 1자 | 신규 (덧칠+ 필수) |
| - | `aha_cells` | 정수 배열 (r·n + c) | 신규 (덧칠+ 필수) |
| - | `aha_rule` | enum | 신규 (`순서`·`마지막 확정`) |
| `boards[].m.*` 9키 | `m.*` | 정수·배열 | 유지 + `keystone`·`guess` 추가 |
| `seed` / `serial` | 같음 | 정수 | 유지 |
| - | `blobs` / `tries` / `tap` | 배열 / 정수 / 객체 | 연쇄 번짐 전용 |

- `aha_cells` 형식: 8팀 02 12.3 = 칸 번호 (r·n + c) / 코어 `ahaOf().cells` = `[r, c]` 쌍 → 로더가 변환 (`toCoreBoard`)

### 4.4 JSON Schema (draft 2020-12)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://example.invalid/schemas/inkboards-v2.json",
  "title": "inkboards-v2 판 묶음",
  "type": "object",
  "required": ["format", "schema_version", "mode", "kind", "colors", "blank", "shape", "boards"],
  "properties": {
    "format": { "const": "inkboards-v2" },
    "schema_version": { "const": 2 },
    "mode": { "enum": ["overpaint", "overpaint_plus", "chain_bloom"] },
    "kind": { "enum": ["daily", "campaign", "retest", "fog", "sample"] },
    "year": { "type": "integer", "minimum": 2027, "maximum": 2100 },
    "colors": { "type": "string", "pattern": "^[RBYGPOK]{1,7}$" },
    "blank": { "const": "." },
    "shape": { "enum": ["cross", "per_color"] },
    "answer_format": { "type": "string" },
    "bundle_sig": { "type": "string", "pattern": "^[0-9a-f]{12}$" },
    "boards": { "type": "array", "minItems": 1, "maxItems": 400 }
  },
  "allOf": [
    { "if": { "properties": { "mode": { "const": "chain_bloom" } } },
      "then": { "properties": { "shape": { "const": "per_color" },
                                "boards": { "items": { "$ref": "#/$defs/bloomBoard" } } } } },
    { "if": { "properties": { "mode": { "const": "overpaint_plus" } } },
      "then": { "properties": { "boards": { "items": { "$ref": "#/$defs/overpaintPlusBoard" } } } } },
    { "if": { "properties": { "mode": { "const": "overpaint" } } },
      "then": { "properties": { "boards": { "items": { "$ref": "#/$defs/overpaintBoard" } } } } },
    { "if": { "properties": { "kind": { "const": "daily" } } },
      "then": { "required": ["year"] } }
  ],
  "$defs": {
    "date": { "type": "string", "pattern": "^\\d{4}-\\d{2}-\\d{2}$" },
    "cellIndex": { "type": "integer", "minimum": 0, "maximum": 35 },
    "common": {
      "type": "object",
      "required": ["id", "n", "seed", "serial"],
      "properties": {
        "id": { "type": "string", "pattern": "^[A-Z][A-Za-z0-9-]{1,31}$" },
        "date": { "$ref": "#/$defs/date" },
        "weekday": { "enum": ["월", "화", "수", "목", "금", "토", "일"] },
        "spec": { "type": "string", "maxLength": 16 },
        "n": { "type": "integer", "minimum": 3, "maximum": 6 },
        "seed": { "type": "integer", "minimum": 0 },
        "serial": { "type": "integer", "minimum": 0 }
      }
    },
    "metrics": {
      "type": "object",
      "required": ["need", "depth", "cover", "steps", "contra", "min_vis"],
      "properties": {
        "need": { "type": "integer", "minimum": 0, "maximum": 6 },
        "depth": { "type": "integer", "minimum": 1, "maximum": 6 },
        "cover": { "type": "integer", "minimum": 0, "maximum": 36 },
        "steps": { "type": "integer", "minimum": 1, "maximum": 64 },
        "contra": { "type": "integer", "minimum": 0, "maximum": 16 },
        "min_vis": { "type": "integer", "minimum": 1, "maximum": 5 },
        "pairs": { "type": "integer", "minimum": 0 },
        "sig": { "type": "integer", "minimum": 0 },
        "prof": { "type": "array", "items": { "type": "integer", "minimum": 0 }, "maxItems": 8 },
        "keystone": { "enum": [0, 1] },
        "guess": { "type": "integer", "minimum": 0 }
      }
    },
    "overpaintBoard": {
      "allOf": [{ "$ref": "#/$defs/common" }],
      "type": "object",
      "required": ["k", "S", "target", "answer", "m"],
      "properties": {
        "k": { "type": "integer", "minimum": 1, "maximum": 6 },
        "S": { "type": ["integer", "null"], "minimum": 0, "maximum": 3 },
        "target": { "type": "string", "pattern": "^[RBYGPO.]{9,36}$" },
        "answer": { "type": "string", "pattern": "^[RBYGPO][1-6][1-6]( [RBYGPO][1-6][1-6]){0,5}$" },
        "m": { "$ref": "#/$defs/metrics" },
        "aha_color": { "enum": ["R", "B", "Y", "G", "P", "O"] },
        "aha_cells": { "type": "array", "items": { "$ref": "#/$defs/cellIndex" }, "minItems": 1, "maxItems": 5, "uniqueItems": true },
        "aha_rule": { "enum": ["순서", "마지막 확정"] }
      }
    },
    "overpaintPlusBoard": {
      "allOf": [{ "$ref": "#/$defs/overpaintBoard" }],
      "required": ["aha_color", "aha_cells", "aha_rule"],
      "properties": { "m": { "required": ["keystone", "guess"] } }
    },
    "bloomBoard": {
      "allOf": [{ "$ref": "#/$defs/common" }],
      "type": "object",
      "required": ["blobs", "tries", "tap", "m"],
      "properties": {
        "blobs": { "type": "array", "minItems": 1, "maxItems": 12,
          "items": { "type": "object", "required": ["r", "c", "color"],
            "properties": { "r": { "type": "integer", "minimum": 0, "maximum": 5 },
                            "c": { "type": "integer", "minimum": 0, "maximum": 5 },
                            "color": { "enum": ["R", "B", "Y", "G"] } } } },
        "tries": { "type": "integer", "minimum": 1, "maximum": 3 },
        "tap": { "type": "object", "required": ["r", "c"],
          "properties": { "r": { "type": "integer" }, "c": { "type": "integer" } } },
        "m": { "type": "object", "required": ["chain_len", "solutions"],
          "properties": { "chain_len": { "type": "integer", "minimum": 1 },
                          "solutions": { "type": "integer", "minimum": 1 } } },
        "aha_color": { "enum": ["R", "B", "Y", "G"] },
        "aha_cells": { "type": "array", "items": { "$ref": "#/$defs/cellIndex" } },
        "goal_key": { "type": "string" },
        "tip_key": { "type": "string" }
      }
    }
  }
}
```

- 스키마가 못 거는 조건 → 빌드 시 코드 검사 (3a `validate`)

| 검사 | 규칙 |
|---|---|
| 길이 | `target.length = n²` |
| 색 수 | `target` 의 고유 색 수 = `k` |
| 칸 범위 | `aha_cells` 각 값 < n², 그 칸 `target` = `aha_color` |
| 판정 | `verifyBoard(board).pass = true` (유일해 + 무추측) |
| 색당 위치 1개 | `answer` 안 색 중복 0 |
| 날짜 | 데일리 = `year` 1월 1일부터 연속, 중복 0, `weekday` 일치 |
| 연쇄 번짐 | `tap` 1회로 전 `blobs` 터짐 (`m.solutions` ≥ 1), 연쇄 번짐 생성기 = 미존재 [확인: 열람, 샘플 손 제작 6판] |

## 5. 빌드 시 생성 vs 실행 시 생성 (B5 보조)

- 결정: **빌드 시 생성 + 정적 묶음 포함**, 실행 시 = 로딩·선택만 (개발 빌드에서만 `verifyBoard` 재검증 선택)

| 기준 | 빌드 시 (채택) | 실행 시 |
|---|---|---|
| 생성 시간 | 2027 데일리 365판 52.9~107.5초 (8팀 Python, 3회) [확인: 열람 `02_generator-and-difficulty.md` 3장] | 토 1판 0.0278초(Python) × JS 계수 [미확인] + 저사양 기기 배수 [미확인] |
| 손 검수 | 44판 손 검수 가능 (8팀 9.3) | 불가 (기기마다 판 생성) |
| 날짜 위조 | 판 공개 범위 = 묶음 전체 (순위표 없음 → 피해 0) | 같음 (시드 노출) |
| 용량 | 원본 110,036 B / gzip-9 17,382 B ※ (12장 주석) | 생성기 코드만 (수 KB [추정]) |
| 오프라인 | 묶음 포함 → 로딩 후 네트워크 0 | 같음 |
| 동일 판 보장 | 바이트 동일 묶음 (8팀 sha256 일치) | 엔진·부동소수 차이 위험 [추정] |

- 스파이크 (설치 없음, Node v24.11.1): `docs/60_engineering/lead-2/members/spike/m3_runtime_verify.js`

```text
node v24.11.1
boards=365 format=overpaint-boards-v1
verify pass=365/365 kMismatch=0
total_ms=436.5 per_board_avg_ms=1.20 max_ms=12.6 aha_total_ms=21.8
bundle_bytes=110036 gzip_bytes=18137
```

- ※ 위 `gzip_bytes=18137` = Node zlib 기본 수준(6) 원시 출력, 기준 표기는 gzip-9 **17,382 B** (m2 2장) 단일 사용
- 2회차 실행: `total_ms=444.7 per_board_avg_ms=1.22 max_ms=14.5` (참고 크기, 기기 = 작성 PC) [확인: 실행 2026-12-08]
- 해석: 실행 시 **검증·aha 계산**은 판당 1.2ms → 클리어 순간 `ahaOf` 실시간 계산 가능, 묶음 `aha_*` 필드 누락 시 대체 경로로 사용
- 저사양 Android 360px 실측 = 0건 [미확인] → m2 성능 예산에서 측정

## 6. 화면 상태도·SDK 호출 지점 (B4)

### 6.1 상태도

- 결론: **`gameplayStart` = '판 표시(입력 대기)' 에서 첫 판 조작 입력 시점에만 호출**, 메뉴·재개·광고 종료 시점 호출 0
- 근거: Poki 품질 요구 "`gameplayStart()` = 첫 입력 시점 (로드 시점 금지)", "같은 이벤트 연속 중복 금지, 광고 중 SDK 이벤트 금지" [확인: m1 4.2 S28 = https://developers.poki.com/guide/requirements-quality]

```mermaid
stateDiagram-v2
  [*] --> 로딩
  로딩 --> 메뉴: 묶음·자산 준비 완료 / sdk.loadingFinished()
  메뉴 --> 판표시: 판 선택·이어하기 (SDK 0)
  판표시 --> 플레이: 첫 판 조작 입력 / sdk.gameplayStart()
  판표시 --> 메뉴: 메뉴 버튼 (SDK 0)
  플레이 --> 일시정지: 일시정지 버튼·탭 숨김 / sdk.gameplayStop()
  일시정지 --> 판표시: 재개 버튼 (SDK 0)
  플레이 --> 클리어: phase = 성공 / sdk.gameplayStop()
  플레이 --> 실패: phase = 실패 / sdk.gameplayStop()
  플레이 --> 메뉴: 메뉴 버튼 / sdk.gameplayStop()
  실패 --> 판표시: 재도전 (같은 판, SDK 0)
  클리어 --> 연속판: 다음 판 누름
  실패 --> 연속판: 다음 판 누름
  연속판 --> 광고휴식: 휴식 조건 충족 / sdk.commercialBreak()
  연속판 --> 판표시: 휴식 조건 미충족 (SDK 0)
  광고휴식 --> 판표시: 광고 종료·실패·쿨다운 (SDK 0)
  클리어 --> 메뉴: 메뉴 버튼
```

- '판 표시(입력 대기)' = 판·목표판·색 칩이 보이고 입력만 기다리는 상태, 게임 시간 흐름 0
- 첫 판 조작 입력 = 칸 놓기(`drop`) 기본, 연쇄 번짐 = 첫 칸 탭 / 힌트 버튼도 판 조작으로 간주 [추정]
- 메뉴·설정·크게 보기·소리 버튼 = 판 조작 아님 → `gameplayStart` 미호출
- 첫 입력 처리 순서: ① `sdk.gameplayStart()` ② 코어 `drop` ③ 화면 갱신 (입력 1회 = 손실 0)

### 6.2 전이 조건·SDK 지점 표

| # | 전이 | 조건 | SDK 호출 | 저장 |
|:---:|---|---|---|---|
| 1 | 시작 → 로딩 | 페이지 로드 | `sdk.init()` (실패해도 진행) / CG `loadingStart()` | `load()` |
| 2 | 로딩 → 메뉴 | 묶음 파싱·실행기 `mount` 완료 | `sdk.loadingFinished()` | - |
| 3 | 메뉴 → 판 표시 | 판 선택 / 이어하기 / 첫 방문 = 연습 1 자동 표시 | **없음** | 현재 판 id |
| 4 | 판 표시 → 플레이 | 첫 판 조작 입력 | **`sdk.gameplayStart()`** | 행동 후 `ink.play` |
| 5 | 플레이 → 일시정지 | 버튼, `visibilitychange` 숨김 | `sdk.gameplayStop()` (CG: 탭 이탈은 호출 안 함 [확인: CG 문서]) | 상태 저장 |
| 6 | 일시정지 → 판 표시 | 재개 버튼 | **없음** (다음 첫 입력에서 4번 재사용) | - |
| 7 | 플레이 → 클리어 | `phase = SUCCESS` | `gameplayStop()` + 조건부 `happyTime()` | 결과·별 |
| 8 | 플레이 → 실패 | `phase = FAIL` (n = K, 불일치, s = 0 / 포기) | `gameplayStop()` | 결과 |
| 9 | 실패 → 판 표시 | 재도전 | 없음 | - |
| 10 | 클리어·실패 → 연속 판 | "다음 판" 누름 (플레이 의도 표시) | - | - |
| 11 | 연속 판 → 광고 휴식 | 휴식 조건 (6.3) | `sdk.commercialBreak()` | - |
| 12 | 광고 휴식 → 판 표시 | 약속 해소 (성공·실패·쿨다운 모두) | **없음** (광고 중 SDK 이벤트 0, 시작 = 다음 첫 입력) | - |
| 13 | 플레이 → 메뉴 | 메뉴 버튼 | `gameplayStop()` (메뉴 버튼에서 광고 요청 금지 [확인: CG 요구사항]) | 상태 저장 |
| 14 | 판 표시 → 메뉴 | 메뉴 버튼 | 없음 (시작 전이므로 stop 불필요) | - |

- **일시정지 재개 = 첫 입력 기준 (예)**: 재개 버튼은 판 표시로만 복귀, `gameplayStart` 는 재개 후 첫 판 조작 입력 시 호출
  - 이유 1: Poki "첫 입력 시점" 규칙 일관 적용 [확인: S28]
  - 이유 2: 재개 후 방치 시간이 플레이 시간으로 집계되는 오류 0 [추정]
- 중복 방지: 셸 플래그 `sdkPlaying` (bool) → `gameplayStart` 는 거짓일 때만, `gameplayStop` 은 참일 때만 호출 (연속 중복 0) [확인: S28 규칙]
- 광고 휴식 상태 = 모든 SDK 게임 이벤트 호출 0 (S28 "광고 중 SDK 이벤트 금지")
- 시험: 로컬 더미 `calls[]` 로 "start 직전 = 판 표시 + 입력 이벤트", "start/stop 교대" 단언 (7.2)

- 연속 판 순서 (셸 `nextBoard`): 캠페인 미완 → 다음 캠페인 판 / 캠페인 완료 → 오늘 데일리 → 지난 날짜 데일리(보관함) 최신순
- 미래 날짜 판 = 잠금 (기기 날짜 기준, 순위표 없음 → 위조 피해 0)
- 연쇄 번짐 대조 모드: 같은 FSM, 코어만 `chainbloom` 으로 교체 (빌드 플래그 `mode`)

### 6.3 광고 휴식 조건

1) 첫 판 클리어 전 = 휴식 0 (CG "시작 직후 광고 금지", 법률 조건 ① 정합)
2) 이후 "다음 판" 누를 때마다 판 표시 진입 전 `commercialBreak()` 요청 (Poki "gameplayStart 전마다 호출, 표시 여부는 Poki 결정") [확인: Poki 문서]
3) 빈도 상한 = 포털 쪽 결정 (CG 최대 3분 1회, 초과 시 `adError` `adCooldown` → 그대로 진행) [확인: CG 요구사항]
4) 재도전·되감기·메뉴·설정 버튼 = 휴식 요청 0
5) 보상형 = **출시 시 미사용** (보상 대상 미정, 1팀·5부서 결정 대기). 도입 시 사전 안내 문구 + 실패 시 보상 0

## 7. 포털 SDK 어댑터 (B7)

### 7.1 단일 인터페이스

| 메서드 | 시그니처 | 의미 |
|---|---|---|
| `init` | `() → Promise<void>` | SDK 준비, 실패해도 resolve (게임 계속) |
| `loadingStart` | `()` | 로딩 시작 알림 (없는 포털 = 무동작) |
| `loadingFinished` | `()` | 로딩 완료 |
| `gameplayStart` | `()` | 판 표시 후 첫 판 조작 입력 시 (재개 포함, 6.2 #4) |
| `gameplayStop` | `()` | 판 종료·일시정지·메뉴 |
| `commercialBreak` | `() → Promise<{shown: bool}>` | 중간 광고 요청 |
| `rewardedBreak` | `() → Promise<{rewarded: bool}>` | 보상형 (출시 시 미사용) |
| `happyTime` | `(intensity?)` | 축하 신호 |
| `onPauseRequest` | `(cb)` / `onResumeRequest(cb)` | 광고 시작·종료 시 셸에 알림 |
| `name` | `string` | `poki`·`crazygames`·`gamedistribution`·`local` |

- 셸은 이 인터페이스만 호출, 포털 이름 분기 0
- 빌드 시 선택: 빌드 인자 `portal=poki∣crazygames∣gamedistribution∣local` → 해당 구현 1개 + 해당 SDK `<script>` 1개만 포함 (근거·대안 비교 = 16.1 ADR-L2-05)

### 7.2 4구현 대응표

| 인터페이스 | Poki | CrazyGames (HTML5 v3) | GameDistribution | 로컬 더미 |
|---|---|---|---|---|
| 스크립트 | `https://game-cdn.poki.com/scripts/v2/poki-sdk.js` (`<head>`) [확인] | `https://sdk.crazygames.com/crazygames-sdk-v3.js` (`<head>`) [확인] | GD 스크립트 + `window.GD_OPTIONS = {gameId, onEvent}` [확인: 필드] / URL [미확인] | 없음 |
| `init` | `PokiSDK.init()` 약속, then·catch 둘 다 진행 [확인] | `await window.CrazyGames.SDK.init()` [확인] | `onEvent` 의 `SDK_READY` 대기 [확인: 이벤트명] | 즉시 resolve |
| `loadingStart` | 없음 → 무동작 | `SDK.game.loadingStart()` [확인] | 없음 → 무동작 | 기록만 |
| `loadingFinished` | `PokiSDK.gameLoadingFinished()` [확인] | `SDK.game.loadingStop()` [확인] | 없음 → 무동작 [미확인] | 기록만 |
| `gameplayStart` | `PokiSDK.gameplayStart()` [확인] | `SDK.game.gameplayStart()` [확인] | 없음 [미확인] | 기록만 |
| `gameplayStop` | `PokiSDK.gameplayStop()` [확인] | `SDK.game.gameplayStop()` [확인] | 없음 [미확인] | 기록만 |
| `commercialBreak` | `PokiSDK.commercialBreak(onStart)` 약속 [확인] | `SDK.ad.requestAd('midgame', {adStarted, adFinished, adError})` [확인] | `gdsdk.showAd()` (터치 끝 이벤트 뒤) [확인] | 300ms 지연 후 `{shown:false}` |
| `rewardedBreak` | `PokiSDK.rewardedBreak(onStart)` → `success` 참일 때만 보상 [확인] | `requestAd('rewarded', …)`, `adError` 시 보상 금지 [확인] | `gdsdk.preloadAd('rewarded')` → `showAd('rewarded')`, `SDK_REWARDED_WATCH_COMPLETE` 때만 보상 [확인] | `{rewarded:false}` |
| `happyTime` | 공식 HTML5 안내 문서에 미기재 [미확인] → 무동작 | `SDK.game.happytime()` (드물게) [확인] | 없음 → 무동작 | 기록만 |
| 일시정지 신호 | `commercialBreak` 의 `onStart` 콜백 [확인] | `adStarted` [확인] | `SDK_GAME_PAUSE` [확인] | 없음 |
| 재개 신호 | 약속 해소 [확인] | `adFinished` / `adError` [확인] | `SDK_GAME_START` [확인] | 약속 해소 |
| 개인정보 신호 | 문서 범위 내 미기재 [미확인] | 미열람 [미확인] | `SDK_GDPR_TRACKING`·`SDK_GDPR_TARGETING`·`SDK_GDPR_THIRD_PARTY` [확인] | 없음 |

- 출처: 15장 S1~S7
- 로컬 더미 용도: 자체 주소·로컬 개발·E0 실험 빌드 (외부 요청 0, `?portal=local` 아님 → 빌드 플래그로 고정)
- 로컬 더미는 호출 기록 배열 `calls[]` 노출 → 상태도 전이마다 SDK 호출 순서 단언 테스트에 사용

### 7.3 광고 중 음소거·일시정지 규칙

1) 광고 시작 신호 (`onStart`·`adStarted`·`SDK_GAME_PAUSE`) → 즉시 `audio.setMuted(true)` + `audio.suspend()`
2) 같은 시점 → `renderer.pause()` + 입력 해제 (키보드 포함) [확인: Poki "음소거·키보드 비활성"]
3) 광고 종료·실패·쿨다운 → 이전 음소거 설정 복원 (사용자가 끈 소리는 계속 꺼짐) + `resume()`
4) 음소거 시점 = 광고가 **실제 시작될 때만** (요청만으로 음소거 금지) [확인: CG 요구사항]
5) GD: 광고 배경음 금지 → `SDK_GAME_PAUSE` 에서 일시정지 **와** 음소거 [확인: GD 위키]
6) 광고 중 게임 타이머 = 없음 (덧칠 = 시간 제한 없음) → 시간 보정 불필요
7) 안전 장치: 광고 약속이 30초 [추정] 안에 해소되지 않아도 셸은 대기 유지, 사용자 탭으로 강제 재개 금지 (포털 정책 충돌 회피)

## 8. 저장·오프라인 (B8)

### 8.1 localStorage 키

| 키 | 내용 | 예상 크기 |
|---|---|---|
| `ink.v` | 저장 스키마 버전 정수 (현재 1) | 1 B |
| `ink.progress` | `{campaign: {id: {stars, best_u}}, daily: {date: {r: 'c'∣'f', stars}}}` | 데일리 366 × 약 30 B ≈ 11 KB [추정] |
| `ink.play` | 진행 중 판 1개 `{boardId, bundleSig, mode, state}` (코어 상태 JSON) | 1 KB 미만 [추정] |
| `ink.settings` | `{sound: bool, reducedMotion: bool, locale}` | 100 B 미만 |
| `ink.bak` | 마이그레이션 직전 원본 1벌 | 위 합계 이하 |

- 합계 ≈ 25 KB [추정] ↔ 상한 출처당 5 MiB (MDN) [확인: S8] → 0.5% 수준
- 접두어 `ink.` 고정 = 포털 iframe 안 다른 키와 충돌 방지
- 개인 식별 값 0 (아이디·기기 ID·광고 ID 저장 금지)

### 8.2 스키마 버전·마이그레이션

```mermaid
flowchart LR
    A([load 호출]) --> B{저장소 사용 가능}
    B -->|아니오| M[메모리 저장 모드]
    B -->|예| C{ink.v 존재}
    C -->|아니오| D[새 저장 v1 작성]
    C -->|예| E{v = 현재}
    E -->|예| F([사용])
    E -->|v < 현재| G[ink.bak 복사 → migrate v→v+1 반복]
    G --> F
    E -->|v > 현재 또는 파싱 실패| H[ink.bak 보관 → 새 저장 + 안내 1회]
```

- `migrate[1→2]` 형태의 순수 함수 표, 각 함수 = 단위 테스트 1건 이상
- 시제품 규칙 승계: 판 목록 서명 다르면 진행 중 판만 폐기 + "처음부터" 안내 (`01_core-rules-spec.md` 1장 `v`·`sig`) → v2 에서는 `bundleSig` 로 대체
- 되감기 악용 차단: 행동마다 `ink.play` 저장 (시제품과 같음)

### 8.3 실패 시 동작

| 실패 | 원인 | 동작 |
|---|---|---|
| `setItem` 예외 `QuotaExceededError` | 용량 초과 [확인: S8] | `ink.bak` 삭제 후 1회 재시도 → 실패 시 메모리 모드 |
| `localStorage` 접근 예외 | 시크릿 모드 제한 [확인: S6 Poki 요구사항 요지], iframe 저장소 분할 [확인: S8] | 메모리 모드, 게임 정상 진행 |
| 파싱 실패 | 손상·다른 게임 키 | 8.2 H 경로 |
| 메모리 모드 | - | 진행 = 탭 닫으면 소실, 화면 안내 = 설정 화면 1줄만 (첫 화면 방해 0) |

- 모든 저장 호출 = `try/catch` 래핑 (Poki 권장) [확인: S6]

### 8.4 오프라인·서비스워커 판단

- 결정: **포털 빌드 = SW 없음**, 자체 주소 빌드 = SW 보류 (PWA 경로 착수 시 재판단)

| 기준 | SW 사용 | SW 없음 (채택) |
|---|---|---|
| 포털 실행 환경 | 포털 도메인 iframe 안 → 등록 범위·저장소 분할 제약 [추정] | 영향 없음 |
| 오프라인 플레이 | 재방문 오프라인 가능 | 로딩 후 네트워크 0 (묶음 포함) → 실행 중 오프라인 가능 |
| 광고 수익 | 오프라인 = 광고 0 | 같음 |
| 갱신 위험 | 낡은 캐시로 묶음·SDK 불일치 [추정] | 포털 CDN 캐시만 |
| 구현·검증 h | 추가 | 0 |

## 9. 보안·개인정보 (B8)

### 9.1 원칙

1) 개인정보 수집 0: 이름·이메일·계정·기기 ID·광고 ID·위치·IP 기록 = 게임 코드에 없음
2) 외부 요청 = 포털 SDK 1개 (빌드당), 그 외 0: 글꼴·이미지·분석·오류 수집 전부 묶음 포함 (Poki 외부 요청 차단 기본) [확인: S28, m1 5장] → D13-2 "자체 서버 통신 0" 과 연결 (9.4)
3) 미성년 보호: 권장 대상 ㈎ 일반 대상, 비개인화 기본, 아동 지향 연출 금지 (법률 결정 7)
4) 첫 화면 동의 항목 0 (법률 결정 6, 조건 ①~④)
5) 공유 문구 = 기기 안 생성 (`□①②③×` 문자열), 전송 0 (시제품 방식 승계)

### 9.2 법률 조건 ①~④ ↔ 설계

| 조건 (`30_legal/02` 255행) | 설계 대응 | 상태 |
|---|---|:---:|
| ① 첫 판 완료 전 광고·분석 SDK 미초기화 | 자체 주소 빌드 = 로컬 더미(SDK 0) → 충족 / 포털 빌드 = 포털 SDK 동의 기준 (결정 6 후단) | 포털 [미확인] |
| ② 처리방침 링크 1탭 상시 | 메뉴·설정에 링크 1개 (정적 페이지, 포털 빌드에도 포함) | 설계 |
| ③ 일반 대상 판정 유지 | 아동 지향 연출·문구 금지 → 5부서 화면 점검 항목 인계 | 인계 |
| ④ 국외 이전 5항목 고지 | 처리방침 문서 (3팀 작성) | 인계 |

- **충돌 주의**: Poki = "게임 시작 시 SDK 초기화" [확인: S1] ↔ 조건 ① 문자 그대로 = 첫 판 전 미초기화 → 포털 경로는 결정 6 후단 "포털 SDK 동의 기준" 적용으로 해석 [추정], 3팀 확인 필요 (14장 R1)
- GD 개인정보 이벤트 (`SDK_GDPR_*`) 수신 시: 게임 쪽 추가 처리 0 (게임이 추적 자체를 안 함) → 기록만

### 9.3 기타 보안

| 항목 | 설계 |
|---|---|
| CSP(콘텐츠 보안 정책, 자체 주소 빌드) | `default-src 'self'; script-src 'self' <포털 SDK 호스트>; connect-src 'self' <포털 SDK 호스트>; img-src 'self' data:` [추정] |
| 인라인 스크립트 | 빌드 산출물 = 외부 파일 1개 (인라인 0) |
| `eval`·`new Function` | 사용 금지 (코어·셸) |
| 의존 라이브러리 | 렌더러 엔진 1개 (m2 선택, MIT 여부 = m2) + 포털 SDK. 금지 라이선스 = 법률 결정 5 |
| 저장 값 신뢰 | `ink.*` 읽을 때 스키마 검사, 실패 = 8.2 H 경로 (위조 피해 = 본인 기록뿐) |

### 9.4 D13-2 설계 제약 ↔ 보안 설계

| 제약 (`baseline-values.md` 6장) | 설계 대응 | 검증 |
|---|---|---|
| 빌드 총용량 < 10MB | 12장 예산 (m2 첫 다운로드 ≤ 500KB gzip 제안) → 상한 대비 여유 | 빌드 산출물 합계 바이트 단언 (CI 스크립트, 8팀) |
| 대전·실시간 네트워크 기능 0 | 멀티플레이·순위표·동기화 모듈 없음 (2.1 구성도) | 구성도에 네트워크 모듈 0 |
| 자체 서버 통신 0 | `fetch`·`XMLHttpRequest`·`WebSocket` 호출 = 묶음 로더의 **같은 출처 정적 파일** 1건만, 외부 = 포털 SDK 1개 (9.1 2)) | 빌드 산출물 외부 주소 0 (m4 V9) + 소스 grep `WebSocket` 0 |
| 구현 착수 조건 G0 IP-08 (D12-9) | 이 문서 = 사양만, 코드 작성 = G0 + E0-0 통과 후 | 1장 표 |

- 포털 SDK 의 광고·지표 통신 = 포털이 운영하는 통신, 게임 기능 아님 → "비네트워크" 판단 = 3팀 확인 대상 [미확인] (14장 R10)

## 10. 웹+앱 단일 코드베이스 대안 (B9·B8)

- 결정: **지금 = 포털 웹 빌드 1종 + 로컬 더미 빌드**, 앱 경로 전부 보류 (D2: 앱·iOS 보류, `baseline-values.md` 1장)
- 단일 코드베이스 유지 장치: 플랫폼 차이 = 포털 SDK 어댑터·저장 어댑터 2곳에만 → 앱 래퍼 추가 시 어댑터 1개 추가로 대응

| 대안 | 대상 | 방식 | 장점 | 위험·비용 | 판정 |
|---|---|---|---|---|:---:|
| 포털 웹 빌드 | 웹 (Poki·CG·GD) | 정적 파일 + 포털 SDK | 현금 0, D2 정합 | 포털 심사 | **채택** |
| PWA | 웹 (자체 주소), 안드로이드 설치 | 매니페스트 + SW | 같은 코드, 스토어 없음 | 자체 AdSense 금지 → 수익 0, SW 갱신 위험 | 보류 |
| TWA | 안드로이드 (Play) | PWA 를 전체 화면 Custom Tabs 로 감쌈, Digital Asset Links 검증, Chrome 72+ [확인: S10] | 코드 그대로 | Play 개발자 계정 비용·심사 [미확인], D2 보류 | 보류 |
| Capacitor | iOS·안드로이드·웹 | 웹 앱용 크로스플랫폼 네이티브 런타임 [확인: S11] | 단일 코드, 네이티브 광고 플러그인 | iOS 4.2 거절 위험, 계정 비용, D2 보류 | 보류 |
| Cordova | iOS·안드로이드 | WebView 래퍼 (Capacitor 이전 세대) [미확인: 미열람] | 같음 | 같음 + 유지 상태 [미확인] | 기각 |
| 데스크톱 래퍼 (Electron·Tauri) | PC | 브라우저 엔진 동봉 | - | 포털 모델과 무관, 크기 ↑ | 기각 |

> 주의: **iOS 웹 래퍼 거절 위험** — App Store 심사 지침 4.2 최소 기능: "repackaged website" 수준을 넘는 기능·UI 요구 (Apple, https://developer.apple.com/app-store/review/guidelines/#minimum-functionality) [확인: S9]. 웹 게임을 그대로 감싼 iOS 앱 = 거절 가능 → iOS 경로 재개 시 네이티브 기능(알림·위젯 등) 범위 결정 선행

## 11. 백엔드 0·분석 (B9)

### 11.1 백엔드 0 결정 근거

| # | 근거 | 출처 |
|:---:|---|---|
| 1 | 주목표 = 저비용 검증 실험 | `baseline-values.md` 1장 (D1) |
| 2 | 현금 상한 ≤ 80.15 USD = 도메인 + 등급분류 수수료로 소진, 서버 비용 항목 없음 | `baseline-values.md` 3장 (D8) |
| 3 | 서버 순위표(D1 DB) 폐기 | `85_strategy/03` 295행 [확인: 열람] |
| 4 | 판 = 빌드 시 정적 묶음 (5장) → 판 배포 서버 불필요 | 이 문서 5장 |
| 5 | 결제 미도입 (포털 경로) → 영수증 검증 서버 불필요 | `30_legal/_summary.md` 결정 9 |
| 6 | 개인정보 0 → 저장·보관 의무 대상 데이터 없음 | 9장 |

- 되돌림 조건: 수익 사업(A) 승격 + 서버 기능(동기화·순위표) 요구 시 → ADR 재작성
- 2년차 묶음 교체 = 새 빌드 배포 (`daily_2028.json` 포함 빌드, 8팀 9.2 "1년차 종료 3개월 전")

### 11.2 분석 = 포털 제공 지표만

| 지표 출처 | 게임이 하는 일 | 비고 |
|---|---|---|
| Poki 대시보드 | `gameLoadingFinished` = 로딩→플레이 전환 지표 입력 [확인: S1], `gameplayStart/Stop` 정확 호출 | 지표 종류·정의 [미확인] |
| CG 대시보드 | `gameplayStart` 첫 호출 = 초기 로딩 크기 산정 [확인: S3] | 지표 종류 [미확인] |
| GD 대시보드 | 광고 호출만 | [미확인] |
| 자체 분석 | **없음** (GA4 폐기) | - |
| E0 실험 기록 | 관찰지·기록지 (사람 기록), 원격 수집 0 | 1팀·10팀 소관 |

- 개발용 로컬 기록: 로컬 더미 어댑터 `calls[]` + 콘솔만, 외부 전송 0

## 12. 성능 예산 연결 (B6, m2 인계)

| 항목 | 이 문서 값 | 상태 |
|---|---:|---|
| 판 묶음 1년분 gzip (B) | **17,382** (gzip-9, `daily_2027.json` 110,036 B 원본) ※ | [확인: 실행, m2 2장 스파이크] |
| 판 1개 검증 평균 (ms, 작성 PC) | 1.20~1.22 | [확인: 실행] |
| 판 1개 검증 최대 (ms, 작성 PC) | 12.6~14.5 | [확인: 실행] |
| 엔진 번들 gzip (KB) | - | m2 [미확인] |
| Poki 엔진 안내 권장 | 초기 ≤ 5MB · 총 ≤ 8MB | [확인: m1 S25 · m2 #8, https://developers.poki.com/guide/web-game-engines] |
| Poki 품질 요구 문서 | MB 수치 없음 (점진 로딩 권장만) | [확인: m1 5장 · m2 4.1, https://developers.poki.com/guide/requirements-quality] |
| 등급분류 제약 (D13-2) | 빌드 총용량 < 10MB | `baseline-values.md` 6장 |
| 저사양 Android 360px 첫 상호작용 (초) | - | m2 [미확인] |

- ※ 압축 수준 주석: 8팀 문서 17,475 B · 이 문서 이전판 18,137 B (Node zlib 기본 수준 6) = 압축 구현·수준 차이, 크기 판단 영향 0 (m2 2장)
- 코어 쪽 예산 제안: 코어 + 셸 + 묶음 = gzip 60 KB 이하 [추정], 오디오 자산 0 B (합성음, 16.2 ADR-L2-06)
- 제약 순서: D13-2 < 10MB (필수) ⊃ Poki 권장 총 8MB ⊃ 초기 5MB ⊃ m2 제안 500KB → 가장 엄격한 m2 제안 기준 설계

## 13. 체크리스트 B1~B9 자기 대조

| # | 5점 기준 요소 | 이 문서 위치 | 자기 판정 |
|:---:|---|---|:---:|
| B1 | Mermaid 구성도 + 단방향 + 책임·API 표 | 2.1·2.2 | 충족 시도 |
| B2 | 코어 = DOM·엔진 import 0, 어댑터 인터페이스, 교체 비용 | 2.3 (grep 0건)·3.1 ①② (엔진 객체 열)·3.2 | 충족 시도 (교체 규모 [추정]) |
| B3 | Schema 필드·형·필수·범위 + aha + v1 호환·버전 | 4.3·4.4 | 충족 시도 |
| B4 | 상태도 + 전이 조건 + SDK 지점 | 6.1·6.2·6.3 (판 표시 상태·첫 입력 start·재개 규칙) | 충족 시도 |
| B5 | 생성 속도 실측 + 위조·용량·오프라인 비교 | 5장 (스파이크) | 부분 (Python 생성 = 8팀 값, JS 생성 미측정) |
| B6 | 번들·첫 상호작용·프레임·엔진 크기·포털 상한 | 12장 (Poki 5MB/8MB 권장·D13-2 10MB 정리) | 부분 (엔진·첫 상호작용 = m2 소관) |
| B7 | 3포털 대응표 + 로컬 더미 + 음소거·일시정지 | 7.2·7.3·16.1 ADR-L2-05 | 충족 시도 (GD 일부 [미확인]) |
| B8 | 키·버전·마이그레이션 + 개인정보 0·비개인화 + 래퍼 경로 + iOS 4.2 | 8·9(9.4 D13-2)·10장 | 충족 시도 |
| B9 | 대안 3개 이상 비교 + 백엔드 0 근거 + 분석 = 포털 지표만 | 10·11장 | 충족 시도 |

## 14. 미확인·위험·인계

| # | 항목 | 영향 | 처리 |
|:---:|---|---|---|
| R1 | 법률 조건 ① (첫 판 전 SDK 미초기화) ↔ Poki 시작 시 init | 포털 심사 또는 법률 조건 위반 | 3팀 확인 (SDK 개인정보 검토 기한 2027-01-04 = `85_strategy/03` 299행) |
| R2 | Poki `happyTime` 공식 HTML5 안내 미기재 | 축하 신호 무동작 | 무동작 기본, Poki 문서 재확인 |
| R3 | GD `gameplayStart/Stop`·로딩 신호·스크립트 URL 미열람 | 대응표 공란 | GD 위키 추가 열람 |
| R5 | 포털 SDK = 원격 스크립트 로드 → 사용자 승인 필요 | 구현 착수 지연 | `85_strategy/03` 7장 #4 (메인 → 사용자 승인) |
| R6 | 연쇄 번짐 생성기 없음 (손 제작 6판) | 대조 모드 판 수 부족 | 대조 실험 범위 = 6판 고정 또는 생성기 사양 별도 (1팀 결정) |
| R7 | 보상형 광고 보상 대상 미정 | 수익 일부 | 1팀·5부서 결정 전 미사용 |
| R8 | iframe 저장소 분할·시크릿 모드에서 진행 소실 | 재방문 경험 | 메모리 모드 + 안내 1줄 (8.3) |
| R9 | 명령 실행기 규모·교체 비용 [추정] | B2 근거 약함 | m2 스파이크로 실측 |
| R10 | 포털 SDK 통신 ↔ D13-2 "비네트워크" 해석 | 등급분류 구분 | 3팀 확인 (9.4) |
| R11 | 힌트 버튼을 첫 판 조작 입력으로 볼지 | `gameplayStart` 시점 | Poki 문의 또는 칸 놓기만으로 한정 (6.1) |
| R12 | Poki Phaser 플러그인 장면 단위 자동 start ↔ 첫 입력 규칙 | ADR-L2-05 (16.1) 선택지 C 기각 근거 | 엔진 = Phaser 선택 시 m2 재확인 |

- 인계: m4 = 3.1 렌더 계약 (`render`·`seq*` 스냅샷, `hitTest(layout,…)`) 동일성 확인 / 8팀 = 2.3 ES 모듈 변환·2.4 연쇄 번짐 코어 추출·4.4 스키마 검사 (D6 이후) / m2 = 엔진 선택·12장 / 3팀 = R1 / 5부서 = 9.2 ③ 화면 점검

## 15. 부록: 출처

| ID | 내용 | URL | 수준 |
|:---:|---|---|:---:|
| S1 | Poki HTML5 SDK: init·gameLoadingFinished·gameplayStart/Stop·commercialBreak·rewardedBreak, 음소거·키보드 비활성 | https://developers.poki.com/guide/sdk-html5 | [확인] |
| S2 | CG 영상 광고 `requestAd('midgame'∣'rewarded', {adStarted, adFinished, adError})`, 음소거·일시정지 | https://docs.crazygames.com/sdk/video-ads | [확인] |
| S3 | CG game 모듈 gameplayStart/Stop·loadingStart/Stop·happytime | https://docs.crazygames.com/sdk/game/ | [확인] |
| S4 | CG SDK 스크립트·`init()`·`environment` | https://docs.crazygames.com/sdk/intro/ | [확인] |
| S5 | CG 광고 요구사항 (SDK 광고만, 3분 1회, 시작 직후 금지, 실제 시작 시 음소거) | https://docs.crazygames.com/requirements/ads/ | [확인] |
| S6 | Poki 요구사항 (외부 요청 차단, localStorage try/catch, 크기 상한) | https://sdk.poki.com/requirements , https://sdk.poki.com/external-resources | [미확인] (검색 요약만, 원문 미열람) |
| S7 | GD 이벤트·`showAd`·일시정지+음소거 / 보상형 `preloadAd`·`showAd('rewarded')` | https://github.com/GameDistribution/GD-HTML5 , https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation , https://github.com/GameDistribution/GD-HTML5/wiki/Rewarded-Ads | [확인] |
| S8 | Web Storage 출처당 5 MiB, `QuotaExceededError`, iframe 분할 | https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria | [확인] |
| S9 | App Store 심사 지침 4.2 최소 기능 | https://developer.apple.com/app-store/review/guidelines/#minimum-functionality | [확인] |
| S10 | TWA 정의·Digital Asset Links·Chrome 72+ | https://developer.chrome.com/docs/android/trusted-web-activity | [확인] |
| S11 | Capacitor 정의 | https://capacitorjs.com/docs | [확인] |
| S12 | Poki Phaser 플러그인: `loadingSceneKey`·`gameplaySceneKey` 장면 시작 시 자동 start/stop, `autoCommercialBreak` 권장 켬, 광고 중 입력·오디오 차단 | https://developers.poki.com/guide/sdk-phaser | [확인] (열람 2026-12-08) |
| S13 | 자동 재생: Web Audio `start()` 를 사용자 입력 밖에서 호출 시 자동 재생 규칙 대상 | https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay | [확인] |
| S14 | `AudioContext.resume()` = 일시정지된 시간 진행 재개, Promise 반환 | https://developer.mozilla.org/en-US/docs/Web/API/AudioContext/resume | [확인] |
| S25 | Poki 웹 게임 엔진 안내: 초기 5MB·총 8MB 권장 | https://developers.poki.com/guide/web-game-engines | [확인: m1·m2 열람 결과 인용] |
| S28 | Poki 품질 요구: `gameplayStart` = 첫 입력, 중복 금지, 광고 중 이벤트 금지, MB 수치 없음 | https://developers.poki.com/guide/requirements-quality | [확인: m1 4.2·5장 열람 결과 인용] |
| L4 | 렌더 명령 스냅샷 방식 | `docs/60_engineering/lead-2/members/m4_reuse-and-test-strategy.md` 6.1 | [확인: 열람] |
| L5 | 기준값 (D12-9 G0, D13-2 제약) | `docs/00_foundation/baseline-values.md` 1·4·6장 | [확인: 열람] |
| L1 | 시제품 엔진 API·순수 모듈 | `docs/80_gameplay/prototypes/engine/overpaint-engine.js` | [확인: 열람] |
| L2 | 판 묶음 구조 | `docs/80_gameplay/boards/daily_2027.json` | [확인: 실행] |
| L3 | 스파이크 | `docs/60_engineering/lead-2/members/spike/m3_runtime_verify.js` | [확인: 실행] |

## 16. ADR 초안 2건

### 16.1 ADR-L2-05 포털 SDK 추상화

| 항목 | 내용 |
|---|---|
| 상태 | **제안** (6부서 lead-2 → 부서장 채택 대기) |
| 날짜 | 2026-12-08 |
| 맥락 | 포털 3곳 (Poki → 거절 시 CG + GD, D2) SDK 이름·이벤트·광고 호출 차이 (7.2) / 외부 요청 = 포털 SDK 1개 (9.1) / Poki 첫 입력 start 규칙 (6.1) |
| 결정 | **A. 단일 인터페이스 + 빌드 시 1구현 주입** |

| 기준 | A. 단일 인터페이스 + 빌드 시 1구현 주입 | B. 단일 인터페이스 + 런타임 포털 감지 | C. 포털 전용 직접 호출 (Poki Phaser 플러그인 등) |
|---|---|---|---|
| 방식 | 빌드 인자 `portal=` → 구현 1개 + SDK `<script>` 1개 포함 | 도메인·`window` 객체 검사 후 구현 선택, 3구현 모두 포함 | 셸·장면에서 `PokiSDK.*` 직접 호출, Phaser 는 `@poki/phaser-3` 플러그인 [확인: S12] |
| 외부 요청 | 빌드당 SDK 1개 (9.1 충족) | 감지 전 후보 SDK 로드 위험 [추정] | 1개 |
| 셸 포털 분기 | 0 | 0 (감지부 1곳) | 포털 수만큼 |
| 첫 입력 start 규칙 (S28) | 셸이 시점 통제 → 충족 | 충족 | 플러그인 = 장면 시작 시 자동 `gameplayStart` + `autoCommercialBreak` 기본 켬 [확인: S12] → 첫 입력 규칙과 어긋남 [추정] |
| 엔진 결합 | 0 (엔진 무관) | 0 | Phaser 고정 (m2 엔진 선택 제약) |
| 시험 | 로컬 더미 `calls[]` 단언 | 감지 분기 시험 추가 | 포털별 실기 시험만 |
| 오감지 위험 | 0 (빌드 시 고정) | 포털 iframe 도메인 변경 시 오감지 [추정] | 0 |
| 크기 | 구현 1개분 | 구현 3개분 (수 KB [추정]) | 플러그인 + 엔진 |

- 결과 (좋음): 셸 = 7.1 인터페이스만 호출, 상태도 SDK 지점 시험 = Node 에서 로컬 더미로 자동화
- 결과 (좋음): D13-2 "자체 서버 통신 0" 검증 단순 (빌드 산출물 외부 주소 = SDK 1개)
- 결과 (나쁨): 포털 수만큼 빌드 산출물 (3 + 로컬 1 = 4종) → 빌드 스크립트·제출 관리 필요 (m5 인계)
- 결과 (나쁨): Poki 플러그인의 자동 음소거·입력 차단 이점 상실 → 7.3 규칙을 셸에서 직접 구현
- 되돌림 조건 1: 포털 1곳이 "빌드 1개로 여러 포털 배포" 를 요구 → B 로 전환 (감지부만 추가, 셸 불변)
- 되돌림 조건 2: 엔진 = Phaser 확정 + Poki 가 플러그인 사용을 심사 요건화 → C 를 Poki 구현 내부에만 한정 적용 (인터페이스 유지)
- 되돌림 비용: A → B = 감지 함수 1개 + 구현 3개 동시 포함 [추정], 셸·코어 변경 0

### 16.2 ADR-L2-06 오디오 방식

| 항목 | 내용 |
|---|---|
| 상태 | **제안** |
| 날짜 | 2026-12-08 |
| 맥락 | 클리어 연출 = 코어 `clearMoment` 가 `tones`·`toneMs` 반환 (2.3) / 시제품 HTML 이 이미 `AudioContext` 사용 [확인: 실행 grep `80_gameplay/prototypes/overpaint-order.html`] / 빌드 < 10MB (D13-2), 첫 다운로드 ≤ 500KB 제안 (m2) / 광고 중 음소거 필수 (7.3) |
| 결정 | **A. 합성음 (WebAudio 발진기)** + 음소거 토글, 음원 파일 0 |

| 기준 | A. 합성음 WebAudio | B. 음원 파일 (ogg·mp3) | C. 무음 |
|---|---|---|---|
| 용량 | 0 B (코드 수백 B [추정]) | 효과음 수 개 = 수십 KB~ [추정] | 0 B |
| 라이선스 | 해당 없음 | 자산별 CC0 확인·기록 필요 (법률 결정 5) | 해당 없음 |
| 자동 재생 제약 | 사용자 입력 밖 `start()` = 자동 재생 규칙 대상 [확인: S13] → 첫 판 조작 입력 때 `resume()` | 같음 + 디코딩 대기 | 없음 |
| 광고 중 음소거 | `AudioContext.suspend()`/`resume()` 1곳 [확인: S14] | 같음 + 재생 중 소스 정지 | 불필요 |
| 재미 (클리어 순간 음정 상승) | 코어 `tones` 그대로 재생 → 시제품과 동일 | 음색 품질 ↑ 가능 | 연출 약화 (5부서 판단 대상) |
| 접근성 | 소리 = 보조 신호, 화면 기호 병기 유지 | 같음 | 같음 |

- 결과 (좋음): 오디오 자산 0 B, 외부 요청 0, 라이선스 검토 대상 0
- 결과 (좋음): `tones` = 코어 순수 출력 → 음 순서도 단위 시험 대상 (스냅샷)
- 결과 (나쁨): 음색 단조 → 5부서 소리 시안 (`free-asset-production` 경로) 결과에 따라 B 재검토
- 되돌림 조건: E0 관찰에서 "소리 품질" 부정 의견 다수 또는 5부서가 음원 자산 요구 → B (CC0 자산만, 합계 ≤ 100KB [추정])
- 오디오 모듈 API (2.2 #6) 불변 → A ↔ B 교체 = 모듈 내부만
- 무음(C) = 기본 설정값 아님, 사용자 음소거 토글로만 제공
