# 덧칠 순서+ 단일 화면안 UX 문구 명세 (한·영, M3)

> 목적: 판 화면 1개 + 겹침 층 구조의 '덧칠 순서+'·'연쇄 번짐'(대조 모드) 전 문구를 키 단위로 고정
> 결론: 문구 키 205개(화면 180 + 오류 25) 한·영 완비, 360px 폭 측정 205/205 상한 이내 [확인: 브라우저 측정], 실패 안내 = "다른 칸 n개 + 갈린 지점" 2변형(A 엔진 그대로 참 100% / B 대안 정의 참 99.4%), 공유 줄 = 회차 + ◆◇ 격자 + 연속 기록, 정답 비노출 검증 7규칙 통과
> 독자: UI/UX 팀장 1(채점), M2(화면 배치), M5(프로토타입 문구 주입), 8팀(갈린 지점 정의 변경 검토) · 작성 2026-12-08 · 작성자 M3 문구 작성자

## 목차

1. 결론·채점 항목 대응
2. 용어표 (한 개념 = 한 단어)
3. 문구 표 (키 단위, 16개 영역)
4. 오류·예외 문구 (원인 + 해결)
5. 실패 안내 재설계 (#6 오해 23.5%)
6. 공유 줄 형식 (#4)
7. 동결본 문구 → 신규 문구 대조표
8. 법률·포털 문구 요건 반영
9. 미결정·인계
10. 부록: 측정·검증 방법과 원자료

## 1. 결론·채점 항목 대응

| # | 체크리스트 항목 (3.3) | 5점 기준 | 이 문서 대응 | 위치 |
|:---:|---|---|---|---|
| 12★ | 한·영 문구 완비 | 전 화면·상태 키 단위 표 (키·한·영·글자 수 상한) | 16개 영역 180키 + 오류 25키, 열 = 키·위치·한·영·형식·상한·측정 | 3장, 4장 |
| 13 | 오류 문구 품질 | 전 오류 = 무엇이 잘못됨 + 어떻게 고침, 능동형 | 25건 전부 "원인 문장 + 해결 문장" 2문장 구조, 사과·감탄 0건 [확인: 금지어 검사] | 4장 |
| 14★ | 실패 안내 재설계 | 다른 칸 수 + 갈린 지점 문구 + 오해 23.5% 대응 근거 | 변형 A·B·(금지) C, 각 변형의 참 비율 계산 [확인: 열람 `sim_diverge.txt`] | 5장 |
| 15 | 공유 줄 | 회차 + 기호 격자 + 스트릭, 비노출 검증 규칙 + 한·영 예시 | 형식 4줄 규칙, 검증 R1~R7, 예시 6쌍 (한·영), 생성 함수 대조 10/10 [확인: 실행] | 6장 |
| 16 | 용어 통일·규칙 설명 | 용어표 + 금 사양·여분 잉크·별 기준 설명 (G8·G10) | 용어 33개, "금 사양" → "깊은 판", 여분 잉크 설명 3키, 별 기준 6키 | 2장, 3.3·3.7 |

- 측정: 205키 × 한·영 = 410문자열, 360px 폭 상한 초과 0건 [확인: 브라우저 측정 2026-12-08, 10장]
- 금지어 검사: 422문자열(공유 예시 포함)에서 법률 금지어·개발 용어·혼용 용어 30종 검출 0건 [확인: 실행 `scan.py`]
- 사람 이해도 (문구를 읽고 바르게 행동하는 비율) = [미확인]: E0-0·E8-4 사람 검사 대상 (9장)

## 2. 용어표 (한 개념 = 한 단어)

- 규칙: 화면·문서·소리 안내 모두 아래 '한국어' 열 단어만 사용, '금지 표현' 열은 화면 노출 금지 (내부 코드 이름은 유지 가능)

| 개념 | 한국어 | 영어 | 금지 표현 (화면) | 근거 |
|---|---|---|---|---|
| 게임 이름 | 덧칠 순서 (가칭) | Tint Order (가칭) | 덧칠 순서 시험판, InkGrid | 3팀 결정 4 (InkGrid 폐기 권고, Tint Order 동명 미발견) [확인: `30_legal/_summary.md`] |
| 한 문제 단위 | 판 | puzzle | 레벨, 스테이지, 문제 | 동결본 '판' 사용 [확인: 열람] |
| 만들어야 할 무늬 | 목표판 | target | 정답판, 만들 무늬 | 4.2 목표판 [확인: `01_core-rules-spec.md`] |
| 플레이어가 칠하는 격자 | 내 판 | your board | 작업판 | 같음 |
| 아직 안 놓은 색 | 칩 | chip | 잉크통, 색 버튼 | 동결본 '칩' |
| 놓은 색 1개 | 방울 | drop | 잉크 점, 점 | 같음 |
| 방울 가운데 번호 표시 | 방울 표식 | drop marker | 가운데 표식 | 덧칠 동결본 '방울 표식' 우선 |
| 십자 모양 퍼짐 | 번짐 | spread | 퍼짐, 확산 | 동결본 |
| 나중 색이 먼저 색을 가림 | 덮기 | cover | 겹치기 | 동결본 |
| 되감기 재원 | 여분 잉크 | spare ink | 목숨, 하트, 기회, ♡ | 3.1 [확인: `01_core-rules-spec.md`] |
| 고른 방울부터 칩으로 되돌림 | 되감기 | rewind | 되돌리기, 물리기, 취소, undo | 3.1 |
| 목표판과 다른 칸 | 다른 칸 | cells that differ | 틀린 칸, 오답 칸, 불일치 | 05 #6 |
| 처음 어긋난 방울 순번 | 갈린 지점 | where it went off | 틀린 방울, 여기부터 되감기 | 4장 금지 문구 [확인: `01_core-rules-spec.md`] |
| 불일치 기호 3종 | × / ○ / △ | × / ○ / △ | 색만으로 표시 | 4장 표 |
| 풀이 단서 1개 | 근거 보기 | clue (버튼 Show a clue) | 힌트, 도움말 | 3.4, 동결본 버튼 '근거 보기' |
| 풀이기 정답 재생 | 정답 보기 | show answer | 정답 열람 | 3.3 |
| 한 번의 풀이 시도 | 시도 | try | 회, 차 | 3.3 attempt |
| 실패 뒤 처음부터 | 재도전 | try again (버튼) / retry (라벨) | 다시 하기, 처음부터 | 3.3 |
| 바로 앞 시도 기록 | 직전 시도 | last try | 이전 기록 | 3.3 |
| 목표판과 같아짐 | 완성 | solved | 클리어, 성공, 판 완성 | 동결본 혼용 3종 → 1개 |
| 여분 0에서 불일치 | 실패 | not solved | 게임 오버, 아깝다 | 3.3 |
| 스스로 그만둠 | 포기 | give up | - | 동결본 |
| 시도 결과 점수 | 별 (★★★/★★☆/★☆☆) | stars | 등급, 1등급 | 05 #3, G10 |
| 깨달음 색 | 열쇠 방울 | key drop | aha 색 | 3.5 |
| 날마다 1판 | 오늘의 판 | today's puzzle | 데일리, 일일 판 | 05 #4 |
| 요일 난이도 | 가벼운 판 / 보통 판 / 깊은 판 | light / medium / deep | 월·화 사양, 금 사양, 토 사양 | G8 |
| 여분 무제한 판 | 연습 판 | practice puzzle | 시험판 | 3.2 |
| 연속 완성 일수 | 연속 기록 (연속 n일) | streak (n-day streak) | 스트릭 | 05 #4 |
| 날짜별 판 번호 | 회차 (#n) | #n | n/6, n번 문제 | 3팀 피할 형식 2 |
| 처음 배우는 3판 | 입문 | intro | 튜토리얼, 연습 1~3 | 05 #5 |
| 입문의 맨 위 방울 제거 | 벗기기 | peel | 벗김! | 05 #5 |
| 대조 모드 이름 | 연쇄 번짐 (가칭) | Chain Bloom (가칭) | Bubble, Blast, Splash | 3팀 결정 16 |
| 대조 모드 대상 | 알 / 먹물 / 연쇄 | bead / ink / chain | 구슬, 폭발 | 동결본 `chain-bloom-e00.html` |

- 한국어 '판' 1단어가 puzzle·board 2뜻을 가짐 → 영어만 분리 (`다음 판` = Next puzzle, `내 판` = Your board). 한국어는 '목표판·내 판' 합성어로 구분
- 별 ↔ 등급: 화면에는 별만 노출, 등급(1~3)은 내부 기록 필드로 유지 → G10 "등급 기준 설명 없음" 해소 [추정: 8팀 `grade()` 라벨과 표시 분리 필요, 9장 인계]
- 색 이름·기호 이름 = 4.2 단일안 그대로 (빨강 마름모 · 파랑 물결 두 줄 · 노랑 세로 막대 · 초록 반원 · 보라 점 네 개 · 주황 꺾쇠) [확인: `01_core-rules-spec.md` 4.2]

## 3. 문구 표 (키 단위)

작성 규칙

1) 말투: 해요체 능동형, 명령은 "~하세요", 결과는 "~했어요" / 영어 = 문장 첫 글자만 대문자, 능동형
2) 숫자: 아라비아 숫자 + 단위 ("1개", "3번"), 영어 단수·복수는 코드에서 처리 (`{u} rewinds` → u = 1 이면 `rewind`)
3) 자리표시자: `{n}` 다른 칸 수, `{k}` 방울 순번, `{K}` 방울 총수, `{s}`/`{S}` 남은/시작 여분 잉크, `{u}` 되감기 횟수, `{m}` 돌아오는 칩 수, `{t}` 시도 번호, `{color}` 색 이름, `{shape}` 기호 이름
4) 조사: 색 이름 뒤 조사 직결 금지 ("보라은" 오류 방지) → `{color} 방울은`, `{color} 칩을` 처럼 고정 명사 뒤에 조사
5) 감탄·사과 금지: "아깝다!", "죄송" 0건. 성공 감탄은 "완성!" 1종만
6) 위치 표기: `판·영역` = 판 화면 고정 영역 / `겹침·이름` = 판 위 겹침 층 / `토스트` = 2초 알림 / `판 칸`·`알림 영역` = 화면 낭독 전용

글자 수 상한 계산 (360px 1줄 기준)

