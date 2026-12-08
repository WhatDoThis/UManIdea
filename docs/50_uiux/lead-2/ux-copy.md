# 덧칠 순서+ · 연쇄 번짐 화면 문구 명세 최종본 (한·영)

> 목적: `screen-spec.md` 화면 체계(S00~S16 + 공통 띠) 전 화면 문구를 키 단위로 확정
> 결론: 문구 키 238개 (팀원 03 232 + 팀장 추가 6, 수정 1) · 화면 ID 열 100%, 오류·실패 상황 29건 전부 원인+해결, 해요체·능동형
> 작성: UI/UX 팀장 2 최종본 2026-12-08 (원본 `members/03_ux-copy.md` 재작업판 + 12장 U7~U10·U16) / 유형: 레퍼런스 / 12장이 본문과 다르면 12장 우선

## 목차

1. 문구 원칙
2. 문구 표 (02 화면 ID 순)
3. 오류·실패 문구 표
4. 공유 줄
5. 접근성 문구
6. 연쇄 번짐 문구 (S13·S14)
7. 플레이테스트 결함 대응
8. 자체 점검 (C1~C3·H1)
9. 미확인·후속 결정
10. 부록 A: 측정 조건·출처
11. 부록 B: 재작업 반영표·구 ID 대응
12. 팀장 2차 확정 (추가·수정 키)

## 1. 문구 원칙

### 1.1 어조·존댓말

| 항목 | 규칙 | 예 |
|---|---|---|
| 존댓말 | 해요체 통일 (합쇼체·반말·개조식 화면 문구 금지) | "되감았어요" |
| 문장 태 | 능동형, 주어 = 플레이어 또는 게임 | "방울을 놓으세요" (×"놓여집니다") |
| 버튼 | 동작 이름 = 결과 이름 (같은 동작 = 같은 낱말) | 버튼 "끝내기" → 제목 "이 판을 끝냈어요" |
| 오류 | 무엇이 잘못 + 어떻게 고침, 사과 없음 | "칩을 먼저 고르세요. 아래 줄에서 누르면 돼요" |
| 실패 | 탓하는 말 대신 사실 + 다음 행동 | "다른 칸 3개" (×"틀렸어요") |
| 끊김·지난 날 | 잃은 것 대신 남은 것 먼저 (T5·T6) | "최고 9일 기록은 남아 있어요" |
| 대상 | 일반 대상, 아동 지향 연출 금지 (3팀 결정 7) | 의성어·과장 칭찬·캐릭터 말투 없음 |
| 영어 | 문장형 대문자 (Sentence case), 축약형 허용 | "Try again", "You're out of spare ink" |

### 1.2 용어 (한 개념 = 한 낱말)

| 개념 | 한글 | 영어 | 비고 |
|---|---|---|---|
| 판 | 판 | board | - |
| 목표 | 목표판 | target | 4중 분리 라벨 |
| 플레이어 판 | 내 판 | your board | 4중 분리 라벨 |
| 떨어뜨린 잉크 | 방울 | drop | - |
| 고를 색 | 칩 | chip | - |
| 남은 되감기 자원 | 여분 잉크 | spare ink | - |
| 되돌리기 | 되감기 | rewind | - |
| 처음부터 다시 | 재도전 | Try again | 연쇄 번짐도 같은 낱말 |
| 판 중단 | 끝내기 | End board | 버튼 "포기하기" → 확인 "끝내기" (S08) |
| 불일치 첫 책임 방울 | 갈린 곳 | split | 명세 "갈린 지점" 화면 표기 |
| 깨달음 색 | 열쇠 방울 | key drop | - |
| 근거 칸 표시 | 힌트 | hint | T10: 02 "근거 보기" 대체 |
| 스트릭 | 연속 n일 | n-day streak | - |
| 클리어 | 완성 | complete / Done | 화면 이름은 "클리어" 유지 |
| 놓친 날 판 | 지난 판 | past board | T5: "놓침" 화면 표기 금지 |
| 시도 | n번째 시도 | Try n | - |
| 연쇄 번짐 알 | 알 | bead | Bubble 미사용 (3팀 결정 16) |
| 연쇄 번짐 표기 | 연쇄 번짐 방식 | Chain Bloom mode | T4 확정 |

### 1.3 금지어

