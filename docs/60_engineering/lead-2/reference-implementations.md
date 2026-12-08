# 덧칠 순서+ 레퍼런스 게임 15종 구현 방식 분석 (6부서 팀장 2 통합본)

> 목적: 성공한 웹 퍼즐·아케이드 15종의 제작 방식 → Phaser/PixiJS 렌더링 + 엔진 무관 순수 JS 로직 설계 입력
> 결론: ① 성공작 공통 = 로직 코어 분리 + 얇은 화면층 ② 엔진 빈 프로젝트 PixiJS 130KB < Phaser 290KB (포털 상한 5MB 대비 여유) ③ 포털 SDK 3종 = 단일 어댑터, 일일 판 = 빌드 내장
> 출처: 팀원 m1 원본 `members/m1_reference-implementations.md` / 통합 2026-12-08 / 열람일 전부 2026-12-08

## 목차

1. 결론
2. 통합 시 변경
3. 범위·표기 규칙
4. 선정 게임 15종
5. 비교표 (게임 × 7축)
6. 포털 SDK API 대응표
7. 포털 기술 요구사항
8. 엔진별 사용 사례
9. 시사점 → 우리 설계 반영
10. 미확인·한계
11. 출처 목록

## 1. 결론

1) 로직·렌더 분리: Simon Tatham C 코어 + 프런트엔드, PixiJS Puzzling Potions `src/match3` 분리 → 순수 JS 규칙 엔진 + 렌더러 어댑터 근거
2) 크기: Poki 권장 초기 5MB·총 8MB, CG 모바일 초기 20MB ↔ 엔진 빈 프로젝트 Phaser 290KB / PixiJS 130KB → 크기만으로 PixiJS 우위
3) 포털 SDK: 3종 호출 방향·이름 상이 (GD = SDK → 게임 이벤트) → 명령 + 광고 + 콜백 단일 어댑터 (`architecture.md` 7장)
4) 일일 콘텐츠: 백엔드 0 → Wordle 원본 방식 빌드 내장, 답 노출 위험 수용

## 2. 통합 시 변경

| # | 원본 (m1) | 통합 결정 | 사유 |
|:---:|---|---|---|
| 1 | 7장 4 초기 다운로드 ≤ 1MB 제안 | **폐기** → ≤ 500KB gzip (m2 4.2) | 더 엄격한 값 단일 사용 |
| 2 | 7장 3 "빌드 내장 또는 날짜 시드 생성 중 B5 실측으로 결정" | 빌드 내장 확정 (`adr/ADR-L2-02`) | m2 실측 토 p95 1,346.8ms |
| 3 | 7장 6 저장 어댑터 CG `data` 구현 | G2 범위 밖 (CG = Poki 거절 분기, G3) | `work-breakdown.md` 제외 범위 |

## 3. 범위·표기 규칙

| 항목 | 규칙 |
|---|---|
| 확인 수준 | `[확인]` = 출처 원문 열람 / `[미확인]` = 출처 없음·미열람·추정 |
| 출처 표기 | `S번호` = 11장 출처 목록의 URL (열람일 2026-12-08) |
| 검색 요약 | S4·S5·S6·S16·S18·S19·S36 = 원문 미열람, 검색 결과 요약만 → `[미확인: 검색 요약]` |
| 수치 | 수치마다 `S번호` + 확인 수준 병기 |
| 금지 범위 반영 | 앱 출시·iOS·자체 AdSense·GA4·D1 DB 순위표 = 설계 반영 제안에서 제외 (`03_strategy-verdict.md` 1장, `baseline-values.md` D2) |
| 조사 방법 | 웹 검색 + 공개 페이지·저장소 열람만. 설치·클론·파일 다운로드 0건 |

- 번들 크기·로딩 시간 실측 = 파일 다운로드 필요 → 보안 규칙상 미수행 → `[미확인]` 처리

## 4. 선정 게임 15종

