# 레퍼런스 구현 분석 (6부서 팀장 3 확정본, 덧칠 순서+ 웹 우선 설계 근거)

> 결론 1: 격자 퍼즐 성공 사례(Wordle·2048·Connections류)는 엔진 없이 DOM으로 그리고, 번들은 58~383KB 규모 → 덧칠+도 엔진 없이 DOM/SVG 렌더링 + Kotlin은 규칙 로직만 담당
> 결론 2: Compose Multiplatform(Wasm) 웹 UI는 실측 15,205KB(압축 해제 기준) → Poki 권고 초기 5MB·설계 제약 10MB 미만과 충돌 → UI는 웹, Kotlin/JS(IR·DCE)는 로직 모듈로 한정
> 결론 3: 일일 판은 "빌드 시점 묶음"(Wordle 원본 방식)만 설계 제약(자체 서버 통신 없음)과 정합, 포털 SDK 3종은 이벤트 5개 + 저장 1개 어댑터로 추상화 가능

- 원자료: `members/reference-implementations.md` (M1) 그대로 채택, 팀장 정정 3건

| # | 정정 | 사유 |
|:---:|---|---|
| 1 | 7장 시사점 → ADR 연결: 1·3·9 → ADR-01 / 2·7 → ADR-02 / 3 → ADR-03 / 4 → ADR-04 / 5·8 → `architecture.md` 6장 / 6 → `architecture.md` 7장 | 시사점 ↔ 결정 번호 연결 (체크리스트 R4) |
| 2 | S9 (GD SDK 위키) 상태 "열람" ↔ `architecture.md` GD-1 "검색 요약" 불일치 → GD 값은 **[미확인] 취급**, 제출 시 대시보드 재확인 | 보수적 표기 통일 |
| 3 | Poki 초기 크기 ≤ 5MB (S1 엔진 안내) ↔ 요구 페이지 수치 미표기 (`architecture.md` 6.1) = 서로 다른 페이지, 충돌 아님 | 두 값 공존 |

- 대상: 팀장 3, M2(재사용·KMP), M3(아키텍처), M4(빌드·배포), 부서장
- 작성: 2026-12-08 / 열람일: 전 URL 2026-12-08 / 기준값: `docs/00_foundation/baseline-values.md` v3 (D1~D13)
- 담당 체크리스트 항목: R1~R4, C2 (`lead-3/_checklist.md` 3장)
- 약어: KMP(Kotlin Multiplatform) / CMP(Compose Multiplatform) / DCE(Dead Code Elimination, 미사용 코드 제거) / CG(CrazyGames) / GD(GameDistribution) / SDK(포털 연동 코드)
- 표기: `[확인]` = 원문 열람 또는 실측 / `[미확인]` = 검색 요약만·원문 접근 실패·추정 / `S번호` = 부록 A 출처

## 목차

1. 적용 기준값과 범위
2. 사례 목록 (15개)
3. 사례 비교표 A: 엔진·렌더링·번들·로딩
4. 사례 비교표 B: 저장·일일 콘텐츠·포털 SDK
5. 사례 비교표 C: 배포·수익화
6. 포털 요구값 비교
7. 설계 시사점 (9개)
8. 측정 불가 지점과 사유
9. 미확인 집계
10. 부록 A: 원자료 URL / 부록 B: 실측 기록

## 1. 적용 기준값과 범위

| 기준값 키 (`baseline-values.md`) | 값 | 이 문서 반영 |
|---|---|---|
| 사업 모델 (D2) | 웹 포털 P1: Poki → 거절 시 CG + GD, 앱·iOS 보류, 자체 AdSense 금지 | 포털 사례 우선, 앱 사례 = 향후 경로 참고만 |
| 게임 (D4) | "덧칠 순서+" 잠정 / "연쇄 번짐" 대조군 | 두 안 공통 적용 가능한 시사점만 |
| 구현 착수 조건 (D6, D12-9) | E0-0 통과 + IP-08 완료 | 문서·실측만, 구현 0 |
| 설계 제약 (6부서, D13-2) | 빌드 총용량 < 10MB, 실시간·대전 네트워크 없음, 자체 서버 통신 없음 | 시사점 2·5 판정 기준 |
| 개인정보 (6장) | 자체 수집 0, 저장 = localStorage | 시사점 4 |
| G2 소유자 시간 / 현금 상한 / Poki 제출일 | 40 h / ≤ 80.15 USD / 2027-03-30 | 유료 도구·유료 호스팅 사례 배제 |

