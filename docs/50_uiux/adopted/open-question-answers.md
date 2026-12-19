# 5부서 열린 질문 답변 (Q2, Q8, Q11)

| 항목 | 내용 |
|---|---|
| 문서 ID | `UX-OQ-01` |
| 상태 | 초안 |
| 대상 독자 | 21팀 (명세 5.2 반영), 22팀 C-09 (`ko.ts`, `en.ts`), 13a, 13b1, 13b2 담당, 6부서 (Q11 확인) |
| 정본 범위 | 명세 5.2 의 Q2, Q8, Q11 에 대한 5부서 답과 최종 한, 영 문구. 이 3건에 한해 `lead-1/ux-copy.md`, `lead-1/screen-spec.md`, `lead-1/user-flows.md` 보다 우선 |
| 관련 문서 | [명세](../../71_build/02_interface-spec.md) 4.4, 4.7, 4.9, 4.10, 5.2<br>[배정표](../../71_build/01_task-board.md) BR-21<br>[PRD](../../70_prd_adr/PRD.md) FR-10, FR-20, 6.7<br>[메인 결정](../../00_foundation/commander-decisions.md) D23-5, D23-6<br>[문구](../lead-1/ux-copy.md), [병합](01_grafts.md) |
| 최종 수정일 | 2026-12-09 |

## 한눈에 보기

1) **무엇**: D23-6 이 5부서에 맡긴 열린 질문 3건 (Q2, Q8, Q11) 의 답과 키별 최종 한, 영 문구
2) **결론**: Q2 = 새 키 `err.runtime.fail` 1개. Q8 = 새 키 20개 + 영어 단수 키 12개 + 영어 글 5개 고침 (색 이름은 늘 소문자, 문장 첫머리에 두지 않음). Q11 = 자동 진행 1,200 ms + 누르면 즉시, 입문 미완이면 입문 먼저, 3판 끝 = 오늘의 판 + 규칙 카드 (L04) 1회. 새 버튼과 새 키 0
3) **할 일**: 21팀이 명세 5.2 의 3건을 "확정"으로 바꿈. C-09 가 2장 ~ 4장의 키를 `ko.ts`, `en.ts` 에 넣음. 6부서가 Q11 의 순서 (4.2) 를 확인

## 1. 답 요약

| # | 질문 | 답 | 새 키 수 | 막던 작업 | 확인 수준 |
|:---:|---|---|---:|---|---|
| Q2 | 플레이 중 실행 오류의 글 | 새 글. `err.load.fail` 재사용 안 함 | 1 | C-09, 13a, 13b2 | [확인: 문구 4장 규칙 대조] |
| Q8 | 색, 기호, 국면, 표시의 새 키와 영어 단수, 대문자 | 3장 표 그대로 | 20 + 단수 12 | C-09 | [확인: 문구 2장, 3장 대조]<br>폭 [확인: PIL 실측] |
| Q11 | 입문 판 사이 진행, 입문과 오늘의 판 순서 | 자동 1,200 ms + 누르면 즉시. 입문 먼저 | 0 | C-09, 13a, 13b1 | 5부서 [확정]<br>순서 = 6부서 확인 대기 |

- 기준: 키 이름은 명세 4.9 와 4.10 의 이름을 그대로 씀. 형 (type) 변경 0
- 연쇄 번짐 세션의 `chain.*` 글은 이 문서와 무관. PRD 6.7 과 FR-20 (6) 대로 자극물 한글 원문 유지 [확인: PRD 6.7 열람]
- 폭 측정 = `lead-1/samples/measure/copy_px.py` 의 `measure` 함수 (PIL, Malgun Gothic, Segoe UI, 자리 최악값 `보라`, `purple`, `점 네 개`, `four dots`, 숫자 `10`). 2026-12-09 부서장 실행 [확인: 실행]

## 2. Q2 플레이 중 실행 오류의 글

### 2.1 결정