| 형식 | 글자 크기·굵기 | 사용 폭(px) | 줄 | 상한 한/영(자) | 산식 |
|---|---|---:|---:|---:|---|
| 제목 18 | 18px 700 | 328 | 1 | 18 / 36 | 360 − 좌우 여백 16×2 = 328 |
| 본문 16 | 16px 400 | 328 | 1 | 20 / 41 | 한글 1자 ≈ 1em, 영문 1자 ≈ 0.5em |
| 보조 14 | 14px 400 | 328 | 1 | 23 / 46 | 같음 |
| 반폭 버튼 | 16px 700 | 142 | 1 | 8 / 17 | (328 − 간격 12) ÷ 2 − 안쪽 여백 8×2 |
| 전폭 버튼 | 16px 700 | 296 | 1 | 18 / 37 | 328 − 안쪽 여백 16×2 |
| 본문 2줄 | 16px 400 | 590 | 2 | 36 / 73 | 328 × 2 × 0.9 (줄바꿈 손실 10%) |
| 낭독 | - | - | - | - | 화면 표시 없음 |

- 상한 글자 수 = 계산값 [추정: 평균 글자 폭 가정]. 판정은 '측정 px ≤ 사용 폭' 으로 함 [확인: 브라우저 canvas `measureText`, 10장]
- 측정 열 = `한 px / 영 px ≤ 사용 폭`, 자리표시자는 최악값(숫자 `12`, 색 `보라`/`Purple`, 기호 `물결 두 줄`/`double wave`)으로 채워 측정
- 버튼 44px 높이·터치 대상 = M2 소관, 이 표는 글자 폭만 보장

### 3.1 로딩 (4개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `app.name` | 판·머리줄 | 덧칠 순서 | Tint Order | 제목 18 | 18 / 36 | 78 / 89 ≤ 328 |
| `load.progress` | 판·안내줄 | 잉크를 준비하고 있어요 | Getting the ink ready | 본문 16 | 20 / 41 | 171 / 155 ≤ 328 |
| `load.ready` | 판·안내줄 | 칩을 골라 첫 방울을 떨어뜨리세요 | Pick a chip and drop your first ink | 본문 16 | 20 / 41 | 247 / 249 ≤ 328 |
| `load.resume` | 토스트 | 하던 판을 이어서 해요 | Picking up where you left off | 본문 16 | 20 / 41 | 161 / 212 ≤ 328 |

### 3.2 입문 3판 (벗기기 → 칠하기) (18개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `intro.step` | 판·머리줄 | 입문 {i}/3 | Intro {i} of 3 | 보조 14 | 23 / 46 | 62 / 80 ≤ 328 |
| `intro.p1.title` | 겹침·입문 | 맨 위 방울 벗기기 | Peel the top drop | 제목 18 | 18 / 36 | 145 / 152 ≤ 328 |
| `intro.p1.body` | 판·안내줄 | 십자가 온전한 색이 맨 위예요. 눌러 보세요 | The color with a full cross is on top. Tap it | 본문 16 | 20 / 41 | 309 / 308 ≤ 328 |
| `intro.p2.title` | 겹침·입문 | 맨 위부터 하나씩 | One layer at a time | 제목 18 | 18 / 36 | 139 / 166 ≤ 328 |
| `intro.p2.body` | 판·안내줄 | 벗길 때마다 아래 색이 드러나요 | Each peel shows the color below | 본문 16 | 20 / 41 | 231 / 240 ≤ 328 |
| `intro.p3.title` | 겹침·입문 | 가장자리의 잘린 십자 | Cut-off crosses at the edge | 제목 18 | 18 / 36 | 175 / 234 ≤ 328 |
| `intro.p3.body` | 판·안내줄 | 가장자리에선 잘린 십자도 맨 위일 수 있어요 | At the edge, a cut-off cross can be on top | 본문 16 | 20 / 41 | 322 / 308 ≤ 328 |
| `intro.peel.ok` | 판·안내줄 | 벗겼어요. 아래 색이 보여요 | Peeled. Now you see the color below | 본문 16 | 20 / 41 | 196 / 272 ≤ 328 |
| `intro.peel.blocked` | 판·안내줄 | {color} 방울은 아래에 깔려 있어요. 노란 테두리부터 벗기세요 | {color} is underneath. Peel the yellow-outlined one first | 본문 2줄 | 36 / 73 | 427 / 402 ≤ 590 |
| `intro.peel.done` | 겹침·입문 | 벗긴 순서를 거꾸로 하면 칠할 순서예요 | Reverse your peel order to get the paint order | 본문 2줄 | 36 / 73 | 284 / 339 ≤ 590 |
| `intro.paint.title` | 겹침·입문 | 이제 같은 무늬를 칠해요 | Now paint the same pattern | 제목 18 | 18 / 36 | 199 / 244 ≤ 328 |
| `intro.paint.body` | 판·안내줄 | 칩을 고르고 칸을 눌러 방울을 떨어뜨리세요 | Pick a chip, then tap a cell to drop it | 본문 16 | 20 / 41 | 316 / 269 ≤ 328 |
| `intro.matchbar` | 판·상태줄 | 일치 {m}/{N}칸 | Match {m}/{N} cells | 보조 14 | 23 / 46 | 76 / 105 ≤ 328 |
| `intro.rule.spread` | 겹침·입문 | 방울은 그 칸과 위·아래·왼쪽·오른쪽으로 번져요 | A drop spreads to its cell and the 4 next to it | 본문 2줄 | 36 / 73 | 337 / 332 ≤ 590 |
| `intro.rule.cover` | 겹침·입문 | 나중에 떨어진 색이 먼저 색을 덮어요 | A later drop covers an earlier one | 본문 16 | 20 / 41 | 268 / 246 ≤ 328 |
| `intro.rule.one` | 겹침·입문 | 색마다 방울은 1개예요 | Each color has one drop | 본문 16 | 20 / 41 | 164 / 178 ≤ 328 |
| `intro.start.btn` | 겹침·입문 | 시작하기 | Start | 반폭 버튼 | 8 / 17 | 64 / 36 ≤ 142 |
| `intro.skip.btn` | 겹침·입문 | 입문 건너뛰기 | Skip intro | 반폭 버튼 | 8 / 17 | 102 / 74 ≤ 142 |

### 3.3 판 안내 (32개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `board.target.label` | 판·목표판 | 목표판 | Target | 보조 14 | 23 / 46 | 42 / 39 ≤ 328 |
| `board.target.sub` | 판·목표판 | 이 무늬를 만드세요 | Make this pattern | 보조 14 | 23 / 46 | 122 / 112 ≤ 328 |
| `board.target.zoom.btn` | 판·목표판 | 목표판 크게 | Enlarge target | 반폭 버튼 | 8 / 17 | 86 / 108 ≤ 142 |
| `board.target.unzoom.btn` | 판·목표판 | 목표판 작게 | Shrink target | 반폭 버튼 | 8 / 17 | 86 / 100 ≤ 142 |
| `board.mine.label` | 판·내 판 | 내 판 | Your board | 보조 14 | 23 / 46 | 33 / 70 ≤ 328 |
| `board.chips.label` | 판·칩 줄 | 칩 · 색마다 1개 | Chips · one per color | 보조 14 | 23 / 46 | 96 / 134 ≤ 328 |
| `board.chip.selected` | 판·안내줄 | {color} 칩을 골랐어요. 칸을 누르세요 | {color} chip picked. Tap a cell | 본문 16 | 20 / 41 | 250 / 212 ≤ 328 |
| `board.chip.used` | 판·칩 줄 | {k}번째 | #{k} | 보조 14 | 23 / 46 | 43 / 24 ≤ 328 |
| `board.spare` | 판·상태줄 | 여분 잉크 {s}/{S} | Spare ink {s}/{S} | 보조 14 | 23 / 46 | 102 / 100 ≤ 328 |
| `board.spare.practice` | 판·상태줄 | 여분 잉크 무제한 · 연습 | Unlimited spare ink · practice | 보조 14 | 23 / 46 | 149 / 186 ≤ 328 |
| `board.day.light` | 판·머리줄 | 오늘의 판 · 가벼운 판 | Today's puzzle · light | 보조 14 | 23 / 46 | 135 / 132 ≤ 328 |
| `board.day.medium` | 판·머리줄 | 오늘의 판 · 보통 판 | Today's puzzle · medium | 보조 14 | 23 / 46 | 121 / 156 ≤ 328 |
| `board.day.deep` | 판·머리줄 | 오늘의 판 · 깊은 판 | Today's puzzle · deep | 보조 14 | 23 / 46 | 121 / 136 ≤ 328 |
| `board.size` | 판·머리줄 | {N}×{N} · 방울 {K}개 | {N}×{N} · {K} drops | 보조 14 | 23 / 46 | 100 / 95 ≤ 328 |
| `board.spec.spare` | 판·안내줄 | 여분 잉크 {S}개 · 되감을 때마다 1개 써요 | {S} spare ink · each rewind uses 1 | 본문 16 | 20 / 41 | 293 / 243 ≤ 328 |
| `board.spec.deep` | 판·안내줄 | 깊은 판은 순서를 한 번 추리해야 풀려요 | Deep puzzles need one order deduction | 본문 16 | 20 / 41 | 290 / 295 ≤ 328 |
| `board.rules.btn` | 판·머리줄 | 규칙 | Rules | 반폭 버튼 | 8 / 17 | 32 / 41 ≤ 142 |
| `board.hint.btn` | 판·하단 | 근거 보기 | Show a clue | 반폭 버튼 | 8 / 17 | 70 / 92 ≤ 142 |
| `board.hint.left` | 판·하단 | 근거 보기 {h}번 남음 | {h} clue left | 보조 14 | 23 / 46 | 128 / 71 ≤ 328 |
| `board.hint.shown` | 판·안내줄 | 깜빡이는 칸을 보세요 · {rule} | Look at the blinking cell · {rule} | 본문 16 | 20 / 41 | 240 / 232 ≤ 328 |
| `hint.rule.shape` | 판·안내줄 | 모양: 십자는 그 색이 보이는 칸을 모두 덮어요 | Shape: a cross covers every cell of its color | 본문 2줄 | 36 / 73 | 331 / 314 ≤ 590 |
| `hint.rule.blank` | 판·안내줄 | 빈칸: 십자가 빈칸에 닿는 자리엔 못 놓아요 | Blank: a cross can't touch a blank cell | 본문 2줄 | 36 / 73 | 309 / 273 ≤ 590 |
| `hint.rule.taken` | 판·안내줄 | 자리 차지: 다른 방울 자리로 정해진 칸엔 못 놓아요 | Taken: you can't drop on a cell another drop owns | 본문 2줄 | 36 / 73 | 369 / 368 ≤ 590 |
| `hint.rule.order` | 판·안내줄 | 순서: 내 십자 안에 보이는 다른 색은 나보다 나중이에요 | Order: another color inside your cross came later | 본문 2줄 | 36 / 73 | 401 / 359 ≤ 590 |
| `board.giveup.btn` | 판·하단 | 포기 | Give up | 반폭 버튼 | 8 / 17 | 32 / 59 ≤ 142 |
| `board.giveup.confirm` | 겹침·확인 | 이 판을 포기할까요? 실패로 남아요 | Give up this puzzle? It counts as unsolved | 본문 2줄 | 36 / 73 | 254 / 307 ≤ 590 |
| `board.giveup.yes` | 겹침·확인 | 포기하기 | Give up | 반폭 버튼 | 8 / 17 | 64 / 59 ≤ 142 |
| `board.giveup.no` | 겹침·확인 | 계속 풀기 | Keep playing | 반폭 버튼 | 8 / 17 | 70 / 99 ≤ 142 |
| `board.footer.privacy` | 판·바닥줄 | 개인정보 처리방침 | Privacy policy | 보조 14 | 23 / 46 | 117 / 86 ≤ 328 |
| `board.legend.x` | 판·범례 | × 비어 있어야 하는 칸 | × should be blank | 보조 14 | 23 / 46 | 141 / 117 ≤ 328 |
| `board.legend.o` | 판·범례 | ○ 칠해져야 하는 칸 | ○ should be colored | 보조 14 | 23 / 46 | 127 / 135 ≤ 328 |
| `board.legend.d` | 판·범례 | △ 다른 색이 보여야 하는 칸 | △ should show another color | 보조 14 | 23 / 46 | 179 / 190 ≤ 328 |