- 전략 판정 반영: 6부서 = "포털 SDK·연속 판·로딩 사양만, GA4·D1 DB 순위표 폐기, 앱·iOS 보류" [확인: `85_strategy/03_strategy-verdict.md` 5.2 6부서 행]
  - 따라서 NYT·LinkedIn의 계정·순위표·서버 진행 동기화 = 참고만, 채택 대상 아님

## 2. 사례 목록 (15개)

| # | 사례 | 분류 | 게임 여부 | 선정 사유 |
|:---:|---|---|:---:|---|
| 1 | Cannon Clash | 포털 (Poki) | 게임 | 로딩 최적화 공개 수치 |
| 2 | Vortelli's Pizza Delivery | 포털 (Poki) | 게임 | 30일 600만 플레이, 다운로드 수치 |
| 3 | BoxRob 1 | 포털 (Poki) | 게임 | 퍼즐 플랫포머, 레벨 JSON 크기 공개 |
| 4 | Flazm Duo 시리즈 | 포털 (Poki, 과거 다포털) | 게임 | 퍼즐, 다포털 API 부담 증언 |
| 5 | Sandtrix | 포털 (CG) | 게임 | CG 대표 퍼즐 (테트리스 변형) |
| 6 | Wordle 원본 (2021-10~2022-02) | 일일 퍼즐 | 게임 | 정적 단일 페이지 일일 퍼즐 원형 |
| 7 | NYT Wordle (2022-02~) | 일일 퍼즐 + 앱 | 게임 | 서버 API 전환 사례 |
| 8 | NYT Connections | 일일 퍼즐 + 앱 | 게임 | 사람 편집 일일 퍼즐 |
| 9 | LinkedIn Queens | 일일 퍼즐 | 게임 | 격자 논리 퍼즐, 사람 출제 |
| 10 | 2048 | 앱+웹 | 게임 | DOM 격자 퍼즐 원형, 공식 앱 병행 |
| 11 | Puzzmo | 앱+웹 (iOS = 웹뷰) | 게임 | 웹 우선 + 웹뷰 래퍼 |
| 12 | Hill Climb Racing Lite | 앱 → 포털 웹 (Poki) | 게임 | 모바일 히트작의 웹 이식 |
| 13 | KotlinConf app (웹) | CMP · Kotlin/Wasm | **게임 아님** | JetBrains 공식 CMP 웹 배포물 |
| 14 | HitKlack | KorGE · Kotlin/JS | 게임 | Kotlin 엔진 웹 빌드 게임 |
| 15 | Tetris (PersesGames) | Kotlin 라이브러리 kudens | 게임 | Kotlin 브라우저 퍼즐 |

- 구성 충족: 포털 5 (Poki 4·CG 1, 12번 포함 시 6) / 일일 퍼즐 4 / 앱+웹 3 (7·8번 포함 시 5) / Kotlin 웹 3 (게임 아님 1)
- GD 개별 게임 사례: 원문 확보 실패 → GD는 SDK 문서(S9·S10)로만 비교 [미확인]

## 3. 사례 비교표 A: 엔진·렌더링·번들·로딩

| # | 엔진·프레임워크 | 렌더링 | 번들 크기(KB) | 로딩 시간 |
|:---:|---|---|---|---|
| 1 | PlayCanvas [확인 S2] | WebGL [확인 S2] | 2,400 (요청 76) [확인 S2] | - (원문 미공개) |
| 2 | PlayCanvas [확인 S3] | WebGL [미확인: 엔진 기본값 추정] | 2,140 초기 (요청 58) [확인 S3] | - (원문 미공개) |
| 3 | Defold + Box2D 확장 [확인 S4] | WebGL [미확인: 원문 HTML5만 표기] | 5,800 / gzip 3,800, 엔진 ≈ 900 gzip, 레벨 JSON 46.65 [확인 S4] | - (원문 미공개) |
| 4 | Defold + 자체 Box2D 프레임워크 [확인 S5] | - (원문 미기재) | - (원문 미기재) | - (원문 미기재) |
| 5 | "HTML5" 표기, 엔진명 없음 [미확인 S6] | - (원문 미기재) | - (측정 안 함: 포털 페이지 광고 혼입) | - |
| 6 | 순수 JS + Web Components (`<game-app>`) [확인 S16] | DOM [확인 S16] | 173 / Brotli 58, 그중 사전 83 [확인 S15] | - (서비스 종료) |
| 7 | React 재작성 [확인 S18] | DOM [미확인] | - (nytimes.com 열람 권한 없음) | - (같은 사유) |
| 8 | - (NYT 공식 기술 문서 없음) | DOM [미확인] | - (같은 사유) | - (같은 사유) |
| 9 | - (LinkedIn 공식 기술 문서 없음) | - | - (로그인 필요) | - |
| 10 | 순수 JS (원본) [확인 S23] | DOM `div` + CSS 클래스 [확인 S25] | 자체 호스트 383 / 광고 포함 전체 737 (4초 시점) [확인: 실측 B-1] | DOMContentLoaded 1,155 ms [확인: 실측 B-1] |
| 11 | React Native Web → 웹, 게임 = iframe, TS 약 80k LOC [확인(사본) S27] | - (원문 미기재) | - (원문 미기재) | - |
| 12 | Defold [확인 S28·S29] | - (원문 미기재) | - (원문 미기재) | - |
| 13 | CMP + Kotlin/Wasm (`wasmJs`) [확인 S30] | Canvas 계열 [미확인: 측정 시 DOM `canvas` 0개, 셰도 DOM 내부 추정] | 압축 해제 15,205 (wasm 7,241 + 6,034, JS 1,630, 요청 20) [확인: 실측 B-2] | - (캐시 적중, 측정 무효) |
| 14 | KorGE 2.1.1.1, Kotlin 1.5, JS 빌드 [확인 S34] | - (원문 미기재) | - (원문 미기재) | - |
| 15 | kudens (Kotlin 브라우저 게임 라이브러리) [확인 S36] | - (원문 미기재) | - (원문 미기재) | - |

