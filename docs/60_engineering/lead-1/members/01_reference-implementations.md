# 웹/앱 퍼즐·아케이드 레퍼런스 구현 분석 (덧칠 순서+ 설계 근거)

> 목적: 성공작 15개의 구현 방식 → '덧칠 순서+' 설계(vanilla TypeScript + Canvas 2D, 런타임 의존성 0, 최소 번들) 근거
> 대상: 6부서 팀장 1, m2 아키텍처, m3 ADR, m4 스파이크 / 채점 항목 R1~R4, C1~C4
> 작성: 2026-12-08 / m1-reference-analyst / 기준 원본: `docs/00_foundation/baseline-values.md`

## 목차

1. 결론
2. 사례 비교표 (15개)
3. 포털 3사 SDK 요구 사항
4. 설계 시사점 (8개)
5. 기준값 정합·조사 방법·보안 기록
6. 미확인 목록
7. 부록 A. 출처 목록

## 1. 결론

1) 퍼즐 성공작 다수 = 엔진 없이 DOM/Canvas 직접 구현 (2048 JS 23,481 B, PuzzleScript Canvas 2D) → vanilla TS + Canvas 2D 근거 성립 [확인: S15·S19]
2) 일일 콘텐츠 = NYT·Lichess는 서버 전달, 원본 Wordle은 내장 → Poki는 외부 요청 기본 차단이므로 **빌드 시 생성 + 번들 내장** 채택 [확인: S04·S23·S29]
3) 포털 3사 공통 = 판 사이 광고 호출·간격은 SDK가 조절·localStorage 실패 대비 필수 → SDK 단일 인터페이스 + 저장 래퍼로 흡수 [확인: S01·S02·S09·S10·S13]

## 2. 사례 비교표 (15개)

### 2.1 사례 구성

| 구분 | 사례 수 | 사례 번호 |
|---|---:|---|
| 포털 게임 (Poki·CrazyGames) | 5 | G11~G15 |
| 일일 퍼즐 (일일 콘텐츠 보유) | 6 | G1~G5, G14 |
| 오픈소스 웹 퍼즐 | 4 | G7, G8, G9, G10 |
| 앱 중심 퍼즐 | 3 | G5, G6, (G2 앱 병행) |
| 합계 (중복 제외) | 15 | G1~G15 |

