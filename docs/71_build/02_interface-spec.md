# 인터페이스 명세: 공개 형과 모듈 계약

| 항목 | 내용 |
|---|---|
| 문서 ID | `BD-02` |
| 상태 | 초안 |
| 대상 독자 | 22, 23, 24, 25팀, 6부서, 검수팀 |
| 정본 범위 | 구현 팀 사이의 접점, 공개 형의 파일 위치, 6부서 답을 반영한 형과 동작, 형 변경 절차 |
| 관련 문서 | [작업 배정표](01_task-board.md)<br>[6부서 답](../60_engineering/adopted/interface-answers.md)<br>[착수 관문](03_start-gate.md)<br>[설계](../60_engineering/lead-1/architecture.md) 2.4, 2.5, 4.2, 7장<br>[설계 보완](../60_engineering/adopted/architecture-addendum.md) 5, 6, 8장<br>[ADR-004](../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md) 4~7장<br>[개발 가이드](../70_prd_adr/dev-guide.md) 2.4 |
| 최종 수정일 | 2026-12-09 |

## 한눈에 보기

1) **무엇**: 22, 23, 24팀의 코드가 서로 부르는 자리의 형과 동작 약속
2) **결론**: 형 질문 67건 (T01 ~ T67)은 6부서가 **모두 답함**: 그대로 49, 바꿈 18. 원문 차이 12건 (Q1 ~ Q12)도 **모두 닫힘**: 6부서 0.2판 정정 (T32, T17, Q5 = Q12), 5부서 답 (Q2, Q8, Q11), 메인 D23-6 (Q10). 열린 질문 0건
3) **할 일**: 질문 때문에 시작을 못 하는 작업 0개. **열린 질문 0, 확인 대기 3건** (5.2 아래 표): `writeChain` 시각 (6부서), Q11 의 순서 (6부서), 늦은 실패 카드의 `×` 기록 (7팀, BR-22 1-1))

> 주의: 6부서 답 (0.2판)과 5부서 답은 초안이며 5인 검수 전. 동작은 자극물 코드 열람으로만 대조, 브라우저 실행 0건 [미확인]. 검수에서 바뀌면 7장의 절차로 다시 반영

**이 문서는 코드가 아님**: 아래 형 선언은 약속을 적은 글. E0-0 통과와 IP-08 완료 전에는 `src/`, `tests/`, `tools/` 파일을 만들지 않음 (D6)

## 목차

1. 쓰는 법과 공통 규칙
2. 공개 형
3. C-01 시작 안내
4. 접점별 동작 약속
5. 형 질문과 6부서 답
6. 의존 방향
7. 변경 절차와 변경 목록

## 1. 쓰는 법과 공통 규칙

### 1.1 값이 다를 때

1) [6부서 답](../60_engineering/adopted/interface-answers.md) 0.2판 (T01 ~ T67, Q1 ~ Q10, 정정 2.3 ~ 2.6)과 [5부서 답](../50_uiux/adopted/open-question-answers.md) (Q2, Q8, Q11)
2) 이 문서의 2장과 4장. 위 답을 옮긴 것
3) 설계 2.5, ADR-004 4장의 원문

- Q12 의 3건 (T32 의 음소거 시각, T17 의 이어하기 국면, Q5 의 차이 목록)은 6부서 0.2판이 정정함. 0.7판에 [21팀 제안]으로 적은 값과 같아 이 문서의 값은 그대로 두고 표기만 확정으로 바꿈 [확인: 2.3 ~ 2.5 와 4.6, 4.7, 4.11 대조]
- 이 문서에 없는 형 = 설계 2.5 원문 그대로
- 게임 규칙의 뜻은 이 문서가 아니라 [PRD](../70_prd_adr/PRD.md)가 정함
- 표기: T 번호나 Q 번호가 붙은 곳 = 6부서 또는 5부서 확정 (Q 번호의 답한 곳 = 5.2). `[제안]` = 질문에 없어 21팀 제안으로 남은 것. `잠정 DX, OI` = 형은 확정, 값은 원래 담당이 정함

### 1.2 문법

| 규칙 | 확인 시험 |
|---|---|
| 지울 수 있는 형 문법만 사용. `enum`, `namespace`, 생성자 매개변수 속성 금지 | X3, X6 |
| 내보내기 = 이름 있는 `export` 만. `default`, `export *`, 동적 import, `import.meta` 금지 | X6 |
| 형만 가져올 때 `import type` | X6 |
| import 경로에 `.ts` 확장자를 적음 (node 가 형을 지우고 바로 실행하기 때문) | 모든 시험 |
| 좌표 = 0 부터 `{r, c}`, 칸 번호 = `r * n + c` | R1 ~ R11 |
| 실행 코드의 외부 패키지 0 | X4 |

### 1.3 작업 ID 로 읽을 절 찾기

- 모든 작업 공통: 1장, 2장의 자기가 쓰는 형, 2.4 의 자기 행. 아래는 그 밖에 꼭 읽을 절

| 작업 | 동작 약속 | 먼저 볼 질문 (5장) |
|---|---|---|
| C-01a, C-01b, C-01c | 3.1, 3.2, 3.3, 첫날 순서 3.4 | 5.1 전체 (C-01c) |
| C-02, C-03 | 4.2 | T01, T03, T13 |
| C-04a, C-04b | 4.3 | T25, T28, T34, T49 |
| C-05a | 4.4, 4.12 | T27, T46, T47, T55, T64, T65 |
| C-05b | 4.4 (복사의 끝 포함), 4.11 의 그리는 순서와 반복 움직임 | T16, T31, T44, T45, T47 |
| C-06, C-06b | 4.5, 빌드 인자 3.1 | T02, T19 |
| C-07 | 4.6, 4.11 의 소리 | T32, T67, Q12 (닫힘) |
| C-08a, C-08b | 4.7 | T17, T22, T38, T41, T51, T62, T63 |
| C-09 | 4.9 | T52 ~ T55, Q2, Q8, Q11 (닫힘, 5부서 답) |
| C-10, C-11, C-12 | 4.8 | T10, T12 |
| 13a | 4.4 의 입문 진행표, 4.7 ~ 4.10, 4.12 | T48, T50, T55, T63, T66, Q2, Q11 (닫힘) |
| 13b1 | 4.4 의 입문, 4.12 의 L02 ~ L04, L07 ~ L11 | T04, T43, Q11 (닫힘) |
| 13b2 | 4.4 의 복사, 4.10, 4.12 의 L01, L05, L06, L12, L13, L15, L18 | T16, T43, T50, Q2 (닫힘) |
| 13b3 | 4.4 의 벗기기와 공유 격자, 4.9 의 공유 글 | T14, T35, T54, T65 |
| 13c1 | 4.5, 4.6, 4.7 의 연쇄 이어하기와 스트릭, 4.11 | T17, T30, T31, T45, T56, T62, Q12 (닫힘) |
| 13c2 | 4.5, 4.12 의 L17, L19 | T15, T38, T39 |
| 13d, C-21a | 2.4 의 조립, 4.10, 4.11 의 차이 목록 | T09, T24, T66 |
| C-18a, C-18b, C-18c | 4.2, 4.11 | T30, T42, T44, T57 ~ T61, Q10 (닫힘, D23-6) |
| C-14, C-15, C-17, C-19, C-21b | 3.1 | 없음 |
| C-16, C-20 | 4.12 | 없음 |

## 2. 공개 형

- C-01c 는 2.2 와 2.3 을 `src/core/types.ts` 와 `src/core/ports.ts` 에 옮겨 적음. 두 파일에 실행 코드 0줄
- 줄 끝의 `T번호` = 설계 2.5 와 다른 곳. 모두 6부서가 확정. 이유 = 5장
- 형끼리 맞는지: 설계 2.5 와 2장을 합친 형 검사 오류 0 [확인: 2026-12-09 21팀 실행, 5.3]

### 2.1 원문 그대로 옮기는 형

- 이름만 적음. 내용의 정본 = 설계 2.5

| 파일 | 이름 |
|---|---|
| `src/core/types.ts` | `Color`, `Cell`, `Board`, `Drop`, `PlayState`, `PhaseCode`, `ErrorCode`, `ChainErrorCode`, `Result`, `HitTarget`, `RuleEngine`, `AhaRule`, `HintRule`, `Aha`, `Hint`, `HintResult`, `GradeLabel`, `GradeResult`, `ClearMoment`, `ChainColor`, `ChainBoard`, `ChainAction`, `ChainRules`, `PackBoard`, `Pack`, `PackError`, `Locale`, `Screen`, `Rect`, `Layout`, `Frame` |
| `src/core/ports.ts` | `KeyValueStore` |

- `Screen` 13종은 원문의 한글 값을 그대로 씀. 화면에 보이는 문구가 아니라 상태 이름

### 2.2 `src/core/types.ts` 에서 달라지는 형

```ts
export type UiId = 'rewind' | 'hint' | 'giveUp' | 'retry' | 'viewAnswer' | 'next' | 'menu' | 'settings'
  | 'sound' | 'zoomTarget' | 'privacy'
  | 'close' | 'confirm' | 'cancel' | 'skipIntro' | 'rules' | 'dailyToday' | 'campaign' | 'pickBoard'      // T04
  | 'share' | 'copyText' | 'replay' | 'viewPrevTry' | 'skipReplay' | 'foldSheet' | 'reload' | 'tryAgain'  // T04
  | 'restartBoard' | 'motion' | 'targetBig' | 'symbolsBig' | 'singleKeys' | 'lang' | 'introAgain'         // T04
  | 'resetData' | 'chainRestart' | 'chainNext'                                                            // T04
  | 'exitIntro';                                                                                        // T04: 모두 38종
export type LayerId = 'L01' | 'L02' | 'L03' | 'L03b' | 'L04' | 'L05' | 'L06' | 'L07' | 'L08' | 'L09' | 'L10'
  | 'L11' | 'L12' | 'L13' | 'L14' | 'L15' | 'L16' | 'L17' | 'L18' | 'L19' | 'L20';                        // T11

export type OverpaintAction = { t: 'drop'; color: Color; r: number; c: number } | { t: 'rewind'; color: Color }
  | { t: 'giveUp' } | { t: 'retry' } | { t: 'viewAnswer' }
  | { t: 'hint'; hintsLeft: number }                                                                     // T01
  | { t: 'restart' };                                                                                    // T13
export interface Feedback { marks: string[]; divergeAt: number; firstWrong: number | null; color: Color; } // T03
export interface OverpaintRules extends RuleEngine<Board, PlayState, OverpaintAction, ErrorCode> {
  paint(n: number, drops: Drop[]): Cell[];
  rewindPreview(st: PlayState, color: Color): Color[];
  firstWrong(b: Board, drops: Drop[], answer: Drop[]): number | null;                                    // T03
  feedback(b: Board, st: PlayState, answer: Drop[]): Feedback | null;                                    // T03
  starsOf(b: Board, st: PlayState): 1 | 2 | 3 | null;
  gradeOf(u: number): 1 | 2 | 3;
  grade(b: Board, st: PlayState): GradeResult | null;
  hint(b: Board, st: PlayState): Hint | null;
  useHint(b: Board, st: PlayState, hintsLeft: number): HintResult;                                       // T01
  clearMoment(b: Board, st: PlayState, aha: Aha): ClearMoment | null;
  verifyBoard(b: Board): { unique: boolean; noGuess: boolean; need: number; pass: boolean };
}
export interface PackLoader {
  load(raw: unknown): Result<Pack, PackError>;
  toBoard(pb: PackBoard): Board;
  answerOf(pb: PackBoard): Drop[];                                                                       // T03
  boardForDate(pack: Pack, localDate: string): PackBoard | null;
  boardById(pack: Pack, id: string): PackBoard | ChainBoard | null;
}
export interface PacksRaw { daily: unknown; campaign: unknown; tutorial: unknown; chain: unknown;        // T09
  fwCheck: unknown; }                                                                                  // T34
export interface ChainState { triesLeft: number; used: number; popped: number[]; lastWaves: number[][] | null;
  lastTap: number | null; }                                                                            // T30
export type ChainPaint = ChainColor | 'K' | null;                                                        // T30: K = 탭한 먹, null = 빈 칸
export interface ChainStep { atMs: number; paint: ChainPaint[]; hit: number[]; popped: number[]; combo: number; } // T30
export type ChainFx = { t: 'waves'; tap: number; steps: ChainStep[]; endMs: number;
    unmarkMs: number | null }                                                                          // T31: 노란 테두리를 빼는 시각
  | { t: 'success'; order: number[]; stepMs: number; endMs: number };                                  // T31
export interface ToneSpec { freq: number; durMs: number; wave: 'triangle' | 'sine' | 'square';
  gain: number; delayMs: number; }                                                                     // T32
export interface DropView { color: Color; r: number; c: number; order: number; fading: boolean; }        // T29
export interface Viewport { w: number; h: number; dpr: number; }                                         // T35
export interface ResultRecord { label: GradeLabel; stars: 1 | 2 | 3 | null; at: string; }                // T21, T35
export interface Command { op: 'rect' | 'glyph' | 'text' | 'line' | 'circle'; x: number; y: number; w?: number; h?: number;
  fill?: string; glyph?: Color; text?: string; alpha?: number;
  params?: Params;                                                                                     // T42, T52: text 키의 {자리}에 넣을 값
  anim?: 'bob'; }                                                                                      // T44: 연쇄 알의 반복 움직임
export type Params = Record<string, string | number | TextRef>;                                          // T52: 문구인 값은 TextRef
export interface TextRef { key: string; params?: Params; }                                               // T40, T52
export interface MenuItem { id: string; kind: 'daily' | 'campaign'; no: number; date: string | null;     // T37
  solved: boolean; stars: 1 | 2 | 3 | null; }
export interface MenuView { items: MenuItem[]; record: 'ok' | 'empty' | 'unreadable'; current: string | null; } // T37
export type Notice = 'storageFull' | 'storageOff' | 'offline';                                           // T38
export interface BoardInfo { kind: 'daily' | 'campaign' | 'tutorial' | 'chain'; no: number; total: number | null; } // T40
export type TextTable = Record<string, string>; export type I18nTables = Record<Locale, TextTable>;      // T35
export interface I18n { readonly locale: Locale; setLocale(l: Locale): void;                             // T20
  t(key: string, params?: Params): string; }                                                             // T52, T53

export type KeyName = '1' | '2' | '3' | '4' | '5' | '6' | 'ArrowUp' | 'ArrowDown' | 'ArrowLeft' | 'ArrowRight'
  | 'Enter' | 'Space' | 'Z' | 'Escape' | 'H' | 'T' | 'N' | 'R' | 'C' | '?' | 'M';                         // T02
export type UiCommand = { t: 'press'; target: HitTarget } | { t: 'release'; target: HitTarget } | { t: 'cancel' }
  | { t: 'key'; key: KeyName }                                                                           // T02
  | { t: 'ui'; id: UiId; arg?: string }                                                                  // T19
  | { t: 'visibility'; hidden: boolean } | { t: 'resize'; w: number; h: number; dpr: number };
export type AdResult = 'shown' | 'skipped' | 'error';                                                    // T12
export type GameEvent = { t: 'initDone'; ok: boolean } | { t: 'fxDone' } | { t: 'adDone'; outcome: AdResult } // T12
  | { t: 'chainRestart' } | { t: 'runtimeError'; where: 'rules' | 'render' | 'save' | 'audio' | 'unknown' }
  | { t: 'back' } | { t: 'online'; on: boolean } | { t: 'copied'; ok: boolean };                          // T15, T16
export type GameCmd = UiCommand | GameEvent;

export interface Settings { sound: boolean; reducedMotion: boolean; targetBig: boolean; symbolsBig: boolean;
  singleKeys: boolean; locale: Locale | null; }                                                          // T08
export interface TutorialState { board: 1 | 2 | 3; step: 'peel' | 'paint'; again: boolean;               // T04, T14
  peeled: Color[]; blame: number[]; }                                                                  // T14, T65: 벗긴 색의 순서, 테두리 칸
export interface UiState { screen: Screen; mode: 'overpaint' | 'chain'; boardId: string | null;
  selColor: Color | null; pressCell: number | null; cursor: number | null;                              // T18
  rewindSel: Color | null; hint: Hint | null; shareText: string | null;                                 // T29, T36
  streak: { shown: number; best: number } | null; chainLeft: number[] | null;                           // T33, T30
  zoomTarget: boolean; settings: Settings; inputEnabled: boolean; hintsLeft: number;                     // T01, T08
  layers: LayerId[]; tutorial: TutorialState | null; errorKey: string | null;                           // T11, T14
  menu: MenuView | null; notices: Notice[];                                                             // T37, T38
  nextDaily: { done: boolean; minutesLeft: number } | null;                                             // T39
  info: BoardInfo | null; loading: 'normal' | 'slow' | 'fail' | null;                                   // T40
  resume: 'resume' | 'reset' | 'intro' | null; confirm: 'giveUp' | 'answer' | 'reset' | null;           // T40, T51
  showDrops: Drop[] | null; nextId: string | null;                                                      // T64, T50
  clear: ClearMoment | null; grade: GradeResult | null;                                                 // T40
  replay: { kind: 'answer' | 'again'; i: number; total: number } | null;                                // T40
  copied: boolean | null; adFrom: 'next' | 'retry' | null; toast: TextRef | null;                       // T40
  guide: TextRef | null;                                                                                // T55: 판 안내줄
  chainMsg: TextRef[]; }                                                                                // T45
export interface ViewModel { screen: Screen; n: number; cells: Cell[]; target: Cell[]; marks: string[] | null;
  divergeAt: number | null; firstWrong: number | null;                                                  // T03
  drops: DropView[]; rewindSel: Color | null;                                                           // T29
  key: { drop: number; cell: number | null } | null; blame: number[];                                   // T27, T65
  chips: { color: Color; used: boolean; selected: boolean }[]; rewindsLeft: number | null; stars: 1 | 2 | 3 | null;
  phase: PhaseCode | null; hintCell: [number, number] | null; cursor: number | null; hintsLeft: number;  // T01, T18, T46
  layers: LayerId[]; settings: Settings;                                                                // T08, T11
  buttons: { id: UiId; enabled: boolean; arg?: string }[];                                              // T19
  textKeys: { slot: string; key: string; params?: Params }[];                                          // T52
  shareText: string | null; menu: MenuView | null;                                                      // T16, T37
  streak: { shown: number; best: number } | null;                                                       // T33
  chain?: { blobs: [number, number, ChainColor][]; popped: number[]; triesLeft: number; used: number;    // T30
    paint: ChainPaint[]; tap: number | null; left: number[]; marked: number[];                           // T30
    dots: ('done' | 'now' | 'todo')[]; filled: boolean;                                                 // T30, T58
    legend: { color: 'K' | ChainColor; cells: [number, number][] }[] }; }                                // T59

export interface SaveData { v: 2; pack: Record<'daily' | 'campaign' | 'tutorial', string>; cur: string | null; // T09
  games: Record<string, { st: PlayState; at: string }>;                                                 // T21
  results: Record<string, ResultRecord>;                                                                // T21, T35
  daily: { date: string; id: string; done: boolean } | null;
  streak: { cur: number; best: number; last: string } | null;                                           // T07
  settings: Settings; hintDate: string | null; tutorial: number; }                                      // T06, T08
export interface ChainSave { v: 1; pack: string; cur: string | null;                                     // T17
  games: Record<string, ChainState>; results: Record<string, 1 | 2 | 3>; }
export type SaveResult = { ok: true } | { ok: false; reason: 'off' | 'full' | 'future' };                // T38
export type SaveNote = 'ok' | 'empty' | 'broken' | 'future' | 'packChanged';                             // T22
```

### 2.3 `src/core/ports.ts`

```ts
export interface RenderPort { draw(view: ViewModel): void;
  playClear(m: ClearMoment, reducedMotion: boolean): Promise<void>; cancelFx(): void;
  playChain(fx: ChainFx): Promise<void>;                                                                // T31
  hit(px: number, py: number): HitTarget;
  copyText(text: string): void; onCopied(cb: (ok: boolean) => void): void; }                            // T16
export interface InputPort { onCommand(cb: (cmd: UiCommand) => void): void; setEnabled(on: boolean): void;
  setSingleKeys(on: boolean): void; }                                                                   // T08
export interface AudioPort { unlock(): void; tones(freqs: number[], stepMs: number, keyIndex: number): void;
  play(specs: ToneSpec[]): void;                                                                        // T32
  setMuted(muted: boolean): void; stopAll(): void; available(): boolean; }                              // T67
export interface EnvPort { onEvent(cb: (e: { t: 'back' } | { t: 'online'; on: boolean }) => void): void;
  online(): boolean; pushBack(): boolean; }                                                             // T15
export interface SavePort {
  read(pack: SaveData['pack']): { data: SaveData | null; note: SaveNote; tutorialKept: number };       // T22, T63
  write(d: SaveData): SaveResult; available(): boolean; reset(): { ok: boolean };                      // T22, T38, T51
  readChain(pack: string): { data: ChainSave | null; note: SaveNote }; writeChain(d: ChainSave): SaveResult; } // T17, T38, T62
export interface ClockPort { now(): number; localDate(): string;
  minutesToNextDate(): number;                                                                          // T39
  after(ms: number, cb: () => void): () => void; }                                                      // T23
export type PortalId = 'poki' | 'cg' | 'gd' | 'mock';
export interface PortalAdapter { readonly id: PortalId; init(): Promise<void>; loadingStart(): void;
  loadingFinished(): void; gameplayStart(): void; gameplayStop(): void; interstitial(): Promise<AdResult>;
  rewarded(): Promise<boolean>; onPause(cb: (paused: boolean) => void): void; happy(): void;
  lang(): Locale | null; openExternalLink(url: string): boolean; readonly storage: KeyValueStore; }     // T10: 위치만 이동
```