| # | 게임 | 분류 | 엔진 분류 | 선정 사유 |
|:---:|---|---|---|---|
| G1 | Wordle 원본 (2021~2022) | 일일 퍼즐 | 순수 JS (Web Components) | 일일 퍼즐 표준, 빌드 내장 방식 |
| G2 | NYT Wordle (현행) | 일일 퍼즐 | [미확인] | 서버 전달로 전환한 사례 |
| G3 | NYT Connections | 일일 퍼즐 | [미확인] | 날짜별 JSON 전달 사례 |
| G4 | LinkedIn Queens (·Zip) | 일일 퍼즐 | [미확인] | 격자 논리 퍼즐, 요일 난이도 곡선 |
| G5 | 2048 | 오픈소스 퍼즐 | 순수 JS (DOM) | MIT, 저장 폴백 구조 |
| G6 | Simon Tatham's Puzzles | 오픈소스 퍼즐 | C → WebAssembly | 코어·프런트엔드 분리, 시드 생성 |
| G7 | Hextris | 오픈소스 아케이드 퍼즐 | 순수 JS (Canvas) | Canvas 직접 렌더 + PWA 매니페스트 |
| G8 | Puzzling Potions | 오픈소스 매치-3 | **PixiJS** | 로직·화면 폴더 분리 |
| G9 | Bubbo Bubbo | 오픈소스 아케이드 | **PixiJS** | PixiJS 공식 예제 구성 |
| G10 | Vampire Survivors (웹판) | 아케이드 | **Phaser** → Unity 이전 | 엔진 이전 사례 |
| G11 | Mahjongg Solitaire (CG) | 포털 퍼즐 | **Phaser** (CG Phaser 태그) | 포털 대형 퍼즐, 평가 199,432표 |
| G12 | Wood Blocks (CG) | 포털 블록 퍼즐 | **Phaser** (CG Phaser 태그) | 격자 퍼즐, 포털 장기 운영 |
| G13 | Daily Puzzle (CG) | 포털 일일 퍼즐 | **Phaser** (CG Phaser 태그) | 포털 안 일일 콘텐츠 |
| G14 | Flazm Duo 시리즈 (Poki) | 포털 퍼즐 플랫포머 | Defold | Poki 출시 퍼즐 사례 |
| G15 | Cannon Clash (Poki) | 포털 아케이드 | PlayCanvas | Poki 로딩 최적화 공식 사례 |

- Phaser 사용작 4종 (G10~G13), PixiJS 사용작 2종 (G8·G9) → 합계 6종 (기준 3종 이상)
- G11~G13 Phaser 근거 = CG Phaser 태그 페이지 [확인 S20] / 개별 게임 페이지 엔진 표기 = "HTML5" [확인 S21~S23] → 엔진 귀속 1차 근거는 태그 목록

## 5. 비교표 (게임 × 7축)

### 5.1 엔진 · 렌더링 · 번들 · 로딩

| # | 엔진/프레임워크 | 렌더링 | 번들 크기 | 로딩 시간 |
|:---:|---|---|---|---|
| G1 | 순수 JS, Web Components `<game-app>` [확인 S2] | DOM (Shadow DOM) [확인 S2] | 173KB 비압축 / 58KB Brotli, 사전 83KB(48%) [확인 S1] | [미확인] |
| G2 | [미확인] | [미확인] | [미확인] | [미확인] |
| G3 | [미확인] | [미확인] | [미확인] | [미확인] |
| G4 | [미확인] (기술 공개 문서 없음) | [미확인] | [미확인] | [미확인] |
| G5 | 순수 JS, 스크립트 10개 직접 로드 [확인 S7] | DOM `div` 격자 4×4 [확인 S7] | [미확인] | [미확인] |
| G6 | C 코어 → Emscripten WebAssembly [확인 S9·S10] | [미확인] (Canvas 추정) | 퍼즐당 `net.js` + `net.wasm` 2파일 [확인 S11], 크기 [미확인] | [미확인] |
| G7 | 순수 JS + jQuery·Hammer 등 vendor 7개 [확인 S12] | Canvas `<canvas id="canvas">` [확인 S12] | [미확인] | [미확인] |
| G8 | PixiJS + Sound·UI·Spine·AssetPack, TS, Vite, GSAP [확인 S13] | PixiJS (WebGL 기본) [미확인] | [미확인] | [미확인] |
| G9 | PixiJS + Sound·UI·AssetPack, GSAP [확인 S14] | PixiJS (WebGL 기본) [미확인] | `npm run build` → `dist/`, 크기 [미확인] [확인 S14] | [미확인] |
| G10 | Phaser (itch 표기) [확인 S15], 1.6에서 Unity 이전 [미확인: 검색 요약 S16] | Canvas/WebGL (Phaser 지원) [확인 S20] | [미확인] | [미확인] |
| G11 | Phaser [확인 S20], 개발 Arkadium [확인 S21] | Canvas/WebGL [확인 S20] | [미확인] | [미확인] |
| G12 | Phaser [확인 S20] | Canvas/WebGL [확인 S20] | [미확인] | [미확인] |
| G13 | Phaser [확인 S20], 개발 Apkko Decher [확인 S23] | Canvas/WebGL [확인 S20] | [미확인] | [미확인] |
| G14 | Defold + Box2D [확인 S24] | WebGL [미확인] | Defold 빈 프로젝트 1.03MB [확인 S25], 게임 크기 [미확인] | [미확인] |
| G15 | PlayCanvas [확인 S26] | WebGL [확인 S26] | 2.4MB, 요청 76개 [확인 S26] | 초 단위 [미확인], 플레이 전환율 81% [확인 S26] |