- 엔진별 빈 프로젝트 크기 (Poki 개발자 안내, 압축·비압축 혼재) [확인 S1]

| 엔진 | 빈 프로젝트(KB) | 기준 |
|---|---:|---|
| PixiJS | 130 | 압축 빌드 |
| BabylonJS | 132 | 압축, 필요 import만 |
| Three.js | 151 (Brotli 122) | 압축 |
| Phaser | 290 | 빈 프로젝트 |
| PlayCanvas | 300 | 빈 프로젝트 |
| Defold | 1,030 | 빈 프로젝트 |
| Godot | 10,000 | 압축 |
| Unity | ≈ 11,000 | 최적화 전 |

- Kotlin 쪽 크기 근거
  - Kotlin/JS: 표준 라이브러리 전체 ≈ 1.3MB JS, DCE 적용 시 "Hello, world" = 수 KB, DCE = 프로덕션 빌드에서만 [확인 S33]
  - Kotlin/Wasm·CMP 웹: 커뮤니티 보고 composeApp.js 580KiB + wasm 4.89MiB·7.91MiB [미확인: 검색 요약, 원문 403·429 S39]
  - Kotlin/Wasm 속도: "최대 2배 빠름"(초기 실험) [확인 S38], 수치 벤치마크 미게시 [확인 S40]

## 4. 사례 비교표 B: 저장·일일 콘텐츠·포털 SDK

| # | 저장·오프라인 | 일일 콘텐츠 전달 | 포털 SDK 연동 |
|:---:|---|---|---|
| 1 | - (원문 미기재) | 해당 없음 (웨이브 진행) | Poki Web Fit 시험 사용, 자체 Solar Tools SDK [확인 S2] |
| 2 | - (원문 미기재) | 해당 없음 | Poki 대시보드 지표 사용, SDK 명칭 미기재 [확인 S3] |
| 3 | - (원문 미기재) | 레벨 JSON 빌드 포함 (46.65KB가 빌드 크기에 산입) [확인 S4] | - (원문 미기재) |
| 4 | - (원문 미기재) | 해당 없음 (레벨 고정) | 과거 다포털 = "포털마다 다른 API 통합"이 주 문제, Poki 단일 = 요구사항 사전 고정 [확인 S5] |
| 5 | - | - | CG 게시 [미확인 S6] |
| 6 | localStorage (`statistics`·`darkTheme`·`colorBlindTheme`) [확인 S17], 클라이언트 JS만으로 동작 → 오프라인 사본 가능 [확인 S18] | **빌드 시점 묶음**: 과거·미래 전 정답 배열이 `main.js`에 포함 [확인 S14], 정답 2,315·허용어 10,657 [미확인: 검색 요약] | 해당 없음 |
| 7 | 이전 시 URL `?data=` 로 통계 전달 → `nyt-wordle-statistics` 저장 [확인 S17], 이전 직후 연속 기록 초기화 보고 [미확인: Wikiwand 요약], NYT 계정 동기화 [확인 S18] | **서버 API**: `svc/wordle/v2/YYYY-MM-DD.json` (비공식) [확인 S19], 편집자가 무작위 후보 검수 [확인 S18] | 해당 없음 |
| 8 | - (NYT 계정) | **서버 API**: `svc/connections/v2/YYYY-MM-DD.json` (비공식) [확인 S19], 편집자 1인 출제 [확인 S20] | 해당 없음 |
| 9 | - (LinkedIn 계정) | 하루 1회 플레이 [확인 S21], 전 판 사람 출제 [확인 S22] | 해당 없음 (회사별 순위표) [확인 S21] |
| 10 | localStorage `bestScore`·`gameState`, 미지원 시 메모리 `fakeStorage` 대체 [확인 S24] | 해당 없음 (무작위) | 해당 없음 |
| 11 | Relay 캐시를 페이지마다 재생성, 오프라인 = "충분한 수준 미완" [확인(사본) S27] | 서버 (Prisma `PuzzleDaily` 모델) [확인(사본) S27] | 해당 없음 (Game Center 연동) |
| 12 | - (원문 미기재) | 해당 없음 | Poki Playtesting 사용 [확인 S29] |
| 13 | - (원문 미기재) | 서버 (Ktor 백엔드) [확인 S30] | 해당 없음 |
| 14 | - (원문 미기재) | 해당 없음 | 해당 없음 |
| 15 | - | 해당 없음 | 해당 없음 |