- 표기: 셀마다 `[확인]`/`[미확인]` + 출처 번호(S##, 7장 URL)
- `[확인·2차]` = 2차 자료(언론·개인 블로그)로만 확인
- `실측` = 2026-12-08 HTTP 헤더(HEAD) 응답값, 본문 내려받기 없음
- 일일 콘텐츠 없는 게임 = `없음`

### 2.2 엔진 · 렌더링 · 번들 · 로딩

| # | 게임 | 엔진/프레임워크 | 렌더링 | 번들 크기(KB) | 로딩 시간 |
|:---:|---|---|---|---|---|
| G1 | Wordle 원본 (2021) | 프레임워크 없음, `main.js` 1개 [확인·2차 S20] | DOM (Web Components) [미확인 S22] | - [미확인] | - [미확인] |
| G2 | NYT Wordle (2022~) | React 재작성 [미확인 S43] | DOM [미확인] | HTML 55.6 (gzip 56,964 B) [확인 실측 S25] | - [미확인] |
| G3 | NYT Connections | - [미확인] | - [미확인] | 판 JSON 0.37 (gzip 378 B) [확인 실측 S24] | - [미확인] |
| G4 | Lichess 일일 퍼즐 | TypeScript + snabbdom [확인 S27] | DOM + SVG (chessground) [확인 S28] | 보드 부품 10 gzip / 31 원본 [확인 S28] | - [미확인] |
| G5 | Flow Free | 네이티브 앱, 엔진 - [미확인] | - [미확인] | 앱 81.2 MB [확인 S30] | - [미확인] |
| G6 | Threes! | Unity (앱) [확인·2차 S31] | 웹판 기술 - [미확인 S32] | - [미확인] | - [미확인] |
| G7 | 2048 | 프레임워크 없음, JS 10개 [확인 S15] | DOM/CSS, canvas 없음 [확인 S15] | JS 22.9 (23,481 B, 비압축) [확인 S15] | - [미확인] |
| G8 | Hextris | jQuery 외 vendor 7개 [확인 S16] | Canvas (`#canvas`) [확인 S16] | 자체 56.9 + vendor 132.6 (58,260 B + 135,735 B) [확인 S16] | - [미확인] |
| G9 | Simon Tatham 퍼즐 모음 | C → JS + WebAssembly [확인 S17] | - [미확인] | Mines 754 (html 12,497 + js 111,143 + wasm 648,367 B) [확인 실측 S38] | - [미확인] |
| G10 | PuzzleScript (엔진+게임) | 자체 JS 엔진 [확인 S19] | Canvas 2D (`getContext('2d')`) [확인 S19] | 실행기 JS 254 (260,281 B) [확인 실측 S39] | - [미확인] |
| G11 | Cut the Rope (HTML5) | Obj-C → JS 이식 [미확인 S34] | Canvas (OpenGL ES에서 전환) [미확인 S34] | - [미확인] | - [미확인] |
| G12 | Stickman Hook (Poki) | HTML5 재작성, 엔진 - [확인 S05 / 엔진 미확인] | - [미확인] | 40 MB → 6 MB [확인 S05] | 중앙값 29.5 s → 3.7 s [확인 S05] |
| G13 | Cannon Clash (Poki) | PlayCanvas [확인 S06] | WebGL [확인 S06] | 약 2.4 MB, 요청 76개 [확인 S06] | - (CtP 81%) [확인 S06] |
| G14 | Mad Skills Motocross 2 (Poki) | Defold (Unity판 → 재작성) [확인 S35] | - (Defold = WebGL [미확인]) | - [미확인] | - [미확인] |
| G15 | Sandtrix (CrazyGames) | "HTML5" 표기 [확인 S36] | - [미확인] | - [미확인] | - [미확인] |

- CtP(Conversion to Play): 게임 페이지 연 사용자 중 실제 플레이 시작 비율 [확인 S06]
- G9 크기 = 전송 압축 미요청 응답 길이 (gzip 시 더 작음 [미확인])
- G12 CtP: 50% → 72%, 플레이 수 22% ↑ [확인 S05]

### 2.3 저장 · 일일 콘텐츠 · 포털 SDK

| # | 게임 | 저장·오프라인 | 일일 콘텐츠 전달 | 포털 SDK 연동 |
|:---:|---|---|---|---|
| G1 | Wordle 원본 | localStorage `statistics`·`darkTheme`·`colorBlindTheme` [확인·2차 S21] | **내장**: 정답 배열을 날짜 순으로 JS에 포함 [확인·2차 S20] | 없음 (자체 사이트) [확인·2차 S20] |
| G2 | NYT Wordle | localStorage `nyt-wordle-statistics`, 이전 시 URL `data=` 전달 [확인·2차 S21] | **서버**: `/svc/wordle/v2/YYYY-MM-DD.json` 200, 미래 2027-02-01 = 404 [확인 실측 S23] | 없음 (자체, 앱 광고 포함 [확인 S26]) |
| G3 | NYT Connections | - [미확인] | **서버**: `/svc/connections/v2/YYYY-MM-DD.json` 200, `no-store` [확인 실측 S24] | 없음 (자체) |
| G4 | Lichess 일일 퍼즐 | 서버 계정 (MongoDB) [확인 S27] / 퍼즐 로컬 저장 - [미확인] | **서버**: `/api/puzzle/daily` 200 JSON [확인 실측 S29], UTC 자정 교체 [미확인 S42] | 없음 (비영리 자체) |
| G5 | Flow Free | 오프라인 언급 없음 [확인 S30] | 일일 퍼즐 제공 [확인 S30] / 전달 방식 - [미확인] | 없음 (앱 광고·인앱 결제) [확인 S30] |
| G6 | Threes! | - [미확인] | 없음 | 없음 (웹판 광고 없음) [확인·2차 S32] |
| G7 | 2048 | localStorage `bestScore`·`gameState`, 실패 시 메모리 `fakeStorage` [확인 S15] | 없음 | 없음 |
| G8 | Hextris | localStorage `saveState`·`highscores` [확인 S16], `manifest.webmanifest` 보유 [확인 S16] | 없음 | 없음 (AdSense·Google Analytics 직접 삽입) [확인 S16] |
| G9 | Simon Tatham 퍼즐 모음 | 웹판 저장 기능 없음 [확인 S17] | **시드**: "game ID"·"random seed" 입력 → 같은 판 재현 [확인 S17] | 없음 |
| G10 | PuzzleScript | 키 `document.URL`·`+'_checkpoint'`, 일부 try/catch [확인 S19] | 없음 | 없음 |
| G11 | Cut the Rope (HTML5) | - [미확인] | 없음 | CrazyGames 게재 (Famobi, 2024-05) [확인 S33] / SDK 세부 - [미확인] |
| G12 | Stickman Hook | - [미확인] | 없음 | Poki 게재 [확인 S05] / SDK 세부 - [미확인] |
| G13 | Cannon Clash | - [미확인] | 없음 | Poki 게재, Poki Web Fit 시험 [확인 S06] |
| G14 | Mad Skills Motocross 2 | 일일 챌린지 시즌 데이터 = 로컬 저장 캐시, 순위표 = 로컬 최고 초과 시만 업로드 [확인 S35] | **서버 + 로컬 캐시** [확인 S35] (서버 형태 - [미확인]) | Poki 게재 [확인 S35] |
| G15 | Sandtrix | - [미확인] | 없음 | CrazyGames 게재 (2023-06) [확인 S36] / SDK 세부 - [미확인] |

### 2.4 속성 채움 현황

| 속성 | [확인] 값 (15개 중) | 부분·[미확인]·`-` |
|---|---:|---:|
| 엔진/프레임워크 | 10 | 5 (G2·G3·G5·G11·G12) |
| 렌더링 | 5 | 10 |
| 번들 크기 | 10 | 5 |
| 로딩 시간 | 1 (G12) | 14 (G13 = CtP만) |
| 저장·오프라인 | 9 | 6 |
| 일일 콘텐츠 | 14 (없음 9 포함) | 1 (G5 전달 방식) |
| 포털 SDK | 15 (없음 10 포함) | SDK 세부 3 (G11·G12·G15) |

- 로딩 시간 공개 사례 = 포털 블로그 2건뿐 → 덧칠+ 로딩은 m4 스파이크 실측으로 대체

## 3. 포털 3사 SDK 요구 사항

### 3.1 요구 사항 표

| 항목 | Poki | CrazyGames | GameDistribution |
|---|---|---|---|
| 파일 크기 상한 | 공식 수치 없음, "작게·점진 로딩" [확인 S02] / 가이드: 초기 5 MB·총 8 MB [확인 S03] | 총 250 MB, 파일 1,500개 [확인 S08] | 공개 수치 없음 [미확인 S13·S14] |
| 초기 로드 | 10초 초과 시 이탈 가능 [확인 S02] | 초기 다운로드 50 MB, 모바일 홈 20 MB, 시작까지 20초 [확인 S08] | - [미확인] |
| 화면 | 16:9, 640×360·836×470·1031×580 비례 [확인 S02] | 데스크톱 가로 플레이 가능 [확인 S08] | iframe 크기 변화에 전 UI 대응 [확인 S14] |
| 필수 이벤트 | `init` → `gameLoadingFinished` → `gameplayStart`/`gameplayStop` [확인 S01] | `Gameplay start` (기본) / start·stop (전체) [확인 S08] | `SDK_GAME_PAUSE`·`SDK_GAME_START` 처리 [확인 S13] |
| 광고 호출 지점 | `commercialBreak()` = 매 `gameplayStart()` 전 자연 휴지점, `rewardedBreak()` = 사용자 선택 [확인 S01] | `requestAd('midgame' / 'rewarded')`, 판 사이·사망 후 [확인 S10] | `showAd()` = 버튼 입력 시, 시작 전(pre-roll)·클리어/게임오버 후(mid-roll) [확인 S13] |
| 광고 간격 | Poki 시스템이 결정, 자체 광고 타이머 금지 [확인 S01·S02] | 미드게임 3분에 1회 상한 (SDK 강제) [확인 S10·S11] | SDK 내부 타이머가 조절, 호출 횟수 제한 없음 [확인 S13·S14] |
| 저장 제약 | 시크릿 모드 localStorage 제한 → try/catch + 플레이 유지 [확인 S02] | 진행 저장 시 Data 모듈 필수, 1 MB(1,048,576 B) 상한, 1초 디바운스(최대 30초) [확인 S08·S09] | - [미확인] |
| 외부 요청 | 기본 전면 차단, 승인 시 CSP 허용, Google 제품 승인 불가 [확인 S04] | - [미확인] | 외부 호스팅 금지(실시간 멀티 제외) [미확인 S44] |
| 광고 차단기 | 차단기 상태에서 플레이 유지, 보상 미지급 [확인 S02] | 차단기 상태에서 동작 유지, 핵심 진행을 광고에 걸지 말 것 [확인 S10] | 광고 실패·취소 시 진행 가능 확인 [확인 S14] |
| SDK 스크립트 | `game-cdn.poki.com/scripts/v2/poki-sdk.js` [확인 S01] / 크기 - [미확인] | `sdk.crazygames.com/crazygames-sdk-v3.js` br 25,876 B [확인 실측 S37] | `html5.api.gamedistribution.com/main.min.js` 1회 로드 [확인 S13] / 크기 - [미확인] |

### 3.2 부가 수치

| 항목 | 값 | 출처 |
|---|---|---|
| Poki CtP 기준 | 70% 초과 양호, 80% 초과 우수 | [확인 S06] |
| Poki 용량-이탈 | 1 MB 추가마다 플레이어 "몇 %" 이탈 (정량 없음) | [확인 S07] |
| Poki WebGPU 지원 기기 | 약 68% (2026-06) | [확인 S07] |
| CrazyGames 퍼즐 장르 평균 | 플레이 21분, D1 리텐션 6.2%, 판당 광고 8.9회(보상 약 4.2·미드 4) | [확인 S12] |
| CrazyGames 첫 미드게임 권장 | 3~5분 플레이 후 또는 3~4판 이후 | [확인 S11] |
| CrazyGames 퍼즐 보상형 권장 | 힌트(쿨다운 1분), 무르기, 판 건너뛰기, 일일 퍼즐 잠금 해제 | [확인 S12] |
| 엔진 빈 프로젝트 크기 | Phaser 290 KB, PixiJS 130 KB, Construct 342 KB(zip), Unity 약 11 MB, Godot 10 MB | [확인 S03] |

## 4. 설계 시사점 (8개)

| # | 시사점 | 근거 | 대응 설계 항목 | 채점 연결 |
|:---:|---|---|---|---|
| I1 | 엔진 없이 DOM/Canvas 직접 구현으로 성공 가능, 엔진 최소값(PixiJS 130 KB)도 2048 전체 JS(23 KB)의 5배 이상 | S03·S15·S19 | **스택**: vanilla TS + Canvas 2D, 런타임 의존성 0 | ADR-스택 (D1), A1 |
| I2 | 의존성 누적 = 자체 코드보다 큰 번들 (Hextris vendor 135,735 B > 자체 58,260 B, jQuery 단독 92,593 B) | S16 | **스택·예산**: 런타임 의존성 0 규칙, 개발 의존성만 허용 | A5, ADR-스택 |
| I3 | 서버 전달 일일 판(NYT·Lichess)은 Poki 기본 외부 요청 차단과 충돌, 원본 Wordle·덧칠+ 묶음은 내장 가능 크기 (`daily_2027.json` gzip 17,475 B) | S04·S23·S29·S40 | **생성 위치**: 빌드 시 생성 + 번들 내장, 날짜 → 판 번호 계산은 클라이언트 | A4, A2, ADR-생성기 위치 |
| I4 | 내장 방식 = 미래 정답 노출 (원본 Wordle 사례), NYT는 미래 날짜 404로 차단 | S20·S23 | **생성 위치**: 노출 수용 여부 결정 필요, 대안 = 판 데이터 인코딩·연 단위 분할 로드 [미확인: 효과 미측정] | A4, A2 |
| I5 | 시드·판 ID로 같은 판 재현 = 버그 보고·검증 용이 (Simon Tatham) | S17 | **생성 위치**: 생성기 시드 고정 + 판 ID 화면 표기, 테스트 벡터 = 시드→판 바이트 동일 | A4, S3, T1 |
| I6 | 용량 ↓ = 로딩·CtP ↑ (Stickman Hook 40→6 MB, 29.5→3.7 s, CtP 50→72%), Poki 가이드 초기 5 MB | S03·S05 | **예산**: 초기 로드 상한 = Poki 가이드 5 MB보다 낮게, 목표값은 m4 실측 후 확정 / SDK 스크립트(CG 25,876 B br)를 예산에 포함 | A5, S2 |
| I7 | 3사 API 형태 상이, 공통 = 로딩 완료·플레이 시작/중지·판 사이 광고·보상 광고·광고 중 일시정지/음소거 | S01·S08·S10·S13 | **SDK 추상화**: 단일 인터페이스(`loadingDone`·`playStart`·`playStop`·`breakAd`·`rewardAd`) + 로컬 목(mock) 어댑터, 광고 간격 자체 타이머 금지 | D4, A3 |
| I8 | localStorage 실패 대비 필수 (Poki 시크릿 모드), 2048 메모리 폴백 패턴, CrazyGames 진행 저장 = Data 모듈 1 MB | S02·S09·S15 | **저장**: 저장 래퍼(try/catch + 메모리 폴백 + 키 버전), CrazyGames 어댑터는 Data 모듈 경유, 저장량 1 MB 미만 유지 | A6 |

- 추가 관찰: Hextris식 AdSense·Google Analytics 직접 삽입 = Poki 승인 불가 [확인 S04] → 전략 6장 GA4 폐기와 정합
- 추가 관찰: 상태 기계 '클리어 → 광고 → 다음 판' = Poki `gameplayStop` → `commercialBreak` → `gameplayStart` 순서와 1:1 [확인 S01] → A3 매핑 입력
- 추가 관찰: 앱 중심 성공작 용량 = Flow Free 81.2 MB, NYT Games 150.8 MB [확인 S30·S26] → 앱 경로 보류(D2) 유지, 비교 자료만

## 5. 기준값 정합·조사 방법·보안 기록

### 5.1 기준값 정합 (`baseline-values.md` 키 인용)

| 키 | 값 | 이 문서 반영 |
|---|---|---|
| 사업 모델 (D2) | Poki → 거절 시 CrazyGames + GameDistribution, 자체 AdSense 금지 | 3장 포털 3사 범위, I7 |
| 게임 (D4) | "덧칠 순서+" 잠정 채택 | 분석 대상 설계 |
| 구현 착수 조건 (D6) | E0-0 통과 후 코드 구현, 문서 즉시 | 본 문서 = 문서 작업만 |
| Poki 제출일 | 2027-03-30 | 3장 요구 사항 = 제출 체크리스트 입력 (T3) |
| 현금 상한 (D8) | ≤ 80.15 USD | 유료 도구·유료 SDK 없음 |
| 전략 6장 | 6부서 = 포털 SDK·연속 판·로딩 사양만, GA4·D1 DB 순위표 폐기 | I3(서버 없음), 추가 관찰(GA 불가) |

### 5.2 조사 방법

1) 포털 공식 문서·블로그 → WebFetch 열람
2) 오픈소스 저장소 → GitHub 페이지·raw 파일·contents API(파일 크기 메타데이터) 열람
3) 크기·엔드포인트 → `curl -sI` HEAD 요청 응답 헤더만 확인 (본문 저장 없음)
4) 2차 자료 → 1차 자료 없는 속성에만 사용, `[확인·2차]` 표기

