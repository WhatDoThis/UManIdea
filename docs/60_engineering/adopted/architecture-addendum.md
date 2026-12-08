# 덧칠 순서+ 아키텍처 보완본 (기준안 = 2안 재판정)

> 구분: **보완본 (기준안 = 2안 재판정)** / 통합 본문 = `lead-1/architecture.md` (결정별 출처 = `_adoption.md` 2장)
> 결론: 통합 본문 결정 10개 유지 (#7 동결본 범위 = 메인 결정 MD5, 정정: 구 기호 M5 → MD5), 이 문서 9개 장이 **추가·우선** 적용 (충돌 시 이 문서 우선) ※ 예외: **형·시그니처 = 본문 2.5 우선** (이 문서 TS 블록 = 2.5 형 이름만 사용)
> 검수 3회차 정정 (2026-12-08): 머리 96점 → 98점, 2.1 ② false 포털 = 문구 표시, 3장 Command·Frame 형 = 본문 2.5 이관, 7.2 SDK 로드·init 행·최악값 재판정·배수 근거 1개·B1 경보값, 메인 결정 기호 M5 → MD5
> 검수 2회차 (2026-12-08): 3장 `hitTest` = `HitTarget`·`selectVM` = `PlayState | ChainState`, 2.2 CSP ↔ B5 예외, 5.5 담당 = 1팀 + 8팀, 6장 #4 폐기 (`aha_rule` 1종 = 본문 2.5.1), 7.2 실행분 가정치·측정 담당 추가
> 검수 1회차 (2026-12-08): 2.2 CSP = 포함 어댑터 출처만, 4.2 = 본문 4.1 로 통합, 5장 = mode 분기 스키마 전문·검증 실행·`tap`·aha 위치·명세 담당, 6장 = 오류 13건 전수 / 재판정 기준안 = 팀장 2 98점 (`_adoption.md` 1·2장) (정정: 구 96점 → 98점, 검수 3회차 Q14)
> 병합 출처: 팀장 2 (D13·법률·렌더 계약·상태 기계·연쇄 번짐 스키마·백엔드·분석), 팀장 3 (코어 오류 계약·KB 할당·첫 상호작용 산식·저장 쿼터 4단계)
> 작성: 설계 부서장, 2026-12-08 / 기준: `baseline-values.md` v3 / 코드 착수 = E0-0 통과 + IP-08 완료 후 (D6·D12-9)

## 목차

1. D13 설계 제약 대응
2. 법률 조건·CSP·미성년
3. 렌더 계약 (순수 view + Canvas 실행기 1곳)
4. 상태 기계 보완 (판 표시·재개·첫 판 광고)
5. 판 묶음 스키마 v2 (mode 분기·연쇄 번짐)
6. 코어 오류·국면·이벤트 코드 계약
7. 성능 예산 보완 (KB 할당·첫 상호작용 산식)
8. 저장 쿼터 초과 처리
9. 백엔드 0·분석

## 1. D13 설계 제약 대응 (출처: 팀장 2 9.4)

| 제약 (`baseline-values.md` 6장, D13-2) | 설계 대응 | 검증 |
|---|---|---|
| 빌드 총용량 < 10 MB (등급분류 기타 구분) | 초기 ≤ 100 KB gzip, 전체 원본 ≤ 1 MB (채택안 6장) | 빌드 B7 (비압축 합계, 단위 [미확인] → 비압축 적용) |
| 대전·실시간 네트워크 기능 0 | 멀티플레이·순위표·동기화 모듈 0 (구성도 2.2) | 구성도 검사 |
| 자체 서버 통신 0 | `fetch`·`XMLHttpRequest`·`WebSocket`·`RTCPeerConnection`·`sendBeacon` = 포털 어댑터 밖 0건, 팩 = 번들 내장 | 빌드 B8 문자열 검사 |
| 개인정보 자체 수집 0, 저장 = localStorage | 채택안 8.2 유지 | 저장 키 검사 (T5) |

- 포털 SDK 통신 = 포털 운영 통신 → "비네트워크" 해석 = 3팀 확인 [미확인]

## 2. 법률 조건·CSP·미성년 (출처: 팀장 2 9.2·9.3, 팀장 3 9.2·9.3)

### 2.1 3팀 결정 6 조건 ①~④

| 조건 (`30_legal/02` 6.3) | 설계 대응 | 상태 |
|---|---|:---:|
| ① 첫 판 완료 전 광고·분석 SDK 미초기화 | mock 빌드 = SDK 0 → 충족 / 포털 = 결정 6 후단 "포털 SDK 동의 기준" 적용 [추정] | 3팀 확인 |
| ② 처리방침 링크 1탭 상시 | 설정 화면 링크 1개, 포털 = `openExternalLink` 경유, false 포털·mock = 링크 숨김 대신 처리방침 주소 문구 표시 (ADR-004 95행, 본문 8.2, 검수 3회차) | 설계 / 정합 = 3팀 확인 대기 [미확인] |
| ③ 일반 대상 유지 | 아동 지향 연출·문구 금지 → 4·5부서 점검 항목 | 인계 |
| ④ 국외 이전 5항목 고지 | 처리방침 문서 (3팀) | 인계 |

- 충돌: Poki = 로드 시 `PokiSDK.init()` [확인: https://developers.poki.com/guide/sdk-html5] ↔ ① 문자 그대로 → 3팀 판정 (기한 2027-01-04)

### 2.2 CSP 초안 (자체 주소·mock 빌드, `<meta>`)

```text
default-src 'self'; script-src 'self' 'sha256-<인라인 번들 해시>' <B5 허용 목록 중 동결본 포함 어댑터 출처>;
connect-src 'self' <같은 출처>; img-src 'self' data:;
style-src 'self' 'unsafe-inline'; font-src 'self'; object-src 'none';
base-uri 'none'; form-action 'none'
```

- 단일 번들 인라인(채택안 빌드 5단계) → `script-src` 에 해시 1개 추가 [제안] (빌드 시 sha256 계산)
- `frame-ancestors` = `<meta>` 적용 불가 → 포털 헤더 소관 [추정]
- 포털 SDK 출처 = `build-and-deploy.md` 3장 B5 허용 목록 (공식 문서 값 [확인: 2026-12-08 열람]) 중 동결본에 포함된 어댑터 것만 → 안 B = `https://game-cdn.poki.com` 1개 / 안 A = 3개
- 정적 meta 1개 = 판별 결과와 무관하게 같은 값 (판별 = 어느 출처를 실제 주입할지 선택만)
- 빌드 B5 정합 (검수 2회차): meta 의 출처 문자열 = B5 예외 행 "셸 CSP meta" (`build-and-deploy.md` 3.1 #6) 로 허용, origin 만·포함 어댑터 수와 같은 개수
- 위험: SDK 가 광고 도메인을 추가 호출 → `connect-src` 차단 → 2027-02-15 Inspector 검증에서 CSP 위반 0 확인 (ADR-004 8장 #7)

### 2.3 미성년·대상 연령

| 항목 | 설계 | 근거 |
|---|---|---|
| 대상 | 일반 대상, 비개인화 기본, 아동 지향 연출 금지 | 3팀 결정 7 |
| CG 연령 | 13세 이상 대상, PEGI 12 준수 | https://docs.crazygames.com/requirements/intro/ [확인: 팀장 2 열람] |
| 자유 입력·채팅·결제 | 0 | 결정 8 폐기, D2 |
| 공유 | 클립보드 텍스트만, 전송 0 | 채택안 8.2 |

## 3. 렌더 계약 (출처: 팀장 2 3.1, 채택안 `RenderPort` 구체화)

- 결정: `RenderPort.draw(view)` 내부 = 순수 계산 3함수 + Canvas 실행기 1곳
- 효과: 화면 배치·히트 테스트·연출 순서 = node 테스트 대상 (엔진·DOM 없이)

```ts
// L2 view/ — 순수 (DOM·Canvas·시계 0)
// 형 = 본문 2.5 (Board·ChainBoard·PlayState·ChainState·UiState·ViewModel·Layout·HitTarget·ClearMoment)
selectVM(board: Board | ChainBoard, st: PlayState | ChainState, ui: UiState): ViewModel   // ui.mode 로 분기
layout(vm: ViewModel, vp: { w: number; h: number; dpr: number }): Layout
// 검수 3회차: 아래 함수·형의 원본 = 본문 2.5 "L2 game/view" 블록 (본문 2.5 이관), 이 블록 = 사본
render(vm: ViewModel, vp): Command[]                  // 멱등 → 스냅샷 대상
hitTest(L: Layout, x: number, y: number): HitTarget   // 검수 2회차: 구 { r, c } | { ui } | null 폐기
seqClear(vm, vp, m: ClearMoment, reducedMotion: boolean): Frame[]
// type Command·Frame = 본문 2.5 이관 (검수 3회차 Q2 5, 구 정의 위치 = 이 줄)
// L3 ports/render/canvas2d — 실행기 (유일 Canvas 참조)
exec(ctx: CanvasRenderingContext2D, cmds: Command[]): void
play(frames: Frame[]): Promise<void>                // 취소 = cancelFx()
```

- `RenderPort.hit(px, py)` = `hitTest(현재 Layout, …)` 위임 → 그린 결과가 아니라 같은 배치로 판정
- 팀장 2 스파이크 원형 반환 `{ r, c } | { ui }` → `HitTarget` 대응: `{r,c}` = `{kind:'cell', r, c}`, `{ui}` = `{kind:'ui', id}`, 칩 = `{kind:'chip', color}` 추가 (RD1)
- `text` 명령 = i18n 키만 받음 (문자열 조립 = i18n 모듈)
- 실증: 팀장 2 스파이크 365판 360×640 멱등 실패 0·히트 30,807회 실패 0·최소 칸 56px [확인: 부서장 재실행, 원문 `lead-1/spike/out-lead2-render-contract.txt`], 채택안 스케치 칸 66px (배치식 차이 = 여백 가정 차이, 5부서 값 확정 후 재측정)

## 4. 상태 기계 보완 (출처: 팀장 2 6.1~6.3)

### 4.1 추가 상태·규칙

| # | 규칙 | 채택안 대비 |
|:---:|---|---|
| 1 | `플레이` 앞에 `판표시`(입력 대기) 상태 추가: 판·목표판·칩 표시, 게임 시간 0 | 전이 5·11·13 의 "첫 입력" 을 상태로 명시 |
| 2 | `일시정지 → 판표시` (SDK 0), `gameplayStart` = 재개 후 첫 판 조작 입력 | 전이 13 구체화 |
| 3 | 첫 판 조작 입력 = 칸 놓기(`drop`) + 힌트, 메뉴·설정·크게 보기·소리 = 아님 | 신규 |
| 4 | 첫 입력 처리 순서: ① `gameplayStart()` ② 코어 `apply` ③ 그리기 | 신규 |
| 5 | 가드 플래그 `sdkPlaying`: start = 거짓일 때만, stop = 참일 때만 | 채택안 "연속 2회 무시" 를 어댑터 공통 래퍼 `src/ports/portal/guard.ts` 1곳에서 강제 (검수 3회차 정정: 구 "셸에서도 강제" ↔ ADR-004 E2 구현 위치 1곳 확정 충돌 → 셸 중복 구현 0) |
| 6 | 첫 판 클리어 전 광고 0 (CG "시작 직후 광고 금지", 법률 ① 정합) | 채택안 "입문 중 0" 확장 |
| 7 | 메뉴 → 플레이 중이면 `gameplayStop`, 판표시면 SDK 0 | 신규 (본문 4.2 전이 12·22·23) |

### 4.2 상태도 (통합 완료)

- 검수 1회차: 이 장의 부분 그림 + 누락 전이 3종(결과시트 → 메뉴, 실패시트 → 정답보기·메뉴, 오류 → 메뉴) = `lead-1/architecture.md` 4.1 통합 상태도 1개로 대체
- 전이 조건 = 같은 문서 4.2 (전이 1~23, 검수 2회차 18~23 추가)

## 5. 판 묶음 스키마 v2 (mode 분기, 출처: 팀장 2 4.4 `bloomBoard` + 검수 1회차 재구성)

### 5.1 변경 요점

- 채택 당시 `ChainBoard.goal`·`tip` (문자열) → **`goal_key`·`tip_key` (i18n 키, 형식 `chain.goal.B01`)**: V9 "팩 화면 문자열 0" 정합
- 구 결합 방식 (최상위 `boards.items = board` + `if/then` 으로 chainBoard 추가) = 2020-12 applicator 누적 → chain 팩 항상 불합격 → **최상위에 항목 스키마를 두지 않고 `if mode = overpaint / else chain` 분기**로 재구성
- 샘플 규칙 [확인: 열람 `10_idea/fun-audit/samples/frozen/chain-bloom-e00.html` 74~79행]: 탭(K) = 십자, 알 R 십자·B 가로 2·Y 세로 2·G 대각 1, 시도 3회

### 5.2 스키마 전문 (`lead-1/spike/overpaint-pack-v2.schema.json` 과 같은 내용)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "overpaint-pack-v2.schema.json",
  "title": "덧칠 순서+ 판 묶음 v2 (mode 분기)",
  "type": "object",
  "required": ["format", "schema_version", "mode", "kind", "content_sha256", "boards"],
  "properties": {
    "format": { "enum": ["overpaint-boards-v1"] },
    "schema_version": { "const": 2 },
    "mode": { "enum": ["overpaint", "chain"] },
    "content_sha256": { "type": "string", "pattern": "^[0-9a-f]{64}$" },
    "boards": { "type": "array", "minItems": 1 }
  },
  "if": { "properties": { "mode": { "const": "overpaint" } }, "required": ["mode"] },
  "then": { "$ref": "#/$defs/overpaintPack" },
  "else": { "$ref": "#/$defs/chainPack" },
  "$defs": {
    "overpaintPack": {
      "required": ["kind", "colors", "blank", "shape", "generator"],
      "properties": {
        "kind": { "enum": ["daily", "campaign", "tutorial"] },
        "year": { "type": "integer", "minimum": 2027 },
        "colors": { "const": "RBYGPO" },
        "blank": { "const": "." },
        "shape": { "enum": ["cross"] },
        "answer_format": { "type": "string" },
        "generator": {
          "type": "object", "required": ["tool", "version", "criteria"],
          "properties": { "tool": { "type": "string" }, "version": { "type": "string" }, "criteria": { "type": "string" } }
        },
        "boards": { "items": { "$ref": "#/$defs/board" } }
      }
    },
    "chainPack": {
      "required": ["kind", "colors", "shape"],
      "properties": {
        "kind": { "const": "chain" },
        "colors": { "const": "RBYG" },
        "shape": { "const": "per_color" },
        "generator": {
          "type": "object", "required": ["tool", "version"],
          "properties": { "tool": { "const": "hand" }, "version": { "type": "string" } }
        },
        "boards": { "maxItems": 12, "items": { "$ref": "#/$defs/chainBoard" } }
      }
    },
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
    },
    "chainBoard": {
      "type": "object",
      "required": ["id", "n", "blobs", "tries", "tap", "m", "goal_key", "tip_key"],
      "properties": {
        "id": { "type": "string", "pattern": "^B\\d{2}$" },
        "n": { "const": 6 },
        "blobs": { "type": "array", "minItems": 1, "maxItems": 12,
          "items": { "type": "array", "minItems": 3, "prefixItems": [
            { "type": "integer", "minimum": 0, "maximum": 5 },
            { "type": "integer", "minimum": 0, "maximum": 5 },
            { "enum": ["R", "B", "Y", "G"] } ], "items": false } },
        "tries": { "type": "integer", "minimum": 1, "maximum": 3 },
        "tap": { "type": "array", "minItems": 2, "prefixItems": [
            { "type": "integer", "minimum": 0, "maximum": 5 },
            { "type": "integer", "minimum": 0, "maximum": 5 } ], "items": false },
        "m": { "type": "object", "required": ["chain_len", "solutions"],
          "properties": { "chain_len": { "type": "integer", "minimum": 1 },
                          "solutions": { "type": "integer", "minimum": 1 } } },
        "goal_key": { "type": "string", "pattern": "^chain\\.goal\\.B\\d{2}$" },
        "tip_key": { "type": "string", "pattern": "^chain\\.tip\\.B\\d{2}$" }
      }
    }
  }
}
```

### 5.3 검증 실행 (chain 팩 1개 + overpaint 팩 1개) [확인: 실행 2026-12-08, node v24.11.1]

- 명령: `node docs/60_engineering/lead-1/spike/schema-check.cjs` (작업 폴더 `C:\Project\UmanIdea`) → 원문 `lead-1/spike/out-schema-check.txt`
- 검증기 = draft 2020-12 하위 집합 직접 구현 (설치 0, 사용 키워드만 지원, `format` = 주석)

| 시험 | 입력 | 기대 | 결과 |
|---|---|:---:|:---:|
| SC1 | chain 팩 6판 (동결본 STAGES 92~99행) | 통과 | PASS |
| SC2 | overpaint 팩 3판 (`daily_2027.json` 앞 3판 + 엔진 `ahaOf`) | 통과 | PASS |
| SC3 | chain 팩 `mode` = overpaint | 불합격 | PASS (오류 119) |
| SC4 | overpaint 팩 `mode` = chain | 불합격 | PASS (오류 31) |
| SC5 | `tap` = [6, 0] | 불합격 | PASS |
| SC6 | `tap` 누락 | 불합격 | PASS |
| SC7 | `goal_key` = 한글 문장 | 불합격 | PASS |
| SC8 | `aha_cells` 누락 | 불합격 | PASS |
| SC9 | 알 원소 4개 | 불합격 | PASS |

- 구 방식 재현: 같은 chain 팩 → 오류 114건 (첫 오류 `#/boards/0: required k`) = 검수 지적 사실 확인
- 의미 검사 산출 (정답 칸 수): B01~B06 = 2·6·3·1·1·1 ↔ 1팀 `04_direction-options.md` 168행 "정답 칸 2·6·3·1·1·1" 일치 [확인: 실행·열람]

### 5.4 필드 확정

| 필드 | 범위 | 필수 | 의미 |
|---|---|:---:|---|
| `tap` | `[행, 열]`, 각 정수 0~5 | 필수 | 정답 칸 1개 (첫 정답 칸, 행 우선 순서) = 재생 검증 입력, 화면 비노출 |
| `m.solutions` | 정수 ≥ 1 | 필수 | 전 알 터지는 빈 칸 수 (파이프라인 재계산 일치 필수) |
| `m.chain_len` | 정수 ≥ 1 | 필수 | `tap` 재생 시 알이 터진 파동 수 |
| `goal_key`·`tip_key` | `chain.goal.B\d{2}`·`chain.tip.B\d{2}` | 필수 | 문구 = i18n (5부서) |

- 의미 검사 (파이프라인): `tap` = 빈 칸 ∧ `tap` 1회로 전 알 터짐 ∧ `m.solutions` 재계산 일치 ∧ 같은 칸 알 중복 0
- `aha_*` 위치 확정: **생성 = Python (`gen_core.py`), 대조 = TS `ahaOf` (팩 파이프라인 P13)** (본문 5.4)
- 판 = 손 제작 6판 고정, 생성기 없음

### 5.5 연쇄 번짐 규칙 명세 공백

| 항목 | 값 |
|---|---|
| 공백 | 8팀 규칙 명세 문서 없음 (동결본 HTML 만 존재) |
| 담당 | **1팀 (샘플 원작자 `docs/10_idea/`, 규칙 확인) + 8팀 (`docs/80_gameplay/`, 명세 문서화)** [미확인: 두 팀 수락 전, 메인 배정 필요] |
| 기한 | **2027-01-04 [제안]** (6부서 사양 완료일과 같음) |
| 미수령 시 | 동결본 `chain-bloom-e00.html` 동작 = 명세로 간주, `ChainRules` 시그니처 = 본문 2.5 (샘플 150~232행 기준), 오류 3종 원문 행 = 본문 2.5.2 |
| 요청 경로 | 6부서 → 메인 → 1팀·8팀 (`_summary.md` 다음 팀 입력) |

- 검수 2회차 정정: 구 담당 "8팀 단독" = 샘플 원작 팀(1팀 `fun-audit/samples`) 누락 → 8팀 단독 의존 결함 해소

## 6. 코어 오류·국면·이벤트 코드 계약 (출처: 팀장 3 2.4·12.2, 검수 1회차 전수 재작성)

- 현 엔진 = 한글 문장 오류 반환 → L1 "화면 문구 0" 원칙 위반 → TS 이식(C-02) 시 코드화
- 전수 근거: `grep -n "fail(" docs/80_gameplay/prototypes/engine/overpaint-engine.js` = 14행 (184행 = 함수 정의, 호출 13건) [확인: 실행 2026-12-08, 원문 `lead-1/spike/out-engine-fail-grep.txt`]
- 검수 1회차 정정: 구 표 문자열 3건 (칸 점유·놓지 않은 방울 되감기·끝난 판) = 원문과 불일치, 6건 누락 → 아래 13행으로 교체

| # | 행 | 함수 | 원문 문자열 | 오류 코드 | 매개변수 |
|:---:|---:|---|---|---|---|
| 1 | 188 | `drop` | `'지금은 방울을 놓을 수 없음 (' + ph + ')'` | `E_DROP_PHASE` | `phase` |
| 2 | 189 | `drop` | `'이 판에 없는 색'` | `E_COLOR_ABSENT` | - |
| 3 | 190 | `drop` | `'판 밖'` | `E_OUT_OF_BOARD` | - |
| 4 | 192 | `drop` | `'색당 방울 1개'` | `E_COLOR_USED` | - |
| 5 | 193 | `drop` | `'방울이 있는 칸'` | `E_CELL_HAS_DROP` | - |
| 6 | 210 | `rewind` | `'지금은 되감을 수 없음 (' + ph + ')'` | `E_REWIND_PHASE` | `phase` |
| 7 | 212 | `rewind` | `'놓지 않은 방울'` | `E_NOT_DROPPED` | - |
| 8 | 221 | `giveUp` | `'이미 끝난 판'` | `E_ALREADY_ENDED` | - |
| 9 | 228 | `retry` | `'실패한 판만 재도전'` | `E_RETRY_NOT_FAILED` | - |
| 10 | 238 | `viewAnswer` | `'정답 보기는 실패 뒤에만'` | `E_ANSWER_NOT_FAILED` | - |
| 11 | 563 | `useHint` | `'힌트는 진행 중에만'` | `E_HINT_PHASE` | - |
| 12 | 564 | `useHint` | `'이번 시도의 힌트를 이미 씀'` | `E_HINT_USED` | - |
| 13 | 566 | `useHint` | `'풀이기가 다음 단계를 내지 못함'` | `E_HINT_NO_STEP` | - |

- 매개변수 처리 (구 `E_PHASE` 1개 → 2개 분리): 188·210행 문자열에 국면 `ph` 결합 → `Result.phase: PhaseCode` 필드로 분리, 문구 = i18n `err.e_drop_phase` + `{phase}` = `phase.<code>` 키 [제안]
- 563행 = 원문에 `ph` 없음 → `phase` 필드 생략 (원문 동등)
- 단언 변환: 157 이식 테스트의 오류 문자열 단언 = 위 표로 기계 치환 (C-02 범위), ER1 = 13종 전수 1회 이상 발생 시험

| 국면 코드 | 현 문자열 | 이벤트 코드 | 소비자 |
|---|---|---|---|
| `progress` | 진행 | `placed` | 렌더러·오디오 |
| `nospare` | 진행(여분 없음) | `rewound` | 렌더러 |
| `mismatch` | 불일치 표시 | `judged` | 상태 기계 |
| `success` / `fail` | 성공 / 실패 | `ended` | 상태 기계 → `gameplayStop` |

- `Result<T, E>` = `{ ok: false, error: ErrorCode; phase?: PhaseCode }` 로 형 고정 (본문 2.5), 문구 = i18n `err.*` 키 / 구 ADR-004 `error: string` = 폐기

| # | 팀장 3 발견 (8팀 전달) | 확인 |
|:---:|---|---|
| 1 | `02_…` 9.1 "D2027-01-04 = 실제 1행" ↔ 실제 1행 = D2027-01-01, D2027-01-04 = 4번째 (`serial` 1) | [확인: 부서장 실행] |
| 2 | 엔진 오류·국면 한글 문자열 | [확인: 부서장 열람] |
| 3 | `ahaOf().cells` `[r,c]` ↔ 팩 `aha_cells` 칸 번호 → 대조 시 변환 1곳 (본문 3.1 #4, 생성 = Python) | [확인: 팀장 3 실행, 부서장 `schema-check.cjs` 재현] |
| 4 | ~~`aha_rule` 코어 내부 코드 `order`/`last_fixed`~~ → **폐기 (검수 2회차)**: 내부 코드 = 팩 값 `'순서'`·`'마지막 확정'` 1종 (`AhaRule`, 본문 2.5.1) | [확인: 원문 16행 `RULES.order` = '순서', 588행 '마지막 확정'] |

## 7. 성능 예산 보완 (출처: 팀장 3 6.2·6.3, 팀장 2 12.2)

### 7.1 모듈별 KB 할당 (gzip, 초기 ≤ 100 KB 안)

| 모듈 | 할당(KB) | 현재 근거 |
|---|---:|---|
| 규칙 엔진 + 기호 | 12 | 단순 제거 7.8 [확인: 부서장 재실행] |
| 렌더러(view + Canvas 실행기) | 6 | 스케치 0.97 (`spike/out-canvas-sketch.txt` gzip 967 B) + view 0.67 (`lead-2/spike/lead_render-contract.js` `view_gzip9_bytes=670`, 재실행 `lead-1/spike/out-lead2-render-contract.txt`) [확인: 실행] |
| DOM UI·CSS·상태 기계 | 20 | 시제품 화면 전체 22.1 (엔진 포함) [확인: 실행] → [추정] |
| 입력·오디오·저장·i18n 코드 | 8 | [추정] |
| 포털 어댑터 (MD5: 안 B = poki·mock / 안 A = 4종) + 판별 | 5 | [추정] (본문 4.4 "수십 줄") |
| i18n 문구 ko+en | 8 | 5부서 키 205개 [확인: 팀장 3 열람] → [추정] |
| 팩: 1년 일일 + 캠페인 | 21 | 17.4 + 3.2 [확인: 실행] |
| 여유 | 20 | - |
| 합계 | **100** | 현재 실측분 29.4 |

- 초과 시 빌드 B1 중단 (채택안 빌드 6단계)

### 7.2 첫 상호작용 산식 (360px 저사양 Android, 목표 ≤ 5초 유지)

| 항목 | 값 | 근거 |
|---|---|---|
| 측정 조건 | Lighthouse 모바일 기본: RTT 150 ms, 1,638.4 Kbps, CPU 4배 감속 | https://github.com/GoogleChrome/lighthouse/blob/main/docs/throttling.md [확인: 팀장 3 열람] |
| 기준 기기 | Galaxy A51급, 7.2 Mbps, RTT 94 ms | https://www.infrequently.org/2024/01/performance-inequality-gap-2024/ [확인: 팀장 2 열람] |
| 번들 전송 | 100 KB × 8 ÷ 1,638.4 Kbps ≈ 0.49초 [계산] | 위 조건 |
| 연결 수립 | RTT 3회 ≈ 0.45초 [계산] | 위 조건 |
| **전송분 소계** | **0.94초** [계산] | 위 2행 |
| 파싱·컴파일·최상위 실행 | 0.30초 [미확인: 가정치] | 데스크톱 실측 1.43 ms (현 구성 162 KB 원본, `lead-1/spike/out-parse-cost-sketch.txt`) × 3.4 (배수 근거 1개 = gzip 비율: 예산 gzip 100 KB ÷ 현 구성 gzip 29,372 B = 3.40 [계산], 같은 압축률 가정 → 원본 약 551 KB 상당 / 원본 크기 비례 미사용, 검수 3회차 정정: 구 "100 KB 비례" 근거 혼재 → gzip 비율 1개) [미확인: 파싱 측정 구성 원본 161,900 B ↔ gzip 측정 구성 원본 154,198 B, 차 약 5%] × 6 (저사양, v8.dev "over 6× as long on a low-end device") ≈ 29 ms → 지연 컴파일·첫 호출 여유 ×10 |
| 팩 검증 (오늘 판 + 해시) | 0.05초 [미확인: 가정치] | 데스크톱 0.83 ms × 6 = 5 ms → 해시 포함 ×10 |
| 첫 그리기 (Canvas 래스터 + DOM 배치·시스템 글꼴) | 0.50초 [미확인: 가정치] | 래스터 실측 0 (그리기 JS 판당 0.032 ms 만 [확인]) → 보수 가정 |
| 예비 (GC·메인 스레드 경합) | 0.45초 [미확인: 가정치] | - |
| **실행분 소계** | **1.30초** [미확인: 가정, 파싱·컴파일 0.30 포함] | 위 4행 |
| SDK 스크립트 로드 (검수 3회차 신설) | CG br 25,876 B × 8 ÷ 1,638.4 Kbps ≈ 0.13초 + 새 출처 연결 RTT 3회 0.45초 ≈ 0.58초 [계산] / Poki·GD 크기 [미확인] / mock = 0 | 본문 6.1 S37 [확인: 실측], 위 측정 조건 |
| SDK init 대기 (검수 3회차 신설) | 로드 포함 **≤ 3.00초** (상한, 초과 = 대기 중단·오프라인 진행) / 실제 소요 [미확인] | 5부서 02 L01 [확인: 열람], 본문 4.2 전이 1·3 |
| 로딩의 init 대기 여부 (검수 3회차 명시) | 대기함: 부팅 → 로딩 전이 1 = `await portal.init()` → `loadingStart()` → 빈 격자 / 로딩 상태(전이 2) = init 재대기 0 | 본문 4.2 전이 1·2 |
| 판정 (일반값) | 전송분 0.94 [계산] + 실행분 1.30 [미확인] + SDK 0 (mock) ≈ **2.24초 ≤ 5초** / 실 포털 = 2.24 + 로드 0.58 [계산] + init 소요 [미확인] | 실측 = C-15 |
| **판정 (최악값, 검수 3회차 재판정)** | 순차: 0.94 + 0.30 (파싱) + **3.00 (init 상한)** + 0.05 + 0.50 + 0.45 = **5.24초 > 5초** (초과 0.24초) [계산: 전송분 계산 + 실행분 가정 + init 상한] → **5초 목표 미충족** | 정정: 구 판정 "2.2초 ≤ 5초" = SDK init 누락 |
| 최악값 대응 (**부서장 채택, 검수 3회차**) | init 대기(주 스레드 유휴) 중 팩 검증 0.05·첫 그리기 계산 0.50 선수행, 표시 = `loadingStart()` 뒤 (전이 1 순서 유지) → 0.94 + 0.30 + 3.00 + 0.45 = **4.69초 ≤ 5초** [계산, 실행분 가정 포함, 병행 가능 = 추정] / 미채택 시 대안 = init 상한 3 → 2.7초 (5부서 L01 변경 협의) | 채택 사유: 순서(전이 1) 유지 + 추가 h 0 [추정, C-05 범위 내] / 실측 = C-15, 실측 > 5초 시 대안(init 상한 2.7초) 5부서 협의 |
| 구 판정 (보존) | 전송분 0.94 + 실행분 1.30 ≈ 2.2초 ≤ 5초 목표 유지 (여유 2.8초), 팀장 2·3 의 3초 = 실측 후 상향 목표 | 일반값 행으로 대체 (SDK 제외 값) |

- 검수 2회차 정정: 구 판정 "산식 합 < 1초" = 파싱·컴파일·첫 그리기 누락 → 과소 → 위 실행분 가정 행 추가, 결론 = "전송분 0.94초 [계산] + 실행분 가정"
- 저사양 배수 출처: https://v8.dev/blog/cost-of-javascript-2019 (실행 시간 배수, 파싱 MB 당 수치 없음) [확인: 열람 2026-12-08] → 배수 적용 = 가정

| C-15 측정 조건 (검수 2회차 지정) | 값 |
|---|---|
| 담당 | 8팀 C-15 (측정·기록), 소유자 O-06 (실기기 1회, O-06 2.0~3.0 h 안) |
| 기기 1 | 소유자 보유 Android 실기기 1대 (기종·Chrome 버전·RAM 기록) [미확인: 기종, O-03 착수 지시 때 확정] |
| 기기 2 (실기기 없음 대체) | Edge DevTools Lighthouse 모바일 프리셋 (RTT 150 ms·1,638.4 Kbps·CPU 4배 감속) 3회 중앙값 |
| 회선 프리셋 | 위 Lighthouse 기본 = 이 표 산식과 같은 값 |
| 대상 | 동결 후보 빌드 `dist/index.html` (로컬 파일, 포털 SDK = mock) |
| 기한 | **2027-02-16** (C-13 다음 작업일, 본문 WBS 3장 간트) |
| 번들 크기 조기 측정 | B1 (gzip 합) = C-01 빌드 7단계부터 매 빌드 기록 (2027-02-01~) → 경보값 (검수 3회차 정정: 구 "70 KB 초과 시 경고" = 미측정 몫과 연결 불명 → 아래 3단) [제안] |
| B1 경보값 ↔ 미측정 몫 (검수 3회차 신설) | 미측정 몫 = 100 − 실측 29.4 = 약 70.6 KB (본문 6.2, 7.1 할당 렌더러 6·UI 20·입력 등 8·포털 5·i18n 8 + 여유 20 + 엔진·팩 할당 잔여) → ① 모듈별 B1 값 > 7.1 할당 = 경고 ② B1 합 > 80 KB (= 100 − 여유 20, 미측정분 50.6 KB 초과) = 경보·부서장 보고 ③ B1 합 > 100 KB = 빌드 중단 (7.1) [제안] |

## 8. 저장 쿼터 초과 처리 4단계 (출처: 팀장 3 7.4, 채택안 7.4 보강, 단계 수 = 4 로 전 문서 통일)

1) `QuotaExceededError` → `overpaint-plus-broken` 삭제 → 재시도
2) 실패 → 진행 중 `games` 중 오래된 것 삭제 → 재시도
3) 실패 → 400일 지난 `results` 삭제 → 재시도 1회
4) 실패 → 메모리 진행 + L17 안내 1회 (채택안 유지)