## 5. 사례 비교표 C: 배포·수익화

| # | 배포 방식 | 수익화 | 성과 수치 |
|:---:|---|---|---|
| 1 | Poki 호스팅 (gzip·Brotli = Poki 처리) [확인 S2] | 포털 광고 수익 배분 [미확인: 원문 미기재] | Play 전환 81% (70% 이상 양호, 80% 이상 우수) [확인 S2] |
| 2 | Poki [확인 S3] | 포털 광고 (수치 미공개) [확인 S3] | 30일 600만·누적 800만 플레이, 227개국 [확인 S3] |
| 3 | Poki 소프트 런치 2021-09-22 [확인 S4] | - (원문 미기재) | - |
| 4 | Poki (과거 다포털) [확인 S5] | 레벨 사이 광고 + 보상형(별 추가) [확인 S5] | 웹 게임 누적 10억 플레이 이상 [확인 S5] |
| 5 | CG, 2023-06 출시 [미확인 S6] | - | - |
| 6 | 정적 웹 1페이지 [확인 S18] | 없음 | 2022-01-02 30만 명 → 1주 뒤 200만 명 이상 [확인 S18] |
| 7 | NYT 웹 + NYT 앱 (2022-08-24 추가, 진행 동기화) [확인 S18] | 2022-01-31 인수(7자리 초반 USD), 구독 묶음 [확인 S18] | 2023년 48억 플레이 [확인 S18] |
| 8 | 웹 2023-06-12 → iOS·Android 앱 (2023-08-28 보도) [확인 S20] | NYT 구독 묶음 [미확인] | NYT 게임 중 2위 (수치 없음) [확인 S20] |
| 9 | LinkedIn 내 게임 허브·뉴스 링크 [확인 S21] | 직접 광고 없음, 체류 시간 목적 (기자 해석) [확인 S21] | - |
| 10 | 오픈소스 웹 (MIT) + 공식 Play·App Store 앱 [확인 S23] | 현 운영 사이트 = 디스플레이 광고 다수 [확인: 실측 B-1 스크립트 목록] | GitHub 별 13.5k [확인 S23] |
| 11 | 웹 우선 + iOS 웹뷰 래퍼 (Swift ≈ 3k줄, 양방향 메시지 브리지) [확인(사본) S27] | App Store 구독 (StoreKit·RevenueCat) [확인(사본) S27] | - |
| 12 | 모바일 원작 → Poki용 별도 Defold 빌드 [확인 S29] | - (원문 미기재) | - |
| 13 | GitHub Pages + Android·iOS 스토어 [확인 S30] | 해당 없음 | - |
| 14 | GitHub Pages 웹 + Android APK·데스크톱 [확인 S34] | 해당 없음 | - |
| 15 | itch.io HTML5 [확인 S36] | 해당 없음 | - |

## 6. 포털 요구값 비교

