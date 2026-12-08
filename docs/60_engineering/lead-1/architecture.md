# 덧칠 순서+ 웹 우선 클라이언트 아키텍처 (6부서 통합 설계 본문)

> 구분: **통합 본문 (기준안 = 2안 재판정)**, 결정별 출처 = `docs/60_engineering/_adoption.md` 2장 / 보완본 = `docs/60_engineering/adopted/architecture-addendum.md`
> 적용 규칙: 본문 + 보완본 함께 적용, 충돌 시 보완본 우선 ※ 예외: **형·시그니처 = 이 문서 2.5 우선** (보완본 형 표기 = 2.5 와 같게 유지, 다르면 2.5 기준)
> 검수 1회차 보완 (Q2·Q3·Q4): 2.5 형 전부 정의, 2.7 추적표 신설, 3.2 스키마 = mode 분기 (보완본 5장 전문), 4.1 상태도 통합, 4.3 매핑 행 추가, 4.4 판별 = 자기 출처
> 검수 2회차 보완 (Q2·Q3·Q7): 2.1·2.7 `ClockPort` 연결, 2.5 `SavePort` ← `KeyValueStore` 주입·`RenderPort` DOM 형 제거·원문 → TS 대응표 2.5.1·chain 오류 원문 대조표 2.5.2·`aha_rule` 1종, 4.2 전이 18~23 추가, 6.3 = 보완본 7.2 산식 기준
> 검수 3회차 정정 (2026-12-08): Q2 (4.2 전이 1 init 순서·전이 24~27, 2.5 L2·셸·CLI 시그니처, 2.1·2.2 셸·ClockPort, 보완본 3장 형 이관) / Q3 (전이 20 chain 원문 정정, ChainAction 분리, 2.5.1 2행, `answer_format?`, 2.5.2 [제안]) / Q7 (6.1·6.3 최악값) / Q10 (8.2 처리방침 = 문구 표시) / 메인 결정 기호 M5 → MD5 (시험 M1~M18 과 분리)

> 결론: vanilla TypeScript + Canvas 2D, 런타임 의존성 0, 순수 코어 ← 상태 기계 ← 포트 어댑터 단방향 구조, 보드 = 빌드 시 생성 JSON 팩 내장, 포털 = `PortalAdapter` 1개 + 어댑터, 실행 시 판별 (자기 출처 우선), **G2 동결본 범위 = 메인 결정 MD5 (권고 = Poki + mock)** (정정: 구 기호 M5 → MD5, 검수 3회차)
> 실측 근거: 엔진+기호+렌더러 스케치+1년 팩+캠페인 한 파일 gzip **29,372 B** (Poki 초기 5 MB 의 0.6%), 365판 생성 31.5초 → 기기 생성 금지
> 대상: 8팀(E0-0 + IP-08 후 구현), 4·5부서, 검수팀 / 원자료: `members/02_architecture.md`, `members/04_spike-measurements.md`, `spike/out-canvas-sketch.txt`

> 주의: 설계 문서. 코드 착수 = E0-0 통과 + IP-08 완료 후 (`baseline-values.md` 1장 구현 착수 조건, D6·D12-9). TS 블록 = 시그니처 명세

> 표기: `[확인: 열람]` 직접 읽음 / `[확인: 실행]` node 내장 기능으로 측정 / `[미확인]` 미측정·미열람 / `[제안]` 팀장 결정, 메인 승인 전 / `[추정]` 근거 있는 가정. 웹 출처 W1~W14 = 부록 A

## 목차

1. 결론 (결정 10개)
2. 모듈 구조와 공개 인터페이스
3. 보드 팩 JSON 스키마
4. 게임 상태 기계·포털 이벤트
5. 생성 위치와 결정성
6. 성능 예산
7. 오프라인·저장
8. 보안·개인정보
9. 앱 경로 (보류)
10. 미확인·위험
- 부록 A. 출처 / 부록 B. 기준값 인용표

## 1. 결론 (결정 10개)

| # | 결정 | 근거 | 상태 |
|:---:|---|---|:---:|
| 1 | vanilla TS + Canvas 2D, 런타임 의존성 0, 단일 정적 번들 | ADR-001 | [제안] |
| 2 | 4층 단방향: L0 타입 ← L1 코어(규칙·팩·i18n·포트 계약) ← L2 게임 ← L3 어댑터 ← L4 셸 | 2.4 | [제안] |
| 3 | 규칙 엔진 = `overpaint-engine.js` 686줄 TS 이식, 공개 함수 이름·의미 유지 | ADR-003, 157 테스트 경로 | [제안] |
| 4 | 대조군 '연쇄 번짐' = 같은 `RuleEngine` 계약의 별도 모드 모듈, 손설계 6판 팩 | 동결본 `chain-bloom-e00.html` 92~99행 [확인: 열람] | [제안] |
| 5 | 보드 = 빌드 시 Python 생성 → `schema_version` 2 팩 → 번들 내장, 실행 시 = 검증·재생만 | ADR-002, 5장 | [제안] |
| 6 | `aha_*` = **생성 Python (`gen_core.py`), 대조 TS `ahaOf` (팩 파이프라인 P13)**, `hint` 용 `solveTrace` 는 런타임 유지 | 5.4 | [제안] |
| 7 | 포털 = `PortalAdapter` + 어댑터, 실행 시 판별, 동결본 1개 = 포함 어댑터 범위는 MD5 (권고 B: poki·mock) | ADR-004 3장, D12-8 | [제안] |
| 8 | 원격 SDK 스크립트 로드 = 전략 7장 #4 사용자 승인 전 0회 | 9팀 `03_strategy-verdict.md` 7장 | 고정 |
| 9 | 저장 = localStorage 단일 키 + 스키마 버전 + 이전 체인 + 손상 보관, 실패 시 메모리 진행 | 7장 | [제안] |
| 10 | 앱 = 보류 (D2). 재개 시 Android TWA 1순위, iOS 래퍼 = 4.2 위험 + 현금 상한 초과로 조건부 | 9장 | 보류 |

## 2. 모듈 구조와 공개 인터페이스

### 2.1 모듈 목록 (필수 9 + 게임·셸·타입)

| # | 모듈 | 폴더 [제안] | 층 | 실행 시 | 역할 |
|:---:|---|---|:---:|:---:|---|
| 1 | 규칙 엔진 | `src/core/rules/` (`overpaint`, `chain`) | L1 | O | 판정·되감기·힌트·`solveTrace`·`verifyBoard` |
| 2 | 보드 생성기 | `tools/gen/` (Python `gen_core.py`·`gen_boards.py`) | 빌드 | X | 시드 → 판 → 조건 걸러내기 → `aha_*` 계산 기록 |
| 3 | 일일 팩 파이프라인 | `tools/pack/` (node) | 빌드 | X | v1 → v2, `aha_*` ↔ TS `ahaOf` 대조, 검증, 해시 |
| 4 | 팩 로더 | `src/core/pack/` | L1 | O | 스키마·해시 검증, 날짜 → 판 |
| 5 | 렌더러 | `src/ports/render/` | L3 | O | Canvas 2D 판 + DOM 버튼·문구 |
| 6 | 입력 | `src/ports/input/` | L3 | O | Pointer Events·키보드 → 명령 |
| 7 | 오디오 | `src/ports/audio/` | L3 | O | Web Audio 합성, 파일 0 (ADR-006) |
| 8 | 저장 | `src/ports/save/` | L3 | O | localStorage 직렬화·이전·복구 |
| 9 | 포털 SDK 어댑터 | `src/ports/portal/` (`poki`·`cg`·`gd`·`mock`) | L3 | O | 로딩·플레이 신호·광고 |
| 10 | i18n | `src/core/i18n/` | L1 | O | 키 → ko/en |
| 11 | 게임(상태 기계) | `src/game/` | L2 | O | 4장 |
| 12 | 앱 셸 | `src/main.ts` (`boot`, 2.5) + `src/shell/index.html` (진입 문서: 빈 격자 마크업·CSP `<meta>`·번들 인라인 자리) | L4 | O | 포털 판별·주입·부팅 (검수 3회차: `index.html` 행 추가) |
| 13 | 시계 | `src/ports/clock/` (`ClockPort`) | L3 | O | `now()`·`localDate()` → 일일 판 날짜·연출 타이머, L1·L2 시계 직접 참조 0 (검수 2회차) |
| - | 공용 타입 | `src/core/types.ts` | L0 | O | 판·상태·명령 |

### 2.2 구조도 (실행 시)

```mermaid
flowchart TB
  M([앱 셸 L4]) --> G[게임 상태 기계 L2]
  M --> P[어댑터 L3: 렌더·입력·오디오·저장·포털]
  M --> CK[ClockPort L3: now·localDate]
  CK -. 구현 .-> PI
  G -. 계약만 .-> CK
  G --> R[규칙 엔진 L1]
  G --> K[팩 로더 L1]
  G --> I[i18n L1]
  G -. 계약만 .-> PI[포트 계약 L1]
  P -. 구현 .-> PI
  K --> R
  R --> T[공용 타입 L0]
```

- 검수 3회차: `ClockPort` 노드 추가 (셸 생성·주입, L2 = 계약만 참조, L1 시계 참조 0 = 2.4 #2)

### 2.3 구조도 (빌드 시)

```mermaid
flowchart LR
  A([시드·요일 사양]) --> B[Python 생성기: 판 + aha 계산]
  B --> C[v1 묶음 JSON + aha]
  C --> D[팩 파이프라인: TS ahaOf 대조]
  D --> E{검증 V1~V10}
  E -->|실패| F([빌드 중단])
  E -->|통과| H[v2 팩 + sha256 → packs.lock]
  H --> J([번들 내장])
```

### 2.4 단방향 의존 규칙

1) import 방향: L4 → L3 → L2 → L1 → L0 만
2) L1 = DOM·`window`·`localStorage`·시계·난수 참조 0
3) L2 = 포트 계약만 참조, 어댑터 import 금지 (셸 주입)
4) L3 어댑터끼리 import 금지, 협업 = 게임 이벤트
5) 빌드 도구 ↔ 실행 코드 import 금지
   - 예외: 팩 파이프라인이 L1 규칙 엔진을 읽기 전용 재사용 (정의 원본 1개)
