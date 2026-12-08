# 덧칠 순서+ 웹 우선 클라이언트 아키텍처 설계 (6부서 팀장 1 · m2)

> 목적: 구현 주체(8팀)가 E0-0 통과 뒤 바로 착수할 수 있게 모듈·인터페이스·데이터·상태·예산·저장·보안·앱 경로를 고정
> 결론: 순수 규칙 엔진 → 게임 상태 기계 → 포트(렌더·입력·오디오·저장·포털) 단방향 3층 구조, 보드는 빌드 시 생성한 JSON 팩 내장, 포털 SDK는 `PortalPort` 1개 뒤 어댑터 4종(Poki·CrazyGames·GameDistribution·로컬 목)
> 대상: 팀장 1, 8팀(구현), 4·5부서, 검수팀 / 작성: m2 아키텍처 설계자, 2026-12-08 / 기준 원본: `docs/00_foundation/baseline-values.md`

> 주의: 설계 문서만. 코드 구현 착수 = E0-0(외부 6명) 통과 후 (`baseline-values.md` 1장 "구현 착수 조건", D6). 아래 TS 블록 = 인터페이스 시그니처 명세이며 구현 아님

> 표기
> - `[확인: 열람]` 파일·웹 문서 직접 읽음 / `[확인: 실행]` 이번 작업에서 node 내장 기능으로 직접 측정
> - `[미확인]` 미측정·미열람 / `[제안]` 이 문서의 설계 결정(팀장 승인 전) / `[추정]` 근거 있는 가정
> - 웹 열람일 = 2026-12-08 (출처 번호 W1~W14 = 부록 A)

## 목차

1. 결론
2. 모듈 구조와 공개 인터페이스
3. 보드 팩 JSON 스키마
4. 게임 상태 기계
5. 생성 위치(빌드 시 vs 실행 시)와 결정성
6. 성능 예산
7. 오프라인·저장
8. 보안·개인정보
9. 앱 경로 (보류)
10. 미확인·위험
11. 자가 점검 (체크리스트 A1~A8, C1~C4)
- 부록 A. 출처 / 부록 B. 기준값 인용표

## 1. 결론

| # | 결정 | 근거 | 상태 |
|:---:|---|---|:---:|
| 1 | 스택 = vanilla TypeScript + Canvas 2D, 런타임 의존성 0개, 단일 정적 번들 | 팀장 고정 결정 | 고정 |
| 2 | 3층 단방향: 순수 코어(규칙·팩·i18n) ← 게임(상태 기계) ← 포트 어댑터(렌더·입력·오디오·저장·포털) ← 앱 셸 | 2장 | [제안] |
| 3 | 규칙 엔진 = `overpaint-engine.js` 686줄을 TS로 이식, 공개 함수 이름·의미 유지 → 157 테스트 재사용 경로 확보 | 8팀 01 11장 [확인: 열람] | [제안] |
| 4 | 대조군 "연쇄 번짐" = 같은 `RuleEngine` 계약을 따르는 별도 모드 모듈, 손설계 6판 팩 | 동결본 92~99행 [확인: 열람] | [제안] |
| 5 | 보드 = 빌드 시 생성 → `overpaint-pack-v2` JSON(기존 `overpaint-boards-v1` 하위 호환 추가) → 번들 내장. 실행 시 = 스키마·해시·정답 재생 검증만 | 팀장 고정 결정, 8팀 02 12.3 | 고정 |
| 6 | 포털 = `PortalPort` 단일 인터페이스 + 어댑터 4종. 원격 SDK 스크립트 로드는 전략 7장 #4 사용자 승인 전 0회 | 9팀 03 7장 #4 [확인: 열람] | 고정 |
| 7 | 성능 예산 수치 = 외부 출처 상한만 확정, 자체 실측 = **m4 실측 대기 [미확인]** | 6장 | 대기 |
| 8 | 저장 = localStorage 단일 키 + 스키마 버전 + 이전 체인 + 손상 보관, 실패 시 메모리 진행 | 7장 | [제안] |
| 9 | 앱 경로 = **보류 (D2)**. 재개 시 1순위 Android TWA, iOS 래퍼는 4.2 거절 위험 + 현금 상한 초과로 조건부 | 9장 | 보류 |

## 2. 모듈 구조와 공개 인터페이스

### 2.1 모듈 목록 (9개 필수 + 셸 2개)

| # | 모듈 | 폴더 [제안] | 층 | 실행 시 포함 | 역할 |
|:---:|---|---|:---:|:---:|---|
| 1 | 규칙 엔진 | `src/core/rules/` (`overpaint`, `chain`) | L1 | O | 판정·되감기·힌트·풀이기·`ahaOf` (DOM 없음) |
| 2 | 보드 생성기 | `tools/gen/` (기존 Python `gen_core.py`·`gen_boards.py`) | 빌드 | X | 시드 → 판 → 조건 걸러내기 |
| 3 | 일일 팩 파이프라인 | `tools/pack/` | 빌드 | X | v1 → v2 변환·aha 필드·검증·해시 |
| 4 | 팩 로더 | `src/core/pack/` | L1 | O | 내장 팩 읽기·스키마 검증·날짜 → 판 |
| 5 | 렌더러 | `src/ports/render/` | L3 | O | Canvas 2D 판 그리기 + DOM 조작부 |
| 6 | 입력 | `src/ports/input/` | L3 | O | Pointer Events·키보드 → 게임 명령 |
| 7 | 오디오 | `src/ports/audio/` | L3 | O | Web Audio 합성음(파일 0개) |
| 8 | 저장 | `src/ports/save/` | L3 | O | localStorage 직렬화·이전·복구 |
| 9 | 포털 SDK 어댑터 | `src/ports/portal/` (`poki`, `crazygames`, `gamedistribution`, `mock`) | L3 | O (빌드별 1종) | 로딩·플레이 신호·광고 휴식 |
| 10 | i18n | `src/core/i18n/` | L1 | O | 문자열 키 → ko/en |
| 11 | 게임(상태 기계) | `src/game/` | L2 | O | 4장 상태 기계, 포트 호출 |
| 12 | 앱 셸 | `src/main.ts` | L4 | O | 조립(의존성 주입)·부팅 |
| - | 공용 타입 | `src/core/types.ts` | L0 | O | 판·상태·명령 타입 |

### 2.2 구조도 (실행 시)

```mermaid
flowchart TB
  M([앱 셸 main L4]) --> G[게임 상태 기계 L2]
  M --> P[포트 어댑터 L3: 렌더·입력·오디오·저장·포털]
  G --> R[규칙 엔진 L1: overpaint / chain]
  G --> K[팩 로더 L1]
  G --> I[i18n L1]
  G -. 포트 인터페이스만 .-> PI[포트 계약 L1: RenderPort 외 4종]
  P -. 구현 .-> PI
  R --> T[공용 타입 L0]
  K --> R
```

### 2.3 구조도 (빌드 시)

```mermaid
flowchart LR
  A([시드·요일 사양]) --> B[보드 생성기 gen_boards.py]
  B --> C[v1 묶음 JSON]
  C --> D[팩 파이프라인: aha 필드 추가]
  D --> E{검증 통과}
  E -->|아니오| F([빌드 실패])
  E -->|예| H[v2 팩 + sha256]
  H --> J([번들에 내장])
```

### 2.4 단방향 의존 규칙

