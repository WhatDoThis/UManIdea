# 덧칠 순서+ 빌드·배포·포털 제출 (6부서 팀장 3 확정본)

> 결론: 빌드 = 의존성 0 node·Python 파이프라인 (생성 → 속성 → 엔진 테스트 → 번들 → 크기·외부 주소 → 화면 → zip sha256), G2 호스팅 = 없음 (Poki 업로드 + 로컬 동결본), G3 필요 시 Cloudflare Pages (계정 = 메인 승인)
> 팀장 확정: 파이프라인 "node 와 Kotlin 둘 다 통과" 분기 → **node 단독** (ADR-01·ADR-03 KMP 미채택). 포털 빌드 3변형 (Poki / CG / GD) = `PortalPort` 어댑터 (ADR-04)
> 원자료: `members/test-and-build.md` (M4) 9~11·13~15장

- 작성: 2026-12-08 / 대상: 8팀, 소유자(제출), 3팀(등급분류)
- 팀장 정정
  1) GD 점검표 11.3 "[확인: 검색 결과 요약]" → **[미확인]** 으로 읽음 (원문 미열람, 표기 규칙 위반 정정). 제출 시 대시보드 재확인
  2) Poki 초기 크기: 요구 페이지 = 수치 미표기 [확인], 엔진 안내 페이지 = ≤ 5MB 권고·전체 ≤ 8MB [확인: `reference-implementations.md` S1] → 두 값 공존, 설계 예산(≤ 100KB)은 양쪽 모두 충족

> 참고: 본문 안 "N장"·"N.N" 참조 = 원자료 번호 (원 9→1, 10→2, 11→3, 13→4, 14→5, 15→6)

## 목차

1. 빌드 파이프라인
2. 무료 정적 호스팅 비교·결정
3. 포털 제출 점검표
4. 측정 못 한 지점
5. 기준값 인용표
6. 출처

## 1. 빌드 파이프라인

### 1.1 흐름도 (생성 → 검증 → 번들 → zip)

```mermaid
flowchart TB
    A([소스 변경]) --> B[판 묶음 생성 gen_boards --out]
    B --> C{속성 P1~P8 통과?}
    C -->|아니오| B
    C -->|예| D[엔진 단위·벡터 테스트]
    D --> E{node 와 Kotlin 둘 다 통과?}
    E -->|아니오| X([중단·기록])
    E -->|예| F[번들: index.html + js + boards json]
    F --> G{크기 10MB 미만, 외부 주소 = SDK 1건?}
    G -->|아니오| X
    G -->|예| H[화면 검사: DOM 대역 + 360px 캡처]
    H --> I[zip + sha256 기록]
    I --> J([동결본 보관 → 포털 업로드])
```

### 1.2 단계별 기준

| 단계 | 명령 (안) | 통과 기준 | 근거 |
|---|---|---|---|
| 생성 | `python tools/gen_boards.py --out <스크래치>` | 출력 보존본과 diff (시간 줄 외 0) | `02_…` 11장 출력 보존 규칙 |
| 속성 | `python tools/gen_test.py` + node `P*.test.js` | 위반 0 | 7.1 |
| 엔진 | `node --test "tests/**/*.test.js"` | 실패 0 | 4장 |
| 번들 | 단일 폴더 복사·결합 스크립트 (의존성 0) | 상대 경로만 | CrazyGames 상대 경로 요구 (11장) |
| 크기 | 바이트 합계 | < 10MB (등급분류 기타 구분) | 기준값 6장 D13 |
| 외부 주소 | H2 개정판 | 포털 SDK 1건 외 0 | Poki 외부 요청 차단 (11장) |
| zip | OS 기본 압축 (설치 0) [미확인: 명령 확정은 구현 시] | `sha256` 기록 = 동결본 식별 | 기준값 2장 "제출본 = 동결본" |

- 현행 크기 참고: `overpaint-order.html` 73,269 B (gzip 21,894 B), `daily_2027.json` 110,036 B (gzip 17,475 B) [확인: `wc -c`·Python `gzip` 2026-12-08] → 10MB 한도의 약 1.8% [계산: (73,269 + 110,036) ÷ 10,000,000]
- 포털별 SDK 차이 = 어댑터 1개 + 빌드 변형 3개 (Poki / CG / GD), 어댑터 설계 = M3