| 항목 | 값 |
|---|---|
| 키 | `err.runtime.fail` (새 키) |
| 한국어 | `문제가 생겨 게임이 멈췄어요. 다시 시도를 누르세요` |
| 영어 | `Something went wrong and the game stopped. Tap Try again` |
| 형식 | 본문 2줄 (문구 4장 오류 형식) |
| 폭 (px) | 한 376, 영 422 ≤ 590<br>L18 카드 폭 312 의 2줄 한도 561 이내 [확인: 실측, 카드 폭 = 화면 명세 4장] |
| 층 | 덧칠 세션 L18, 연쇄 세션 L18 (명세 4.10 표) |
| 버튼 글 | `tryAgain` = `load.retry.btn` (`다시 시도`, `Try again`)<br>`menu` = `proto.menu.btn` (`메뉴`, `Menu`), 덧칠 세션만 |
| 부팅과 로딩 중 | 바꾸지 않음. L01 실패 + `err.load.fail` (명세 4.10, Q1 확정) |

### 2.2 `err.load.fail` 을 같이 쓰지 않는 이유

1) 원인이 틀림: `err.load.fail` 은 "불러오지 못했어요". 플레이 중 오류는 이미 불러온 뒤에 생김
2) 해결이 틀림: `err.load.fail` 은 "연결을 확인". 실행 오류는 기기 안에서 생겨 연결과 무관. 문구 4장 규칙 (1문장 원인, 2문장 해결) 위반
3) 해결 문장이 두 세션에 모두 참: 버튼 `tryAgain` 은 두 세션 모두에 있음. `menu` 는 연쇄 세션에 없어 글에서 메뉴를 언급하지 않음
4) 저장을 약속하지 않음: 저장 불가 (E3) 상태에서도 참인 글만 씀

### 2.3 점검 기준 (C-09, 13b2)

- `ko.ts`, `en.ts` 에 `err.runtime.fail` 1개씩, 키 차이 0
- 글에 `대조`, `실험` 0 (FR-27 (5)). 연쇄 세션에서도 이 키는 화면 언어를 따름 [미확인: 1팀, 8팀의 자극물 대조 확인 전]
- 13b2: L18 실행 오류 상태의 글자 = `err.runtime.fail` 1개, 덧칠 버튼 2개, 연쇄 버튼 1개

## 3. Q8 새 키의 글, 영어 단수, 대문자

### 3.1 색 이름 `color.name.*` (6개)

| 키 | 한국어 | 영어 | 근거 |
|---|---|---|---|
| `color.name.R` | `빨강` | `red` | 문구 2장 마지막 줄, 3.12 `color.R` 의 앞 낱말 |
| `color.name.B` | `파랑` | `blue` | 같음 |
| `color.name.Y` | `노랑` | `yellow` | 같음 |
| `color.name.G` | `초록` | `green` | 같음 |
| `color.name.P` | `보라` | `purple` | 같음 |
| `color.name.O` | `주황` | `orange` | 같음 |

### 3.2 기호 이름 `sym.*` (6개)

| 키 | 한국어 | 영어 | 근거 |
|---|---|---|---|
| `sym.R` | `마름모` | `diamond` | 3.12 `color.R` 의 뒤 낱말 |
| `sym.B` | `물결 두 줄` | `double wave` | 같음 |
| `sym.Y` | `세로 막대` | `bar` | 같음. 영어 `bar` 는 기존 `color.Y` (`yellow bar`) 와 맞춤 |
| `sym.G` | `반원` | `half-circle` | 같음 |
| `sym.P` | `점 네 개` | `four dots` | 같음 |
| `sym.O` | `꺾쇠` | `chevron` | 같음 |

- 대조: `t('clear.key', { k: 2, color: { key: 'color.name.R' }, sym: { key: 'sym.R' } })` = `열쇠 방울: 2번째 빨강 마름모` / en = `Key drop: #2 red diamond` (명세 4.9 N4 단언과 같음) [확인: 대입]
- 기존 `color.*` 6키 (합본 글) 는 그대로 둠. `{color}` 에 넣지 않음 (문구 규칙 7)

### 3.3 국면 `phase.*` (5개)