### 3.4 되감기 (8개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `rewind.how` | 판·안내줄 | 방울 표식을 누르면 그 방울부터 되감아요 | Tap a drop marker to rewind from it | 본문 16 | 20 / 41 | 300 / 264 ≤ 328 |
| `rewind.preview` | 판·안내줄 | {k}번째부터 {m}개가 칩으로 돌아와요 | Drops from #{k} go back: {m} chips | 본문 16 | 20 / 41 | 260 / 250 ≤ 328 |
| `rewind.preview.cost` | 판·안내줄 | 여분 잉크 {a} → {b} | Spare ink {a} → {b} | 보조 14 | 23 / 46 | 120 / 118 ≤ 328 |
| `rewind.confirm.btn` | 판·하단 | 되감기 | Rewind | 반폭 버튼 | 8 / 17 | 48 / 56 ≤ 142 |
| `rewind.cancel.btn` | 판·하단 | 취소 | Cancel | 반폭 버튼 | 8 / 17 | 32 / 50 ≤ 142 |
| `rewind.done` | 토스트 | 되감았어요. 칩 {m}개가 돌아왔어요 | Rewound. {m} chips are back | 본문 16 | 20 / 41 | 246 / 204 ≤ 328 |
| `rewind.cost.note` | 겹침·규칙 | 1개만 되감아도 여분 잉크 1개를 써요 | Even a 1-drop rewind uses 1 spare ink | 본문 16 | 20 / 41 | 270 / 280 ≤ 328 |
| `rewind.usedchip` | 판·안내줄 | {k}번째 방울 · 누르면 되감기 미리 보기 | Drop #{k}. Tap to preview a rewind | 본문 16 | 20 / 41 | 279 / 253 ≤ 328 |

### 3.5 불일치·실패 (17개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `mismatch.head` | 판·안내줄 | 다른 칸 {n}개 | {n} cells differ | 제목 18 | 18 / 36 | 106 / 117 ≤ 328 |
| `mismatch.split.B` | 판·안내줄 | {k}번째 방울부터 되감으면 고칠 수 있어요 | Rewind from drop #{k} to fix it | 본문 16 | 20 / 41 | 302 / 223 ≤ 328 |
| `mismatch.split.A` | 판·안내줄 | {k}번째 방울이나 그 앞에서 갈렸어요 | It went off at drop #{k} or earlier | 본문 16 | 20 / 41 | 264 / 239 ≤ 328 |
| `mismatch.count` | 판·범례 | × {x}칸 · ○ {o}칸 · △ {d}칸 | × {x} · ○ {o} · △ {d} | 보조 14 | 23 / 46 | 167 / 125 ≤ 328 |
| `mismatch.tri` | 판·안내줄 | △ 칸은 두 방울의 위아래가 바뀐 칸이에요 | △ means two drops are stacked the wrong way | 본문 2줄 | 36 / 73 | 306 / 350 ≤ 590 |
| `mismatch.spare` | 판·상태줄 | 여분 잉크 {s}개 남음 | {s} spare ink left | 보조 14 | 23 / 46 | 128 / 103 ≤ 328 |
| `fail.head` | 겹침·결과 | 여분 잉크를 다 썼어요 | You're out of spare ink | 제목 18 | 18 / 36 | 181 / 196 ≤ 328 |
| `fail.sub` | 겹침·결과 | 다른 칸 {n}개 · {k}번째 방울이나 그 앞에서 갈림 | {n} cells differ · went off at #{k} or earlier | 본문 2줄 | 36 / 73 | 340 / 296 ≤ 590 |
| `fail.giveup.head` | 겹침·결과 | 이 판을 포기했어요 | You gave up this puzzle | 제목 18 | 18 / 36 | 157 / 205 ≤ 328 |
| `fail.retry.btn` | 겹침·결과 | 재도전 | Try again | 반폭 버튼 | 8 / 17 | 48 / 71 ≤ 142 |
| `fail.answer.btn` | 겹침·결과 | 정답 보기 | Show answer | 반폭 버튼 | 8 / 17 | 70 / 101 ≤ 142 |
| `fail.answer.note` | 겹침·결과 | 정답을 보면 이 판은 별 없이 기록돼요 | Viewing the answer records this puzzle without stars | 본문 2줄 | 36 / 73 | 274 / 384 ≤ 590 |
| `fail.last.btn` | 겹침·결과 | 직전 시도 보기 | View last try | 반폭 버튼 | 8 / 17 | 107 / 96 ≤ 142 |
| `fail.next.btn` | 판·하단 고정 | 다음 판 | Next puzzle | 전폭 버튼 | 18 / 37 | 54 / 90 ≤ 296 |
| `answer.playing` | 판·내 판 | 정답 재생 {i}/{K} | Answer replay {i}/{K} | 보조 14 | 23 / 46 | 102 / 131 ≤ 328 |
| `last.label` | 판·내 판 | 직전 시도 · 보기만 가능 | Last try · view only | 보조 14 | 23 / 46 | 149 / 120 ≤ 328 |
| `retry.started` | 토스트 | {t}번째 시도예요. 여분 잉크가 다시 {S}개예요 | Try {t}. Spare ink reset to {S} | 본문 16 | 20 / 41 | 323 / 205 ≤ 328 |

### 3.6 클리어 = 완성 (12개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `clear.head` | 겹침·결과 | 완성! | Solved! | 제목 18 | 18 / 36 | 42 / 63 ≤ 328 |
| `clear.replaying` | 판·내 판 | 떨어진 순서대로 다시 번지는 중 {i}/{K} | Replaying your drops {i}/{K} | 보조 14 | 23 / 46 | 243 / 177 ≤ 328 |
| `clear.key` | 겹침·결과 | 열쇠 방울: {k}번째 {color} | Key drop: #{k} {color} | 본문 16 | 20 / 41 | 166 / 154 ≤ 328 |
| `clear.key.last` | 겹침·결과 | 열쇠 방울: 마지막으로 자리가 정해진 방울 | Key drop: the last one to find its spot | 본문 2줄 | 36 / 73 | 304 / 275 ≤ 590 |
| `clear.stars` | 겹침·결과 | {stars} · 되감기 {u}번 | {stars} · {u} rewinds | 본문 16 | 20 / 41 | 150 / 142 ≤ 328 |
| `clear.label.practice` | 겹침·결과 | 연습 판 · 별 없음 | Practice · no stars | 보조 14 | 23 / 46 | 107 / 113 ≤ 328 |
| `clear.label.retry` | 겹침·결과 | 재도전으로 완성 | Solved on a retry | 보조 14 | 23 / 46 | 103 / 110 ≤ 328 |
| `clear.label.answer` | 겹침·결과 | 정답 본 뒤 완성 | Solved after viewing answer | 보조 14 | 23 / 46 | 99 / 178 ≤ 328 |
| `clear.label.hint` | 겹침·결과 | 근거 보기 사용 | Clue used | 보조 14 | 23 / 46 | 94 / 63 ≤ 328 |
| `clear.replay.btn` | 겹침·결과 | 덧칠 다시 보기 | Replay my drops | 반폭 버튼 | 8 / 17 | 107 / 129 ≤ 142 |
| `clear.share.btn` | 겹침·결과 | 결과 공유 | Share result | 반폭 버튼 | 8 / 17 | 70 / 91 ≤ 142 |
| `clear.next.btn` | 판·하단 고정 | 다음 판 | Next puzzle | 전폭 버튼 | 18 / 37 | 54 / 90 ≤ 296 |

### 3.7 별 기준 (6개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `stars.title` | 겹침·결과 | 별 기준 | How stars work | 본문 16 | 20 / 41 | 54 / 113 ≤ 328 |
| `stars.3` | 겹침·결과 | ★★★ 되감기 0번 | ★★★ no rewinds | 보조 14 | 23 / 46 | 116 / 117 ≤ 328 |
| `stars.2` | 겹침·결과 | ★★☆ 되감기 1번 | ★★☆ 1 rewind | 보조 14 | 23 / 46 | 116 / 102 ≤ 328 |
| `stars.1` | 겹침·결과 | ★☆☆ 되감기 2번 이상 | ★☆☆ 2 or more rewinds | 보조 14 | 23 / 46 | 148 / 164 ≤ 328 |
| `stars.time` | 겹침·결과 | 시간은 별에 영향이 없어요 | Time doesn't affect stars | 보조 14 | 23 / 46 | 169 / 156 ≤ 328 |
| `stars.first` | 겹침·결과 | 판 목록엔 첫 시도 결과만 남아요 | The puzzle list keeps your first try | 보조 14 | 23 / 46 | 207 / 216 ≤ 328 |