### 2.4 모듈마다 내보내는 함수

- 이 표의 이름만 다른 모듈에서 부를 수 있음. 나머지 함수는 모듈 안에서 자유
- 부르는 작업은 모두 만드는 작업을 선행으로 둠. `calc/plan.mjs` 가 이 표를 읽어 검사 [확인: 계산 출력 1]
- 13d 와 C-21a 는 부품을 직접 조립 → 두 작업이 만들어 넣는 함수의 행에 모두 적음. C-21a 는 `boot` 를 부르지 않음: 주소를 읽지 않고 `arm` 을 `'chain'` 으로, 포털을 `createPortal('mock', clock)` 으로 고정
- C-21a 도 `GameDeps` 의 칸을 채우려고 덧칠 규칙을 넣음. 연쇄 세션에서 부르는 횟수 = 0
- `| null` 처럼 값이 없을 수 있는 자리도 형에 적음. 인자나 반환의 형이 없는 함수 0개 (T35)

| 파일 | 내보내는 것 | 작업 | 부르는 작업 |
|---|---|---|---|
| `src/core/rules/overpaint/index.ts` | `overpaint: OverpaintRules` | C-02 | C-04a, C-04b, C-05a, 13a, 13b3, 13d, C-21a |
| `src/core/rules/chain/index.ts` | `chain: ChainRules`<br>`chainWaves(b: ChainBoard, tap: number, unmarkMs: number \| null): ChainFx` (T31)<br>`chainSuccess(b: ChainBoard): ChainFx`<br>`chainTones(cue: ChainFx \| 'egg' \| 'bad'): ToneSpec[]` | C-18a | C-18c, 13c1, 13d, C-21a |
| `src/core/pack/index.ts` | `createPackLoader(paint: OverpaintRules['paint']): PackLoader`<br>`sha256(text: string): string` | C-04b | C-04a, C-18c, 13a, 13d, C-21a |
| `src/core/progress/index.ts` | `nextStreak(prev: SaveData['streak'], boardDate: string): SaveData['streak']`<br>`shownStreak(streak: SaveData['streak'], today: string): number`<br>`recordResult(prev: ResultRecord \| null, grade: GradeResult, stars: 1 \| 2 \| 3 \| null, at: string): ResultRecord` | C-08b | 13a, 13c1 |
| `src/core/i18n/index.ts` | `createI18n(tables: I18nTables, locale: Locale): I18n`<br>`pickLocale(saved: Locale \| null, portal: Locale \| null, browser: string): Locale` | C-09 | 13d, C-21a |
| `src/core/i18n/ko.ts`, `en.ts` | `ko: TextTable`, `en: TextTable` | C-09 | 13d, C-21a |
| `src/core/i18n/name.ts` | `gameName: Record<Locale, string>`. `ko.ts` 와 `en.ts` 의 `app.name` 이 이 값을 씀 | C-09 | C-17 |
| `src/core/i18n/error-keys.ts` | `errorKey(code: ErrorCode \| ChainErrorCode, phase: PhaseCode \| null, color: Color \| null): TextRef` (T55) | C-09 | 13a, 13c1 |
| `src/core/i18n/chain/index.ts` | `chainKo: TextTable`, `chainEn: TextTable` | C-18a | 13d, C-21a |
| `src/game/view/index.ts` | `selectVM(board: Board \| null, st: PlayState \| null, ui: UiState, fb: Feedback \| null): ViewModel` (T46)<br>`layout(vm: ViewModel, vp: Viewport): Layout`<br>`render(vm: ViewModel, vp: Viewport): Command[]`<br>`hitTest(L: Layout, x: number, y: number): HitTarget`<br>`seqClear(vm: ViewModel, vp: Viewport, m: ClearMoment, reducedMotion: boolean): Frame[]` | C-05a | 13a, 13d, C-21a (`hitTest`) |
| `src/game/view-chain/index.ts` | `selectChainVM(board: ChainBoard \| null, st: ChainState \| null, ui: UiState): ViewModel` (T46)<br>`layoutChain(vm: ViewModel, vp: Viewport): Layout`<br>`renderChain(vm: ViewModel, vp: Viewport): Command[]`<br>`seqChain(vm: ViewModel, vp: Viewport, fx: ChainFx): Frame[]` | C-18a | 13c1, 13d, C-21a |
| `src/game/machine/index.ts` | `createMachine(deps: GameDeps, parts: GameParts): Game` | 13a | 13c1 |
| `src/game/share.ts` | `shareText(firstWrong: number \| null, info: ShareInfo, t: I18n['t']): string` (T35, T54) | 13b3 | 13c1 |
| `src/game/tutorial.ts` | `peel(ts: TutorialState, n: number, drops: Drop[], cell: number): { ok: boolean; state: TutorialState; blocked: Color \| null }` (T65)<br>`tutorialLayers(ts: TutorialState): LayerId[]` | 13b3 | 13c1 |
| `src/game/settings.ts` | `applySetting(s: Settings, id: UiId): Settings` | 13b3 | 13c1 |
| `src/game/replay.ts` | `replaySteps(count: number, kind: 'answer' \| 'again'): number[]` (시각 ms) | 13b3 | 13c1 |
| `src/game/index.ts` | `createGame(deps: GameDeps): Game` | 13c1 | 13d, C-21a |
| `src/ports/render/index.ts` | `createCanvasRender(root: HTMLElement, view: ViewFns, layers: LayerView[], i18n: I18n): RenderPort`<br>형 `ViewFns`, `LayerView` (아래) | C-05b | 13b1, 13b2, 13c2, C-18b, 13d, C-21a |
| `src/ports/render/layers/*.ts` | 파일마다 `LayerView` 1개 | 13b1, 13b2, 13c2, C-18b | 13d, C-21a |
| `src/ports/input/index.ts` | `createInput(root: HTMLElement, win: Window, hit: RenderPort['hit']): InputPort` | C-06 | 13d, C-21a |
| `src/ports/input/env-events.ts` | `createEnv(win: Window): EnvPort` | 13c2 | 13d, C-21a |
| `src/ports/audio/index.ts` | `createAudio(win: Window): AudioPort` | C-07 | 13d, C-21a |
| `src/ports/save/index.ts` | `createSavePort(store: KeyValueStore, today: () => string): SavePort` (T41) | C-08a | 13d, C-21a |
| `src/ports/clock/index.ts` | `createClock(): ClockPort` | C-01b | 13d, C-21a |
| `src/ports/portal/detect.ts` | `detectPortal(env: PortalEnv, included: PortalId[]): PortalId` | C-10 | 13d |
| `src/ports/portal/types.ts` | 형 `PortalEnv` 1개만 남음. 나머지 포털 형은 `src/core/ports.ts` 로 옮김 (T10) | C-10 | 13d |
| `src/ports/portal/registry.ts` | `included: PortalId[]` (승인 전 = `['mock']`)<br>`createPortal(id: PortalId, clock: ClockPort): PortalAdapter` (가드 포함) | C-10 | 13d, C-21a |
| `src/main.ts` | `boot(env: BootEnv): Promise<Game>` | 13d | C-17 의 빌드 |

```ts
// src/game/machine/index.ts 에서 선언 (L2)
export interface GameDeps { rules: { overpaint: OverpaintRules; chain: ChainRules }; loader: PackLoader;
  packsRaw: PacksRaw; render: RenderPort; input: InputPort; env: EnvPort; audio: AudioPort; save: SavePort;
  clock: ClockPort; i18n: I18n; portal: PortalAdapter; arm: 'overpaint' | 'chain'; }                     // T09, T15, T24
// src/game/share.ts 에서 선언 (L2). 주소, 판, 좌표, 색의 칸 없음                                            // T35
export interface ShareInfo { name: string; serial: number | null; label: GradeLabel; stars: 1 | 2 | 3 | null;
  attempt: number; hintUsed: boolean; rewinds: number; streak: number;                                   // T54: 언어는 t 가 정함
  k: number; end: 'solved' | 'wrong' | 'partial'; }                                                      // T35: 방울 수, 끝난 모양
// src/ports/portal/types.ts 에서 선언 (ADR-004 원문과 같음)                                               // T35
export interface PortalEnv { search: string; protocol: string; hostname: string; ancestorOrigins: string[]; referrer: string; }
// src/ports/render/index.ts 에서 선언 (L3). 13d 가 arm 에 맞는 함수를 골라 넣음                              // T35
export interface ViewFns { layout(vm: ViewModel, vp: Viewport): Layout; render(vm: ViewModel, vp: Viewport): Command[];
  hitTest(L: Layout, x: number, y: number): HitTarget;
  seqClear: ((vm: ViewModel, vp: Viewport, m: ClearMoment, reducedMotion: boolean) => Frame[]) | null;
  seqChain: ((vm: ViewModel, vp: Viewport, fx: ChainFx) => Frame[]) | null; }
export interface LayerView { readonly ids: LayerId[]; mount(host: HTMLElement, i18n: I18n): void; update(vm: ViewModel): void; } // T11
```

- `Game` 은 설계 2.5 그대로: `start`, `dispatch`, `ui`, `onScreen`, `dispose`. 선언 위치 = `src/game/machine/index.ts`
- `BootEnv` = 설계 2.5 그대로, 선언 위치 = `src/main.ts`. `included` 값은 `registry.ts` 에서 받음
- `ViewFns`: 덧칠 = `seqChain` 이 `null`, 연쇄 = `seqClear` 가 `null`. `null` 인 쪽의 재생을 부르면 바로 resolve
- `createMachine` 의 `GameParts` = 13b3, 13c1 의 함수 묶음. 13a 는 시험에서 가짜 묶음을 넣고, 13c1 이 실제 묶음을 넣음. 묶음의 형은 13a 가 선언하고 22팀 안에서만 씀

## 3. C-01 시작 안내

- 착수 관문이 열린 뒤의 순서. 그 전에는 읽기만 함

### 3.1 빌드 도구 (C-01a, 24팀)

| 항목 | 값 |
|---|---|
| 실행 | `node --disable-warning=ExperimentalWarning --disable-warning=MODULE_TYPELESS_PACKAGE_JSON tools/build/build.mjs` |
| 인자 [제안] | `--entry` (기본 `src/main.ts`)<br>`--shell` (기본 `src/shell/index.html`)<br>`--styles` (기본 `src/shell/styles`, 없으면 빈 것으로 처리)<br>`--packs` (기본 `src/packs`, 파일 1개도 가능)<br>`--out` (기본 `dist`)<br>`--tests` (단계 4 에서 돌릴 시험, 쉼표로 구분. 기본 = 아래 기본 범위. `none` = 건너뜀) |
| 종료 코드 [제안] | 0 = 성공, 1 = 검사 실패, 2 = 인자나 파일 오류. 1 과 2 에서는 `--out` 에 새 파일 0 |
| 결과 | `index.html`, `SHA256SUMS`, `build-log.json` (B1 ~ B9 값, node 버전, 돌린 시험 범위와 통과 수) |
| 같은 입력 | 2회 실행의 `index.html` 바이트가 같음. 현재 시각과 절대 경로를 결과에 넣지 않음 |
| `package.json` | `"private": true`, `"dependencies": {}` 만. **`type` 칸을 넣지 않음**. 설치 명령 0 |
| 파일 확장자 | `src/`, `tests/` = `.ts`, `tools/` = `.ts` 나 `.mjs`. `.js` 파일 0개 |

모듈 설정을 이렇게 정한 이유

- 8팀 원본 시험은 `require` 를 쓰는 `.js` 파일. 루트에 `"type": "module"` 을 두면 모두 실행 불가
- 사본 실험 (2026-12-09, Node 24.11.1) [확인: 실행]

| 루트 `package.json` | 8팀 `.js` 시험 (사본) | 새 `.ts` 시험 1건 |
|---|---|---|
| 없음 | 133 통과, 3 실패 | 통과 |
| `type` 칸 없음 (채택) | 133 통과, 3 실패 | 통과. 경고 1줄은 위 실행 인자로 끔 |
| `"type": "module"` | 0 통과, 파일 12개 모두 실패 | 통과 |

- 사본이 136건인 이유: 프로토타입 폴더만 복사해 그 밖의 자료 파일 3개가 없음 [확인: 사본을 다시 만들어 실행, 없는 파일 이름 확인]

| 없는 자료 | 읽는 시험 파일 | 원본의 시험 수 | 사본에서 세는 수 |
|---|---|---:|---:|
| `10_idea/tools/experiment_boards_output.txt` | `overpaint-solver.test.js` | 21 | 파일째 실패 1 |
| `80_gameplay/boards/retest_v1.json` | `retest-boards.test.js` | 2 | 파일째 실패 1 |
| `80_gameplay/test-sheets/boards-print.html` | `overpaint-html.test.js` 의 H13 | 1 | 실패 1 |

- 계산: 157 − 21 − 2 + 2 = 136, 그중 실패 3. 이 실험은 모듈 설정만 비교하며 157건 전체의 증거가 아님
- 원본 위치에서는 157 통과, 0 실패 [확인: 2026-12-09 실행]. 루트에 실제 `package.json` 을 둔 뒤의 157건 확인 = **C-01a 가 원본 위치에서 실행**
- 명령 = `node --test "docs/80_gameplay/prototypes/tests/*.test.js"`

빌드 단계

1) 형 검사: 생략 (`tsc` 없음, D14-3/MR-10)
2) 판 생성: 사양이나 시드가 바뀐 때만 Python 생성기 실행. C-01 에서는 건너뜀
3) 팩 검사: JSON 이 v2 스키마에 맞는지
4) 시험 실행: 기본 범위 = 원문의 L1, L3, L5 와 V-a, V-b ([빌드, 배포](../60_engineering/lead-1/build-and-deploy.md) 2장)
5) 형 제거 → 모듈 결합 (X6, X7) → 셸에 넣기
6) 상한 검사 B1 ~ B9
7) 결과와 해시 쓰기

단계 4 의 시험 범위 [제안: 폴더로 옮긴 것]

| 원문의 층 | 폴더 |
|---|---|
| L1 단위 (규칙, 힌트, 클리어, 저장) | `tests/rules/**`, `tests/save/**`, `tests/chain/c18a/**` |
| L3 팩 검증 | `tests/pack/**`, `tests/chain/c18c/**` |
| L5 포털 mock | `tests/portal/**`, `tests/game/t13a/**` |
| V-a, V-b | `tests/render/c05a/**` |

- 빌드를 부르는 시험 (`tests/build/**`, `tests/release/**`)은 넣지 않음. 넣으면 빌드가 자기를 끝없이 부름
- 개발 중에는 미리 쓴 시험이 실패하므로 통합이나 완료인 작업만 `--tests` 로 넘김. 값은 `node docs/71_build/calc/plan.mjs --tests` 가 출력
- C-20 이 끝나고 C-05a r2 (V-a, V-b 기준 갱신)가 끝나기 전에는 `tests/render/c05a/**` 의 V-a, V-b 가 옛 기준이라 실패함 → `--tests` 명령이 이 폴더를 통째로 빼고 "기준 갱신 대기 (미실행)"로 알림 [확인: 계산 출력 13]. 같은 폴더의 다른 C-05a 시험도 미실행이며 C-05a r2 의 통합 때 다시 실행. 통과 수에 넣지 않음. C-15 와 C-14 의 빌드는 C-05a r2 뒤에만 만듦
- 시험이 0건이면 실패로 처리. node 는 맞는 파일이 없어도 종료 코드 0 을 냄 [확인: 실행]. 예외 = `none`
- `tests/build/**` 안에서 빌드를 부를 때는 `--tests none`
- **C-17 과 C-21b 는 `--tests` 사용 금지**. 기록의 범위가 기본 범위와 다르면 동결 실패

셸에 넣는 자리 [제안]

| 셸의 글자 | 바꿔 넣을 것 |
|---|---|
| `<!-- build:style -->` | `--styles` 폴더의 `.css` 를 이름 순서로 합친 `<style>` 1개 |
| `<!-- build:packs -->` | 팩마다 `<script type="application/json" id="pack-이름">`. 이름 = `daily`, `campaign`, `tutorial`, `chain`, `fw-check`. JSON 안의 `<` 는 6글자 `\u003c` (역슬래시, u, 0, 0, 3, c)로 바꿈 |
| `<!-- build:script -->` | 결합한 실행 코드 `<script>` 1개 |
| `__SCRIPT_SHA256__` | CSP 의 실행 코드 해시 (base64) |

- 자리 글자가 정확히 1번씩 없으면 종료 코드 1
- 복원 시험 (C-01a): 값에 `</script>` 가 든 자료를 넣음 → 결과의 그 블록 안에 `<` 0개 → `JSON.parse` 로 꺼낸 값 = 넣은 값
- `fw-check` 파일이 없으면 그 블록만 빼고 진행. 화면은 k 없는 문구를 씀 (T34)
- C-01 의 입력 = `tests/fixtures/entry-dev.ts`, `shell-dev.html`, `pack-dev.json` (25팀 작성, 판 `T99` 1개). `src/main.ts` 는 13d 가 만듦
- B1 ~ B9 의 값 = [빌드, 배포](../60_engineering/lead-1/build-and-deploy.md) 3장. B1 은 gzip 80 KB 경보, 100 KB 중단
- 형 제거가 실패하는 문법을 만나면 JS 와 JSDoc 로 후퇴 (+3 h, 당일 메인 보고)

### 3.2 셸과 시계 (C-01b, 23팀)

| 항목 | 값 |
|---|---|
| 셸 본문 | `<div id="app">` 1개와 그 안의 빈 격자 (L01). 3.1 의 자리 글자 4개 |
| CSP | meta 1개, `<head>` 의 첫 실행 코드보다 앞.<br>`default-src 'self'`, `script-src 'self' 'sha256-__SCRIPT_SHA256__'`, `connect-src 'self'`, `img-src 'self' data:`, `font-src 'self'`, `style-src 'self' 'unsafe-inline'`, `object-src 'none'`, `base-uri 'none'`, `form-action 'none'` |
| `now()` | 기기 시각 ms |
| `localDate()` | 기기 현지 날짜 `YYYY-MM-DD`. UTC 글자를 자르지 않음 |
| `minutesToNextDate()` | 기기 현지의 다음 0시까지 남은 분, 올림. 예: 23:59:30 → 1, 00:00:00 → 1440 (T39) |
| `after(ms, cb)` | `ms` 뒤 1회 실행. 돌려준 함수를 부르면 취소, 두 번 불러도 예외 0 |

- CSP 의 원문 = [설계 보완](../60_engineering/adopted/architecture-addendum.md) 2.2 [확인: 대조, 포털 출처만 뺌], 시험 = 공백-af

### 3.3 공개 형 (C-01c, 22팀)

1) 5.1 의 "6부서 답" 칸 67개 = 2026-12-09 에 모두 참. 착수 전에 [6부서 답](../60_engineering/adopted/interface-answers.md)의 변경 이력이 0.1 뒤로 바뀌었는지만 확인
2) 바뀌었으면 2장과 4장에 먼저 반영하고 7.2 에 적음. 답이 없는 새 형 질문이 생기면 **시작 불가** (D22-3)
3) 2.1 의 이름은 설계 2.5 에서, 2.2 와 2.3 은 이 문서에서 옮김
4) 모든 형에 `export` 를 붙임. `ports.ts` 는 `types.ts` 를 `import type` 으로 읽음
5) `PortalEnv` 는 옮기지 않음. C-10 의 `src/ports/portal/types.ts` 에 둠 (2.4)
6) 시험. 두 이름 모두 대상은 `types.ts` 와 `ports.ts` 2개
   - X3 = 형을 지우는 데 실패 0, 지운 뒤 남는 실행 코드 0줄
   - X6 = 금지한 내보내기와 가져오기 0 (1.2)
   - 2.1 ~ 2.3 의 이름 빠짐 0 은 정식 번호가 없어 X3 파일에 함께 둠 [제안]

### 3.4 첫날 순서 (2027-02-01, 관문이 열렸을 때)

1) 25팀: [배정표](01_task-board.md) 4.1 의 C-01a, C-01b, C-01c 시험 작성 → FAIL 출력을 `docs/71_build/test/<작업>.md` 에 기록
2) 24, 23, 22팀: 자기 시험의 FAIL 확인 뒤 구현
3) 25팀의 다른 에이전트: 리뷰 → `docs/71_build/review/<작업>.md`
4) 25팀: 세 작업의 통합 시험과 C-01 카드 점검
5) 작업마다 커밋 1건. 걸린 시간을 작업 기록에 적음

## 4. 접점별 동작 약속

### 4.1 접점 목록

- 제공 = 만드는 작업, 사용 = 부르는 작업. 정의 원문이 "이 문서"인 것은 설계에 없던 접점