### 5.3 1차 자료 비중

| 구분 | 출처 수 | 비율 |
|---|---:|---:|
| 1차 (공식 문서·소스·실측·스토어·포털 공식 블로그·엔진 공식 블로그) | 35 | 80% |
| 2차 (언론·개인 블로그·미러 문서) | 9 | 20% |
| 합계 | 44 | 100% |

### 5.4 보안 기록

- 설치·클론·다운로드·계정 생성·커넥터 연결: 0건
- HEAD 요청 = 헤더만 수신, 파일 저장 0건
- 웹 페이지 속 지시문: 실행 0건 (자료로만 사용)
- 개인정보 외부 전송: 0건
- InkGrid 폴더 수정: 0건
- 의존성 필요 지점: 포털 SDK 원격 스크립트 3종 = 런타임 외부 로드 → 승인 대상 [미확인: 전략 7장 #4 승인 여부, 3팀 SDK 개인정보 검토 대기]

## 6. 미확인 목록

| # | 항목 | 이유 | 해소 방법 |
|:---:|---|---|---|
| U1 | Poki 초기 다운로드 8 MB 요건 | 구 요건 페이지 → 현행 페이지로 리다이렉트, 현행 문서에 수치 없음 | Poki 제출 시 개발자 화면 확인 |
| U2 | Poki·GD SDK 스크립트 크기 | HEAD 응답에 길이 없음 (청크 전송) | m4 스파이크에서 허용 범위 안 측정 |
| U3 | GameDistribution 크기·저장 제약 | 공개 문서에서 미발견 | GD 개발자 FAQ 열람 (페이지 본문 수신 실패) |
| U4 | 공개 사례 로딩 시간 13건 | 공개 자료 없음 | 덧칠+ 자체 실측(m4)으로 대체 |
| U5 | Wordle 원본 렌더링·React 재작성 | 2차 검색 요약만 | 보관 사본 열람 (필요 시) |
| U6 | Cut the Rope HTML5 이식 세부 | 1차 글 403 응답 | MS 보관 블로그 재열람 |
| U7 | Simon Tatham 빌드 도구(Emscripten) | 커밋 로그 검색 요약만 | 저장소 README 열람 |

## 7. 부록 A. 출처 목록

| ID | 구분 | 출처 | 열람 |
|---|:---:|---|---|
| S01 | 1차 | https://developers.poki.com/guide/sdk-html5 | 2026-12-08 |
| S02 | 1차 | https://developers.poki.com/guide/requirements-quality | 2026-12-08 |
| S03 | 1차 | https://developers.poki.com/guide/web-game-engines | 2026-12-08 |
| S04 | 1차 | https://developers.poki.com/guide/external-resources-policy | 2026-12-08 |
| S05 | 1차 | https://poki.com/blog/what-makes-high-quality-browser-game | 2026-12-08 |
| S06 | 1차 | https://poki.com/blog/how-we-made-cannon-clash-load-fast-and-boosted-conversion | 2026-12-08 |
| S07 | 1차 | https://poki.com/blog/building-web-browser-games-2026 | 2026-12-08 |
| S08 | 1차 | https://docs.crazygames.com/requirements/technical/ | 2026-12-08 |
| S09 | 1차 | https://docs.crazygames.com/sdk/data/ | 2026-12-08 |
| S10 | 1차 | https://docs.crazygames.com/sdk/video-ads | 2026-12-08 |
| S11 | 1차 | https://docs.crazygames.com/resources/midgame-ads-pacing/ | 2026-12-08 |
| S12 | 1차 | https://docs.crazygames.com/resources/monetizing-puzzle/ | 2026-12-08 |
| S13 | 1차 | https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation | 2026-12-08 |
| S14 | 1차 | https://blog.gamedistribution.com/html5-game-development-qa-submission-issues/ | 2026-12-08 |
| S15 | 1차 | https://github.com/gabrielecirulli/2048 (raw `index.html`, `js/local_storage_manager.js`, https://api.github.com/repos/gabrielecirulli/2048/contents/js) | 2026-12-08 |
| S16 | 1차 | https://github.com/Hextris/hextris (raw `index.html`, `js/save-state.js`, contents API `js`·`vendor`, 브랜치 gh-pages) | 2026-12-08 |
| S17 | 1차 | https://www.chiark.greenend.org.uk/~sgtatham/puzzles/ | 2026-12-08 |
| S18 | 1차 | https://lists.tartarus.org/pipermail/tartarus-commits/2021-April/013968.html (검색 요약만, 미열람) | 2026-12-08 |
| S19 | 1차 | https://github.com/increpare/PuzzleScript (raw `src/js/graphics.js`, `src/js/engine.js`) | 2026-12-08 |
| S20 | 2차 | https://makezine.com/2022/02/16/how-every-developer-knew-all-the-wordle-answers-from-day-one/ | 2026-12-08 |
| S21 | 2차 | https://dev.to/timothee/how-wordle-kept-your-streak-alive-when-it-migrated-to-the-nyts-website-170b | 2026-12-08 |
| S22 | 2차 | https://dev.to/dannyengelman/more-wordle-mordle-extending-josh-his-web-components-4li (검색 요약만) | 2026-12-08 |
| S23 | 1차 실측 | https://www.nytimes.com/svc/wordle/v2/2026-12-08.json (200, gzip 118 B) / 2027-02-01.json (404) | 2026-12-08 |
| S24 | 1차 실측 | https://www.nytimes.com/svc/connections/v2/2026-12-08.json (200, gzip 378 B) | 2026-12-08 |
| S25 | 1차 실측 | https://www.nytimes.com/games/wordle/index.html (200, gzip 56,964 B) | 2026-12-08 |
| S26 | 1차 | https://apps.apple.com/us/app/nyt-games-word-games-sudoku/id307569751 | 2026-12-08 |
| S27 | 1차 | https://github.com/lichess-org/lila | 2026-12-08 |
| S28 | 1차 | https://github.com/lichess-org/chessground | 2026-12-08 |
| S29 | 1차 실측 | https://lichess.org/api/puzzle/daily (200, application/json) | 2026-12-08 |
| S30 | 1차 | https://apps.apple.com/us/app/flow-free/id526641427 | 2026-12-08 |
| S31 | 2차 | https://en.wikipedia.org/wiki/Threes | 2026-12-08 |
| S32 | 2차 | https://www.digitaltrends.com/gaming/mobile-puzzler-threes-now-playable-in-browser/ | 2026-12-08 |
| S33 | 1차 | https://www.crazygames.com/game/cut-the-rope | 2026-12-08 |
| S34 | 2차 | https://www.sitepoint.com/bringing-cut-the-rope-to-life-in-an-html5-browser/ (403, 검색 요약만) | 2026-12-08 |
| S35 | 1차 | https://defold.com/2026/06/02/Mad-Skills-Motocross-2/ | 2026-12-08 |
| S36 | 1차 | https://www.crazygames.com/game/sandtrix | 2026-12-08 |
| S37 | 1차 실측 | https://sdk.crazygames.com/crazygames-sdk-v3.js (HEAD, br 25,876 B) | 2026-12-08 |
| S38 | 1차 실측 | https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/mines.html · `mines.js` · `mines.wasm` (HEAD) | 2026-12-08 |
| S39 | 1차 실측 | https://www.puzzlescript.net/js/scripts_play_compiled.js (HEAD) | 2026-12-08 |
| S40 | 1차 내부 | `docs/80_gameplay/02_generator-and-difficulty.md` 9.2 | 2026-12-08 |
| S41 | 1차 | https://poki.com/en/g/stickman-hook (검색 요약만) | 2026-12-08 |
| S42 | 2차 | https://mintlify.wiki/lichess-org/lila/api/puzzles/daily (미러, 검색 요약만) | 2026-12-08 |
| S43 | 2차 | https://www.wikipedia.com/wiki/Wordle (React 재작성 보도, 검색 요약만) | 2026-12-08 |
| S44 | 2차 | https://github.com/Cuvara/web-game-template/issues/12 (GD 지침 인용, 검색 요약만) | 2026-12-08 |
