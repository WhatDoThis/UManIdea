# 웹/앱 퍼즐·아케이드 레퍼런스 구현 분석 (덧칠 순서+ 설계 근거, 6부서 통합 본문)

> 구분: **통합 본문 (기준안 = 2안 재판정)** / 보완본 `docs/60_engineering/adopted/reference-addendum.md` 함께 적용, 충돌 시 보완본 우선 (`docs/60_engineering/_adoption.md` 2장)
> 검수 2회차 정정 (Q1): G13 로딩 칸 = [미확인] (CtP 81% = 전환율 → 주석), 출처 등급 = 1차 33 / 2차 6 / 검색 요약 5 (1차 75%), 2.3 계수 재계산, 번들 압축 기준 열, I1 = gzip 끼리 비교, PixiJS = gzip 282,430 B 1개
> 검수 3회차 정정 (2026-12-08): Q1 2.2 "없음" 칸 출처 ID·[미확인] 표기 → 2.3 일일·포털 SDK 재계수, 2장 구성 줄 중복 표기, 보완본 A1 → 2.3 로딩 행·U4 / Q12 HEAD 명령·헤더 원문 기록 위치 (6장 보안 행) ※ 이 줄 추가로 4행 이후 행 번호 +1

> 결론: 성공 퍼즐 다수 = 엔진 없이 DOM/Canvas 직접 구현, 일일 콘텐츠는 서버 또는 내장 → 포털 외부 요청 차단 때문에 **빌드 시 생성 + 번들 내장**, 포털 3사 차이는 **단일 어댑터 인터페이스**로 흡수
> 대상: 부서장·검수팀·8팀 / 범위: 15개 사례 × 7속성 + 포털 3사 요구 사항 + 시사점 8개
> 원자료: `members/01_reference-implementations.md` (m1, 2026-12-08), 출처 ID S01~S44 = 부록 A

## 목차

1. 결론
2. 사례 비교표 (15개)
3. 포털 3사 요구 사항
4. 설계 시사점 → 설계 항목 대응
5. 미확인 목록
6. 취합 판단 (채택·폐기)
- 부록 A. 출처

## 1. 결론

1) 엔진 없는 직접 구현으로 성공 가능: 2048 JS 23,481 B, PuzzleScript Canvas 2D [확인: S15·S19]
2) 엔진 런타임 gzip: PixiJS 282,430 B (bundlephobia v8.23.0) ↔ 우리 코어 8,320 B = 약 34배 [확인: ADR-001 열람·실행] (gzip 끼리, 2048 = 비압축만 공개 → 비교 제외)
3) 일일 판: NYT·Lichess = 서버, 원본 Wordle = 내장 → Poki 외부 요청 기본 차단 [확인: S04] → 내장 채택
4) 포털 3사 공통: 판 사이 광고, 간격 = SDK 제어, localStorage 실패 대비 필수 [확인: S01·S02·S09·S10·S13]

## 2. 사례 비교표 (15개)

- 구성 (분류 합 18 = 고유 15 + 중복 3, 검수 3회차): 포털 게임 5 (G11~G15) / 일일 퍼즐 6 (G1~G5, G14) / 오픈소스 웹 퍼즐 4 (G7~G10) / 앱 중심 3 (G5·G6·G2) → 중복 = G14 (포털·일일), G5·G2 (일일·앱)
- 표기: `[확인·2차]` = 언론·개인 블로그로만 확인 / `실측` = 2026-12-08 HTTP HEAD 응답 헤더 (본문 저장 0)

### 2.1 엔진 · 렌더링 · 번들 · 로딩

