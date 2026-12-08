# 퍼즐 게임 실패 반례 10건 + 판 클리어 연출(juice) 13요소 조사

> 작성: m04-counter-juice (아이디어 구체화팀, 재미·방향성 점검) / 작성일: 2026-12-04
> 목적: 체크리스트 A6(실패 반례)·A7(클리어 연출) 충족 자료
> 독자: 아이디어팀장, 검수팀 / 유형: 레퍼런스

## 1. 결론 4줄

1) 호평·수상은 매출을 보장하지 않음 → 반례 10건 중 6건이 "호평 + 상업 부진" [확인, 2장]
2) 반례 공통 원인 = 퍼즐 품질이 아니라 **복제 쉬움·구매 이유 부재·노출 부족·플랫폼 의존** [확인 6건 / 추정 해석]
3) 연출은 "적당히"가 최적: 연출 없음·극단 모두 경험 ↓ (Kao 2020, N=3,018) [확인: 초록·서지, 4회차 `01` U30·U31]
4) 1인 개발로 연출 13요소 전부 무료 수단 구현 가능, 합계 약 55~95시간 [추정, 3.2]

## 목차

- 1. 결론 4줄
- 2. 실패·부진 반례 (A6)
- 3. 판 클리어 연출 요소 (A7)
- 4. 피해야 할 신호 ↔ InkGrid G1~G14 대응
- 5. 우리 후보 3안 시사점
- 6. 출처 목록
- 7. 확인하지 못한 것

## 2. 실패·부진 반례 (A6)

### 2.1 표기 규칙

- [확인]: 출처 페이지에서 직접 읽음 (6장 URL)
- [미확인]: 출처 없음·검색 요약뿐·수치 비공개
- [추정]: 본인 해석
- 계열 표기: **논리**=순수 논리 / **색**=색 퍼즐 / **데일리**=데일리 퍼즐 / 기타
- 우리 후보 약칭: **A**=덧칠 순서 역추론 퍼즐 / **B**=실시간 염색 주문 / **C**=색 혼합 퍼즐

### 2.2 반례 표 (10건)