6) 강제 = node 내장 스크립트 import 경계 검사 (`test-strategy.md` X2)

### 2.5 공개 TS 인터페이스

- 원본 대응: `overpaint-engine.js` 공개 항목 49개 (상수 6 + 함수 43) [확인: 실행, m2]
- 좌표 = 0부터 `{r, c}` / 칸 번호 = `r·n + c`
- 검수 1회차 보완 (Q2): `ViewModel`·`UiCommand`·`UiState`·`Layout`·`Pack`·`PackBoard`·`SaveData`·`ErrorCode`·`ChainRules`·`ChainAction` 정의, `hit`·`hitTest` 반환형 = `HitTarget` 하나로 통일

```ts
// ===== L0 core/types.ts =====
type Color = 'R' | 'B' | 'Y' | 'G' | 'P' | 'O';
type Cell = Color | null;
interface Board { id: string; n: number; K: number; colors: Color[]; target: Cell[]; S: number | null; }
interface Drop { color: Color; r: number; c: number; }
interface PlayState { S: number | null; s: number | null; u: number; drops: Drop[]; attempt: number;
  gaveUp: boolean; hintsLeft: number; hintUsed: boolean; answerViewed: boolean;
  last: { drops: Drop[]; gaveUp: boolean } | null; }
type PhaseCode = 'progress' | 'nospare' | 'mismatch' | 'success' | 'fail';      // 보완본 6장 국면 코드
// 엔진 fail 13건 전수 = 13종 (보완본 6장 표, overpaint-engine.js 188~566행)
type ErrorCode = 'E_DROP_PHASE' | 'E_COLOR_ABSENT' | 'E_OUT_OF_BOARD' | 'E_COLOR_USED' | 'E_CELL_HAS_DROP'
  | 'E_REWIND_PHASE' | 'E_NOT_DROPPED' | 'E_ALREADY_ENDED' | 'E_RETRY_NOT_FAILED' | 'E_ANSWER_NOT_FAILED'
  | 'E_HINT_PHASE' | 'E_HINT_USED' | 'E_HINT_NO_STEP';
type ChainErrorCode = 'E_CHAIN_OUT_OF_BOARD' | 'E_CHAIN_ON_BLOB' | 'E_CHAIN_ENDED';   // 대조군 전용 3종
type Result<T, E extends string = ErrorCode> =
  | { ok: true; state: T }
  | { ok: false; error: E; phase?: PhaseCode };   // phase = E_DROP_PHASE·E_REWIND_PHASE 만 (원문 문자열의 국면 매개변수)
type HitTarget = { kind: 'cell'; r: number; c: number } | { kind: 'chip'; color: Color }
  | { kind: 'ui'; id: UiId } | null;                                              // RenderPort.hit = view.hitTest 반환형
type UiId = 'rewind' | 'hint' | 'giveUp' | 'retry' | 'viewAnswer' | 'next' | 'menu' | 'settings'
  | 'sound' | 'zoomTarget' | 'privacy';

// ===== L1 core/rules — 모드 공통 계약 =====
interface RuleEngine<B, S, A, E extends string> {
  readonly mode: 'overpaint' | 'chain';
  newGame(board: B): S;
  apply(board: B, st: S, action: A): Result<S, E>;
  phase(board: B, st: S): PhaseCode;
  isTerminal(board: B, st: S): boolean;
}
interface OverpaintRules extends RuleEngine<Board, PlayState, OverpaintAction, ErrorCode> {
  paint(n: number, drops: Drop[]): Cell[];
  rewindPreview(st: PlayState, color: Color): Color[];            // 원문 201행: 돌아올 색 목록
  feedback(b: Board, st: PlayState): { marks: string[]; divergeAt: number; color: Color } | null;  // 원문 index → divergeAt, text 제거 (2.5.1)
  starsOf(b: Board, st: PlayState): 1 | 2 | 3 | null;
  gradeOf(u: number): 1 | 2 | 3;                                   // 원문 246행 그대로
  grade(b: Board, st: PlayState): GradeResult | null;               // 원문 248행, 한글 label → 코드 (2.5.1)
  hint(b: Board, st: PlayState): Hint | null;                       // solveTrace 사용
  useHint(b: Board, st: PlayState): HintResult;                     // = apply({t:'hint'}), 원문 561행 hint 필드 유지
  clearMoment(b: Board, st: PlayState, aha: Aha): ClearMoment | null;  // 원문 2인자 → aha 주입 (2.5.1)
  verifyBoard(b: Board): { unique: boolean; noGuess: boolean; need: number; pass: boolean };
}
type OverpaintAction = { t: 'drop'; color: Color; r: number; c: number } | { t: 'rewind'; color: Color }
  | { t: 'giveUp' } | { t: 'retry' } | { t: 'viewAnswer' } | { t: 'hint' };
type AhaRule = '순서' | '마지막 확정';            // 내부 코드 = 팩 값 1종 (원문 RULES.order·'마지막 확정' 그대로, 영문 코드 0)
type HintRule = '모양' | '빈칸' | '점유' | '순서';  // 원문 RULES 4값 그대로, 화면 문구 = i18n 'rule.' + 값
interface Aha { color: Color; cells: number[]; rule: AhaRule; }   // cells = 칸 번호 (팩 aha_cells), 원문 [r,c] → 변환 1곳 (3.1 #4)
interface Hint { cell: [number, number]; rule: HintRule; }
type HintResult = { ok: true; state: PlayState; hint: Hint } | { ok: false; error: ErrorCode };  // apply 의 hint 행동도 같은 형
type GradeLabel = 'practice' | 'answerViewed' | 'retryDone' | 'grade';   // 원문 '연습'·'정답 열람'·'재도전 완료'·'N등급'
interface GradeResult { grade: 1 | 2 | 3 | null; label: GradeLabel; hint?: boolean; }
interface ClearMoment { seq: Drop[]; key: number; keyColor: Color; keyRule: AhaRule; keyCells: [number, number][];
  stars: 1 | 2 | 3; rewinds: number; tones: number[]; stepMs: 220; toneMs: 180; }

// ===== L1 core/rules/chain — 대조군 (동결본 chain-bloom-e00.html 74~99·150~232행 기준, 1팀 + 8팀 명세 2027-01-04 [제안]) =====
type ChainColor = 'R' | 'B' | 'Y' | 'G';
interface ChainBoard { id: string; n: 6; blobs: [number, number, ChainColor][]; tries: number;
  tap: [number, number]; m: { chain_len: number; solutions: number }; goal_key: string; tip_key: string; }
interface ChainState { triesLeft: number; used: number; popped: number[]; lastWaves: number[][] | null; }
// 검수 3회차 정정 (Q3): 구 { t: 'retry' } 1종 → autoRestart / retry 2종 분리 (원문 122·193·218·219행 [확인: 열람 2026-12-08])
type ChainAction = { t: 'tap'; r: number; c: number }
  | { t: 'autoRestart' }   // 실패 탭 + triesLeft > 0 → 1,100 ms 뒤 상태 기계 발행 (입력 아님), 칠·터짐 초기화, triesLeft·used 유지 (원문 193행 startStage(true))
  | { t: 'retry' };        // triesLeft 0 실패시트 "다시 하기" 또는 "이 판 처음부터" 버튼 → triesLeft 3·used 0 복구 (원문 122·218·219행 startStage())
interface ChainRules extends RuleEngine<ChainBoard, ChainState, ChainAction, ChainErrorCode> {
  simulate(b: ChainBoard, r: number, c: number): { popped: number[]; waves: number[][] };  // 파동별 터진 칸 번호
  solutions(b: ChainBoard): number[];                         // 전 알 터지는 빈 칸 번호 (팩 m.solutions 대조)
  starsOf(b: ChainBoard, st: ChainState): 1 | 2 | 3 | null;  // used 1 = 3, 2 = 2, 3 = 1 (샘플 203행)
}
// apply 규칙 (원문 행 대조 = 2.5.2): tap 판 밖 → E_CHAIN_OUT_OF_BOARD / 알 칸 → E_CHAIN_ON_BLOB (시도 소모 0, 샘플 230행) /
//            종료 후 → E_CHAIN_ENDED / 그 밖 → triesLeft −1, used +1, 전부 터짐 = success, triesLeft 0 = fail
//            실패 후 시도 남음 = autoRestart (칠·터짐 초기화, tries·used 유지, 샘플 193행) / 시도 0 = 실패시트 → retry (시도 3회 복구, 샘플 191·218행)

// ===== L1 core/pack =====
interface PackBoard {                       // 팩 JSON boards[] 1개 (보완본 5장 스키마 $defs/board)
  id: string; n: number; k: number; S: number | null; target: string; answer: string;
  m: Record<string, number | number[]>; seed: number | null; serial: number;
  date?: string; weekday?: string; spec?: string; stage?: number; learn?: string;
  aha_color: Color; aha_cells: number[]; aha_rule: AhaRule; }
type Pack =                                  // 검수 3회차: answer_format? 추가 (스키마 `overpaint-pack-v2.schema.json` 26행·3.3 표 유지 필드)
  | { format: 'overpaint-boards-v1'; schema_version: 2; mode: 'overpaint'; kind: 'daily' | 'campaign' | 'tutorial';
      year?: number; colors: 'RBYGPO'; blank: '.'; shape: 'cross'; answer_format?: string;
      generator: { tool: string; version: string; criteria: string }; content_sha256: string; boards: PackBoard[] }
  | { format: 'overpaint-boards-v1'; schema_version: 2; mode: 'chain'; kind: 'chain'; colors: 'RBYG';
      shape: 'per_color'; generator?: { tool: 'hand'; version: string }; content_sha256: string; boards: ChainBoard[] };
type PackError = 'P_SCHEMA' | 'P_HASH' | 'P_REPLAY';      // 스키마 / sha256 / 오늘 판 paint(answer) ≠ target
interface PackLoader {
  load(raw: unknown): Result<Pack, PackError>;
  toBoard(pb: PackBoard): Board;                           // target 문자열 → Cell[], k → K, colors 추출
  boardForDate(pack: Pack, localDate: string): PackBoard | null;
  boardById(pack: Pack, id: string): PackBoard | ChainBoard | null;
}
// ===== L1 core/i18n =====
type Locale = 'ko' | 'en';
interface I18n { locale: Locale; t(key: string, params?: Record<string, string | number>): string; }
// 오류 키 = 'err.' + ErrorCode 소문자 (예 err.e_color_used), 국면 = 'phase.' + PhaseCode

// ===== L2 game — 상태 기계 =====
type Screen = '부팅' | '로딩' | '메뉴' | '판표시' | '플레이' | '클리어연출' | '결과시트' | '실패시트'
  | '정답보기' | '광고지점' | '다음판' | '일시정지' | '오류';                    // 4.1 상태도와 같은 이름
interface UiState { screen: Screen; mode: 'overpaint' | 'chain'; boardId: string | null;
  selColor: Color | null; pressCell: number | null; zoomTarget: boolean; muted: boolean;
  reducedMotion: boolean; locale: Locale; inputEnabled: boolean; sheet: 'none' | 'result' | 'fail' | 'error';
  errorKey: string | null; }
type UiCommand =                                            // InputPort → 상태 기계 (입력 1개 = 명령 1개)
  | { t: 'press'; target: HitTarget } | { t: 'release'; target: HitTarget } | { t: 'cancel' }
  | { t: 'key'; key: 'Z' | 'H' | 'T' | 'Escape' }
  | { t: 'ui'; id: UiId } | { t: 'visibility'; hidden: boolean } | { t: 'resize'; w: number; h: number; dpr: number };
interface ViewModel {                                       // selectVM(board, st, ui) 순수 산출 (보완본 3장)
  screen: Screen; n: number; cells: Cell[]; target: Cell[]; marks: string[] | null; divergeAt: number | null;
  chips: { color: Color; used: boolean; selected: boolean }[]; rewindsLeft: number | null; stars: 1 | 2 | 3 | null;
  phase: PhaseCode; hintCell: [number, number] | null; textKeys: { slot: string; key: string; params?: Record<string, string | number> }[];
  chain?: { blobs: [number, number, ChainColor][]; popped: number[]; triesLeft: number }; }
interface Rect { x: number; y: number; w: number; h: number; }
interface Layout {                                          // layout(vm, vp) 순수 산출 = 히트 판정 원본
  vp: { w: number; h: number; dpr: number }; cell: number; board: Rect; target: Rect | null;
  chips: { color: Color; rect: Rect }[]; buttons: { id: UiId; rect: Rect }[]; }

// ===== L2 game — 상태 기계 공개 함수 (검수 3회차 Q2 신설, [제안]) =====
interface GameDeps { rules: { overpaint: OverpaintRules; chain: ChainRules }; loader: PackLoader;
  packsRaw: { overpaint: unknown; chain: unknown };          // 번들 내장 JSON, 검증 = 로딩 상태에서 loader.load
  render: RenderPort; input: InputPort; audio: AudioPort; save: SavePort; clock: ClockPort; i18n: I18n;
  portal: PortalAdapter; }                                   // PortalAdapter = ADR-004 4장
type AdOutcome = 'shown' | 'skipped' | 'error' | 'timeout';
type GameEvent =                                             // 입력 아닌 내부 사건 (셸·타이머·어댑터 → 상태 기계)
  | { t: 'initDone'; ok: boolean } | { t: 'fxDone' } | { t: 'adDone'; outcome: AdOutcome }
  | { t: 'chainRestart' }                                    // 1,100 ms 타이머 → ChainAction autoRestart (원문 193행)
  | { t: 'runtimeError'; where: 'rules' | 'render' | 'save' | 'audio' | 'unknown' };   // 전이 27
type GameCmd = UiCommand | GameEvent;
interface Game {
  start(): Promise<void>;                                    // 전이 1: await portal.init() (≤ 3초) → portal.loadingStart() → 로딩
  dispatch(cmd: GameCmd): void;                              // 명령 1개 = 전이 0~1회 (4.2), 동기, 예외 → runtimeError 로 변환
  readonly ui: Readonly<UiState>;
  onScreen(cb: (s: Screen) => void): void;                   // 시험 ST1~ST7·M1~M18 관찰용
  dispose(): void; }                                         // 타이머·리스너 해제
declare function createGame(deps: GameDeps): Game;

// ===== L2 game/view — 순수 계산 (보완본 3장에서 이관, 검수 3회차 Q2 5) =====
declare function selectVM(board: Board | ChainBoard, st: PlayState | ChainState, ui: UiState): ViewModel;
declare function layout(vm: ViewModel, vp: { w: number; h: number; dpr: number }): Layout;
declare function render(vm: ViewModel, vp: { w: number; h: number; dpr: number }): Command[];   // 멱등 → 스냅샷 대상
declare function hitTest(L: Layout, x: number, y: number): HitTarget;
declare function seqClear(vm: ViewModel, vp: { w: number; h: number; dpr: number }, m: ClearMoment, reducedMotion: boolean): Frame[];
type Command = { op: 'rect' | 'glyph' | 'text' | 'line' | 'circle'; x: number; y: number;
  w?: number; h?: number; fill?: string; glyph?: Color; text?: string; alpha?: number };   // text = i18n 키만
type Frame = { atMs: number; commands: Command[]; tone?: number };
// L3 ports/render/canvas2d 실행기 (유일 Canvas 참조): exec(ctx, cmds: Command[]): void / play(frames: Frame[]): Promise<void>

// ===== L4 셸 src/main.ts (검수 3회차 Q2 신설, [제안]) =====
interface BootEnv { root: HTMLElement; win: Window; included: PortalId[]; }   // included = 동결본 포함 어댑터 (MD5)
declare function boot(env: BootEnv): Promise<Game>;
// 순서: ① detectPortal (ADR-004 6장) ② 어댑터 생성 (render·input·audio·save(portal.storage)·clock·portal)
//       ③ createGame(deps) ④ game.start() ⑤ 전역 error·unhandledrejection → dispatch({t:'runtimeError'})

// ===== L1 포트 계약 (DOM·Canvas 형 참조 0) =====
interface RenderPort { draw(view: ViewModel): void;           // 검수 2회차: mount(HTMLElement) 제거 → L3 생성자 인자
  playClear(m: ClearMoment, reducedMotion: boolean): Promise<void>; cancelFx(): void;
  hit(px: number, py: number): HitTarget; }                // = hitTest(현재 Layout, px, py)
// L3 생성자 (셸 L4 만 호출): createCanvasRender(root: HTMLElement): RenderPort
interface InputPort { onCommand(cb: (cmd: UiCommand) => void): void; setEnabled(on: boolean): void; }
interface AudioPort { unlock(): void; tones(freqs: number[], stepMs: number, keyIndex: number): void;
  setMuted(muted: boolean): void; stopAll(): void; }
interface SaveData { v: 2; pack: Record<'overpaint' | 'chain', string>; cur: string | null;
  games: Record<string, PlayState | ChainState>; results: Record<string, { label: string; stars: 1 | 2 | 3 | null }>;
  daily: { date: string; id: string; done: boolean } | null; streak: { count: number; lastDate: string } | null;
  settings: { sound: boolean; reducedMotion: boolean; locale: Locale | null; zoomTarget: boolean };
  tutorial: number; chain: Record<string, number>; }       // 7.2 표와 같은 필드
interface KeyValueStore { getItem(k: string): string | null; setItem(k: string, v: string): void; removeItem(k: string): void; }
// ADR-004 4장 KeyValueStore = 이 정의 사본 (원본 = 여기)
interface SavePort { read(): SaveData | null; write(d: SaveData): { ok: boolean }; available(): boolean; }
// L3 생성자: createSavePort(store: KeyValueStore): SavePort — store = 셸이 portal.storage 주입
//   (CG = SDK.data, Poki·GD = localStorage 래퍼, mock = Map, setItem 예외 → 메모리 진행 = SV5·M12)
interface ClockPort { now(): number; localDate(): string; }  // localDate = 기기 현지 'YYYY-MM-DD' (5.3 #5), 시험 = 가짜 시계 주입 (CL1)
// PortalAdapter = ADR-004 4장 (이름 단일화: 구 PortalPort 폐기)
```

