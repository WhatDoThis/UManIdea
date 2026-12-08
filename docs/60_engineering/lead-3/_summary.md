# 6부서 설계 팀장 3 요약 (덧칠 순서+ 웹 기술 설계, 검증 1회차)

## 결론 (3줄 이내)

- 팀 차별안 "InkGrid Kotlin KMP 최대 재사용" = 증거로 기각 (재사용 22/513줄 = 4.3%, 반례 3건, JDK·Gradle 설치 필요) → 8팀 JS 엔진 승격 (gzip 9.2 KB)
- 빌드 시점 Python 생성 + 정적 묶음 (365판 gzip 17 KB), DOM/SVG 웹 UI, `PortalPort` + 어댑터 4종, 백엔드 0, 자체 개인정보 수집 0
- 소유자 G2 24.80~28.05 h (S2 포함 최대 35.10 h ≤ 40 h), 코드 작업 전부 E0-0 + G0 후, 채점 133/140

## 결정 사항

| # | 결정 | 근거 | 확인 수준 |
|:---:|---|---|---|
| 1 | 규칙 엔진 = JS (8팀 `overpaint-engine.js`·`symbols.js` 승격), TS·Kotlin/JS·Wasm 미채택 | ADR-01, M2 5·6장 | [확인: 실행] 크기·속도, KMP 번들 [미확인] |
| 2 | InkGrid core-domain 재사용 안 함 (23파일: 재사용 0·수정 7·폐기 16) | ADR-03, M2 2·3장 | [확인: 열람·grep] |
| 3 | 판 생성 = 빌드 시점, 묶음 `overpaint-boards-v1` + `rev 2` (`aha_color`·`aha_cells`·`aha_rule`·`keystone`·`guess`) | ADR-02, `architecture.md` 3·5장 | [확인] 크기 / `keystone`·`guess` 값 [미확인] |
| 4 | 포털 SDK = 단일 `PortalPort` + Poki·CG·GD·로컬 더미, 빌드 시점 선택 | ADR-04 | Poki·CG [확인], GD [미확인] |
| 5 | 성능 예산 = 첫 화면 ≤ 60 KB gzip, 전체 ≤ 100 KB, 첫 상호작용 ≤ 3초, 로딩 < 10초, 빌드 < 10 MB | `architecture.md` 6장 | 3초 = [추정] 산식 |
| 6 | 저장 = `dso.*` localStorage 키·이전·쿼터 3단계, CG 빌드 = Data 모듈, 서비스 워커 미사용 | `architecture.md` 7장 | [확인] 한도 URL |
| 7 | 테스트 = node 4종 (TDD·JSON 벡터 55·속성 P1~P8·360px iframe 캡처), 157 → 그대로 58·수정 23·폐기 76 | ADR-05, `test-strategy.md` | [확인: 실행] 157/157 |
| 8 | G2 호스팅 없음 (Poki 업로드 + 로컬 동결본), G3 필요 시 Cloudflare Pages | `build-and-deploy.md` 2장 | [확인] 무료 한도 URL |
| 9 | 앱 = D2 보류, 재개 시 PWA → TWA → iOS (Apple 4.2 웹 래퍼 거절 위험) | `architecture.md` 10장 | [확인] 3팀 근거 |
| 10 | 정답 노출 허용 (묶음 방식 대가), 난독화 없음 | ADR-02 팀장 추가 | [추정] 영향 작음 |

## 산출물

| 파일 | 내용 |
|---|---|
| `docs/60_engineering/lead-3/reference-implementations.md` | 사례 15개 × 7속성, 포털 요구값, 시사점 9개 → ADR 연결 |
| `docs/60_engineering/lead-3/architecture.md` | 모듈 9개·코어 계약·묶음 스키마·상태 기계·성능 예산·저장·보안·앱 경로 |
| `docs/60_engineering/lead-3/adr/ADR-01-web-stack.md` | 스택 = JS |
| `docs/60_engineering/lead-3/adr/ADR-02-generator-location.md` | 생성기 = 빌드 시점 |
| `docs/60_engineering/lead-3/adr/ADR-03-inkgrid-reuse.md` | InkGrid 재사용 안 함 |
| `docs/60_engineering/lead-3/adr/ADR-04-portal-sdk.md` | `PortalPort` 추상화·매핑표 |
| `docs/60_engineering/lead-3/adr/ADR-05-testing.md` | 테스트 전략 |
| `docs/60_engineering/lead-3/test-strategy.md` | TDD·이식표·벡터·속성·화면 검사 |
| `docs/60_engineering/lead-3/build-and-deploy.md` | 파이프라인·호스팅·포털 3곳 점검표 |
| `docs/60_engineering/lead-3/work-breakdown.md` | 작업·소유자 h·간트·E0-0 전후·축소 규칙 |
| `docs/60_engineering/lead-3/_scorecard.md` | 28항목 133/140, 충돌 4건 처리 |
| `docs/60_engineering/lead-3/members/*.md` | 팀원 원자료 5건 (보존) |

- 폐기한 것: KMP 경로 작업 5건 (M5), Kotlin `commonTest` 열 (M4), TS 타입 제거 빌드 (M5), Kotlin/JS 예산 행 (M3) → 사유 = ADR-01·ADR-03

## 미해결·위험

1. K4a 기준일 02-08 ↔ G0 착수 01-31: 8일 만에 7항목 중 4개 필요, 여유 0개 → 메인 변경 요청
2. KMP·Kotlin/JS 번들 실측 불가 (설치 금지) → 판정은 재사용률·설치 비용으로 내림, 번들 [미확인]
3. 포털 SDK 원격 스크립트 승인 (#4) 전 → SDK 크기·CSP 출처·초기화 함수명 [미확인]
4. 저사양 Android 360px 실기기·Safari 미측정 → 첫 상호작용 3초 = [추정]
5. 3팀 조건 ① "SDK 첫 판 뒤 초기화" ↔ Poki 로드 시 SDK 요구 정합 미확인
6. 필증 등급 표시 위치 (동결본 불변 ↔ 게임 내 표시) = 3팀 판정 필요
7. "E0 1차 = 동결본" ↔ 동결 커밋 1개·빌드 2종 (포털·실험) 해석 = 메인 승인 필요
8. `inkgrid-analysis.md` 3.1 "수정 후 재사용" 판정 갱신 = 메인 요청

## 다음 팀에 넘기는 입력

| 대상 | 입력 |
|---|---|
| 부서장 | 133/140, 차별안 기각 사유 (ADR-03 4.3%·반례 3건) |
| 8팀 | 코어 계약 8함수·오류 코드 (`architecture.md` 2장), 발견 4건 (12.2: `D2027-01-04` 행 번호, 한글 오류 문자열, `aha_cells` 형식, `aha_rule` 코드) |
| 3팀 | SDK 개인정보 (`architecture.md` 9.1), 조건 ① 정합, 등급 표시 위치 |
| 5부서 | 연속 판 대기열 3순위, 로딩 10초 문구 연결 |
| 메인 | 미해결 1·3·7·8, 승인 #4 (포털 SDK 원격 스크립트) |