### 5.2 저장·오프라인 · 일일 콘텐츠 · 포털 SDK

| # | 저장·오프라인 | 일일 콘텐츠 전달 | 포털 SDK 연동 |
|:---:|---|---|---|
| G1 | localStorage `gameState`·`statistics` [확인 S3], 오프라인 [미확인] | **빌드 내장**: 정답 2,315개 클라이언트 코드 포함 [미확인: 검색 요약 S4], 허용 사전 10,657개 [확인 S1] | 없음 (자체 사이트) [확인 S2] |
| G2 | 계정 동기 [미확인] | **서버**: `/svc/wordle/v2/YYYY-MM-DD.json` `solution` 필드 [미확인: 검색 요약 S4, 비공식] | 없음 (NYT 자체) [미확인: 검색 요약 S4] |
| G3 | [미확인] | **서버**: `/svc/connections/v2/YYYY-MM-DD.json`, CORS 미허용 [미확인: 검색 요약 S5·S6, 비공식] | 없음 (NYT 자체) [미확인: 검색 요약 S5] |
| G4 | 진행 상태 LinkedIn 계정 간 동기 [확인 S17], 오프라인 [미확인] | **서버 추정** [미확인], 퍼즐 = 사람 출제 [미확인: 검색 요약 S18], Zip 월 쉬움 → 일 어려움 [미확인: 검색 요약 S19] | 없음 (LinkedIn 자체) [확인 S17] |
| G5 | localStorage `bestScore`·`gameState` + 미지원 시 메모리 `fakeStorage` 폴백 [확인 S8] | 해당 없음 (무작위 무한 판) [확인 S7] | 없음 [확인 S7] |
| G6 | 저장 파일 내려받기·올리기 [확인 S11], 브라우저 저장소 [미확인] | **시드**: 게임 ID·무작위 시드 입력·링크 [확인 S9·S11] | 없음 [확인 S9] |
| G7 | `save-state.js`·`js.cookie.js` 로드 [확인 S12], 방식 [미확인], PWA 매니페스트 [확인 S12] | 해당 없음 (파동 생성 `wavegen.js`) [확인 S12] | 포털 SDK 없음, 자체 AdSense·GA 삽입 [확인 S12] |
| G8 | 설정·점수·최고 점수 저장 [확인 S13], 방식 [미확인] | 해당 없음 (무한 판) [확인 S13] | 없음 (오픈소스 예제) [확인 S13] |
| G9 | [미확인] | 해당 없음 [확인 S14] | 없음 [확인 S14] |
| G10 | [미확인], 웹판 = 데모 취급 [확인 S15] | 해당 없음 | itch 배포, 포털 SDK [미확인] |
| G11 | [미확인] | 해당 없음 [미확인] | CG 배포 [확인 S21], SDK 호출 [미확인] |
| G12 | [미확인] | 해당 없음 [미확인] | CG 배포 [확인 S22], SDK 호출 [미확인] |
| G13 | 별 획득·그림 해금 진행 [확인 S23], 저장 방식 [미확인] | 매일 새 퍼즐 [확인 S23], 전달 방식 [미확인] | CG 배포 [확인 S23], SDK 호출 [미확인] |
| G14 | [미확인] | 해당 없음 (레벨제, 10레벨 후 신규 기믹) [확인 S24] | Poki 출시, QA "Very smooth" [확인 S24], 호출 세부 [미확인] |
| G15 | [미확인] | 해당 없음 | Poki, Gzip/Brotli = Poki 처리 [확인 S26] |

- 빈칸 0 확인: 15행 × 7축 = 105칸 전부 값 또는 `[미확인]`