| # | 이름 (계열) | 출시 | 평가 | 성과 수치 | 실패·부진 사유 (출처 기반 1줄) | 우리 후보와 유사점 |
|:---:|---|:---:|---|---|---|---|
| X1 | Threes! (기타·수 퍼즐) | 2014 | Metacritic 92, Apple 2014 최고 iPhone 게임, Apple Design Award [확인] S1 | 유료 1위·매출 상위 25 [확인] S1 / 클론 하루 평균 15개 [확인] S2 / 판매 총량 [미확인] | 무료 웹 클론 2048이 대중 인지 차지, 개발사는 막지 못함 [확인] S1·S3 | A·C: 한 줄 규칙 격자 퍼즐 → 복제 쉬움, 웹 배포는 더 취약 |
| X2 | Puzzle Retreat (**논리**) | 2013 [미확인] | 수상 다수(이름 미기재)·호평 [확인] S4 | 다운로드·매출 비공개 [미확인] | 무료 60판 후 퍼즐 팩 판매 → 살 이유 약함, 진척 공유 장치 없음 [확인] S4 | A: 순수 논리 판 묶음 판매 = InkGrid G12·G14 구조 |
| X3 | Causality (**색**·Lights Out 변형) | 2014 | 이용자 부정 반응 없음, 초반 난이도 "좌절" 지적 [확인] S5 | Adcolony 광고 총 $1, Chartboost 일 중앙값 $0 [확인] S5 / 다운로드 총량 그림만 [미확인] | 흔한 이름 → 검색 묻힘, 영어만 출시, 홍보 무반응 [확인] S5 | C: "모든 칸을 한 색으로" 색 퍼즐, 240판 수작업에도 부진 |
| X4 | Flip (**논리**·순서 맞추기) | 2014 | Rock Paper Shotgun 호평 1건 [확인] S6 | 수치 비공개, "비용 회수 불가 확실" [확인] S6 | 1인 개발로 홍보·커뮤니티 방치, 출시 목표 미정의 [확인] S6 | A: 조각을 정해진 **순서**로 놓는 규칙 + 1인 개발 |
| X5 | Heardle (**데일리**·음악) | 2022-02 | 월 방문 6,900만 정점 (2022-03, Similarweb 추정) [확인·2차] `members/03` D4 (4회차 통일) | Spotify 인수 2022-07 → 2023-05-05 종료 (10개월) [확인·2차] S7·S8 (3회차 본문 재열람, 표기 통일) | 인수사 전략 변경, 자사 기능과 중복 [확인] S7 | A·B·C 데일리 모드: 자체 수익 없이 트래픽만 있는 데일리의 취약 |
| X6 | Monument Valley 3 (기타·공간 퍼즐) | 2024-12 | 시리즈 명성, 수상 [미확인] | Netflix 독점 6개월 후 제거 통보 [확인] S9 / 인원 약 40 → 약 30 [확인] S10 | 구독 플랫폼 단독 의존, 제거 사유 미공개·CEO "완전한 놀람" [확인] S9 | 전체: 유통 경로 1개 의존 위험 (웹+앱 동시 배포의 근거) |
| X7 | Catalyst (기타·미니멀 매칭) | 2015 | 받은 사람은 호평, 차트·SNS 반응 없음 [확인] S11 | 수치 없음, "매우 느림" [확인] S11 | 메커닉 고유성 없음 → 시각·소리로 못 메움, 유료 판매 [확인] S11 | C: 추상 미니멀 퍼즐을 연출로 차별화하려는 시도 |
| X8 | Candy Raid: The Factory (기타·탑다운 퍼즐) | 2018 [추정] | "비평은 성공, 상업은 실패" [확인] S12 | 2개월 14장, 위시리스트 160 [확인] S12 | $12 할인 없음, 무명, 데모=첫 구역, 메뉴·일시정지 없음 [확인] S12 | 전체: 소규모 개발 + UX 미완 = InkGrid U·R 계열 |
| X9 | TILTit (기타·낙하 블록) | 2019 | 평점 기재 없음 | 약 12장, 노출 185,546회, 위시리스트 41 → 162 [확인] S13 | 출시 2개월 전 마케팅, 테트리스 지배 장르, "단순해 보임" [확인] S13 | C: 색 퍼즐 앱 레드오션 + 단순해 보이는 외형 |
| X10 | Zombie Match Defense (기타·매치3+방어) | 2015 | Metacritic 약 75, Pocket Gamer Big Indie Pitch 수상 [확인] S14 | 2주 매출 $1,979 ↔ 마케팅 $4,800 [확인] S14 | 이름 기억 어려움, 유료 모델, 레벨 다양성 부족 [확인] S14 | 전체: 수상 ≠ 매출, 콘텐츠량 부족 = G13 |

- 계열 충족: 논리 2건(X2·X4), 색 1건(X3), 데일리 1건(X5) → 최소 3건 조건 충족
- 호평+부진 동시 확인: X1·X2·X4·X7·X8·X10 = 6건 [확인]

### 2.3 장르 단위 배경 수치

| 지표 | 값 | 기준 | 표기 |
|---|---|---|:---:|
| Steam 퍼즐 게임 수 | 약 4,000종 (최다 장르) | Zukowski 분석, 2020 | [확인] S15 |
| Steam 퍼즐 평균 수입 | 약 $3.7천 / 게임 (4X 전략 $86.6천) | 위와 동일, 추정 수입 | [확인] S15 |
| Steam 퍼즐 태그 적중률 | 9.5% (매출 $100k 초과 비율, 샌드박스 27.3%) | PC Gamer 보도 | [확인] S16 |

> 주의: 위 수치는 리뷰 수 기반 **추정 매출**. 모바일·웹 데일리에는 그대로 적용 불가 [추정]

### 2.4 반례에서 본 실패 원인 분류

| 원인 유형 | 해당 반례 | 건수 |
|---|---|---:|
| 노출·마케팅 부족 (출시 직전·후로 미룸) | X3·X4·X7·X8·X9 | 5 |
| 구매·재방문 이유 부재 (팩 판매·유료 단판) | X2·X7·X10 | 3 |
| 복제·레드오션 | X1·X9 | 2 |
| 유통 플랫폼 의존 | X5·X6 | 2 |
| 이름·검색 문제 | X3·X10 | 2 |
| UX·접근성 미완 | X2·X8 | 2 |
| 콘텐츠 다양성 부족 | X10 | 1 |

- 퍼즐 자체 품질 결함이 주원인으로 지목된 사례: 0건 [확인]
- 해석: "좋은 퍼즐"은 필요조건일 뿐, 노출·재방문 구조가 결과를 가름 [추정]