| # | 접점 | 제공 → 사용 | 정의 원문 | 자세히 |
|:---:|---|---|---|---|
| I01 | `types.ts`, `ports.ts` | C-01c (22) → 전 작업 | 설계 2.5, 이 문서 2장 | 2장 |
| I02 | 빌드 명령, 자리 글자 | C-01a (24) → C-01b (23), 13d (23), C-17 | 설계 2.5.3, 이 문서 3.1 | 3.1 |
| I03 | `OverpaintRules` | C-02 (22) → C-04a (24), 13a, 13d, C-21a (23) | 설계 2.5 | 4.2 |
| I04 | `ChainRules`, 연쇄 시간표와 소리 | C-18a (22) → C-18c (24), 13c1, 13d, C-21a (23) | 설계 2.5, 2.5.2, 이 문서 2.4 | 4.2, 4.11 |
| I05 | `PackLoader`, `sha256` | C-04b (22) → C-04a, C-18c (24), 13d, C-21a (23) | 설계 2.5 | 4.3 |
| I06 | 팩 v2 JSON 과 lock | C-04a, C-18c (24) → 13a, 13c1 (22), C-16 (8) | 설계 3.2, 설계 보완 5장, 이 문서 4.3 (`fw-check.json`) | 4.3 |
| I07 | 화면 계산 함수 (`ViewFns`) | C-05a, C-18a (22) → C-05b (23, 주입), 13d, C-21a (23) | 설계 2.5, 이 문서 2.4 | 4.4 |
| I08 | `RenderPort`, `LayerView` | C-05b, 13b1, 13b2, 13c2, C-18b (23) → 13a, 13c1 (22), 조립 13d, C-21a (23) | 설계 2.5, 이 문서 2.4 | 4.4 |
| I09 | `InputPort` | C-06 (23) → 13a (22), 조립 13d, C-21a (23) | 설계 2.5 | 4.5 |
| I10 | `EnvPort` | 13c2 (23) → 13c1 (22), 조립 13d, C-21a (23) | 이 문서 2.3 | 4.5 |
| I11 | `AudioPort` | C-07 (23) → 13a, 13c1 (22), 조립 13d, C-21a (23) | 설계 2.5, 이 문서 2.3 (`play`) | 4.6, 4.11 |
| I12 | `SavePort` | C-08a (23) → 13a, 13c1 (22), 조립 13d, C-21a (23) | 설계 2.5, 7장 | 4.7 |
| I13 | `ClockPort` | C-01b (23) → 13a, 13c1 (22), C-10 (24), 조립 13d, C-21a (23) | 설계 2.5 | 3.2 |
| I14 | `PortalAdapter`, `registry` | C-10 (24) → 13a (22), 13d, C-21a (23) | ADR-004 4 ~ 7장 | 4.8 |
| I15 | `KeyValueStore` | C-10 (24) → C-08a (23) | 설계 2.5 | 4.7 |
| I16 | `I18n`, `errorKey` | C-09 (22) → 13b1, 13b2, 13c2 (23), 13a, 조립 13d, C-21a (23) | 설계 2.5 | 4.9 |
| I17 | `createGame`, `Game` | 13c1 (22) → 13d, C-21a (23) | 설계 2.5 | 4.10 |
| I18 | CSS 변수 이름 | C-05b, C-20 (23) → C-05a (22)가 이름만 사용 | [토큰 문서](../40_design/lead-1/design-tokens.md) 9장<br>연쇄 색 `--chain-*` = 이 문서 4.11 (C-18b → C-18a) | 4.4, 4.11 |

팀이 다른 선행 중 함수를 부르지 않는 것 (순서만 지킴)

| 선행 → 작업 | 넘기는 것 |
|---|---|
| C-02 → C-03 | Python 이라 호출 0. 같은 규칙인지는 시험으로 대조 |
| C-05b → C-09 | 글자가 들어갈 자리의 폭만 확인 |
| C-06 → 13b3 | 키 이름 (`KeyName`)만 사용 |
| C-05a, C-05b → C-18c | 카드 C-18 의 선행을 유지한 것. 호출 0 |
| 13b1, 13b2, 13c2 → C-20 | 최종 모양을 입힐 실제 층. 호출 0 |
| 13d → C-15, C-14, 그 밖 → C-17 | 통합 빌드와 기록 |
| C-04a, C-06, C-07, C-08a, C-09 → C-06b | 확인용 빌드 2 의 재료. 25팀이 시작 파일로 묶음 |
| C-06b → C-16 | 44판을 손으로 풀 확인용 빌드 2. 8팀이 풂 |
| C-20 → C-05a r2 → C-15, C-14 | 최종 모양에 맞춘 V-a, V-b 의 새 기준 |

### 4.2 규칙 엔진 (I03, I04)

- 모든 함수는 입력을 바꾸지 않고 새 상태를 돌려줌. 시계, 난수, 화면 참조 0 (X1)
- 실패 = `{ ok: false, error }`, 상태 변화 0. 예외를 던지지 않음
- 검사 순서 = 행동마다 아래 표의 위에서 아래. 먼저 걸린 코드 1개만 돌려줌
- 예외: `E_COLOR_USED` 와 `E_CELL_HAS_DROP` 은 놓은 방울을 처음부터 보며 먼저 걸린 쪽. 예: 1번 방울의 칸에 2번 방울의 색을 놓으면 `E_CELL_HAS_DROP` [확인: `overpaint-engine.js` 191~194행]

| 행동 | 코드 | 생기는 조건 | 시험 |
|---|---|---|---|
| `drop` | `E_DROP_PHASE` + `phase` | 놓을 수 없는 국면 (불일치, 성공, 실패) | ER1 |
| `drop` | `E_COLOR_ABSENT` | 이 판에 없는 색 | ER1 |
| `drop` | `E_OUT_OF_BOARD` | 판 밖 좌표 | ER1 |
| `drop` | `E_COLOR_USED` | 이미 놓은 색 | ER1 |
| `drop` | `E_CELL_HAS_DROP` | 방울이 놓인 칸 | ER1 |
| `rewind` | `E_REWIND_PHASE` + `phase` | 되감을 수 없는 국면 (여분 없음, 성공, 실패) | ER1 |
| `rewind` | `E_NOT_DROPPED` | 놓지 않은 색 | ER1 |
| `giveUp` | `E_ALREADY_ENDED` | 이미 성공하거나 실패한 판 | ER1 |
| `retry` | `E_RETRY_NOT_FAILED` | 실패가 아닌 판 | ER1 |
| `viewAnswer` | `E_ANSWER_NOT_FAILED` | 실패가 아닌 판 | ER1 |
| `hint` | `E_HINT_PHASE` | 진행이나 여분 없음이 아님 | ER1 |
| `hint` | `E_HINT_USED` | 받은 `hintsLeft` 가 0 | ER1, 공백-j |
| `hint` | `E_HINT_NO_STEP` | 풀이기가 다음 단계를 못 냄. 남은 횟수 차감 0 | ER1 |
| 연쇄 `tap` | `E_CHAIN_OUT_OF_BOARD` [제안] | 판 밖 좌표. 시도 소모 0 | CH3 |
| 연쇄 `tap` | `E_CHAIN_ON_BLOB` | 알이 있는 칸. 시도 소모 0 | CH3 |
| 연쇄 `tap` | `E_CHAIN_ENDED` [제안] | 성공 뒤 또는 시도 0 인 뒤. 시도 소모 0 | CH3 |

- 새 행동 `restart` (T13): 진행 중 (`progress`, `nospare`, `mismatch`)에만 성공. 끝난 판이면 `E_ALREADY_ENDED`
- `firstWrong`: n = K 이고 불일치일 때만 1 ~ K 의 순번, 그 밖 `null`. 값은 벡터 5,200줄과 같아야 함 (공백-ah)
- `feedback`: 불일치나 실패가 아니면 `null`. 부르는 곳은 `src/game/` 1곳
- 연쇄 파동이 움직이는 동안의 판 탭은 엔진이 아니라 13c1 이 버림 (T56, 4.11). 연쇄에서 `setEnabled(false)` 사용 0회
- `PlayState.hintsLeft` 는 8팀 시험 이식용으로만 남김. 제품의 판정은 인자 `hintsLeft` 로만 함 (T01)
- `divergeAt` 은 이식 시험용. 안내의 k 와 공유의 ◆ 는 모두 `firstWrong` (T03)

### 4.3 팩 (I05, I06)

| 상황 | 동작 | 시험 |
|---|---|---|
| 정상 팩 | `{ ok: true, state: Pack }` | PL1 |
| 칸이 없거나 형식이 다름 | `P_SCHEMA` → 아래 "팩 오류의 화면", 판 진입 0 | PL2, ST1 전이 4 |
| `content_sha256` 이 다름 | `P_HASH` → 위와 같음 | PL3 |
| 정답을 칠한 결과가 목표판과 다름 | `P_REPLAY` → 위와 같음 | PL4 |
| 팩 범위 밖 날짜 | `boardForDate` = `null` → 캠페인 이어하기 | PL5 |
| 없는 판 이름 (덧칠) | `boardById` = `null` → 캠페인에서 아직 안 푼 첫 판. 모두 풀었으면 첫 판 (T49) | ST4 |
| 입문 3판이나 연쇄 1, 4, 6판이 팩에 없음 | 팩 오류로 처리. 다른 판으로 바꾸지 않음 (T49) | ST1 전이 4 |

팩 오류의 화면 (T48)

| 항목 | 확정한 처리 |
|---|---|
| 층 | **L01** 의 실패 상태 (`loading` = `fail`). L18 은 열지 않음 |
| 문구 | `err.load.fail`. `P_SCHEMA`, `P_HASH`, `P_REPLAY` 모두 같음 |
| 버튼 | `tryAgain` 1개, 글자 `load.retry.btn` |
| 누르면 | 전이 21: 팩을 다시 검증. 또 실패하면 같은 화면 |
| `Screen`, `errorKey` | `오류`, `null`. 판과 상태는 `null` → T46 의 빈 화면 값 |
| 검증할 팩 (T49) | 덧칠 세션 = 일일, 캠페인, 입문 3개. 연쇄 세션 = 연쇄 1개. 쓰지 않는 쪽의 오류는 무시 |

- 원문이 서로 다름: [설계](../60_engineering/lead-1/architecture.md) 4.2 의 전이 4 = L18. [화면 명세](../50_uiux/lead-1/screen-spec.md) 82행과 184행, 흐름 F23, [문구](../50_uiux/lead-1/ux-copy.md) 560행 = L01. 화면 명세 100행의 L18 에는 "판 데이터 오류"도 있음
- 확정 = L01 (Q1). 화면의 정본인 5부서 3문서가 같은 값이고, 설계 전이 4 의 L18 은 이 답이 대체. 100행의 글자 정리 = 5부서 (배정표 BR-21)

- `load` 는 기다림 없이 바로 돌려줌 → sha256 은 `src/core/pack/` 안의 순수 계산 (T25)
- `P_REPLAY` 는 그 팩의 **전 판**을 `paint` 로 대조. `load` 에 날짜가 없어 오늘 판만 고를 수 없음 (6부서 답 5.3 의 1번). 걸리는 시간 [미확인], C-15 에서 측정
- 연쇄 팩은 6판을 담고 세션은 1, 4, 6판만 씀 (T49)
- 해시 대상 = `boards` 배열만 (T28). 스키마의 정본 = [설계 보완](../60_engineering/adopted/architecture-addendum.md) 5장
- 팩 도구: `node tools/pack/build.mjs --in <파일> --mode overpaint|chain --out <파일> --lock <파일>`. 종료 코드 0 = 통과, 1 = 검증 실패, 2 = 인자 오류
- `fw-check.json` (C-04a 가 만듦) = `{ "v": 1, "checked": 검사한 수, "falseCount": 거짓 수, "packs": 덧칠 팩 3개의 content_sha256 }`. 공백-m 의 결과이며 팩을 다시 만들 때마다 새로 씀 (T34)
- 덧칠 팩 3개 = `packs.lock`, 연쇄 팩 = `chain.lock`

### 4.4 화면 (I07, I08)

| 접점 | 약속 | 시험 |
|---|---|---|
| `selectVM` | 같은 입력 = 같은 결과. `firstWrong` 은 받은 값을 옮기기만 함 | RD2 |
| 판이 없을 때 (T46) | `board` 와 `st` 는 함께 `null`. 아래 "빈 화면 값"을 돌려줌. 예외 0 | RD2 에 단언 추가 |
| `cells`, `drops` 의 출처 (T64) | `ui.showDrops` 가 있으면 그 방울, 없으면 `st.drops` | RD2 에 단언 추가 |
| `drops` | 놓은 순서대로 색, 칸, 순번 (1부터). `fading` = `rewindSel` 을 되감으면 사라질 방울 (`rewindPreview`). 고른 색이 없으면 모두 `false` | RD2, 공백-s |
| `hintCell`, `shareText`, `streak` | `UiState` 의 값을 옮기기만 함 | RD2 |
| `key` (T27) | 열쇠 방울의 강조. `ui.clear` 에서 FR-12 (2)(3)으로 1칸을 고름. `drop` = 순번, `cell` = 강조할 칸, `cell` 이 `null` = 배지 반전. 화면이 `클리어연출`이면 `null` | RD2 에 단언 추가 |
| `blame` (T65) | `tutorial.blame` 을 옮김. `render` 가 그 칸에 노란 점선 테두리를 그림 | RD2 에 단언 추가 |
| 판 안내줄 (T55) | `ui.guide` 를 `textKeys` 로 옮김. 토스트와 칸이 따로라 서로 지우지 않음 | RD2 에 단언 추가 |
| k 표시 | `fb.firstWrong` 이 숫자면 k 문구. 안전 문구 (`mismatch.split.safe`, `fail.sub.safe`) = **n = K 이고 불일치이며** 값이 `null` 일 때만<br>n < K 에서 포기 = `fail.giveup.head` 만. k 문구와 안전 문구 0 (T43) | 공백-m |
| `layout`, `hitTest` | 칸 ≥ 44 px. 어느 것도 아니면 `null` | RD1, V-a, V-b |
| `render` | 명령 배열만 돌려줌. 글자에 값이 들어가면 `params` (T42). 글자는 문구 키, 색은 토큰 문서 9장의 CSS 변수 이름 (실제 색은 실행기가 읽음). 없는 이름 = 시험 실패 | RD2 |
| `seqClear` | 마지막 시각 ≤ 2,000 ms, 잠정 1,900 ms. 움직임 줄이기 = 프레임 0개 | RD3, 공백-v |
| `draw` | 같은 `ViewModel` 을 두 번 받아도 화면 같음. `layers` 순서대로 쌓고 목록에 없는 층은 닫음 | 공백-w |
| 판이 없거나 첫 `draw` 전 (T47) | `layout` = 칸 0, 넓이 0, 칩과 버튼 0개. `render` = 명령 0개. `hit`, `hitTest` = `null`. `playClear`, `playChain` = 프레임 0개로 바로 resolve | RD2 의 빈 화면 단언에 배치와 명령 0개를 포함, 공백-w 에 단언 추가 (C-05b) |
| `draw` 가 예외를 냄 (T66) | `runtimeError` 1회 → L18. 부팅과 로딩 중이면 L01 실패 (T48). 그 상태에서 또 예외면 무시하고 다시 그리지 않음 | ST1 전이 27 의 단언 (13a) |
| `playClear` | 끝나면 resolve 1회. `cancelFx` 를 부르면 바로 끝 상태를 그리고 resolve. reject 0 | CM7, 공백-v |
| `LayerView` | 버튼마다 `data-ui="<UiId>"`, 값이 필요하면 `data-arg`. 층 파일은 명령을 직접 보내지 않음 | 공백-w, 공백-l |
| 공유 복사 (T16) | 공유 버튼, 복사 버튼, `C` 키 → 상태 기계 (13a) → `copyText(text)` 1회 → `onCopied(ok)` 1회 → 사건 `copied`. 층 파일이 직접 복사하는 곳 0 | 공백-z (13a, C-05b) |
| 복사의 끝 (T16) | 브라우저가 **1,200 ms** 동안 답하지 않으면 `copyText` 안에서 `false` 로 끝냄. 늦게 온 답은 버려 `onCopied` 는 늘 1회. 실패 = `layers/share.ts` 의 읽기 전용 글상자에 같은 글 | 공백-z (C-05b, 13b2) |
| `Frame.tone` | 실행기는 무시. 소리를 내는 곳 = `AudioPort` 1곳 (6부서 답 5.3 의 2번) | 공백-x 에 단언 추가 (C-05b) |

복사 무응답을 재는 방법

- 값 1,200 ms 의 출처 = [5부서 병합](../50_uiux/adopted/01_grafts.md) 308행의 W7. 5부서도 [제안]으로 적은 값
- 시계: `createCanvasRender` 는 `ClockPort` 를 받지 않음 → 형을 바꾸지 않고 `root.ownerDocument.defaultView` 의 `setTimeout` 을 사용 [제안]. `ClockPort` 를 쓰지 않는 예외는 이 대기 1곳
- 시험 (C-05b): 가짜 창에 `setTimeout` 과 끝나지 않는 `writeText` 를 넣음 → 1,199 ms 까지 결과 0회, 1,200 ms 에 `false` 1회, 그 뒤 `writeText` 가 성공해도 추가 0회. 실제로 1.2초를 기다리지 않음

빈 화면 값 (T46): `selectVM(null, null, ui, null)` 과 `selectChainVM(null, null, ui)`

| 칸 | 값 |
|---|---|
| `n`, `cells`, `target`, `drops`, `chips` | 0, 빈 배열 4개 |
| `marks`, `divergeAt`, `firstWrong`, `rewindSel`, `rewindsLeft`, `stars`, `phase`, `hintCell`, `cursor`, `key` | `null` |
| `blame` | 빈 배열 |
| `chain` | 칸 없음. 연쇄 층의 제목, 범례, 버튼도 표시 0 |
| `screen`, `layers`, `settings`, `hintsLeft`, `menu`, `streak`, `shareText` | `UiState` 의 값 그대로 |
| `buttons`, `textKeys` | 열린 층의 것만. 열 수 있는 층 = 4.12 의 "판 없음" 칸 |

- 단언 (C-05a): `loading` = `fail` 인 상태로 부름 → 예외 0, `cells` 0개, `textKeys` 에 `err.load.fail` 1개, 버튼 `tryAgain` 1개
- 한쪽만 `null` = 부르는 쪽의 잘못. 빈 화면 값을 돌려줌

`showDrops` 에 넣는 방울 (T64, 13a 가 채움)

| 화면 | 값 |
|---|---|
| 정답 재생 i/K | `answerOf` 의 앞 i 개 |
| 내 방울 다시 보기 i/K | 완성한 `st.drops` 의 앞 i 개 |
| 직전 시도 보기 | `st.last.drops`. `last` 가 `null` 이면 버튼 `viewPrevTry` 를 넣지 않음 |
| 입문의 벗기기 | 정답 방울에서 `peeled` 에 든 색을 뺀 것 (T14) |
| 그 밖 | `null` |

- `showDrops` 가 있으면 `marks` = `null` (T64)

입문 벗기기 `peel` (T14, T65, 13b3)

1) 인자 `drops` = 정답 방울 전부, 놓은 순서. 남은 방울 = `peeled` 에 없는 색. `n` = 판 크기
2) 누른 칸에 보이는 색의 방울을 고름. 빈칸이면 `ok: false`, `blocked: null`
3) 그보다 나중에 놓였고 십자가 겹치는 남은 방울이 없으면 벗김: `peeled` 끝에 색 추가, `blame` 비움
4) 있으면 거부: `blocked` = 누른 색, `blame` = 두 십자가 겹치는 칸 번호, `peeled` 변화 0. 안내 글 `intro.peel.blocked` 는 `guide` 에 넣음

- 예: 입문 3판째의 방울 = G (2,2), O (1,3), B (1,1), Y (4,2). B 와 Y 는 겹치지 않아 **어느 쪽이든 먼저** 벗길 수 있음
- 개수로 세면 틀림: B 를 먼저 벗긴 화면에서 Y 가 사라짐. 그래서 `peeled` 는 수가 아니라 색의 순서
- 입문을 다시 할 때 (`again` = `true`): 건너뛰기 자리에 `exitIntro` "판으로 돌아가기". 확인 띠 0, 저장한 `cur` 의 판으로 감 (T04)

입문 진행표 (FR-10). 진행과 저장 = 13a, 띠의 모양 = 13b1. 확정 = 5부서 답 Q11 (UX-OQ-01 4.1), D23-5

| 때 | 화면과 층 | 문구 키 | 대기 ms | 저장 `tutorial` | 다음 | 담당 |
|---|---|---|---|---|---|---|
| 벗기기 끝 (남은 방울 0) | 판표시, L03. `showDrops` 로 떨어진 순서대로 다시 번짐 | `intro.peel.done`, 칠하기에서 `intro.paint.title` 과 `intro.paint.body` | 첫 방울 300, 간격 420, 끝 500 | 변화 0 | 같은 판의 `paint` | 13a, 모양 13b1, 벗기기 13b3 |
| 1판, 2판 완성 | 결과시트, L03 만. L13 과 별 0 | `proto.intro.solved` (`guide`) | 1,200. 띠를 누르면 (`next`) 바로 | 1, 2 | 입문 2판, 3판의 `peel` | 13a, 모양 13b1 |
| 3판 완성 | 위와 같음 | `intro.done.last` (`guide`) | 1,200. 누르면 바로 | 3 | 오늘의 판 + L04 1회 | 13a, 모양 13b1 |
| 건너뛰기 확정 (L03b) | 바로 이동 | `intro.skip.confirm`, `intro.skip.no`, `intro.skip.yes` | 0 | 3 | 오늘의 판 + L04 1회 | 13a, 모양 13b1 |
| 다시 하는 입문: 1판, 2판 완성 | 1판, 2판 완성과 같음 | 같음 | 같음 | 변화 0 | 다음 입문 판 | 13a |
| 다시 하는 입문: 3판 완성, `exitIntro` | L04 0회 | `intro.exit.btn`. 완성 글 0: `intro.done.last` 의 "이제 오늘의 판"이 사실과 다름 | 완성 1,200, 나가기 0 | 변화 0 | 저장한 `cur` 의 판, 없으면 오늘의 판 | 13a, 버튼 13b1 |