1) 화살표 방향으로만 import: L4 → L3 → L2 → L1 → L0
2) L1 코어(규칙·팩·i18n·포트 계약) = DOM·`window`·`localStorage`·시간·난수 참조 0
3) L2 게임 = 포트 **인터페이스**만 참조, 어댑터 구현 import 금지 (셸이 주입)
4) L3 어댑터끼리 import 금지 (예: 렌더 → 오디오 금지). 협업은 게임 이벤트로만
5) 빌드 도구(생성기·팩 파이프라인) → 실행 코드 import 금지, 실행 코드 → 빌드 도구 import 금지
   - 예외: 팩 파이프라인이 aha 계산·검증에 L1 규칙 엔진을 **읽기 전용 재사용** (같은 정의 원본 유지)
6) 포털 어댑터는 빌드 플래그로 1종만 번들 포함 → 다른 포털 코드 0바이트

| 강제 수단 | 내용 | 상태 |
|---|---|:---:|
| import 경계 검사 | 폴더별 허용 import 목록 → node 내장 스크립트로 정적 검사 (설치 0) | [제안] |
| 테스트 | L1 테스트는 DOM 대역 없이 실행 | [제안] |

### 2.5 공개 TS 인터페이스 시그니처

- 원본 대응: `overpaint-engine.js` 공개 항목 49개 (상수 6 + 함수 43) [확인: 실행 `return {…}` 블록 키 계수]. 아래 = 실행 시 필요한 부분 집합
- 좌표 = 0부터 `{r, c}` (엔진 주석과 같음) [확인: 열람 엔진 3행]

```ts
// L0 core/types.ts
type Color = 'R' | 'B' | 'Y' | 'G' | 'P' | 'O';
type Cell = Color | null;
interface Board { id: string; n: number; K: number; colors: Color[]; target: Cell[]; S: number | null; }
interface Drop { color: Color; r: number; c: number; }
interface PlayState { S: number | null; s: number | null; u: number; drops: Drop[]; attempt: number;
  gaveUp: boolean; hintsLeft: number; hintUsed: boolean; answerViewed: boolean;
  last: { drops: Drop[]; gaveUp: boolean } | null; }
type Phase = '진행' | '진행(여분 없음)' | '불일치 표시' | '성공' | '실패';
type Result<T> = { ok: true; state: T } | { ok: false; error: string };

// L1 core/rules — 모드 공통 계약
interface RuleEngine<B, S, A> {
  readonly mode: 'overpaint' | 'chain';
  newGame(board: B): S;
  apply(board: B, st: S, action: A): Result<S>;
  phase(board: B, st: S): string;
  isTerminal(board: B, st: S): boolean;
}
// L1 core/rules/overpaint — 기존 엔진 함수 1:1
interface OverpaintRules extends RuleEngine<Board, PlayState, OverpaintAction> {
  paint(n: number, drops: Drop[]): Cell[];
  drop(b: Board, st: PlayState, color: Color, r: number, c: number): Result<PlayState>;
  rewindPreview(st: PlayState, color: Color): { from: number; count: number };
  rewind(b: Board, st: PlayState, color: Color): Result<PlayState>;
  giveUp(b: Board, st: PlayState): Result<PlayState>;
  retry(b: Board, st: PlayState): Result<PlayState>;
  viewAnswer(b: Board, st: PlayState): Result<PlayState>;
  useHint(b: Board, st: PlayState): Result<PlayState> & { hint?: { cell: [number, number]; rule: string } };
  feedback(b: Board, st: PlayState): { marks: string[]; divergeAt: number | null } | null;
  grade(b: Board, st: PlayState): string | null;
  starsOf(b: Board, st: PlayState): 1 | 2 | 3 | null;
  ahaOf(b: Board): { color: Color; cells: [number, number][]; rule: '순서' | '마지막 확정' };
  clearMoment(b: Board, st: PlayState): ClearMoment | null;
  verifyBoard(b: Board): { unique: boolean; noGuess: boolean; need: number; pass: boolean };
}
type OverpaintAction =
  | { t: 'drop'; color: Color; r: number; c: number } | { t: 'rewind'; color: Color }
  | { t: 'giveUp' } | { t: 'retry' } | { t: 'viewAnswer' } | { t: 'hint' };
interface ClearMoment { seq: Drop[]; key: number; keyColor: Color; keyRule: string;
  keyCells: [number, number][]; stars: 1 | 2 | 3; rewinds: number; tones: number[]; stepMs: 220; toneMs: 180; }

// L1 core/rules/chain — 대조군 (규칙 상세 = 동결본 기준, 8팀 명세 대기)
interface ChainBoard { id: string; n: 6; blobs: [number, number, Color][]; tries: number; goal: string; tip: string; }
interface ChainRules extends RuleEngine<ChainBoard, ChainState, { t: 'tap'; r: number; c: number }> {}
interface ChainState { triesLeft: number; popped: number[]; chain: number; }

// L1 core/pack
interface PackLoader {
  load(raw: unknown): Result<Pack>;             // 스키마 + sha256 + 정답 재생 검증
  boardForDate(pack: Pack, localDate: string): PackBoard | null;   // 'YYYY-MM-DD'
  boardById(pack: Pack, id: string): PackBoard | null;
}

// L1 core/i18n
type Locale = 'ko' | 'en';
interface I18n { locale: Locale; t(key: string, params?: Record<string, string | number>): string; }

// L1 포트 계약 (L3 가 구현, L2 가 호출)
interface RenderPort { mount(root: HTMLElement): void; draw(view: ViewModel): void;
  playClear(m: ClearMoment, reducedMotion: boolean): Promise<void>; cancelFx(): void; }
interface InputPort { onCommand(cb: (cmd: UiCommand) => void): void; setEnabled(on: boolean): void; }
interface AudioPort { unlock(): void; tones(freqs: number[], stepMs: number, keyIndex: number): void;
  setMuted(muted: boolean): void; stopAll(): void; }
interface SavePort { read(): SaveData; write(d: SaveData): { ok: boolean }; available(): boolean; }
interface ClockPort { now(): number; localDate(): string; }
interface PortalPort {
  readonly id: 'poki' | 'crazygames' | 'gamedistribution' | 'mock';
  init(): Promise<'ready' | 'unavailable'>;     // 실패해도 게임 계속
  loadingStart(): void; loadingFinished(): void;
  gameplayStart(): void; gameplayStop(): void;  // 연속 중복 호출은 어댑터가 무시
  adBreak(kind: 'midgame' | 'rewarded'): Promise<'done' | 'skipped' | 'error'>;
  happyMoment(): void;                           // 미지원 포털 = 빈 함수
  lang(): Locale | null;
}
```

- `ViewModel`·`UiCommand`·`SaveData`·`PackBoard` = 3·4·7장 정의를 타입화 (생략 아님, 필드는 해당 장 표)
- `rewardedBreak`(보상형) 사용 여부 = 2팀·5부서 미결정 [미확인] → 인터페이스에만 둠, 호출 지점 0

### 2.6 모듈별 설계 요점