| # | 게임 | 엔진/프레임워크 | 렌더링 | 번들 | 압축 기준 | 로딩 |
|:---:|---|---|---|---|---|---|
| G1 | Wordle 원본 | 없음, `main.js` 1개 [확인·2차 S20] | DOM (Web Components) [미확인 S22] | - [미확인] | - | - [미확인] |
| G2 | NYT Wordle | React 재작성 [미확인: 검색 요약 S43] | DOM [미확인] | HTML 56,964 B [확인 실측 S25] | gzip | - [미확인] |
| G3 | NYT Connections | - [미확인] | - [미확인] | 판 JSON 378 B [확인 실측 S24] | gzip | - [미확인] |
| G4 | Lichess 일일 퍼즐 | TypeScript + snabbdom [확인 S27] | DOM + SVG [확인 S28] | 보드 부품 10 KB / 31 KB [확인 S28] | gzip / 원본 | - [미확인] |
| G5 | Flow Free | 네이티브 앱 [미확인] | - [미확인] | 앱 81.2 MB [확인 S30] | 스토어 표기 (기준 [미확인]) | - [미확인] |
| G6 | Threes! | Unity (앱) [확인·2차 S31] | 웹판 - [미확인 S32] | - [미확인] | - | - [미확인] |
| G7 | 2048 | 없음, JS 10개 [확인 S15] | DOM/CSS [확인 S15] | JS 23,481 B [확인 S15] | 비압축 | - [미확인] |
| G8 | Hextris | jQuery 외 vendor 7개 [확인 S16] | Canvas [확인 S16] | 자체 58,260 B + vendor 135,735 B [확인 S16] | 비압축 (저장소 파일) | - [미확인] |
| G9 | Simon Tatham 퍼즐 | C → JS + WebAssembly [확인 S17] | - [미확인] | Mines 772,007 B (html 12,497 + js 111,143 + wasm 648,367) [확인 실측 S38] | 비압축 (압축 미요청 HEAD) | - [미확인] |
| G10 | PuzzleScript | 자체 JS 엔진 [확인 S19] | Canvas 2D [확인 S19] | 실행기 JS 260,281 B [확인 실측 S39] | 비압축 [추정: 압축 미요청 HEAD] | - [미확인] |
| G11 | Cut the Rope HTML5 | Obj-C → JS 이식 [미확인 S34] | Canvas [미확인 S34] | - [미확인] | - | - [미확인] |
| G12 | Stickman Hook (Poki) | HTML5 재작성 [확인 S05] | - [미확인] | 40 MB → 6 MB [확인 S05] | [미확인: 원문 기준 미기재] | 중앙값 29.5 s → 3.7 s [확인 S05] |
| G13 | Cannon Clash (Poki) | PlayCanvas [확인 S06] | WebGL [확인 S06] | 약 2.4 MB, 요청 76개 [확인 S06] | [미확인: 원문 기준 미기재] | - [미확인] (주석 참조) |
| G14 | Mad Skills Motocross 2 (Poki) | Defold [확인 S35] | WebGL [미확인] | - [미확인] | - | - [미확인] |
| G15 | Sandtrix (CrazyGames) | "HTML5" [확인 S36] | - [미확인] | - [미확인] | - | - [미확인] |

- CtP(Conversion to Play): 게임 페이지 방문자 중 플레이 시작 비율 [확인 S06]
- G13 CtP 81% [확인 S06] = **전환율 (로딩 시간 아님)** → 검수 2회차 로딩 칸에서 이 주석으로 이동
- G12 CtP 50% → 72%, 플레이 수 22% ↑ [확인 S05]
- 압축 기준이 다른 값끼리 비교 금지 (검수 2회차): 비교 = 같은 기준 열 값만 (I1 = gzip 끼리)

### 2.2 저장 · 일일 콘텐츠 · 포털 SDK