## 3. 판 클리어 연출 요소 (A7)

### 3.1 연출 효과의 실증 근거 (공통)

| 연구 | 대상 | 결과 | 표기 |
|---|---|---|:---:|
| Kao 2020, Entertainment Computing | 액션 RPG 4버전(없음·중간·높음·극단), N=3,018 | 없음·극단 모두 플레이 시간·경험 유의하게 ↓ | [확인: 초록] DOI 10.1016/j.entcom.2020.100359 (4회차) |
| Hicks 외 2019, CHI PLAY | Quake 3 Arena 시각 장식 | 시각 매력 ↑, 유능감은 특정 조건에서만 ↑ | [확인] 초록 S18 |
| Singhal·Schneider 2021, CHI | 휴대폰 Breakout 6버전, 38명 | 햅틱 있음 > 없음, 약함 ≈ 강함 | [확인] 초록·연구실 페이지 S19 |
| Foldit 3별 실험 (PMC) | 단백질 퍼즐 | 재도전·숙고 ↑, 리텐션 영향 없음 | [확인] S20 |

- 시사점: 연출 = 이해·성취를 **강화**하는 보조, 재미의 대체물 아님 (X7 반례와 일치) [추정]

### 3.2 연출 요소 표 (13개)

| # | 연출 요소 | 성공 사례 (2개 이상) | 효과 근거 | 1인 구현 비용 (무료 수단) |
|:---:|---|---|---|---|
| J1 | 완성 순간 판 전체 애니메이션 | Peggle 마지막 페그 "Extreme Fever"(무지개·환희의 송가) [확인] S21 / Candy Crush "Sugar Crush"(남은 수 → 특수 캔디 연쇄 폭발) [확인] S22 | Peggle 팀: 장난으로 넣었다가 이용자 반응이 커서 유지 [확인] S21 | 6~10시간, CSS keyframes + Canvas [추정] |
| J2 | 상승 음계 효과음 | Peggle: 접촉마다 음높이 상승(특허) [확인] S23 / Peggle 2: 음악 화성에 맞춘 온음계 26음 [확인] S24 | 효과 측정치 [미확인] | 2~4시간, WebAudio Oscillator + 음계 배열 [추정] |
| J3 | 입자·색종이 | Peggle 불꽃·무지개 층 쌓기 [확인] S21 / Candy Crush Sugar Crush 폭발 [확인] S22 | Hicks 2019: 시각 매력 ↑ [확인] S18 | 4~6시간, Canvas 2D 입자 200개 이하 [추정] |
| J4 | 화면 흔들림 | Vlambeer "Art of Screenshake": 카메라 6px 밀기 후 빠른 감쇠 [확인] 2차 S25 / Vlambeer 슈팅 시연 30단계 개선 [확인] S26 | Kao 2020: 과잉 시 경험 ↓ → 퍼즐은 완성 순간 1회만 [추정] | 0.5~1시간, CSS transform [추정] |
| J5 | 숫자 튀어오름(점수 팝업) | Peggle 페그 점수 표시 [미확인] / Candy Crush 연쇄 점수 [미확인] | [미확인] | 1~2시간, CSS 애니메이션 [추정] |
| J6 | 별·등급 | Angry Birds 2: 별로 계정 레벨업 → 3별 재도전 유도 [확인] S27 / Foldit 3별 실험 [확인] S20 | 재도전 ↑, 리텐션 무영향 [확인] S20 | 2~3시간 UI + 기준 설계·사람 테스트 별도 [추정] |
| J7 | 연속 기록(스트릭) | Duolingo 스트릭 [확인] S28 / Wordle 스트릭 [확인] 01문서 4.1 | Duolingo Streak Wager: D7 리텐션 +14%, 7일 스트릭 이용자 익일 지속 2.4배 [확인] S28·S29 | 3~5시간, localStorage + 시간대 처리 [추정] |
| J8 | 콤보·연쇄 칭찬 | Candy Crush 연쇄 시 음성 칭찬 [미확인] / Peggle 2 연쇄 음계 [확인] S24 | [미확인] | 2~4시간, 규칙 정의가 선행 [추정] |
| J9 | 진척 지도 | Candy Crush 사가 지도·1000단위 기념 레벨 [확인] S30 / Angry Birds 2 계정 레벨 [확인] S27 | [미확인] | 8~16시간, SVG 경로 + 노드 [추정] |
| J10 | 공유 카드 | Wordle 이모지 격자: 공유 초당 46건 [확인] 01문서 N03 / Connections 최다 공유일 300만 회 [확인] 01문서 N04 | 01문서 T3 "스포일러 없는 공유" [확인] | 텍스트 2~3시간 / 이미지 6~10시간, Canvas toBlob + Web Share API [추정] |
| J11 | 햅틱 | Singhal 2021 Breakout 실험 [확인] S19 / InkGrid 자체 햅틱(기기 검증 없음, F2) [확인] 반례 | 있음 > 없음, 약·강 차이 없음 [확인] S19 | 1시간, `navigator.vibrate` (iOS Safari 미지원 [미확인]) [추정] |
| J12 | 슬로모션·정지 프레임 | Peggle 마지막 페그 슬로모션·확대 [확인] 2차 S21 / Vlambeer 강연 자료 "slow motion" 항목 [확인] 2차 S25 | [미확인] | 2~3시간, 시간 배율 변수 [추정] |
| J13 | 완성 그림 공개·풀이 재생 | 노노그램(Picross류) 완성 시 그림 공개 [미확인] / Clues by Sam 풀이 장면 링크 공유 [확인] 01문서 4.2 | [미확인] | 4~8시간, 입력 기록 재생 [추정] |