- 저장하는 때 = 완성한 순간, 대기 전. 대기 중에 새로고침해도 푼 판을 다시 풀지 않음
- 대기와 누름이 겹쳐도 이동 1회: 누르면 타이머를 취소
- 1,200 ms 는 연출이 끝난 `fxDone` 부터 셈
- 입문 중 실패, 차감, 별, 광고 0. 입문에서는 `nextId` 를 읽지 않음 (4.8)
- 원문: [사용자 흐름](../50_uiux/lead-1/user-flows.md) 3.2 (자동 진행 1.2초 [제안], 누르면 즉시), [화면 명세](../50_uiux/lead-1/screen-spec.md) 85, 86행, [문구](../50_uiux/lead-1/ux-copy.md) 50, 85행, [PRD](../70_prd_adr/PRD.md) FR-10. 다시 번지는 시각 = 벗기기 자극물 `peel-and-paint-e00.html` 의 `peelClear` [확인: 코드 열람]
- 원문끼리 다른 곳 (Q11, 닫힘): 화면 명세 200행과 211행의 "다음 입문 판" 버튼은 5부서가 **폐기**. 자동 진행 1,200 ms 와 누르면 즉시, 새 키 0. 화면 명세 원문의 삭제 = 5부서 (BR-21)
- `intro.done.last` 에는 "누르면 바로" 안내가 없음: 5부서가 글을 바꾸지 않기로 함 (1,200 ms 뒤 자동 이동이라 막힘 0)
- 단언 (공백-a, 13a)
  1) 1,199 ms 까지 이동 0, 1,200 ms 에 1회, 누르면 바로 1회
  2) 3판 완성과 건너뛰기 뒤 = 오늘의 판과 L04 1회, `nextId` 가 다른 판이어도 같음
  3) 다시 하는 입문은 `tutorial` 과 기록 변화 0
- 단언 (공백-a, 13b1): 1판과 3판의 완성 띠 글이 각각 위 키, 별과 `next` 밖의 버튼 0

- 접기 버튼 `foldSheet` 는 접기와 다시 열기 겸용. 접힘 = 화면은 결과시트나 실패시트인데 `layers` 에 시트가 없음 (T04)

공유 격자 (T35, 13b3)

| `end` | 뜻 | 격자 |
|---|---|---|
| `solved` | 완성 | ◆ K개 |
| `wrong` | 방울 K개를 놓았고 불일치 | ◆ (fw − 1)개, 나머지 ◇. 합 K개 |
| `partial` | 방울을 다 놓기 전에 포기 | ◇ K개, ◆ 0개 |

- `params` 사용 예: 놓은 칩의 순번 = `{ op: 'text', x: 40, y: 300, text: 'board.chip.used', params: { k: 2 } }` → 실행기가 `i18n.t(text, params)` 로 "2번째"를 그림
- 공백-m 에 더하는 단언 (13b2): K = 6, 방울 2개에서 포기 → L12 글자 = `fail.giveup.head` 1개, `fail.sub` 와 `fail.sub.safe` 0개
- k 없는 문구로 바꾸는 자리 = 13a 1곳. `fwCheck` 의 `checked` 가 1 이상, `falseCount` 가 0, `packs` 가 실린 팩과 같을 때만 k 를 넘김. 그 밖에는 `fb.firstWrong` 을 `null` 로 바꿔 `selectVM` 에 넘김 (T34)
- 공유 줄은 이 전환의 대상이 아님 (Q7 확정). `shareText` 는 `null` 로 바꾸기 전의 fw 를 씀
- 상태 기계가 `playClear` 의 resolve 를 받아 `fxDone` 1회를 냄. 초 값을 상태 기계에 적지 않음 (T05)
- 정답 재생과 다시 보기는 `replaySteps` 의 시각마다 `clock.after` 로 `draw` 를 다시 부름

### 4.5 입력과 브라우저 사건 (I09, I10)

| 상황 | 약속 | 시험 |
|---|---|---|
| 누름 → 같은 칸에서 뗌 | `press` 1개, `release` 1개. 놓기는 상태 기계가 1회 결정 | IN1 |
| 칸 밖에서 뗌, 취소 | `cancel` 1개, 놓기 0 | IN2 |
| `data-ui` 가 있는 버튼 | `{ t: 'ui', id, arg }` 1개. 같은 탭으로 `press` 를 또 내지 않음 | 공백-l |
| 키 1번 | `KeyName` 명령 1개. 목록 밖 키 = 명령 0. 누르고 있을 때의 반복은 무시 [제안]. `Tab` 제외 | IN3 (잠정 DX-38) |
| `setSingleKeys(false)` | 글자, 숫자, `?` 키 명령 0. 화살표, `Enter`, `Space`, `Escape` 는 유지 | 병합 #7 |
| `setEnabled(false)` | 명령 0. 다시 켤 때 막힌 동안의 입력을 되살리지 않음. 쓰는 곳 = 덧칠의 광고뿐 (T56) | IN4 |
| `arg` 를 쓰는 버튼 (T19) | `pickBoard`, `campaign`, `lang` 3개 | 공백-l |
| 두 번째 손가락 | 무시 | IN5 |
| 막는 층이 열림 | 상태 기계가 `pushBack()` 1회. `false` = 포털 기본 동작에 맡기고 판 저장 | 공백-aa |
| 브라우저 뒤로 가기 | `back` 1개. 층별 동작 = [PRD](../70_prd_adr/PRD.md) 6.8 | 공백-aa |
| 연결이 바뀜 | `online` 1개. 끊김 = 안내 세션당 1회, 광고 요청 0, 판 계속 | 공백-ab |

### 4.6 소리 (I11)

| 상황 | 약속 | 시험 |
|---|---|---|
| 첫 입력 전 | `tones` 를 불러도 소리 0, 예외 0 | AU1 |
| `unlock` | 여러 번 불러도 한 번과 같음 | AU1 |
| `tones` | 방울 순서대로, 열쇠 음 이득 0.2, 나머지 0.1. 별 음 0 (잠정 DX-31) | AU2, 공백-y |
| `play` | 받은 음마다 높이, 길이, 모양, 크기, 시작 시각을 그대로 냄. 첫 입력 전 = 소리 0 (T32) | 공백-x |
| 음소거를 보는 때 (T32, 6부서 0.2판 2.3) | `play` 나 `tones` 를 **부른 순간에 1번**. 끔이면 받은 음 전부를 버리고, 나중에 켜도 안 남. 켬이면 전부 예약하고, 나중에 `setMuted(true)` 를 불러도 남. `setMuted` 는 예약한 음과 울리는 음을 끊지 않음 | AU3 단언 1 (C-07): 켠 채 `play` → 시작 전에 끔 → 남은 음이 남<br>AU3 단언 2 (C-07): 끈 채 `play` → 시작 전에 켬 → 소리 0 |
| 소리를 끊는 때 (T32) | `stopAll` = 예약한 음과 울리는 음을 모두 끊음. 연쇄의 소리 버튼 = `setMuted` 만, 광고와 화면 숨김 = 둘 다 | AU3 |
| 음소거 | 설정, 광고 시작, 화면 숨김. 광고 뒤에는 **설정 값으로** 복구 | AU3 |
| 묶음을 나누는 곳 (T32, 6부서 0.2판 2.3) | **묶음마다 `play` 1회** (형 변경 0, 판정 시각 칸은 쓰지 않음). 떨어짐 = 탭, 알 터짐 = 그 단계, 실패 2음 = resolve, 성공 5음 = 성공 연출 시작 (4.11) | 공백-x (13c1) |
| 소리 기능 없는 브라우저 | 소리 없이 진행, 예외 0 | AU4 |
| `available()` (T67) | 소리 장치를 만들 수 없을 때만 `false`. 첫 입력 전의 대기는 `true`. 13a 가 소리를 켤 때 1회 읽고, `false` 면 토스트 `err.audio.off` 세션당 1회. 연쇄 세션에서는 표시 0 | AU4 에 단언 추가 |

- 6부서 0.1판의 "음마다 시작 시각에 판정"은 0.2판에서 정정됨. 자극물 `tone()` 은 첫 줄에서 `soundOn` 을 1번 보고 지연은 그 뒤 Web Audio 예약으로 적용 [확인: 6부서 105 ~ 111행, 21팀 105 ~ 116행 코드 열람. 브라우저 실행 0건]
- 아직 부르지 않은 묶음 (다음 단계, resolve, 성공)은 '이 판 처음부터', 화면 숨김, `dispose` 때 취소
- 덧칠의 설정 끔, 광고, 화면 숨김은 `setMuted(true)` 와 `stopAll` 을 함께 부름 (AU3 원문) → 예약한 음이 남지 않음

### 4.7 저장 (I12, I15)

- 키: `overpaint-plus` (잠정 DX-19), 손상 원문 `overpaint-plus-broken`, 연쇄 `chain-bloom-arm-v1` (잠정 DX-34)

| 상황 | 결과 | 시험 |
|---|---|---|
| 저장 없음 | `data: null`, `note: 'empty'` → 첫 방문 | ST4, 공백-a |
| 정상 | `data`, `note: 'ok'`. 쓴 값과 읽은 값이 같음 | SV1 |
| 프로토타입 저장 (v1) | 설정만 옮기고 기록은 버림. 원문 키는 지우지 않음 | SV2 |
| 글자가 깨짐, 칸 빠짐 | 원문을 손상 키에 최신 1개 보관, `note: 'broken'` | SV3 |
| 더 새로운 버전 (v3 이상) | 보관, `note: 'future'`, 그 세션의 `write` 는 저장소를 안 건드리고 `{ ok: false, reason: 'future' }` | SV2 에 단언 추가 [제안] |
| 팩 해시가 다름 | `games` 만 버림, `note: 'packChanged'` | SV2 에 단언 추가 [제안] |
| 용량 초과 | 손상 키 삭제 → 오래된 `games` 삭제 → 400일 지난 `results` 삭제 → 메모리 진행. 단계마다 다시 시도 1회. 끝까지 안 되면 `reason: 'full'` | SV4 |
| 저장소를 못 씀 | `available()` = `false`, `reason: 'off'`, 메모리로 1판 완성, L17 안내 1회, 예외 0 | SV5, M12 |
| 기록 지우기 성공 | `reset()` = `{ ok: true }`. 덧칠 키와 손상 키 삭제, 연쇄 키는 유지 (T51). 메모리의 기록도 비우고 토스트 `settings.reset.done` | 공백-n |
| 기록 지우기 실패 (T51) | 삭제 예외를 밖으로 던지지 않고 `{ ok: false }`. 메모리의 기록은 그대로. 13a 가 L18 에 `err.reset.fail` 1회, 버튼 `close` | 공백-n (C-08a, 13a 몫) |
| 연쇄 저장 읽기 (T62) | `readChain` 도 `note` 를 돌려줌. 없음 = `empty`, 깨짐 = `broken`, 팩이 다름 = `packChanged`. `data` 가 `null` 이면 첫 판부터 | 병합 #3 에 단언 추가 |
| 연쇄의 이어하기 (T17) | `cur` = 다시 열 판의 이름. `null` 이거나 1, 4, 6판의 이름이 아니면 1판. 읽은 상태의 국면마다 다른 화면 = 아래 표 (T17, 6부서 0.2판 2.5) | 병합 #3 에 단언 추가 (C-08a, 13c1) |

연쇄의 이어하기: `games[cur]` 의 국면 (T17 정정, 6부서 0.2판 2.5). 0.1판의 "시도가 남은 실패" 1가지를 3가지로 대체

| 읽은 상태 | 화면 | 하지 않는 것 |
|---|---|---|
| 성공: 알을 모두 터뜨림 | L20 성공 카드를 바로 엶. 별과 사용 시도 = 저장한 값. `chainNext` = 다음 판 (6판이면 "처음 판으로") | 성공 연출, 소리, 자동 이동, `autoRestart` |
| 실패, 시도 0 | L20 실패 카드를 바로 엶. 다시 하기 = `retry`, 시도 3 | 900 ms 대기, 소리, `autoRestart` |
| 실패, 시도가 남음 | `autoRestart` 1회 → 빈 판. 남은 시도와 사용 시도 유지 | 1,100 ms 대기, 소리, 노란 테두리 |
| 탭 전, 또는 저장 없음 | 저장한 상태 그대로, 없으면 시도 3 | - |