### 3.8 공유 (5개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `share.preview.label` | 겹침·공유 | 공유될 내용 | What you'll share | 보조 14 | 23 / 46 | 75 / 110 ≤ 328 |
| `share.nospoil` | 겹침·공유 | 정답 칸과 색은 들어가지 않아요 | No answer cells or colors are included | 보조 14 | 23 / 46 | 202 / 245 ≤ 328 |
| `share.copy.btn` | 겹침·공유 | 복사하기 | Copy | 반폭 버튼 | 8 / 17 | 64 / 39 ≤ 142 |
| `share.copied` | 토스트 | 복사했어요. 원하는 곳에 붙여 넣으세요 | Copied. Paste it anywhere | 본문 16 | 20 / 41 | 282 / 188 ≤ 328 |
| `share.close.btn` | 겹침·공유 | 닫기 | Close | 반폭 버튼 | 8 / 17 | 32 / 41 ≤ 142 |

### 3.9 다음 판 (5개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `next.btn` | 판·하단 고정 | 다음 판 | Next puzzle | 전폭 버튼 | 18 / 37 | 54 / 90 ≤ 296 |
| `next.daily.done` | 겹침·결과 | 오늘의 판을 마쳤어요 | You've finished today's puzzle | 본문 16 | 20 / 41 | 155 / 216 ≤ 328 |
| `next.daily.wait` | 겹침·결과 | 새 판까지 {hh}시간 {mm}분 | Next puzzle in {hh}h {mm}m | 보조 14 | 23 / 46 | 144 / 152 ≤ 328 |
| `next.practice.btn` | 판·하단 고정 | 연습 판 풀기 | Play a practice puzzle | 전폭 버튼 | 18 / 37 | 91 / 165 ≤ 296 |
| `next.all.done` | 겹침·결과 | 준비된 판을 모두 풀었어요 | You've solved every puzzle here | 본문 16 | 20 / 41 | 193 / 232 ≤ 328 |

### 3.10 설정 (20개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `settings.btn` | 판·머리줄 | 설정 | Settings | 반폭 버튼 | 8 / 17 | 32 / 62 ≤ 142 |
| `settings.title` | 겹침·설정 | 설정 | Settings | 제목 18 | 18 / 36 | 36 / 69 ≤ 328 |
| `settings.sound` | 겹침·설정 | 소리 | Sound | 본문 16 | 20 / 41 | 32 / 46 ≤ 328 |
| `settings.motion` | 겹침·설정 | 움직임 줄이기 | Reduce motion | 본문 16 | 20 / 41 | 102 / 110 ≤ 328 |
| `settings.motion.desc` | 겹침·설정 | 다시 번짐 연출을 건너뛰어요 | Skips the replay animation | 보조 14 | 23 / 46 | 183 / 169 ≤ 328 |
| `settings.bigtarget` | 겹침·설정 | 목표판 늘 크게 | Always show a large target | 본문 16 | 20 / 41 | 107 / 197 ≤ 328 |
| `settings.lang` | 겹침·설정 | 언어 | Language | 본문 16 | 20 / 41 | 32 / 71 ≤ 328 |
| `settings.lang.ko` | 겹침·설정 | 한국어 | 한국어 | 반폭 버튼 | 8 / 17 | 48 / 48 ≤ 142 |
| `settings.lang.en` | 겹침·설정 | English | English | 반폭 버튼 | 8 / 17 | 54 / 54 ≤ 142 |
| `settings.rules.btn` | 겹침·설정 | 규칙 다시 보기 | See the rules | 전폭 버튼 | 18 / 37 | 107 / 99 ≤ 296 |
| `settings.intro.btn` | 겹침·설정 | 입문 다시 하기 | Replay the intro | 전폭 버튼 | 18 / 37 | 107 / 123 ≤ 296 |
| `settings.mode.btn` | 겹침·설정 | 다른 놀이: 연쇄 번짐 | Other mode: Chain Bloom | 전폭 버튼 | 18 / 37 | 149 / 200 ≤ 296 |
| `settings.reset.btn` | 겹침·설정 | 기록 지우기 | Clear progress | 전폭 버튼 | 18 / 37 | 86 / 110 ≤ 296 |
| `settings.reset.confirm` | 겹침·확인 | 별·연속 기록·진행이 모두 지워져요. 되돌릴 수 없어요 | Stars, streak, and progress will be deleted for good | 본문 2줄 | 36 / 73 | 380 / 374 ≤ 590 |
| `settings.reset.yes` | 겹침·확인 | 지우기 | Delete | 반폭 버튼 | 8 / 17 | 48 / 49 ≤ 142 |
| `settings.reset.no` | 겹침·확인 | 취소 | Cancel | 반폭 버튼 | 8 / 17 | 32 / 50 ≤ 142 |
| `settings.reset.done` | 토스트 | 기록을 지웠어요 | Progress cleared | 본문 16 | 20 / 41 | 118 / 119 ≤ 328 |
| `settings.storage.note` | 겹침·설정 | 진행 기록은 이 브라우저에만 저장돼요 | Progress is saved only in this browser | 보조 14 | 23 / 46 | 244 / 240 ≤ 328 |
| `settings.privacy.link` | 겹침·설정 | 개인정보 처리방침 | Privacy policy | 본문 16 | 20 / 41 | 134 / 98 ≤ 328 |
| `settings.close.btn` | 겹침·설정 | 판으로 돌아가기 | Back to the puzzle | 전폭 버튼 | 18 / 37 | 118 / 142 ≤ 296 |

### 3.11 소리 (6개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `sound.on` | 겹침·설정 | 켜짐 | On | 보조 14 | 23 / 46 | 28 / 19 ≤ 328 |
| `sound.off` | 겹침·설정 | 꺼짐 | Off | 보조 14 | 23 / 46 | 28 / 20 ≤ 328 |
| `sound.mute.btn` | 판·머리줄 (화면낭독) | 소리 끄기 | Mute | 낭독 | - | - |
| `sound.unmute.btn` | 판·머리줄 (화면낭독) | 소리 켜기 | Unmute | 낭독 | - | - |
| `sound.toast.off` | 토스트 | 소리를 껐어요 | Sound off | 본문 16 | 20 / 41 | 102 / 71 ≤ 328 |
| `sound.toast.on` | 토스트 | 소리를 켰어요 | Sound on | 본문 16 | 20 / 41 | 102 / 71 ≤ 328 |

### 3.12 접근성 (화면 낭독) (16개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `a11y.cell` | 판 칸 | {r}행 {c}열, {color} {shape} | Row {r}, column {c}, {color} {shape} | 낭독 | - | - |
| `a11y.cell.blank` | 판 칸 | {r}행 {c}열, 빈칸 | Row {r}, column {c}, blank | 낭독 | - | - |
| `a11y.cell.mark` | 판 칸 | {r}행 {c}열, {mark} | Row {r}, column {c}, {mark} | 낭독 | - | - |
| `a11y.chip` | 칩 줄 | {color} {shape} 칩 | {color} {shape} chip | 낭독 | - | - |
| `a11y.chip.used` | 칩 줄 | {color} 칩, {k}번째로 놓음 | {color} chip, dropped #{k} | 낭독 | - | - |
| `a11y.marker` | 내 판 | {k}번째 방울 표식. 누르면 되감기 미리 보기 | Drop #{k} marker. Tap to preview a rewind | 낭독 | - | - |
| `a11y.live.mismatch` | 알림 영역 | 다른 칸 {n}개. {split} | {n} cells differ. {split} | 낭독 | - | - |
| `a11y.live.clear` | 알림 영역 | 완성. 별 {st}개, 되감기 {u}번 | Solved. {st} stars, {u} rewinds | 낭독 | - | - |
| `a11y.live.fail` | 알림 영역 | 실패. 재도전이나 정답 보기를 고르세요 | Not solved. Choose Try again or Show answer | 낭독 | - | - |
| `a11y.keys` | 겹침·규칙 | 화살표: 칸 이동 · Enter: 놓기 · 1~6: 칩 · Z: 되감기 | Arrows: move · Enter: drop · 1–6: chip · Z: rewind | 낭독 | - | - |
| `color.R` | 칩·칸 | 빨강 마름모 | red diamond | 낭독 | - | - |
| `color.B` | 칩·칸 | 파랑 물결 두 줄 | blue double wave | 낭독 | - | - |
| `color.Y` | 칩·칸 | 노랑 세로 막대 | yellow bar | 낭독 | - | - |
| `color.G` | 칩·칸 | 초록 반원 | green half-circle | 낭독 | - | - |
| `color.P` | 칩·칸 | 보라 점 네 개 | purple four dots | 낭독 | - | - |
| `color.O` | 칩·칸 | 주황 꺾쇠 | orange chevron | 낭독 | - | - |

### 3.13 재방문 (4개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `revisit.welcome` | 토스트 | 오늘의 판이 열렸어요 | Today's puzzle is ready | 본문 16 | 20 / 41 | 155 / 166 ≤ 328 |
| `revisit.solved` | 판·머리줄 | 오늘의 판 완성 · {stars} | Today's puzzle solved · {stars} | 보조 14 | 23 / 46 | 149 / 192 ≤ 328 |
| `revisit.streak` | 판·머리줄 | 연속 {d}일 | {d}-day streak | 보조 14 | 23 / 46 | 62 / 86 ≤ 328 |
| `revisit.streak.new` | 토스트 | 오늘 판을 풀면 연속 1일부터 다시 세요 | Solve today's puzzle to start a new streak | 본문 2줄 | 36 / 73 | 283 / 303 ≤ 590 |

### 3.14 오프라인 (2개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `offline.banner` | 판·머리줄 띠 | 오프라인이에요. 판은 계속 풀 수 있어요 | You're offline. You can keep playing | 본문 16 | 20 / 41 | 288 / 258 ≤ 328 |
| `offline.back` | 토스트 | 다시 연결됐어요 | Back online | 본문 16 | 20 / 41 | 118 / 83 ≤ 328 |