| # | 저장·오프라인 | 일일 콘텐츠 전달 | 포털 SDK |
|:---:|---|---|---|
| G1 | localStorage `statistics`·`darkTheme`·`colorBlindTheme` [확인·2차 S21] | 내장: 정답 배열 날짜순 JS 포함 [확인·2차 S20] | 없음 (자체 사이트) [확인·2차 S20] |
| G2 | localStorage `nyt-wordle-statistics`, 이전 시 URL `data=` [확인·2차 S21] | 서버 `/svc/wordle/v2/YYYY-MM-DD.json` 200, 미래 2027-02-01 = 404 [확인 실측 S23] | 없음 [미확인: 부재 근거 출처 미기록] |
| G3 | - [미확인] | 서버 `/svc/connections/v2/…json`, `no-store` [확인 실측 S24] | 없음 [미확인: 부재 근거 출처 미기록] |
| G4 | 서버 계정 [확인 S27] | 서버 `/api/puzzle/daily` [확인 실측 S29], UTC 자정 교체 [미확인 S42] | 없음 [미확인: 부재 근거 출처 미기록] |
| G5 | 오프라인 언급 없음 [확인 S30] | 일일 퍼즐 있음, 전달 방식 [미확인] | 없음 (앱 광고·인앱 결제) [확인 S30] |
| G6 | - [미확인] | 없음 [미확인: 부재 근거 출처 미기록] | 없음 (웹판 광고 없음) [확인·2차 S32] |
| G7 | localStorage `bestScore`·`gameState`, 실패 시 메모리 `fakeStorage` [확인 S15] | 없음 [미확인: 부재 근거 출처 미기록] | 없음 [미확인: 부재 근거 출처 미기록] |
| G8 | localStorage `saveState`·`highscores`, 매니페스트 보유 [확인 S16] | 없음 [미확인: 부재 근거 출처 미기록] | 없음 (AdSense·GA 직접 삽입) [확인 S16] |
| G9 | 웹판 저장 없음 [확인 S17] | 시드: game ID·random seed → 같은 판 [확인 S17] | 없음 [미확인: 부재 근거 출처 미기록] |
| G10 | 키 `document.URL`·`_checkpoint`, 일부 try/catch [확인 S19] | 없음 [미확인: 부재 근거 출처 미기록] | 없음 [미확인: 부재 근거 출처 미기록] |
| G11 | - [미확인] | 없음 [미확인: 부재 근거 출처 미기록] | CrazyGames 게재 [확인 S33], SDK 세부 [미확인] |
| G12 | - [미확인] | 없음 [미확인: 부재 근거 출처 미기록] | Poki 게재 [확인 S05] |
| G13 | - [미확인] | 없음 [미확인: 부재 근거 출처 미기록] | Poki 게재 [확인 S06] |
| G14 | 일일 챌린지 로컬 캐시, 순위 = 로컬 최고 초과 시 업로드 [확인 S35] | 서버 + 로컬 캐시 [확인 S35] | Poki 게재 [확인 S35] |
| G15 | - [미확인] | 없음 [미확인: 부재 근거 출처 미기록] | CrazyGames 게재 [확인 S36] |

### 2.3 속성 채움 현황 (15개, 검수 3회차 재계수)

| 속성 | [확인] 1차·실측 | [확인·2차] | 부분·[미확인] | 합 |
|---|---:|---:|---:|---:|
| 엔진/프레임워크 | 9 | 2 (G1·G6) | 4 (G2·G3·G5·G11) | 15 |
| 렌더링 | 5 | 0 | 10 | 15 |
| 번들 크기 | 10 | 0 | 5 | 15 |
| 로딩 시간 | 1 (G12) | 0 | 14 (참고: 보완본 A1 = G7 운영 사이트 1건, 별도) | 15 |
| 저장·오프라인 | 7 | 2 (G1·G2) | 6 | 15 |
| 일일 콘텐츠 | 5 (G2·G3·G4·G9·G14) | 1 (G1) | 9 (G5 전달 방식 + "없음" 근거 미기록 8) | 15 |
| 포털 SDK | 7 (G5·G8·G11~G15) | 2 (G1·G6) | 6 (G2·G3·G4·G7·G9·G10 "없음" 근거 미기록), SDK 세부 3 (별도) | 15 |

- 계수 규칙: 칸 표기 그대로 셈 (`[확인·2차]` = 별도 열, `[미확인: 검색 요약]` = 미확인), "없음" = 부재 근거 출처 ID 있으면 해당 열·없으면 [미확인] (검수 3회차), 부재 근거 출처 = 원자료 `members/01_reference-implementations.md` 68~82행
- 구 계수 정정: 엔진 10 → 9 + 2차 2 (구 = 2차 1건만 포함), 저장 9 → 7 + 2차 2, 로딩 = G13 이동 후 1 유지 / 검수 3회차: 일일 14 → 5 + 2차 1 + 미확인 9 (구 = "없음" 8건·G1 2차를 [확인] 계수), 포털 SDK 15 → 7 + 2차 2 + 미확인 6 (구 = "없음" 근거 미기록 6건 [확인] 계수)
- 로딩 시간 공개 사례 = 포털 블로그 1건 (G12), G13 = 전환율만, 보완본 A1 = 2048 운영 사이트 DOMContentLoaded 1,155 ms 1회 (광고 포함, `canvas` 1개 → 저장소판 G7 과 구성 다름 → G7 칸 미기입, 참고값) [확인: 보완본 A1, `lead-3/reference-implementations.md` 333행 B-1] → 덧칠+ 로딩은 자체 측정으로 대체 (`architecture.md` 6장)

## 3. 포털 3사 요구 사항