- 합계 비용: 약 55~95시간 (1인, 기존 화면 위 추가 기준) [추정]
- 사례 2개 충족: 13개 전부 (단 J5·J8·J13 일부 사례 [미확인])

### 3.3 우선순위 (비용 대비 효과)

1) J10 공유 카드: 확인된 확산 수치 有, InkGrid R5 미구현 결함 직접 해소
2) J7 스트릭: 확인된 리텐션 수치 有 (Duolingo)
3) J1·J2·J3 완성 연출 묶음: 10~20시간, 판마다 1회 → 피로 낮음 [추정]
4) J13 풀이 재생: 후보 A(덧칠 순서)와 직결 — 덧칠 과정 자체가 연출 [추정]
5) J4·J12: 완성 순간 1회 한정 (Kao 2020 과잉 경고)
6) J6 별: 시간 기준 금지 (G11) → 수·힌트 기준

## 4. 피해야 할 신호 ↔ InkGrid G1~G14 대응

### 4.1 피해야 할 신호 표 (8개)

| # | 신호 | 반례 | InkGrid 대응 | 점검 방법 |
|:---:|---|---|---|---|
| W1 | 외부 호평·수상·테스트 통과를 "재미 검증"으로 간주 | X2·X4·X8·X10 | G1·Q2 | 낯선 사람 5명 이상 플레이 기록 |
| W2 | 다음 판을 할 이유가 판 묶음 판매·광고 힌트뿐 | X2·X10 | G12·G14 | 재방문 장치(J7·J10) 유무 |
| W3 | 한 사양 반복, 레벨 다양성 부족 | X10 | G13·C2 | 판 크기·조각 수·요일 분산표 |
| W4 | 차별점이 연출뿐, 규칙은 흔하거나 한 줄 복제 가능 | X1·X7 | G1·G6 | "규칙만 텍스트로 옮겨도 재밌나" 종이 테스트 |
| W5 | 노출·공유 장치를 출시 직전·이후로 미룸 | X3·X4·X8·X9 | R5·R7 | 공유 카드 프로토타입 시점 |
| W6 | 첫 판 접근성·UX 미완 (메뉴·안내·피드백) | X2·X8 | U1·U2·U4·G9 | 첫 60초 이탈 관찰 |
| W7 | 단일 플랫폼·제3자 유통 의존 | X5·X6 | R1 (외부 서비스 미연결) | 웹+앱 동시 배포, 자체 접속 경로 |
| W8 | 레드오션 장르 + 단순해 보이는 외형 + 흔한 이름 | X3·X9·X10 | G2·V3 | 스토어 첫 화면 비교, 이름 검색 중복 |

### 4.2 InkGrid G1~G14 전체 대응