- 예: 4판에서 2번째 시도로 성공하고 카드 전에 새로고침 → 4판의 성공 카드, 사용 시도 2, 별 2. `autoRestart` 를 부르면 성공이 사라져 틀림
- 자극물은 저장이 없어 새로고침하면 1판부터. 이어하기는 FR-27 의 제품 동작이라 나란히 보는 비교 (13d 관찰 5번)에는 새로고침을 넣지 않음
- 단언 (병합 #3, 13c1): 성공 저장 → 성공 카드, 연출과 소리 0회, `autoRestart` 0회. 시도 0 저장 → 실패 카드, `autoRestart` 0회. 시도가 남은 실패 = 기존 단언
- `chain.apply` 가 탭 때 최종 상태를 만들므로 재생 중 새로고침도 resolve 뒤 상태를 읽음 (6부서 0.2판 2.5)

`writeChain` 을 부르는 때 [21팀 결정, 6부서 0.2판 2.5 의 요청. **확인 대기**: 6부서 대조, 기한 2027-02-12 = 13c1 시험 시작 전 작업일 (5.2, BR-25 6번)]

| 때 | 쓰는 값 | 부르는 곳 |
|---|---|---|
| 판 탭 (`chain.apply` 직후, 재생 시작 전) | 탭 뒤의 최종 상태 (시도, 남은 알, 국면) | 13c1, 1회 |
| 카드 버튼 `retry`, `chainNext` | 새 판 또는 시도 3 의 빈 판, `cur` | 13c1, 1회 |
| '이 판 처음부터' (`retry`), 1,100 ms 자동 재시작 (`autoRestart`) | 시도 3 또는 남은 시도의 빈 판 | 13c1, 1회 |
| 화면 숨김 | 지금 상태 | 13c1, 1회 |
| 재생 프레임, 소리, 대기 타이머 | 쓰지 않음 | - |

- 이유: 재생 중 새로고침해도 탭 결과가 남아야 위 국면표가 맞음. 탭마다 1회라 덧칠의 "판 행동 1회마다 1번"과 같은 기준
- 단언 (병합 #3, 13c1): 탭 1회 → `writeChain` 1회, 재생 시작 전. 카드 버튼과 '처음부터' → 각 1회. 재생 프레임 동안 추가 0회

`SaveNote` 마다의 화면 (T63, 덧칠 세션). `tutorialKept` = 저장 원문에서 되살린 입문 완료 수 0 ~ 3, 못 읽으면 0

| `note` | `tutorialKept` | 화면 | `menu.record` |
|---|---|---|---|
| `ok` | 3 | 저장한 판. 하던 판이면 L02 `resume` | `ok`, 기록 0건이면 `empty` |
| `ok` | 0 ~ 2 | 이어서 할 입문 판 (`tutorial` + 1), L02 `intro` (`load.resume.intro`). 0 이고 벗기거나 놓은 것이 없으면 L02 없이 입문 1판 [제안] | 위와 같음 |
| `empty` | 0 | 입문 1판 (잠정 DX-36) | `empty` |
| `broken` | 3 | 오늘의 판과 L04, 그 위에 L18 `err.storage.corrupt` 1회, 버튼 `close` | `unreadable` |
| `broken` | 0 ~ 2 | 입문 1판, L18 은 위와 같음 | `unreadable` |
| `future` | 3 | 오늘의 판과 L04, L17 `storageOff` | `unreadable` |
| `future` | 0 ~ 2 | 입문 1판, L17 은 위와 같음 | `unreadable` |
| `packChanged` | 3 | 오늘의 판, L02 `reset` (`load.resume.reset`) | 남은 기록대로 |
| `packChanged` | 0 ~ 2 | 이어서 할 입문 판, L02 `intro` | 남은 기록대로 |
| `packChanged`, v1 저장을 옮긴 때 [제안] | **0** | 입문 1판, L02 `reset`. 옮긴 설정 적용 | `empty` |

- v1 이 0 인 이유: 프로토타입 저장에는 입문 완료 수가 없고 기록을 버림 (설계 7.3). 단언 (SV2, C-08a): v1 원문 → `note` = `packChanged`, `tutorialKept` = 0, 설정 유지, 기록 0건
- 입문 미완 (0 ~ 2)이면 오늘의 판보다 입문이 먼저 (5부서 답 Q11, UX-OQ-01 4.2). 복귀 순서 = 입문 미완 → 이어서 할 입문 판, 다음 진행 중 판 + L02, 다음 오늘 일일 판 미완, 다음 캠페인 `cur` 다음 미완 판
- 6부서 확인 1건 남음: 입문 중 메뉴에서 다른 판을 연 경우의 "진행 중 판" 처리 [미확인]. 형 변경 0, 막는 작업 0 (BR-25)
- 단언 (ST4, 13a): `ok` 와 `tutorial` = 1 → 입문 2판, 글 `load.resume.intro`

- 손상된 원문에서 되살리는 값은 입문 완료 수 1개뿐. 입문을 마친 사람을 입문으로 되돌리지 않기 위함
- 저장하는 팩 값 = 팩마다 `content_sha256` 의 앞 12자 (T09)
- 기록 (`results`)은 완성 때만 만듦 (T21)

- 연쇄 세션은 어떤 `note` 나 저장 실패에서도 안내 0. 메모리로 진행 (T62). 자극물에 없는 글을 넣지 않기 위함
- 연쇄 세션은 덧칠 설정을 읽지 않음. 설정 = 고정 기본값, 소리 켬 (T08)

오늘 날짜 (T41)

- "400일 지난 `results`"의 기준일 = `createSavePort` 가 받은 `today()`. 13d 와 C-21a 가 `() => clock.localDate()` 를 넣음
- 저장 모듈이 시계를 import 하거나 `Date` 를 읽는 곳 = 0 (X2). 부를 때마다 새로 읽으므로 자정을 넘겨도 맞음
- 시험 (SV4): `today` = `2027-12-31` → `at` 이 2026-11-25 (401일 전)인 기록 삭제, 2026-11-26 (400일 전) 유지

저장 실패를 화면에 전하는 길 (T38)

| `reason` | `notices` 에 넣는 값 | L17 문구 |
|---|---|---|
| `off`, `future` [제안] | `storageOff` | `err.storage.off` |
| `full` | `storageFull` | `err.storage.full` |
| 저장과 무관, 연결 끊김 | `offline` | `offline.banner` |

- 저장 2종은 `write` 를 부르는 13a 가, `offline` 은 13c1 이 채움. 연쇄의 `writeChain` 실패는 `notices` 에 넣지 않음 (T62)
- 종류마다 세션당 1회. 여러 개면 띠 1줄에 `storageFull`, `storageOff`, `offline` 순서의 첫째만 표시 [제안]
- L18 의 원인은 `errorKey` 로 따로 전함 → L17 과 L18 이 함께 떠도 서로 덮지 않음

스트릭을 보여 줄 때 (T33, FR-16 (3))

| 마지막 완성일 | `shownStreak` | 저장 값 |
|---|---|---|
| 오늘 또는 어제 | `cur` | 변경 0 |
| 그저께 이전 | 0 | 변경 0, `best` 유지 |
| 기록 없음 | 0 | 변경 0 |
| 오늘보다 뒤 (기기 날짜를 되돌림) [제안] | `cur` | 변경 0 |

- 부르는 곳 = 13c1 1곳. 시작, 날짜 바뀜, 완성 뒤에 `UiState.streak` 을 새로 채움. 시험 = 공백-c
- `recordResult`: 앞 기록이 있으면 그대로 돌려줌. 별은 첫 완성만 기록
- 쓰는 때: 판 행동 1회마다 1번, 화면 숨김, 광고 직전 (공백-c, ST5)
- 연쇄 세션은 `readChain`, `writeChain` 만 사용. 덧칠 키 접근 0 (병합 #3, 공백-x)
- 저장 칸에 이름, 식별자, 주소 0 (공백-ad). `at` 은 기기 날짜 `YYYY-MM-DD` 만

### 4.8 포털 (I14)

| 상황 | 약속 | 시험 |
|---|---|---|
| 시작 | `init` → `loadingStart` → `loadingFinished` 각 1회. `init` 실패나 3초 초과 = 그대로 진행 | M1 |
| `gameplayStart` | 판표시에서 첫 판 조작 (칸 놓기, 힌트) 때만. 칩 선택은 제외 (잠정 DX-37) | M2, M13 |
| 같은 신호 2회 | 가드가 두 번째를 무시 | M3 |
| 판 끝, 메뉴, 숨김 | `gameplayStop` 1회. 광고보다 먼저 | M4 |
| 광고 결과 3종 | `shown`, `skipped`, `error` 모두 다음 판 이동 1회. 벌칙 0 | M16 |
| 8초 동안 답 없음 [잠정] | 가드가 `error` 로 끝냄. 늦게 온 답은 무시 | M16 |
| 광고 중 | 입력 차단, 음소거. start, stop, happy 무시. 다시 부르면 `skipped` | M17 |
| 연결 끊김 | 상태 기계가 `interstitial` 을 부르지 않고 바로 이동 | 공백-ab |
| 포털 선택 | 승인 전 `included` = `['mock']` → 어느 주소에서도 `mock` (OI-128) | M18, 공백-u |
| 외부 링크 | `mock` 은 `false`. 주소 대신 문구 표시 | 공백-e |

광고 요청 수의 기대값 (잠정 OI-149, DX-21)

| 흐름 | 요청 수 |
|---|:---:|
| 입문 3판 안, 실패 화면, 재도전, 처음부터, 정답 보기, 연쇄 번짐 | 0 |
| 입문 뒤 첫 완성 → 성공 화면의 다음 판 | 1 |
| 이어서 둘째 판 완성 → 성공 화면의 다음 판 | 1 (누계 2) |
| 덧칠의 마지막 판 완성 (`nextId` = `null`) | 0 |
| 일일 첫 완성 → 다음 판 → 오늘 완료 (L19) → 캠페인 | 합계 1 |
| 오프라인에서 다음 판 | 0 |

다음 판이 없을 때 (T50)

- `UiState.nextId` = 다음에 열 판의 이름, 13a 가 채움. 지금 판은 제외
- 고르는 순서: 지금 번호 **뒤**의 안 푼 첫 캠페인 판 → 없으면 **앞쪽**의 안 푼 첫 캠페인 판 [제안] → 없으면 안 푼 오늘의 판 → 없으면 `null`
- 앞쪽도 찾는 이유: 메뉴에서 마지막 판을 먼저 풀면 안 푼 판이 남았는데 "모두 풀었어요"가 나옴. 단언 (ST1, 13a): 마지막 판만 푼 상태 → `nextId` = 캠페인 1판
- **입문 중에는 쓰지 않음**. 값은 `null` 로 두고 읽는 곳 0. 3판 끝과 건너뛰기 뒤 = 오늘의 판과 L04 1회 (4.4 의 입문 진행표). `nextId` 로 가면 캠페인 1판이 열려 FR-10 과 다름
- `null` 이면 L12 와 L13 에서 버튼 `next` 를 빼고 `menu` 를 넣음. 광고 요청 0
- 글 `next.all.done` 은 **L13 에만**. L12 는 방금 실패한 판이 남아 "모두 풀었어요"가 거짓이 됨

### 4.9 문구 (I16)

| 상황 | 약속 | 시험 |
|---|---|---|
| 언어 정하기 | 저장한 설정 → 포털 언어 → 브라우저 언어 → 한국어 | N1 |
| 키 | 한국어와 영어의 키 집합이 같음. 없는 키 = 키 글자 그대로, 예외 0 [제안] | N2 |
| 오류 문구 | 코드 16종마다 5부서 키 (잠정 DX-40). 국면에 따라 갈리는 코드가 있어 `phase` 를 받음 (T55) | N3 |
| 끼워 넣는 값 (T52) | 글자와 수는 그대로. `TextRef` 면 **그 문구를 같은 언어로 먼저 바꾼 뒤** 끼움. 안쪽 값도 같은 방법 | N4 |
| 영어의 단수: 세는 자리 1개 (T53) | 값이 1 이면 `키.one` 을 사용. ko 에도 같은 키를 두되 글은 같음. 세는 자리는 C-09 의 표에 적음 | N4 에 단언 추가 |
| 영어의 단수: 세는 자리 2개 (T53) | 1 인 자리의 글 `키.one.자리` 를 사용. 예: `a11y.live.clear.one.st` (별 1개), `a11y.live.clear.one.u` (되감기 1번). 둘 다 1 인 완성은 없음 | N4 에 단언 추가 |
| 빠진 값 | `{자리}` 글자를 그대로 두고 예외 0 [제안] | N4 |

문구인 값의 키 (T52). 색 코드 `R`, 근거 이름 `모양` 같은 내부 값을 화면 글에 바로 넣는 곳 = 0

- Q8 (닫힘, [5부서 답](../50_uiux/adopted/open-question-answers.md) 3장): 새 키 20개의 글 (색 이름 6, 기호 이름 6, 국면 5, 표시 3). 글의 정본 = 5부서 답의 표. C-09 가 `ko.ts`, `en.ts` 에 옮김
- 영어 단수 키 12개 (5부서 확인): 21팀 10개 (`board.hint.left`, `rewind.preview`, `rewind.done`, `mismatch.head`, `fail.sub`, `fail.sub.safe`, `clear.stars`, `a11y.live.mismatch`, `a11y.live.clear` 자리 2개, `revisit.streak.new`) + 5부서 추가 `board.size.one`. 공유 글 `share.line.*` 의 되감기 수 = `.one` (ko 는 `되감기 1` 그대로)
- 영어 색 이름은 **늘 소문자**. 대문자 키나 변환 함수 0. 영어 글 5개를 고쳐 `{color}`, `{sym}`, `{shape}` 로 시작하는 값 0 (`intro.peel.blocked`, `err.place.colorused`, `board.chip.selected`, `a11y.chip`, `a11y.chip.used`)
- 단언 (N2, C-09): Q2, Q8 의 새 키와 단수 키의 ko, en 키 차이 0. 단언 (N4, C-09): `board.size.one` 과 공유 되감기 단수 1건씩, `en.ts` 값 중 `{color}`, `{sym}`, `{shape}` 로 시작 0
- 원문 충돌 1건 (5부서 미해결): `board.chip.selected` 는 `{color}` 만 써서 문구 0.1 결정 8 (`{color} {sym}`)과 다름. 키 인자가 바뀌면 이 문서의 변경 절차 (7장)

| 자리 | 내부 값 → 키 | 쓰는 문구의 예 |
|---|---|---|
| `{color}` | `R` → `color.name.R` (빨강, red). 6개 = Q8 | `board.chip.selected`, `clear.key`, `err.place.colorused` |
| `{sym}`, `{shape}` | `R` → `sym.R` (마름모, diamond). 6개 = Q8 | `clear.key`, `a11y.cell` |
| `{rule}` | 모양, 빈칸, 점유, 순서 → `hint.rule.shape`, `.blank`, `.taken`, `.order` | `board.hint.shown` |
| `{phase}` | `progress` → `phase.progress` (푸는 중, Solving). 5개 = Q8 | 시험 N4 |
| `{split}` | `mismatch.split.A` 와 `{k}`, 안전 문구면 `mismatch.split.safe` | `a11y.live.mismatch` |
| `{mark}` | ×, ○, △ → `a11y.mark.x`, `.o`, `.d` (낭독 전용). 3개 = Q8 | `a11y.cell.mark` |
| `{goal}`, `{tip}` | 판의 `goal_key`, `tip_key` | `chain.ui.goal`, `chain.ui.tip` |
| 결과 이름 (`GradeLabel`) | `practice`, `answerViewed`, `retryDone` → `clear.label.practice`, `.answer`, `.retry`. `grade` = 이름 없이 별만 | L13 |
| `{stars}`, `{dots}` | ★☆, ●○ 글자. 번역 없음 | `clear.stars`, `chain.ui.tries` |

- 5부서의 `color.R` 은 "빨강 마름모"처럼 색과 기호를 합친 글. 문구 작성 규칙 7 이 `{color}` 에 쓰지 말라고 정해 새 키를 둠
- 근거 이름은 설계 2.5 가 `rule.` + 값으로 적었으나 문구 표에 그 키가 없음 → 5부서 키 사용
- N4 의 단언: `t('clear.key', { k: 2, color: { key: 'color.name.R' }, sym: { key: 'sym.R' } })` = "열쇠 방울: 2번째 빨강 마름모". en = "Key drop: #2 red diamond"
- 같은 방법으로 `goal`, `tip`, `rule`, `phase`, `split` 을 1건씩 대조. 결과에 키 글자와 `{` 가 남은 곳 0
- 공유 글의 낱말 ("되감기", "연속", "정답 봄")도 문구 표에서 읽음: `shareText` 가 `t` 를 받음. 키 `share.line.*` (T54, 글은 문구 6.2 와 6.3 을 옮김)

오류 코드와 문구 (T55, 잠정 DX-40, OI-140). 보이는 곳 = **`UiState.guide`** (판 안내줄)

- 판 조작 오류 = 안내줄, 저장과 소리와 연결 = 토스트 (5부서 문구 4장)
- `guide` 는 다음 판 조작, 되감기, 판 이동 때 `null`
- 칩 없이 누름 (`err.place.nochip`)과 칸 밖에서 뗌 (`err.place.cancel`)은 오류 코드가 아니라 13a 가 직접 넣음

| 코드 | 키 |
|---|---|
| `E_DROP_PHASE` | 불일치 = `err.place.allplaced`, 실패 = `err.place.ended`, 성공 = `err.place.solved` |
| `E_COLOR_ABSENT` | `err.place.nochip` [제안: 화면에서는 생기지 않음] |
| `E_OUT_OF_BOARD` | `err.place.cancel` [제안: 화면에서는 생기지 않음] |
| `E_COLOR_USED` | `err.place.colorused` 와 `{color}`, `{sym}` |
| `E_CELL_HAS_DROP` | `err.place.occupied` |
| `E_REWIND_PHASE` | 여분 없음 = `err.rewind.nospare`, 실패 = `err.place.ended`, 성공 = `err.place.solved` |
| `E_NOT_DROPPED` | `err.rewind.empty` |
| `E_ALREADY_ENDED` | 실패 = `err.place.ended`, 성공 = `err.place.solved` |
| `E_RETRY_NOT_FAILED`, `E_ANSWER_NOT_FAILED` | `err.retry.phase`, `err.answer.phase` |
| `E_HINT_PHASE`, `E_HINT_NO_STEP` | `err.hint.phase`, `err.hint.none` |
| `E_HINT_USED` | `err.hint.used.daily` (잠정 DX-16: 그날 1회) |
| `E_CHAIN_ON_BLOB` | `chain.ui.msg.egg`. 토스트가 아니라 안내 상자 (`chainMsg`) |
| `E_CHAIN_OUT_OF_BOARD`, `E_CHAIN_ENDED` | `chain.ui.msg.start`, `chain.ui.msg.out`. 화면 표시 0 [제안] |

- 연쇄 문구 12키와 공통 문구 (4.11)는 영어에서도 자극물의 한글 원문 그대로 (C-18a)

### 4.10 게임과 셸 (I17)

| 함수 | 약속 | 시험 |
|---|---|---|
| `boot` | 주소의 `?arm=chain` 만 읽음 → 포털 선택 → 부품 생성 → `createGame` → `start` | SH1, 병합 #1 |
| `boot` 의 실패 (T66) | Canvas 를 못 쓰거나 부품 생성이 예외를 냄 → reject. `src/main.ts` 가 받아 `#app` 에 `err.load.fail` 글과 **다시 시도** 버튼 (`load.retry.btn`)을 넣음. 누르면 페이지를 다시 읽음. 빈 화면 0 | SH1 에 단언 추가 |
| `start` | 2번째 호출은 무시 [제안] | SH1 |
| `dispatch` | 명령 1개 = 전이 0 또는 1회. 안에서 예외가 나면 `runtimeError` 로 바꿈. 층은 아래 표 (T48) | ST1 전이 27 |
| `onScreen` | `Screen` 이 바뀔 때만 1회. 층 변화는 `ui.layers` 로 봄 | ST1 |
| `dispose` | 타이머 0, 듣는 함수 0. 2번 불러도 예외 0 | SH1 |

실행 오류의 층 (T48)

| 때 | 층과 글 | 버튼 |
|---|---|---|
| 부팅과 로딩 중 | **L01 실패** (`loading` = `fail`), `err.load.fail` | `tryAgain` |
| 그 뒤, 덧칠 세션 | L18. 글 = 새 키 `err.runtime.fail` (Q2, 5부서 답 2장) | `tryAgain`, `menu` |
| 그 뒤, 연쇄 세션 | L18. 글은 위와 같음 (화면 언어를 따름) | `tryAgain` 만. 메뉴로 가는 길 0 |

- Q2 (닫힘): `errorKey` = `err.runtime.fail`. ko = "문제가 생겨 게임이 멈췄어요. 다시 시도를 누르세요", en = "Something went wrong and the game stopped. Tap Try again". `err.load.fail` 재사용 0. C-09 가 키를 만듦
- 단언 (ST1 전이 27): 13a = 로딩 뒤 `dispatch` 예외의 `errorKey` = `err.runtime.fail`. 13b2 = L18 실행 오류 상태의 글자 1개, 덧칠 버튼 2개, 연쇄 버튼 1개
- 연쇄 세션에서 이 키가 화면 언어를 따르는지의 자극물 대조 = 1팀, 8팀 확인 전 [미확인, 5부서 답 2.3]

설계 4.2 의 전이 1 ~ 27 과 다른 곳 (6부서 확인, DX 와 OI 의 값은 잠정)

| 전이 | 설계 | 확정한 처리 | 번호 |
|:---:|---|---|---|
| 2 | 메뉴 또는 판표시 | 첫 방문 = 입문 1판. `cur` 있음 = 그 판. 그 밖 = 오늘의 판. 메뉴로 시작 0 | DX-36 |
| 4 | L18 오류 카드 | L01 의 실패 상태, `err.load.fail`, `tryAgain` (4.3) | T48 |
| 7 | 1.22초 | `fxDone`. 탭과 움직임 줄이기는 설계 그대로 | DX-29, DX-30 |
| 16 | 정답보기 → 결과시트 | 정답보기 → 실패시트 | DX-39 |
| 18 | 일일, 캠페인, 대조 모드 | 일일, 캠페인만 | DX-35 |
| 27 | 오류 화면 L18 | 부팅과 로딩 중 = L01, 그 뒤 = L18 (위 표) | T48 |
| 추가 1 | 없음 | 실패시트 → 다음판, 광고 0 | DX-39 |
| 추가 2 | 없음 | 오늘 일일 판 첫 완성의 다음 판 → 저장 → 광고지점 (자격과 연결이 있으면 요청 1) → 결과시트로 돌아와 층 L19. L19 에서 나갈 때 광고지점 0 | OI-145, OI-149 |

### 4.11 연쇄 번짐의 재생과 소리 (I04, I11)

- 값의 원문 = E0-0 자극물 `docs/10_idea/fun-audit/samples/frozen/chain-bloom-e00.html` [확인: 코드 열람]. 이 파일은 수정 금지
- 형과 동작 = T30 ~ T32, T42, T44, T45, T56 ~ T62, Q3 ~ Q6 의 6부서 답과 0.2판 정정 (2.3 ~ 2.6). Q10 = D23-6 으로 닫힘 (바닥 글 뺌). 남은 질문 0

자료의 길

```mermaid
flowchart LR
  A[탭] --> B[chain.apply]
  B --> C[chainWaves]
  C --> D[playChain]
  C --> E[chainTones, play]
  D --> F([resolve 1회, fxDone])
  F --> G[성공, 재시작, 실패 카드]
```

그리는 순서 1개 (T45)

1) 탭 전: 마지막 `draw(vm)` 의 `vm` = **재생 기준 화면**. 알이 모두 있고 시도 수도 탭 전 값
2) 탭 (`press` 에서 실행, `release` 와 `cancel` 은 무시): `chain.apply` → `chainWaves`. 이때 판을 바꾸는 `draw` 0회
3) `playChain(fx)`: 실행기가 1번의 `vm` 으로 `seqChain(vm, vp, fx)` 를 불러 프레임을 만듦
4) 0 ms 프레임 = 기준 화면 + 누른 칸 점선. 60 ms 부터 단계마다 칠함, 터짐, 남은 알, 시도 수 (기준 − 1) 갱신
5) resolve → 새 상태로 `draw` 1회 → 성공, 실패 처리
6) 성공이면 5번의 `vm` 을 기준으로 `playChain(success)` → resolve → L20 을 넣은 `draw` 1회

재생 중 입력 (T45, T56, Q5). 입력을 끄지 않고 13c1 이 판의 탭만 버림

| 명령 | 파동, 1,100 ms, 900 ms, 성공 연출 중 | 카드 (L20)가 열린 뒤 |
|---|---|---|
| 판의 `press` | 버림. 소리, 안내, `apply` 0회 | 버림 |
| `chainRestart` (이 판 처음부터) | **받음** | 카드가 덮어 누를 수 없음 |
| `sound` | **받음** | 카드가 덮어 누를 수 없음 |
| 카드의 `chainRestart`, `chainNext` | 카드 없음 | 받음 |

1) `chainRestart` 를 받으면: 타이머 전부 취소 → 재생 번호 +1 → `cancelFx` → `stopAll` → 행동 `retry` → `chainLeft` 비움 → 시작 안내 → `draw` 1회
2) 재생 번호 = 재생을 시작하거나 취소할 때 1씩 느는 수. `playChain` 의 resolve 는 시작할 때의 번호와 같을 때만 처리하고 다르면 버림
3) 이름이 같은 것 2개를 구분: 사건 `{ t: 'chainRestart' }` (1,100 ms 자동 재시작) = 행동 `autoRestart`, 버튼 `{ t: 'ui', id: 'chainRestart' }` = 행동 `retry`
4) 재생 중 `draw` 는 DOM 층만 고치고 Canvas 는 건드리지 않음. 재생 중에 허용하는 `draw` = 소리 버튼과 `chainRestart` 뿐

- 단언 (공백-x, 13c1): 실패 resolve 뒤 1,100 ms 동안 빈 칸을 3번 탭 → 시도 소모 0, 파동 0, `playChain` 0회. 성공 카드 위에서 판 탭 → 같은 결과
- 단언 (공백-x, 13c1): 파동 중 `chainRestart` → 시도 3, 알 전부, 늦게 온 옛 resolve 로 바뀐 것 0
- 단언 (공백-x, 13c1): 파동 중, 900 ms 대기, 1,100 ms 대기, 성공 연출의 네 때에 각각 `chainRestart` → 2,000 ms 뒤까지 카드 0회, 추가 재시작 0회, 노란 테두리 0, 소리 0 (6부서 0.2판 2.4)

자극물과 다른 점 = **차이 목록 4가지** (Q5 정정, 6부서 0.2판 2.4)

- 모두 '이 판 처음부터' 를 대기나 재생 중에 누를 때만 생김. 자극물 버튼은 `startStage()` 만 부르고 `setTimeout` 과 예약한 음을 지우지 않아, 늦게 온 콜백이 새 판을 고침 [확인: 자극물 180 ~ 219행 코드 열람, 브라우저 실행 0건]. 제품은 모두 취소

| # | 누른 때 | 자극물의 새 판 위에 생기는 것 | 제품 |
|:---:|---|---|---|
| 1 | 파동 중 (탭 ~ 마지막 단계 + 380 ms) | **옛 파동과 소리**: 남은 단계가 새 판 알을 터뜨림, 터짐 음, "연쇄 ×수" (옛 수 이어 셈). 끝에 옛 `done()` 이 새 판을 판정 → 대개 실패 2음, 노란 테두리, 실패 안내, 1,100 ms 뒤 자동 재시작. 새 판 알을 모두 터뜨리면 성공 연출과 카드 | 0 |
| 2 | 시도 0 뒤 900 ms 대기 | **늦은 실패 카드**: 시도 3 인 판 위에 "다시 해 볼까요?". 결과 기록 `×` | 0 |
| 3 | 성공 연출 948 ms 중 | **늦은 성공 카드**: 남은 칸의 연한 금색과 튀어오름, 남은 성공 음, 948 ms 에 성공 카드. 금색은 다음 탭의 `draw` 까지 남음 | 0 |
| 4 | 실패 뒤 1,100 ms 대기 | **늦은 자동 재시작**: 판이 한 번 더 처음으로, 옛 남은 알 칸에 노란 테두리 1,400 ms. 실패 안내 글은 그대로 | 0 |

- 1번과 4번이 겹치면 1번의 옛 `done()` 이 4번의 재시작을 다시 부름 [6부서 확인: 코드]
- 차이 0 인 것: 1,400 ms 테두리 구간에 누름 (자극물은 칸을 새로 만들어 테두리가 사라지고, 제품은 `chainLeft` 를 비움), 소리 버튼 (자극물도 예약한 음을 끊지 않음, 4.6)
- 같은 목록을 쓰는 곳: 배정표 5.3 의 13d 관찰 5번, C-21a 의 완료 기준, BR-22. 이 4가지 밖의 차이는 결함
- 차이 기록 = 7팀과 메인 (배정표 BR-22). 2번의 결과 기록 `×` 는 공유 처리에만 영향 (연쇄 세션은 공유 0) → BR-22 에 함께 적을지 7팀 판단

연쇄 카드 (L20)에서 뒤로 가기 [제안]