| 항목 | Poki | CrazyGames | GameDistribution |
|---|---|---|---|
| 크기 상한 | 공식 수치 없음 "작게" [확인 S02], 가이드 초기 5 MB·총 8 MB [확인 S03] | 총 250 MB, 파일 1,500개 [확인 S08] | 공개 수치 없음 [미확인] |
| 초기 로드 | 10초 초과 시 이탈 [확인 S02] | 초기 50 MB, 모바일 홈 20 MB, 시작까지 20초 [확인 S08] | - [미확인] |
| 화면 | 16:9, 640×360·836×470·1031×580 [확인 S02] | 데스크톱 가로 필수 [확인 S08] | iframe 크기 변화 대응 [확인 S14] |
| 필수 이벤트 | `init` → `gameLoadingFinished` → `gameplayStart`/`Stop` [확인 S01] | gameplay start (기본) / start·stop (전체) [확인 S08] | `SDK_GAME_PAUSE`·`SDK_GAME_START` [확인 S13] |
| 광고 호출 | `commercialBreak()` 매 `gameplayStart` 전 휴지점, `rewardedBreak()` [확인 S01] | `requestAd('midgame'/'rewarded')` 판 사이 [확인 S10] | `showAd()` 버튼 입력 시 [확인 S13] |
| 광고 간격 | 포털 결정, 자체 타이머 금지 [확인 S01·S02] | 미드게임 3분 1회 상한 SDK 강제 [확인 S10·S11] | SDK 내부 타이머 [확인 S13·S14] |
| 저장 | 시크릿 모드 제한 → try/catch [확인 S02] | Data 모듈, 1,048,576 B, 1초 디바운스 [확인 S08·S09] | - [미확인] |
| 외부 요청 | 기본 차단, Google 제품 승인 불가 [확인 S04] | - [미확인] | GD 서버 업로드 필수 "you will need to upload your game first" [확인 S13 재열람 2026-12-08] (구 "외부 호스팅 금지 [S44 검색 요약]" 대체) |
| 광고 차단기 | 플레이 유지, 보상 미지급 [확인 S02] | 동작 유지 [확인 S10] | 실패 시 진행 [확인 S14] |
| SDK 스크립트 | `game-cdn.poki.com/scripts/v2/poki-sdk.js` [확인 S01], 크기 [미확인] | `sdk.crazygames.com/crazygames-sdk-v3.js` br 25,876 B [확인 실측 S37] | `html5.api.gamedistribution.com/main.min.js` [확인 S13], 크기 [미확인] |

| 부가 수치 | 값 | 출처 |
|---|---|---|
| Poki CtP 기준 | 70% 초과 양호, 80% 초과 우수 | [확인 S06] |
| Poki 용량-이탈 | 1 MB 추가마다 "몇 %" 이탈 (정량 없음) | [확인 S07] |
| CG 퍼즐 평균 | 플레이 21분, D1 리텐션 6.2%, 판당 광고 8.9회 | [확인 S12] |
| CG 첫 미드게임 권장 | 3~5분 또는 3~4판 이후 | [확인 S11] |
| 엔진 빈 프로젝트 (원문 인용, 압축 기준 혼재 → 비교 미사용) | Phaser 290 KB (기준 미기재), Construct 342 KB (zip), Unity 약 11 MB (기준 미기재), Godot 10 MB (압축) | [확인 S03 재열람 2026-12-08] |
| PixiJS (비교 단일값) | gzip 282,430 B (bundlephobia v8.23.0 전체 패키지) | [확인: ADR-001] / S03 "압축 빌드 130 KB" = 압축 방식 미기재 → 비교 미사용 |

## 4. 설계 시사점 → 설계 항목 대응