| 항목 | Poki | CG | GD |
|---|---|---|---|
| 초기 다운로드 | ≤ 5MB 권고, 전체 ≤ 8MB [확인 S1] / 수치 없이 "가능한 작게"·점진 로딩 [확인 S13] | ≤ 50MB, 모바일 홈 노출 ≤ 20MB [확인 S7] | - (원문 미기재) |
| 로딩 시간 | 1MB 늘 때마다 플레이어 "몇 %" 이탈 (Poki 인용) [확인 S12] | 게임플레이 도달 ≤ 20초 [확인 S7] | - |
| 필수 이벤트 | `gameLoadingFinished`·`gameplayStart`·`gameplayStop`·`commercialBreak`·`rewardedBreak` [확인 S11] | Full: `gameplayStart/Stop` + Data 모듈(해당 시) 필수, Basic: 광고 금지 [확인 S7] | `SDK_GAME_PAUSE`·`SDK_GAME_START`·`SDK_REWARDED_WATCH_COMPLETE`·`showAd()` [확인 S9] |
| 광고 규칙 | 재진입 직전 `commercialBreak` → 해결 후 `gameplayStart` [확인 S11] | - (이 문서 범위 밖) | 사용자 입력(touchUp·mouseUp) 뒤에만, 광고 중 음소거 [확인 S9] |
| 저장 | localStorage 주기적 서버 동기화, 개발자 연동 불필요 [확인 S12] | Data 모듈: 로그인 = 계정 동기화, 게스트 = localStorage, JSON 1,048,576바이트 상한 [확인 S8] | - (원문 미기재) |
| 방향 | 세로(portrait) 지원 필수 [확인 S12] | 터치 지원 (모바일 지원 시) [확인 S7] | - |
| 심사 | Playtest 10~20개 영상 수분 내 [확인 S12] | 사람 QA [미확인] | 활성화 최대 2주 [확인 S9] |

## 7. 설계 시사점 (9개)

> 영향 결정 영역: **스택** / **생성 위치** / **SDK 추상화** / **저장** / **성능 예산** (M3 아키텍처·ADR 입력, 결정 자체는 M2·M3 담당)

| # | 시사점 | 근거 사례 | 영향 결정 |
|:---:|---|---|---|
| 1 | UI = 웹(DOM/SVG) 직접 구현, CMP 웹 UI 배제 | 6·10 DOM 격자 / 13 CMP 15,205KB | 스택 |
| 2 | 일일 판 = 빌드 시점 JSON 묶음, 서버 API 배제 | 3·6 묶음 / 7·8·11 서버 | 생성 위치 |
| 3 | Kotlin 재사용 = Kotlin/JS(IR) 로직 모듈 1개, DCE·`@JsExport` 경계 | S33 / 13 Wasm 크기 | 스택 |
| 4 | 포털 SDK = 공통 이벤트 5개 + 저장 1개 어댑터 | 4 다포털 부담 / 6장 표 | SDK 추상화 |
| 5 | 성능 예산 = 초기 전송 ≤ 1MB, 총용량 < 10MB | 1·2·3·6·10 / S1·S7 | 성능 예산 |
| 6 | 저장 = 버전 키 localStorage + 메모리 대체 + 이전 함수 | 7 이전 사고 / 10 `fakeStorage` / S8 | 저장 |
| 7 | 정답 노출 허용 범위 명시 (묶음 방식의 대가) | 6 정답 배열 노출 | 생성 위치 |
| 8 | 세로 360px·첫 상호작용까지 최소 화면 | S12 세로 필수 / 1 시작 메뉴 제거 | 성능 예산 |
| 9 | 앱 경로 = 웹뷰 래퍼 후보로만 기록 (D2 보류) | 11 웹뷰 / 7·8 웹 → 앱 | 스택 |

### 7.1 시사점 1: UI = 웹 직접 구현

- 근거
  - 격자 퍼즐 성공작 렌더링 = DOM: Wordle 원본 Web Components [확인 S16], 2048 `div` + CSS [확인 S25]
  - 같은 계열 번들: Wordle 173KB (Brotli 58KB) [확인 S15], 2048 자체 호스트 383KB [확인: 실측 B-1]
  - CMP Wasm 웹 = 압축 해제 15,205KB [확인: 실측 B-2] → Poki 초기 권고 5MB [확인 S1]의 약 3배, 설계 제약 10MB 초과
- 함의: 렌더러는 DOM/SVG(애니메이션 필요 시 Canvas 2D) 직접 구현, 게임 엔진·CMP 불채택
- 단서: B-2는 회의 앱(게임 아님) 1건, 압축 전송 크기는 미측정 → 전송 기준 판정은 [미확인]

### 7.2 시사점 2: 일일 판 = 빌드 시점 묶음