| 모듈 | 요점 | 근거 |
|---|---|---|
| 규칙 엔진 | 함수형(입력 상태 → 새 상태), 상태 JSON 직렬화 가능 유지 | 8팀 01 1장 [확인: 열람] |
| 렌더러 | 판·목표판·칩 = Canvas 2D / 버튼·문구·시트 = DOM (접근성·i18n·포커스) | Canvas 는 의미 구조 없음 [추정] |
| 렌더러 | `devicePixelRatio` 반영 + 상한 2 [제안], 360px 기준 배치 = 5부서 좌표 | 5부서 02 [확인: 열람] |
| 렌더러 | 색 + 기호 병기 (`symbols.js` 이식) | 8팀 01 4.2 [확인: 열람] |
| 입력 | Pointer Events 단일 경로, 누름 = 강조 / 뗌 = 확정 / 칸 밖 뗌 = 취소 | 8팀 01 3.1 [확인: 열람] |
| 입력 | 키 `Z`·`H`·`T`·`Esc` | 5부서 02 L04~L10 [확인: 열람] |
| 입력 | 광고 중 `setEnabled(false)` (키보드 포함) | Poki W1 [확인: 열람] |
| 오디오 | 삼각파 합성, C5 523.25Hz 5음 음계, 열쇠 음량 0.2 / 나머지 0.1 | 8팀 01 3.5 [확인: 열람] |
| 오디오 | 첫 사용자 입력에서 `unlock()` (AudioContext 재개) | 브라우저 자동재생 정책 [미확인: 이번 미열람] |
| 오디오 | AudioContext 없음 → 무음 진행, 오류 0 | 8팀 CM6 [확인: 열람] |
| i18n | 키 = 5부서 `03_ux-copy.md` 키 (예: `err.load.slow`), ko 기본 + en | 5부서 03 [확인: 열람] |
| i18n | 언어 결정 순서: 저장 설정 → 포털 `lang()` → `navigator.language` → ko | [제안] |

## 3. 보드 팩 JSON 스키마

### 3.1 설계 원칙

1) 기존 `overpaint-boards-v1` 필드명 **그대로 유지** + 추가만 (8팀 02 12.3 "하위 호환 추가") [확인: 열람]
2) `schema_version` 정수 필드로 판본 구분, 구 묶음(필드 없음) = 1 로 간주
3) aha 필드명 = `aha_color`·`aha_cells`·`aha_rule` (밑줄 형식 통일) [확인: 열람 8팀 02 12.3]
4) `aha_cells` = 칸 번호 정수 `r·n + c` (엔진 `ahaOf().cells` 의 `[r, c]` 쌍과 다름 → 파이프라인이 변환)
5) 한 팩 = 한 모드 (`mode`), 대조군 팩 분리