| G | 원인 (요약) | 대응 반례 | 대응 연출·신호 |
|:---:|---|---|---|
| G1 | 재미 검증 없이 규칙 확정 | X7·X10 | W1·W4 |
| G2 | 초기 규칙 너무 쉬움 | X9 ("단순해 보임") | W8 |
| G3 | 사람 기준 난이도 근거 없음 | X3 (초반 "좌절" → 하향) | W1 |
| G4 | 후반 격자가 색으로 덮임 | - | - (반례 없음) |
| G5 | 빈칸 단서 소실 → 16색 변별 의존 | X3 (색 구분 퍼즐) [추정] | - |
| G6 | 풀이가 기계적일 가능성 | X7 | W4 |
| G7 | 같은 색 여러 칸 규칙이 직관과 충돌 | - | - (반례 없음) |
| G8 | 소유자 요구 미반영 | - | - (반례 없음) |
| G9 | 오답 이유 미표시 | X8 (UX 미완) | W6, J11 단독 피드백 금지 |
| G10 | 목표·내 배치 겹침 | - | J13 (완성 후 비교 재생) |
| G11 | 별이 시간 기준 | X1·X3 대비 [추정] | J6 기준 변경 |
| G12 | 힌트 = 보상형 광고뿐 | X2 | W2 |
| G13 | 데일리 한 사양 | X10 | W3 |
| G14 | 메타 진행 약함 | X2 | W2, J7·J9 |

- 반례로 직접 대응 안 되는 항목: G4·G7·G8 → InkGrid 고유 규칙 문제 [추정]

## 5. 우리 후보 3안 시사점

| 후보 | 가장 가까운 반례 | 주의점 | 유리한 연출 |
|---|---|---|---|
| A 덧칠 순서 역추론 | X4 Flip (순서), X2 (논리 팩) | 순수 논리 = Steam 저수익 장르, 판매 대신 데일리·공유 구조 필요 | J13 덧칠 재생, J10 공유, J7 스트릭 |
| B 실시간 염색 주문 | X9 (레드오션·단순 외형) | 실시간 → 콤보·흔들림 과잉 위험 (Kao 2020) | J2 상승 음계, J8 콤보, J4 1회 |
| C 색 혼합 퍼즐 | X3 Causality (색), X1 (복제) | 색 퍼즐 앱 다수·복제 쉬움, 이름 검색 중복 | J1 완성 번짐, J3 입자, J10 공유 |

- 방향 판단은 팀장 몫, 본 문서는 근거만 제공
- 연출 샘플(HTML)은 이번 작업 범위 밖 → `docs/10_idea/fun-audit/samples/` 별도 작업 필요 (CLAUDE.md 1-5)

## 6. 출처 목록