- 근거
  - 설계 제약 "자체 서버 통신 없음" (`baseline-values.md` 6장, D13-2) → 7·8·11번의 서버 API 방식 불가
  - Wordle 원본 = 전 정답을 클라이언트 묶음으로 바이럴 성장 (2022-01-02 30만 → 1주 뒤 200만 이상) [확인 S14·S18]
  - BoxRob 레벨 JSON 46.65KB = 빌드 크기의 약 0.8% (46.65 ÷ 5,800) [계산: S4]
- 함의: 판 생성기 = 빌드 시점 실행, 산출 = 연간 판 묶음 JSON, 날짜 → 판 번호 = 클라이언트 계산
- 단서: NYT는 인수 후 서버 API로 전환 [확인 S19] → 정답 보호·편집 유연성이 필요해지면 재검토 (G3 이후)

### 7.3 시사점 3: Kotlin 재사용 = Kotlin/JS 로직 모듈

- 근거
  - Kotlin/JS 표준 라이브러리 전체 ≈ 1.3MB, DCE 시 수 KB, DCE = 프로덕션 빌드에서만 [확인 S33]
  - Kotlin/Wasm 최소 브라우저 = Chrome 119·Firefox 120·Safari 18.2 [확인 S32] → 구형 Android WebView·iOS 18.1 이하 배제 위험
  - Kotlin 웹 게임 사례 = 소규모 오픈소스만 (14·15번), 포털 출시 Kotlin 게임 미발견 [미확인: 검색 1회 기준]
- 함의: KMP 공유 범위 = 규칙 엔진·판 검증만, 출력 = Kotlin/JS ES2015+ 단일 모듈, `@JsExport` 경계 최소화
- 단서: 실제 DCE 후 크기 = Gradle 실행 필요 → 측정 불가 (8장), M2 K4·K5에서 [미확인] 유지

### 7.4 시사점 4: 포털 SDK 추상화 = 이벤트 5 + 저장 1

| 공통 인터페이스 | Poki | CG | GD |
|---|---|---|---|
| `loadingFinished()` | `gameLoadingFinished` | 로딩 이벤트 (선택) | - |
| `gameplayStart()` | `gameplayStart` | `gameplayStart` | `SDK_GAME_START` 수신 시 재개 |
| `gameplayStop()` | `gameplayStop` | `gameplayStop` | `SDK_GAME_PAUSE` 수신 시 정지·음소거 |
| `breakBetweenLevels()` | `commercialBreak` | 광고 요청 (Full만) | `showAd()` (사용자 입력 뒤) |
| `rewarded()` | `rewardedBreak` | 보상 광고 | 보상형 + `SDK_REWARDED_WATCH_COMPLETE` |
| `storage` | localStorage (자동 동기화) | Data 모듈 (Full 필수, 1MB) | localStorage |

- 근거: S11·S7·S8·S9 [확인], Flazm "포털마다 다른 API 통합"이 과거 주 문제 [확인 S5]
- 함의: 게임 코드는 공통 인터페이스만 호출, 포털별 어댑터 3개 + 무광고 로컬 어댑터 1개
- 단서: CG 광고 API 이름은 이 문서에서 미열람 [미확인] → M3 확인 필요

### 7.5 시사점 5: 성능 예산

| 예산 항목 | 제안값 | 근거 |
|---|---:|---|
| 초기 전송량 | ≤ 1,000KB | 격자 퍼즐 58~383KB [S15·B-1], Poki 권고 5MB의 20% [S1] |
| 빌드 총용량 | < 10,000KB | 설계 제약 (D13-2) [확인: baseline 6장] |
| 요청 수 | ≤ 60 | 2.14MB 사례 58개 [S3], 2.4MB 사례 76개 [S2] |
| 게임플레이 도달 | ≤ 20초 (CG 상한), 목표는 5부서 사양 | CG 요구 [S7] |

- 제안값 1,000KB·요청 60 = 위 사례에서 도출한 [추정] → M3 A5에서 모듈별 할당
- 측정 방법 예: 내장 브라우저 `performance.getEntriesByType('resource')` 전송량 합 (부록 B 방식)

### 7.6 시사점 6: 저장

- 근거
  - Wordle 이전 시 키 변경(`statistics` → `nyt-wordle-statistics`) + 연속 기록 초기화 보고 [확인 S17, 초기화는 미확인]
  - 2048 = localStorage 지원 검사 후 메모리 `fakeStorage` 대체 [확인 S24]
  - Poki = localStorage 자동 서버 동기화 [확인 S12], CG = JSON 1,048,576바이트 상한 [확인 S8]