### 2.5.1 원문 → TS 대응표 (검수 2회차 신설, 원문 = `docs/80_gameplay/prototypes/engine/overpaint-engine.js`)

| 원문 (행) | 원문 시그니처·반환 | TS | 차이·사유 | 동등성 시험 |
|---|---|---|---|---|
| `clearMoment` (596) | `(board, st)`, 내부 `ahaOf(board)` 호출 | `(b, st, aha)` | 실행 번들 `ahaOf` 제외 (5.4) → 팩 `aha_*` 주입, `keyRule` 유지 | `clearMoment(b, st, ahaOf(b))` = 원문 출력 (CM1~CM3 이식, `aha.cells` 변환 후) |
| `useHint` (561) | `{ok, state, hint}` / `fail(…)` | `HintResult` (`hint` 필드 유지) | 구 `Result<PlayState>` 사용 시 `hint` 소실 → 전용 형 | S 계열 이식 단언 `hint.cell`·`hint.rule` |
| `hint` (548) | `{cell:[r,c], rule}`, rule = `RULES` 한글 값 | `Hint` (`HintRule` 4값) | 값 그대로 (코드 = 원문 값), 문구 = i18n | S 계열 |
| `gradeOf` (246) | `u ≤ 0 → 1, u = 1 → 2, 그 밖 3` | `gradeOf(u)` | 없음 | R 계열 이식 |
| `grade` (248) | `{grade, label: '연습'·'정답 열람'·'재도전 완료'·'N등급', hint}` | `GradeResult` | label 한글 → `GradeLabel` 코드 4종 (L1 화면 문구 0) | R 계열 이식 + 라벨 대응 4행 |
| `feedback` (258) | `{marks, index, color, text}` | `{marks, divergeAt, color}` | `index` → `divergeAt` 이름만, `text` 제거 (i18n) | R 계열 이식 |
| `ahaOf` (582) | `{color, cells:[[r,c]…], rule}` | 빌드 대조 전용 (P13) | 실행 번들 제외, `rule` 값 = `AhaRule` 1종 | P13·SC2 |
| `rewind` (208·217) | `{ok, state, returned: back}` (`back` = `rewindPreview` 결과) | `apply({t:'rewind', color})` → `Result<PlayState>` | `returned` 필드 제거 → 같은 값 = 호출 전 `rewindPreview(st, color)` (원문 211행 같은 함수) [제안, 검수 3회차] | R 계열 이식: `rewindPreview` 결과 = 원문 `returned` |
| `newGame` (137) | `(board, S)`, `S` 없음 = null | `newGame(board)` | `S` 인자 제거 → `board.S` 사용 / 원문 `retry` (229행) = `newGame(board, st.S)` → TS 내부 `st.S` 유지 [제안, 검수 3회차] | `newGame(b)` = 원문 `newGame(b, b.S)` 출력 동일 |