### 3.2 JSON Schema (draft 2020-12)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "overpaint-pack-v2.schema.json",
  "type": "object",
  "required": ["format", "schema_version", "mode", "kind", "colors", "blank", "shape", "generator", "content_sha256", "boards"],
  "properties": {
    "format": { "enum": ["overpaint-boards-v1"] },
    "schema_version": { "const": 2 },
    "mode": { "enum": ["overpaint", "chain"] },
    "kind": { "enum": ["daily", "campaign", "tutorial", "chain"] },
    "year": { "type": "integer", "minimum": 2027 },
    "colors": { "const": "RBYGPO" },
    "blank": { "const": "." },
    "shape": { "enum": ["cross"] },
    "answer_format": { "type": "string" },
    "generator": {
      "type": "object", "required": ["tool", "version", "criteria"],
      "properties": {
        "tool": { "type": "string" }, "version": { "type": "string" },
        "criteria": { "type": "string", "description": "예: 덧칠+ 12.1 (월·화 5×5·5, 월~목 need≥1, 금~일 결정적1회+찍기≥3)" }
      }
    },
    "content_sha256": { "type": "string", "pattern": "^[0-9a-f]{64}$" },
    "boards": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/board" } }
  },
  "$defs": {
    "board": {
      "type": "object",
      "required": ["id", "n", "k", "S", "target", "answer", "m", "seed", "serial", "aha_color", "aha_cells", "aha_rule"],
      "properties": {
        "id": { "type": "string", "pattern": "^(D\\d{4}-\\d{2}-\\d{2}|C\\d{2,3}|T\\d{2})$" },
        "n": { "type": "integer", "minimum": 3, "maximum": 6 },
        "k": { "type": "integer", "minimum": 1, "maximum": 6 },
        "S": { "type": ["integer", "null"], "minimum": 1, "maximum": 3 },
        "target": { "type": "string", "pattern": "^[RBYGPO.]{9,36}$" },
        "answer": { "type": "string", "pattern": "^([RBYGPO][1-6][1-6])( [RBYGPO][1-6][1-6]){0,5}$" },
        "seed": { "type": ["integer", "null"] },
        "serial": { "type": "integer", "minimum": 1 },
        "date": { "type": "string", "format": "date" },
        "weekday": { "enum": ["월", "화", "수", "목", "금", "토", "일"] },
        "spec": { "enum": ["월·화", "수·목", "금", "토", "일"] },
        "stage": { "type": "integer", "minimum": 0 },
        "learn": { "type": "string" },
        "m": { "$ref": "#/$defs/difficulty" },
        "aha_color": { "enum": ["R", "B", "Y", "G", "P", "O"] },
        "aha_cells": { "type": "array", "minItems": 1, "items": { "type": "integer", "minimum": 0, "maximum": 35 } },
        "aha_rule": { "enum": ["순서", "마지막 확정"] }
      },
      "allOf": [
        { "if": { "properties": { "id": { "pattern": "^D" } } }, "then": { "required": ["date", "weekday", "spec"] } },
        { "if": { "properties": { "id": { "pattern": "^C" } } }, "then": { "required": ["stage", "learn"] } }
      ]
    },
    "difficulty": {
      "type": "object",
      "required": ["need", "depth", "cover", "steps", "contra", "min_vis", "pairs", "sig", "prof"],
      "properties": {
        "need": { "type": "integer", "minimum": 0 }, "depth": { "type": "integer", "minimum": 1 },
        "cover": { "type": "integer" }, "steps": { "type": "integer" }, "contra": { "type": "integer" },
        "min_vis": { "type": "integer" }, "pairs": { "type": "integer" }, "sig": { "type": "integer" },
        "prof": { "type": "array", "items": { "type": "integer" }, "minItems": 4, "maxItems": 4 },
        "keystone": { "enum": [0, 1] }, "guess": { "type": "integer", "minimum": 0 }
      }
    }
  }
}
```

- 모드 `chain` 팩의 `boards` 항목 = 별도 `$defs/chainBoard` (`id`, `n` = 6, `blobs` = `[행, 열, 색]` 배열, `tries`, `goal`, `tip`) [제안, 동결본 STAGES 구조 대응 [확인: 열람 92~99행]]
- 형식 검사 의미 조건(스키마로 못 거는 것) = 파이프라인 검증 5.2 표: `target` 길이 = n², `answer` 방울 수 = k, `paint(answer) = target`

### 3.3 기존 `boards/*.json` 필드 대응표

| 기존 필드 (v1) | 있는 파일 | v2 필드 | 처리 | 확인 |
|---|---|---|---|:---:|
| `format` = `overpaint-boards-v1` | daily·campaign·sample·retest | `format` | 유지 | [확인: 실행 필드 추출] |
| (없음) | - | `schema_version` | 신규 = 2, 없으면 1 간주 | [제안] |
| (없음) | - | `mode` | 신규 `overpaint` / `chain` | [제안] |
| `kind` | daily·campaign | `kind` | 유지, sample 은 분할 | [확인: 실행] |
| `year` | daily | `year` | 유지 | [확인: 실행] |
| `colors`·`blank`·`shape`·`answer_format` | 4종 공통 | 같음 | 유지 | [확인: 실행] |
| `note` | sample·fog·retest | - | 출하 팩 제외 | [확인: 실행] |
| (없음) | - | `generator`·`content_sha256` | 신규 | [제안] |
| `boards[].id` | daily `D2027-01-01` / campaign `C01` | `id` | 유지 | [확인: 실행] |
| `boards[].n`·`k`·`S` | daily·campaign | 같음 | 유지 (campaign `S` = null 허용) | [확인: 실행] |
| `boards[].target` | daily·campaign (문자열 n²) | `target` | 유지 | [확인: 실행] |
| `boards[].answer` | daily·campaign (`B14 R33 …`) | `answer` | 유지 | [확인: 실행] |
| `boards[].m.{need…prof}` | daily·campaign | `m` | 유지 | [확인: 실행] |
| (없음) | - | `m.keystone`·`m.guess` | 신규 (8팀 02 12.2) | [확인: 열람] |
| `boards[].seed` | daily = 사양별 공통값 (예: 금 20262029) / campaign = null | `seed` | 유지 | [확인: 실행] |
| `boards[].serial` | daily·campaign | `serial` | 유지 | [확인: 실행] |
| `date`·`weekday`·`spec` | daily | 같음 | 유지 | [확인: 실행] |
| `stage`·`learn` | campaign | 같음 | 유지 | [확인: 실행] |
| (없음) | - | `aha_color`·`aha_cells`·`aha_rule` | 신규 (덧칠+ 필수) | [확인: 열람 8팀 02 12.3] |
| `rows[]`·`answer` `P(4,1) -> …` | retest·fog (행 배열 형식) | - | 출하 팩 대상 아님 (실험용 별도 형식) | [확인: 실행] |
| `overpaint-fog-v1` 전체 | fog_e7b | - | 대상 아님 | [확인: 실행] |

- 현 묶음 상태: `aha_*` 필드 0개, 월~목 깨달음 0% 조건 = 출하·실험용 아님 → 덧칠+ 재생성 후 v2 생성 (8팀 02 12.5) [확인: 열람]
- 판 크기 분포 (daily_2027): `5×6`·`5×4`·`6×6` 3종 (n×k) [확인: 실행 node 필드 추출]

## 4. 게임 상태 기계

### 4.1 상태도 (앱 수준)

```mermaid
stateDiagram-v2
  [*] --> 부팅
  부팅 --> 로딩: 셸 조립 완료
  로딩 --> 메뉴: 팩 검증 OK, 첫 방문
  로딩 --> 플레이: 팩 검증 OK, 이어하기
  로딩 --> 오류: 팩 검증 실패
  메뉴 --> 플레이: 판 선택
  플레이 --> 클리어연출: 판정 = 성공
  플레이 --> 실패시트: 판정 = 실패
  클리어연출 --> 결과시트: 연출 끝 / 건너뜀
  결과시트 --> 광고지점: 다음 판 탭
  실패시트 --> 플레이: 재도전
  광고지점 --> 다음판: 광고 끝 / 건너뜀 / 오류
  다음판 --> 플레이: 판 준비
  플레이 --> 일시정지: 숨김 / 메뉴 열림
  일시정지 --> 플레이: 복귀
  오류 --> 로딩: 다시 시도
```

- 플레이 내부 국면(진행·여분 없음·불일치 표시·성공·실패) = 규칙 엔진 `phase` (8팀 01 2.2 상태도) → 앱 상태 기계는 성공·실패 진입만 관찰
- 대조군 `chain` 모드 = 같은 앱 상태 기계, 플레이 내부만 `ChainRules`

### 4.2 전이 조건표

| # | 현재 | 조건 | 다음 | 부수 동작 |
|:---:|---|---|---|---|
| 1 | 부팅 | 셸이 포트 주입 완료 | 로딩 | `portal.loadingStart()` |
| 2 | 로딩 | `portal.init()` 결과 무관(실패도 진행), 팩 검증 OK | 메뉴 / 플레이 | `portal.loadingFinished()`, 저장 읽기 |
| 3 | 로딩 | SDK 3초 초과 | 같은 전이 (오프라인 진행) | 5부서 L01 규칙 [확인: 열람] |
| 4 | 로딩 | 팩 스키마·해시 실패 | 오류 | L18 오류 카드 |
| 5 | 메뉴 / 결과시트 | 첫 사용자 입력 | 플레이 | `audio.unlock()`, `portal.gameplayStart()` (첫 입력 시점) |
| 6 | 플레이 | 엔진 `phase` = 성공 (직전 ≠ 성공) | 클리어연출 | `gameplayStop()`, `happyMoment()`, 1회 한정 |
| 7 | 클리어연출 | 1.22초(K=6) 경과 / 탭 건너뜀 / 움직임 줄이기 | 결과시트 | 타이머 정리 (CM7) |
| 8 | 결과시트 | "다음 판" 탭 | 광고지점 | - |
| 9 | 광고지점 | 입문 중 아님 | 광고 요청 | `input.setEnabled(false)`, `audio.setMuted(true)`, `adBreak('midgame')` |
| 10 | 광고지점 | 결과 `done`/`skipped`/`error`/시간 초과 | 다음판 | 입력·소리 복구, 벌칙 0 |
| 11 | 다음판 | 판 준비 | 플레이 | 첫 입력에서 `gameplayStart()` |
| 12 | 플레이 | `visibilitychange` 숨김 / 메뉴·설정 시트 열림 | 일시정지 | 즉시 저장, `gameplayStop()`, `audio.stopAll()` |
| 13 | 일시정지 | 표시 복귀 / 시트 닫힘 | 플레이 | 다음 입력에서 `gameplayStart()` |

- 광고 시간 초과 값 = [미확인] (5부서 잠정 8초 [제안])
- 광고 지점 = "다음 판" 뒤 1곳 + 대조 모드 전환 뒤 (5부서 F16) [확인: 열람]. 재도전·되감기·입문 중 = 0

### 4.3 포털 이벤트 매핑

| `PortalPort` | Poki (W1) | CrazyGames v3 (W3·W4) | GameDistribution (W5) | 로컬 목 |
|---|---|---|---|---|
| `init()` | `PokiSDK.init()` (성공·오류 모두 진행) | SDK 스크립트 로드 [미확인: 일반 HTML5 URL 미열람] | `window.GD_OPTIONS = {gameId, onEvent}` + 스크립트, `SDK_READY` | 즉시 `ready` |
| `loadingStart()` | - (없음) | `SDK.game.loadingStart()` | - | 콘솔 기록 |
| `loadingFinished()` | `PokiSDK.gameLoadingFinished()` | `SDK.game.loadingStop()` | - | 콘솔 기록 |
| `gameplayStart()` | `PokiSDK.gameplayStart()` (첫 입력 시) | `SDK.game.gameplayStart()` | - (`SDK_GAME_START` = 광고 뒤 재개 신호, 수신만) | 콘솔 기록 |
| `gameplayStop()` | `PokiSDK.gameplayStop()` | `SDK.game.gameplayStop()` | - | 콘솔 기록 |
| `adBreak('midgame')` | `PokiSDK.commercialBreak()` | `SDK.ad.requestAd('midgame', {adStarted, adFinished, adError})` | `gdsdk.showAd()` (터치·마우스 업 핸들러 안) + `SDK_GAME_PAUSE`/`SDK_GAME_START` | 1초 대기 후 `done` |
| `adBreak('rewarded')` | `PokiSDK.rewardedBreak()` | `SDK.ad.requestAd('rewarded', …)` | `showAd` 보상형 + `SDK_REWARDED_WATCH_COMPLETE` [보상형 상수 미확인] | `skipped` |
| `happyMoment()` | - | `SDK.game.happytime()` | - | 콘솔 기록 |
| 외부 링크 | `PokiSDK.openExternalLink(url)` 필수 (W2) | [미확인] | [미확인] | `window.open` 금지, 기록만 |

- 어댑터 공통 규칙
  - 같은 신호 연속 2회 무시 (Poki "SDK events should not fire twice in succession") [확인: 열람 W2]
  - `gameplayStart` 는 로드 시 금지, 첫 입력 시 (W2) [확인: 열람]
  - 광고 중 소리 무음 + 키보드 입력 차단 (W1·W5) [확인: 열람]
  - GD `showAd` = 사용자 입력 핸들러 안에서 호출 (모바일 동작 조건) [확인: 열람 W5] → "다음 판" 탭 핸들러에서 동기 호출
  - 광고 빈도 = 포털 제어, 자체 타이머 금지 (5부서 F16 인용 Poki·CG) [확인: 열람]

## 5. 생성 위치(빌드 시 vs 실행 시)와 결정성

### 5.1 결정 (팀장 고정)

| 구분 | 빌드 시 (채택) | 실행 시 (기각) |
|---|---|---|
| 생성 | `gen_boards.py` (Python 표준 라이브러리) 재사용 | 생성기 TS 이식 필요 (신규 코드 ↑) |
| 시간 | 재생성 166~276초 참고 크기 [확인: 열람 8팀 02 12.5·12.6] → 사용자 대기 0 | 기기에서 판당 생성 시간 = **m4 실측 대기 [미확인]** |
| 검증 | 출하 전 조건 재판정 위반 0 (8팀 T4) | 기기마다 결과 검증 불가 |
| 손 검수 | 가능 (8팀 02 9.3) | 불가 |
| 번들 | 팩 크기만큼 증가 (6.2 참고 크기) | 생성기 코드만큼 증가 |
| 오프라인 | 가능 | 가능 |

- 실행 시 = 검증·재생만: ① 스키마 ② `content_sha256` ③ 오늘 판 `paint(answer) = target` 재생 ④ `verifyBoard` 전수 재검 = 비용 m4 실측 대기 [미확인] → 실측 전 기본값 = 오늘 판 1개만 [제안]
- 판 수 상한: 연 365판 [확인: 실행 daily_2027 boards 365개]

### 5.2 파이프라인 단계·검증

| 순서 | 단계 | 입력 → 출력 | 실패 시 |
|:---:|---|---|---|
| 1 | 생성 | 시드·요일 사양 → v1 묶음 | 빌드 중단 |
| 2 | aha 계산 | v1 판 → `aha_color`·`aha_cells`·`aha_rule` (JS `ahaOf` = 정의 원본) | 빌드 중단 |
| 3 | 교차 검증 | Python `aha_color` ↔ JS `ahaOf` 일치 (8팀 T3) | 빌드 중단 |
| 4 | 조건 재판정 | 전 판 `verifyBoard().pass`, 요일 조건 위반 0 (8팀 T4) | 빌드 중단 |
| 5 | 스키마·의미 검사 | 3.2 스키마 + `target` 길이·`paint(answer)` | 빌드 중단 |
| 6 | 해시·고정 | 정렬된 직렬화 → `content_sha256`, 파일명에 앞 12자 | - |

### 5.3 결정성(시드) 보장

1) 난수 = 빌드 도구에만 존재. 실행 코드 L1 = 난수·시계 참조 0 (2.4 규칙 2)
2) 판 정체 = (`generator.version`, `seed`, `serial`) → 같은 입력 = 같은 판 (8팀 12.6 재실행 sha256 일치) [확인: 열람]
3) 재생성 재현 검사 = 같은 명령 2회 → 팩 sha256 동일이어야 출하
4) 일일 판 선택 = 기기 현지 날짜 `YYYY-MM-DD` → `date` 필드 조회 (난수 0). 날짜 규칙 = 5부서 6.3 [제안, 메인 확정 필요]
5) 팩 범위 밖 날짜(예: 2029-01-01) → 캠페인 순환 대체 + 안내 [제안]
6) 직렬화 결정성: 키 순서 고정 + 줄바꿈 LF + UTF-8 (해시 흔들림 방지)

## 6. 성능 예산

> 원칙: 외부 출처 상한 = [확인], 자체 목표 = m4 실측 대기 [미확인]. 출처 없는 수치 0

### 6.1 예산표

| 항목 | 외부 상한 (출처) | 우리 목표 | 측정 방법 | 상태 |
|---|---|---|---|:---:|
| 초기 다운로드 (Poki) | 첫 다운로드 ≤ 5MB, 전체 ≤ 8MB (W6) | m4 실측 대기 | 빌드 산출물 원본·gzip 바이트 (node `zlib`) | [미확인] |
| 초기 다운로드 (CrazyGames) | ≤ 50MB, 모바일 홈 노출 ≤ 20MB (W3) | 같음 | 같음 | [미확인] |
| 이탈 기준 로딩 | "로딩 10초 초과 시 다른 게임으로 이동" (Poki W2) | 10초 미만 (5부서 정합) | 아래 6.3 | [확인: 열람] 상한 |
| 첫 상호작용 (360px 저사양 Android) | 중급 모바일 + 느린 3G 에서 5초 이내 상호작용 (RAIL W7) | m4 실측 대기 | 실기기 또는 DevTools CPU 4× 감속 + 네트워크 제한 | [미확인] |
| 입력 응답 | 입력 처리 50ms, 전이 완료 100ms (RAIL W7) / INP 양호 ≤ 200ms (W8) | 같음 채택 [제안] | Performance 패널 이벤트 시간 | [미확인] 실측 |
| 프레임 | 프레임당 16ms, 스크립트 몫 10ms (RAIL W7) | 연출 중 10ms [제안] | Performance 패널 프레임 | [미확인] 실측 |
| 팩 검증 (실행 시) | - | m4 실측 대기 | `performance.now()` 전후 | [미확인] |
| 저장 크기 | localStorage 출처당 5MiB (W9) | 7.4 표 | `JSON.stringify` 길이 | [확인: 열람] 상한 |

### 6.2 참고 크기 (현행 파일, 빌드 산출물 아님)

| 파일 | 원본(B) | gzip -9(B) | 의미 |
|---|---:|---:|---|
| `engine/overpaint-engine.js` | 30,310 | 9,249 | 이식 대상 규칙 엔진 (주석 포함) |
| `engine/symbols.js` | 2,445 | 1,359 | 색각 기호 |
| 동결본 `overpaint-order-e00-712770.html` | 73,269 | 22,136 | E0-0 단일 HTML 전체 |
| 동결본 `chain-bloom-e00.html` | 17,503 | 6,599 | 대조군 단일 HTML |
| `boards/daily_2027.json` | 110,036 | 17,382 | 연 365판 (aha 필드 전) |
| `boards/daily_2028.json` | 110,347 | 17,459 | 같음 |
| `boards/campaign_v1.json` | 17,241 | 3,219 | 캠페인 60판 |

- 측정: node v24.11.1 `zlib.gzipSync(level 9)`, 2026-12-08 [확인: 실행]
- 해석 한계: 위 합 ≈ 77KB(gzip) 수준 = Poki 5MB 대비 여유 큼 [추정]. TS 빌드 산출 크기·포털 SDK 원격 스크립트 크기 = 미포함 → **m4 실측 대기 [미확인]**

### 6.3 로딩 10초 미만 정합 (5부서)

| 구간 | 소유 | 상한 배분 [제안] | 근거 |
|---|---|---:|---|
| 포털 페이지·포털 광고 전 화면 | 포털 | 측정 제외 | 5부서 01 F1 "포털 소관" [미확인: 포털 로딩 시간] |
| 번들 내려받기 | 우리 | m4 실측 대기 | - |
| 파싱·팩 검증·첫 그리기 | 우리 | m4 실측 대기 | - |
| SDK 초기화 | 포털 SDK | 3초에서 차단 → 오프라인 진행 | 5부서 02 L01 [확인: 열람] |
| 합계 (게임 파일 로드 시작 → 첫 입력 가능) | - | **< 10초** | Poki W2 + 5부서 `err.load.slow` 10초 타이머 [확인: 열람, 5부서 표기 "기준값 미확인"] |

- 판 윤곽 즉시 그림(L0) → 체감 대기 단축 (5부서 01 F1 [제안]) → 렌더러가 팩 검증 전 빈 격자 먼저 그림
- CG 외부 호스팅 파일 = 게임 시작까지 ≤ 20초 (W3) → 10초 목표가 더 엄격, 충돌 0

## 7. 오프라인·저장

### 7.1 오프라인

- 판·문자열·소리 전부 번들 내장 (소리 = 합성, 파일 0) → 네트워크 없이 플레이 가능
- Poki 기본 정책: 외부 요청 전부 차단, 글꼴·자산·라이브러리 번들 포함 요구 (W2) [확인: 열람] → 웹 글꼴 원격 로드 0, 시스템 글꼴
- 서비스 워커 = 포털 iframe 안 동작 [미확인] → 포털 빌드 미사용, 9장 PWA 경로에서만

### 7.2 localStorage 키 표 [제안, 5부서 01 6.1 구조 정합]

| 키 | 값 | 갱신 | 비고 |
|---|---|---|---|
| `overpaint-plus` | 저장 전체 JSON 1개 (아래 필드) | 행동마다 | 단일 키 = 원자적 덮어쓰기 |
| `.v` | 저장 스키마 버전 (정수, 현재 2) | 이전 시 | 7.3 |
| `.pack` | 팩 `content_sha256` 앞 12자 (모드별) | 팩 교체 시 | 동결본 `sig` 계승 |
| `.cur` | 캠페인 현재 판 id | 판 이동 | - |
| `.games[id]` | `PlayState` (2.5) | 낙하·되감기·재도전 | 진행 중 판만 |
| `.results[id]` | 첫 시도 라벨 + 별 | 첫 종료 | 별 저장 여부 = 5부서·8팀 [미확인] |
| `.daily` | `{date, id, done}` | 일일 판 행동 | - |
| `.streak` | `{count, lastDate}` | 일일 판 성공 | - |
| `.settings` | 소리·움직임·언어·목표판 크게 | 설정 변경 | - |
| `.tutorial` | 입문 완료 판 수 0~3 | 입문 판 끝 | - |
| `.chain` | 대조 모드 결과 (덧칠과 분리) | 대조 모드 행동 | - |
| `overpaint-plus-broken` | 손상 원문 1개 | 손상 감지 | 최신 1개만 유지 |

- 5부서 제안 키 `overpaint-plus-v1` ↔ 이 문서 `overpaint-plus` + `.v`: 버전을 키 이름이 아닌 필드로 → 이전 시 키 1개 유지 [제안, 5부서 합의 필요]
- 동결본 키 `overpaint-proto-v1` (`v` 2·`sig`) [확인: 열람 8팀 01 1장·5부서 01 6.1]

### 7.3 스키마 버전·이전

| 저장 버전 | 출처 | 이전 처리 |
|---|---|---|
| 없음 / 손상 | - | 7.4 손상 복구 |
| 1 (프로토 `overpaint-proto-v1`) | 동결본 | 판 목록 다름 → 기록 버림 + 안내 (동결본 규칙 계승), 설정만 이전 [제안] |
| 2 (현재) | 이 문서 | 그대로 |
| 3 이상 | 미래 판본 | 하위 판본이 읽으면 손상 처리 대신 "새 판본 기록" 보관 후 읽기 전용 [제안] |

- 이전 함수 = `migrate_n_to_n+1` 연쇄, 각 단계 순수 함수 + 테스트 벡터 [제안]
- 팩 해시 불일치(팩 교체): `games` 진행 중 판만 폐기, `results`·`streak`·`settings` 유지 [제안]

### 7.4 손상 복구·용량·포털 iframe 제약

| 상황 | 감지 | 처리 | 근거 |
|---|---|---|---|
| JSON 파싱 실패·필드 누락 | `read()` 검증 | 원문 → `overpaint-plus-broken`, 새 저장, L18 안내 | 5부서 E2 [확인: 열람] |
| 저장 예외 (사생활 모드·용량 초과) | `setItem` `try/catch` | 메모리 진행 + L17 1회 | Poki "시크릿 모드는 localStorage 제한 → try/catch" (W2) [확인: 열람] |
| 용량 한도 | `QuotaExceededError` | 같음 | localStorage 출처당 5MiB (W9) [확인: 열람] |
| Safari 7일 삭제 | 복구 불가 | 사용자 고지 없음, 처음부터 [제안] | 추적 방지 켜짐 + 7일 상호작용 없음 → 스크립트 생성 데이터 삭제 (W9) [확인: 열람] |
| Safari 교차 출처 iframe 할당량 | 위 예외 경로 | 같음 | 부모의 약 1/10 (W9) [확인: 열람] |
| 저장소 분할 (iframe) | 해당 없음 | 포털 사이트별로 기록 분리 = 정상 동작으로 간주 | Chrome 115+ iframe localStorage 를 최상위 사이트 기준 분할 (W10) [확인: 열람] |
| 포털 클라우드 저장 | - | CG `Data` 모듈 존재만 확인, 사용 = 보류 [미확인: 상세 미열람] | W3 [확인: 열람] |

- 저장 크기 추정: 진행 상태 1판 = 방울 6개 수준 JSON [추정], 연 365판 결과 라벨 누적 = 5MiB 대비 미미 [추정] → 실측 m4 대기 [미확인]

## 8. 보안·개인정보

### 8.1 3팀 결정 6·7 대응표

| 3팀 결정 | 내용 | 아키텍처 대응 | 확인 |
|---|---|---|:---:|
| 6 | 한국 첫 화면 동의 0개, 포털 경로 = 포털 SDK 동의 기준 | 게임 자체 동의 창·쿠키 0, 동의 UI = 포털 SDK 소관 | [확인: 열람 3팀 `_summary.md` 결정 6] |
| 7 | 일반 대상, 비개인화 기본, 아동 지향 연출 금지 | 광고 개인화 신호 게임에서 전달 0, 식별자 생성 0 | [확인: 열람 결정 7] |
| (결정 8 폐기) | 순위표·닉네임 없음 | 자유 입력 필드 0 | [확인: 열람] |

### 8.2 개인정보 0 설계

| 항목 | 처리 | 상태 |
|---|---|:---:|
| 계정·로그인 | 없음 | [제안] |
| 기기 ID·난수 ID | 만들지 않음 | [제안] |
| 자체 분석·원격 로깅 | 0 (외부 요청 0) | [제안] |
| 저장 | 기기 localStorage 만, 전송 0 | [제안] |
| 오류 보고 | 화면 표시만, 전송 0 | [제안] |
| 광고 식별자·동의 | 포털 SDK 처리, 게임 접근 0. GD `SDK_GDPR_*` 이벤트 = 수신만, 저장 0 (W5) | [제안] |
| 외부 링크 | Poki = `openExternalLink` 경유 + 외부 링크 시 게임 내 처리방침 UI 필요 (W2) → 외부 링크 0 기본 | [확인: 열람] 규칙 |

### 8.3 데이터 흐름도

```mermaid
flowchart LR
  U([사용자 입력]) --> G[게임 상태 기계]
  G --> S[(localStorage 기기 안)]
  G --> R[화면·소리]
  G --> P[PortalPort 신호: 로딩·플레이·광고]
  P --> X([포털 SDK 원격 스크립트])
  X -.->|광고·동의 처리 = 포털 책임| X
```

- 게임 → 포털 전달 데이터 = 신호 이름만 (개인정보 0). 포털 SDK 내부 수집 = 포털 처리방침 소관 [추정]

### 8.4 SDK 원격 스크립트 승인 (전략 7장 #4)

1) 근거: 포털 SDK = 원격 스크립트 로드 → CLAUDE.md 4장 "설치·다운로드·외부 연결" 해당 가능 → 8팀 SDK 구현 전 승인 필수 (9팀 03 7장 #4, G2 착수 전, 메인 → 사용자) [확인: 열람]
2) 승인 전: 로컬 목 어댑터만 빌드·테스트. 원격 스크립트 URL은 문서 기재만, 로드 0회
3) 승인 후: 포털 빌드 1종에 그 포털 스크립트 1개만 (`<script>` 1줄, 셸에서 주입)
4) 공식 스크립트 주소 (기재만, 로드 안 함)
   - Poki: `https://game-cdn.poki.com/scripts/v2/poki-sdk.js` (W1) [확인: 열람]
   - GD: `https://html5.api.gamedistribution.com/main.min.js` (W5) [확인: 열람]
   - CG 일반 HTML5: [미확인: 이번 열람 페이지에 없음]
5) 무결성: 포털 SDK = 포털이 갱신하는 원격 파일 → SRI 해시 고정 불가 [추정] → 신뢰 경계를 "포털 페이지 전체"로 둠

| 보안 항목 | 설계 |
|---|---|
| 런타임 의존성 | 0개 (공급망 공격면 = 포털 SDK 1개뿐) |
| `eval`·`new Function`·`innerHTML` 에 외부 값 | 금지 (팩·문자열 = 번들 내장 상수) |
| 팩 변조 | `content_sha256` 검사 → 실패 시 오류 상태 |
| 빌드 도구 설치 | TypeScript 컴파일러·번들러 = 개발 의존성 필요 지점 → 설치 = 사용자 승인 사항, 이번 작업 설치 0 [미확인: 도구 선정 = m3 ADR·m5] |

## 9. 앱 경로 (보류)

> 상태: **앱·iOS 보류** (`baseline-values.md` 1장 사업 모델, D2). 아래 = 재개 시 판단 자료만, 착수 0

### 9.1 경로 비교

| 경로 | 코드 재사용 | 스토어 | 4.2 위험 | 비용 | 판정 |
|---|---|---|---|---|:---:|
| A PWA (자체 호스팅 + 매니페스트) | 100% | 없음 | 해당 없음 | 도메인 = 기준값 내 | 조건부 |
| B Android TWA | 웹 100% + 껍데기 | Google Play | 해당 없음 (Apple 조항) | Play 등록비 [미확인] | 1순위 |
| C iOS·Android 웹뷰 래퍼 | 웹 + 브리지 | App Store·Play | **높음** | Apple 연 99 USD [미확인: 3팀 03 4.2 #1 기재, 이번 미열람] | 조건부 |
| D 네이티브 재작성 | 규칙 명세만 | 둘 다 | 낮음 | 개발 h 큼 | 기각 |

- A 조건: Poki 채택 시 웹 독점 범위 = "웹 전체(Steam·앱 제외)" (9팀 03 6장 #10) [확인: 열람] → **자체 호스팅 PWA = 독점 충돌 가능** → Poki 거절 경로에서만
- A 근거: iOS 16.4 부터 홈 화면 웹앱(매니페스트 `display: standalone`/`fullscreen`)에 웹 푸시 지원 (W11) [확인: 열람]
- B 근거: TWA = 웹앱 콘텐츠를 안드로이드 앱에서 열기, Digital Asset Links 로 동일 개발자 검증 (W12) [확인: 열람]. Play 게시 가능 여부 = 그 페이지에 기재 없음 [미확인]
- C 비용: Apple 연 99 USD > 현금 상한 2027-08-31까지 ≤ 80.15 USD (`baseline-values.md` 3장) → **현 상한으로 불가**

### 9.2 iOS 4.2 거절 위험과 대응 조건

- 조항: "재포장된 웹사이트를 넘는 기능·콘텐츠·UI 필요", 4.2.2 "웹 클리핑·링크 모음 앱 금지" (W13) [확인: 열람]
- 3팀 설계 영향: 오프라인·네이티브 결제·알림·햅틱, 판 데이터 내장 (3팀 03 4.2 표) [확인: 열람]

| # | 대응 조건 (전부 충족 시에만 C 경로 제출) | 이 아키텍처 준비도 |
|:---:|---|---|
| 1 | 원격 URL 로드 0, 전 판·자산 앱 내장 | 충족 (팩 내장, 7.1) |
| 2 | 완전 오프라인 플레이 | 충족 (외부 요청 0) |
| 3 | 네이티브 기능 1개 이상 (햅틱·로컬 알림·위젯 중) | 미충족 → 포트 추가(`HapticPort`)로 대응 [제안] |
| 4 | 웹 포털판과 구별되는 콘텐츠 (예: 연도 팩 전체·캠페인) | [미확인] 4·5부서 |
| 5 | 개인정보 매니페스트·연령 등급 설문 (3팀 03 4.2 iOS 요건 #5·#6) | 미착수 |
| 6 | 현금 상한 재설정 (메인) | 미충족 (9.1 C 비용) |

- 아키텍처 영향: 포트 계층 덕에 래퍼 추가 = `PortalPort` 대신 `StorePort`(광고·결제 없음 기본) + `HapticPort` 어댑터만 추가, L1·L2 변경 0 [제안]

## 10. 미확인·위험

| # | 항목 | 영향 | 해소 경로 |
|:---:|---|---|---|
| 1 | 번들 크기·첫 상호작용·팩 검증 시간 실측 0 | 6장 목표 공란 | m4 스파이크 |
| 2 | CG 일반 HTML5 SDK 스크립트 주소 | 어댑터 `init` 미정 | CG 문서 재열람 (승인 전 로드 금지) |
| 3 | GD 보상형 `showAd` 인자·상수 | 보상형 미사용이면 무영향 | GD 보상형 문서 열람 |
| 4 | 광고 응답 시간 초과 값 | 4.2 #10 | 포털 문서·5부서 |
| 5 | "연쇄 번짐" 규칙 명세 (8팀 문서 없음, 동결본만) | `ChainRules` 상세 | 8팀 명세 요청 |
| 6 | 저장 키 이름 (`overpaint-plus` vs 5부서 `overpaint-plus-v1`) | 이전 로직 | 5부서 합의 |
| 7 | 별 저장 여부 | `results` 필드 | 5부서·8팀 |
| 8 | 빌드 도구(TS 컴파일러·번들러) 설치 | 설치 = 승인 사항 | m3 ADR → 메인 → 사용자 |
| 9 | Safari 7일 삭제로 연속 기록 소실 | 일일 판 리텐션 | 수용 (서버 없음 원칙) [제안] |
| 10 | 자동재생 정책 원문 미열람 | 오디오 `unlock` 시점 | 문서 열람 |

## 11. 자가 점검 (체크리스트 A1~A8, C1~C4)

| # | 5점 기준 | 이 문서 위치 | 자가 판정 |
|:---:|---|---|:---:|
| A1 | 9모듈 + 단방향 규칙 + 공개 인터페이스 | 2.1~2.5 | 충족 |
| A2 | JSON Schema + 기존 필드 대응 + 버전 필드 | 3.2·3.3 | 충족 |
| A3 | 상태도 + 전이 조건 + gameplayStart/Stop 매핑 | 4.1~4.3 | 충족 |
| A4 | (m4 주 채점) 결정 + 실측 + 결정성 | 5장 (실측 = m4 대기) | 부분 |
| A5 | 수치 + 출처 + 측정 방법 + 10초 정합 | 6장 (자체 수치 m4 대기) | 부분 |
| A6 | 키·버전·이전·용량·iframe 제약 | 7장 | 충족 |
| A7 | 결정 6·7 대응표 + 데이터 흐름 + SDK 승인 | 8장 | 충족 |
| A8 | 경로 2개 이상 비교 + 4.2 대응 조건 + D2 보류 | 9장 | 충족 |
| C1 | 기준값 충돌 0, `baseline-values.md` 키 인용 | 부록 B | 충족 |
| C2 | [확인]/[미확인] + 수치 출처 | 전 장, 부록 A | 충족 |
| C4 | 설치·다운로드·계정·커넥터 0, 의존성 지점 [미확인] | 8.4 표, 10장 #8 | 충족 |

- 이번 작업 보안 기록: 설치 0, 다운로드 0, 계정 생성 0, 커넥터 0, 원격 SDK 로드 0. 웹 열람 = 읽기만 14건(부록 A). 열람 문서 속 지시문 실행 0

## 부록 A. 출처 (열람일 2026-12-08)

| # | 출처 | 사용 위치 | 확인 |
|:---:|---|---|:---:|
| W1 | https://developers.poki.com/guide/sdk-html5 | 4.3, 8.4 | [확인: 열람] |
| W2 | https://developers.poki.com/guide/requirements-quality | 4.3, 6.1, 7.1, 7.4, 8.2 | [확인: 열람] |
| W3 | https://docs.crazygames.com/requirements/technical/ | 6.1, 6.3, 7.4 | [확인: 열람] |
| W4 | https://docs.crazygames.com/sdk/game/ , https://docs.crazygames.com/sdk/video-ads/ | 4.3 | [확인: 열람] |
| W5 | https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation | 4.3, 8.2, 8.4 | [확인: 열람] |
| W6 | https://developers.poki.com/guide/web-game-engines ("첫 다운로드 5MB, 전체 8MB 이하") | 6.1 | [확인: 열람] |
| W7 | https://web.dev/articles/rail | 6.1 | [확인: 열람] |
| W8 | https://web.dev/articles/defining-core-web-vitals-thresholds (INP ≤ 200ms) | 6.1 | [확인: 검색 결과 요약, 본문 미열람] |
| W9 | https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria | 6.1, 7.4 | [확인: 열람] |
| W10 | https://privacysandbox.google.com/cookies/storage-partitioning | 7.4 | [확인: 열람] |
| W11 | https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/ | 9.1 | [확인: 열람] |
| W12 | https://developer.chrome.com/docs/android/trusted-web-activity | 9.1 | [확인: 열람] |
| W13 | https://developer.apple.com/app-store/review/guidelines/ (4.2·4.2.2) | 9.2 | [확인: 열람] |
| W14 | Poki 첫 다운로드 8MB 목표 (요구 사항 구판, 검색 결과) | 참고만, 6.1 미사용 | [미확인: 현행 페이지에 수치 없음] |

| 내부 자료 | 사용 위치 |
|---|---|
| `docs/80_gameplay/01_core-rules-spec.md` 1·2·3·11·12장 | 2.5, 2.6, 4.1 |
| `docs/80_gameplay/02_generator-and-difficulty.md` 12장 | 3.1, 3.3, 5장 |
| `docs/80_gameplay/prototypes/engine/overpaint-engine.js` (686줄) | 2.5, 6.2 |
| `docs/80_gameplay/boards/*.json` (node 필드 추출) | 3.3, 6.2 |
| `docs/10_idea/fun-audit/samples/frozen/chain-bloom-e00.html` 92~99행 | 2.5, 3.2 |
| `docs/50_uiux/lead-1/members/01_user-flows.md` F1·F16·6·7장, `02_screen-spec.md` 1.2 | 4장, 6.3, 7장 |
| `docs/85_strategy/03_strategy-verdict.md` 6·7장 | 8.4, 9.1 |
| `docs/30_legal/_summary.md` 결정 6·7, `03_distribution-compliance.md` 4.2 | 8.1, 9장 |

## 부록 B. 기준값 인용표 (`baseline-values.md`)

| 키 (장) | 값 | 이 문서 사용 |
|---|---|---|
| 1장 사업 모델 (D2) | 웹 포털 = Poki → 거절 시 CrazyGames + GameDistribution, 자체 AdSense 금지, 앱·iOS 보류 | 1장 #6, 4.3, 9장 |
| 1장 게임 (D4) | 덧칠 순서+ 잠정 채택 / 연쇄 번짐 = 대조군 | 2.1, 3.2 |
| 1장 색 규칙 | 색당 위치 1개 | 3.2 `k` ≤ 6·색 enum |
| 1장 구현 착수 조건 (D6) | E0-0 통과 후 | 머리 주의 |
| 2장 일정 | G2 40 h (2027-01-04 ~ 2027-03-29), 합계 88 h, Poki 제출 2027-03-30 | 구현 착수·SDK 승인 시점 (8.4 = G2 착수 전) |
| 3장 현금 상한 (D8) | 2027-08-31까지 ≤ 80.15 USD | 9.1 C 비용 |
| 4장 생성 조건 | 월·화 5×5·방울 5, 월~목 need ≥ 1, 금~일 결정적 1회 + 찍기 ≥ 3 | 3.2 `generator.criteria`, 5.2 #4 |
| 4장 8팀 테스트 | 157 통과 / 0 실패 | 1장 #3 (재사용 대상) |
| 5장 E0-0 자극물 (D9) | 덧칠 712770cedb8e, 연쇄 번짐 375e3b32c8c7 | 6.2 참고 크기 대상 파일 |

- 충돌 검사: 위 값과 다른 값 0건 (팀 간 직접 인용 = 5부서 화면·흐름 구조, 3팀 결정 번호, 9팀 실행 목록 번호 = 수치 아님)