- 함의: 키 1개 + `schemaVersion` + 이전 함수, 저장 실패 시 메모리 대체, 전체 저장 ≤ 1MB (CG 상한 기준)
- 정합: 개인정보 자체 수집 0 (`baseline-values.md` 6장) → 계정·서버 동기화 미구현, 포털 기능에만 위임

### 7.7 시사점 7: 정답 노출 허용 범위

- 근거: Wordle 원본 = 미래 정답이 `main.js`에 평문 노출 [확인 S14]
- 함의: 묶음 방식은 판 데이터 노출이 불가피 → "노출 허용" 결정과 난독화 수준(예: 날짜 키 해시) 명시 필요
- 영향: 생성 위치 결정의 되돌림 조건 (노출로 지표 오염 확인 시)

### 7.8 시사점 8: 세로 화면·첫 상호작용

- 근거: Poki 제출 게임 세로 지원 필수 [확인 S12], Cannon Clash = 시작 메뉴 없음·인트로 애니메이션 제거로 전환 81% [확인 S2]
- 함의: 첫 화면 = 바로 판, `gameLoadingFinished` → `gameplayStart` 사이 화면 0~1개

### 7.9 시사점 9: 앱 경로 (보류 상태 기록)

- 근거: Puzzmo iOS = 웹뷰 래퍼 + Swift ≈ 3k줄 [확인(사본) S27], NYT = 웹 먼저 → 앱 편입 (Wordle 2022-08-24, Connections 2023-08) [확인 S18·S20]
- 함의: 웹 코드 단일 유지 시 향후 래퍼 경로 열림, 현재는 D2 "앱·iOS 보류" → 설계 반영 0, iOS 래퍼 거절 위험 = 3팀 검토 대상

## 8. 측정 불가 지점과 사유

| 항목 | 사유 | 대체 근거 |
|---|---|---|
| Kotlin/JS DCE 후 실제 KB | Gradle 실행 = 설치·의존성 다운로드 필요 (CLAUDE.md 4장) | 공식 문서 S33 |
| CMP Wasm 압축 전송 크기 | 실측 시 캐시 적중 (전송량 0 표시) | 압축 해제 크기 B-2 |
| 구형 Android WebView 실기 | 기기·설치 필요 | 최소 브라우저 표 S32 |
| NYT Wordle·Connections 번들 | 내장 브라우저 사이트 열람 권한 없음 (사용자 지정 사이트 아님) | 비공식 API 문서 S19 |
| LinkedIn Queens 번들 | 로그인 필요 (계정 사용 금지) | 보도 S21·S22 |
| Poki·CG 개별 게임 번들 | 포털 페이지에 광고·플랫폼 코드 혼입, 공용 브라우저 탭 경합 | 개발사 공개 수치 S2·S3·S4 |
| 로딩 시간 전반 | 기기·네트워크 의존, 1회 측정 = 대표성 없음 | 포털 요구값 6장 |

## 9. 미확인 집계

- [미확인] 표기 셀·항목: **19건** (2장 1, 3장 7, 4장 3, 5장 3, 6장 1, 7장 4) [확인: grep 집계, 범례·이 줄 제외]
- 주요 미확인
  1. Kotlin/Wasm·CMP 커뮤니티 번들 수치 (원문 403·429)
  2. Sandtrix 엔진·출시일 (검색 요약만)
  3. NYT·LinkedIn 렌더링·번들 (열람 권한·로그인)
  4. 포털 출시 Kotlin 게임 존재 여부 (검색 1회)
  5. CG 광고 API 이름
- [확인(사본)] = Puzzmo 스테이징 사본 열람, 원본 `blog.puzzmo.com` 접근 실패 → 원본 대조 시 [확인] 승격

## 10. 부록

### 부록 A: 원자료 URL (전부 열람일 2026-12-08)