## 6. 포털 SDK API 대응표

### 6.1 메서드 대응 (설계 어댑터 입력)

| 어댑터 동작 | Poki SDK [S27] | CrazyGames SDK v3 [S29·S30·S31] | GameDistribution HTML5 [S32·S33·S34] |
|---|---|---|---|
| 스크립트 | `game-cdn.poki.com/scripts/v2/poki-sdk.js` | `sdk.crazygames.com/crazygames-sdk-v3.js` | `html5.api.gamedistribution.com/main.min.js` |
| 초기화 | `PokiSDK.init()` (Promise) | `await window.CrazyGames.SDK.init()` | `window.GD_OPTIONS = { gameId, onEvent }` → `SDK_READY` 이벤트 |
| 로딩 시작 | - | `SDK.game.loadingStart()` (선택) | - |
| 로딩 완료 | `PokiSDK.gameLoadingFinished()` | `SDK.game.loadingStop()` (선택) | - [미확인: 대응 API 없음] |
| 게임플레이 시작 | `PokiSDK.gameplayStart()` | `SDK.game.gameplayStart()` | 게임 → SDK 호출 없음 [미확인] / SDK → 게임 `SDK_GAME_START` |
| 게임플레이 정지 | `PokiSDK.gameplayStop()` | `SDK.game.gameplayStop()` | 게임 → SDK 호출 없음 [미확인] / SDK → 게임 `SDK_GAME_PAUSE` |
| 전면 광고 | `PokiSDK.commercialBreak(cb)` (Promise) | `SDK.ad.requestAd("midgame", {adStarted, adFinished, adError})` | `gdsdk.showAd()` (터치업·마우스업 뒤 호출) |
| 보상 광고 | `PokiSDK.rewardedBreak(cb)` → 성공 boolean | `SDK.ad.requestAd("rewarded", {...})`, `adError` 필수 | `gdsdk.preloadAd('rewarded')` → `gdsdk.showAd('rewarded')` → `SDK_REWARDED_WATCH_COMPLETE` |
| 기타 | `PokiSDK.openExternalLink(url)` [S28] | `SDK.game.happytime()`, `data`·`user`·`banner` 모듈 | `gdsdk.openConsole()`, GDPR 이벤트 3종 |

- 확인 수준: 표 전 항목 [확인] (공식 문서·공식 저장소 위키 열람), `[미확인]` 표기 칸 제외
- CG 스크립트 주의: 게임 API 페이지 예시 = Construct용 `Construct3CrazySDK-v3.js` [확인 S30] → HTML5 = 위 `crazygames-sdk-v3.js` [확인 S29]

### 6.2 호출 규칙 (어댑터 상태 기계 입력)

| 규칙 | 포털 | 확인 |
|---|---|---|
| `init` 실패해도 게임 계속 진행 | Poki | [확인 S27] |
| `gameplayStart()` = 첫 입력 시점 (로드 시점 금지) | Poki | [확인 S28] |
| `gameplayStop()` = 일시정지·메뉴·레벨 끝·컷신마다 | Poki | [확인 S28] |
| 같은 이벤트 연속 중복 금지, 광고 중 SDK 이벤트 금지 | Poki | [확인 S28] |
| `commercialBreak()` = 일시정지에서 게임 복귀 시점만 | Poki | [확인 S28] |
| Full 출시 = `gameplayStart/Stop` 필수 + 진행 저장 `Data` 모듈 | CG | [확인 S31] |
| Basic 출시 = 광고 비활성, `Gameplay start` 필수(SDK 연동 시) | CG | [확인 S31] |
| 보상 광고 = `adError` 처리 필수 (무광고 보상 방지) | CG | [확인 S30b] |
| `showAd()` = 사용자 터치업·마우스업 뒤 | GD | [확인 S33] |
| 보상 광고 = 개발자 콘솔 보상 플래그 확인 | GD | [확인 S34] |

### 6.3 Poki Phaser 플러그인 (Phaser 선택 시 참고)

- 패키지: `@poki/phaser-3` (npm, 설치 = 구현 단계 메인 승인 필요) [확인 S35]
- 설정: `loadingSceneKey` → `gameLoadingFinished()`, `gameplaySceneKey` → 장면 시작·종료 시 `gameplayStart/Stop()` [확인 S35]
- `autoCommercialBreak: true` → `gameplayStart` 직전 전면 광고 요청 [확인 S35]
- 광고 중 입력·오디오 자동 차단 [확인 S35]
- 한계: 장면 단위 자동화 = Poki 규칙 "첫 입력 시점 start" 와 어긋날 위험 [미확인: 실행 확인 없음]