| 키 | 한국어 | 영어 | 원래 국면 이름 |
|---|---|---|---|
| `phase.progress` | `푸는 중` | `Solving` | 진행 |
| `phase.nospare` | `푸는 중, 여분 잉크 없음` | `Solving, no spare ink` | 진행 (여분 없음) |
| `phase.mismatch` | `다른 칸 확인 중` | `Checking cells that differ` | 불일치 표시 |
| `phase.success` | `완성` | `Solved` | 성공 |
| `phase.fail` | `실패` | `Not solved` | 실패 |

- 원래 이름 출처: `docs/60_engineering/lead-1/architecture.md` 125행 `PhaseCode` [확인: 열람]
- 용어표 (문구 2장) 대로 `성공` → `완성`, `불일치` → `다른 칸` 으로 바꿈
- 지금 화면 글에 `{phase}` 자리 0 (명세 4.9 = 시험 N4 만). 키 집합을 맞추려 글을 둠

### 3.4 표시 `a11y.mark.*` (3개, 화면 낭독 전용)

| 키 | 한국어 | 영어 | 근거 |
|---|---|---|---|
| `a11y.mark.x` | `엑스, 비어 있어야 하는 칸` | `X, should be blank` | `board.legend.x` |
| `a11y.mark.o` | `동그라미, 칠해져야 하는 칸` | `circle, should be colored` | `board.legend.o` |
| `a11y.mark.d` | `세모, 다른 색이 보여야 하는 칸` | `triangle, should show another color` | `board.legend.d` |

- 기호 글자 (×, ○, △) 를 낭독기에 넘기지 않음: `×` 가 "곱하기"로 읽히는 것을 막음 [미확인: 낭독기별 실측 전]
- 대입: `a11y.cell.mark` = `2행 3열, 엑스, 비어 있어야 하는 칸` / `Row 2, column 3, X, should be blank`

### 3.5 영어 단수 키 (12개)

- 규칙: 명세 4.9 (T53). `.one` 키는 ko 에도 두고 ko 글 = 기본 키의 ko 글
- 21팀 목록 10개 [확인: 5부서 확인 완료] + 5부서 추가 2개 (`board.size`, 공유 되감기 수)

| 키 | 값이 1 인 자리 | 영어 (기본) | 영어 (단수) | 폭 영 (px) |
|---|---|---|---|---|
| `board.hint.left.one` | `h` | `{h} clues left` | `1 clue left` | 59 ≤ 328 |
| `rewind.preview.one` | `m` | `Drops from #{k} go back: {m} chips` | `Drop #{k} goes back: 1 chip` | 188 ≤ 328 |
| `rewind.done.one` | `m` | `Rewound. {m} chips are back` | `Rewound. 1 chip is back` | 166 ≤ 328 |
| `mismatch.head.one` | `n` | `{n} cells differ` | `1 cell differs` | 95 ≤ 328 |
| `fail.sub.one` | `n` | `{n} cells differ · mismatch began at #{k} or earlier` | `1 cell differs · mismatch began at #{k} or earlier` | 325 ≤ 590 |
| `fail.sub.safe.one` | `n` | `{n} cells differ · check the order and spots from the first drop` | `1 cell differs · check the order and spots from the first drop` | 405 ≤ 590 |
| `clear.stars.one` | `u` | `{stars} · {u} rewinds` | `{stars} · 1 rewind` | 90 ≤ 328 |
| `a11y.live.mismatch.one` | `n` | `{n} cells differ. {split}` | `1 cell differs. {split}` | 낭독 |
| `a11y.live.clear.one.st` | `st` | `Solved. {st} stars, {u} rewinds` | `Solved. 1 star, {u} rewinds` | 낭독 |
| `a11y.live.clear.one.u` | `u` | `Solved. {st} stars, {u} rewinds` | `Solved. {st} stars, 1 rewind` | 낭독 |
| `revisit.streak.new.one` | `best` | `You still have your best: {best} days. Start again with today's puzzle` | `You still have your best: 1 day. Start again with today's puzzle` | 424 ≤ 590 |
| `board.size.one` (추가) | `K` | `{N}×{N} · {K} drops` | `{N}×{N} · 1 drop` | 94 ≤ 328 |