| # | 시사점 | 근거 | 반영 위치 |
|:---:|---|---|---|
| I1 | 엔진 없이 직접 구현 가능 (2048·PuzzleScript), 엔진 런타임 gzip = 코어 gzip 의 약 34배 (PixiJS 282,430 B ↔ 8,320 B, gzip 끼리) | S15·S19·ADR-001 (bundlephobia) | ADR-001 |
| I2 | 의존성 누적 > 자체 코드 (Hextris vendor 135,735 B > 자체 58,260 B) | S16 | ADR-001, `architecture.md` 6장 |
| I3 | 서버 일일 판 = Poki 외부 요청 차단과 충돌, 1년 팩 gzip 17,382 B = 내장 가능 | S04·S23·S29, 팀 스파이크 | ADR-002, `architecture.md` 3·5장 |
| I4 | 내장 = 미래 정답 노출 (원본 Wordle), NYT 는 404 차단 | S20·S23 | ADR-002 위험 #2 |
| I5 | 시드·판 ID 재현 = 버그 보고 용이 | S17 | `architecture.md` 5.3, `test-strategy.md` P10 |
| I6 | 용량 ↓ = 로딩·CtP ↑ (40→6 MB, 29.5→3.7 s, CtP 50→72%) | S03·S05 | `architecture.md` 6장 예산 |
| I7 | 3사 API 상이, 공통 = 로딩·플레이 시작/중지·판 사이 광고·보상·광고 중 정지 | S01·S08·S10·S13 | ADR-004 |
| I8 | localStorage 실패 대비 (Poki 시크릿, 2048 메모리 폴백, CG 1 MB) | S02·S09·S15 | `architecture.md` 7장 |

- 추가: Hextris식 AdSense·GA 직접 삽입 = Poki 승인 불가 [확인 S04] → 전략 6장 GA4 폐기와 정합
- 추가: Poki `gameplayStop` → `commercialBreak` → `gameplayStart` 순서 = 상태 기계 '클리어 → 광고 → 다음 판' 1:1 [확인 S01]
- 추가: 앱 성공작 용량 Flow Free 81.2 MB, NYT Games 150.8 MB [확인 S30·S26] → 앱 보류(D2) 유지

## 5. 미확인 목록

| # | 항목 | 해소 방법 |
|:---:|---|---|
| U1 | Poki 초기 8 MB 요건 → **해소됨 (S03 가이드 초기 5 MB·총 8 MB [확인], 검수 1회차)** | 제출 시 개발자 화면 재확인 |
| U2 | Poki·GD SDK 스크립트 크기 (청크 전송) | 승인 후 측정 |
| U3 | GD 크기·저장 제약 | GD 개발자 FAQ |
| U4 | 공개 사례 로딩 시간 14건 → 13건 (보완본 A1 = G7 계열 운영 사이트 참고 1건 일부 해소, 검수 3회차) | 덧칠+ 자체 실측 |
| U5 | Wordle 원본 렌더링·React 재작성 | 보관 사본 |
| U6 | Cut the Rope HTML5 이식 세부 (1차 글 403) | 보관 블로그 |
| U7 | Simon Tatham 빌드 도구 | 저장소 README |

## 6. 취합 판단 (채택·폐기)

| 항목 | 판단 | 사유 |
|---|:---:|---|
| m1 사례·속성·출처 전부 | 채택 | R1~R4 5점 (`_scorecard.md`) |
| G9 크기 표기 "754 KB" | 수정 | 바이트 합 772,007 B 로 표기 (KiB·KB 혼동 제거) |
| I3 의 02 문서 gzip 17,475 B | 수정 | 팀 스파이크 level 9 실측 17,382 B 로 통일 (차이 = gzip 옵션) |
| 보안 기록 | 채택 | 설치·다운로드·계정 0, HEAD 요청 헤더만, 페이지 지시문 실행 0 / HEAD 명령 = `curl -sI <URL>` [확인: 기록 `members/01_reference-implementations.md` 161행 5.2 3)], 응답 헤더 원문 = [미확인: 원문 미보존] (값만 2.1·3장 표에 전사, 웹 재요청 금지로 복원 안 함, 검수 3회차) |

## 부록 A. 출처 (열람 2026-12-08)