- 광고 진입 직전 즉시 저장 추가 (팀장 3 불변식 3)

## 9. 백엔드 0·분석 (출처: 팀장 2 11장, 6부서 규칙 범위 "백엔드·분석")

| # | 백엔드 0 근거 | 출처 |
|:---:|---|---|
| 1 | 주목표 = 저비용 검증 실험 | D1 |
| 2 | 현금 ≤ 80.15 USD = 도메인 + 등급분류로 소진 | D8 |
| 3 | 서버 순위표·GA4 폐기 | `85_strategy/03_strategy-verdict.md` |
| 4 | 판 = 빌드 시 팩 내장 | ADR-002 |
| 5 | 결제 미도입 | 3팀 결정 9 |
| 6 | 자체 서버 통신 금지 | D13-2 |

| 지표 출처 | 게임이 하는 일 |
|---|---|
| Poki 대시보드 | `gameLoadingFinished`·`gameplayStart/Stop` 정확 호출 |
| CG 대시보드 | 첫 `gameplayStart` = 로딩 측정 기준 |
| GD | 광고 호출만 |
| 자체 분석 | 없음 |
| E0 실험 | 사람 기록지 (원격 수집 0) |

- 되돌림 조건: 수익 사업 승격 + 동기화·순위표 요구 → ADR 신규