### 1.3 일정 연결

| 일자 | 파이프라인 사건 | 기준 |
|---|---|---|
| 2027-01-04 | 6부서 사양 완료 (이 문서 포함) | 기준값 2장 D12-14 |
| 2027-01-31 ~ 02-22 | 구현 22일 (G0 조건 충족 시), 파이프라인 매 커밋 실행 | 기준값 6장 |
| 2027-02-22 | G2 구현 종료 | 기준값 2장 D12-8 |
| 2027-02-23 | **빌드 동결** = zip `sha256` 고정 → GCRB 등급분류 신청 | 기준값 2장 |
| 2027-02-23 ~ 03-09 | E0 1차 (동결본) | 기준값 2장 |
| 2027-03-16 | 등급분류 필증 → 게임 내 등급 표시 반영 (동결본 재빌드 금지 → 표시 방식 = 11.4) | 기준값 2장 |
| 2027-03-30 | Poki 제출 (제출본 = 동결본) | 기준값 2장 |

## 2. 무료 정적 호스팅 비교·결정

### 2.1 비교

| 항목 | GitHub Pages | Cloudflare Pages | Netlify Free |
|---|---|---|---|
| 대역폭 | 월 100GB (soft) | 정적 요청 무료·무제한 | 별도 무료량 없음, 1GB = 20 크레딧 |
| 빌드·배포 | 시간당 10회 (soft), 배포 10분 제한 | 월 500회, 동시 1, 20분 제한 | 배포 1회 = 15 크레딧 |
| 크기 | 사이트 1GB | 파일 20,000개, 파일당 25MiB | - (문서 미표기) |
| 월 한도 | - | - | 300 크레딧, 하드 한도 (자동 충전 없음) |
| 상업 이용 | 온라인 사업용 무료 호스팅 금지 문구 | 문서 미표기 | 가격 페이지 미표기 |
| 계정 | 필요 | 필요 | 필요 |
| 출처 | https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits | https://developers.cloudflare.com/pages/platform/limits/ , https://developers.cloudflare.com/pages/functions/pricing/ | https://www.netlify.com/pricing/ , https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/credit-based-pricing-plans/ |

- 전 값 [확인: 공식 문서 열람 2026-12-08, 도구 요약 기준]
- Netlify 환산: 배포 0회 시 대역폭 최대 15GB/월 [계산: 300 ÷ 20], 대역폭 0 시 배포 최대 20회/월 [계산: 300 ÷ 15]
- 3곳 모두 현금 0 → 현금 상한 80.15 USD 영향 0 (기준값 3장)

### 2.2 결정