- `aha_rule` 내부 코드 = **1종 확정: 팩 값 `'순서'`·`'마지막 확정'` 그대로** (보완본 6장 #4 영문 코드 `order`/`last_fixed` = 폐기), 화면 문구 = i18n `aha.rule.` + 값 [제안]
- 한글 값을 코드로 쓰는 범위 = `AhaRule`·`HintRule` 2종 (원문·팩 호환), 오류·국면 = 영문 코드 (보완본 6장) 유지

### 2.5.2 대조군 chain 오류 3종 ↔ 원문 행 (검수 2회차 신설, 원문 = `docs/10_idea/fun-audit/samples/frozen/chain-bloom-e00.html`)

| 코드 | 원문 행 | 원문 동작 | TS 처리 |
|---|---:|---|---|
| `E_CHAIN_OUT_OF_BOARD` [제안] | 228 | `closest('.cell')` 없음 → `return` (DOM 이 판 밖 입력 차단, 원문 오류 없음) | 좌표 입력 → 코어가 판 밖 판정, 시도 소모 0 (원문 무동작 → 오류 코드 승격 = 6부서 제안) |
| `E_CHAIN_ON_BLOB` | 230 | `st.blob[i]` → 안내 문구 + `return`, 시도 소모 0 | 같음, 문구 = i18n `err.e_chain_on_blob` |
| `E_CHAIN_ENDED` [제안] | 228 | `st.busy` → `return` (연쇄 진행 중·성공·실패 후, 156·197행에서 참, 원문 오류 없음) | 종료 후 입력 = 오류 / 연쇄 진행 중 = 셸 입력 차단 (`setEnabled(false)`) (원문 무동작 → 오류 코드 승격 = 6부서 제안) |

- 검수 3회차: `E_CHAIN_OUT_OF_BOARD`·`E_CHAIN_ENDED` = 원문은 `return` 만 (문구·오류 없음) → [제안] 표기, 1팀·8팀 명세 수령 시 확정 (10장 #5)

- 별: 203행 `used 1 = 3, 2 = 2, 그 밖 1` / 실패 후 재시작: 193행 `startStage(true)` (시도·사용 수 유지) / 시도 소진: 191행 [확인: 열람 2026-12-08]
- 다시 하기 (검수 3회차 추가): 191행 `tries <= 0` → `fail()` (212~217행, 버튼 "다시 하기") → 218행 `startStage()` → 122행 `tries: 3, used: 0` / "이 판 처음부터" 219행 `startStage()` 같음 [확인: 열람 2026-12-08]

### 2.5.3 셸·빌드 도구 CLI (검수 3회차 Q2 신설)

| 도구 | 실행 | 인자 | 출력 | 종료 코드 | 상태 |
|---|---|---|---|---|:---:|
| 셸 `boot` | `src/shell/index.html` 로드 → `boot(env)` | `BootEnv` (2.5) | `Game` (상태 = 로딩 진입) | - (예외 = 전이 27 오류 카드) | [제안] |
| `gen_boards.py` (현행) | `python docs/80_gameplay/tools/gen_boards.py` | `--out <파일>` (요약 출력 파일, 기본 표준 출력), `--criterion-e` (기준 E, 출력 = `boards/criterion_e/`) | `boards/campaign_v1.json`·`daily_2027.json`·`daily_2028.json`·`sample_readable.json` + 요약 글 | 0 = 정상 / 1 = `--out` 경로 누락 (`sys.exit` 문자열) 또는 미처리 예외 | [확인: 열람 `gen_boards.py` 3·203~215행] |
| `gen_boards.py` (v2 확장) | 같음 | 위 + `--aha` (`aha_*` 계산 기록, `gen_core.py`) | v1 묶음 + `aha_color`·`aha_cells`·`aha_rule` | 같음 | [제안] (C-03) |
| `tools/pack` | `node tools/pack/build.mjs` | `--in <v1 JSON>`… `--mode overpaint\|chain` `--out <v2 JSON>` `--lock packs.lock` | v2 팩 (키 순서 고정·LF·UTF-8) + `packs.lock` sha256 행 + 검증 요약 | 0 = V1~V10·P13 전부 통과 / 1 = 검증 실패 (빌드 중단, 2.3) / 2 = 인자·파일 오류 | [제안] (C-04) |
| `tools/pack` 재현 검사 | 같은 명령 2회 | 같음 | sha256 비교 | 0 = 동일 / 1 = 불일치 (출하 금지, 5.3 #3) | [제안] |

- 형 정의 위치 = 이 블록 1곳 (표 참조 없음), 필드 의미 = 각 장 표 (7.2 저장, 4.2 전이)
- 취합 변경: `ahaOf` 를 실행 시 공개 목록에서 제외 → 팩 `aha_*` 사용 (5.4), `ahaOf` = 빌드 대조 전용 (L3 팩 검증 P13)

### 2.6 모듈별 요점

| 모듈 | 요점 | 근거 |
|---|---|---|
| 규칙 엔진 | 함수형(상태 → 새 상태), JSON 직렬화 가능 | `01_core-rules-spec.md` 1장 [확인: 열람] |
| 렌더러 | 판·목표판·칩 = Canvas 2D / 버튼·문구·시트 = DOM (접근성·i18n) | Canvas = 의미 구조 없음 [추정] |
| 렌더러 | `devicePixelRatio` 반영, 상한 2 | [제안] |
| 렌더러 | 색 + 기호 병기, `symbols.js` 경로 → `Path2D` 재사용 | 팀장 스파이크: 기호 6종 그리기 성공 [확인: 실행] |
| 렌더러 | 360×640 에서 5×5 칸 66px (≥ 44px) | 팀장 스파이크 [확인: 실행], 배치식 = 스케치값 |
| 입력 | Pointer Events 단일, 누름 = 강조 / 뗌 = 확정 / 칸 밖 뗌 = 취소 | `01_…` 3.1 [확인: 열람] |
| 입력 | 키 `Z`·`H`·`T`·`Esc`, 광고 중 `setEnabled(false)` | 5부서 02 L04~L10, Poki W1 [확인: 열람] |
| 오디오 | 삼각파, C5 523.25 Hz 5음 음계, 열쇠 0.2 / 나머지 0.1, 첫 입력에서 `unlock()`, 미지원 = 무음 | `01_…` 3.5·CM6 [확인: 열람] |
| i18n | 키 = 5부서 `03_ux-copy.md`, 결정 순서 = 저장 설정 → 포털 `lang()` → `navigator.language` → ko | [제안] |

### 2.7 모듈 → 테스트 → WBS 추적표 (검수 1회차 신설)

- 시험 ID 정의 = `test-strategy.md` 4~7장 + 보완본 4·6장 / WBS = `work-breakdown.md` 2장 + 보완본 2장

| # | 모듈 | 테스트 ID | WBS ID |
|:---:|---|---|---|
| 1 | 규칙 엔진 (덧칠) | R1~R11·S1~S6 (이식), X1·X3·X5, ER1 (오류 13종 전수) | C-02 |
| 1b | 규칙 엔진 (대조군 chain) | CH1~CH6 | C-18 |
| 2 | 보드 생성기 | P1~P12·P14, Python `gen_test.py`·`sim_test.py` | C-03 |
| 3 | 팩 파이프라인 | P13 (aha 대조), V1~V10, SC1~SC9 (스키마 분기) | C-04 |
| 4 | 팩 로더 | PL1~PL5 | C-04 |
| 5 | 렌더러 | V-a·V-b·V-c, RD1~RD3 | C-05·C-20 (4·5부서 자산 반영) |
| 6 | 입력 | IN1~IN5 | C-06 |
| 7 | 오디오 | AU1~AU4 | C-07 |
| 8 | 저장 | SV1~SV5, T5, M12 | C-08 |
| 9 | 포털 어댑터 | M1~M18 (MD5 결정 포함 어댑터 + mock) | C-10·C-11 (CG·GD = C-12, MD5 결정에 따름) |
| 10 | i18n | N1~N4, V9 | C-09 |
| 11 | 게임(상태 기계) | ST1~ST7, M13~M15 | C-13 |
| 12 | 앱 셸·빌드 | X2·X4·X6·X7, B1~B9 | C-01·C-15·C-17 |
| 13 | 시계 (`ClockPort`) | CL1 | C-13 (구현 파일 = C-01 골격) |

- 시험 ID 0개 모듈 = 0, WBS 없는 모듈 = 0 [확인: 이 표 14행 대조, 검수 2회차 시계 행 추가]
- 통합 경로 (검수 2회차): C-13 = **mock 단독 통합** (선행 C-04·C-06~C-10·C-18, 승인 의존 C-11 제외) → 승인 #4 후 C-11 Poki 어댑터 = 셸 주입 교체만 (L2 변경 0)

## 3. 보드 팩 JSON 스키마

### 3.1 원칙

1) 기존 `overpaint-boards-v1` 필드명 유지 + 추가만 (`02_…` 12.3 하위 호환) [확인: 열람]
2) `schema_version` 정수, 필드 없음 = 1
3) `aha_color`·`aha_cells`·`aha_rule` (밑줄 통일)
4) `aha_cells` = 칸 번호 `r·n + c` 정수 (엔진 `[r, c]` 쌍 → 파이프라인 변환)
5) 한 팩 = 한 모드, 대조군 팩 분리