- `pushBack` 을 부르지 않음 → 브라우저나 포털의 기본 동작. 자극물에 뒤로 가기 처리가 없고 카드에 접는 버튼도 없음
- [PRD](../70_prd_adr/PRD.md) 6.8 의 "시트 접기"와 다름 → 문서 정리 = 7팀 (배정표 BR-22 의 4번). 페이지를 떠나도 결과는 저장돼 있어 다시 오면 같은 카드 (4.7)
- 단언 (공백-aa, 13c1): L20 을 열 때 `pushBack` 0회, 사건 `back` 이 와도 카드와 판 상태 변화 0

노란 테두리 (T31, T45)

| 때 | 동작 |
|---|---|
| 실패 resolve | `chainLeft` = 남은 알 |
| 자동 재시작 뒤 1,400 ms | 그때 잡아 둔 칸만 `chainLeft` 에서 뺌 |
| 그 1,400 ms 안에 새로 탭 | `unmarkMs` = 탭부터 제거까지 남은 ms. `seqChain` 이 그 시각부터 테두리를 빼고 그림 |
| `unmarkMs` 가 `endMs` 보다 큼 | resolve 뒤 타이머가 `draw` 로 지움 |
| 시도 0 | 다시 하기까지 유지. 타이머 없음 |

- 1,400 ms 타이머는 그 사이 실패 resolve 로 다시 생긴 같은 칸의 테두리도 지움. 자극물 194행의 타이머가 칸의 `left` 를 그대로 지우는 것과 같음 (T31 덧붙임, 6부서 0.2판 2.2)
- 지울 테두리가 없으면 `chainWaves` 의 셋째 인자 = `null`

- 틀린 순서: 2번에서 새 상태를 먼저 `draw` 하면 알이 파동 전에 사라짐
- 공백-x 에 더하는 단언: (13c1) 탭부터 resolve 까지 판을 바꾸는 `draw` 0회, resolve 뒤 1회. (C-18a) 0 ms 프레임의 알 수 = 탭 전 알 수, 60 ms 프레임의 시도 수 = 탭 전 − 1
- Canvas (`renderChain`, `seqChain`)가 그리는 것 = 판, 알, "연쇄 ×수", 시도 수, 남은 알
- DOM (`layers/chain.ts`)이 그리는 것 = 제목, 판 점, 목표 줄, 안내 상자, 범례, 버튼, L20 카드. `vm.chain` 이 있으면 늘 표시하고 카드만 L20 일 때 표시

파동 시간표 (`chainWaves`)

| 항목 | 값 |
|---|---|
| i 번째 단계의 시각 | 60 + 260 × i ms (i 는 0 부터) |
| 마지막 단계 | 새로 터진 알이 없는 단계. 칠하기는 함 |
| `endMs` | 마지막 단계 + 380 ms. 알에 하나도 닿지 않으면 단계 1개, 440 ms |
| `paint` | 그 단계까지 칠한 36칸. 같은 칸은 나중 색이 덮음 |
| `hit`, `popped` | 그 단계에 새로 칠한 칸, 새로 터진 알 (원문 순서) |
| `combo` | 지금까지 터진 알의 수. 2 이상이고 그 단계에 터진 알이 있으면 "연쇄 ×수"를 720 ms 표시 |
| 칸 움직임, 알 터짐 | 300 ms, 320 ms (330 ms 에 알 삭제) |

- "연쇄 ×수" 사용 예 (T42): `{ op: 'text', x: 180, y: 180, text: 'chain.ui.combo', params: { n: 3 } }` → "연쇄 ×3"

반복과 짧은 움직임

| 대상 | 값 (자극물 CSS) | 만드는 곳 |
|---|---|---|
| 터지지 않은 알 | 1.8초 반복, ease-in-out. 0%, 100% = 원래 자리, 50% = 위로 2 px 이동과 1.03배 | C-18a 가 알의 원과 기호 명령에 `anim: 'bob'`, C-05b 의 `canvas2d.ts` 가 실행 (T44) |
| 칸 칠함 | 300 ms. 크기 0.55 → 70% 에 1.1 → 1 | C-18a `seqChain` |
| 칸 색 (T57) | 파동과 성공 모두 **150 ms** 동안 바뀜. 새 색을 `alpha` 0 → 1 로 겹쳐 그림. 속도 곡선 = CSS 기본값 ease. 판 재시작은 즉시 | C-18a `seqChain` |
| 알 터짐 | 320 ms. 50% 에 1.35배 → 크기 0, 투명 | C-18a `seqChain` |
| "연쇄 ×수" | 700 ms 떠오름, 720 ms 에 삭제 | C-18a `seqChain` |

- `bob` 의 시작 시각 = 알을 처음 그린 때. 재생 중에도 계속하고, 터진 알과 `dispose` 뒤에는 멈춤
- 화면이 숨으면 프레임 요청 0. 시험 (공백-x, C-05b): 0 ms 와 900 ms 의 세로 차이 = 2 px, 1,800 ms = 0 ms 와 같음

성공 시간표 (`chainSuccess`)

| 항목 | 값 |
|---|---|
| `order` | 36칸을 \|id ÷ 6 − 2.5\| + \|id % 6 − 2.5\| 가 작은 순서로. 나눈 값은 내림하지 않음 |
| `stepMs`, `endMs` | 18, 948. 끝나면 결과 카드 |
| 칸 움직임 (T57) | **칠한 칸을 포함한 36칸 전부**. `order` 의 j 번째 칸이 18 × j ms 에 시작해 300 ms 동안 크기 0.55 → 70% 에 1.1 → 1. 마지막 칸 = 630 ~ 930 ms |
| 안 칠한 칸의 색 (T58) | 자기 움직임이 시작할 때 `--chain-fill` (`#f7e7b0`)로 150 ms 동안 바뀜 |
| 카드가 떠 있는 동안 (T58) | 금색 유지: `chain.filled` = `true`. `renderChain` 이 빈 칸을 `--chain-fill` 로 그림. 다음 판이나 다시 하기의 `draw` 부터 `false` |

- `filled` 를 채우는 곳 = `selectChainVM`: 국면이 성공이고 `ui.layers` 에 L20 이 있을 때만 `true`. 파동 직후의 `draw` 에서는 `false` 라 금색이 먼저 나오지 않음
- 단언 (공백-x, C-18a): 성공 프레임에서 움직인 칸 = 36개이고 칠한 칸도 들어 있음. 칸마다 시작 시각의 차이 18 ms, 길이 300 ms
- 단언 (공백-x, C-18a): L20 이 열린 `ViewModel` 의 그리기 명령에서 안 칠한 칸의 색 = `--chain-fill`, 칠한 칸은 그대로

[PRD](../70_prd_adr/PRD.md) 6.7 의 8항목과 계약

| # | 항목 | 자료와 부르는 자리 | 작업 | 시험 |
|:---:|---|---|---|---|
| 1 | 입력 | `apply` 1회. 알 칸 = `E_CHAIN_ON_BLOB`, 시도 소모 0, 안내와 `'egg'` 소리 | C-18a, 13c1 | CH3, 공백-x |
| 2 | 번짐 모양 | `ChainStep.paint`, `hit` | C-18a | CH1, 공백-x |
| 3 | 파동 | `chainWaves` → `playChain` | C-18a, C-05b, 13c1 | 공백-x |
| 4 | 판 실패 | resolve 뒤 `'bad'` 소리 → `clock.after(1100)` → `chainRestart`. 남은 시도 유지 | 13c1 | CH6, 공백-x |
| 5 | 시도 0 | resolve 뒤 `'bad'` 소리 → `clock.after(900)` → 실패 카드. 다시 하기 = `retry`, 시도 3 | 13c1, C-18b | CH6, 공백-x |
| 6 | 성공 | `chainSuccess` → `playChain` → 카드 | C-18a, C-05b, 13c1 | 공백-x |
| 7 | 별 | `starsOf`, 화면의 `used` | C-18a, C-18b | CH2, 공백-x |
| 8 | 안내 | 도움말 = 문구 키, 판 점 = `dots`, 버튼 = `chainRestart`, 노란 테두리 = `marked` | C-18a, C-18b, 13c1 | 병합 #4b, 공백-x |

- `left` = 아직 안 터진 알 (남은 알 수의 근거). `marked` = 노란 테두리를 그릴 칸 = `UiState.chainLeft`
- `chainLeft`: 13c1 이 채우고 비움. 때 = 위 "노란 테두리" 표
- `lastTap`: 누른 칸의 점선 표시에 사용. 재시작 때 `null`
- `paint`: `lastTap` 으로 `chainWaves` 를 다시 계산한 마지막 단계의 값. 저장에 칠 값 0 (T30)
- 움직임 줄이기: 연쇄에는 적용하지 않음 (Q6). 움직임에 민감한 참가자에게 불리한 선택. NFR-07 에 적을지 = 7팀 (배정표 BR-22)
- `cancelFx` 를 부르면 끝 상태를 그리고 resolve 1회. 화면 숨김, `dispose`, 재생 중 '이 판 처음부터' 때 사용. 마지막 경우의 resolve 는 재생 번호가 달라 버림

범례 그림 (T59)

| 항목 | 값 (자극물 `shapeSvg`) |
|---|---|
| 크기 | 30 × 30 px, 좌표 25 × 25, 바탕 `--chain-blank` 사각형 1개 |
| 칸 | 5 × 5. 번지는 칸마다 4 × 4 사각형, 왼쪽 위 = ((dc + 2) × 5 + 0.5, (dr + 2) × 5 + 0.5) |
| 칸 색 | 그 알의 색: K = `--chain-k`, R, B, Y, G = `--chain-r`, `-b`, `-y`, `-g` |
| 가운데 | (10.5, 10.5)에 4 × 4 테두리, 선 `--chain-k` 1, 채움 없음 |
| 순서 | K, 그다음 판의 `blobs` 에 처음 나온 색 순서. 그 판에 없는 색은 넣지 않음 |
| 자료 | `chain.legend`: `color` 와 번지는 칸의 (dr, dc) 목록. C-18a 가 규칙의 모양 표에서 채움 |
| 그리는 곳 | C-18b 의 `layers/chain.ts` (SVG). 글자는 `chain.ui.legend.*` |

- 단언 (공백-x, C-18b): K 의 그림 = 사각형 5개와 테두리 1개. B 의 사각형은 모두 가운데 줄

판 번호 `{i}` 의 뜻 (T60)