| # | 결정 | 사유 |
|:---:|---|---|
| 1 | G2 (2027-01-04 ~ 03-29) = **호스팅 없음** | Poki 업로드 = Poki Inspector (https://developers.poki.com/guide/sdk-html5) / E0 1차 = 기기 1대 고정 (`03_strategy-verdict.md` 7장 #3) → 로컬 동결본 파일로 충분 / 계정 생성 0 |
| 2 | G3 이후 필요 발생 시 1순위 = **Cloudflare Pages** | 정적 요청 무제한, 상업 금지 문구 없음, 월 500회 배포 |
| 3 | 2순위 = GitHub Pages | "온라인 사업" 금지 문구 → 광고 수익 게임 사본 호스팅 해석 위험 [추정] |
| 4 | Netlify = 제외 | 하드 한도 300 크레딧 → 초과 시 동작 [미확인: 문서 미표기] |
| 5 | 계정 생성 = 메인 → 사용자 승인 후 소유자 실행 | CLAUDE.md 4장 |

- 개인정보처리방침 URL: Poki = 외부 링크 둘 때만 필요 (11.1) → 외부 링크 0 설계면 호스팅 불필요 [확인: requirements-quality 요약]

## 3. 포털 제출 점검표 (Poki·CrazyGames·GameDistribution)

> 순서: Poki 우선 → 거절 시 CG + GD (D2). 계정·제출 = 소유자 (`03_strategy-verdict.md` 7장 #5·#6)

### 3.1 Poki (제출 2027-03-30)

| # | 요구 | 검사 방법 | 출처 |
|:---:|---|---|---|
| 1 | 데스크톱·모바일·태블릿 지원, 전체 화면 채움 | 8.1 캡처 360·1024 | requirements-quality |
| 2 | 로딩 10초 초과 시 이탈 경고 → 10초 미만 목표 | 저사양 기기 실측 [미확인: 기기 미정] | requirements-quality |
| 3 | `gameplayStart()` = 첫 입력 시 (로드 시 아님) | 가짜 SDK 대역 호출 순서 테스트 | requirements-quality |
| 4 | `gameplayStop()` = 일시정지·메뉴·판 종료 | 같음 (상태 기계 전이마다) | requirements-quality |
| 5 | 같은 이벤트 연속 2회 금지, 광고 중 이벤트 금지 | 같음 | requirements-quality |
| 6 | `commercialBreak()` = 일시정지 해제 후 게임 복귀 때만, 자체 광고 타이머 금지 | 같음 | requirements-quality |
| 7 | 외부 요청 전부 차단 → 글꼴·자원 번들 포함 | H2 개정판 (외부 주소 0, SDK 1건 예외) | requirements-quality |
| 8 | 외부 링크 = `PokiSDK.openExternalLink` 경유 | 정적 검색 `href="http` 0건 | requirements-quality |
| 9 | 시크릿 모드 플레이 가능, `localStorage` try/catch | DOM 대역 저장소 예외 주입 테스트 | requirements-quality |
| 10 | 광고 중 소리 끔 | 가짜 SDK 광고 시작 → 오디오 음소거 단언 | requirements-quality |
| 11 | 비율 640×360 / 836×470 / 1031×580 비례 | 캡처 3종 | requirements-quality |
| 12 | SDK 초기화 실패해도 게임 로드 (`init().catch`) | 가짜 SDK 실패 주입 | sdk-html5 |
| 13 | 업로드·검사 = Poki Inspector | 소유자 실행 (원격 SDK = 승인 #4 이후) | sdk-html5 |

- URL: https://developers.poki.com/guide/requirements-quality , https://developers.poki.com/guide/sdk-html5 [확인: 열람 2026-12-08]
- 초기 다운로드 크기 수치: Poki 문서 미표기 [확인: 열람] → CG 기준(11.2 #2) 준용

### 3.2 CrazyGames

| # | 요구 | 검사 방법 |
|:---:|---|---|
| 1 | 전체 250MB 이하, 파일 1,500개 이하 | 번들 크기·파일 수 단계 (9.2) |
| 2 | 초기 다운로드 50MB 이하, 모바일 홈 노출 = 20MB 이하 | 같음 (목표 10MB 미만이면 자동 충족) |
| 3 | 상대 경로만 (절대 경로 로드 실패) | 정적 검색 `src="/` 0건 |
| 4 | Gameplay start/stop 이벤트 (전체 연동) | 가짜 SDK 대역 |
| 5 | Chrome·Edge 기준, Safari 부진 시 Safari 비활성 | Edge 헤드리스 캡처 / Safari [미확인: 기기 없음] |
| 6 | `body` 에 `user-select: none` | CSS 정적 검사 |
| 7 | iOS 오디오: 사용자 입력 안에서 `AudioContext.resume()` | DOM 대역 오디오 대역 |
| 8 | 외부 로드 시 20초 안에 게임 진입 | 외부 로드 0 설계 → 해당 없음 |

- URL: https://docs.crazygames.com/requirements/technical/ [확인: 열람 2026-12-08]

### 3.3 GameDistribution

| # | 요구 | 검사 방법 | 확인 수준 |
|:---:|---|---|---|
| 1 | SDK 필수 (광고·통계) | 어댑터 GD 변형 | [확인: 검색 결과 요약] |
| 2 | `SDK_GAME_PAUSE` → 일시정지·음소거, `SDK_GAME_START` → 재개 | 가짜 SDK 이벤트 주입 | [확인: 검색 결과 요약] |
| 3 | SDK 1회 로드, 게임 로딩 중 (버튼 클릭 뒤 금지) | 로드 순서 테스트 | [확인: 검색 결과 요약] |
| 4 | 대시보드 Checklist 전 항목 → Request Activation | 소유자 실행 | [미확인: 대시보드 = 계정 필요] |
| 5 | 업로드 화면 iframe 에서 프리롤 1회 시청 → 활성화 | 소유자 실행 | [확인: 검색 결과 요약] |
| 6 | 반응형 iframe 크기 조절, 독창성(동일 게임 없음)·지재권 | 캡처 + 3팀 IP 점검 | [확인: 검색 결과 요약] |

- URL: https://gamedistribution.com/developers/faq/getting-started/submitting-your-game/ , https://faq.gamedistribution.com/hc/en-us/articles/360020073959-The-features-of-our-SDK , https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation , https://blog.gamedistribution.com/html5-game-development-qa-submission-issues/ (2026-12-08 검색, 일부 FAQ 문서 오래됨 → 제출 시 대시보드로 재확인)

### 3.4 공통·등급분류 연결

| # | 항목 | 기한 | 비고 |
|:---:|---|---|---|
| 1 | 빌드 동결 zip `sha256` 기록 | 2027-02-23 | 등급분류 신청 대상 = 이 해시 |
| 2 | 등급분류 필증 수령 | 2027-03-16 | 구분 목표 = 기타 (10MB 미만·비네트워크), 수수료 33,000~49,500원 (기준값 6장) |
| 3 | 필증 등급 표시 반영 | 2027-03-16 ~ 03-29 | 동결본 코드 변경 금지와 충돌 → 표시 방식(포털 설명란 vs 게임 내) = 3팀 판정 필요 [미확인] |
| 4 | 제출본 해시 = 동결본 해시 대조 | 2027-03-30 | 기준값 2장 "제출본 = 동결본" |
| 5 | 자체 수집 0 확인 (자체 분석·광고·계정 없음) | 동결 전 | 정적 검색 + 네트워크 0 (DOM 대역) / 기준값 6장 |
| 6 | 자체 AdSense 코드 0건 | 동결 전 | 기준값 3장 P0 금지 |

- InkGrid 교훈: 등급번호 placeholder 상태로 종료 (`inkgrid-analysis.md` 4.8 R3) → 점검표 #3 을 동결 전 확인 항목으로 둠

## 4. 설치·계정이 필요해 측정 못 한 지점

| # | 지점 | 필요한 것 | 처리 |
|:---:|---|---|---|
| 1 | Kotlin `commonTest` 벡터 실행 | Gradle·Kotlin 툴체인 (Gradle 래퍼 실행 금지) | [미확인] 6.3, 공식 근거 = M2 |
| 2 | 움직이는 클리어 연출 헤드리스 자동 조작 | CDP 클라이언트·Playwright | [미확인] 8.2 대체 경로 |
| 3 | 저사양 Android 360px 실기기 로딩 시간 | 실기기 | [미확인] 11.1 #2 |
| 4 | Safari 동작 | macOS·iOS 기기 | [미확인] 11.2 #5 |
| 5 | 포털 SDK 실제 동작 | 원격 스크립트 로드 승인 | 승인 대기 (`03_strategy-verdict.md` 7장 #4), 가짜 SDK 만 사용 |
| 6 | GD 대시보드 Checklist 원문 | GD 계정 | [미확인] 11.3 #4 |
| 7 | 호스팅 실제 배포 | 호스팅 계정 | G2 불필요 결정 (10.2) |

- 이번 작업 보안 기록: 설치 0, `npm install` 0, 다운로드 0, 계정 0, 커넥터 0, 원본 테스트 수정 0, InkGrid 접근 0 / 웹 열람 8건 + 검색 2회 (15장)
- Edge 헤드리스 실행 = 기존 설치본 실행 (신규 설치 아님), 프로필 = 스크래치 폴더, 외부 주소 0 페이지(H2) 대상

## 5. 기준값 인용표

| 키 (`baseline-values.md`) | 값 | 이 문서 사용처 |
|---|---|---|
| D2 사업 모델 | Poki → 거절 시 CG + GD, 앱·iOS 보류, 자체 AdSense 금지 | 11장, 11.4 #6 |
| D4 게임 | 덧칠 순서+ 잠정, 연쇄 번짐 대조군, C1 제외, V7 폐기 | 5장 폐기 사유 |
| D6·D12-9 착수 조건 | E0-0 통과 + G0 IP-08 (2027-01-31 [추정]) | 4.3 |
| G2 | 2027-01-04 ~ 2027-03-29, 소유자 40 h | 9.3, 10.2 (호스팅 소유자 시간 0) |
| 현금 상한 | ≤ 80.15 USD (2027-08-31까지) | 10.1 (호스팅 현금 0) |
| 빌드 동결·필증·제출 | 2027-02-23 / 2027-03-16 / 2027-03-30, 제출본 = 동결본 | 9.3, 11.4 |
| 구현 종료 | 2027-02-22 | 9.3 |
| D13 설계 제약 | 빌드 < 10MB, 네트워크 기능 없음, 자체 서버 통신 없음 | 9.2, 11.4 |
| 8팀 테스트 | 157 통과 / 0 실패 | 2.1 (재실행 일치) |
| 생성 조건 | 월·화 5×5·방울 5, 월~목 need ≥ 1, 금~일 결정적 1회 + 찍기 ≥ 3, G2 빌드만 | 7.1 P4·P5·P8 |

## 6. 출처

### 6.1 파일 (열람·실행)

| 파일 | 사용 |
|---|---|
| `docs/00_foundation/baseline-values.md` | 기준값 전부 (14장) |
| `docs/00_foundation/commander-decisions.md` | D4·D6·D12·D13, 2026-12-06 "11개 파일 145", 2026-12-07 360px 확인 |
| `docs/00_foundation/inkgrid-analysis.md` 4.7·4.8 | 3장, 11.4 교훈 |
| `docs/80_gameplay/02_generator-and-difficulty.md` 11·12장 | T1~T4, 생성 명령, 속성 근거 |
| `docs/80_gameplay/01_core-rules-spec.md` 11장 | 폴더 인자 실패 기록, CM 이름 변경, 빨강 기록 선례 |
| `docs/80_gameplay/prototypes/tests/*.js` (13개) | 실행·테스트 이름 전수 |
| `docs/80_gameplay/tools/gen_test.py`·`sim_test.py` | 실행 |
| `docs/80_gameplay/prototypes/engine/*.js` | `rng`·`paint`·`ahaOf` 실행 |
| `docs/85_strategy/03_strategy-verdict.md` 5장·7장 | 폐기 항목, SDK 승인 #4, 제출 계정 #5·#6 |
| `docs/60_engineering/lead-3/_checklist.md` | T1·T2·K3·D1 채점 기준 |

### 6.2 웹 (2026-12-08 열람, 도구 요약 기준)

| # | URL | 내용 | 수준 |
|:---:|---|---|---|
| W1 | https://nodejs.org/api/test.html | glob 인자, 기본 패턴 | [확인] |
| W2 | https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.random/-random.html | `Random(seed)` 버전 간 수열 비보장 | [확인] |
| W3 | https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits | 1GB, 100GB/월, 10회/시간, 10분 | [확인] |
| W4 | https://developers.cloudflare.com/pages/platform/limits/ | 500회/월, 20분, 20,000 파일, 25MiB | [확인] |
| W5 | https://developers.cloudflare.com/pages/functions/pricing/ | 정적 요청 무료·무제한 | [확인: 검색 요약] |
| W6 | https://www.netlify.com/pricing/ | 300 크레딧, 1GB = 20 크레딧 | [확인] |
| W7 | https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/credit-based-pricing-plans/ | 배포 1회 = 15 크레딧, 하드 한도 | [확인] |
| W8 | https://developers.poki.com/guide/requirements-quality | 11.1 #1~#11 | [확인] |
| W9 | https://developers.poki.com/guide/sdk-html5 | SDK 호출, Inspector | [확인] |
| W10 | https://docs.crazygames.com/requirements/technical/ | 11.2 전부 | [확인] |
| W11 | https://gamedistribution.com/developers/faq/getting-started/submitting-your-game/ 외 3건 (11.3) | 11.3 | [확인: 검색 요약] / 대시보드 [미확인] |