### 3.2 JSON Schema (draft 2020-12, mode 분기)

- 전문 = 보완본 5장 = `spike/overpaint-pack-v2.schema.json` (sha256 `66228d14a42e…`), 이 장 = 구조 요약
- 검수 1회차 정정 (Q3): 구 초안 = 최상위 `boards.items = $ref board` 무조건 적용 → chain 팩 항상 불합격 (applicator 누적) [확인: 실행 `spike/out-schema-check.txt` "구 방식 오류 114건"]

| 층 | 내용 |
|---|---|
| 최상위 공통 | `format`·`schema_version` 2·`mode`·`kind`·`content_sha256`·`boards` (형만, 항목 스키마 없음) |
| 분기 | `if mode = overpaint` → `$defs/overpaintPack` / `else` → `$defs/chainPack` |
| overpaintPack | `kind` daily·campaign·tutorial, `colors` RBYGPO, `shape` cross, `generator` 필수, `boards.items` = `$defs/board` |
| chainPack | `kind` chain, `colors` RBYG, `shape` per_color, `generator` 선택(`tool` = hand), `boards.items` = `$defs/chainBoard`, 최대 12판 |
| `$defs/board` | 구 초안과 같음 (`aha_*` 필수, D·C 접두 조건부 필수) |
| `$defs/chainBoard` | `tap` 필수 `[0~5, 0~5]`, `goal_key`·`tip_key` 필수 (i18n 키 형식) |

- 검증 실행 [확인: 실행 2026-12-08 node v24.11.1]: chain 6판 팩 통과·overpaint 3판(aha 포함) 통과·교차 위반 7건 불합격 = 시험 9 / 실패 0 (보완본 5.3)
- 스키마로 못 거는 의미 조건 = 파이프라인 검증: `target` 길이 = n², 방울 수 = k, `paint(answer) = target`, chain `tap` = 빈 칸 ∧ 전 알 터짐, `m.solutions` 재계산 일치

### 3.3 기존 `boards/*.json` 필드 대응 (v1 → v2)

| v1 필드 | 있는 파일 | v2 | 처리 |
|---|---|---|---|
| `format` | daily·campaign·sample·retest | `format` | 유지 [확인: 실행] |
| - | - | `schema_version`·`mode`·`generator`·`content_sha256` | 신규 |
| `kind`·`year`·`colors`·`blank`·`shape`·`answer_format` | daily·campaign | 같음 | 유지 [확인: 실행] |
| `note` | sample·fog·retest | - | 출하 팩 제외 |
| `boards[].id`·`n`·`k`·`S`·`target`·`answer`·`seed`·`serial` | daily·campaign | 같음 | 유지 (campaign `S`·`seed` = null 허용) [확인: 실행] |
| `boards[].m.{need…prof}` | daily·campaign | `m` | 유지 + `keystone`·`guess` 신규 (`02_…` 12.2) |
| `date`·`weekday`·`spec` / `stage`·`learn` | daily / campaign | 같음 | 유지 [확인: 실행] |
| - | - | `aha_color`·`aha_cells`·`aha_rule` | 신규 (덧칠+ 필수) |
| `rows[]`, `overpaint-fog-v1` | retest·fog | - | 출하 대상 아님 (실험 형식) |

- 현 묶음: `aha_*` 0개, 월~목 깨달음 조건 미충족 → 덧칠+ 재생성 후 v2 (`02_…` 12.5) [확인: 열람]
- 실측 예: `D2027-01-01` = n 5·k 6·S 2·spec 금·seed 20262029 [확인: 실행 node]

## 4. 게임 상태 기계·포털 이벤트

### 4.1 상태도 (보완본 4.2 통합본, 검수 1회차)

```mermaid
stateDiagram-v2
  [*] --> 부팅
  부팅 --> 로딩: init 완료·3초 초과 / loadingStart
  로딩 --> 메뉴: 팩 OK, 첫 방문
  로딩 --> 판표시: 팩 OK, 이어하기
  로딩 --> 오류: 팩 검증 실패
  메뉴 --> 판표시: 판 선택
  판표시 --> 플레이: 첫 판 조작 입력 / gameplayStart
  플레이 --> 클리어연출: 판정 성공
  플레이 --> 실패시트: 판정 실패
  클리어연출 --> 결과시트: 연출 끝 / 건너뜀
  결과시트 --> 광고지점: 다음 판 탭
  결과시트 --> 메뉴: 메뉴 탭
  실패시트 --> 판표시: 재도전 (SDK 0)
  실패시트 --> 정답보기: 정답 보기
  실패시트 --> 메뉴: 포기·메뉴
  정답보기 --> 결과시트: 닫기
  광고지점 --> 다음판: 끝·건너뜀·오류 (SDK 0)
  다음판 --> 판표시: 판 준비
  플레이 --> 일시정지: 숨김·메뉴 / gameplayStop
  일시정지 --> 판표시: 복귀 (SDK 0)
  오류 --> 로딩: 다시 시도
  오류 --> 메뉴: 메뉴로 (저장 기록만)
  판표시 --> 메뉴: 메뉴 탭 (SDK 0)
  일시정지 --> 메뉴: 메뉴 탭 (SDK 0)
  광고지점 --> 다음판: 광고 미자격 (SDK 0)
  플레이 --> 플레이: chain 실패 탭·시도 남음 / autoRestart
  플레이 --> 오류: 런타임 오류 / gameplayStop
```

- 추가 전이 (검수 R2 지적 3종): 결과시트 → 메뉴, 실패시트 → 정답보기·메뉴(포기), 오류 → 메뉴
- 검수 2회차: 그림에만 있던 전이·누락 전이 = 4.2 표 18~23 (메뉴 → 판표시, 플레이 → 실패시트, 실패시트 → 판표시, 오류 → 로딩, 판표시·일시정지 → 메뉴)
- 플레이 내부 국면 = 규칙 엔진 `phase` (`PhaseCode`), 상태 기계는 성공·실패 진입만 관찰
- 대조군 `chain` = 같은 상태 기계, 플레이 내부만 `ChainRules` (정답보기 전이 없음 → 실패시트 = 재도전·메뉴)
- 보완본 4.2 = 이 그림으로 대체 (중복 그림 삭제)
- 검수 3회차: 전이 24~27 추가 (광고 미자격 통과·chain 자동 재시작·비플레이 상태 숨김·플레이 중 런타임 오류), 비플레이 숨김 = 상태 유지 자기 전이라 그림 생략 (표 26)

### 4.2 전이 조건