### 3.15 광고 휴식 전후 (4개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `ad.before` | 겹침·광고 | 잠깐 쉬어 가요. 광고 뒤에 다음 판이 열려요 | Quick break. Next puzzle after the ad | 본문 2줄 | 36 / 73 | 315 / 274 ≤ 590 |
| `ad.label` | 겹침·광고 | 광고 | Ad | 보조 14 | 23 / 46 | 28 / 18 ≤ 328 |
| `ad.after` | 토스트 | 다음 판이 준비됐어요 | Your next puzzle is ready | 본문 16 | 20 / 41 | 155 / 182 ≤ 328 |
| `ad.kept` | 토스트 | 판은 두고 간 그대로예요 | Your board is just as you left it | 본문 16 | 20 / 41 | 177 / 225 ≤ 328 |

### 3.16 대조 모드 (연쇄 번짐) (21개)

| 키 | 위치 | 한국어 | 영어 | 형식 | 상한 한/영(자) | 측정 한/영(px) |
|---|---|---|---|---|---:|---:|
| `chain.name` | 판·머리줄 | 연쇄 번짐 | Chain Bloom | 제목 18 | 18 / 36 | 78 / 110 ≤ 328 |
| `chain.intro` | 판·안내줄 | 빈 칸을 한 번 눌러 먹물을 떨어뜨려요 | Tap one empty cell to drop ink | 본문 16 | 20 / 41 | 274 / 226 ≤ 328 |
| `chain.intro2` | 판·안내줄 | 닿은 알이 터지며 제 모양으로 번져요 | Beads it touches burst in their own shape | 본문 16 | 20 / 41 | 268 / 305 ≤ 328 |
| `chain.goal` | 판·안내줄 | 알을 모두 터뜨리세요 | Burst every bead | 본문 16 | 20 / 41 | 155 / 123 ≤ 328 |
| `chain.tries` | 판·상태줄 | 시도 {t}/3 | Try {t} of 3 | 보조 14 | 23 / 46 | 62 / 69 ≤ 328 |
| `chain.left` | 판·상태줄 | 남은 알 {n}개 | {n} beads left | 보조 14 | 23 / 46 | 81 / 83 ≤ 328 |
| `chain.shape.ink` | 판·범례 | 먹물: 십자 | Ink: cross | 보조 14 | 23 / 46 | 64 / 59 ≤ 328 |
| `chain.shape.R` | 판·범례 | 빨강: 십자 | Red: cross | 보조 14 | 23 / 46 | 64 / 64 ≤ 328 |
| `chain.shape.B` | 판·범례 | 파랑: 가로 2칸씩 | Blue: 2 cells sideways | 보조 14 | 23 / 46 | 105 / 136 ≤ 328 |
| `chain.shape.Y` | 판·범례 | 노랑: 세로 2칸씩 | Yellow: 2 cells up and down | 보조 14 | 23 / 46 | 105 / 178 ≤ 328 |
| `chain.shape.G` | 판·범례 | 초록: 대각 1칸 | Green: 1 cell diagonally | 보조 14 | 23 / 46 | 91 / 149 ≤ 328 |
| `chain.preview` | 판·안내줄 | 여기에 떨어뜨릴까요? 한 번 더 누르세요 | Drop here? Tap again to confirm | 본문 16 | 20 / 41 | 291 / 238 ≤ 328 |
| `chain.count` | 판·내 판 | 연쇄 {c} | Chain ×{c} | 제목 18 | 18 / 36 | 63 / 88 ≤ 328 |
| `chain.miss` | 판·안내줄 | 알 {n}개가 남았어요. 노란 테두리 알을 보세요 | {n} beads left. See the yellow-outlined ones | 본문 2줄 | 36 / 73 | 327 / 317 ≤ 590 |
| `chain.miss.fix` | 판·안내줄 | 남은 알에 닿는 빈 칸을 찾아 다시 눌러요 | Find an empty cell that reaches them | 본문 16 | 20 / 41 | 295 / 272 ≤ 328 |
| `chain.fail.head` | 겹침·결과 | 시도 3번을 다 썼어요 | You've used all 3 tries | 제목 18 | 18 / 36 | 173 / 188 ≤ 328 |
| `chain.clear.head` | 겹침·결과 | 연쇄 완성! | Chain complete! | 제목 18 | 18 / 36 | 84 / 140 ≤ 328 |
| `chain.clear.sub` | 겹침·결과 | {t}번째 시도에 성공 | Solved on try {t} | 보조 14 | 23 / 46 | 123 / 106 ≤ 328 |
| `chain.stars.rule` | 겹침·결과 | ★★★ 1번 · ★★☆ 2번 · ★☆☆ 3번째 시도 | ★★★ try 1 · ★★☆ try 2 · ★☆☆ try 3 | 보조 14 | 23 / 46 | 279 / 256 ≤ 328 |
| `chain.back.btn` | 겹침·설정 | 덧칠 순서로 돌아가기 | Back to Tint Order | 전폭 버튼 | 18 / 37 | 155 / 142 ≤ 296 |
| `chain.separate` | 겹침·설정 | 연쇄 번짐 기록은 따로 저장돼요 | Chain Bloom progress is saved separately | 보조 14 | 23 / 46 | 202 / 265 ≤ 328 |
## 4. 오류·예외 문구 (원인 + 해결)

- 구조: 1문장 = 무엇이 잘못됨, 2문장 = 어떻게 고침 (자동 처리면 "~로 가요" 로 결과 안내)
- 위치: 판·안내줄 (판 조작 오류) / 토스트 (저장·소리·광고·연결) / 겹침·확인 (비가역)
- 엔진 반환 문자열(예 `'지금은 방울을 놓을 수 없음 (불일치)'`)은 화면에 그대로 내지 않음 → 아래 키로 대응 (7장 #20~#24)
- 형식: 전부 '본문 2줄' (사용 폭 590px)

| 키 | 무엇이 잘못됨 | 한국어 (원인 + 해결) | 영어 | 발생 조건 | 측정 한/영(px) |
|---|---|---|---|---|---:|
| `err.place.nochip` | 칩을 안 고르고 칸을 누름 | 고른 칩이 없어요. 아래 칩 줄에서 색을 먼저 누르세요 | No chip picked. Tap a color in the chip row first | UI: chip 미선택 | 385 / 349 ≤ 590 |
| `err.place.colorused` | 이미 놓은 색을 다시 놓으려 함 | {color} 방울은 이미 놓았어요. 다른 칩을 고르거나 되감으세요 | {color} is already down. Pick another chip or rewind | 엔진 '색당 방울 1개' | 427 / 377 ≤ 590 |
| `err.place.occupied` | 방울이 있는 칸에 놓으려 함 | 이 칸엔 이미 방울이 있어요. 다른 칸을 누르세요 | This cell already has a drop. Tap another cell | 엔진 '방울이 있는 칸' | 347 / 325 ≤ 590 |
| `err.place.allplaced` | 불일치 표시 중 칸을 누름 | 방울을 다 놓았어요. 방울 표식을 눌러 되감은 뒤 놓으세요 | All drops are down. Tap a marker to rewind first | 엔진 '지금은 방울을 놓을 수 없음 (불일치)' | 417 / 350 ≤ 590 |
| `err.place.ended` | 끝난 판에서 칸을 누름 | 이 판은 끝났어요. 재도전이나 다음 판을 누르세요 | This puzzle is over. Tap Try again or Next puzzle | 엔진 '이미 끝난 판' | 357 / 350 ≤ 590 |
| `err.place.cancel` | 누른 채 칸 밖에서 손을 뗌 | 칸 밖에서 떼서 취소했어요. 칸 안에서 떼면 놓여요 | Canceled. Release inside a cell to drop | UI: 칸 밖 떼기 | 363 / 281 ≤ 590 |
| `err.rewind.empty` | 놓은 방울 없이 되감기 시도 | 되감을 방울이 없어요. 칩을 골라 먼저 놓으세요 | Nothing to rewind. Drop a chip first | 엔진 '놓지 않은 방울' | 341 / 262 ≤ 590 |
| `err.rewind.nospare` | 여분 0개에서 되감기 시도 | 여분 잉크가 없어 되감을 수 없어요. 남은 칩으로 계속 놓으세요 | No spare ink to rewind. Keep dropping your chips | 엔진 '지금은 되감을 수 없음 (진행(여분 없음))' | 454 / 366 ≤ 590 |
| `err.hint.used` | 근거 보기 횟수 소진 | 근거 보기는 시도마다 1번이에요. 재도전하면 다시 쓸 수 있어요 | One clue per try. Try again to get it back | 엔진 '이번 시도의 힌트를 이미 씀' (프로토타입 정책) | 457 / 298 ≤ 590 |
| `err.hint.used.daily` | 근거 보기 횟수 소진 (앱 정책 그날 1회 채택 시) | 오늘 근거 보기를 이미 썼어요. 내일 다시 열려요 | You've used today's clue. It's back tomorrow | 1팀안 "그날 1회" [미검증] | 347 / 322 ≤ 590 |
| `err.hint.phase` | 판 진행 중이 아닐 때 근거 보기 | 근거 보기는 푸는 중에만 돼요. 재도전하면 다시 열려요 | Clues work only while solving. Try again to use one | 엔진 '힌트는 진행 중에만' | 395 / 375 ≤ 590 |
| `err.hint.none` | 풀이기가 다음 근거를 못 냄 (hint() = null) | 지금은 보여 줄 근거가 없어요. 횟수는 그대로예요. 다른 칩부터 놓아 보세요 | No clue for this spot. Your clue isn't used. Try another chip | 엔진 '풀이기가 다음 단계를 내지 못함' | 543 / 430 ≤ 590 |
| `err.answer.phase` | 실패 전 정답 보기 | 정답 보기는 실패한 뒤에 열려요. 끝까지 풀어 보세요 | Show answer opens after a failed try. Keep solving | 엔진 '정답 보기는 실패 뒤에만' | 379 / 369 ≤ 590 |
| `err.retry.phase` | 실패 전 재도전 | 재도전은 실패한 뒤에 열려요. 지금은 되감기를 쓰세요 | Try again opens after a failed try. Use Rewind now | 엔진 '실패한 판만 재도전' | 389 / 368 ≤ 590 |
| `err.share.clipboard` | 클립보드 쓰기 거부 | 자동 복사가 막혔어요. 아래 글상자를 길게 눌러 복사하세요 | Auto-copy was blocked. Press and hold the text to copy | navigator.clipboard 실패 | 427 / 410 ≤ 590 |
| `err.storage.off` | 저장소 사용 불가 (사생활 보호 창 등) | 이 창에선 기록이 저장되지 않아요. 일반 창에서 열면 저장돼요 | Progress can't be saved here. Open in a normal window | localStorage 예외 | 449 / 408 ≤ 590 |
| `err.storage.corrupt` | 저장 기록 손상 | 저장 기록이 손상돼 새로 시작했어요. 반복되면 설정에서 기록을 지우세요 | Saved progress was damaged and reset. If it repeats, clear it in Settings | JSON 파싱 실패 | 529 / 523 ≤ 590 |
| `err.storage.full` | 저장 공간 부족 | 저장 공간이 꽉 차 기록을 못 남겼어요. 브라우저 저장 공간을 비워 주세요 | Storage is full. Free up browser storage to save | QuotaExceededError | 529 / 344 ≤ 590 |
| `err.audio.off` | 소리 장치 없음·차단 | 이 브라우저에선 소리가 나지 않아요. 화면을 한 번 누르면 켜질 수 있어요 | Sound isn't available. Tap the screen once to enable it | AudioContext 없음·suspended | 529 / 393 ≤ 590 |
| `err.load.slow` | 로딩 10초 초과 | 불러오기가 오래 걸려요. 연결을 확인한 뒤 새로 고침하세요 | Loading is slow. Check your connection and reload | 타이머 10초 [미확인: 기준값] | 427 / 371 ≤ 590 |
| `err.load.fail` | 게임 파일 받기 실패 | 게임을 불러오지 못했어요. 연결을 확인하고 새로 고침하세요 | The game didn't load. Check your connection and reload | 자원 로드 오류 | 437 / 416 ≤ 590 |
| `err.ad.fail` | 광고 불러오기 실패·차단 | 광고를 불러오지 못해 바로 다음 판으로 가요 | The ad didn't load, so here's your next puzzle | 포털 SDK 오류 콜백 | 322 / 332 ≤ 590 |
| `err.date.changed` | 풀던 중 날짜 경계 지남 | 날짜가 바뀌어 새 판이 열렸어요. 풀던 판은 연습으로 이어져요 | A new day's puzzle is out. Yours continues as practice | 날짜 경계 [미확인: M1 규칙] | 449 / 393 ≤ 590 |
| `err.screen.narrow` | 폭 320px 미만 | 화면이 좁아요. 세로로 돌리거나 창을 넓혀 주세요 | The screen is too narrow. Rotate or widen the window | matchMedia(max-width:319px) | 357 / 396 ≤ 590 |
| `err.chain.bead` | 연쇄 번짐: 알을 누름 | 알은 누를 수 없어요. 알이 없는 빈 칸을 누르세요 | Beads can't be tapped. Tap an empty cell | chain 알 칸 탭 | 353 / 300 ≤ 590 |

## 5. 실패 안내 재설계 (#6 오해 23.5%)

### 5.1 결론

1) 신규 화면 권장 = **변형 B** "다른 칸 {n}개 · {k}번째 방울부터 되감으면 고칠 수 있어요" (8팀 갈린 지점 대안 정의 채택 조건)
2) 8팀 미채택 시 = **변형 A** "다른 칸 {n}개 · {k}번째 방울이나 그 앞에서 갈렸어요" (엔진 수정 0, 참 100%)
3) 현행 "n번째 방울부터 달라짐"(변형 C) = 신규 화면에서 폐기, E0-0 동결본은 수정 금지라 그대로 둠