| ID | 내용 | URL |
|:---:|---|---|
| S1 | Threes! 평가·수상·차트 | https://en.wikipedia.org/wiki/Threes |
| S2 | 클론 하루 15개 | https://www.pocketgamer.com/articles/058810/there-are-15-new-threes-2048-clones-released-on-the-app-store-every-day/ |
| S3 | 클론 논란 | https://techcrunch.com/2014/03/24/clones-clones-everywhere-1024-2048-and-other-copies-of-popular-paid-game-threes-fill-the-app-stores/ |
| S4 | Puzzle Retreat 사후 분석 (2014-09-24) | https://mcvuk.com/development-news/melbourne-indie-the-voxel-agents-delivers-a-post-mortem-of-puzzle-retreat/ |
| S5 | Causality 사후 분석 | https://www.gamedeveloper.com/business/mini-postmortem-causality-classic-puzzle-game-reimagined |
| S6 | Flip 사후 분석 (2014-05-20) | https://gamedeveloper.com/business/postmortem-of-flip-by-perro-electrico-or-how-can-you-make-sure-you-will-not-make-money-on-your-game |
| S7 | Heardle 종료 | https://techcrunch.com/2023/04/14/spotify-is-shutting-down-heardle-the-wordle-like-music-guessing-game-it-bought-last-year |
| S8 | Heardle 연혁 | https://en.wikipedia.org/wiki/Heardle |
| S9 | Monument Valley 3 Netflix 제거 (2026-01-07) | https://mobilegamer.biz/ustwo-games-is-weaning-itself-off-apple-arcade-and-netflix-amid-strategy-shifts/ |
| S10 | ustwo 인원·PC 우선 전환 | https://www.pcgamer.com/games/puzzle/after-netflix-pulled-the-rug-from-under-monument-valley-3-six-months-after-launch-its-developer-says-its-a-pc-first-studio-we-can-build-more-direct-relationships-with-our-audience-and-community |
| S11 | Catalyst 사후 분석 | https://www.gamedeveloper.com/business/-quot-premium-mobile-games-are-dead-quot-catalyst-postmortem |
| S12 | Candy Raid 사후 분석 | https://www.gamedeveloper.com/production/candy-raid-the-factory-post-mortem |
| S13 | TILTit 사후 분석 | https://www.gamedeveloper.com/business/tiltit-postmortem-or-how-to-not-publish-a-game-in-todays-market |
| S14 | Zombie Match Defense 사후 분석 | https://www.gamedeveloper.com/business/the-story-of-a-pretty-decent-game-failing- |
| S15 | Steam 장르별 수입 (2020-10-26 보도) | https://wnhub.io/news/stores-and-publishing/item-17662 , https://howtomarketagame.com/2020/10/19/steamgenres/ |
| S16 | 퍼즐 태그 적중률 9.5% | https://www.pcgamer.com/gaming-industry/steam-week-in-review-here-are-the-top-10-most-popular-genres-on-steam/ |
| S17 | Kao 2020 (juiciness) | https://doi.org/10.1016/j.entcom.2020.100359 (초록: Semantic Scholar API 2026-12-07 열람, 구 dblp 링크 = 본문 없음) |
| S18 | Hicks 외 2019 | https://bibtex.github.io/CHI-PLAY-2019-HicksGDA.html |
| S19 | Singhal·Schneider 2021 햅틱 | https://uwaterloo.ca/haptic-experience-lab/projects/juicy-haptic-design-vibrotactile-embellishments-can-improve |
| S20 | Foldit 3별 실험 | https://pmc.ncbi.nlm.nih.gov/articles/PMC5659622 |
| S21 | The Making of Peggle | https://pcgamer.com/the-making-of-peggle |
| S22 | Sugar Crush | https://candycrush.fandom.com/wiki/Sugar_Crush |
| S23 | Peggle 특허 (음높이 상승) | https://patents.google.com/patent/US8128476 |
| S24 | Peggle Blast 음악 시스템 | https://blog.audiokinetic.com/en/peggle-blast-peg-hits-and-the-music-system |
| S25 | 화면 흔들림 수치 (2차) | https://infovore.org/tag/feel/ |
| S26 | Vlambeer 강연 요약 | https://gamedeveloper.com/design/vlambeer-co-founder-shares-advice-on-building-better-action-games |
| S27 | Angry Birds 2 별 설계 | https://www.gamedeveloper.com/game-platforms/are-casual-games-maturing-lessons-from-angry-birds-2 |
| S28 | Duolingo Streak Wager | https://blog.duolingo.com/how-duolingo-streak-builds-habit |
| S29 | Duolingo 스트릭 개선 | https://blog.duolingo.com/improving-the-streak |
| S30 | Candy Crush 기념 레벨 | https://tvtropes.org/pmwiki/pmwiki.php/Trivia/CandyCrushSaga |

- 01문서 = `docs/10_idea/members/01_reference-research.md` (재조사 없이 인용)
- 조사일: 2026-12-04, 모든 URL 열람 또는 검색 결과 요약 기준

## 7. 확인하지 못한 것

| # | 항목 | 사유 |
|:---:|---|---|
| 1 | Threes! 누적 판매량, Puzzle Retreat·Flip·Catalyst 매출 | 사후 분석에 수치 비공개 또는 그림으로만 제공 |
| 2 | Monument Valley 3 제거 사유 "리텐션 부족" | 검색 요약 1건뿐, 원문 미확인 |
| 3 | Snakebird·Cosmic Express·Imbroglio·Hue 부진 여부 | 개발자 진술 미발견 → 반례에서 제외 |
| 4 | Kao 2020 중간·높음 조건 세부 결과 | 원문 미열람, 2차 인용만 |
| 5 | J5 숫자 팝업, J8 음성 칭찬, J13 노노그램 그림 공개의 공식 출처 | 사례 존재는 일반 지식, 출처 미확보 |
| 6 | Candy Raid 출시 연도 | 기사에 연도 미기재 (10월 1일만 기재) |
| 7 | iOS Safari 진동 API 지원 여부 | 미검증 |
| 8 | 연출 구현 시간 | 본인 추정, 실측 아님 |
| 9 | 2024~2026년 데일리 퍼즐 종료 사례 | 검색 결과 없음 (Heardle 2023이 최신) |