| # | 현재 → 다음 | 조건 | 부수 동작 |
|:---:|---|---|---|
| 1 | 부팅 → 로딩 | 셸 주입 완료 → `await portal.init()` 완료 또는 3초 초과 | ① `await portal.init()` (≤ 3초, 초과 = 대기 중단) ② `portal.loadingStart()` ③ 빈 격자 그림 — 순서 고정, 시험 M1 에 "init 해결 → loadingStart → loadingFinished" 호출 순서 단언 추가 (검수 3회차 정정: 구 부수 동작 = `loadingStart()` 만, init 언급 없음) |
| 2 | 로딩 → 메뉴/판표시 | 팩 검증 OK, `portal.init()` 결과 무관 (init 대기 = 전이 1 에서 끝남 → 로딩 상태는 init 을 다시 기다리지 않음, 검수 3회차 명시) | `portal.loadingFinished()`, 저장 읽기 |
| 3 | 로딩 → 메뉴/판표시 | SDK 3초 초과 (전이 1 에서 판정) | 오프라인 진행 (5부서 L01), 로딩 이후 SDK 늦은 해결 = 무시 |
| 4 | 로딩 → 오류 | 팩 스키마·해시 실패 | L18 오류 카드 |
| 5 | 판표시 → 플레이 | 첫 판 조작 입력 (칸 놓기·힌트) | `audio.unlock()`, `portal.gameplayStart()` → 코어 `apply` → 그리기 |
| 6 | 플레이 → 클리어연출 | `phase` = 성공 (직전 ≠ 성공) | `gameplayStop()`, `happy()`, 1회 |
| 7 | 클리어연출 → 결과시트 | 1.22초(K=6) / 탭 / 움직임 줄이기 | 타이머 정리 (CM7) |
| 8 | 결과시트 → 광고지점 | "다음 판" 탭 | - |
| 9 | 광고지점 → (광고) | 입문 중 아님 ∧ 첫 판 클리어 후 | 입력 차단, 음소거, `interstitial()` (탭 핸들러 안 동기 호출, GD 조건), ADR-004 가드 G1~G3 |
| 10 | 광고지점 → 다음판 | `shown`/`skipped`/`error`/시간 초과 | 입력·소리 복구, 벌칙 0 |
| 11 | 다음판 → 판표시 | 판 준비 | SDK 0 (전이 5에서 start) |
| 12 | 플레이 → 일시정지 | `visibilitychange` 숨김 / 메뉴·설정 | 즉시 저장, `gameplayStop()`, `audio.stopAll()` |
| 13 | 일시정지 → 판표시 | 복귀 | SDK 0, 다음 판 조작 입력에서 전이 5 |
| 14 | 결과시트 → 메뉴 | 메뉴 탭 | SDK 0 (전이 6에서 stop 완료) |
| 15 | 실패시트 → 정답보기 / 메뉴 | 정답 보기 탭 (`viewAnswer`) / 포기·메뉴 탭 | `gameplayStop` 완료 상태 유지, 광고 0 |
| 16 | 정답보기 → 결과시트 | 닫기 | 결과 라벨 = 정답 본 판 |
| 17 | 오류 → 메뉴 | 메뉴로 | 저장 기록만 사용, 팩 재검증 전 판 진입 0 |
| 18 | 메뉴 → 판표시 | 판 선택 (일일·캠페인·대조 모드) | SDK 0 (전이 5에서 start), 일일 = `ClockPort.localDate()` 로 판 조회 |
| 19 | 플레이 → 실패시트 | `phase` = 실패 (직전 ≠ 실패, 포기 포함) | `gameplayStop()` 1회, `happy()` 0, 광고 0 (E4) |
| 20 | 실패시트 → 판표시 | 재도전 탭 (`retry`) / chain = triesLeft 0 → "다시 하기" = 시도 3회 복구·used 0 (원문 191·218·122행) (검수 3회차 정정: 구 "chain = 시도 남음" → 시도 남음은 전이 25) | SDK 0, 광고 0 (5부서 F16), 다음 판 조작 입력에서 전이 5 (start) |
| 21 | 오류 → 로딩 | 다시 시도 탭 | 팩 재검증 (전이 2·4 재진입), `loadingFinished` 재호출 0 (M1) |
| 22 | 판표시 → 메뉴 | 메뉴 탭 | SDK 0 (start 전, 보완본 4.1 #7) |
| 23 | 일시정지 → 메뉴 | 메뉴 탭 | SDK 0 (전이 12에서 stop 완료), 진행 저장 유지 |
| 24 | 광고지점 → 다음판 | 광고 미자격 (입문 중 ∨ 첫 판 클리어 전 ∨ G1~G3 가드 거부) | `interstitial()` 호출 0, 입력 차단·음소거 0, SDK 0 (검수 3회차 신설) [제안] |
| 25 | 플레이 → 플레이 (chain) | 탭 결과 전 알 미터짐 ∧ triesLeft > 0 | 1,100 ms 뒤 `autoRestart` (칠·터짐 초기화, triesLeft·used 유지, 원문 193행), SDK 0 (gameplay 유지), 실패시트 0 (검수 3회차 신설) |
| 26 | 비플레이 상태 → 같은 상태 | `visibilitychange` 숨김 (메뉴·판표시·클리어연출·결과시트·실패시트·정답보기·다음판·일시정지) | 즉시 저장, `audio.stopAll()`, SDK 0 (`sdkPlaying` 거짓), 연출 타이머 정지 → 복귀 시 같은 상태 / 광고지점 = 포털 `onPause` 소관 (검수 3회차 신설) [제안] |
| 27 | 플레이 → 오류 | 런타임 오류 (`dispatch` 예외·전역 `error`·`unhandledrejection` → `runtimeError`) | `gameplayStop()` 1회 (`sdkPlaying` 참일 때), 진행 저장 시도 1회, L18 오류 카드, 원격 전송 0 (8.2) (검수 3회차 신설) [제안] |

- 광고 시간 초과 = [미확인] (5부서 잠정 8초)
- 광고 지점 = "다음 판" 뒤 + 대조 모드 전환 뒤, 재도전·되감기·입문 중 = 0 (5부서 F16) [확인: 열람]

### 4.3 포털 이벤트 매핑 (`PortalAdapter`, ADR-004)

| 메서드 | Poki (W1) | CrazyGames v3 (W3·W4) | GameDistribution (W5) | mock |
|---|---|---|---|---|
| `init()` | `PokiSDK.init()` 실패도 진행 | `CrazyGames.SDK.init()` | `GD_OPTIONS` (`gameId` 필수) + `SDK_READY` | 즉시 |
| `loadingStart()` | 빈 동작 | `SDK.game.loadingStart()` | 빈 동작 | 기록 |
| `loadingFinished()` | `gameLoadingFinished()` | `SDK.game.loadingStop()` | 빈 동작 | 기록 |
| `gameplayStart()` | `gameplayStart()` | `SDK.game.gameplayStart()` | 빈 동작 | 기록 (중복·광고 중 무시) |
| `gameplayStop()` | `gameplayStop()` | `SDK.game.gameplayStop()` | 빈 동작 | 기록 (중복·광고 중 무시) |
| `interstitial()` | `commercialBreak()` | `requestAd('midgame', …)` | `gdsdk.showAd()` | `delayMs`(기본 1,000) 후 `adResult`(기본 `shown`) |
| `rewarded()` | `rewardedBreak()` | `requestAd('rewarded', …)` | `showAd('rewarded')` + `SDK_REWARDED_WATCH_COMPLETE` | `rewardOk` |
| `onPause(cb)` | `commercialBreak` 시작 → `cb(true)`, resolve → `cb(false)` (게임 쪽 처리) | `adStarted` → `cb(true)`, `adFinished`·`adError` → `cb(false)` | `onEvent`: `SDK_GAME_PAUSE` → `cb(true)`, `SDK_GAME_START` → `cb(false)` | 광고 시작·끝 |
| `happy()` | 빈 동작 | `SDK.game.happytime()` | 빈 동작 | 기록 |
| `lang()` | null [미확인: 언어 API] | `SDK.user.systemInfo` 언어 [미확인] | null | null |
| `storage` | localStorage 래퍼 (예외 → 메모리) | `SDK.data` (1 MiB) | localStorage 래퍼 | Map |
| `openExternalLink(url)` | `PokiSDK.openExternalLink(url)` → true (P2) | false [미확인] | false [미확인] | false + 기록 |

- 검수 1회차 정정: GD `SDK_GAME_PAUSE/START` = 광고 시작·끝 신호 → `gameplayStart/Stop` 열이 아니라 `onPause` 행으로 이동
- 공통 규칙 = ADR-004 5장 E1~E4 (첫 판 조작 입력 시 start·중복 무시·판 끝 stop·첫 판 클리어 전 광고 0), 광고 중 가드 G1~G3
- 보상 광고 사용 = 기획 미결 [미확인] → 인터페이스만, 호출 지점 0

### 4.4 포털 선택 (검수 1회차 개정)

| 안 | 동결본 수 | 동결본 어댑터 | 판정 |
|---|---:|---|:---:|
| 빌드 플래그 포털별 산출물 (m2·m3 원안, 팀장 2 ADR-L2-05) | 3 | 포털별 1 | 3종 동시 = 폐기 / Poki 1종 동결 = 안 B 로 부분 복원 (`_adoption.md` 6장) |
| 안 A: 실행 시 판별 + C-12 G2 동결 전 | 1 | poki·cg·gd·mock | 메인 결정 MD5 선택지 |
| **안 B: 실행 시 판별 + Poki 단일 동결본, 거절 시 재동결·재신청** | 1 (거절 시 +1) | poki·mock | **부서장 권고** |

- 비교·사유 = ADR-004 3장 (안 A = GD `gameId` 발급에 계정 필요 [확인: GD wiki] → G2 계정 생성 0 결정과 충돌)
- 판별 순서 = ADR-004 6장: ① `?portal=` → ② 자기 출처(`file:`·localhost 계열 = mock) → ③ `ancestorOrigins` → ④ `referrer` → ⑤ 비로컬 미식별 = 안 B poki
- 검증: 2027-02-15 [제안], 8팀 C-10 + 소유자 O-08, Poki Inspector (승인 #4 범위)
- 원격 스크립트 = 판별 뒤 셸이 `<script>` 1개 주입 (출처 = B5 허용 목록, 어댑터 파일 한정), 승인(#4) 전 = mock 고정

## 5. 생성 위치와 결정성

### 5.1 결정: 빌드 시 생성

| 비교 | 빌드 시 (채택) | 실행 시 (기각) |
|---|---|---|
| 기기 계산 | 0 | 토·일 판당 평균 287~294 ms (데스크톱 하한) [확인: 실행 m4] |
| 최악 경우 | - | 수율 0.23% → 시도 상한 없음 |
| 기준 B·C·D | Python 전수 적용 | JS 이식 필요 |
| 손 검수 | 가능 (`02_…` 9.3, 44판) | 불가 |
| 전송량 | 1년 팩 gzip 17,382 B | 0 |
| 결정성 | 팩 sha256 고정 | 엔진 판 바뀌면 판 바뀜 |

- 생성 실측 (m4, i7-1165G7, node v24.11.1, 5회 중앙값): 365판 31,471.4 ms, 시드 고정 5회 sha256 `6b9ed9587f66` 동일 [확인: 실행]
- 측정 한계: 기준 B·C·D 제외 = 하한, 요일 사양 = `02_…` 8장 현행 (덧칠+ 12.1 아님)

### 5.2 실행 시 = 검증·재생만

1) 스키마 검사
2) `content_sha256` 대조
3) 오늘 판 `paint(answer) = target`
4) 선택: `verifyBoard` 오늘 판 1개 (데스크톱 판당 0.83 ms [확인: 실행 m4]), 전수 365판 = 302.8 ms → 기기 전수 금지, CI 전수

### 5.3 결정성 보장

1) 난수 = 빌드 도구에만, L1 = 난수·시계 0
2) 판 정체 = (`generator.version`, `seed`, `serial`)
3) 같은 명령 2회 → 팩 sha256 동일이어야 출하
4) 생성기 언어 = Python 유지 (TS 이식 시 난수 수열 달라 판 변경 [확인: m5 4장])
5) 일일 판 = 기기 현지 날짜 `YYYY-MM-DD` → `date` 조회 (5부서 6.3 [제안, 메인 확정 필요])
6) 팩 범위 밖 날짜 → 캠페인 순환 + 안내 [제안]
7) 직렬화 = 키 순서 고정·LF·UTF-8

### 5.4 풀이기의 실행 시 포함 여부 (취합 정정)