### 5.2 문제 정의

- 현행 갈린 지점 = 다른 칸마다 책임 방울(그 칸에 보이는 색)을 구해 낙하 순번 최솟값 → △ 칸에서 **덮은 쪽(나중 방울)** 을 가리킴 [확인: `01_core-rules-spec.md` 4장]
- 오해 정의: 플레이어가 문구를 '되감기 시작점'으로 읽고 그 방울부터 되감았을 때 고칠 수 없는 경우 (갈린 지점 d > 처음 틀린 방울 fw)
- fw = 처음으로 정답에 이를 수 없게 된 방울 순번 = 고칠 수 있는 가장 늦은 되감기 지점 [확인: 열람 `80_gameplay/tools/sim_diverge.py` 정의]

### 5.3 정의별 수치 (불일치 표본 기준)

| 지표 | 현행(기본) 나식 | 현행 라식 | 대안 나식 | 대안 라식 |
|---|---:|---:|---:|---:|
| 불일치 표본 수 | 50,361 | 50,384 | 50,361 | 50,384 |
| d ≤ fw (그 지점부터 되감으면 고침) | 76.5% | 76.6% | 99.4% | 99.6% |
| d > fw (늦게 가리킴 = 오해) | **23.5%** | 23.4% | 0.6% | 0.4% |
| d = fw (정확히 일치) | 76.5% | 76.6% | 13.4% | 10.9% |
| 그 방울 하나만 고쳐 해결 | 1.6% | 1.7% | 19.1% | 20.5% |

- 출처: `docs/80_gameplay/tools/output/sim_diverge.txt` 전체 행 [확인: 열람, 판 275개 × 첫 시도 2방식 × 판당 200회, 시드 20261230]
- 대안 정의 = `sim_engine.diverge_alt` "두 방울 중 먼저 것" [확인: 열람 `sim_engine.py` 79~81행]
- 나식·라식 = 봇 첫 시도 생성 방식 2종 (사람 아님) → 사람 행동 분포에서의 비율 [미확인]

| 요일 묶음 | 현행 오해(나/라) | 대안 오해(나/라) |
|---|---:|---:|
| 월·화 | 6.3% / 5.4% | 0.0% / 0.0% |
| 수·목 | 3.7% / 4.1% | 0.0% / 0.0% |
| 금 | 25.4% / 24.3% | 0.5% / 0.0% |
| 토 | 35.5% / 36.2% | 0.9% / 0.7% |
| 일 | 39.7% / 42.7% | 2.2% / 2.0% |

- 해석: 오해는 깊은 판(금~일)에 몰림 = 순서 추리가 필요한 판에서 안내가 가장 많이 틀림 [확인: 같은 파일 사양별 행]

### 5.4 문구 변형 3종

| 변형 | 한국어 | 영어 | 참 비율 | 엔진 변경 | 판정 |
|:---:|---|---|---:|---|:---:|
| B | 다른 칸 {n}개 · {k}번째 방울부터 되감으면 고칠 수 있어요 | {n} cells differ · Rewind from drop #{k} to fix it | 99.4% / 99.6% | `diverge_alt` 채택 (8팀) | 권장 |
| A | 다른 칸 {n}개 · {k}번째 방울이나 그 앞에서 갈렸어요 | {n} cells differ · It went off at drop #{k} or earlier | 100% | 없음 | 대안 |
| C | {k}번째 방울부터 달라짐 (현행) | - | 76.5% (되감기 시작점으로 읽을 때) | 없음 | 폐기 |
| 금지 | {k}번째 방울이 틀렸어요 | Drop #{k} is wrong | 1.6% | - | 금지 |

- A 참 100% 근거: 현행 정의의 'd ≤ fw' 비율 = 'd = fw' 비율 (전 행 동일) → d < fw 0건 → "d번째이거나 그 앞" 항상 참 [계산: `sim_diverge.txt` 12행 전부 기본 A = 기본 C]
- B 비용: 여분 잉크는 되감는 방울 수와 무관하게 1회 1개 → 더 앞을 가리켜도 여분 손해 0, 다시 놓을 방울만 늘어남 [확인: `01_core-rules-spec.md` 3.1 "마지막 방울 1개만 되감아도 비용 1"]. 늘어나는 방울 수 평균 = [미확인: 미계산]
- A 보조 문구: △ 가 있으면 `mismatch.tri` "△ 칸은 두 방울의 위아래가 바뀐 칸이에요" 함께 표시 → '덮은 쪽만 의심' 오해 감소 [추정]

### 5.5 예시 판 대입 (6×6 예시 판, `01_core-rules-spec.md` 4장 표)

| 낙하 순서 | 오류 | 현행 d | 처음 틀린 방울 fw | 변형 A 표시 | 변형 B 표시 |
|---|---|---:|---:|---|---|
| O → R(3,2) → Y → P → B → G | 위치 | 2 | 2 | 2번째 방울이나 그 앞에서 갈렸어요 | 2번째 방울부터 되감으면 고칠 수 있어요 |
| O → R → Y → B → P → G | 순서 B·P | 5 | 4 | 5번째 방울이나 그 앞에서 갈렸어요 (참) | 4번째 방울부터 되감으면 고칠 수 있어요 |
| P → O → R → Y → B → G | 순서 P·Y | 4 | 1 | 4번째 방울이나 그 앞에서 갈렸어요 (참) | 1번째 방울부터 되감으면 고칠 수 있어요 |

- 현행 d = 8팀 검산값 [확인: `01_core-rules-spec.md` 4장]. fw·변형 B 값 = 순서 조건 손계산 [추정: 8팀 `diverge_alt` 실행 검산 전]
- 둘째·셋째 줄 = 현행 문구 "5번째/4번째 방울부터 달라짐"을 믿고 되감으면 못 고치는 23.5% 유형

### 5.6 표시 흐름 (n = K 판정 뒤에만)

```mermaid
flowchart TD
  A([마지막 방울 놓음]) --> B{목표판과 같은가}
  B -- 예 --> C[완성 겹침: clear.head + 별 + 열쇠 방울]
  B -- 아니오 --> D{여분 잉크 s ≥ 1}
  D -- 예 --> E[안내줄: mismatch.head + mismatch.split + mismatch.count]
  E --> F[k번째 방울 표식 강조 + rewind.how]
  D -- 아니오 --> G[실패 겹침: fail.head + fail.sub]
  G --> H[재도전 / 정답 보기 / 직전 시도 보기 / 다음 판]
```

- 360px 안내줄 배치 순서: 1줄 `mismatch.head`(제목 18) → 2줄 `mismatch.split.*`(본문 16) → 3줄 `mismatch.count`(보조 14) → 범례 (줄 수·위치 = M2 소관)
- 다른 칸 수 = 불일치 기호 칸 수 합 (× + ○ + △) [확인: `01_core-rules-spec.md` 4장 기호 표]
- 대조 모드 오답 (G17): `chain.miss` "알 {n}개가 남았어요. 노란 테두리 알을 보세요" + `chain.miss.fix` → 남은 알 테두리 유지 시간 = M2 소관

## 6. 공유 줄 형식 (#4)

### 6.1 형식