| 금지 | 사유 | 대체 |
|---|---|---|
| "n번째 방울부터 달라짐", "여기부터 되감기" | 23.5% 가 처음 틀린 방울보다 뒤를 가리킴 [확인: 명세 4장] | "갈린 곳: n번째 방울" + "앞 방울도 살펴보세요" |
| 틀렸어요·실수·실패자 | 탓하는 어조 | 다른 칸·다시 |
| 놓침·늦게·끊겼어요·끝났습니다 | 처벌감 (T5·T6, 05 6.1 #1·#2) | 지난 판·남아 있어요 |
| 죄송합니다·오류가 발생했습니다·잠시 후 다시 시도 | 사과·모호 | 원인 + 행동 |
| 아깝다!·완벽!·천재 | 감정 과장, 아동 지향 위험 (결정 7) | 결과 사실만 |
| need·u·S·사양·풀이기·문서 n장 | 개발 용어 노출 (G8·G20) | 여분 잉크·오늘 판 |
| 대조군·비교용·실험·샘플 | 실험 편향 (T4) | "연쇄 번짐 방식" |
| InkGrid | 폐기 권고 이름 (3팀 결정 4) | 게임명 변수 |
| Wordle·"-dle"·Bubble·Blast·Splash | 상표·유사성 (3팀 결정 3·16) | 자체 낱말 |
| 색 이름 단독 정보 전달 | 색각 (명세 4.2) | 기호 이름 (마름모 등) |
| 클릭 | 기기 의존 | 누르세요 / Tap |
| 깜박이는 칸 | 움직임 줄이기 때 깜박임 없음 | 표시된 칸 |

### 1.4 숫자·단위·기호

| 항목 | 한글 | 영어 |
|---|---|---|
| 숫자 | 아라비아 숫자, 단위 붙여 씀 ("3개", "5일") | 아라비아 숫자 |
| 서수 | "2번째 방울" | "drop 2" (서수 접미사 미사용) |
| 복수형 | 해당 없음 | "라벨: n" 형식으로 회피 ("Stars: 2") / 형용사형 "5-day streak" |
| 날짜 | "12월 8일" | "Dec 8" |
| 회차 | "128회" | "#128" (분수 "N/6" 금지, 피할 형식 2) |
| 요일 | "금요일", 표 안 "금" | "Fri" |
| 별 | ★ 채움 · ☆ 빔, 항상 3개 | 같음 |
| 구분 | " · " (가운뎃점 앞뒤 공백) | 같음 |
| 변화 | "2 → 1" | 같음 |
| 변수 | `{n}` 다른 칸 수 · `{k}` 방울 순번 · `{K}` 전체 방울 · `{u}` 되감기 수 · `{stars}` 별 · `{s}`/`{S}` 여분 현재/최대 · `{a}`→`{b}` 여분 변화 · `{sym}` 기호 이름 · `{d}`/`{d1}` 연속 일 · `{best}` 최고 일 · `{r}` 남은 수 · `{m}` 개수 · `{i}` 시도·단계 · `{t}` 전체 칸 · `{c}` 연쇄 · `{g}` 등급 · `{w}` 판 한 변 · `{wd}` 요일 · `{date}` 날짜 · `{state}` 노드 상태 · `{rule}` 힌트 근거 · `{p}` 진행률 | 같음 |

### 1.5 360px 길이 상한 (1줄 기준)

| 유형 | 글꼴 | 가용 폭(px) | 근거 요소 (02 5장·7.1) | 최대 줄 |
|---|---|---:|---|:---:|
| T 제목 | 20px 굵게 | 336 | 360 − 좌우 여백 12×2 | 1 |
| B 본문·안내 | 16px | 336 | 같음 | 2 |
| L 라벨 | 14px | 160 | 측면 열 138~160 (일부 키 = 비고에 폭 표기) | 1 |
| BTN 반폭 버튼 | 16px 굵게 | 138 | 162×44 − 안쪽 여백 12×2 | 1 |
| BTND 대화상자 버튼 | 16px 굵게 | 104 | S08·S12 128×48 − 12×2 | 1 |
| BTNX 작은 버튼 | 16px 굵게 | 86 | S03-b·S07·S13 110×52 − 12×2 | 1 |
| BTNF 전폭 버튼 | 16px 굵게 | 312 | 336×52 − 12×2 | 1 |
| A 스크린리더 전용 | - | - | 화면 비표시 | - |

- 가용 폭 = 02 화면 명세 5장 좌우 여백 12px·7.1 버튼 크기 [확인: 열람] (구판 16px 여백 가정 → 갱신)
- 상한 글자 수 = 한글 1자 16px·영어 평균 7.67px(16px 기준) 실측값 환산 [확인: 브라우저 측정, 10장]
- 줄 판정 = 글자 종류별 환산 폭 합 ÷ 가용 폭 [추정: 환산식, 10장] → 04 프로토타입 실측으로 최종 확인

## 2. 문구 표 (02 화면 ID 순)

- 글자 수 = 공백 포함, 변수에 예시값 대입 (`{sym}` = 마름모 / Four dots, `{date}` = 12월 8일 / Dec 8, `{rule}` = 모양 문구) [확인: Python `len()` 2026-12-08]
- 화면 ID(02) = 02 화면 명세 2장 S00~S16 + 4.1 공통 띠(G-SAVE·G-VER) [확인: 열람 `02_screen-spec.md`]
- S03-b·c·d = S03 하위 상태 (02 4.3), "S03·S06" = 두 화면 공통 키

### 2.0 화면별 키 수 (누락 점검)

| 화면 ID(02) | 이름 | 키 수 | 절 |
|---|---|---:|---|
| 공통 | 상단 버튼·띠 닫기 | 6 | 2.1 |
| S00 | 로딩 | 3 | 2.2 |
| S01-a | 입문 벗기기 (3판) | 17 | 2.3 |
| S01-b | 입문 칠하기 (1판) | 10 | 2.4 |
| S02 | 진행 지도 | 37 | 2.5 |
| S03 (b·c·d) | 판 | 41 | 2.6 |
| S04 | 목표판 크게 | 4 | 2.7 |
| S05 | 클리어 | 19 | 2.8 |
| S06 | 실패 | 10 | 2.9 |
| S07 | 재생 | 8 | 2.10 |
| S08 | 포기 확인 | 4 | 2.11 |
| S09 | 공유 | 7 | 2.12 |
| S10 | 규칙 보기 | 10 | 2.13 |
| S11 | 설정 | 19 | 2.14 |
| S12 | 기록 지우기 확인 | 6 | 2.15 |
| S13 | 연쇄 번짐 판 | 15 | 2.16 |
| S14 | 연쇄 번짐 결과 | 6 | 2.17 |
| S15 | 광고 휴식 | 1 | 2.18 |
| G-SAVE·G-VER·공통 | 공통 띠·소리 차단 | 5 | 2.19 |
| S16 | 오류 전면 | 4 | 2.20 |
| G-OFF | 오프라인 | 0 | 3.2 (문구 0 결정, T8) |
| **합계** | - | **232** | - |

- 02 2장 17화면 + 하위 상태 + 공통 띠 전부 키 ≥ 1 (G-OFF·S15 광고 실패 = 문구 0 결정) → 누락 0 [확인: 02 2장 대조]

### 2.1 공통 (상단 버튼·띠)

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `nav_map` | S03~S07 | 지도 | Map | 2 | 3 | L · 1줄 · 11/23 · ◀ 버튼 글자, 1280px 표시 / 360px = 아이콘 + aria |
| `nav_rules` | S02·S03~S07 | 규칙 | Rules | 2 | 5 | L · 1줄 · 11/23 · ? 버튼 글자 |
| `nav_settings` | 전 화면 | 설정 | Settings | 2 | 8 | L · 1줄 · 11/23 · ⚙ 버튼 글자 |
| `common_close` | S04·S09·S10 | 닫기 | Close | 2 | 5 | BTNX · 1줄 · 5/10 · × 버튼 = aria 같은 값 |
| `common_back` | S11 | 뒤로 | Back | 2 | 4 | BTNX · 1줄 · 5/10 · ◀ 뒤로 |
| `band_close_aria` | G-SAVE·G-VER | 안내 닫기 | Dismiss notice | 5 | 14 | A · 화면 비표시 · - · 띠 닫기 44×44 |

### 2.2 S00 로딩

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `load_title` | S00 | 덧칠 순서+ | Tint Order+ | 6 | 11 | T · 1줄 · 16/33 · 게임명 가칭, 3팀 결정 4 판정 전 |
| `load_status` | S00 | 오늘 판을 준비하고 있어요 | Getting today's board ready | 14 | 27 | B · 1줄 · 21/43 |
| `load_progress_aria` | S00 | 불러오는 중 {p}% | Loading {p}% | 10 | 11 | A · 화면 비표시 · - · 진행 막대 aria-valuetext |

- 시작 버튼 없음: 02 10장 "S00 → S01/S02 바로, 시작 버튼 0" [확인: 열람] → 구판 `load_start` 삭제

### 2.3 S01-a 입문 벗기기 (1~3단계)

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `intro_peel_title` | S01-a | 겹 벗기기 | Peel the layers | 5 | 15 | T · 1줄 · 16/33 · 입문 1~3단계 |
| `intro_step_label` | S01-a·S01-b | 입문 {i} / 4 | Tutorial {i} / 4 | 8 | 14 | L · 1줄 · 11/23 · T2: 벗기기 3 + 칠하기 1 = 4단계 |
| `intro_peel_step` | S01-a | 맨 위 방울을 눌러 벗기세요 | Tap the top drop to peel it | 15 | 27 | B · 1줄 · 21/43 · 첫 방문 안내 1줄 (01 8장 #1) |
| `intro_peel_tip_top` | S01-a | 십자가 온전히 보이는 색이 맨 위예요 | A color with a full cross is on top | 20 | 35 | B · 1줄 · 21/43 |
| `intro_peel_tip_edge` | S01-a | 가장자리 십자는 일부만 보여요 | Crosses at the edge show only in part | 16 | 37 | B · 1줄 · 21/43 |
| `intro_peel_locked` | S01-a | 이 방울 위에 다른 방울이 있어요. 맨 위부터 벗기세요 | Another drop is on top. Peel from the top | 30 | 41 | B · 한 2줄·영 1줄 · 21/43 · 오류: 원인+해결 |
| `intro_peel_done` | S01-a | 다 벗겼어요 | All peeled | 6 | 10 | B · 1줄 · 21/43 · 1·2단계 끝 |
| `intro_peel_next` | S01-a | 다음 입문판 | Next tutorial board | 6 | 19 | BTNF · 1줄 · 18/38 · 336×52 |
| `intro_peel_last` | S01-a | 다 벗겼어요. 이제 이 그림을 거꾸로 칠해요 | All peeled. Now paint it back in reverse | 24 | 40 | B · 1줄 · 21/43 · 3단계 끝 |
| `intro_paint_cta` | S01-a | 이 그림 칠하기 | Paint this picture | 8 | 18 | BTNF · 1줄 · 18/38 · → S01-b |
| `intro_skip` | S01-a·S01-b | 입문 건너뛰기 | Skip tutorial | 7 | 13 | BTN · 1줄 · 8/17 · 01 8장 #1·#6 |
| `intro_skip_q` | S01-a·S01-b | 입문을 건너뛸까요? | Skip the tutorial? | 10 | 18 | T · 1줄 · 16/33 · 확인 대화상자 |
| `intro_skip_body` | S01-a·S01-b | 규칙은 ? 버튼에서 언제든 다시 볼 수 있어요 | You can see the rules anytime with the ? button | 25 | 47 | B · 1줄 · 21/43 |
| `intro_skip_yes` | S01-a·S01-b | 건너뛰기 | Skip | 4 | 4 | BTND · 1줄 · 6/12 · → S02, 스트릭 0 |
| `intro_skip_no` | S01-a·S01-b | 입문 계속 | Keep going | 5 | 10 | BTND · 1줄 · 6/12 · 기본 초점 = 안전 쪽 |
| `intro_resume` | S01-a·S01-b | 입문 {i}단계부터 이어서 해요 | Picking up at tutorial step {i} | 15 | 29 | B · 1줄 · 21/43 · 01 8장 #2, 진입 3초 |
| `intro_progress_aria` | S01-a·S01-b | 입문 4단계 중 {i}단계 | Tutorial step {i} of 4 | 12 | 20 | A · 화면 비표시 · - |

- 입문 구성 = 벗기기 3판 → 같은 그림 칠하기 1판, 4단계 (T2) [확인: `_scorecard.md` 3장]
- 건너뛰기 확인 = 대화상자 1회 (첫 방문·저장 소실 구분 불가, 01 8장 #6) → 오탭 1회 방지

### 2.4 S01-b 입문 칠하기 (4단계)

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `intro_paint_title` | S01-b | 다시 칠하기 | Paint it back | 6 | 13 | T · 1줄 · 16/33 · 입문 4단계 |
| `intro_paint_step` | S01-b | 칩을 고르고 칸을 누르면 방울이 떨어져요 | Pick a chip, then tap a cell to drop it | 22 | 39 | B · 1줄 · 21/43 |
| `rule_one` | S01-b·S10 | 색마다 방울은 1개예요 | Each color gets one drop | 12 | 24 | B · 1줄 · 21/43 · 규칙 ① (02 S10) |
| `rule_cross` | S01-a·S01-b·S03·S10 | 방울은 십자 모양으로 번져요 | Drops spread in a cross | 15 | 23 | B · 1줄 · 21/43 · 규칙 ②, G4 첫 판 안내 |
| `rule_cover` | S01-a·S01-b·S03·S10 | 나중 방울이 먼저 방울을 덮어요 | Later drops cover earlier ones | 17 | 30 | B · 1줄 · 21/43 · 규칙 ③, G4 |
| `rule_goal` | S01-b·S03·S10 | 목표판과 같은 무늬를 만드세요 | Make your board match the target | 16 | 32 | B · 1줄 · 21/43 · G4 |
| `intro_matchbar` | S01-b | 같은 칸 {m}/{t} | Matching: {m}/{t} | 9 | 14 | L · 1줄 · 11/23 · 최종 일치만 갱신 (G12) |
| `intro_practice` | S01-b | 입문 판이라 여분 잉크가 줄지 않아요 | Tutorial board: spare ink never runs out | 20 | 40 | B · 1줄 · 21/43 · 01 4.3 연습 판 |
| `intro_done` | S01-b | 입문을 마쳤어요. 오늘 판이 열렸어요 | Tutorial done. Today's board is open | 20 | 36 | B · 1줄 · 21/43 |
| `intro_to_map` | S01-b | 지도로 가기 | Go to map | 6 | 9 | BTNF · 1줄 · 18/38 · 01 5.6 입문 끝 → 지도, 광고 0 |

### 2.5 S02 진행 지도

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `map_title` | S02 | 진행 지도 | Progress map | 5 | 12 | T · 1줄 · 16/33 |
| `map_streak` | S02·S05 | 연속 {d}일 | {d}-day streak | 5 | 12 | L · 1줄 · 11/23 · 머리줄 |
| `map_streak_best` | S02 | 최고 {best}일 | Best: {best} days | 5 | 12 | L · 1줄 · 11/23 · 머리줄, 끊김 뒤에도 유지 |
| `map_streak_start` | S02 | 오늘 판을 끝내면 연속 기록이 시작돼요 | Finish today's board to start a streak | 21 | 38 | B · 1줄 · 21/43 · 스트릭 0 |
| `map_streak_keep` | S02 | 오늘 판을 끝내면 연속 {d1}일이 돼요 | Finish today's board for a {d1}-day streak | 19 | 39 | B · 1줄 · 21/43 · 01 8장 #4 |
| `map_streak_broken` | S02 | 최고 {best}일 기록은 남아 있어요. 오늘 판으로 다시 시작해요 | You still have your best: {best} days. Start again with today's board | 32 | 64 | B · 한 2줄·영 2줄 · 21/43 · T6 긍정형, 1회 표시 |
| `map_intro_row` | S02 | 입문 | Tutorial | 2 | 8 | L · 1줄 · 11/23 · 입문 줄 (입문 전 = 노드 1개) |
| `map_intro_done` | S02 | 입문 완료 | Tutorial done | 5 | 13 | L · 1줄 · 11/23 · 접힘 줄 |
| `map_intro_replay` | S02 | 입문 다시 하기 | Replay tutorial | 8 | 15 | BTNF · 1줄 · 18/38 · 02 7.1 336×48 |
| `map_week_title` | S02 | 이번 주 {date1} ~ {date2} | This week: {date1} – {date2} | 21 | 25 | L · 1줄 · 24/50 · 주 제목 (L 폭 336 적용) |
| `map_week_stars` | S02 | 별 {m}/21 | Stars: {m}/21 | 6 | 11 | L · 1줄 · 11/23 · 7노드 × 3 |
| `map_day_spec` | S02 | {w}×{w} · 방울 {k} · 여분 {s} | {w}×{w} · {k} drops · {s} spare | 17 | 23 | L · 1줄 · 14/29 · 노드 옆 사양 1줄 (01 5.5) |
| `map_today` | S02 | 오늘 | Today | 2 | 5 | L · 1줄 · 11/23 |
| `map_node_locked` | S02 | 잠김 | Locked | 2 | 6 | L · 1줄 · 11/23 · 노드 상태 1/5 |
| `map_node_open` | S02 | 열림 | Open | 2 | 4 | L · 1줄 · 11/23 · 노드 상태 2/5 |
| `map_node_playing` | S02 | 진행 중 | In progress | 4 | 11 | L · 1줄 · 11/23 · 노드 상태 3/5 |
| `map_node_done` | S02 | 완성 | Done | 2 | 4 | L · 1줄 · 11/23 · 노드 상태 4/5 |
| `map_node_missed` | S02 | 지난 판 | Past board | 4 | 10 | L · 1줄 · 11/23 · 노드 상태 5/5, T5: 회색 빈 원 + 이 글자 |
| `map_node_viewed` | S02 | 정답 열람 | Answer viewed | 5 | 13 | L · 1줄 · 11/23 · 저장 별 0 노드 (01 7.2) |
| `map_locked_tomorrow` | S02 | 내일 열려요 | Opens tomorrow | 6 | 14 | L · 1줄 · 11/23 · 잠김 노드 탭 안내 |
| `map_locked_day` | S02 | {date}에 열려요 | Opens {date} | 11 | 11 | L · 1줄 · 11/23 · 모레 이후 잠김 노드 |
| `map_locked_intro` | S02 | 입문을 먼저 끝내세요 | Finish the tutorial first | 11 | 25 | B · 1줄 · 21/43 · 입문 전 날짜 노드 탭 |
| `map_play_today` | S02 | 오늘 판 하기 | Play today's board | 7 | 18 | BTNF · 1줄 · 18/38 · 하단 고정 |
| `map_continue` | S02 | 오늘 판 이어하기 | Continue today's board | 9 | 22 | BTNF · 1줄 · 18/38 · 진행 중 노드 |
| `map_resume_intro` | S02 | 입문 이어하기 | Continue tutorial | 7 | 17 | BTNF · 1줄 · 18/38 · 하단 버튼 우선순위 1 |
| `map_play_missed` | S02 | 지난 판 하기 | Play a past board | 7 | 17 | BTNF · 1줄 · 18/38 · 가장 최근 지난 판 1개 |
| `map_missed_play` | S02 | 지난 판도 끝내면 별을 저장해요. 연속 기록은 그대로예요 | Clear a past board to save its stars. Your streak stays the same | 31 | 64 | B · 한 2줄·영 2줄 · 21/43 · T9: 별 저장, 스트릭 변화 0 |
| `map_today_done` | S02 | 오늘 판을 끝냈어요. 내일 새 판이 열려요 | Today's board is done. A new one opens tomorrow | 23 | 47 | B · 1줄 · 21/43 · 오늘 완료 상태 |
| `map_next_open` | S02 | 다음 판은 자정에 열려요 | The next board opens at midnight | 13 | 32 | B · 1줄 · 21/43 · 기기 로컬 자정 (01 6.1) |
| `map_past_show` | S02 | 지난 주 보기 | Show last week | 7 | 14 | BTNF · 1줄 · 18/38 · 접힘 줄 버튼 |
| `map_past_hide` | S02 | 지난 주 접기 | Hide last week | 7 | 14 | BTNF · 1줄 · 18/38 · 펼친 뒤 |
| `map_past_count` | S02 | 지난 주: 완성 {m}개 | Last week: {m} done | 11 | 17 | L · 1줄 · 14/29 · T5: 클리어 수만, 놓친 수 0 표시 |
| `map_no_board` | S02 | 오늘 판이 아직 없어요. 지난 판은 지난 주 보기에서 할 수 있어요 | No board for today yet. Play past boards under Show last week | 37 | 61 | B · 한 2줄·영 2줄 · 21/43 · 02 4.2 오류 (묶음 끝) |
| `map_node_aria` | S02 | {date} 판, {state}, 별 3개 중 {stars}개 | {date} board, {state}, {stars} of 3 stars | 23 | 31 | A · 화면 비표시 · - · 완성 노드, 별 포함 |
| `map_node_aria_plain` | S02 | {date} 판, {state} | {date} board, {state} | 12 | 17 | A · 화면 비표시 · - · 잠김·열림·진행 중·지난 판 |
| `map_sound_on_aria` | S02·S11 | 소리 켜기 | Turn sound on | 5 | 13 | A · 화면 비표시 · - · ♪ 버튼 (소리 끔 상태) |
| `map_sound_off_aria` | S02·S11 | 소리 끄기 | Turn sound off | 5 | 14 | A · 화면 비표시 · - · ♪ 버튼 (소리 켬 상태) |

- 하단 버튼 우선순위: `map_resume_intro` → `map_continue` → `map_play_today` → `map_play_missed` → `map_past_show` (01 5.4) [확인: 열람]
- 지난 판 표시 = 회색 빈 원 + `map_node_missed`, "늦게" 표식 0, 지난 주 집계 = 완성 수만 (T5)
- 02 와이어프레임 "지난 주 보기 (놓친 날 1)" = T5 와 충돌 → `map_past_show` + `map_past_count` 로 교체 요청 (9장 #3)

### 2.6 S03 판 (하위 상태 S03-b 되감기 · S03-c 불일치 · S03-d 힌트)

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `play_target_label` | S03 | 목표판 | Target | 3 | 6 | L · 1줄 · 11/23 · 4중 분리 라벨 ⚑ |
| `play_mine_label` | S03 | 내 판 | Your board | 3 | 10 | L · 1줄 · 11/23 · 4중 분리 라벨 ✎ |
| `play_target_zoom` | S03 | 목표판 크게 | Enlarge target | 6 | 14 | BTN · 1줄 · 8/17 · → S04, 키 T |
| `play_start_tip` | S03 | 칩을 고르고 칸을 누르세요 | Pick a chip, then tap a cell | 14 | 28 | B · 1줄 · 21/43 · 02 4.2 빈 상태 제목 |
| `play_day_rule` | S03·S10 | {wd}요일 판: 여분 잉크 {s}개 · 되감기 1번에 1개 | {wd}: spare ink {s} · 1 per rewind | 28 | 31 | B · 1줄 · 21/43 · G8, 판 시작 3초 |
| `play_spare` | S03 | 여분 잉크 {s}개 | Spare ink: {s} | 8 | 12 | L · 1줄 · 11/23 · ●/○ 병기 |
| `play_spare_inf` | S01-b·S03 | 여분 잉크 무제한 | Spare ink: unlimited | 9 | 20 | L · 1줄 · 11/23 · 입문·연습 |
| `play_drops_left` | S03 | 남은 방울 {r}개 | Drops left: {r} | 8 | 13 | L · 1줄 · 11/23 |
| `play_attempt` | S03 | {i}번째 시도 | Try {i} | 6 | 5 | L · 1줄 · 11/23 |
| `play_resume` | S03 | 지난번 하던 곳부터 이어서 해요 | Picking up where you left off | 17 | 29 | B · 1줄 · 21/43 |
| `play_chip_picked` | S03 | {sym} 칩을 골랐어요. 칸을 눌렀다 떼세요 | {sym} chip picked. Press and release a cell | 23 | 47 | B · 1줄 · 21/43 |
| `play_drop_cancel_tip` | S03 | 취소하려면 칸 밖에서 떼세요 | To cancel, release outside the board | 15 | 36 | B · 1줄 · 21/43 · 02 7.3 #1 |
| `play_rewind_preview` | S03-b | {k}번째 방울부터 {m}개를 칩으로 돌려요 | Rewind from drop {k}. Chips back: {m} | 20 | 33 | B · 1줄 · 21/43 · G3 1탭 미리 보기 |
| `play_rewind_hint` | S03-b | 한 번 더 눌러 되감으세요 · 여분 잉크 {a} → {b} | Tap again to rewind · Spare ink {a} → {b} | 28 | 37 | B · 1줄 · 21/43 · G3 확정 막대 위 |
| `play_rewind_btn` | S03-b | 되감기 | Rewind | 3 | 6 | BTN · 1줄 · 8/17 · 확정 214×52 |
| `play_cancel_btn` | S03-b | 취소 | Cancel | 2 | 6 | BTNX · 1줄 · 5/10 · 110×52 |
| `play_rewind_done` | S03 | 되감았어요. 칩 {m}개가 돌아왔어요 | Rewound. Chips back: {m} | 18 | 22 | B · 1줄 · 21/43 |
| `play_used_chip_tap` | S03-b | 이 칩의 방울부터 되감으려면 한 번 더 누르세요 | Tap again to rewind from this chip's drop | 26 | 41 | B · 1줄 · 21/43 · G7 |
| `play_hint_btn` | S03 | 힌트 보기 | Show hint | 5 | 9 | BTN · 1줄 · 8/17 · T10: '근거 보기' 대체, 키 H |
| `play_hint_btn_used` | S03 | 힌트 씀 | Hint used | 4 | 9 | BTN · 1줄 · 8/17 |
| `play_hint_line` | S03-d | 표시된 칸을 보세요. {rule} | Look at the marked cell. {rule} | 33 | 73 | B · 한 2줄·영 2줄 · 21/43 · {rule} = 아래 4종 |
| `hint_rule_shape` | S03-d | 모양: 십자가 그 색 칸을 모두 덮어요 | Shape: the cross covers every cell of that color | 21 | 48 | B · 1줄 · 21/43 · {rule} 값 1 |
| `hint_rule_blank` | S03-d | 빈칸: 십자가 빈칸에 닿으면 안 돼요 | Blank: the cross can't touch a blank cell | 20 | 41 | B · 1줄 · 21/43 · {rule} 값 2 |
| `hint_rule_taken` | S03-d | 점유: 다른 방울 자리에는 못 놓아요 | Taken: another drop already owns this spot | 20 | 42 | B · 1줄 · 21/43 · {rule} 값 3 |
| `hint_rule_order` | S03-d | 순서: 십자 안의 다른 색은 나중 방울이에요 | Order: other colors in the cross came later | 24 | 43 | B · 1줄 · 21/43 · {rule} 값 4 |
| `play_mismatch_head` | S03-c | 다른 칸 {n}개 · 갈린 곳: {k}번째 방울 | Different cells: {n} · Split at: drop {k} | 22 | 37 | B · 1줄 · 21/43 · 여분 ≥ 1 |
| `play_mismatch_action` | S03-c | 방울 표식을 눌러 되감으세요. 앞 방울도 살펴보세요 | Tap a drop mark to rewind. Check earlier drops too | 28 | 50 | B · 한 2줄·영 2줄 · 21/43 · 23.5% 대응 |
| `play_legend_title` | S03-c | 불일치 표시 | Mismatch marks | 6 | 14 | L · 1줄 · 11/23 · 범례 |
| `play_legend_x` | S03-c | × 비어야 할 칸 | × should be blank | 9 | 17 | L · 1줄 · 11/23 |
| `play_legend_o` | S03-c | ○ 칠해야 할 칸 | ○ should be colored | 9 | 19 | L · 1줄 · 11/23 |
| `play_legend_d` | S03-c | △ 색이 다른 칸 | △ wrong color | 9 | 13 | L · 1줄 · 11/23 |
| `play_giveup` | S03 | 포기하기 | Give up | 4 | 7 | BTN · 1줄 · 8/17 · → S08 |
| `err_no_chip` | S03 | 칩을 먼저 고르세요. 아래 줄에서 누르면 돼요 | Pick a chip first from the row below | 25 | 36 | B · 1줄 · 21/43 |
| `err_cell_taken` | S03 | 이미 방울이 있는 칸이에요. 다른 칸을 누르세요 | A drop is already here. Tap another cell | 26 | 40 | B · 1줄 · 21/43 · 02 4.2 낙하 거부, 3초 |
| `err_chip_placed` | S03 | 이미 놓은 색이에요. 옮기려면 그 방울 표식을 두 번 누르세요 | You already placed that color. Tap its drop mark twice to move it | 34 | 65 | B · 한 2줄·영 2줄 · 21/43 |
| `err_no_spare` | S03 | 여분 잉크가 0개라 되감을 수 없어요. 재도전으로 처음부터 하세요 | No spare ink left to rewind. Use Try again to restart | 36 | 53 | B · 한 2줄·영 2줄 · 21/43 · 02 4.3 여분 없음 |
| `err_hint_spent` | S03 | 오늘 힌트를 이미 썼어요. 내일 판에서 다시 받아요 | You've used today's hint. A new one comes with tomorrow's board | 28 | 63 | B · 한 2줄·영 2줄 · 21/43 · 그날 1회 |
| `err_hint_none` | S03 | 지금 상태에선 힌트를 못 찾았어요. 방울을 바꾼 뒤 다시 누르세요 | No hint for this board state. Change a drop and tap again | 36 | 57 | B · 한 2줄·영 2줄 · 21/43 · hint() = null, 차감 없음 |
| `err_answer_locked` | S03 | 정답은 여분 잉크를 다 쓰거나 포기하면 볼 수 있어요 | The answer unlocks when you run out of spare ink or give up | 29 | 59 | B · 한 2줄·영 2줄 · 21/43 |
| `err_board_done` | S03 | 이미 끝난 판이에요. 다음 판을 누르세요 | This board is finished. Tap Next board | 22 | 38 | B · 1줄 · 21/43 |
| `err_date_changed` | S03 | 날짜가 바뀌었어요. 이 판을 끝내면 새 판이 열려요 | The date changed. Finish this board to open the new one | 28 | 55 | B · 한 2줄·영 2줄 · 21/43 · 판 날짜 유지 (01 4.9) |

### 2.7 S04 목표판 크게

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `zoom_title` | S04 | 목표판 크게 | Target, enlarged | 6 | 16 | T · 1줄 · 16/33 · ⚑ 라벨 |
| `zoom_locked_note` | S04 | 크게 보는 동안에는 내 판을 누를 수 없어요 | You can't tap your board while this is open | 24 | 43 | B · 1줄 · 21/43 · 02 S04 |
| `zoom_close_tip` | S04 | 목표판을 다시 눌러 닫으세요 | Tap the target again to close | 15 | 29 | B · 1줄 · 21/43 |
| `zoom_close` | S04 | 닫기 | Close | 2 | 5 | BTNX · 1줄 · 5/10 · 44×44, 키 Esc |

### 2.8 S05 클리어

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `clear_title` | S05 | 판 완성 | Board complete | 4 | 14 | T · 1줄 · 16/33 |
| `clear_rewinds` | S05 | 되감기 {u}번 → 별 {stars}개 | Rewinds: {u} → Stars: {stars} | 13 | 21 | B · 1줄 · 21/43 · 명세 3.5 #4 |
| `clear_star_rule` | S05·S10 | 되감기 0번 ★3 · 1번 ★2 · 2번 이상 ★1 | Rewinds 0 ★3 · 1 ★2 · 2+ ★1 | 28 | 27 | B · 1줄 · 21/43 · G10 작은 글씨 1줄 |
| `clear_key` | S05 | 열쇠 방울: {k}번째 방울 ({sym}) | Key drop: drop {k} ({sym}) | 19 | 28 | B · 1줄 · 21/43 · 기호 이름 |
| `clear_key_last` | S05 | 열쇠 방울: 마지막으로 자리가 정해진 방울 | Key drop: the last one to find its place | 23 | 40 | B · 1줄 · 21/43 · need 0 판 |
| `clear_tag_practice` | S05 | 연습 | Practice | 2 | 8 | L · 1줄 · 11/23 · 라벨 우선순위 1 |
| `clear_tag_answer` | S05·S02 | 정답 열람 | Answer viewed | 5 | 13 | L · 1줄 · 11/23 · 라벨 우선순위 2 |
| `clear_tag_retry` | S05 | 재도전 완료 | Cleared on retry | 6 | 16 | L · 1줄 · 11/23 · 라벨 우선순위 3 |
| `clear_tag_hint` | S05 | 힌트 사용 | Hint used | 5 | 9 | L · 1줄 · 11/23 · 등급과 병기 |
| `clear_grade` | S05 | {g}등급 | Grade {g} | 3 | 7 | L · 1줄 · 11/23 · 보조 1줄 (01 7.3) |
| `clear_retry_note` | S05 | 별은 이번 시도의 되감기 수로 정해요 | Stars count this try's rewinds | 20 | 30 | B · 1줄 · 21/43 · 재도전 완료 라벨 ≠ 별 감점 (01 7.3) |
| `clear_answer_note` | S05 | 정답을 본 판이라 별을 저장하지 않아요 | You viewed the answer, so we don't save stars | 21 | 45 | B · 1줄 · 21/43 · 01 7.2 |
| `clear_past_note` | S05 | 지난 판이라 별은 저장하고 연속 기록은 그대로 둬요 | Past board: your stars count, your streak stays | 28 | 47 | B · 한 2줄·영 1줄 · 21/43 · T9 |
| `clear_streak` | S05 | 연속 {d}일째예요 | {d}-day streak | 8 | 12 | B · 1줄 · 21/43 |
| `clear_replay` | S05 | 덧칠 다시 보기 | Replay my drops | 8 | 15 | BTN · 1줄 · 8/17 · → S07 |
| `clear_share` | S05 | 결과 공유 | Share result | 5 | 12 | BTN · 1줄 · 8/17 · → S09, 키 S |
| `clear_next` | S05 | 다음 판 | Next board | 4 | 10 | BTNF · 1줄 · 18/38 · 하단 12px 고정, 키 N |
| `clear_next_map` | S05 | 지도로 가기 | Go to map | 6 | 9 | BTNF · 1줄 · 18/38 · 오늘 판 끝 → 지도 (01 5.6) |
| `clear_view_aria` | S05 | 판 보기 | View board | 4 | 10 | A · 화면 비표시 · - · 44×44 아이콘 |

- 표시 순서 = 명세 3.5: 재번짐 → `clear_title` → `clear_rewinds` → `clear_key` → 라벨·등급 보조 1줄 → `clear_next`
- 보조 안내 3종(`clear_retry_note`·`clear_answer_note`·`clear_past_note`) = 해당 판만 1개 표시

### 2.9 S06 실패

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `fail_title` | S06 | 여분 잉크를 다 썼어요 | You're out of spare ink | 12 | 23 | T · 1줄 · 16/33 · '실패' 낱말 미사용 |
| `fail_title_giveup` | S06 | 이 판을 끝냈어요 | You ended this board | 9 | 20 | T · 1줄 · 16/33 · S08 끝내기 뒤 |
| `fail_summary` | S06 | 다른 칸 {n}개 · 갈린 곳: {k}번째 방울 | Different cells: {n} · Split at: drop {k} | 22 | 37 | B · 1줄 · 21/43 · 05 #6 형식 |
| `fail_earlier` | S06 | 갈린 곳보다 앞 방울도 살펴보세요 | Check drops before the split too | 18 | 32 | B · 1줄 · 21/43 · 23.5% 대응 |
| `fail_retry` | S06 | 재도전 | Try again | 3 | 9 | BTNF · 1줄 · 18/38 · 336×52, 키 R |
| `fail_retry_note` | S06 | 여분 잉크 {S}개로 처음부터 | Restart with {S} spare ink | 14 | 24 | L · 1줄 · 11/23 |
| `fail_last` | S03·S06 | 직전 시도 보기 | See last try | 8 | 12 | BTN · 1줄 · 8/17 · 시도 ≥ 2 |
| `fail_answer` | S06 | 정답 보기 | Show answer | 5 | 11 | BTN · 1줄 · 8/17 · → S07, 키 A |
| `fail_answer_warn` | S06 | 정답을 보면 이 판은 '정답 열람'으로 남아요 | Viewing the answer marks this board "Answer viewed" | 25 | 51 | B · 한 1줄·영 2줄 · 21/43 |
| `fail_map` | S06 | 지도로 | To map | 3 | 6 | BTN · 1줄 · 8/17 · 광고 0 |

### 2.10 S07 재생

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `replay_answer_title` | S07 | 정답 순서 | Answer order | 5 | 12 | T · 1줄 · 16/33 |
| `replay_mine_title` | S07 | 내 덧칠 | My drops | 4 | 8 | T · 1줄 · 16/33 |
| `replay_last_title` | S07 | 직전 시도 | Last try | 5 | 8 | T · 1줄 · 16/33 |
| `replay_step` | S07 | 재생 {k}/{K} | Playing {k}/{K} | 6 | 11 | L · 1줄 · 11/23 |
| `replay_answer_logged` | S07 | 정답 열람으로 기록했어요 | We logged this as Answer viewed | 13 | 31 | L · 1줄 · 15/31 · 정답 재생 때만 (L 폭 214) |
| `replay_skip` | S07 | 건너뛰기 | Skip | 4 | 4 | BTNX · 1줄 · 5/10 · 110×52, 키 Esc |
| `replay_again` | S07 | 다시 재생 | Replay | 5 | 6 | BTN · 1줄 · 8/17 |
| `replay_back` | S07 | 판으로 돌아가기 | Back to board | 8 | 13 | BTN · 1줄 · 8/17 |

### 2.11 S08 포기 확인

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `giveup_q` | S08 | 이 판을 끝낼까요? | End this board? | 10 | 15 | T · 1줄 · 16/33 |
| `giveup_body` | S08 | 끝내면 이 판을 실패로 기록해요. 재도전은 할 수 있어요 | We'll record this board as not cleared. You can still try again | 31 | 63 | B · 한 2줄·영 2줄 · 21/43 |
| `giveup_continue` | S08 | 계속하기 | Keep playing | 4 | 12 | BTND · 1줄 · 6/12 · 기본 초점, Esc |
| `giveup_end` | S08 | 끝내기 | End board | 3 | 9 | BTND · 1줄 · 6/12 · 경고 색 → S06 |

- 기본 초점 = `giveup_continue`, Esc = 계속하기 (02 7.3 #3) [확인: 열람]
- 02 와이어프레임 버튼 "포기 확정" → `giveup_end` "끝내기" 로 교체 요청 (1.2 용어)

### 2.12 S09 공유

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `share_title` | S09 | 결과 공유 | Share result | 5 | 12 | T · 1줄 · 16/33 |
| `share_preview` | S09 | 미리 보기 | Preview | 5 | 7 | L · 1줄 · 11/23 |
| `share_safe_note` | S09 | 정답 순서와 색 위치는 들어가지 않아요 | Answer order and color spots stay hidden | 21 | 40 | B · 1줄 · 21/43 |
| `share_copy` | S09 | 복사하기 | Copy | 4 | 4 | BTNF · 1줄 · 18/38 · 336×52 |
| `share_copied` | S09 | 복사했어요. 원하는 곳에 붙여 넣으세요 | Copied. Paste it wherever you like | 21 | 34 | B · 1줄 · 21/43 |
| `share_native` | S09 | 공유하기 | Share | 4 | 5 | BTNF · 1줄 · 18/38 · Web Share 지원 기기만 |
| `err_copy` | S09 | 복사하지 못했어요. 아래 글을 길게 눌러 복사하세요 | Couldn't copy. Press and hold the text below to copy it | 28 | 55 | B · 한 2줄·영 2줄 · 21/43 · 02 4.2 복사 실패 |

- 결과 없음 → S05 `clear_share` 버튼 비표시 (02 4.2), 연쇄 번짐 공유 0 (T3)

### 2.13 S10 규칙 보기

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `rules_title` | S10 | 규칙 | Rules | 2 | 5 | T · 1줄 · 16/33 |
| `rules_demo_aria` | S10 | 번짐 시연: 방울 1개가 십자로 번져요 | Demo: one drop spreads in a cross | 21 | 33 | A · 화면 비표시 · - · 3×3 시연 그림 |
| `rules_demo_still` | S10 | 놓기 전 · 놓은 뒤 | Before · After | 11 | 14 | L · 1줄 · 11/23 · 움직임 줄이기 = 정지 2장 |
| `rules_demo_again` | S10 | 시연 다시 보기 | Replay demo | 8 | 11 | BTNF · 1줄 · 18/38 · 336×44 |
| `rules_spare_title` | S10 | 요일별 여분 잉크 | Spare ink by day | 9 | 16 | L · 1줄 · 24/50 · 표 제목 |
| `rules_spare_mon_thu` | S10 | 월~목: 3개 | Mon–Thu: 3 | 7 | 10 | L · 1줄 · 11/23 · 표 행 1 (01 5.5) |
| `rules_spare_fri_sat` | S10 | 금·토: 2개 | Fri–Sat: 2 | 7 | 10 | L · 1줄 · 11/23 · 표 행 2 |
| `rules_spare_sun` | S10 | 일: 1개 | Sun: 1 | 5 | 6 | L · 1줄 · 11/23 · 표 행 3 |
| `rules_spare_note` | S10 | 되감기 1번에 여분 잉크 1개를 써요 | Each rewind uses 1 spare ink | 20 | 28 | B · 1줄 · 21/43 |
| `rules_ok` | S10 | 알겠어요 | Got it | 4 | 6 | BTNF · 1줄 · 18/38 · 336×52, Esc |

- 규칙 3줄 = `rule_one` · `rule_cross` · `rule_cover` (02 S10 ①②③) + `rule_goal`, 별 기준 = `clear_star_rule` 공용
- 요일별 여분 표 = 01 5.5 동결본 현행값 (월~목 3 · 금·토 2 · 일 1) [확인: 열람 02 1장·01 5.5] / 덧칠+ 빌드 확정값 [미확인: 8팀]

### 2.14 S11 설정

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `set_title` | S11 | 설정 | Settings | 2 | 8 | T · 1줄 · 16/33 |
| `set_sound` | S11 | 소리 | Sound | 2 | 5 | L · 1줄 · 11/23 · 행 1 |
| `set_on` | S11 | 켬 | On | 1 | 2 | L · 1줄 · 11/23 |
| `set_off` | S11 | 끔 | Off | 1 | 3 | L · 1줄 · 11/23 |
| `set_no_audio` | S11 | 이 기기에서는 소리가 나지 않아요. 화면 표시만으로 계속할 수 있어요 | Sound isn't available here. You can keep playing with on-screen cues | 38 | 68 | B · 한 2줄·영 2줄 · 21/43 · 02 4.2 S05 소리 장치 없음 |
| `set_motion` | S11 | 움직임 줄이기 | Reduce motion | 7 | 13 | L · 1줄 · 11/23 · 행 2 |
| `set_motion_device` | S11 | 기기 설정 따름 | Follow device | 8 | 13 | L · 1줄 · 11/23 · 기본값 |
| `set_motion_desc` | S11 | 완성 때 다시 번지는 연출을 건너뛰어요 | Skips the replay animation on clear | 21 | 35 | B · 1줄 · 21/43 · 소리 유지 |
| `set_zoom_default` | S11 | 목표판 기본 크게 | Large target by default | 9 | 23 | L · 1줄 · 11/23 · 행 3 |
| `set_zoom_desc` | S11 | 좁은 화면에서 목표판을 크게 펼쳐 둬요 | Keeps the target large on narrow screens | 21 | 40 | B · 1줄 · 21/43 · 02 6장 [제안] |
| `set_shortcuts` | S11 | 글자 단축키 | Letter shortcuts | 6 | 16 | L · 1줄 · 11/23 · 행 4, 기본 켬 |
| `set_shortcuts_desc` | S11 | 끄면 H·T·N 같은 글자 키가 작동하지 않아요 | Turn off to stop single-letter keys like H, T, N | 26 | 48 | B · 1줄 · 21/43 · WCAG 2.1.4 |
| `set_keys_help` | S11 | 방향키 이동 · 1~6 칩 · Enter 놓기 · Backspace 되감기 · Esc 취소 | Arrows move · 1–6 chips · Enter drops · Backspace rewinds · Esc cancels | 50 | 71 | B · 한 2줄·영 2줄 · 21/43 · 02 8장 키 표 요약 1줄 (화면 폭상 2줄) |
| `set_lang` | S11 | 언어 | Language | 2 | 8 | L · 1줄 · 11/23 · 행 5 |
| `set_lang_ko` | S11 | 한국어 | 한국어 | 3 | 3 | L · 1줄 · 11/23 · 자기 언어 표기 |
| `set_lang_en` | S11 | English | English | 7 | 7 | L · 1줄 · 11/23 · 자기 언어 표기 |
| `set_storage_note` | S11 | 기록은 이 기기에만 저장해요. 분석 도구는 쓰지 않아요 | We keep records on this device only. No analytics | 30 | 49 | B · 한 2줄·영 2줄 · 21/43 · 02 10장 |
| `set_reset` | S11 | 기록 지우기 | Erase records | 6 | 13 | BTNF · 1줄 · 18/38 · 행 6 → S12 |
| `set_credits` | S11 | 만든 사람·라이선스 | Credits and licenses | 10 | 20 | BTNF · 1줄 · 18/38 · 336×44 |

- 행 순서 = 소리 · 움직임 줄이기 · 목표판 기본 크게 · 글자 단축키 · 언어 · 기록 지우기 (02 와이어프레임 6행) [확인: 열람]
- `set_keys_help` = 02 8장 키 표 요약, 글자 단축키 전체 목록 = S10 하단 표 대상 [제안]
- Z = Backspace 보조 키 (T10) → 도움말 줄에는 Backspace 만 표기 (1줄 길이)

### 2.15 S12 기록 지우기 확인

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `set_reset_q` | S12 | 기록을 모두 지울까요? | Erase all records? | 12 | 18 | T · 1줄 · 16/33 |
| `set_reset_body` | S12 | 별·연속 기록·판 기록을 지우고 되돌릴 수 없어요 | This erases stars, streak and board records for good | 27 | 52 | B · 한 2줄·영 2줄 · 21/43 |
| `set_reset_no` | S12 | 취소 | Cancel | 2 | 6 | BTND · 1줄 · 6/12 · 기본 초점 |
| `set_reset_yes` | S12 | 지우기 | Erase | 3 | 5 | BTND · 1줄 · 6/12 · 경고 색 |
| `set_reset_done` | S12 | 기록을 지웠어요. 입문부터 다시 시작해요 | We erased your records. You'll start from the tutorial | 22 | 54 | B · 한 1줄·영 2줄 · 21/43 · → S01-a |
| `err_reset_fail` | S12 | 기록을 지우지 못했어요. 브라우저 설정의 사이트 데이터에서 지우세요 | Couldn't erase records. Clear this site's data in browser settings | 37 | 66 | B · 한 2줄·영 2줄 · 21/43 · 02 4.2 삭제 실패 |

### 2.16 S13 연쇄 번짐 판

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `cb_title` | S13 | 연쇄 번짐 | Chain Bloom | 5 | 11 | T · 1줄 · 16/33 · 가칭 |
| `cb_mode` | S13 | 연쇄 번짐 방식 | Chain Bloom mode | 8 | 16 | L · 1줄 · 11/23 · T4 확정 |
| `cb_step` | S13 | 빈 칸을 눌러 미리 보고, 한 번 더 눌러 떨어뜨리세요 | Tap an empty cell to preview, then tap again to drop | 30 | 52 | B · 한 2줄·영 2줄 · 21/43 · U7 수정 (2탭 동작 일치) |
| `cb_rule` | S13 | 먹물이 닿은 알은 터지며 다음 알로 이어져요 | Beads the ink touches burst and set off the next | 24 | 48 | B · 1줄 · 21/43 |
| `cb_legend_title` | S13 | 알 기호 | Bead symbols | 4 | 12 | L · 1줄 · 11/23 · 첫 판 범례 |
| `cb_tries` | S13 | 남은 시도 {r}번 | Tries left: {r} | 8 | 13 | L · 1줄 · 11/23 · G15 |
| `cb_tap_preview` | S13 | 한 번 더 누르면 떨어뜨려요 | Tap again to drop | 15 | 17 | B · 1줄 · 21/43 · G18 |
| `cb_confirm` | S13 | 떨어뜨리기 | Drop ink | 5 | 8 | BTN · 1줄 · 8/17 · 확정 214×52 |
| `cb_cancel` | S13 | 취소 | Cancel | 2 | 6 | BTNX · 1줄 · 5/10 · 110×52 |
| `cb_chain` | S13·S14 | 연쇄 {c} | Chain: {c} | 4 | 8 | L · 1줄 · 11/23 · G19 최종값 |
| `cb_wrong` | S13 | 알 {r}개에 닿지 못했어요. 점선 테두리 알을 보세요 | Beads not reached: {r}. See the dashed ones | 28 | 41 | B · 한 2줄·영 1줄 · 21/43 · G17 |
| `cb_wrong_tip` | S13 | 남은 알에 함께 닿는 칸을 찾으세요 | Find a cell that reaches the remaining beads | 19 | 44 | B · 1줄 · 21/43 · G17 |
| `cb_not_empty` | S13 | 알이 있는 칸이에요. 빈 칸을 누르세요 | That cell has a bead. Tap an empty cell | 21 | 39 | B · 1줄 · 21/43 |
| `cb_out` | S13·S14 | 시도를 다 썼어요. 재도전을 누르면 처음부터 해요 | You're out of tries. Tap Try again to restart | 27 | 45 | B · 한 2줄·영 1줄 · 21/43 |
| `cb_retry` | S13·S14 | 재도전 | Try again | 3 | 9 | BTNF · 1줄 · 18/38 · 용어 통일 |

### 2.17 S14 연쇄 번짐 결과

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `cb_success_first` | S14 | 한 번에 성공 | Solved on the first try | 7 | 23 | T · 1줄 · 16/33 |
| `cb_success` | S14 | {i}번째 시도에 성공 | Solved on try {i} | 10 | 15 | T · 1줄 · 16/33 · G15 |
| `cb_stars` | S14 | {i}번째 시도 → 별 {stars}개 | Try {i} → Stars: {stars} | 13 | 16 | B · 1줄 · 21/43 · T3 별 = 시도 기준 별도 키 |
| `cb_star_rule` | S14 | 1번째 ★3 · 2번째 ★2 · 3번째 ★1 | Try 1 ★3 · Try 2 ★2 · Try 3 ★1 | 24 | 30 | B · 1줄 · 21/43 |
| `cb_view_aria` | S14 | 판 보기 | View board | 4 | 10 | A · 화면 비표시 · - · 44×44 |
| `cb_next` | S14 | 다음 판 | Next board | 4 | 10 | BTNF · 1줄 · 18/38 · 광고 ① |

### 2.18 S15 광고 휴식

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `ad_paused_aria` | S15 | 광고가 끝나면 게임이 이어져요 | The game continues after the ad | 16 | 31 | A · 화면 비표시 · - · aria-live, 화면 = 포털 광고 |

- 화면 표시 문구 0 (포털 광고 화면), 광고 실패·없음 = 문구 0 + 즉시 진행 (T8) → 구판 `ad_before`·`ad_loading`·`ad_sound_back`·`ad_fail` 삭제

### 2.19 공통 띠 (G-SAVE · G-VER) · 소리 차단

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `err_save` | G-SAVE | 기록을 저장할 수 없어요. 브라우저에서 사이트 데이터를 허용하세요 | Can't save records. Allow site data in your browser | 36 | 51 | B · 한 2줄·영 2줄 · 21/43 · 02 4.1 G-SAVE |
| `err_save_warn` | G-SAVE | 창을 닫으면 진행이 사라져요 | Closing the window loses your progress | 15 | 38 | B · 1줄 · 21/43 |
| `err_save_full` | G-SAVE | 저장 공간이 가득 찼어요. 브라우저 저장 공간을 비우세요 | Storage is full. Free up browser storage | 31 | 40 | B · 한 2줄·영 1줄 · 21/43 · 용량 초과 |
| `ver_changed` | G-VER | 게임이 바뀌어 판 기록을 새로 시작해요 | The game changed, so board records start fresh | 21 | 46 | B · 1줄 · 21/43 · 02 4.1 G-VER, 자동 처리 |
| `err_audio` | 공통 | 브라우저가 소리를 막았어요. 화면을 한 번 누르세요 | Your browser blocked sound. Tap the screen once | 28 | 47 | B · 한 2줄·영 1줄 · 21/43 · 소리 켬 + 첫 입력 뒤에도 정지 상태 |

- 띠 = 상단 1줄 + 닫기 44×44 (`band_close_aria`), 저장 불가여도 플레이 가능 (02 4.1)
- 판본 바뀜 = 자동 처리 → 결과 고지만 (행동 요구 0)

### 2.20 S16 오류 전면

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 (유형 · 360px · 상한 한/영) |
|---|---|---|---|---:|---:|---|
| `err_load_title` | S16 | 판을 불러오지 못했어요 | Couldn't load the boards | 12 | 24 | T · 1줄 · 16/33 |
| `err_load` | S16 | 게임 파일을 일부만 받았어요. 다시 불러오기를 누르세요 | Only some game files arrived. Tap Reload | 30 | 40 | B · 한 2줄·영 1줄 · 21/43 |
| `err_load_again` | S16 | 계속 안 되면 페이지를 새로 고치세요 | If it keeps failing, refresh the page | 20 | 37 | B · 1줄 · 21/43 · 2회째 실패부터 |
| `err_reload_btn` | S16 | 다시 불러오기 | Reload | 7 | 6 | BTN · 1줄 · 8/17 · 240×52, Enter |

## 3. 오류·실패 문구 표

- 결론: 상황 29건 · 키 34개 전부 원인 + 해결 행동 포함 (100%), 능동형, 사과 0건
- 자동 처리 2건(`ver_changed`·`set_no_audio`) = 해결 행동이 게임 쪽 → 결과 고지
- "같은 상황 (2줄째)" = 앞 행 문구의 둘째 줄 키

### 3.1 문구 있는 상황

| 키 | 화면 ID(02) | 상황 | 원인 | 한글 | 영어 | 해결 행동 |
|---|---|---|---|---|---|---|
| `fail_summary` | S06 | 여분 0 + n = K 불일치 | 방울 배치·순서가 목표판과 다름 | 다른 칸 {n}개 · 갈린 곳: {k}번째 방울 | Different cells: {n} · Split at: drop {k} | 재도전·직전 시도 보기·정답 보기 중 선택 |
| `fail_earlier` | S06 | 같은 상황 (2줄째) | 갈린 곳보다 앞 방울이 원인일 수 있음 (23.5%) | 갈린 곳보다 앞 방울도 살펴보세요 | Check drops before the split too | 갈린 곳 앞 방울 점검 |
| `play_mismatch_head` | S03-c | 여분 ≥ 1 + n = K 불일치 | 방울 배치·순서가 목표판과 다름 | 다른 칸 {n}개 · 갈린 곳: {k}번째 방울 | Different cells: {n} · Split at: drop {k} | 결과 줄 확인 → 되감기 |
| `play_mismatch_action` | S03-c | 같은 상황 (2줄째) | 같음 | 방울 표식을 눌러 되감으세요. 앞 방울도 살펴보세요 | Tap a drop mark to rewind. Check earlier drops too | 방울 표식 눌러 되감기, 앞 방울 점검 |
| `intro_peel_locked` | S01-a | 덮인 방울 탭 | 위에 다른 방울 있음 | 이 방울 위에 다른 방울이 있어요. 맨 위부터 벗기세요 | Another drop is on top. Peel from the top | 맨 위 방울부터 벗기기 |
| `err_no_chip` | S03 | 칩 없이 칸 탭 | 칩 미선택 | 칩을 먼저 고르세요. 아래 줄에서 누르면 돼요 | Pick a chip first from the row below | 아래 칩 줄에서 칩 고르기 |
| `err_cell_taken` | S03 | 방울 있는 칸에 낙하 | 칸당 방울 1개 | 이미 방울이 있는 칸이에요. 다른 칸을 누르세요 | A drop is already here. Tap another cell | 다른 칸 누르기 |
| `err_chip_placed` | S03 | 놓은 색 칩 다시 탭 | 색당 방울 1개 | 이미 놓은 색이에요. 옮기려면 그 방울 표식을 두 번 누르세요 | You already placed that color. Tap its drop mark twice to move it | 방울 표식 2탭 되감기 → 다시 놓기 |
| `err_no_spare` | S03 | 여분 0 에서 되감기 | 여분 잉크 0개 | 여분 잉크가 0개라 되감을 수 없어요. 재도전으로 처음부터 하세요 | No spare ink left to rewind. Use Try again to restart | 재도전으로 처음부터 |
| `err_hint_spent` | S03 | 힌트 소진 뒤 힌트 탭 | 그날 힌트 1회 소진 | 오늘 힌트를 이미 썼어요. 내일 판에서 다시 받아요 | You've used today's hint. A new one comes with tomorrow's board | 다음 날 판에서 새 힌트 |
| `err_hint_none` | S03-d | hint() = null | 현재 상태에 근거 단계 없음 | 지금 상태에선 힌트를 못 찾았어요. 방울을 바꾼 뒤 다시 누르세요 | No hint for this board state. Change a drop and tap again | 방울 바꾼 뒤 다시 탭 (차감 0) |
| `err_answer_locked` | S03 | 실패 전 정답 보기 탭 | 정답 보기 = 실패 뒤 전용 | 정답은 여분 잉크를 다 쓰거나 포기하면 볼 수 있어요 | The answer unlocks when you run out of spare ink or give up | 여분 소진 또는 포기 뒤 열람 |
| `err_board_done` | S03 | 끝난 판에서 칸 탭 | 판 종료 국면 | 이미 끝난 판이에요. 다음 판을 누르세요 | This board is finished. Tap Next board | 다음 판 누르기 |
| `err_date_changed` | S03 | 플레이 중 자정 경과 | 날짜 변경 | 날짜가 바뀌었어요. 이 판을 끝내면 새 판이 열려요 | The date changed. Finish this board to open the new one | 이 판 끝내기 → 새 판 열림 |
| `map_locked_tomorrow` | S02 | 내일 노드 탭 | 날짜 미도래 | 내일 열려요 | Opens tomorrow | 내일 다시 열기 (자동 열림) |
| `map_locked_day` | S02 | 모레 이후 노드 탭 | 날짜 미도래 | {date}에 열려요 | Opens {date} | 표시 날짜에 열기 |
| `map_locked_intro` | S02 | 입문 전 날짜 노드 탭 | 입문 미완료 | 입문을 먼저 끝내세요 | Finish the tutorial first | 입문 끝내기 |
| `map_no_board` | S02 | 오늘 날짜 묶음 없음 | 내장 판 묶음 끝 (2029년 이후) | 오늘 판이 아직 없어요. 지난 판은 지난 주 보기에서 할 수 있어요 | No board for today yet. Play past boards under Show last week | 지난 주 보기에서 지난 판 |
| `map_streak_broken` | S02 | 스트릭 끊김 (1회) | 마지막 성공 ≤ 그저께 | 최고 {best}일 기록은 남아 있어요. 오늘 판으로 다시 시작해요 | You still have your best: {best} days. Start again with today's board | 오늘 판으로 다시 시작 |
| `err_save` | G-SAVE | 저장 차단 | 비공개 창·사이트 데이터 차단 | 기록을 저장할 수 없어요. 브라우저에서 사이트 데이터를 허용하세요 | Can't save records. Allow site data in your browser | 사이트 데이터 허용 |
| `err_save_warn` | G-SAVE | 같은 상황 (2줄째) | 메모리로만 진행 | 창을 닫으면 진행이 사라져요 | Closing the window loses your progress | 창 유지 또는 허용 뒤 다시 열기 |
| `err_save_full` | G-SAVE | 저장 용량 초과 | 브라우저 저장 공간 가득 참 | 저장 공간이 가득 찼어요. 브라우저 저장 공간을 비우세요 | Storage is full. Free up browser storage | 저장 공간 비우기 |
| `ver_changed` | G-VER | 판본 바뀜 | 저장 `v`·`sig` 불일치 | 게임이 바뀌어 판 기록을 새로 시작해요 | The game changed, so board records start fresh | 자동 처리: 기록 새로 시작 (행동 0) |
| `err_audio` | 공통 | 소리 차단 | 브라우저 자동 재생 정책 | 브라우저가 소리를 막았어요. 화면을 한 번 누르세요 | Your browser blocked sound. Tap the screen once | 화면 1회 탭 → 소리 켜짐 |
| `set_no_audio` | S11 | 소리 장치 없음 | Web Audio 미지원·장치 없음 | 이 기기에서는 소리가 나지 않아요. 화면 표시만으로 계속할 수 있어요 | Sound isn't available here. You can keep playing with on-screen cues | 자동 처리: 화면 표시로 진행 (행동 0) |
| `err_load_title` | S16 | 판 묶음 로드 실패 | 8초 무응답·묶음 파싱 실패 | 판을 불러오지 못했어요 | Couldn't load the boards | 다시 불러오기 |
| `err_load` | S16 | 같은 상황 (본문) | 파일 일부만 수신 | 게임 파일을 일부만 받았어요. 다시 불러오기를 누르세요 | Only some game files arrived. Tap Reload | 다시 불러오기 버튼 |
| `err_load_again` | S16 | 2회째 실패 | 같음 | 계속 안 되면 페이지를 새로 고치세요 | If it keeps failing, refresh the page | 페이지 새로 고침 |
| `err_copy` | S09 | 복사 실패 | 클립보드 권한 차단 | 복사하지 못했어요. 아래 글을 길게 눌러 복사하세요 | Couldn't copy. Press and hold the text below to copy it | 글 길게 눌러 직접 복사 |
| `err_reset_fail` | S12 | 기록 삭제 실패 | 저장소 삭제 예외 | 기록을 지우지 못했어요. 브라우저 설정의 사이트 데이터에서 지우세요 | Couldn't erase records. Clear this site's data in browser settings | 브라우저 사이트 데이터에서 삭제 |
| `cb_wrong` | S13 | 시도 실패 (알 남음) | 먹물이 남은 알에 미도달 | 알 {r}개에 닿지 못했어요. 점선 테두리 알을 보세요 | Beads not reached: {r}. See the dashed ones | 점선 테두리 알 확인 |
| `cb_wrong_tip` | S13 | 같은 상황 (2줄째) | 같음 | 남은 알에 함께 닿는 칸을 찾으세요 | Find a cell that reaches the remaining beads | 남은 알에 함께 닿는 칸 찾기 |
| `cb_not_empty` | S13 | 알 있는 칸 탭 | 빈 칸만 선택 가능 | 알이 있는 칸이에요. 빈 칸을 누르세요 | That cell has a bead. Tap an empty cell | 빈 칸 누르기 |
| `cb_out` | S14 | 시도 3회 소진 | 남은 시도 0 | 시도를 다 썼어요. 재도전을 누르면 처음부터 해요 | You're out of tries. Tap Try again to restart | 재도전 → 처음부터 |

### 3.2 문구 0 결정 (T8)

| 상황 | 원인 | 문구 0 사유 | 게임 처리 |
|---|---|---|---|
| 오프라인 (G-OFF) | `navigator.onLine = false` | 게임 파일 로드 완료 뒤 외부 요청 0 → 플레이 영향 0 | 즉시 진행, 띠 0 |
| 광고 실패·없음·쿨다운 (S15) | SDK `adError`·미충전·차단 | 다음 판이 광고를 기다릴 이유 0 (02 9.3) | 즉시 예정 화면 |

- 구판 `err_offline`·`err_offline_ad`·`ad_fail` 삭제 [확인: 02 4.1 G-OFF "표시 없음", 9.3 "문구 0"]

### 3.3 실패 안내 형식 대안 (05 #6 대응)

| 안 | 한글 | 영어 | 판정 |
|:---:|---|---|---|
| A 권장 | 다른 칸 3개 · 갈린 곳: 2번째 방울 | Different cells: 3 · Split at: drop 2 | 수량 + 지점, 둘째 줄 "앞 방울도 살펴보세요" |
| B | 다른 칸 3개 · 2번째 방울 무렵부터 달라졌어요 | 3 cells differ · Things changed around drop 2 | "무렵" 모호 |
| C 현행 | 2번째 방울부터 달라짐 | - | 23.5% 오해 원인 [확인: 명세 4장] → 기각 |

- "갈린 곳" 값 = 명세 4장 `diverge()` 결과 그대로 (계산 변경 0, 표기만 변경)
- "다른 칸 n개" = 명세 4장 불일치 칸(× ○ △) 합계
- 변경 권한 = 5부서 (명세 4장, E8-4 판정 전) → 팀장 2 결정 필요 (9장 #2)
- E0-0 동결본 문구 = 그대로 (D9 동결, 수정 금지)

## 4. 공유 줄

### 4.1 형식 3종 (덧칠+ 전용, 연쇄 번짐 공유 0 = T3)

| 안 | 구성 | 용도 | 폭 한/영(px) |
|:---:|---|---|---:|
| A 한 줄 | 게임명 + 회차 + 별 + 되감기·힌트 수 + 연속 | 글자 수 제한 채널 대체안 | 389 / 400 (실측) |
| B 기호 격자 (권장) | 머리줄(게임명 + 회차 + 별 + 연속) + 시도별 1행 | 기본 | 251 / 245 (실측, 머리줄) |
| B-2 격자 + 라벨 | B + 머리줄 끝 등급 라벨 | 정답 열람·힌트 사용·재도전 완료 판 | 331 / 366 (환산, 머리줄) |

- B 권장 사유: 05 #4 "회차 + 판 기호 격자 + 정답 비노출 + 스트릭" 4요소 전부 충족 [확인: 열람]
- 폭 = 16px, A·B = 구판 실측 [확인: 브라우저], B-2 = 환산 [추정: 10장 식, A 실측 대비 오차 ≤ 2%], 공유 줄은 채팅 앱 줄바꿈 허용 → 360px 1줄 조건 없음
- 구판 C(연쇄 번짐 공유) 삭제: T3 "대조군 지도·스트릭·공유 0"

A 예 (한 줄)

```text
덧칠 순서+ 128회 ★★☆ 되감기 1 · 힌트 0 · 연속 5일
Tint Order+ #128 ★★☆ Rewinds 1 · Hints 0 · Streak 5
```

B 예 (6방울 판, 1번째 시도 여분 소진 → 2번째 시도 되감기 1번 완성)

```text
덧칠 순서+ 128회 ★★☆ 연속 5일
◆◆◇◇◇◇ ✕
◆◆◆◇◆◆ ✓
```

```text
Tint Order+ #128 ★★☆ Streak 5
◆◆◇◇◇◇ ✕
◆◆◆◇◆◆ ✓
```

B-2 예 (5방울 판, 정답 열람 뒤 완성)

```text
덧칠 순서+ 129회 ★☆☆ 연속 6일 · 정답 열람
◆◇◇◇◇ ✕
◆◆◆◆◆ ✓
```

```text
Tint Order+ #129 ★☆☆ Streak 6 · Answer viewed
◆◇◇◇◇ ✕
◆◆◆◆◆ ✓
```

| 격자 기호 | 뜻 |
|:---:|---|
| ◆ | 그 순번 방울을 한 번에 놓음 |
| ◇ | 그 순번 방울을 1번 이상 되감음 |
| ✓ | 그 시도 완성 |
| ✕ | 그 시도 여분 잉크 소진·끝내기 |

- 열 = 낙하 순번 1~K (색·위치 무관), 행 = 시도 (최대 3행, 4번째부터 머리줄에 "재도전 n번" / "Retries: n" 추가)
- 라벨 키 = `clear_tag_answer`·`clear_tag_hint`·`clear_tag_retry` 재사용 (우선순위 1개만)
- 04 프로토타입 현행 출력(●○ 1행) ≠ B → 아래 생성 규칙으로 교체 요청 (스코어카드 C3)

```text
shareText(lang):
  head = [게임명, 회차표기(lang), 별3자, 연속표기(lang)] + (라벨 있으면 [라벨(lang)])
  rows = 시도마다: 순번 1~K → (그 시도에서 되감긴 적 있음 ? ◇ : ◆) + " " + (완성 ? ✓ : ✕)
  return head.join(" ") + "\n" + rows[-3:].join("\n")   # 색·좌표·순서↔색 대응 출력 0
```

### 4.2 정답 비노출 점검표

| # | 점검 항목 | A | B | B-2 |
|:---:|---|:---:|:---:|:---:|
| 1 | 색 이름·색 이모지(🟥 등) 0개 | 통과 | 통과 | 통과 |
| 2 | 칸 좌표·위치 정보 0개 | 통과 | 통과 | 통과 |
| 3 | 낙하 순서 ↔ 색 대응 0개 (격자 열 = 순번만) | 통과 | 통과 | 통과 |
| 4 | 목표판·내 판 그림 0개 | 통과 | 통과 | 통과 |
| 5 | 열쇠 방울 순번·기호 0개 (클리어 화면에만 표시) | 통과 | 통과 | 통과 |
| 6 | 갈린 곳 순번 0개 | 통과 | 통과 | 통과 |
| 7 | 링크에 판·정답 매개변수 0개 (게임 주소만) | 통과 | 통과 | 통과 |
| 8 | 기호 이름(`{sym}`) 0개 | 통과 | 통과 | 통과 |

- 판정 = 형식 정의 대조 [확인: 이 문서 4.1 정의] / 구현 출력 검증 = 04 담당 [미확인]
- B 노출 정보 = 방울 수 K·되감은 순번 → 판에서 이미 공개된 칩 수 + 플레이어 자신의 경로, 정답 추론 불가 [추정]

### 4.3 피할 형식 5종 대조 (3팀 결정 3, `01_ip-review.md` 6장)

| # | 피할 형식 | A | B | B-2 | 근거 |
|:---:|---|:---:|:---:|:---:|---|
| 1 | 녹·황·회 3색 사각형 5칸 × 최대 6행 | 회피 | 회피 | 회피 | 단색 기호 ◆◇, 최대 3행, 색 사각형 0 |
| 2 | "게임이름 번호 N/6" 머리줄 | 회피 | 회피 | 회피 | "128회"·"#128", 분수 표기 0 |
| 3 | "Wordle"·"-dle" 꼴 이름 | 회피 | 회피 | 회피 | 게임명 덧칠 순서+ |
| 4 | 타 데일리 퍼즐 고유 배열 (4색 4×4 등) | 회피 | 회피 | 회피 | 열 수 = K(4~6), 행 ≤ 3, 색 0 |
| 5 | 타 게임 로고·글꼴·아이콘 | 회피 | 회피 | 회피 | 텍스트·유니코드 기호만 |

- 원 샘플 `peel-and-paint-e00.html` 공유문 "(3/6 완벽)" = 분수 꼴 → 형식 2 근접, 본 명세 미사용 [확인: 동결본 열람]
- 3팀 "써도 되는 형식" 1(한 줄) = A 만 해당, B 다행 → 위험 판정 재확인 요청 (9장 #4)

## 5. 접근성 문구

### 5.1 기호 이름 (색 이름 대신)

| 기호 (명세 4.2) | 칩 번호 | 한글 이름 | 영어 이름 | 내부 색 (화면 비표시) |
|---|:---:|---|---|:---:|
| 마름모 채움 | 1 | 마름모 | Diamond | R |
| 물결 두 줄 | 2 | 물결 | Waves | B |
| 세로 막대 | 3 | 막대 | Bar | Y |
| 아래 반원 | 4 | 반원 | Half-moon | G |
| 점 네 개 | 5 | 점 넷 | Four dots | P |
| 꺾쇠 | 6 | 꺾쇠 | Chevron | O |

- `{sym}` = 위 이름, 화면 문구·스크린리더 모두 기호 이름만
- 칩 번호 = 02 8장 숫자 키 1~6 (색 순서 고정) [확인: 열람] / 번호 ↔ 기호 배정 = 명세 4.2 나열 순 [추정]

### 5.2 aria-label (요소별)

| 요소 | 화면 ID(02) | 한글 | 영어 |
|---|---|---|---|
| 목표판 칸 (색) | S03·S04 | 목표판 {r}행 {c}열, {sym} | Target row {r}, column {c}, {sym} |
| 목표판 칸 (빈칸) | S03·S04 | 목표판 {r}행 {c}열, 빈칸 | Target row {r}, column {c}, blank |
| 목표판 전체 | S03 | 목표판, 누르면 크게 보기 | Target. Tap to enlarge |
| 내 판 칸 (방울 중심) | S03 | 내 판 {r}행 {c}열, {sym}, {k}번째 방울. 두 번 누르면 되감기 | Your board row {r}, column {c}, {sym}, drop {k}. Tap twice to rewind |
| 내 판 칸 (번진 칸) | S03 | 내 판 {r}행 {c}열, {sym} | Your board row {r}, column {c}, {sym} |
| 내 판 칸 (불일치 덧붙임) | S03-c | 비어야 할 칸 / 칠해야 할 칸 / 색이 다른 칸 | should be blank / should be colored / wrong color |
| 칩 (남음) | S03 | {i}번 {sym} 칩 | Chip {i}, {sym} |
| 칩 (선택됨) | S03 | {i}번 {sym} 칩, 선택됨 | Chip {i}, {sym}, selected |
| 칩 (사용함) | S03 | {i}번 {sym} 칩, {k}번째로 놓음 | Chip {i}, {sym}, placed as drop {k} |
| 여분 잉크 | S03 | 여분 잉크 {S}개 중 {s}개 | Spare ink {s} of {S} |
| 별 | S05·S14 | 별 3개 중 {stars}개 | {stars} of 3 stars |
| 지도 노드 (완성) | S02 | `map_node_aria` | 같음 |
| 지도 노드 (그 외) | S02 | `map_node_aria_plain` | 같음 |
| 소리 버튼 | S02·S11 | `map_sound_on_aria` / `map_sound_off_aria` | 같음 |
| 설정 버튼 | 전 화면 | 설정 열기 | Open settings |
| 규칙 버튼 | S02·S03~S07 | 규칙 보기 | Show rules |
| 지도 버튼 | S03~S07 | 지도로 가기 | Back to map |
| 닫기 (×) | S04·S09·S10 | `common_close` | 같음 |
| 띠 닫기 | G-SAVE·G-VER | `band_close_aria` | 같음 |
| 판 보기 | S05·S14 | `clear_view_aria` / `cb_view_aria` | 같음 |
| 번짐 시연 | S10 | `rules_demo_aria` | 같음 |
| 연쇄 번짐 칸 | S13 | {r}행 {c}열, 빈 칸 / {sym} 알 | Row {r}, column {c}, empty / {sym} bead |

### 5.3 실시간 안내 (aria-live)

| 시점 | 화면 ID(02) | 한글 | 영어 |
|---|---|---|---|
| 방울 낙하 | S03 | {sym} 방울을 {r}행 {c}열에 놓았어요. 남은 방울 {m}개 | {sym} drop placed at row {r}, column {c}. Drops left: {m} |
| 되감기 미리 보기 | S03-b | `play_rewind_preview` + `play_rewind_hint` | 같음 |
| 되감기 확정 | S03 | `play_rewind_done` | 같음 |
| 불일치 판정 | S03-c | `play_mismatch_head` + `play_mismatch_action` | 같음 |
| 힌트 표시 | S03-d | 힌트 칸: 목표판 {r}행 {c}열. {rule} | Hint cell: target row {r}, column {c}. {rule} |
| 완성 | S05 | `clear_title` + `clear_rewinds` + `clear_key` | 같음 |
| 실패 | S06 | `fail_title` + `fail_summary` | 같음 |
| 재생 단계 | S07 | `replay_step` | 같음 |
| 광고 시작 | S15 | `ad_paused_aria` | 같음 |
| 오류·띠 | S16·G-SAVE·G-VER | 해당 키, aria-live="assertive" | 같음 |
| 그 외 | 전 화면 | aria-live="polite" | 같음 |

- 소리 없이 진행 가능: 소리 정보(상승음·열쇠 방울 강조음) = 같은 내용 문구 `clear_key` 존재 [확인: 이 문서 대조]
- 움직임 줄이기: 재번짐 생략 시에도 `clear_rewinds`·`clear_key` 즉시 표시 (명세 3.5) [확인: 명세 열람]

## 6. 연쇄 번짐 문구 (S13·S14)

| 결함·결정 | 현행 (동결본 `chain-bloom-e00.html`) | 변경 문구 키 | 변경 내용 |
|---|---|---|---|
| G15 성공해도 시도 소모 표시 | "시도 ●●○" 성공 뒤 그대로 | `cb_tries`, `cb_success`, `cb_success_first` | 진행 중 "남은 시도 n번", 성공 "n번째 시도에 성공" |
| G17 오답 피드백 약함 | 흔적 3초 뒤 사라짐, 고정 힌트 | `cb_wrong`, `cb_wrong_tip` | 못 닿은 알 수 + 점선 테두리 유지 안내 |
| G18 빈 칸 오탭 즉시 소모 | 확인 단계 없음 | `cb_tap_preview`, `cb_confirm`, `cb_cancel` | 1탭 미리 보기 + 확정 막대 |
| G19 초반 "연쇄 ×2" 표시 | 중간값 팝업 | `cb_chain` | 최종값 1회 표시 |
| G20 개발 문서 참조 바닥글 | "…정답 칸 수는 문서 5장 표" | (삭제) | 바닥글 전체 삭제, 규칙 = `cb_step`·`cb_rule` 2줄 |
| 별 기준 (T3) | 시도 수 기준 | `cb_stars`, `cb_star_rule` | 덧칠+ 별과 다른 키, 지도 합산 0 |
| 용어 통일 | "다시 하기" | `cb_retry` | "재도전" |
| 모드 표기 (T4) | "방향 대안 B 샘플" | `cb_mode` | "연쇄 번짐 방식" 확정 |
| 모드 전환 (T4) | - | `cb_switch` 삭제 | 진입 = `?arm=chain` 주소만, 전환 버튼 0 |

- 진입·메타 (T3): S13 직행, 지도·스트릭·공유 0 → S14 버튼 = 판 보기·다음 판·재도전만
- `cb_wrong_tip` = 남은 알 수 무관 일반형으로 변경 (구판 "남은 알 둘" 고정 → 판마다 불일치 위험 제거)
- 현행 문구 = 동결본 열람 [확인: `chain-bloom-e00.html`], 동결본 수정 0

## 7. 플레이테스트 결함 대응 (문구 관련)

| 결함 | 내용 | 대응 키 | 화면 ID(02) | 검증 방법 |
|---|---|---|---|---|
| G3 | 되감기 2탭 확정 안내가 화면 밖 | `play_rewind_preview`, `play_rewind_hint`, `play_rewind_btn` | S03-b | 360×640 확정 막대 y 576 안 1줄 (04) |
| G4 | 규칙 첫 화면 밖 | `rule_cross`, `rule_cover`, `rule_goal`, `rule_one` | S01-a·S01-b·S10 | 첫 판 스크롤 0 상태 노출 |
| G7 | 쓴 칩 탭 = 안내만 | `play_used_chip_tap` | S03-b | 쓴 칩 탭 → 확정 막대 |
| G8 | "금 사양"·여분 감소 설명 없음 | `play_day_rule`, `rules_spare_*` | S03·S10 | 금 판 진입 3초, "사양" 낱말 0 |
| G10 | 등급 기준 설명 없음 | `clear_star_rule`, `clear_rewinds`, `clear_grade` | S05·S10 | 클리어 화면 별 기준 1줄 |
| G12 | 일치 막대 도중 감소 | `intro_matchbar` | S01-b | 최종 일치만 갱신 |
| G15·G17·G18·G19·G20 | 연쇄 번짐 | 6장 | S13·S14 | 6장 |
| G21 | 셋째 별 작게 | 별 aria "별 3개 중 n개" | S05 | 크기 = 02, 문구 = 별 수 병기 |
| K1 | 판 선택 수단 없음 | `map_*` | S02 | 노드 탭 → 판 진입 (01·04) |

- G1·G2·G5·G6·G9·G11·G13·G16 = 연출·배치 결함 → 문구 대응 0, 02·04 담당
- 결함 원문 = `86_playtest/02_persona-logs.md` 5.1·5.2 [확인: 열람]

## 8. 자체 점검 (C1~C3·H1)

| # | 5점 기준 | 충족 근거 | 자가 점수 |
|:---:|---|---|:---:|
| C1 ★ | 전 화면 문구 키·한글·영어·글자 수·사용 화면 표, 화면 명세 ID와 1:1 | 232키 전부 "화면 ID(02)" 열, 2.0 표 = S00~S16·띠 전부 키 ≥ 1, 스코어카드 누락 목록 15항목 반영 (부록 B.2) | 5 |
| C2 | 전 오류 원인+해결, 능동형, "다른 칸 n개 + 갈린 지점" | 3장 29건 100%, `err_offline_ad` 모순 제거 (문구 0 결정 3.2), 3.3 대안 3개 | 5 |
| C3 | 회차 + 기호 격자 + 별 + 스트릭, 비노출 검증, 피할 형식 5종 | 4장 형식 3종(A·B·B-2), 점검 8항목, 5종 대조, 04 출력 교체용 생성 규칙 | 5 |
| H1 | 결론 먼저, 한 줄 = 한 정보, 3단계 이내, [확인]/[미확인] | 요약 3줄, 3장 표 = 1행 1키 (복합 셀 `<br>`·" / " 0) | 5 |

- 남은 위험: 줄 판정 = 환산식 [추정] → 04 실측 불일치 시 해당 키만 수정
- C3 구현 일치 = 04 재작업 결과 대기 [미확인]
- 능동형 점검: 피동 어미(저장돼요·기록돼요·지워지고·잠겨요·닫혀요·받아졌어요·되감겨요) 0건, 영어 수동태(is saved·are erased·is placed·Recorded as) 0건 [확인: 재작업 중 grep 대조]

## 9. 미확인·후속 결정

| # | 항목 | 상태 | 결정 주체 |
|:---:|---|---|---|
| 1 | 게임명 "덧칠 순서+" / "Tint Order+", "연쇄 번짐" / "Chain Bloom" | 가칭, 동명 판정 [미확인] (3팀 결정 4) | 3팀·메인 |
| 2 | 갈린 곳 문구 교체 (3.3 A) | 5부서 결정 대기, 미결정 시 현행 | 팀장 2 |
| 3 | 02 와이어프레임 문구 교체 ("포기 확정"→"끝내기", "지난 주 보기 (놓친 날 1)"→`map_past_show`, 개조식 띠·S16 문구 → 해요체 키) | 요청 | 02·04 |
| 4 | 공유 B 다행 형식 위험도 | 3팀 "써도 되는 형식" = 1행 → 재확인 요청 | 3팀 |
| 5 | 요일별 여분 덧칠+ 빌드 확정값 | 현행 동결본 값 사용 [미확인] | 8팀 |
| 6 | 모바일 글꼴(Android·iOS) 폭 | [미확인], 환산식만 | 04 실기기 |
| 7 | `clear_grade` 등급·별 동시 표시 | 01 7.3 "보조 1줄" 채택 [확인: 열람], 사용성 검증 [미확인] | 05 |
| 8 | 칩 번호 ↔ 기호 배정 순 | 명세 4.2 나열 순 [추정] | 02·8팀 |
| 9 | 01 8장 첫 화면 안내 합쇼체("오늘 판이 열렸습니다" 등) | 03 키(해요체)로 교체 요청 | 01 |

- 구판 #6 별 저장 → T9 해소, #7 놓친 날 연습 → T9 해소, #8 광고 사전 고지 → T8 해소(문구 0), #11 `cb_switch` → T4 해소(삭제)

## 10. 부록 A: 측정 조건·출처

| 항목 | 값 |
|---|---|
| 1자 폭 실측 | 내장 브라우저 Chromium 156 (Windows 10), Canvas `measureText`, 글꼴 스택 `system-ui, "Segoe UI", "Malgun Gothic", "Apple SD Gothic Neo", "Noto Sans KR", sans-serif`, 2026-12-08 (구판 측정) |
| 한글 1자 폭 (16px) | 16.0px [확인: 측정] |
| 영어 평균 1자 폭 (16px) | 7.67px [확인: 측정, 영문 41자 문장 평균] |
| 줄 판정 환산식 | 한글 16 · 영 소문자 7.5 · 대문자 9.6 · 숫자 8.8 · 공백 4.4 · 구두점 4.2 · 기호 16 (px, 16px 기준) × 글꼴 크기/16 × 굵게 1.05 [추정: 실측 평균 분해] |
| 글자 수 | Python `len()` (공백 포함), 예시값 대입 |
| 생성 방식 | 문구 데이터 1벌 → 표·글자 수·줄 판정 스크립트 생성 (작업 폴더 밖 임시 파일, 프로젝트 파일 추가 0) |
| 외부 요청·유료 도구 | 0건 |
| 동결본 | 열람만, 수정 0 (해시 = `baseline-values.md` 5장, 팀장 검증 `_scorecard.md` 5장 [확인]) |

| 출처 | 사용 부분 |
|---|---|
| `docs/50_uiux/lead-2/_scorecard.md` 3·4장 | T1~T10 결정, 재작업 지시 |
| `docs/50_uiux/lead-2/_checklist.md` | C1~C3·H1 채점 기준 |
| `docs/50_uiux/lead-2/members/02_screen-spec.md` 2·4·5·7·8·9·10장 | 화면 ID, 상태·띠 문구 자리, 버튼 폭, 키 표, 광고 규칙, 저장 안내 |
| `docs/50_uiux/lead-2/members/02_wireframes/wireframes.html` | S04·S07·S08·S10·S11·S16 문구 자리 (열람만) |
| `docs/50_uiux/lead-2/members/01_user-flows.md` 4.3·5·6·7·8·9장 | 입문 이어하기·건너뛰기, 지도 배치·하단 버튼 순, 스트릭, 별 저장, 대조군 |
| `docs/00_foundation/baseline-values.md` | 동결본 해시·D4 |
| `docs/80_gameplay/01_core-rules-spec.md` 3·4장 | 되감기·등급 라벨·별·클리어 순서·불일치 기호·갈린 지점·기호 6종 |
| `docs/10_idea/fun-audit/05_verdict.md` 3장 #4·#6 | 공유 4요소, 실패 안내 재설계 (23.5%) |
| `docs/86_playtest/02_persona-logs.md` 5.1·5.2 | G1~G21·K1 |
| `docs/30_legal/_summary.md` 결정 3·4·7·16, `01_ip-review.md` 6장 | 피할 형식 5종, 이름 주의, 아동 지향 금지, Bubble 미사용 |

## 11. 부록 B: 재작업 반영표·구 ID 대응

### 11.1 팀장 결정 반영 (T1·T4·T5·T6·T8·T9)

| 결정 | 반영 내용 | 위치 |
|---|---|---|
| T1 화면 ID 02 체계 | 전 표 "화면 ID(02)" 열, 절 제목 S00~S16 재배정, S01-a/b 분리 | 2장 전체 |
| T4 표기 | `cb_mode` = "연쇄 번짐 방식" 확정, `cb_switch` 삭제 | 2.16·6장 |
| T5 지난 판 | `map_node_missed` = "지난 판", `map_past_count` = 완성 수만, "늦게" 0 | 2.5 |
| T6 끊김 | `map_streak_broken` = "최고 {best}일 기록은 남아 있어요. 오늘 판으로 다시 시작해요" | 2.5·3.1 |
| T8 오프라인 광고 | `err_offline_ad`·`err_offline`·`ad_fail` 삭제, 문구 0 결정 표 | 2.18·3.2 |
| T9 지난 판 별 | `map_missed_play` = 별 저장·스트릭 변화 0, `map_node_aria` 별 포함, `clear_past_note` 신설 | 2.5·2.8 |
| T3·T10 (연계) | 연쇄 번짐 공유 0·별 별도 키 / "힌트" 용어 유지 | 4.1·6장·1.2 |

### 11.2 누락 추가 (스코어카드 재작업 지시 (3))

| # | 누락 항목 | 추가 키 |
|:---:|---|---|
| 1 | S10 규칙 화면 (제목·시연 다시·알겠어요·요일별 여분 표) | `rules_title`, `rules_demo_again`, `rules_ok`, `rules_spare_*` 4개, `rules_demo_still`, `rule_one` |
| 2 | S04 목표판 확대 닫기 | `zoom_title`, `zoom_close`, `zoom_close_tip`, `zoom_locked_note` |
| 3 | S08 포기 확인 | `giveup_q`, `giveup_body`, `giveup_continue`, `giveup_end` |
| 4 | S12 기록 지우기 실패 | `err_reset_fail` |
| 5 | S16 오류 전면 | `err_load_title`, `err_load`, `err_load_again`, `err_reload_btn` ("다시 불러오기") |
| 6 | S02 지난 주 보기/접기 | `map_past_show`, `map_past_hide` |
| 7 | S02 클리어 수 집계 | `map_past_count`, `map_week_stars` |
| 8 | S02 내일 열림 잠김 안내 | `map_locked_tomorrow`, `map_locked_day`, `map_locked_intro`, `map_today_done` |
| 9 | S01 입문 이어하기 | `intro_resume`, `map_resume_intro` |
| 10 | S01 건너뛰기 확인 | `intro_skip_q`, `intro_skip_body`, `intro_skip_yes`, `intro_skip_no` |
| 11 | G-VER 판본 바뀜 띠 | `ver_changed`, `band_close_aria` |
| 12 | S11 글자 단축키 끔 | `set_shortcuts`, `set_shortcuts_desc` |
| 13 | S11 목표판 기본 크게 | `set_zoom_default`, `set_zoom_desc` |
| 14 | S11 저장 안내·키보드 도움말 1줄 | `set_storage_note` (분석 도구 0 추가), `set_keys_help` (02 8장 키 표) |
| 15 | S07 건너뛰기 | `replay_skip`, `replay_last_title`, `replay_answer_logged` |

- 그 밖 추가: `err_cell_taken`(02 4.2 낙하 거부), `set_no_audio`(02 4.2 소리 장치 없음), `map_no_board`(02 4.2 묶음 끝), `fail_title_giveup`·`fail_map`(02 S06), `cb_confirm`·`cb_cancel`·`cb_stars`·`cb_star_rule`(T3·G18), `nav_*`·`common_*`, `set_credits`
- 삭제 키 (사유): `load_start`(시작 버튼 0) · `play_giveup_confirm`·`play_giveup_yes`(S08 로 이동) · `err_offline`·`err_offline_ad`·`ad_fail`·`ad_before`·`ad_loading`·`ad_sound_back`(T8) · `cb_switch`(T4) · `set_close`(→ `common_back`) · `err_records_reset`(→ `ver_changed`)

### 11.3 구 가칭 ID → 02 ID

| 구 ID (03 초판) | 02 ID |
|---|---|
| S01 로딩 | S00 |
| S02 입문 | S01-a 벗기기 · S01-b 칠하기 |
| S03 진행 지도 | S02 |
| S04 판 플레이 | S03 (b·c·d) · S04 목표판 크게 · S08 포기 확인 |
| S05 실패 안내 | S06 |
| S06 클리어 | S05 |
| S07 공유 | S09 |
| S08 설정 | S11 · S12 기록 지우기 |
| S09 광고 휴식 | S15 |
| S10 오류·오프라인·저장 실패 | S16 · G-SAVE · G-VER · G-OFF(문구 0) |
| S11 연쇄 번짐 | S13 판 · S14 결과 |
| S12 정답·덧칠 재생 (신설) | S07 |
| (없음) | S10 규칙 보기 (신설 키) |

## 12. 팀장 2차 확정 (추가·수정 키)

> 근거: 05 프로토타입 실측 P1·P2·G4·G10, 04 `proto_` 키 12개 대조. 글자 수 = 공백 포함 `len()` [확인: 팀장 계산]

### 12.1 추가 6키

| 키 | 화면 ID(02) | 한글 | 영어 | 한(자) | 영(자) | 비고 |
|---|---|---|---|---:|---:|---|
| `intro_exit` | S01-a·S01-b | 지도로 돌아가기 | Back to map | 8 | 11 | BTN · U6, 입문 다시 하기 때 건너뛰기 자리 |
| `clear_grade_rule` | S05 | 첫 시도 되감기 0번 1등급 · 1번 2등급 · 2번 이상 3등급 | First try: 0 rewinds Grade 1 · 1 Grade 2 · 2+ Grade 3 | 36 | 53 | B · 한 2줄·영 2줄 · U9, G10 |
| `cb_legend_tap` | S13 | 누른 칸: 십자로 번져요 | Tapped cell: spreads in a cross | 13 | 31 | L · U16, 구 `proto_cb_lg_k` |
| `cb_legend_R` | S13 | 마름모 알: 십자로 번져요 | Diamond bead: spreads in a cross | 14 | 32 | L · 구 `proto_cb_lg_R` |
| `cb_legend_B` | S13 | 물결 알: 가로로 2칸씩 번져요 | Waves bead: 2 cells each way sideways | 17 | 37 | L · 구 `proto_cb_lg_B` |
| `cb_legend_Y` | S13 | 막대 알: 세로로 2칸씩 번져요 | Bar bead: 2 cells each way up and down | 17 | 38 | L · 구 `proto_cb_lg_Y` |

### 12.2 수정 1키

| 키 | 이전 | 확정 | 사유 |
|---|---|---|---|
| `cb_step` | 빈 칸을 한 번 눌러 먹물을 떨어뜨리세요 | 빈 칸을 눌러 미리 보고, 한 번 더 눌러 떨어뜨리세요 | 실제 2탭 확정과 불일치 (05 P2) |

### 12.3 프로토타입 전용 키 처리 (04 `proto_` 12개)

| 키 | 처리 | 사유 |
|---|---|---|
| `proto_peel_lives` · `proto_peel_fail` | 폐기 | U5 입문 기회 차감 0 |
| `proto_cb_lg_k/R/B/Y` | 정식 키로 대체 (12.1) | U16 |
| `proto_keys_more` | `set_keys_help` 2줄째로 흡수 예정, 문구 = 04 값 유지 | 글자 단축키 전체 목록 (02 8장) |
| `proto_ad_tag` · `proto_ad_count` · `proto_test` · `proto_day_skip` · `proto_today` | 출시본 제외 (시험용) | 광고 = 포털 화면, 날짜 넘기기 = 검증 도구 |

### 12.4 팀 내 문구 충돌 판정

| 충돌 | 판정 |
|---|---|
| 02 4.1 G-SAVE·G-VER 개조식 띠 문구 | 03 해요체 키 `err_save`·`err_save_warn`·`ver_changed` 채택 (`screen-spec.md` 4.1 교체 완료) |
| 02 "근거 보기" | "힌트 보기" (T10, `screen-spec.md` 전체 교체 완료) |
| 01 8장 첫 화면 안내 합쇼체 | 이 문서 키(해요체) 우선 (03 9장 #9) |
| 공유 형식 B 다행 위험도 | 3팀 "써도 되는 형식" = 1행 → 재확인 전까지 B 권장 유지, 3팀 거부 시 A(한 줄) 대체 [미확인] |