| ID | URL | 상태 |
|---|---|---|
| S1 | https://developers.poki.com/guide/web-game-engines | 열람 |
| S2 | https://poki.com/blog/how-we-made-cannon-clash-load-fast-and-boosted-conversion | 열람 |
| S3 | https://poki.com/blog/6-million-plays-in-30-days-vortellis-pizza-delivery | 열람 |
| S4 | https://defold.com/2022/08/04/The-making-of-Boxrob/ | 열람 |
| S5 | https://www.defold.com/2021/06/01/Developer-Case-Study-Flazm-and-Poki/ | 열람 |
| S6 | https://www.crazygames.com/game/sandtrix | 검색 요약만 |
| S7 | https://docs.crazygames.com/requirements/technical/ | 열람 |
| S8 | https://docs.crazygames.com/sdk/data/ | 열람 |
| S9 | https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation | 열람 |
| S10 | https://defold.com/2021/03/14/Releasing-html5-games-on-Game-Distribution/ | 열람 |
| S11 | https://developers.poki.com/guide/sdk-overview | 열람 |
| S12 | https://poki.com/blog/building-web-browser-games-2026 | 열람 |
| S13 | https://developers.poki.com/guide/easy-access | 열람 |
| S14 | https://makezine.com/2022/02/16/how-every-developer-knew-all-the-wordle-answers-from-day-one/ | 열람 |
| S15 | https://iamkate.com/code/wordle-dictionary/ | 열람 |
| S16 | https://dev.to/dannyengelman/more-wordle-mordle-extending-josh-his-web-components-4li | 열람 |
| S17 | https://dev.to/timothee/how-wordle-kept-your-streak-alive-when-it-migrated-to-the-nyts-website-170b | 열람 |
| S18 | https://en.wikipedia.org/wiki/Wordle | 열람 (본문 100,000자까지) |
| S19 | https://gist.github.com/telecter/02c753e074e4472e09455bb4b22ef2cb | 열람 |
| S20 | https://en.wikipedia.org/wiki/Connections_(2023_video_game) | 열람 |
| S21 | https://techcrunch.com/2024/05/01/linkedin-launches-gaming-three-logic-puzzles-aiming-to-extend-time-spent-on-its-networking-platform | 열람 |
| S22 | https://beebom.com/puzzle/how-linkedin-decides-game-is-ready-for-release-thomas-snyder/ | 열람 |
| S23 | https://github.com/gabrielecirulli/2048 | 열람 |
| S24 | https://raw.githubusercontent.com/gabrielecirulli/2048/master/js/local_storage_manager.js | 열람 |
| S25 | https://raw.githubusercontent.com/gabrielecirulli/2048/master/js/html_actuator.js | 열람 |
| S26 | https://play2048.co/ | 실측 B-1 |
| S27 | https://blog-puzzmo-com-staging.vercel.app/posts/2025/06/01/ios-app-architecture | 사본 열람 (원본 접근 실패) |
| S28 | https://fingersoft.com/news/2026/03/13/how-hill-climb-racing-hit-the-web/ | 열람 |
| S29 | https://defold.com/2026/03/12/Interview-Fingersoft/ | 열람 |
| S30 | https://github.com/JetBrains/kotlinconf-app | 열람 |
| S31 | https://jetbrains.github.io/kotlinconf-app/ | 실측 B-2 |
| S32 | https://kotlinlang.org/docs/wasm-faq.html | 열람 |
| S33 | https://kotlinlang.org/docs/js-ir-compiler.html | 열람 |
| S34 | https://github.com/TobseF/HitKlack | 열람 |
| S35 | https://raw.githubusercontent.com/korlibs/korge/main/README.md | 열람 (JS·WASM 타깃 표기) |
| S36 | https://persesgames.itch.io/tetris | 열람 |
| S37 | https://blog.jetbrains.com/kotlin/2025/09/compose-multiplatform-1-9-0-compose-for-web-beta/ | 403 실패, 미사용 |
| S38 | https://developers.googleblog.com/en/bringing-kotlin-to-the-web | 열람 |
| S39 | https://slack-chats.kotlinlang.org/t/16406831/question-wasmjs-compose-what-is-the-typical-size-of-wasm-fil | 403·429 실패, 검색 요약만 |
| S40 | https://kotlinlang.org/docs/wasm-overview.html | 열람 |

### 부록 B: 실측 기록

- 도구: 내장 브라우저, 뷰포트 1280×900, `performance.getEntriesByType('navigation'·'resource')`
- 보안: 페이지 열람만, 파일 다운로드·설치·로그인 0건

| ID | 대상 | 일시 | 결과 | 한계 |
|---|---|---|---|---|
| B-1 | https://play2048.co/ | 2026-12-08, 열람 후 4초 | 요청 171, 전송 합계 737KB, 자체 호스트 383KB, 문서 3KB, script 547KB, DOMContentLoaded 1,155 ms, `canvas` 1개 | 광고 스크립트 포함, 1회, `load` 미완료 시점 |
| B-2 | https://jetbrains.github.io/kotlinconf-app/ | 2026-12-08, 열람 후 7초 | 요청 20, 압축 해제 합계 15,205KB (wasm 7,241·6,034KB, `originWasmKotlinconf-app.js` 1,630KB, 글꼴 ttf 3개 각 86~87KB) | 직전 1회 열람으로 캐시 적중 → 전송량·시간 무효 |