| 줄 | 내용 | 규칙 |
|:---:|---|---|
| 1 | 게임 이름 + `#회차` + 결과 | 결과 = 별(첫 시도 완성) / `n번째 시도`(재도전 완성) / `정답 봄`, 근거 보기 쓰면 `근거 1` 추가 |
| 2~5 | 기호 격자 | 이번 시도의 판정 1번 = 1줄, 칸 수 = 방울 수 K. `◆` = 갈린 지점 앞 방울, `◇` = 갈린 지점부터. 완성 줄 = 전부 `◆` |
| 끝 | 되감기 횟수 · 연속 기록 | `되감기 {u} · 연속 {d}일` (정답 봄이면 되감기 생략) |

- 격자 행 수 ≤ S + 1 ≤ 4 (여분 잉크 최대 3) [확인: 동결본 `LEVELS` S 최댓값 3]
- 대조 모드: 격자 1줄, 시도마다 `○` 실패 · `●` 성공
- URL 미포함: Poki 외부 링크 = SDK 경유, CrazyGames 교차 홍보 금지 [확인: `30_legal/05_web-portal-and-similarity.md` 2.3]
- 회차 #1 기준일·날짜 경계 = [미확인: M1·8팀 확정 전]
- 연속 기록: 그날 오늘의 판 완성(정답 봄 제외) 시 +1, 하루 빠지면 0 [추정: 제안, M1 확정 필요]

### 6.2 예시 (한국어)

```text
덧칠 순서 #128 ★★★
◆◆◆◆◆
되감기 0 · 연속 5일

덧칠 순서 #129 ★★☆
◆◆◇◇◇◇
◆◆◆◆◆◆
되감기 1 · 연속 6일

덧칠 순서 #130 2번째 시도
◆◆◇◇◇◇
◆◆◆◆◆◆
되감기 1 · 연속 7일

덧칠 순서 #131 ★★★ 근거 1
◆◆◆◆◆◆
되감기 0 · 연속 8일

덧칠 순서 #132 정답 봄
◆◆◇◇◇◇
◆◆◆◇◇◇
연속 0일

연쇄 번짐 #128 ★★☆
○●
시도 2 · 연속 3일
```

### 6.3 예시 (영어)

```text
Tint Order #128 ★★★
◆◆◆◆◆
0 rewinds · 5-day streak

Tint Order #129 ★★☆
◆◆◇◇◇◇
◆◆◆◆◆◆
1 rewind · 6-day streak

Tint Order #130 try 2
◆◆◇◇◇◇
◆◆◆◆◆◆
1 rewind · 7-day streak

Tint Order #131 ★★★ clue 1
◆◆◆◆◆◆
0 rewinds · 8-day streak

Tint Order #132 answer seen
◆◆◇◇◇◇
◆◆◆◇◇◇
0-day streak

Chain Bloom #128 ★★☆
○●
2 tries · 3-day streak
```

### 6.4 정답 비노출 검증 규칙

| # | 규칙 | 검사 방법 | 결과 |
|:---:|---|---|---|
| R1 | 입력 화이트리스트: 생성 함수 인자 = 언어·회차·갈린 순번 목록·K·u·별·시도·근거 횟수·정답 봄·연속 일수 | 함수 서명 검사 (판·좌표·색·낙하 열 인자 없음) | 통과 [확인: 실행 `inspect.signature`] |
| R2 | 문자 화이트리스트: 숫자·영문·한글·`# ★ ☆ ◆ ◇ ● ○ · -`·공백 | 정규식 | 예시 10건 통과 [확인: 실행] |
| R3 | 금지 패턴: 색 이름 12종(한·영)·기호 이름 8종·색 사각형 이모지·좌표(`n행`, `n열`, `(r,c)`, `A1`~`F6`, `row n`) | 정규식 | 반례 4건 검출 [확인: 실행] |
| R4 | 동치: 갈린 순번·u·별이 같으면 낙하 열이 달라도 같은 줄 | R1 로 구조적 보장 + 같은 판 다른 오답 열 1,000쌍 자동 시험 | 구조 [확인] / 자동 시험 [미확인: M5·8팀 구현 전] |
| R5 | 법률 형식: `n/6`·`Wordle`·`-dle` 금지, 3색 사각형 금지, 격자 행 길이 = K, 행 수 ≤ 4 | 정규식 + 행 검사 | 반례 2건 검출 [확인: 실행] |
| R6 | 길이: 줄당 28자 이하 | 글자 수 | 예시 통과, 최대 폭 219px ≤ 328px [확인: 브라우저 측정] |
| R7 | 링크·개인정보: URL·닉네임·기기 정보 미포함 | R2 화이트리스트 (`:`·`/`·`@` 불허) | 통과 [확인: 실행] |

- 시험 결과: 문서 예시 1~5 ↔ 생성 함수 출력 일치 10/10 (한·영), 반례 6건(`3/6`, `빨강 먼저`, 색 사각형 이모지, `(2,3)`, `Paintdle`, `2행 3열`) 전부 검출 [확인: 실행 `share_verify.txt`, 10장]
- 노출 정보 = 방울 수 K(목표판에서 이미 공개)·갈린 순번(색·위치 없음) → 정답 역산 불가 [추정]

## 7. 동결본 문구 → 신규 문구 대조표

- 파일 약칭: 덧 = `80_gameplay/prototypes/frozen/overpaint-order-e00-712770.html`, 벗 = `10_idea/fun-audit/samples/frozen/peel-and-paint-e00.html`, 연 = `10_idea/fun-audit/samples/frozen/chain-bloom-e00.html` (읽기만, 수정 0)
- 행 번호 = 열람 시점 파일 행 [확인: 열람 2026-12-08]