- 확정 = **자극물의 판 번호**: 세션의 3판은 "1판", "4판", "6판". `BoardInfo.no` 에 1, 4, 6 을 넣음
- 이유: 문구를 자극물과 같게 두는 결정 (D17/#32). 세션 순서로 1, 2, 3 을 쓰면 글이 달라짐
- 판 점 (Q4) = **6개**, `BoardInfo.total` = 6. `no` 보다 앞 = `done`, `no` = `now`, 뒤 = `todo`. 예: 4판 = done 3, now 1, todo 2
- 판 순서 (Q4) = 1 → 4 → 6 → 1. 6판의 성공 카드 버튼 = `chain.ui.again` "처음 판으로"

결과 카드와 판의 겹침 (T61)

- 확정 (T61, Q3) = 자극물의 카드: 화면 전체 덮개 `--chain-cover` 위의 가운데 카드. 판을 덮음
- OI-032 의 기본값 (시트 위끝 ≥ 618 px, 판과 겹침 0)과 반대. 대조군의 예외 3종 (공유, 광고, 덧칠 진입)에 카드 위치가 없어 자극물을 따름 (D14-2/MR-11, D17/#32). OI-032 닫기 = 7팀과 8팀 (배정표 BR-22)

소리 (`chainTones`)

- 음계 SCALE = 523.25, 587.33, 659.25, 783.99, 880, 1046.5, 1174.66, 1318.5 Hz

| 쓰는 때 | 높이 Hz | 길이 ms | 모양 | 크기 | 시작 ms |
|---|---|---:|---|---:|---|
| 빈 칸 탭, 알 칸 (`'egg'`) | 260 | 100 | sine | 0.14 | 0 |
| j 번째 알 터짐 (0 부터) | SCALE[min(j, 7)] | 220 | triangle | 0.2 | 그 단계의 시각 |
| 위와 함께 | 위의 2배 | 80 | sine | 0.06 | 그 단계의 시각 |
| 실패 (`'bad'`) 첫째 음 | 196 | 180 | square | 0.07 | 0 |
| 실패 둘째 음 | 147 | 250 | square | 0.06 | 90 |
| 성공 4음 (k = 0 ~ 3) | SCALE[0, 2, 4, 7] | 450 | triangle | 0.15 | 80 × k |
| 성공 끝 음 | SCALE[7] | 900 | sine | 0.18 | 340 |

- 크기 변화 (C-07 의 `play`): 0.0001 → 12 ms 에 최대 → 길이 끝에 0.0001, 그 50 ms 뒤 멈춤

`play` 를 부르는 때 (T32 정정, 6부서 0.2판 2.3). 음소거는 부른 순간에 1번만 봄 (4.6). 형의 변경 0

| 소리 | 13c1 이 부르는 방법 | 음소거를 보는 때 |
|---|---|---|
| 빈 칸, 알 칸 | 탭한 때 `play` 1회 | 탭 |
| 알 터짐 | `chainTones(fx)` 를 `delayMs` 가 같은 것끼리 묶음 → 묶음마다 `clock.after(delayMs)` → `delayMs` 를 0 으로 바꿔 `play` 1회 | 그 단계 |
| 실패 2음 | resolve 때 `play(chainTones('bad'))` 1회 | 묶음의 시작 |
| 성공 5음 | 성공 연출 시작 때 `play` 1회 | 묶음의 시작 |

- 예: 성공 시작 100 ms 뒤에 소리를 끔 → 160, 240, 340 ms 의 음도 남 (자극물과 같음). 파동 2단계와 3단계 사이에 끔 → 3단계부터 0
- 아직 부르지 않은 묶음은 '이 판 처음부터', 화면 숨김, `dispose` 때 취소
- 단언 (공백-x, 13c1): 터지는 단계가 2개인 파동에서 `play` 가 각 단계의 시각에 1회씩, 받은 `delayMs` = 0
- 단언 (공백-x, 13c1): 두 단계 사이에 소리를 끔 → 둘째 단계부터 소리 0, 첫 단계의 예약 음은 남음

색

- C-18b 의 `40-chain.css` 가 `--chain-*` 로 정하고 `renderChain` 은 이름만 씀. 덧칠 토큰 사용 0

| 이름 | 값 | 이름 | 값 |
|---|---|---|---|
| `--chain-k` | `#1d1b18` | `--chain-paper` | `#f4efe4` |
| `--chain-r` | `#d6453a` | `--chain-blank` | `#e9e1cf` |
| `--chain-b` | `#2c6bd6` | `--chain-line` | `#cfc6b2` |
| `--chain-y` | `#e9b720` | `--chain-gold` | `#e0a419` |
| `--chain-g` | `#2a9a63` | `--chain-left` | `#ffd84a` |
| `--chain-fill` | `#f7e7b0` | `--chain-soft` | `#5e574b` |
| `--chain-warn` | `#b3261e` | `--chain-white` | `#ffffff` |
| `--chain-sym-y` | `#1b1e28` | `--chain-sym` | `#ffffff` |
| `--chain-cover` | `rgba(29,27,24,.55)` | `--chain-egg-shade` | `rgba(0,0,0,.18)` |

| 이름 | 쓰는 곳 |
|---|---|
| `--chain-soft` | 범례 글자 |
| `--chain-warn` | 실패 안내의 굵은 글자 |
| `--chain-white` | 안내 상자와 버튼의 바탕, 주 버튼 글자, "연쇄 ×수" 글자 |
| `--chain-sym-y`, `--chain-sym` | 알 기호: 노랑 알, 나머지 알 |
| `--chain-cover`, `--chain-egg-shade` | 카드 뒤 덮개, 알 안쪽 그림자 |

- 자극물의 `--ok` (`#1f6f43`)는 옮기지 않음. 이유: 정의만 있고 실행 중 쓰는 글자가 0 [확인: 코드 열람]

공통 문구 (C-18a 가 `src/core/i18n/chain/` 에 작성, ko = en)

- 판별 12키 (`chain.goal.Bnn`, `chain.tip.Bnn`)는 [PRD](../70_prd_adr/PRD.md) 6.7 그대로. 아래는 그 밖의 자극물 문구 전부
- 키 이름은 [제안]. 5부서의 `chain.*` 문구는 쓰지 않음. 화면에 놓는 곳 = DOM 은 C-18b, Canvas 는 C-18a

| 키 | 자극물 원문 | 쓰는 때 | 고르는 작업 |
|---|---|---|---|
| `chain.ui.title` | 연쇄 번짐 | 제목 | C-18a |
| `chain.ui.goal` | {i}판 · {goal} | 목표 줄. `i` = 자극물의 판 번호 (T60), `goal` = 판별 문구의 `TextRef` (T52) | C-18a |
| `chain.ui.tries` | 시도 {dots} | `dots` = 남은 수만큼 ●, 나머지 ○ | C-18a |
| `chain.ui.left` | 남은 알 {n} | 상태 | C-18a |
| `chain.ui.legend.K` | 누른 칸: 십자 | 범례, 늘 | C-18a |
| `chain.ui.legend.R` | 빨강: 십자 | 그 판에 빨강 알이 있음 | C-18a |
| `chain.ui.legend.B` | 파랑: 가로 2칸씩 | 파랑 알이 있음 | C-18a |
| `chain.ui.legend.Y` | 노랑: 세로 2칸씩 | 노랑 알이 있음 | C-18a |
| `chain.ui.legend.G` | 초록: 대각 1칸 | 초록 알이 있음 | C-18a |
| `chain.ui.msg.start` | 빈 칸을 [b]한 번[/b] 누르세요. 먹물이 십자로 번지고, 닿은 알이 터지며 연쇄됩니다. | 판 시작. 자동 재시작 때는 앞 안내 유지 | 13c1 |
| `chain.ui.msg.egg` | 알이 아닌 [b]빈 칸[/b]을 눌러 먹물을 떨어뜨리세요. | 알 칸을 누름 | 13c1 |
| `chain.ui.msg.left1` | [w]아깝다! 1개 남았어요.[/w] | 1개 남음 | 13c1 |
| `chain.ui.msg.leftN` | [w]{n}개 남음.[/w] | 2개 이상 남음 | 13c1 |
| `chain.ui.msg.out` | 시도를 다 썼습니다. | 시도 0 | 13c1 |
| `chain.ui.msg.near` | 노란 테두리 알까지 닿지 못했습니다. | 시도가 남음 | 13c1 |
| `chain.ui.tip` | 도움말: {tip} | 위 문구 뒤, 실패 카드 | 13c1, C-18a |
| `chain.ui.combo` | 연쇄 ×{n} | 파동 중 | C-18a |
| `chain.ui.restart` | 이 판 처음부터 | 버튼 | C-18a |
| `chain.ui.sound.on`, `chain.ui.sound.off` | 소리 켬, 소리 끔 | 버튼 | C-18a |
| `chain.ui.win` | {i}판 · 연쇄 완성! | 성공 카드 | C-18a |
| `chain.ui.stars` | {stars} | 성공 카드. ★ 와 ☆ 합 3개 | C-18a |
| `chain.ui.sub.first` | 한 번에 성공 | 사용 시도 1 | C-18a |
| `chain.ui.sub.nth` | {n}번째 시도에 성공 | 사용 시도 2, 3 | C-18a |
| `chain.ui.next` | 다음 판 | 성공 카드 | C-18a |
| `chain.ui.again` | 처음 판으로 | 마지막 판의 성공 카드 | C-18a |
| `chain.ui.fail` | 다시 해 볼까요? | 실패 카드 | C-18a |
| `chain.ui.retry` | 다시 하기 | 실패 카드 | C-18a |

- 안내 상자의 글 = `UiState.chainMsg` 의 문구를 순서대로 한 칸씩 띄워 이음. 예: 2개 남고 시도가 남음 = `leftN`, `near`, `tip`
- `[b]` = 굵게, `[w]` = 굵게와 `--chain-warn`. `layers/chain.ts` 가 나눠 글자 요소로 만들며 `innerHTML` 사용 0
- 옮기지 않는 문구: "결과 복사"와 공유 글 (공유 차단 예외), 바닥의 샘플 설명 (자극물 62행, "6판"이 세션 3판과 다름)
- Q10 (닫힘, D23-6): 바닥 설명 글은 **뺌**, 공통 문구는 원문 그대로. 더하는 키 0개. 단언 (공백-x, C-18b): 연쇄 화면의 바닥 설명 글 0
- 공백-x 의 C-18a 몫: 12키 밖의 위 문구 = 원문, ko = en. PRD 6.7 이 12키만 적은 차이 = 7팀 질문 (배정표 BR-17)

### 4.12 층 21종의 표시 값

- 읽는 법: 층 파일은 `ViewModel` 만 읽음. 글자는 `textKeys` 의 slot `층.이름`, 표의 "형의 칸"은 그 글자에 넣을 값의 출처
- `UiState` 의 칸을 채우는 작업 = 표의 오른쪽. `selectVM` (C-05a)이 모두 `textKeys` 와 `ViewModel` 로 옮김. 연쇄는 `selectChainVM` (C-18a)
- 판과 칩처럼 모든 층에서 같은 값은 생략. 문구 키의 원문 = [화면 명세](../50_uiux/lead-1/screen-spec.md), [문구](../50_uiux/lead-1/ux-copy.md)

| 층 | 표시 값 | 형의 칸 | 채우는 작업 |
|---|---|---|---|
| L01 | 로딩 중, 10초 초과, 실패 (팩 오류 포함, T48) | `UiState.loading` | 13a |
| L02 | 이어하기, 초기화됨, 입문 이어하기 | `UiState.resume` | 13a |
| L03 | 입문 번호 i, 벗긴 수, 놓은 수, 일치 칸 수 | `tutorial.board`, `tutorial.peeled.length`, `drops`, `cells` 와 `target` | 13a, 계산 13b3 |
| L03 | 거부한 방울의 테두리와 안내 (T65), 다시 하는 입문의 나가기 (T04) | `blame`, `guide`, `tutorial.again` | 13a, 계산 13b3 |
| L03b | 고정 문구 | 값 없음 | - |
| L04 | 고정 문구 | 값 없음 | - |
| L05 | 판 목록, 푼 기록, 별, 지금 판 | `menu.items`, `menu.current` | 13a |
| L05 | 기록 0건, 기록 읽기 실패 | `menu.record` = `empty`, `unreadable` | 13a (`SaveNote` 로 판정) |
| L05 | 오프라인 정보 줄 | `notices` 에 `offline` | 13c1 |
| L06 | 설정 6칸, 이번 접속만 적용 | `settings`, `notices` 에 저장 2종 | 13a, 계산 13b3 |
| L06 | 기록 지우기 확인 줄 | `UiState.confirm` = `reset` (T51) | 13a |
| L07 | 목표판 | `target`, `zoomTarget` | 13a |
| L08 | k번째부터 m개, 여분 a → b | `drops` 의 `order` 와 `fading`, `rewindsLeft` | 13a (`rewindSel`) |
| L09 | 칸, 근거 이름 (T52 의 키), 남은 횟수 | `UiState.hint`, `hintsLeft` | 13a |
| L10 | 포기 확인, 정답 보기 확인 | `UiState.confirm` = `giveUp`, `answer` | 13a |
| L11 | 다른 칸 n, × ○ △ 수, k, 여분 | `marks`, `firstWrong`, `rewindsLeft` | 13a (`feedback`) |
| L12 | 직전 시도의 방울, 다음 판 없음 = `menu` 버튼만 | `showDrops` (T64), `nextId` (T50) | 13a |
| L12 | 실패 또는 포기, n, k | `PlayState.gaveUp`, 방울 수, `marks`, `firstWrong` | 13a |
| L13 | 별, 되감기 수, 열쇠 방울. `clear` 가 `null` 이면 열쇠 줄을 넣지 않음 | `UiState.clear` | 13a (`clearMoment`) |
| L13 | 다음 판 또는 모두 풀었음 (`next.all.done`) | `nextId` (T50) | 13a |
| L13 | 열쇠 칸의 강조 (움직임 줄이기 포함) | `key` (T27) | 13a (`clear`) |
| L13 | 연습, 재도전, 정답 열람 표시 | `UiState.grade` | 13a (`grade`) |
| L13 | 연속 일수, 최고 기록 | `streak` | 13c1 |
| L14 | 재생 i/K, 정답 또는 다시 보기, 그 순간의 방울 | `UiState.replay`, `showDrops` (T64) | 13a, 시각 13b3 |
| L15 | 공유 글, 복사 성공 또는 실패 | `shareText`, `UiState.copied` | 13c1 (글), 13a (결과) |
| L16 | 다음 판 앞, 재도전 앞 | `UiState.adFrom` | 13a |
| L17 | 오프라인, 저장 불가, 가득 참 | `UiState.notices` | 13a (저장), 13c1 (연결) |
| L18 | 손상, 날짜 바뀜, 지우기 실패, 실행 오류 | `errorKey` | 13a, 날짜 13c1 |
| L19 | 오늘 완료, 남은 시간 | `nextDaily.done`, `nextDaily.minutesLeft` | 13c1 `daily.ts` |
| L19 | 캠페인 이어하기의 판 | `buttons` 의 `campaign` 과 `arg` | 13a |
| L20 | 성공 또는 실패, 별, 사용 시도, 도움말, 판 점 6개 | `chain.used`, `chain.left`, 판의 `tip_key`, `chain.dots` | 13c1, C-18a |

판이 있을 때와 없을 때 값을 만들 수 있는지 (T46)

- 판 없음 = 부팅, 로딩, 팩 오류, 실행 오류 뒤의 메뉴. `selectVM(null, null, ui, null)`
- "열지 않음" = 그 층은 판이 있을 때만 `layers` 에 들어감. 13a 가 지킴

| 층 | 판 있음 | 판 없음 |
|---|---|---|
| L01 | 가능: `loading` | 가능: `loading` |
| L02 | 가능: `resume` | 열지 않음 |
| L03 | 가능: `tutorial`, `showDrops` | 열지 않음 |
| L03b | 가능: 고정 문구 | 열지 않음 |
| L04 | 가능: 고정 문구 | 가능: 고정 문구 |
| L05 | 가능: `menu` | 가능: `menu`. `current` = `null` |
| L06 | 가능: `settings`, `confirm` | 가능: `settings`, `confirm` |
| L07 | 가능: `target` | 열지 않음 |
| L08 | 가능: `drops`, `rewindsLeft` | 열지 않음 |
| L09 | 가능: `hint` | 열지 않음 |
| L10 | 가능: `confirm` | 열지 않음 |
| L11 | 가능: `marks`, `firstWrong` | 열지 않음 |
| L12 | 가능: `marks`, `showDrops`, `nextId` | 열지 않음 |
| L13 | 가능: `clear`, `grade`, `streak`, `nextId` | 열지 않음 |
| L14 | 가능: `replay`, `showDrops` | 열지 않음 |
| L15 | 가능: `shareText`, `copied` | 열지 않음 |
| L16 | 가능: `adFrom`. 다음 판이 열릴 때까지 앞 판을 유지 | 열지 않음 |
| L17 | 가능: `notices` | 가능: `notices` |
| L18 | 가능: `errorKey` | 가능: `errorKey` |
| L19 | 가능: `nextDaily`, `streak` | 가능: `nextDaily`, `streak` |
| L20 | 가능: `chain`, `chainMsg` | 열지 않음 |

- 판 화면 S0 은 층이 아님. 판 없음 = 빈 화면 값 (4.4)이고 셸의 빈 격자가 보임

- 남은 시간: `clock.minutesToNextDate()` 를 L19 를 열 때와 열려 있는 동안 60초마다 읽음. {hh} = 60 으로 나눈 몫, {mm} = 나머지 (T39)
- 판 안내줄 = `UiState.guide` 1개, 13a 가 채우고 비움 (T55)
- 토스트 (되감기 완료, 다시 연결됨, 재도전 등) = `UiState.toast` 1개, 13a 가 채움. 다시 연결됨은 13c1
- 머리줄의 회차, 캠페인 i/N, 입문 i/3 = `UiState.info`, 13a 가 채움
- 확인 시험: 표의 값마다 시작 상태 1개를 넣고 글자를 대조. 여는 조건의 기존 시험 (공백-a, 공백-l, 공백-m, 공백-ab, SV5)에 단언을 더함

## 5. 형 질문과 6부서 답

- 답의 원문과 이유 = [6부서 답](../60_engineering/adopted/interface-answers.md). 값이 다르면 원문을 따름
- 받은 날 = 2026-12-09 (0.1판), 같은 날 0.2판 정정. 원문의 상태는 초안이며 5인 검수 전

| 구분 | T | Q | 합 | 번호 |
|---|---:|---:|---:|---|
| 확정: 그대로 | 49 | 6 | 55 | 아래 줄을 뺀 나머지. Q10 = D23-6 |
| 확정: 바꿈 | 18 | 2 | 20 | T04, T14, T16, T17, T27, T31, T32, T35, T45, T48, T50, T53, T55, T56, T57, T63, T65, T66, Q4, Q5 |
| 확정: 5부서 답 | 0 | 3 | 3 | Q2, Q8, Q11 |
| 확정: 6부서 정정 | 0 | 1 | 1 | Q12 (T32, T17, Q5 의 0.2판) |
| 열림 | 0 | 0 | 0 | - |

- 형 질문의 답이 없으면 시작하지 않는 규칙 (D22-3)은 그대로. 67건이 모두 차서 C-01c 를 막는 형 질문은 0건
- 검수 4회차에서 나온 답의 사실 오류 2건 (T32, Q5)과 빈 곳 1건 (T17)은 6부서 0.2판이 정정함 (D23-4). 6부서 답 문서의 집계 = 그대로 55, 바꿈 20, 열림 2 (Q2, Q8). 그 열림 2건은 5부서 답으로 닫힘
- 6부서 0.2판의 다른 답 대조 (2.6): T08, T30, T44, T45, T56 ~ T61, Q3, Q4, Q6 = 코드와 맞음. 5.2 의 6번 = 제품 값으로 정정, T31 = 덧붙임 [6부서 확인: 코드 열람만]

### 5.1 전체 목록 T01 ~ T67

| 번호 | 빈 곳이나 질문 | 확정한 처리 | 영향 작업 | 찾은 때 | 6부서 답 |
|---|---|---|---|---|---|
| T01 | 지금 형: `useHint(b, st)` (OI-145) | `useHint(b, st, hintsLeft)`, 행동과 `UiState` 에 `hintsLeft`<br>남은 횟수 = `hintDate === localDate() ? 0 : 1`, `src/game/` 만 계산 (DX-16) | C-02, 13a | OI-145 | 그대로 |
| T02 | 지금 형: 키 4종 (OI-145) | `KeyName` 21종<br>키 1번 = 명령 1개 (DX-38) | C-06, 13a | OI-145 | 그대로 |
| T03 | 지금 형: `divergeAt` 만 있음 (OI-145) | `firstWrong`, `Feedback`, `answerOf`<br>안내와 공유 줄은 `firstWrong` 만 사용 (DX-55)<br>거짓이 1건 이상이면 k 없는 문구로 바꿈. 값을 넘기는 자리 = T34 | C-02, C-04b, C-05a, 13a, 13b3 | OI-145 | 그대로 |
| T04 | 지금 형: `UiId` 11종 (OI-145) | 27종 추가, 모두 38종<br>버튼마다 이름 1개. 다시 하는 입문의 나가기 = `exitIntro` (4.4) | C-05a, 13b1, 13b2, 13c2 | OI-145 | **바꿈** |
| T05 | 지금 형: 전이 7 = 1.22초 (OI-145) | `fxDone`<br>길이의 정본 = `seqClear` (DX-29, DX-30) | C-05a, C-05b, 13a | OI-145 | 그대로 |
| T06 | 저장에 `hintDate` 없음. 문제 있음: 새로고침하면 그날 횟수를 잃음 | `SaveData.hintDate` | C-08a, 13a | 체크리스트 | 그대로 |
| T07 | 스트릭에 최고 기록 없음. 문제 있음: FR-16 이 최고 기록을 요구 | `{ cur, best, last }` (DX-33) | C-08a, C-08b, 13c1 | 체크리스트 | 그대로 |
| T08 | 설정 저장 4칸, 화면 10항목. 문제 있음: 기호 크게, 단축키의 자리 없음 | 저장 6칸 = `Settings`. 규칙, 입문 다시, 기록 지우기, 처리방침은 행동이라 저장 0 | C-06, C-08a, 13b2, 13b3 | 체크리스트 | 그대로 |
| T09 | 덧칠 팩 자리 1칸. 문제 있음: 팩은 3개이고 해시도 3개 | `PacksRaw`, `SaveData.pack` 3칸 | C-08a, 13a, 13d | 체크리스트 | 그대로 |
| T10 | 포트 계약이 L2, L3 형을 참조 → 의존 방향 위반 | 함께 쓰는 형 = `types.ts`, 포트 계약 = `ports.ts`. `PortalAdapter` 도 이동 | C-01c, C-10 | 21팀 | 그대로 |
| T11 | 열린 층을 알릴 칸 없음. 문제 있음: 22팀이 여는 층을 23팀이 알 수 없음 | `layers: LayerId[]`, 아래에서 위 순서. 겹치는 뜻의 `UiState.sheet` 는 삭제 | 13a, 13b1, 13b2, 13c1, 13c2, C-18b | 체크리스트 | 그대로 |
| T12 | 광고 결과 형 2개. 문제 있음: 4값과 3값이 섞임 | `AdResult` 3값으로 통일하고 `AdOutcome` 삭제, 시간 초과 = `error` (ADR-004) | C-10, 13a | 체크리스트 | 그대로 |
| T13 | 이어하기 띠 "처음부터" 의 엔진 행동 없음 | `{ t: 'restart' }`: 방울 0, s = S, u = 0, 시도 +1, 힌트와 정답 열람 기록과 `last` 유지 | C-02, 13a | 21팀 | 그대로 |
| T14 | 입문의 벗기기 상태 없음 | `TutorialState`. `peeled` = **벗긴 색의 순서**, `blame`, `again` 추가. 겹치지 않는 방울은 어느 쪽이든 먼저 벗김, 덮인 방울은 거부 (4.4) | C-05a, 13a, 13b1, 13b3 | 21팀 | **바꿈** |
| T15 | 뒤로 가기, 연결 사건 없음 | `EnvPort`, 사건 `back`, `online` | 13a, 13c1, 13c2 | 21팀 | 그대로 |
| T16 | 공유 글과 복사 결과의 길 없음 | `ViewModel.shareText`, `RenderPort.copyText`, `onCopied`, 사건 `copied`. 버튼과 `C` 키가 모두 상태 기계를 거침 (4.4) | C-05b, 13a, 13b2, 13b3 | 21팀 | **바꿈** |
| T17 | 연쇄의 별도 저장 형 없음 | `ChainSave` 와 `cur`, `readChain`, `writeChain` (DX-34, 4.7). 이어하기의 국면 3가지와 `writeChain` 시각 (4.7, 0.2판 정정) | C-08a, 13c1 | 21팀 | **바꿈** |
| T18 | 화살표 키로 고른 칸의 자리 없음 | `cursor: number \| null` | C-05a, 13a | 21팀 | 그대로 |
| T19 | 판 고르기 버튼이 어느 판인지 못 전함 | `ui` 명령과 버튼에 `arg?: string` | C-06, 13b2, 13a | 21팀 | 그대로 |
| T20 | 게임 중 언어를 바꿀 방법 없음 | `I18n.setLocale` | C-09, 13b3 | 21팀 | 그대로 |
| T21 | "오래된 판", "400일 지난 기록"을 고를 날짜 없음 | `games`, `results` 에 `at` (기기 날짜) | C-08a, C-08b | 21팀 | 그대로 |
| T22 | 저장을 읽은 결과가 값 또는 없음뿐 | `SaveNote` 5종, `reset()` | C-08a, 13a | 21팀 | 그대로 |
| T23 | 타이머가 시계 계약에 없음 | `ClockPort.after`. 1,100 ms, 3초, 8초와 재생에 사용 | C-01b, C-10, 13a | 21팀 | 그대로 |
| T24 | 연쇄 세션 여부를 게임에 전할 칸 없음 | `GameDeps.arm`. 셸이 주소에서 1번 읽음 (DX-35) | 13c1, 13d | 21팀 | 그대로 |
| T25 | 바로 돌려주는 `load` 에서 브라우저 해시 기능을 못 씀 | `src/core/pack/` 의 순수 sha256 | C-04b | 21팀 | 그대로 |
| T26 | `Screen` 에 오늘 완료 없음. 문제 없음: 화면 상태가 아니라 층으로 두면 13종 유지 가능 | L19 = 층 | 13a, 13c1 | 체크리스트 | 그대로 |
| T27 | 열쇠 칸이 여러 칸인 형 | `keyCells` 형은 유지, G2 표시는 0 또는 1칸 (DX-32). `ViewModel.key` 추가 (4.4) | C-05a | 21팀 | **바꿈** |
| T28 | `content_sha256` 이 무엇의 해시인지 원문에 없음 | 파일에 적힌 칸 순서 그대로 `JSON.stringify(boards)` 한 UTF-8 글자의 sha256 | C-01a (판 `T99`), C-04a, C-04b, C-18c | 21팀 | 그대로 |
| T29 | 놓은 방울의 색, 위치, 순번, 흐림을 화면에 전할 칸 없음. 되감기로 고른 색의 자리도 없음 | `DropView`, `ViewModel.drops`, `rewindSel` | C-05a, C-05b, 13a, 13b1 | 1회차 | 그대로 |
| T30 | 연쇄의 칠한 칸, 남은 알, 누른 칸, 단계별 결과의 자리 없음 | `ChainPaint`, `ChainStep`, `ChainState.lastTap`, `UiState.chainLeft`, `ViewModel.chain` 의 추가 칸 | C-18a, C-18b, 13c1 | 1회차 | 그대로 |
| T31 | 연쇄 재생을 부르고 끝을 아는 방법 없음 | `ChainFx` 와 `unmarkMs`, `playChain`, `seqChain`. `chainWaves` 에 셋째 인자. 끝 = resolve 1회 → `fxDone` (4.11). 1,400 ms 타이머는 다시 생긴 테두리도 지움 (0.2판 덧붙임) | C-05b, C-18a, 13c1 | 1회차 | **바꿈** |
| T32 | 소리 계약이 높이만 전함 | `ToneSpec`, `AudioPort.play`, `chainTones`. 음소거 = 부른 순간 1번, 묶음마다 `play` 1회 (4.6, 0.2판 정정) | C-07, C-18a, 13c1 | 1회차 | **바꿈** |
| T33 | 끊긴 스트릭을 0 으로 보여 줄 함수 없음 | `shownStreak`, `UiState.streak`. 저장 값 변경 0 | C-08b, 13a, 13c1 | 1회차 | 그대로 |
| T34 | 공백-m 의 결과를 실행 코드에 전할 자리 없음 | `fw-check.json`, `PacksRaw.fwCheck`. 값이 없거나 틀리면 k 없는 문구 | C-01a, C-04a, 13a, 13d | 1회차 | 그대로 |
| T35 | 팀 사이 함수의 인자와 반환 형 빠짐 | 2.4 의 형 전부, `Viewport`, `ViewFns`, `I18nTables`, `ResultRecord`, `PortalEnv`. `ShareInfo` 에 `k`, `end` 추가, `shareText` 의 `drops` 삭제 (4.4) | 2.4 의 전 작업 | 1회차 | **바꿈** |
| T36 | `hintCell` 과 `shareText` 의 출처가 `selectVM` 인자에 없음 | `UiState.hint`, `UiState.shareText` | C-05a, 13a, 13c1 | 1회차 | 그대로 |
| T37 | 메뉴 (L05)의 판 목록, 푼 기록, 읽기 실패를 전할 칸 없음 | `MenuItem`, `MenuView`, `UiState.menu`, `ViewModel.menu` | C-05a, 13a, 13b2 | 2회차 | 그대로 |
| T38 | L17 의 3가지 원인을 가를 칸과 저장 실패 이유 없음 | `Notice`, `UiState.notices`, `SaveResult` | C-08a, 13a, 13c1, 13c2 | 2회차 | 그대로 |
| T39 | L19 의 남은 시간을 만들 값 없음 | `ClockPort.minutesToNextDate`, `UiState.nextDaily` | C-01b, C-05a, 13c1, 13c2 | 2회차 | 그대로 |
| T40 | 그 밖의 층에 끼울 값 (로딩, 이어하기, 열쇠 방울, 재생 순번, 토스트 등)의 출처 없음 | `TextRef`, `BoardInfo`, `UiState` 의 10칸 (4.12) | C-05a, 13a, 13b1, 13b2 | 2회차 | 그대로 |
| T41 | 저장 모듈이 오늘 날짜를 모름 | `createSavePort(store, today)` | C-08a, 13d, C-21a | 2회차 | 그대로 |
| T42 | 그리기 명령의 글자에 값을 끼울 칸 없음 | `Command.params` | C-05a, C-05b, C-18a | 2회차 | 그대로 |
| T43 | 방울을 다 놓기 전에 포기해도 안전 문구가 나옴 | 안전 문구 = n = K 이고 불일치일 때만. n < K 포기 = 포기 문구만 | C-05a, 13b2 | 2회차 | 그대로 |
| T44 | 연쇄 알의 1.8초 반복 움직임을 전할 칸 없음 | `Command.anim` = `'bob'` | C-05b, C-18a | 2회차 | 그대로 |
| T45 | 연쇄 재생의 기준 화면, `draw` 순서, 안내 글의 자리 없음 | 4.11 의 순서 1개, `UiState.chainMsg`, 공통 문구 표. `setEnabled(false)` 삭제, 재생 중 판을 바꾸는 `draw` 0회 | C-18a, C-18b, 13c1 | 2회차 | **바꿈** |
| T46 | 판이 없을 때 (로딩, 팩 오류) 화면 값을 만들 함수 없음. `selectVM` 이 판과 상태를 꼭 요구 | `selectVM`, `selectChainVM` 의 `board`, `st` 에 `null` 허용. 빈 화면 값 = 4.4. `phase` 도 `null` 허용 | C-05a, C-18a, 13a, 13c1 | 3회차 | 그대로 |
| T47 | 판이 없거나 첫 `draw` 전에 배치, 그리기, 누름 판정, 재생을 부를 때의 결과 없음 | 넓이 0, 명령 0개, `null`, 바로 resolve (4.4) | C-05a, C-05b, C-18a | 3회차 훑기 | 그대로 |
| T48 | 팩 오류와 실행 오류의 층, 문구, 버튼이 원문마다 다름 | 팩 오류 = L01 실패, `err.load.fail`, `tryAgain`. 실행 오류 = 부팅과 로딩 중 L01, 그 뒤 L18 (4.3, 4.10). 연쇄의 L18 = `tryAgain` 만 | 13a, 13b2, 13c1 | 3회차 | **바꿈** |
| T49 | 어느 팩이 틀리면 막는지, 입문과 연쇄 판을 못 찾을 때의 처리 없음 | 그 세션이 쓰는 팩만 검증. 입문 3판이나 연쇄 3판이 없으면 팩 오류. 덧칠 판을 못 찾으면 안 푼 첫 캠페인 판 (4.3) | 13a, 13c1 | 3회차 훑기 | 그대로 |
| T50 | 다음 판이 없음을 전할 칸 없음 | `UiState.nextId`: 안 푼 캠페인 판 (뒤, 없으면 앞 [제안]) → 안 푼 오늘의 판 → `null`. 입문 중에는 쓰지 않음. `null` = 메뉴 버튼, `next.all.done` 은 L13 에만 (4.8) | C-05a, 13a, 13b2 | 3회차 훑기 | **바꿈** |
| T51 | `reset` 이 실패를 알리지 못함. 지우기 확인 줄의 상태도 없음 | `reset(): { ok: boolean }`, 실패 = L18 `err.reset.fail`. `confirm` 에 `reset` 추가 (4.7) | C-08a, 13a, 13b2 | 3회차 | 그대로 |
| T52 | 끼우는 값이 문구일 때 번역 방법 없음: `goal`, `tip`, `color`, `sym`, `rule` 등 | 값에 `TextRef` 허용, `t` 가 안쪽부터 번역. 키 표 = 4.9 | C-05a, C-09, C-18a, 13a, 13c1 | 3회차 | 그대로 |
| T53 | 영어의 단수와 복수를 누가 바꾸는지 없음 (문구 작성 규칙 2) | 세는 자리 1개 = `키.one`, 2개 = `키.one.자리` (4.9) | C-09 | 3회차 훑기 | **바꿈** |
| T54 | 공유 글의 낱말을 번역할 길 없음. `ShareInfo` 에 언어만 있음 | `shareText` 가 `t` 를 받음. `locale` 칸 삭제 | C-09, 13b3, 13c1 | 3회차 훑기 | 그대로 |
| T55 | 오류 코드 1개의 문구가 국면과 색에 따라 갈리는데 `errorKey` 가 코드만 받음 | `errorKey(code, phase, color): TextRef`. 대응표 = 4.9, 보이는 곳 = 새 칸 `guide` (판 안내줄) | C-05a, C-09, 13a, 13c1 | 3회차 훑기 | **바꿈** |
| T56 | 연쇄 입력을 다시 켜는 때 없음 | 입력을 끄지 않고 13c1 이 판의 `press` 만 버림. '이 판 처음부터' 와 소리 버튼은 늘 받음 (4.11) | C-05b, 13c1 | 3회차 | **바꿈** |
| T57 | 성공 때 칠한 칸도 움직이는지 없음 | 36칸 전부 18 ms 간격, 300 ms. 칸 색은 150 ms 동안 바뀜 (4.11) | C-18a, C-05b | 3회차 | **바꿈** |
| T58 | 성공 카드가 떠 있는 동안 안 칠한 칸의 금색을 전할 칸 없음 | `ViewModel.chain.filled` | C-18a | 3회차 | 그대로 |
| T59 | 범례 그림의 자료와 담당 없음 | `ViewModel.chain.legend`. 자료 = C-18a, 그림 = C-18b (4.11) | C-18a, C-18b | 3회차 | 그대로 |
| T60 | `{i}` 가 자극물의 판 번호인지 세션 순서인지 없음 | 자극물의 판 번호 1, 4, 6 | C-18a, 13c1 | 3회차 | 그대로 |
| T61 | 연쇄 결과 카드가 판을 덮어도 되는지 원문이 다름 (OI-032 와 자극물) | 자극물처럼 덮음 | C-18b | 3회차 | 그대로 |
| T62 | `readChain` 이 없음과 깨짐을 구분하지 못함. 연쇄에서 저장 실패를 보일지도 없음 | `{ data, note }`. 연쇄 세션의 안내 0, 메모리로 진행 (4.7) | C-08a, 13c1 | 3회차 훑기 | 그대로 |
| T63 | `SaveNote` 5종마다 어느 화면을 여는지 없음 | `read` 의 반환에 `tutorialKept`. 대응표 = 4.7 | C-08a, 13a | 3회차 훑기 | **바꿈** |
| T64 | 정답 재생, 다시 보기, 직전 시도, 벗기기에서 그릴 방울을 전할 칸 없음 | `UiState.showDrops` (4.4) | C-05a, 13a | 3회차 훑기 | 그대로 |
| T65 | 벗기기를 거부할 때 안내에 넣을 색을 모름 (`intro.peel.blocked`) | `peel` 에 인자 `n`, 반환에 `blocked`. 테두리 칸 = `state.blame` 과 `ViewModel.blame` (4.4) | C-05a, 13a, 13b3 | 3회차 훑기 | **바꿈** |
| T66 | `draw` 나 `boot` 가 실패할 때의 처리 없음 | `draw` = L18 1회 (부팅과 로딩 중 L01), 되풀이 0. `boot` = 셸이 고정 글과 **다시 시도** 버튼 표시 (4.4, 4.10) | 13a, 13d | 3회차 훑기 | **바꿈** |
| T67 | 소리를 못 낸다는 것을 화면에 알릴 길 없음 (`err.audio.off`) | `AudioPort.available()` (4.6) | C-07, 13a | 3회차 훑기 | 그대로 |

- 찾은 때의 "3회차" = 검수자가 짚은 것 10건, "3회차 훑기" = 같은 종류의 빈 곳을 21팀이 전체에서 더 찾은 것 12건
- 훑은 기준 4가지: 화면 상태의 자리가 없음, 실패를 돌려주지 못함, 판이 `null` 일 때의 값이 없음, 내부 값이 번역 없이 화면에 나감

### 5.2 원문 차이 Q1 ~ Q12: 모두 닫힘

- 2026-12-09 에 열림 5건이 모두 닫힘: Q2, Q8, Q11 = [5부서 답](../50_uiux/adopted/open-question-answers.md), Q10 = 메인 D23-6, Q12 = 6부서 0.2판
- 막는 작업 = 답이 바꿀 파일의 주인 작업과 그 답을 쓰는 작업. 지금 0개. 새 질문이 생기면 `calc/plan-data.mjs` 의 `QUESTIONS` 에 적고 `calc/gate-check.mjs` 가 이 표, [착수 관문](03_start-gate.md) 5장, 배정표와 대조
- 닫히기 전의 막는 작업 (기록): Q2 = C-09, 13a, 13b2. Q8 = C-09. Q10 = C-18a, C-18b. Q11 = C-09, 13a, 13b1. Q12 = C-07, 13c1
- **열린 질문 0, 확인 대기 3건** (시작을 막지 않음, 다른 팀의 대조만 남음. 검수 5회차 7장 3, 4번)
- 6부서 0.2판이나 5부서 답이 5인 검수에서 바뀌면 다시 계산할 작업: 6부서 = C-07 (T32), 13c1 (T17, Q5, `writeChain`), 13d 와 C-21a (차이 4가지). 5부서 = C-09 (Q2, Q8), 13a (Q2, Q11), 13b1 (Q11), 13b2 (Q2)

| 확인 대기 | 내용 | 확인 담당 | 기한 | 쓰는 작업 | 대조가 늦으면 |
|---|---|---|---|---|---|
| W1 | `writeChain` 시각 (4.7) | 6부서 | 2027-02-12 (13c1 시험 시작 02-15 전 작업일) | 13c1 | 4.7 의 21팀 결정으로 시작. 대조에서 바뀌면 13c1 의 단언 수정, 13c1 완료 지연 가능 |
| W2 | Q11: 입문 중 다른 판을 연 경우의 순서 (5부서 답 4.2) | 6부서 | 2027-02-04 (13a 시험 시작 02-05 전 작업일) | 13a | 4.7 의 복귀 순서로 시작. 바뀌면 13a 의 단언 수정 |
| W3 | 늦은 실패 카드가 결과 기록에 `×` 를 남기는 차이를 차이 목록에 넣을지 (BR-22 1-1)) | 7팀 | 2027-02-15 (13d 시험 시작 02-16 전 작업일) | 13d, C-21a | 4.11 의 차이 4가지로 진행. 넣으면 13d 관찰 5번의 제외 목록에 1줄 추가 |

| # | 질문 | 상태 | 답 | 남은 담당 | 막는 작업 |
|:---:|---|---|---|---|---|
| Q1 | 팩 오류의 층 (T48) | 확정: 그대로 | L01, `err.load.fail`, 다시 시도 | 5부서: 화면 명세 100행 정리 | 없음 |
| Q2 | 플레이 중 실행 오류의 문구 (T48) | 확정: 5부서 답 | 새 키 `err.runtime.fail` 1개, `err.load.fail` 재사용 0. 층 = 로딩 뒤 L18 (4.10) | 5부서: 화면 명세 100행에 실행 오류 추가 | 없음 |
| Q3 | 연쇄 결과 카드가 판을 덮는지 (T61) | 확정: 그대로 | 자극물처럼 덮음 | 7팀, 8팀: OI-032 닫기 | 없음 |
| Q4 | 연쇄 `{i}` 와 판 점의 수 (T60) | 확정: **바꿈** | `{i}` = 1, 4, 6. 점 = **6개** | 없음 | 없음 |
| Q5 | 연쇄 재생 중 '이 판 처음부터' 를 막을지 | 확정: **바꿈** | **막지 않음**. 설계 2.5.2 의 `setEnabled(false)` 를 대체. 자극물과의 차이 = **4가지** (4.11, 0.2판 정정) | 7팀, 메인: 차이 4가지 기록 (BR-22) | 없음 |
| Q6 | 연쇄에 움직임 줄이기를 적용할지 | 확정: 그대로 | 적용 0 | 7팀: NFR-07 에 적을지 | 없음 |
| Q7 | 공백-m 에 거짓이 있을 때 공유 줄의 ◆ | 확정: 그대로 | 바꾸지 않음 | 없음 | 없음 |
| Q8 | 색, 기호, 국면, 표시, 공유 낱말의 새 키 (T52, T53) | 확정: 5부서 답 | 새 키 20개, 영어 단수 12개, 영어 글 5개 고침, 색 이름은 늘 소문자 (4.9) | 5부서: `board.chip.selected` 의 원문 충돌 | 없음 |
| Q9 | B5 예외 파일의 위치 (배정표 BR-7) | 확정: 그대로 | `src/ports/render/layers/settings.ts`. 지금은 처리방침 주소 0개라 예외 사용 0 | 6부서: 빌드, 배포 3.1 의 옛 경로 정정 | 없음 |
| Q10 | 자극물 바닥의 설명 글 ("6판" 포함)을 세션에 보일지 | 확정: 메인 D23-6 | 뺌. 공통 문구는 원문 그대로, 더하는 키 0 (4.11) | 없음 | 없음 |
| Q11 | 입문 판 사이의 진행과 입문, 오늘의 판의 순서 | 확정: 5부서 답 | 자동 1,200 ms 와 누르면 즉시, "다음 입문 판" 버튼 0, 입문 미완이면 입문 먼저 (4.4, 4.7) | 6부서: 입문 중 다른 판을 연 경우의 순서 확인 1건 | 없음 |
| Q12 | 6부서 답의 정정 3건 (T32, T17, Q5) | 확정: 6부서 0.2판 | 음소거 = 부른 순간 1번과 묶음마다 `play`, 이어하기 국면 3가지, 차이 4가지 (4.6, 4.7, 4.11) | 6부서: `writeChain` 시각의 대조 (4.7) | 없음 |

### 5.3 형 검사

| 검사 (2026-12-09, 21팀 실행) | 결과 |
|---|---|
| 설계 2.5 에서 안 바뀐 형 + 이 문서 2장의 형과 함수 | 오류 0: 형 85개, 함수 36개 (TypeScript 6.0.3, strict). `GameParts` 는 22팀 안의 형이라 빈 형으로 둠 [확인: 실행] |
| 반대 시험: 옛 인자로 `peel`, `chainWaves`, `shareText` 를 부름 | 오류 3건을 모두 찾음 [확인: 실행] |

- 도구 = 이 컴퓨터의 편집기에 이미 있는 TypeScript. 설치 0, 프로젝트 안에 코드 파일 0
- 형이 맞는지만 봄. 4장의 동작은 구현 뒤 시험으로 확인

## 6. 의존 방향

| # | 규칙 (설계 2.4) | 이 문서에서 지키는 방법 | 시험 |
|:---:|---|---|---|
| 1 | 위층만 아래층을 import: L4 → L3 → L2 → L1 → L0 | 2장의 형 위치 (T10) | X2 |
| 2 | L1 은 화면, 저장소, 시계, 난수 참조 0 | 날짜는 인자로 받음, sha256 은 순수 계산 | X1 |
| 3 | L2 는 포트 계약만 앎 | 실제 부품은 `GameDeps` 로 받음 | X2 |
| 4 | L3 포트끼리 import 0 | 저장은 `KeyValueStore` 를, 입력은 `hit` 함수를, 화면은 계산 함수를 셸에서 받음 | X2 |
| 5 | 도구와 실행 코드 사이 import 0 | 예외 = 팩 도구가 L1 규칙과 로더를 읽기만 함 | X2 |
| 6 | 자동 검사로 강제 | C-01a 의 빌드 시험에 포함 | X2 |

- 같은 포트 폴더 안의 import (`layers/*.ts` → `render/index.ts` 의 형)는 4번 위반이 아님 [제안]
- `src/main.ts` 와 `src/main-chain.ts` 만 모든 층을 import

## 7. 변경 절차와 변경 목록

### 7.1 절차

```mermaid
flowchart LR
  A[요청: 구현 팀이나 25팀] --> B[영향 확인: 21팀]
  B --> C{21팀 판정}
  C -->|거부| D([이유 기록])
  C -->|수락| E[시험 수정: 25팀]
  E --> F[반영: 파일 주인 팀]
  F --> G([리뷰, 통합 시험])
```

1) 요청에 적을 것: 바꿀 형, 이유, 바꾸지 않으면 생기는 일
2) 영향 확인: 4.1 의 사용 작업, 2.4 의 부르는 작업, 관련 시험 ID
3) 판정 전 정지 범위: 그 형을 만드는 작업과 쓰는 작업. 나머지는 계속
4) 규칙의 뜻이나 화면이 바뀌는 요청은 21팀이 정하지 않고 6부서나 메인에 올림
5) 기록 위치: 아래 7.2 와 [진행 기록](_progress.md)
6) 계산한 구현 종료일이 바뀌거나 작업이 1일이라도 늦으면 당일 메인 보고