| ID | 구분 | URL |
|---|:---:|---|
| S01 | 1차 | https://developers.poki.com/guide/sdk-html5 |
| S02 | 1차 | https://developers.poki.com/guide/requirements-quality |
| S03 | 1차 | https://developers.poki.com/guide/web-game-engines |
| S04 | 1차 | https://developers.poki.com/guide/external-resources-policy |
| S05 | 1차 | https://poki.com/blog/what-makes-high-quality-browser-game |
| S06 | 1차 | https://poki.com/blog/how-we-made-cannon-clash-load-fast-and-boosted-conversion |
| S07 | 1차 | https://poki.com/blog/building-web-browser-games-2026 |
| S08 | 1차 | https://docs.crazygames.com/requirements/technical/ |
| S09 | 1차 | https://docs.crazygames.com/sdk/data/ |
| S10 | 1차 | https://docs.crazygames.com/sdk/video-ads |
| S11 | 1차 | https://docs.crazygames.com/resources/midgame-ads-pacing/ |
| S12 | 1차 | https://docs.crazygames.com/resources/monetizing-puzzle/ |
| S13 | 1차 | https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation |
| S14 | 1차 | https://blog.gamedistribution.com/html5-game-development-qa-submission-issues/ |
| S15 | 1차 | https://github.com/gabrielecirulli/2048 |
| S16 | 1차 | https://github.com/Hextris/hextris |
| S17 | 1차 | https://www.chiark.greenend.org.uk/~sgtatham/puzzles/ |
| S18 | 검색 요약 | https://lists.tartarus.org/pipermail/tartarus-commits/2021-April/013968.html (검색 요약만) |
| S19 | 1차 | https://github.com/increpare/PuzzleScript |
| S20 | 2차 | https://makezine.com/2022/02/16/how-every-developer-knew-all-the-wordle-answers-from-day-one/ |
| S21 | 2차 | https://dev.to/timothee/how-wordle-kept-your-streak-alive-when-it-migrated-to-the-nyts-website-170b |
| S22 | 2차 | https://dev.to/dannyengelman/more-wordle-mordle-extending-josh-his-web-components-4li |
| S23 | 1차 실측 | https://www.nytimes.com/svc/wordle/v2/2026-12-08.json |
| S24 | 1차 실측 | https://www.nytimes.com/svc/connections/v2/2026-12-08.json |
| S25 | 1차 실측 | https://www.nytimes.com/games/wordle/index.html |
| S26 | 1차 | https://apps.apple.com/us/app/nyt-games-word-games-sudoku/id307569751 |
| S27 | 1차 | https://github.com/lichess-org/lila |
| S28 | 1차 | https://github.com/lichess-org/chessground |
| S29 | 1차 실측 | https://lichess.org/api/puzzle/daily |
| S30 | 1차 | https://apps.apple.com/us/app/flow-free/id526641427 |
| S31 | 2차 | https://en.wikipedia.org/wiki/Threes |
| S32 | 2차 | https://www.digitaltrends.com/gaming/mobile-puzzler-threes-now-playable-in-browser/ |
| S33 | 1차 | https://www.crazygames.com/game/cut-the-rope |
| S34 | 2차 | https://www.sitepoint.com/bringing-cut-the-rope-to-life-in-an-html5-browser/ (403) |
| S35 | 1차 | https://defold.com/2026/06/02/Mad-Skills-Motocross-2/ |
| S36 | 1차 | https://www.crazygames.com/game/sandtrix |
| S37 | 1차 실측 | https://sdk.crazygames.com/crazygames-sdk-v3.js (HEAD) |
| S38 | 1차 실측 | https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/mines.html (HEAD) |
| S39 | 1차 실측 | https://www.puzzlescript.net/js/scripts_play_compiled.js (HEAD) |
| S40 | 1차 내부 | `docs/80_gameplay/02_generator-and-difficulty.md` 9.2 |
| S41 | 검색 요약 | https://poki.com/en/g/stickman-hook (검색 요약만) |
| S42 | 검색 요약 | https://mintlify.wiki/lichess-org/lila/api/puzzles/daily (검색 요약만) |
| S43 | 검색 요약 | https://www.wikipedia.com/wiki/Wordle (검색 요약만) |
| S44 | 검색 요약 | https://github.com/Cuvara/web-game-template/issues/12 (검색 요약만, 본문 인용 0 = 3장 GD 행 대체) |

| 등급 (검수 2회차 재분류) | 수 | 출처 ID |
|---|---:|---|
| 1차 열람 | 25 | S01~S17·S19·S26~S28·S30·S33·S35·S36 |
| 1차 실측 (HEAD·응답 헤더) | 7 | S23~S25·S29·S37~S39 |
| 1차 내부 | 1 | S40 |
| 2차 (언론·블로그·위키) | 6 | S20~S22·S31·S32·S34 (S34 = 403, 미열람) |
| 검색 요약 (원문 미열람) | 5 | S18·S41~S44 |
| 합계 | 44 | [계산] |

- 1차 비율 = 33 / 44 = **75.0%** (검색 요약 제외 분모 39 시 84.6%) [계산] / 구 "1차 35 / 2차 9 = 80%" = S18·S41 을 1차로 계수한 과대 → 정정