## 7. 포털 기술 요구사항

| 항목 | Poki | CrazyGames | GameDistribution |
|---|---|---|---|
| 초기 다운로드 | 권장 ≤ 5MB [확인 S25] (요구 문서엔 MB 수치 없음, 점진 로딩 권장 [확인 S28]) | 데스크톱 ≤ 50MB, 모바일 홈 ≤ 20MB [확인 S31] | [미확인] |
| 총 크기 | 권장 ≤ 8MB [확인 S25] | ≤ 250MB, 파일 ≤ 1,500개 [확인 S31] | [미확인] |
| 로딩 시간 | 10초 초과 시 이탈 [확인 S28] | 외부 호스팅 시 플레이까지 ≤ 20초 [확인 S31] | [미확인] |
| 외부 요청 | 기본 전면 차단, 폰트·자산 번들 내장 [확인 S28] | [미확인] | [미확인] |
| 화면 비율 | 16:9 (640×360 등), 모바일 전체 화면 세로·가로 [확인 S28] | 4GB RAM 크롬북 원활 [확인 S31] | [미확인] |
| 크기 ↔ 전환 | 10MB ≈ 플레이 전환 0.8 (미국, 2019 발표) [미확인: 2차 인용 S36] | - | - |

## 8. 엔진별 사용 사례

| 구분 | Phaser | PixiJS | 순수 Canvas/DOM/WASM |
|---|---|---|---|
| 사례 | G10~G13 (4종) | G8·G9 (2종) + 공식 예제 5종 [확인 S13] | G1·G5·G6·G7 (4종) |
| 성격 | 게임 프레임워크 (장면·입력·물리) | 2D 렌더러 (화면만) | 직접 구현 |
| 빈 프로젝트 크기 | 290KB [확인 S25] | 130KB (압축) [확인 S25] | G1 전체 58KB Brotli [확인 S1] |
| 라이선스 | MIT [확인 S25] | MIT [확인 S25] | G5 MIT [확인 S7], G7 GPL-3.0+ [확인 S12] |
| 포털 지원 | Poki 공식 플러그인 [확인 S35], CG Phaser 허브 [확인 S20] | 공식 포털 플러그인 [미확인] | SDK 직접 호출 |
| 로직 분리 증거 | [미확인] (공개 소스 없음) | `src/match3` ↔ `src/screens` 분리 [확인 S13] | G6 C 코어 + JS 프런트엔드 [확인 S9·S10] |
| 위험 | G10 성능 이유로 Unity 이전 [미확인: 검색 요약 S16] | 화면 관리·장면 직접 구현 필요 [미확인] | 애니메이션·연출 직접 구현 |

- 하네스: `pixijs-skills` = 엔진 ADR이 PixiJS일 때만 조건부 채택 (`harness-survey.md` 23번) → PixiJS 선택 시 추가 도구 비용 0
- Phaser 계열 게임 에이전트 도구 = 라이선스 없음·미평가 (`harness-survey.md` 26·27번)

## 9. 시사점 → 우리 설계 반영