| # | 파일:행 | 현행 문구 | 신규 키 | 바꾼 이유 |
|:---:|---|---|---|---|
| 1 | 덧:6 | 덧칠 순서 시험판 | `app.name` | '시험판' = 개발 용어 |
| 2 | 덧:184 | 목표판 · 만들 무늬 | `board.target.sub` | 명사구 → 행동 안내 |
| 3 | 덧:197 | 내 판 · 칩을 고르고 칸에 떨어뜨리기 | `load.ready`, `board.chip.selected` | 단계별 1문장 분리 |
| 4 | 덧:201 | 칩 · 색마다 한 방울 | `board.chips.label` | 숫자 표기 통일 |
| 5 | 덧:216~221 | 규칙 보기 개조문 6줄 | `intro.rule.*`, `rewind.cost.note` | 개조 종결 → 해요체, 입문 겹침으로 이동 (G4) |
| 6 | 덧:222 | × 물들면 안 되는 칸 / ○ 물들어야 하는 칸 / △ 다른 색이 위에 있어야 하는 칸 | `board.legend.*` | '물들다'·'칠하다' 혼용 제거, △ "위에" → "보여야" (덮은 쪽 단정 회피) |
| 7 | 덧:223, 245~250 | 풀이 규칙 4종 모양·빈칸·점유·순서 | `hint.rule.*` | '점유' → '자리 차지' (쉬운 말) |
| 8 | 덧:491 | {k}번째 방울부터 달라짐 | `mismatch.head`, `mismatch.split.A/B` | #6 오해 23.5% (5장) |
| 9 | 덧:1162 | 클리어! · 떨어진 순서대로 다시 번짐 | `clear.head`, `clear.replaying` | 클리어·완성 혼용 → '완성' |
| 10 | 덧:1163 | 완성 · 열쇠 방울 {k}번째 | `clear.key` | 색 이름 병기 |
| 11 | 덧:810 | 마지막 확정 | `clear.key.last` | 3.5 문구 "마지막으로 자리가 정해진 방울" 반영 |
| 12 | 덧:479~483 | 연습 / 정답 열람 / 재도전 완료 / {g}등급 | `clear.label.*`, `clear.stars`, `stars.*` | G10 등급 기준 미설명 → 별 + 기준 3줄 |
| 13 | 덧:1087 | · 힌트 사용 | `clear.label.hint` | 힌트·근거 혼용 → '근거 보기' |
| 14 | 덧:869~888 | 금 사양 1~3 / 토 사양 / 일 사양 | `board.day.*`, `board.size` | G8 '사양' 개발 용어 |
| 15 | 덧:854 | 여기부터 여분 잉크가 3개. 되감기 1번에 1개 | `board.spec.spare` | G8 여분 잉크 설명 판마다 표시 |
| 16 | 덧:888 | 여분 잉크 1개. 두 번 틀리면 실패 | `board.spec.spare`, `rewind.cost.note` | '틀리면' → 판정 기준 명시 |
| 17 | 덧:1187~1189 | 여분 잉크 무제한 (연습) / 여분 잉크 s / S | `board.spare.practice`, `board.spare` | 유지 (띄어쓰기 통일) |
| 18 | 덧:1194 | · {t}번째 시도 | `retry.started` | 재도전 시 여분 복구 안내 추가 |
| 19 | 덧:1177 | {k}번 (쓴 칩) / ({k}번째로 놓음) | `board.chip.used`, `rewind.usedchip`, `a11y.chip.used` | G6·G7 쓴 칩 탭 = 되감기 미리 보기 |
| 20 | 덧:417 | 지금은 방울을 놓을 수 없음 (phase) | `err.place.allplaced`, `err.place.ended` | 내부 상태 코드 노출 제거, 해결 추가 |
| 21 | 덧:421~422 | 색당 방울 1개 / 방울이 있는 칸 | `err.place.colorused`, `err.place.occupied` | 원인 + 해결 |
| 22 | 덧:439~441 | 지금은 되감을 수 없음 (…) / 놓지 않은 방울 | `err.rewind.nospare`, `err.rewind.empty` | 같음 |
| 23 | 덧:457, 467 | 실패한 판만 재도전 / 정답 보기는 실패 뒤에만 | `err.retry.phase`, `err.answer.phase` | 같음 |
| 24 | 덧:792~795 | 힌트는 진행 중에만 / 이번 시도의 힌트를 이미 씀 / 풀이기가 다음 단계를 내지 못함 | `err.hint.*` | 같음 + '풀이기' 내부 용어 제거 |
| 25 | 덧:177~178, 1013 | 이 판 처음부터 (시험용) / 전체 기록 지우기 (시험용) / 시험용 초기화 | `settings.reset.*` | '시험용' 제거, 비가역 확인 단계 추가 |
| 26 | 덧:842~888 | `source` 값 (예: 1팀 E1 가 묶음 판 #1) | 노출 금지 | G20 개발 문서 참조와 같은 유형. 화면 노출 여부 [미확인: 필드 존재만 확인] |
| 27 | 덧:193 | 포기 | `board.giveup.*` | 확인 겹침 추가 (실패 기록 안내) |
| 28 | 벗:79 | 같은 무늬가 되게 방울을 떨어뜨리세요 | `intro.paint.body` | 칩 → 칸 순서 명시 |
| 29 | 벗:112~123 | 판별 안내 문구 (맨 위 방울부터…) | `intro.p1~p3.*`, `intro.peel.done` | 입문 3판 구조 고정, 합니다체 → 해요체 |
| 30 | 벗:229 | 벗김! … 아래가 드러났습니다 | `intro.peel.ok` | 감탄 제거 |
| 31 | 벗:238~239 | 아직 못 벗겨요. {색}은(는) … 아래에 깔려 있습니다 | `intro.peel.blocked` | 조사 '은(는)' 제거, 해결 행동 추가 |
| 32 | 벗:296 | 여분 잉크가 없습니다. 처음부터 다시 해 보세요 | `fail.head`, `fail.retry.btn` | 재도전 용어 통일 |
| 33 | 벗:297 | {k} 방울부터 되감을까요? 한 번 더 누르면 확정 (여분 1) | `rewind.preview`, `rewind.preview.cost`, `rewind.confirm.btn` | G3 판 위 확정 버튼, 여분 변화 a → b 표시 |
| 34 | 벗:321 | 아깝다! {n}칸만 다릅니다 | `mismatch.head` | 감탄 제거, 수치 먼저 |
| 35 | 벗:323 | 도움말: 틀린 방울의 가운데 표식을 두 번 눌러 되감으세요 | `mismatch.split.*`, `rewind.how` | '틀린 방울' 금지 문구 (참 1.6%) |
| 36 | 벗:334, 355 | 되감기 없이 완성 / 판 완성! | `clear.stars`, `clear.head` | 별 + 되감기 횟수로 통일 |
| 37 | 벗:83, 387 / 연:61, 220 | 소리 켬 / 소리 끔 | `sound.mute.btn`, `sound.unmute.btn`, `sound.on/off` | 상태·동작 혼동 → 버튼 = 동작, 설정 = 상태 |
| 38 | 벗:382 | 겹 벗기기 → 다시 칠하기 ■▣□ ({n}/6 완벽) | 6장 형식 | `n/6` = 법률 피할 형식 2 유사, 정답 무관 기호로 교체 |
| 39 | 벗:84 / 연:62 | 바닥글 "방향 대안 A/B 샘플 · … 문서 5장 표" | 삭제, `chain.shape.*` 범례로 대체 | G20 개발 문서 참조 |
| 40 | 연:133 | 빈 칸을 한 번 누르세요. 먹물이 십자로 번지고… | `chain.intro`, `chain.intro2`, `chain.goal` | 1문장 1정보 |
| 41 | 연:136~138 | 시도 ●●○ / 남은 알 | `chain.tries`, `chain.left` | G15 성공 시 소모 표시 오해 → 숫자 표기 |
| 42 | 연:176 | 연쇄 ×{c} | `chain.count` | G19 최종값 표시 (연출 = M2) |
| 43 | 연:190~192 | 아깝다! 1개 남았어요 / 노란 테두리 알까지 닿지 못했습니다. 도움말: … | `chain.miss`, `chain.miss.fix` | G17 오답 피드백 약함 → 원인 + 다음 행동 |
| 44 | 연:191 | 시도를 다 썼습니다 | `chain.fail.head` | 횟수 명시 |
| 45 | 연:205~207 | 판 · 연쇄 완성! / 한 번에 성공 / {t}번째 시도에 성공 | `chain.clear.*`, `chain.stars.rule` | 별 기준 1줄 추가 (G21 대응 문구) |
| 46 | 연:223 | 연쇄 번짐 ①②× (숫자 = 성공한 시도) | 6장 대조 모드 형식 | 회차·연속 기록 추가 |
| 47 | 연:230 | 알이 아닌 빈 칸을 눌러 먹물을 떨어뜨리세요 | `err.chain.bead` | 원인 + 해결 2문장 |
| 48 | - (신규) | 빈 칸 탭 즉시 시도 소모 | `chain.preview` | G18 첫 탭 미리 보기 + 2탭 확정 |

## 8. 법률·포털 문구 요건 반영

| 요건 | 근거 | 반영 |
|---|---|---|
| 아동 지향 문구 배제 ("어린이·학습·교육") | 3팀 `02` 5.3 [확인: 열람 `02_privacy-and-consumer.md` 210행] | 금지어 검사 0건 [확인: 실행] |
| "개인정보 미수집" 표기 금지 (SDK 가 광고 ID 수집) | `02` 489행 | `settings.storage.note` = 기기 저장 사실만 표기 |
| 처리방침 링크 1탭 상시 노출 | `02` 255행 조건 ② | `board.footer.privacy` (판·바닥줄) + `settings.privacy.link` |
| 첫 화면 동의 0개 (포털 SDK 동의 기준) | `_summary.md` 결정 6 | 로딩·입문 문구에 동의 요청 0건 |
| "광고" 표기, 판 위 미중첩 | `02` 395행 | `ad.label`, 광고는 판 사이 휴식 겹침에서만 |
| 자체 광고 타이머 금지, 구매·광고 제거 UI 삭제 (Poki) | `05` 2.3 [확인: 열람] | 광고 앞 초 읽기 문구 없음, "광고 제거"·"무료" 0건 |
| "광고 제거"·"무료" 표시 = 표시광고법 검토 대상 (CON-04) | `02` 445행 | 사용 안 함 |
| 공유 피할 형식 5종 | `01_ip-review.md` 6장 | 6.4 R3·R5 |
| 이름에 Bubble·Blast·Splash 미사용, -dle 금지 | `_summary.md` 결정 16, `01` 6장 | 금지어 검사 0건 |
| 외부 링크 SDK 경유, 교차 홍보 금지 | `05` 2.3 | 공유 줄 URL 미포함 |
| 연속 기록 끊김 압박 문구 배제 (다크패턴) | `02` 다크패턴 장 [미확인: 본문 미열람] | `revisit.streak.new` 중립 문구, 남은 시간 경고 없음 |

## 9. 미결정·인계

| # | 항목 | 이 문서의 기본값 | 결정 주체 | 조건·기한 |
|:---:|---|---|---|---|
| 1 | 갈린 지점 대안 정의 (`diverge_alt`) 채택 | 미채택 시 변형 A | 8팀 | E8-4 판정 전 (`01_core-rules-spec.md` 4장) |
| 2 | 등급 → 별 표시 분리 (`grade()` 라벨) | 화면 = 별만 | 8팀 + 팀장 | E0-0 통과 + 메인 승인 뒤 수정본 |
| 3 | 근거 보기 횟수 (시도당 1회 / 그날 1회) | `err.hint.used` 2안 병기 | 1팀 + 5부서 | 3.3 [미검증] |
| 4 | 날짜 경계·회차 #1 기준일·연속 기록 규칙 | 6.1 제안값 | M1 | 팀장 취합 때 |
| 5 | 요일별 여분 잉크 S 출하값 | 동결본 월·화·수·목 3 / 금·토 2 / 일 1 [확인: 동결본 `LEVELS`] | 8팀 | 출하 판 생성 때 [미확인] |
| 6 | 영문 게임명·대조 모드명 | Tint Order · Chain Bloom (가칭) | 메인 + 3팀 | 상표 검색 미완 (U-66) |
| 7 | 키보드 배치 (`a11y.keys`) | 화살표·Enter·1~6·Z (잠정) | M2 | 팀장 취합 때 |
| 8 | 소리 끄기 버튼 유무 | 버튼 있음 (`sound.*`) | 5부서 | 3.5 미설계 표 |
| 9 | 문구 사람 이해도 | 변형 A·B 둘 다 시험 | 10팀 | E0-0 / E8-4 질문 "이 문구를 보고 몇 번째 방울부터 되감겠습니까" |
| 10 | 문구 사용 가능 여부 법률 검토 | 8장 반영 | 3팀 | 빌드 동결 2027-02-23 전 |

## 10. 부록: 측정·검증 방법과 원자료

| 항목 | 방법 | 결과 | 원자료 |
|---|---|---|---|
| 360px 폭 측정 | 내장 브라우저, canvas `measureText`, 글꼴 `system-ui, "Segoe UI", "Noto Sans KR", "Malgun Gothic"`, 자리표시자 최악값 | 205키 × 한·영 + 공유 예시 21줄 = 226행, 초과 0건 [확인: 브라우저 2026-12-08] | 스크래치 `copy/measure.html`, `copy/results.json` |
| 측정 중 수정 | 4건 수정 후 재측정 (`board.spec.spare`, `rewind.usedchip` 폭 초과 / `err.place.nochip`, `err.storage.corrupt` 원인·해결 보강) | 재측정 통과 | 같음 |
| 외부 요청·콘솔 | 네트워크 기록·콘솔 오류 확인 | 외부 요청 0, 콘솔 오류 0 [확인: 브라우저] | - |
| 공유 줄 검증 | Python 표준 라이브러리, 생성 함수 + R1~R7 검사 + 반례 | 10/10 일치, 반례 6/6 검출 [확인: 실행] | 스크래치 `copy/build.py`, `copy/share_verify.txt` |
| 금지어 검사 | 422문자열 × 30어 | 검출 0 (영어 'Free up'은 금지어 'free game' 비해당) [확인: 실행] | 스크래치 `copy/scan.py`, `copy/scan.txt` |
| 문구 원본 데이터 | 키·위치·한·영·형식 목록 → 3·4장 표 자동 생성 | 180 + 25 키 | 스크래치 `copy/copy_data.py`, `copy/gen_md.py` |

- 스크래치 경로 = `C:\Users\whi21\AppData\Local\Temp\claude\b01342b1555cf385\65af76ea-50da-4b49-ab2b-030afcc86da6\scratchpad\copy\` (세션 임시 폴더, 소실 가능 → 이 문서 3·4·6장 표가 단일 원본)
- 측정 한계: Windows 글꼴(맑은 고딕) 기준. Android(Noto Sans CJK)·iOS(Apple SD 산돌고딕) 폭 = [미확인: 실기기 미측정], 한글 1자 ≈ 1em 은 세 글꼴 공통 [추정]