- `hint` (549행)·`ahaOf` (583행) → `solveTrace` 호출 [확인: 실행 grep]
- 결정: `aha_*` = **생성 Python (`gen_core.py`) 이 계산·기록, 대조 = 팩 파이프라인이 TS `ahaOf` 로 재계산 비교 (P13, 불일치 = 빌드 중단)** → 실행 번들 `ahaOf` 불필요 / `hint` = 런타임 `solveTrace` 유지
- 대조 실증: `spike/schema-check.cjs` 가 엔진 `ahaOf` 로 3판 `aha_*` 산출 → 스키마 통과 [확인: 실행 2026-12-08]
- `solveAll`·`levelB` (304~451행) = 팩 검증 전용 → 실행 번들 제외 후보 [미확인: 크기 효과 미측정]

## 6. 성능 예산

### 6.1 예산표

| 항목 | 외부 상한 (출처) | 우리 예산 | 현재 실측·추정 | 측정 방법 |
|---|---|---|---|---|
| 초기 다운로드 | Poki 첫 5 MB·전체 8 MB (W6), CG 50 MB·모바일 홈 20 MB (W3) | **≤ 100 KB gzip** [제안] | 코어+팩 29,372 B [확인: 실행] + UI·상태 기계·i18n·오디오·포털 [미확인] | `zlib.gzipSync` level 9 빌드 단계 B1 |
| 전체 원본 | 같음 | ≤ 1 MB, 파일 ≤ 20개 [제안] | 154,198 B (코어+팩) [확인: 실행] | 빌드 B2·B3 |
| 포털 SDK 스크립트 | - | 예산 밖 별도 기록 | CG br 25,876 B [확인: 실측 S37], Poki·GD [미확인] | 승인 후 측정 |
| 이탈 기준 로딩 | 10초 초과 이탈 (Poki W2) | **< 10초** (5부서 정합) | [미확인] | 6.3 |
| 첫 상호작용 (360px 저사양 Android) | 중급 모바일·느린 3G 5초 이내 (RAIL W7) | **≤ 5초** [제안] | 일반 약 2.24초 = 전송분 0.94초 [계산] + 실행분 1.30초 [미확인: 가정, 파싱·컴파일 0.30 포함] (보완본 7.2) / **최악 5.24초 > 5초** = 위 + SDK init 상한 3.00초 [계산] → 대응안 4.69초 [제안] (검수 3회차 정정: 구 "약 2.2초" = init 누락), 실측 0 | C-15: 실기기 1대 + Lighthouse 모바일 프리셋 3회 중앙값 (보완본 7.2 측정 조건) |
| 입력 응답 | 50 ms 처리 (W7), INP ≤ 200 ms (W8) | 50 ms | 판 그리기 JS 판당 0.032 ms (대역 ctx, 래스터 제외) [확인: 실행] | Performance 패널 |
| 프레임 | 16 ms, 스크립트 10 ms (W7) | 연출 중 10 ms | [미확인] | Performance 패널 |
| 팩 검증 (실행 시) | - | ≤ 50 ms | 오늘 판 1개 데스크톱 0.83 ms [확인: 실행] | `performance.now()` |
| 저장 크기 | localStorage 5 MiB (W9), CG Data 1 MiB (S09) | ≤ 64 KiB [제안] | [추정] 판당 방울 6개 JSON | `JSON.stringify` 길이 |

### 6.2 실측 근거 (팀 스파이크)

| 대상 | 원본(B) | gzip -9(B) | 출처 |
|---|---:|---:|---|
| `overpaint-engine.js` + `symbols.js` | 32,756 | 10,336 | m4 |
| 위 [단순 제거] | 25,423 | 7,758 | m4 |
| Canvas 렌더러 스케치 (`spike/render-sketch.js`) | 1,862 | 967 | 팀장 |
| [단순 제거] 엔진+기호+렌더러 한 파일 | - | 8,320 | 팀장 |
| 위 + `daily_2027.json` + `campaign_v1.json` | 154,198 | **29,372** | 팀장 |
| 프로토타입 단일 HTML (DOM+SVG 화면 전체) | 73,269 | 22,136 | m4 |

- 해석: 예산 100 KB 중 미측정 모듈(UI·상태 기계 등) 몫 약 70 KB (= 100 − 29.4 = 70.6 [계산]), 프로토타입 화면 전체 22 KB → 여유 [추정] / 조기 경보 = 보완본 7.2 B1 경보값 (B1 합 > 80 KB 경보, > 100 KB 중단) (검수 3회차 연결)
- '최소 번들' 비교 (gzip 끼리) = PixiJS gzip 282,430 B·Phaser 356,203 B (bundlephobia 전체 패키지, ADR-001) ↔ 코어 gzip 8,320 B [확인: 열람·실행], 압축기 최소화 [미확인]
- 렌더러 할당 근거 "view 0.7 KB" (보완본 7.1) = `lead-2/spike/lead_render-contract.js` 출력 `view_gzip9_bytes=670` [확인: 부서장 재실행 `spike/out-lead2-render-contract.txt`]

### 6.3 로딩 10초 배분 (검수 2회차: 보완본 7.2 산식 기준으로 교체)

| 구간 | 소유 | 산식 값 | 상한 [제안] | 근거 |
|---|---|---:|---:|---|
| 포털 페이지·포털 광고 | 포털 | - | 측정 제외 | 5부서 01 F1 |
| 연결 수립 + 번들 전송 (100 KB) | 우리 | 0.94초 [계산] | 2초 (여유 포함 상한) | 보완본 7.2: RTT 150 ms × 3 + 100 KB ÷ 1,638.4 Kbps (Lighthouse 모바일 기본) |
| 파싱·컴파일·팩 검증·첫 그리기 | 우리 | 1.30초 [미확인: 가정, 파싱·컴파일 0.30 포함] | 3초 (여유 포함 상한) | 보완본 7.2 가정 (데스크톱 실측 1.43 ms 기반), 실측 = C-15 |
| SDK 로드·초기화 (전이 1 에서 대기, 로딩 진입 전) | SDK | 로드 0.58초 [계산: CG br 25,876 B] + init [미확인] / 최악 3.00초 (상한) | 3초 차단 → 오프라인 진행 | 5부서 02 L01 [확인: 열람], 보완본 7.2 |
| 합계 | - | 일반 약 2.24초 + SDK / 최악 5.24초 [계산] | **< 10초** (여유 약 2초) | Poki W2 |

- 검수 3회차 정정: 첫 상호작용 5초 판정 = 최악 5.24초 > 5초 (보완본 7.2 재판정), 대응안 = init 대기 중 팩 검증·첫 그리기 계산 선수행 → 4.69초 [계산, 실행분 가정 포함] = **부서장 채택 (검수 3회차, 보완본 7.2)** / 10초 로딩 판정 = 변화 없음 (상한 합 8초)

- 구 "번들 내려받기 4초 [미확인: 회선 출처 없음]" = 폐기 → 위 행으로 대체 (상한 2 + 3 + 3 = 8초 < 10초)

- 빈 격자 즉시 그림 → 체감 대기 ↓ (5부서 F1)
- CG 시작까지 20초 (W3) → 10초가 더 엄격, 충돌 0

## 7. 오프라인·저장

### 7.1 오프라인

- 판·문자열·소리 전부 번들 내장 → 네트워크 없이 플레이
- Poki: 외부 요청 차단, 글꼴·자산 번들 포함 요구 (W2) → 웹 글꼴 0, 시스템 글꼴
- 서비스 워커 = 포털 iframe 동작 [미확인] → 포털 빌드 미사용, PWA 경로에서만

### 7.2 localStorage 키 [제안]

| 키·필드 | 값 | 갱신 |
|---|---|---|
| `overpaint-plus` | 저장 전체 JSON 1개 (원자적 덮어쓰기) | 행동마다 |
| `.v` | 저장 스키마 버전 (현재 2) | 이전 시 |
| `.pack` | 팩 sha256 앞 12자 (모드별) | 팩 교체 |
| `.cur` | 캠페인 현재 판 id | 판 이동 |
| `.games[id]` | `PlayState` (진행 중 판만) | 낙하·되감기·재도전 |
| `.results[id]` | 첫 시도 라벨 + 별 | 첫 종료 |
| `.daily` / `.streak` | `{date, id, done}` / `{count, lastDate}` | 일일 판 |
| `.settings` | 소리·움직임·언어·목표판 크게 | 설정 변경 |
| `.tutorial` / `.chain` | 입문 완료 수 / 대조 모드 결과 | 해당 행동 |
| `overpaint-plus-broken` | 손상 원문 최신 1개 | 손상 감지 |

- 5부서 안 `overpaint-plus-v1` ↔ 이 안 (버전 = 필드) → 5부서 합의 [미확인]
- 동결본 키 `overpaint-proto-v1` [확인: 열람]
- CG 어댑터 = 같은 직렬화 문자열을 `SDK.data` 로 저장 (1 MiB 상한 안) [제안]

### 7.3 버전·이전

| 저장 버전 | 처리 |
|---|---|
| 없음 / 손상 | 7.4 |
| 1 (프로토 `overpaint-proto-v1`) | 판 목록 다름 → 기록 버림 + 안내, 설정만 이전 |
| 2 (현재) | 그대로 |
| 3 이상 (미래) | 손상 처리 대신 보관 후 읽기 전용 |

- 이전 = `migrate_n_to_n+1` 순수 함수 연쇄 + 테스트 벡터
- 팩 해시 불일치 = `games` 만 폐기, `results`·`streak`·`settings` 유지

### 7.4 손상·용량·iframe 제약

| 상황 | 처리 | 근거 |
|---|---|---|
| 파싱 실패·필드 누락 | 원문 → `-broken`, 새 저장, L18 안내 | 5부서 E2 [확인: 열람] |
| 사생활 모드·용량 초과 (`setItem` 예외) | 메모리 진행 + L17 1회 | Poki W2 try/catch [확인: 열람] |
| Safari 7일 무상호작용 삭제 | 처음부터, 고지 없음 | W9 [확인: 열람] |
| Safari 교차 출처 iframe 할당량 | 부모의 약 1/10 → 예외 경로 | W9 [확인: 열람] |
| Chrome 115+ iframe 저장소 분할 | 포털별 기록 분리 = 정상 | W10 [확인: 열람] |