| # | 항목 | 근거 게임 | 반영 제안 | 체크리스트 연결 |
|:---:|---|---|---|---|
| 1 | 로직·렌더 분리 | G6 C 코어 + 프런트엔드, G8 `src/match3` 분리 | `core/` (규칙·생성기, DOM·엔진 import 0) ↔ `render/` 어댑터, Phaser↔PixiJS↔Canvas 교체 = 어댑터만 교체 | B1·B2 |
| 2 | 엔진 선택 기준 | 크기 Phaser 290KB / PixiJS 130KB, G10 엔진 이전 | 격자 퍼즐 = 장면·물리 불필요 → **PixiJS 우선 검토**, Phaser는 Poki 플러그인 이점만 | B6·C1 |
| 3 | 일일 콘텐츠 전달 | G1 빌드 내장 ↔ G2·G3 서버 이전, G6 시드 | 백엔드 0 → 판 묶음 빌드 내장 (G1 방식) 확정 (2장 #2), 답 노출 = 수용 위험 | B3·B5 |
| 4 | 크기·요청 수 예산 | 포털 5MB/8MB, G15 2.4MB·요청 76개, G1 58KB | ≤ 500KB gzip (원안 1MB 폐기) (2장 #1), 스프라이트 1장·스크립트 1번들·폰트 내장 | B6·E3 |
| 5 | 저장 폴백 | G5 `fakeStorage` 메모리 폴백 | localStorage 실패(포털 iframe·사생활 모드) → 메모리 저장 자동 전환, 키에 버전 포함 | B8 |
| 6 | 포털 저장 경로 | CG Full = `Data` 모듈 필수 | 저장 어댑터 = localStorage / CG `data` 2구현, 개인정보 0 유지 | B7·B8 |
| 7 | SDK 어댑터 형태 | 4장 대응표, GD 역방향 이벤트 | 명령 4종(`init`·`loadingDone`·`gameplayStart/Stop`) + 광고 2종 + 콜백 2종(`onPause`·`onResume`), 로컬 더미 구현 | B7 |
| 8 | 이벤트 시점 | Poki 규칙 S28 | `gameplayStart` = 첫 칸 입력, `gameplayStop` = 클리어·메뉴, 광고 = 연속 판 복귀 시점만, 광고 중 음소거·입력 차단 | B4·B7 |
| 9 | 외부 요청 0 | Poki 외부 요청 차단 | 웹 폰트 CDN·분석 스크립트 금지, 자산 전부 번들 | B6·F4 |
| 10 | 금지 수익화 배제 | G7 자체 AdSense·GA 삽입 | 포털 판에 AdSense·GA4 코드 0 (D2), 분석 = 포털 제공 지표만 | B9·F4 |
| 11 | 요일 난이도 곡선 | G4 Zip 월 쉬움 → 일 어려움 | 기존 생성 조건(월·화 5×5 → 금~일 결정적 1회 + 찍기 ≥ 3)과 같은 방향 → 유지 | B3 |
| 12 | 빌드 도구 고정 | G6 Emscripten 3.1.54 갱신 후 WASM 전 퍼즐 실행 불가 | 엔진·빌드 도구 버전 고정, 갱신 = 테스트 통과 후 | E2 |
| 13 | 화면 비율 | Poki 16:9 + 모바일 세로 전체 화면 | 360px 세로 기준 + 16:9 가로 배치 2종 레이아웃, 격자 = 짧은 변 기준 맞춤 | D3·E3 |
| 14 | 자산 파이프라인 | G8·G9 AssetPack + `raw-assets` 폴더 | 원본 자산 ↔ 빌드 자산 폴더 분리, 설치 금지 단계 = 수동 스프라이트 시트 | E2 |

## 10. 미확인·한계

| # | 항목 | 사유 | 해소 방법 |
|:---:|---|---|---|
| 1 | 번들 크기·로딩 시간 (G2~G14) | 파일 다운로드 = 보안 규칙상 미수행 | 메인 승인 후 브라우저 네트워크 탭 실측 |
| 2 | G2·G3·G4 엔진·렌더링 | 공식 기술 문서 없음 | 해소 불요 (일일 전달 방식만 사용) |
| 3 | G11~G13 Phaser 귀속 | 태그 목록 근거, 게임 페이지 = "HTML5" | 개발사 공개 자료 확인 |
| 4 | GD 로딩 완료·게임플레이 시작 API | 공식 위키에 해당 메서드 미기재 | GD 개발자 콘솔 문서 확인 (계정 필요 → 메인 판단) |
| 5 | NYT 엔드포인트 | 비공식·제3자 문서 | 사용 안 함 (구조 참고만) |
| 6 | Poki 5MB/8MB 권장 vs 요구 문서 수치 없음 | 문서 간 차이 | 제출 전 Poki 문의 |
| 7 | Puzzmo 기술 스택 | 원문(blog.puzzmo.com) 열람 불가, 제3자 미러만 | 제외 |

## 11. 출처 목록 (열람일 전부 2026-12-08)

| ID | 내용 | URL |
|---|---|---|
| S1 | Wordle 사전·번들 크기 | https://iamkate.com/code/wordle-dictionary/ |
| S2 | Wordle Web Components 구조 | https://dev.to/dannyengelman/more-wordle-mordle-extending-josh-his-web-components-4li |
| S3 | Wordle localStorage 키 | https://leancrew.com/all-this/2022/02/resurrecting-the-old-wordle-for-procrastinators/ |
| S4 | NYT Wordle v2 엔드포인트·서버 이전 | https://github.com/sbplat/wordle |
| S5 | Connections v2 엔드포인트 | https://gist.github.com/telecter/02c753e074e4472e09455bb4b22ef2cb |
| S6 | Connections CORS 미허용 | https://raw.githubusercontent.com/tomjakubowski/connections.duckdb/main/README.md |
| S7 | 2048 저장소·`index.html` | https://github.com/gabrielecirulli/2048 , https://raw.githubusercontent.com/gabrielecirulli/2048/master/index.html |
| S8 | 2048 저장 관리자 | https://raw.githubusercontent.com/gabrielecirulli/2048/master/js/local_storage_manager.js |
| S9 | Simon Tatham 퍼즐 본 페이지 | https://www.chiark.greenend.org.uk/~sgtatham/puzzles/ |
| S10 | Simon Tatham WASM 전환·Emscripten 파손 | https://lists.tartarus.org/pipermail/tartarus-commits/2021-April/013968.html , https://lists.tartarus.org/pipermail/tartarus-commits/2024-March/014852.html |
| S11 | Simon Tatham Net 웹판 | https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/net.html |
| S12 | Hextris `index.html`·저장소 | https://raw.githubusercontent.com/Hextris/hextris/gh-pages/index.html , https://github.com/Hextris/hextris |
| S13 | PixiJS open-games·Puzzling Potions | https://github.com/pixijs/open-games/tree/main/puzzling-potions |
| S14 | PixiJS Bubbo Bubbo | https://github.com/pixijs/open-games/tree/main/bubbo-bubbo |
| S15 | Vampire Survivors itch 페이지 | https://poncle.itch.io/vampire-survivors |
| S16 | Vampire Survivors Phaser → Unity | https://phaser.io/news/2024/02/vampire-survivors-space-54 |
| S17 | LinkedIn Games 도움말 | https://www.linkedin.com/help/linkedin/answer/a6284860 |
| S18 | LinkedIn 퍼즐 출제자 인터뷰 | https://roomescapeartist.com/2026/06/16/thomas-snyder-principal-puzzlemaster-at-linkedin-games-repod-s11e11/ |
| S19 | LinkedIn Zip 요일 난이도 | https://news.linkedin.com/2025/linkedin-announces-zip- |
| S20 | CrazyGames Phaser 허브 | https://www.crazygames.com/t/phaser |
| S21 | Mahjongg Solitaire (CG) | https://www.crazygames.com/game/mahjongg-solitaire |
| S22 | Wood Blocks (CG) | https://www.crazygames.com/game/wood-blocks |
| S23 | Daily Puzzle (CG) | https://www.crazygames.com/game/daily-puzzle |
| S24 | Defold Flazm·Poki 사례 | https://www.defold.com/2021/06/01/Developer-Case-Study-Flazm-and-Poki/ |
| S25 | Poki 웹 게임 엔진 가이드 (엔진 크기·5MB/8MB) | https://developers.poki.com/guide/web-game-engines |
| S26 | Poki Cannon Clash 로딩 사례 | https://poki.com/blog/how-we-made-cannon-clash-load-fast-and-boosted-conversion |
| S27 | Poki HTML5 SDK | https://developers.poki.com/guide/sdk-html5 |
| S28 | Poki 품질 요구사항 | https://developers.poki.com/guide/requirements-quality |
| S29 | CrazyGames SDK 소개 (스크립트·init·모듈) | https://docs.crazygames.com/sdk/intro/ |
| S30 | CrazyGames SDK game 모듈 | https://docs.crazygames.com/sdk/game/ |
| S30b | CrazyGames SDK 동영상 광고 | https://docs.crazygames.com/sdk/video-ads/ |
| S31 | CrazyGames 기술 요구사항 | https://docs.crazygames.com/requirements/technical/ |
| S32 | GameDistribution HTML5 SDK 저장소 | https://github.com/GameDistribution/GD-HTML5 |
| S33 | GD SDK 구현 위키 | https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation |
| S34 | GD 보상 광고 위키 | https://github.com/GameDistribution/GD-HTML5/wiki/Rewarded-Ads |
| S35 | Poki Phaser 플러그인 | https://developers.poki.com/guide/sdk-phaser |
| S36 | Poki 크기 ↔ 전환 발표 (검색 결과 2차 인용) | https://www.w3.org/2018/12/games-workshop/slides/12-size-matters.pdf |