- 공유 글 (추가): `share.line.*` 중 되감기 수 자리의 단수 = `1 rewind` (문구 6.3 예시 `#129` 와 같음). 키 이름 = C-09 의 `share.line.*` 표에 `.one` 을 붙임. ko 는 `되감기 1` 그대로
- `board.size` 를 더한 이유: PRD FR-01 (3) 의 K 범위가 1 ~ 6 이라 `1 drops` 가 나올 수 있음 [확인: PRD 6.1]. K = 1 판이 팩에 실제로 있는지 [미확인]
- 단수 불필요로 확인한 키: `mismatch.spare`, `board.spec.spare` (`spare ink` 는 셀 수 없는 낱말), `revisit.streak` (`{d}-day` 형용사형), `retry.started`, `chain.tries.used` (`of 3` 형식)
- `a11y.live.clear` 의 두 자리가 함께 1 인 완성은 없음 (별 1개 = 되감기 2번 이상, PRD FR-13 (1)) [확인: 계산]

### 3.6 영어 색 이름의 대문자

- 결정: 색 이름과 기호 이름은 영어에서 **늘 소문자**. 대문자 키나 대문자 변환 함수를 두지 않음
- 방법: 영어 글이 `{color}`, `{sym}`, `{shape}` 로 시작하지 않게 아래 5개를 고침. 한국어 글은 그대로

| 키 | 지금 영어 | 고친 영어 | 폭 영 (px) |
|---|---|---|---|
| `intro.peel.blocked` | `{color} {sym} is underneath. Peel the yellow-dashed one first` | `The {color} {sym} drop is underneath. Peel the yellow-dashed one first` | 505 ≤ 590 |
| `err.place.colorused` | `{color} {sym} is already down. Pick another chip or rewind` | `The {color} {sym} drop is already down. Pick another chip or rewind` | 488 ≤ 590 |
| `board.chip.selected` | `{color} chip picked. Tap a cell` | `Picked the {color} chip. Tap a cell` | 224 ≤ 328 |
| `a11y.chip` | `{color} {shape} chip` | `Chip, {color} {shape}` | 낭독 |
| `a11y.chip.used` | `{color} chip, dropped #{k}` | `Chip, {color}, dropped #{k}` | 낭독 |

- 고친 뒤 한, 영 뜻 일치: 앞 2개는 한국어 `{color} {sym} 방울은` 과 낱말 수까지 맞음
- 점검 기준 (C-09): `en.ts` 의 값 중 `{color}`, `{sym}`, `{shape}` 로 시작하는 값 0개

## 4. Q11 입문 판 사이 진행과 순서

### 4.1 결정

| 항목 | 답 | 근거 |
|---|---|---|
| 1판, 2판 완성 뒤 | 자동 진행. `fxDone` 뒤 1,200 ms, 띠를 누르면 바로 (`next`) | `user-flows.md` 3.2 [확인: 열람]<br>`proto.intro.solved` 글이 이미 자동과 누름을 안내 |
| "다음 입문 판" 버튼 | **두지 않음**. 새 키 0 | 화면 명세 200행, 211행의 "다음 입문 판" = 폐기 |
| 입문 완성의 층 | L03 띠만. L13 결과 시트와 별 0 | 명세 4.4 입문 진행표 [확인: 열람] |
| 3판 완성 뒤 | `intro.done.last` → 1,200 ms 또는 누름 → **오늘의 판 + L04 규칙 카드 1회** | PRD FR-10 (6), D23-5 [확인: 열람] |
| 건너뛰기 확정 뒤 | 바로 오늘의 판 + L04 1회 | PRD FR-10 (5)(6) |
| 다시 하는 입문 (설정) | 3판 뒤 `intro.exit.btn`, L04 0회, 저장한 판으로 | 명세 4.4 |
| 입문 미완 (`tutorial` 0 ~ 2) 의 시작 판 | **입문이 오늘의 판보다 먼저**. 다음 입문 판 + L02 `load.resume.intro` | PRD FR-10 (1), 명세 4.7 |