## 8. 보안·개인정보

### 8.1 3팀 결정 대응

| 3팀 결정 | 내용 | 대응 |
|---|---|---|
| 6 | 한국 첫 화면 동의 0, 포털 경로 = 포털 SDK 동의 | 게임 자체 동의 창·쿠키 0 |
| 7 | 일반 대상, 비개인화 기본, 아동 지향 연출 금지 | 개인화 신호 전달 0, 식별자 생성 0 |
| 8 (폐기) | 순위표·닉네임 없음 | 자유 입력 필드 0 |

### 8.2 개인정보 0 설계

- 계정·로그인 0, 기기 ID·난수 ID 0
- 자체 분석·원격 로깅·오류 전송 0 (GA4 폐기, 전략 6장)
- 저장 = 기기 localStorage, 전송 0
- 광고 식별자·동의 = 포털 SDK 처리, GD `SDK_GDPR_*` = 수신만
- 외부 링크 = 처리방침 1개만, `openExternalLink` 경유 (false 포털·mock = 링크 숨김 대신 처리방침 주소 문구 표시, ADR-004 87·95행 → 95행 기준 통일), 그 밖 0 (W2) (검수 3회차 정정: 구 "false 포털 = 링크 숨김" → 문구 표시, 부서장 결정)
- 법률 조건 ② (처리방침 1탭 상시) 정합 = 3팀 확인 대기 [미확인] (보완본 2.1 ②)

### 8.3 데이터 흐름

```mermaid
flowchart LR
  U([사용자 입력]) --> G[상태 기계]
  G --> S[(localStorage 기기 안)]
  G --> R[화면·소리]
  G --> P[PortalAdapter 신호 이름만]
  P --> X([포털 SDK = 포털 책임])
```

### 8.4 SDK 원격 스크립트 승인 (전략 7장 #4)

1) 원격 스크립트 = CLAUDE.md 4장 외부 연결 해당 → G2 착수 전 메인 → 사용자 승인
2) 승인 전: mock 어댑터만 빌드·테스트, URL 기재만
3) 승인 후: 판별된 포털 스크립트 1개만 주입
4) SRI 고정 불가 (포털 갱신 파일) [추정] → 신뢰 경계 = 포털 페이지

| 보안 항목 | 설계 |
|---|---|
| 런타임 의존성 | 0 (공급망 = 포털 SDK 1개) |
| `eval`·`new Function`·외부 값 `innerHTML` | 금지 |
| 팩 변조 | `content_sha256` 불일치 → 오류 상태 |
| 형 검사기(tsc) | 개발 의존성 = 설치 승인 사항, 미승인 시 생략 (ADR-001) |

## 9. 앱 경로 (보류, D2)

| 경로 | 재사용 | 스토어 | 4.2 위험 | 비용 | 판정 |
|---|---|---|---|---|:---:|
| A PWA 자체 호스팅 | 100% | 없음 | 해당 없음 | 도메인 11.81 USD/년 | 조건부 (Poki 독점 충돌 → 거절 경로만) |
| B Android TWA | 웹 100% + 껍데기 | Google Play | 해당 없음 | Play 등록 1회 25 USD [확인: support.google.com/googleplay/android-developer/answer/6112435, 2026-12-08] | 1순위 |
| C iOS·Android 웹뷰 래퍼 | 웹 + 브리지 | App Store·Play | **높음** | Apple 연 99 USD [확인: developer.apple.com/programs, 2026-12-08] > 80.15 USD | 조건부 |
| D 네이티브 재작성 | 규칙 명세만 | 둘 다 | 낮음 | 개발 h 큼 | 기각 |

- Poki 독점 범위 = 웹 전체 (9팀 03 6장 #10) [확인: 열람]
- TWA = Digital Asset Links 검증 (W12) [확인: 열람]

| # | iOS 4.2 대응 조건 (전부 충족 시 C 제출) | 준비도 |
|:---:|---|---|
| 1 | 원격 URL 로드 0, 전 판 내장 | 충족 |
| 2 | 완전 오프라인 | 충족 |
| 3 | 네이티브 기능 1개 이상 (햅틱·로컬 알림·위젯) | 미충족 → `HapticPort` [제안] |
| 4 | 웹판과 구별되는 콘텐츠 | [미확인] 4·5부서 |
| 5 | 개인정보 매니페스트·연령 설문 (3팀 03 4.2) | 미착수 |
| 6 | 현금 상한 재설정 | 미충족 |

- 조항: 4.2 "재포장 웹사이트 이상", 4.2.2 웹 클리핑 금지 (W13) [확인: 열람]
- 래퍼 추가 = `PortalAdapter` 대신 `StorePort` + `HapticPort`, L1·L2 변경 0 [제안]

## 10. 미확인·위험

| # | 항목 | 영향 | 해소 |
|:---:|---|---|---|
| 1 | 360px 저사양 Android 첫 상호작용 실측 0 | 6.1 예산 검증 불가 | G2 C-15 (실기기 또는 CPU 감속) |
| 2 | UI·상태 기계·i18n·오디오·포털 어댑터 크기 | 100 KB 예산 잔여 70 KB 검증 | C-15 빌드 측정, 조기 경보 = B1 합 > 80 KB (보완본 7.2, 검수 3회차) |
| 3 | CG 일반 HTML5 SDK URL·GD 보상 상수 | 어댑터 세부 | 승인 후 문서 재열람 |
| 4 | 광고 응답 시간 초과 값 | 4.2 #10 | 5부서 |
| 5 | 연쇄 번짐 규칙 명세 | `ChainRules` (2.5 = 동결본 기준 시그니처, 2.5.2 원문 대조) | 1팀 (샘플 원작자, 규칙 확인) + 8팀 (명세 문서화), 2027-01-04 [제안] [미확인: 두 팀 수락 전], 미수령 시 동결본 동작 = 명세 |
| 6 | 저장 키 이름·별 저장 여부 | 7장 | 5부서·8팀 |
| 7 | tsc 설치 승인 | 형 검사 | 메인 → 사용자 |
| 8 | 자동재생 정책 원문 | `unlock` 시점 | 문서 열람 |
| 9 | 포털 판별 (4.4) 실환경 값 | 안 B = 영향 0 / 안 A = CG·GD 판별 | 2027-02-15 Inspector 검증 (O-08) |
| 10 | 동결본 범위 | D12-8 정합 | 메인 결정 MD5 (2027-01-04) |
| 11 | 첫 상호작용 최악 5.24초 (SDK init 상한 3초 포함) > 5초 (검수 3회차) | 6.1 예산 미충족 | 대응안 4.69초 부서장 채택 (보완본 7.2) / C-15 실측 > 5초 시 init 상한 2.7초 5부서 협의 |
| 12 | 처리방침 문구 표시 ↔ 법률 조건 ② | 8.2 | 3팀 확인 [미확인] |

## 부록 A. 출처 (열람 2026-12-08)

| # | URL | 확인 |
|:---:|---|:---:|
| W1 | https://developers.poki.com/guide/sdk-html5 | [확인: 열람] |
| W2 | https://developers.poki.com/guide/requirements-quality | [확인: 열람] |
| W3 | https://docs.crazygames.com/requirements/technical/ | [확인: 열람] |
| W4 | https://docs.crazygames.com/sdk/game/ , https://docs.crazygames.com/sdk/video-ads/ | [확인: 열람] |
| W5 | https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation | [확인: 열람] |
| W6 | https://developers.poki.com/guide/web-game-engines | [확인: 열람] |
| W7 | https://web.dev/articles/rail | [확인: 열람] |
| W8 | https://web.dev/articles/defining-core-web-vitals-thresholds | [미확인: 검색 요약] |
| W9 | https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria | [확인: 열람] |
| W10 | https://privacysandbox.google.com/cookies/storage-partitioning | [확인: 열람] |
| W11 | https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/ | [확인: 열람] |
| W12 | https://developer.chrome.com/docs/android/trusted-web-activity | [확인: 열람] |
| W13 | https://developer.apple.com/app-store/review/guidelines/ | [확인: 열람] |
| S09·S37 | `reference-implementations.md` 부록 A | [확인] |

- 내부: `docs/80_gameplay/01_core-rules-spec.md`, `02_generator-and-difficulty.md` 12장, `prototypes/engine/*.js`, `boards/*.json`, `docs/50_uiux/lead-1/members/01_user-flows.md`·`02_screen-spec.md`, `docs/85_strategy/03_strategy-verdict.md` 6·7장, `docs/30_legal/_summary.md` 결정 6·7

## 부록 B. 기준값 인용표 (`baseline-values.md` v3)

| 키 | 값 | 사용 |
|---|---|---|
| 1장 사업 모델 (D2) | Poki → 거절 시 CG + GD, 자체 AdSense 금지, 앱·iOS 보류 | 1·4·9장 |
| 1장 게임 (D4) | 덧칠 순서+ 잠정 / 연쇄 번짐 대조군 | 2·3장 |
| 1장 구현 착수 조건 (D6·D12-9) | E0-0 통과 + IP-08 완료 (2027-01-31 [추정]) | 머리 주의 |
| 2장 일정 | G2 2027-01-04 ~ 03-29 40 h, 합계 88 h, 동결 2027-02-23, 필증 2027-03-16, Poki 2027-03-30, 제출본 = 동결본 (D12-8) | 4.4 |
| 3장 현금 (D8) | ≤ 80.15 USD | 9장 |
| 4장 생성 조건 | 월·화 5×5·방울 5, 월~목 need ≥ 1, 금~일 결정적 1회 + 찍기 ≥ 3 | 3.2 `generator.criteria` |
| 4장 8팀 테스트 | 157 / 0 | ADR-005 |