- 자기 소유가 아닌 파일의 수정 요청도 같은 절차. 주인 작업을 r2 로 다시 엶 ([배정표](01_task-board.md) 9.1)

### 7.2 변경 목록

| 번호 | 날짜 | 형 | 판정 | 영향 작업 |
|---|---|---|---|---|
| T01 ~ T28 | 2026-12-09 | 5.1 | 기본 처리 [제안], 6부서 답 대기 | 5.1 |
| T29 ~ T36 | 2026-12-09 | 5.1 | 검수 1회차 지적을 반영한 기본 처리 [제안], 6부서 답 대기 | 5.1 |
| T37 ~ T45 | 2026-12-09 | 5.1 | 검수 2회차 지적을 반영한 기본 처리 [제안], 6부서 답 대기 | 5.1 |
| T46 ~ T67 | 2026-12-09 | 5.1 | 검수 3회차 지적과 훑기를 반영한 기본 처리 [제안], 6부서 답 대기 | 5.1 |
| T01 ~ T67 | 2026-12-09 | 5.1 | **6부서 답 받음**: 그대로 49, 바꿈 18. 위 4줄의 "답 대기"를 대체 | 5.1 |
| Q1 ~ Q10 | 2026-12-09 | 5.2 | 확정 7 (바꿈 Q4, Q5), 열림 3 (Q2, Q8, Q10) | 5.2 |
| Q11, Q12 | 2026-12-09 | 변경 0, 동작만 | 검수 4회차 지적을 원문과 대조해 [21팀 제안]으로 적음. 5부서와 6부서 답 대기 | C-07, C-09, 13a, 13b1, 13c1 |
| Q2, Q8, Q10, Q11, Q12 | 2026-12-09 | 변경 0, 동작과 글 | **모두 닫힘** (D23-4, D23-6, 5부서 답, 6부서 0.2판). [21팀 제안] 표기를 확정으로 바꿈. 새 키 = `err.runtime.fail` 1개와 Q8 의 20개, 단수 12개. `writeChain` 시각을 4.7 에 적음 | C-07, C-09, 13a, 13b2, 13c1, C-18b |

## 용어

| 용어 | 뜻 |
|---|---|
| 형 | 함수와 자료의 모양을 적은 약속 |
| 접점 | 한 팀의 코드가 다른 팀의 코드를 부르는 자리 |
| 포트 | 화면, 소리, 저장처럼 바깥과 닿는 부품의 약속 |
| L0 ~ L4 | 코드의 층: 형, 규칙, 게임, 바깥 부품, 셸 |
| 셸 | 부품을 만들어 이어 주는 시작 코드와 HTML |
| 주입 | 부품을 직접 만들지 않고 밖에서 받는 방식 |
| 팩 | 판 묶음 JSON 파일 |
| 재생 번호 | 연쇄 재생을 시작하거나 취소할 때 1씩 느는 수. 늦게 온 끝 알림을 거름 |
| 안내줄 | 판 화면 안의 설명 1줄. 잠깐 떴다 사라지는 토스트와 다름 |
| 빈 화면 값 | 열 판이 없을 때 `selectVM` 이 돌려주는 정해진 값 |
| fw (`firstWrong`) | 처음 틀린 방울의 순번 |
| 국면 | 판의 상태 5종: 진행, 여분 없음, 불일치, 성공, 실패 |
| resolve | 기다리던 작업이 정상으로 끝났다는 신호 |
| CSP | 브라우저가 허용한 주소와 코드만 쓰게 하는 설정 |

## 변경 이력

| 버전 | 일자 | 내용 |
|---|---|---|
| 0.9 | 2026-12-09 | 검수 5회차 수정 목록 1, 3 ~ 6번: 확인 대기 3건 (W1 `writeChain` 시각, W2 Q11 의 순서, W3 늦은 실패 카드의 `×`)과 기한, 답이 바뀌면 다시 계산할 작업. 형과 동작의 변경 0. 목록 = [정정 기록](_correction-log.md) 10장 |
| 0.8 | 2026-12-09 | D23 반영: 6부서 0.2판 (T32, T17, Q5, T31 덧붙임, 5.2 의 6번)과 5부서 답 (Q2, Q8, Q11), Q10 닫힘. 열린 질문 0. `writeChain` 시각 (4.7), 차이 목록의 세부 (4.11), 단언 10개. 형의 변경 0. 목록 = [정정 기록](_correction-log.md) 10장 |
| 0.7 | 2026-12-09 | 검수 4회차의 요청 반영: 음소거를 보는 때, 차이 목록 4가지, 연쇄 이어하기의 국면, 입문 진행표, `nextId`, 복사 대기, v1 저장, Q2 와 Q10 의 막는 작업, 새 질문 Q11 과 Q12, 작업별 읽을 절 (1.3). 형의 변경 0. 목록 = [정정 기록](_correction-log.md) 9장 |
| 0.6 | 2026-12-09 | 이어받기 시험 뒤 정리: X3 과 X6 의 구분, `PortalEnv` 의 자리 (3.3), 빠지는 시험 폴더 (3.1). 형과 동작의 변경 0 |
| 0.5 | 2026-12-09 | 6부서 답 반영: 바꿈 20건의 형과 동작 (2장, 4장), 확정과 열림 구분 (5장), 형 검사 (5.3) |
| 0.4 | 2026-12-09 | 검수 3회차 재작업: T46 ~ T67, 판이 없을 때의 값, 팩 오류의 화면, 지우기 실패, 문구인 값의 번역, 연쇄의 입력과 성공 연출과 범례, 형 질문을 5.1 표 1개로 모음, D22-3 반영. 목록 = [정정 기록](_correction-log.md) 6장 |
| 0.3 | 2026-12-09 | 검수 2회차 재작업: T37 ~ T45, 층 21종의 표시 값 (4.12), 연쇄의 그리는 순서와 공통 문구 (4.11), 빌드의 시험 범위 (3.1), C-21a 의 조립 (2.4). 목록 = [정정 기록](_correction-log.md) |
| 0.2 | 2026-12-09 | 검수 1회차 재작업: T29 ~ T36, 연쇄 재생과 소리 (4.11), 모듈 설정, 2.4 의 형 전부. 목록 = [정정 기록](_correction-log.md) |
| 0.1 | 2026-12-09 | 최초 작성. 검수 전 |