- 쓰는 문구 키 (모두 기존): `proto.intro.solved`, `intro.done.last`, `intro.skip.confirm`, `intro.skip.no`, `intro.skip.yes`, `intro.exit.btn`
- 3판의 `intro.done.last` 에 "누르면 바로" 안내가 없음: 1,200 ms 뒤 자동으로 넘어가 안내 없이도 막힘 0. 글은 바꾸지 않음

### 4.2 복귀 순서 정정 (`user-flows.md` 6.2)

1) 입문 미완 (`tutorial` < 3) → 이어서 할 입문 판 (지금 4번째 → 1번째로 올림)
2) 진행 중 판 → 그 판 + L02
3) 오늘 일일 판 미완 → 오늘 일일 판
4) 캠페인 `cur` 다음 미완 판

- 이유: 6.2 의 4번째 자리는 첫 방문 흐름 3.2 와 PRD FR-10 (1) 과 어긋남. 입문을 마치지 않은 사람에게 규칙 카드 없이 덧칠 판을 열지 않음
- 6부서 확인 대기: 입문 중 메뉴에서 다른 판을 연 경우의 2) 처리 [미확인]

```mermaid
flowchart TB
  A([입문 k판 완성]) --> B{k = 3}
  B -- 아니오 --> C[L03 proto.intro.solved, tutorial = k 저장]
  C --> D{1,200 ms 또는 누름}
  D -- 먼저 온 1회 --> E([입문 k+1판 벗기기])
  B -- 예 --> F[L03 intro.done.last, tutorial = 3 저장]
  F --> G{1,200 ms 또는 누름}
  G -- 먼저 온 1회 --> H([오늘의 판 + L04 규칙 카드 1회])
```

## 5. 남은 정리와 넘기는 입력

| # | 대상 | 내용 | 담당 |
|:---:|---|---|---|
| 1 | 명세 5.2 | Q2, Q8, Q11 을 "확정"으로. Q8 의 단수 목록에 `board.size`, `share.line.*` 추가 | 21팀 |
| 2 | `ko.ts`, `en.ts` | 2장 1키, 3장 20키 + 단수 12키, 영어 고침 5개 | C-09 |
| 3 | `lead-1/screen-spec.md` | 100행 L18 열리는 조건에 "플레이 중 실행 오류 (`err.runtime.fail`)" 추가<br>200행, 211행의 "다음 입문 판" 삭제 (BR-21 4번) | 5부서 (이 과제 범위 밖, 다음 정정 때) |
| 4 | `lead-1/ux-copy.md` | 3장 2절 ~ 6절 키와 3.6 고친 영어 반영 | 5부서 (같음) |
| 5 | `lead-1/user-flows.md` | 6.2 순서 4.2 대로 | 5부서 (같음) |
| 6 | 병합 #4 원문 | "끝 안내 1줄" → '처음 판으로' 버튼 정정 (BR-21 5번, D17/#32) | 5부서 (이 문서에서 다루지 않음) |

- 원문 충돌 1건 (미해결): `board.chip.selected` 는 `{color}` 만 씀. 문구 0.1 결정 8 ("색 이름 단독 금지 → `{color} {sym}`") 과 어긋남. 키 인자가 바뀌어 명세 4.9 변경이 필요하므로 이 답에서 바꾸지 않음 [확인: 문구 3.3, 0.1 대조]

## 용어

| 용어 | 뜻 |
|---|---|
| 열린 질문 (Q) | 명세 5.2 에서 원문끼리 달라 다른 팀의 답을 기다리는 항목 |
| 단수 키 (`.one`) | 영어에서 값이 1 일 때 쓰는 별도 문구 키 |
| `fxDone` | 완성 연출이 끝났다는 신호. 1,200 ms 를 이때부터 셈 |
| L03, L04, L18 | 입문 안내 띠, 규칙 카드, 오류 카드 (화면 명세 1장 층 번호) |
| 자극물 | E0-0 에 동결한 연쇄 번짐 원본 HTML. 그 글은 바꾸지 않음 |

## 변경 이력

| 버전 | 일자 | 내용 |
|---|---|---|
| 0.1 | 2026-12-09 | 최초 작성. D23-6 에 따라 Q2, Q8, Q11 답 |
