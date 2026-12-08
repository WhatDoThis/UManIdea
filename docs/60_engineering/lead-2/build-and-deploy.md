# 덧칠 순서+ 빌드·배포 파이프라인·포털 제출 점검표 (6부서 팀장 2 통합본)

> 목적: 소스 → 판 묶음 → 번들 → 포털별 산출물 → 동결(2027-02-23) → Poki 제출(2027-03-30) 경로·검사·점검표 확정
> 결론: 호스팅 = Cloudflare Pages 1순위·GitHub Pages 예비 (0 USD), 빌드 = Python 생성 → node 전수 재검증 → 설치 없는 node 연결 (`index.html` + `app.js`), 산출물 = 포털당 1개 SDK 주입 4종, 현재 크기 gzip 52.2KB (< 10MB 의 0.5%)
> 원자료: 팀원 m5 `members/m5_build-deploy-wbs.md` 2~6·9·10장 / 통합 2026-12-08 / 일정·작업 = `work-breakdown.md`

## 목차

1. 결론 요약
2. 기준값 (인용 전용)
3. 무료 정적 호스팅 비교
4. 빌드 파이프라인
5. 포털 제출 점검표
6. 출시 점검표
7. 위험·미확인
8. 출처 목록

## 1. 결론 요약

| # | 항목 | 결정 | 확인 수준 |
|:---:|---|---|---|
| 1 | 자체 호스팅 | Cloudflare Pages 1순위, GitHub Pages 예비, Netlify 제외 (한도 소진 시 사이트 정지) | [확인: H1~H6] |
| 2 | 빌드·배포 현금 | **0 USD** (도메인 미구매, `*.pages.dev`·`*.github.io`) | [확인: H1·H3] |
| 3 | 생성·검증 | Python `gen_core.py`·`gen_boards.py` 단일 원본 → node `verifyBoard` 365판 전수 + 스키마 검사 | [확인: `adr/ADR-L2-02`] |
| 4 | 번들러 | 설치 없는 node 내장 스크립트 (ES 모듈 연결 → `index.html` + `app.js` 1개), esbuild = 설치 승인 시 대안 | [확인: B1] / 선택 [추정] |
| 5 | 렌더러 | 기본 = Canvas 2D 실행기 (0KB), PixiJS v8 = 반입 승인 시 `vendor/` 포함 | `adr/ADR-L2-01` |
| 6 | 크기 | gzip 52,176 B (엔진 제외), 원본 233,301 B = 10MB 의 2.3% | [확인: 실행 `members/spike/m5_package-size.txt`] |
| 7 | 통합 변경 | m5 원안 "단일 HTML 인라인" → `index.html` + `app.js` (인라인 스크립트 0, CSP `script-src 'self'`) | `architecture.md` 1.2 #2·#3 |

## 2. 기준값 (인용 전용)

- 출처: `docs/00_foundation/baseline-values.md` v3 (D10, 다른 팀 값 직접 인용 금지)

| 키 | 값 | 위치 |
|---|---|---|
| G2 기간 | 2027-01-04 ~ 2027-03-29 | 2장 |
| G2 소유자 h 상한 | 40 h | 2장 |
| 현금 상한 (2027-08-31까지) | ≤ 80.15 USD | 3장 |
| 구현 착수 조건 | ① E0-0 통과 + ② G0 IP-08 완료 2027-01-31 [추정] / 기획 문서·샘플 = 즉시 | 1장, D6·D12-9 |
| 구현 종료 (K4b) | 2027-02-22 (구 03-01 폐기) | 2장·2.1, D12-8 |
| 빌드 동결·GCRB 신청 | 2027-02-23 / 필증 2027-03-16 / 제출본 = 동결본 | 2장, D12-8 |
| E0 1차 외부 | 2027-02-23 ~ 2027-03-09 (동결본 사용) | 2장 |
| Poki 제출일 | 2027-03-30 | 2장 |
| 구현 가능 기간 | 2027-01-31 ~ 02-22 = 22일 (에이전트 구현, 소유자 검토) | 4장 RAT-02, 6장 |
| 6부서 사양 완료 / 4·5부서 최종 화면·자산 | 2027-01-04 / 2027-02-15 | 2장, D12-14 |
| 설계 제약 (D13-2) | 빌드 총용량 < 10 MB, 대전·실시간 네트워크 기능 0, 자체 서버 통신 0 | 6장 |
| 등급분류 목표 | 기타 (10 MB 미만·비네트워크) 33,000~49,500원 | 6장 |
| GCRB 질의 (U-22) | 소유자 실행, 기한 2027-01-31 | 4장, D13-5 |
| E0-0 모집 기한 (K1) | 2026-12-28, 연장 2027-01-04 | 2.1장 |
| 시제품 테스트 | 157 통과 / 0 실패 | 4장 |

- 기준값 밖 입력 (팀 문서 열람, 일정 산정 참고만, `work-breakdown.md` 7장 M1로 등재 요청)
  - K4(a) 2027-02-08 "7항목 중 완료 ≥ 4" / K4(c) 소유자 검토 누계 ≤ 15 h [확인: `85_strategy/03_strategy-verdict.md` 3.1, 기준값 미등재]
  - 7항목·에이전트 일수 [추정, `10_idea/fun-audit/04_direction-options.md` 6.1]
  - 포털 약관 (Poki 웹 독점 기본 5년 참고치, 3곳 모두 자사 SDK 광고만) [확인: `30_legal/_summary.md` 결정 15]

## 3. 무료 정적 호스팅 비교

### 3.1 비교표 (열람 2026-12-08)

| 항목 | Cloudflare Pages (무료) | GitHub Pages (무료) | Netlify (Free) |
|---|---|---|---|
| 요금 | 0 USD [확인 H3] | 0 USD (공개 저장소) [추정: 비공개 = 유료 플랜, H2] | 0 USD [확인 H5] |
| 대역폭 | 무제한 (정적 요청 무료·무제한) [확인 H4] | 월 100 GB 소프트 한도 [확인 H1] | 월 300 크레딧 하드 한도, 20 크레딧/GB → 약 15 GB [확인 H5] |
| 빌드·배포 | 월 500회, 동시 1개 [확인 H3] | 시간당 10회 소프트 (Actions 배포 시 미적용), 배포 시간 10분 [확인 H1] | 운영 배포 15 크레딧/회 → 약 20회 [확인 H5] |
| 사이트 크기 | 파일 20,000개, 파일당 25 MiB [확인 H3] | 사이트 ≤ 1 GB [확인 H1] | [미확인] |
| 사용자 지정 도메인 | 프로젝트당 100개 [확인 H3] | 지원 (서브·apex) [확인 H2] | 지원 + SSL [확인 H6] |
| 한도 초과 시 | 정적 = 해당 없음 [확인 H4] | 429 응답 가능 [확인 H1] | **전 사이트 정지** ("Site not available") [확인 H5] |
| 약관상 게임 제한 | [미확인: 이용 약관 미열람] | 게임 금지 조항 없음. 금지 = 상거래 주목적·민감 거래 [확인 H1] | [미확인] |

### 3.2 판정

1) Cloudflare Pages = 1순위 (대역폭 무제한, 한도 초과 정지 없음)
2) GitHub Pages = 예비 (100 GB/월 소프트, 자체 광고 0 → 상거래 주목적 비해당 [추정])
3) Netlify = 제외 (15 GB/월 소진 시 전 사이트 정지)

- 계정 생성 = 소유자 (메인 승인 후, 이 문서 작성 시 가입 0)
- 도메인 = 미구매 → 빌드·배포 현금 0 USD (기준값 도메인 11.81 USD = 예비, 계획 0)
- 역할 = 포트폴리오·거절 분기 예비. Poki 채택 시 웹 독점(참고치 5년) → 공개 자체 호스팅 내림 [추정: 계약서 우선, 7장 R3]
- 공개 URL 게시 = 등급 필증(2027-03-16) 뒤 [추정: 3팀 결정 19 "URL 배포 0" 조건 역산]

## 4. 빌드 파이프라인

### 4.1 흐름도

```mermaid
flowchart LR
    A([소스 변경]) --> B[판 묶음 생성 Python]
    B --> C[전수 재검증·스키마 검사 node]
    C --> D{전부 통과}
    D -->|아니오| A
    D -->|예| E[번들 생성]
    E --> F[포털별 산출물]
    F --> G[압축·크기·통신 검사]
    G --> H([동결·제출])
```

| 단계 | 입력 | 처리 | 출력 | 실패 기준 |
|---|---|---|---|---|
| 1 판 묶음 생성 | 생성 조건·시드 | Python `docs/80_gameplay/tools/gen_core.py`·`gen_boards.py` = 단일 원본 유지 (node 이식 없음, `adr/ADR-L2-02`) | `boards/daily_2027.json`·`campaign_v1.json` | 365판 미만, 출하 조건 미달 |
| 2 재검증·테스트 | 묶음·엔진 | ① node `verifyBoard(board).pass` 365판 전수 (유일해 + 무추측) ② 스키마 검사 `inkboards-v2` (`architecture.md` 4.4) ③ `node --test` | 통과 건수 | `pass = false` ≥ 1, 스키마 위반 ≥ 1, 테스트 실패 ≥ 1 (기준 157 / 0) |
| 3 번들 | ES 모듈·묶음 | 4.2 선택지 N0 (묶음 = JS 모듈로 변환 포함) | `dist/core/index.html` + `app.js` | 외부 요청 ≥ 1 (Poki 금지 [확인 P2]) |
| 4 포털별 산출물 | 공통 번들 + 어댑터 | 어댑터 1개만 주입 (4.3) | `dist/poki` 등 4종 | SDK 2종 이상 혼입 |
| 5 압축·검사 | 산출물 | zip + gzip 크기 측정 (node 내장 zlib) + 통신 문자열 검사 | `*.zip`, 크기·검사 보고 | ① 빌드 총용량 ≥ 10 MB (D13-2) ② `fetch`·`XMLHttpRequest`·`WebSocket`·`RTCPeerConnection` 자체 코드 사용 ≥ 1 (네트워크 기능 0·자체 서버 통신 0, D13-2, 포털 SDK 파일 제외) ③ 초기 gzip > 5 MB (Poki 권장 [확인 P1]) ④ 첫 다운로드 gzip > 500KB = 경고 (`architecture.md` 12.2) |

- 스키마 검사 = 설치 없는 node 수작업 검사기 (필수 필드·`enum`·범위·패턴) [추정: ajv 등 검사기 = 설치 필요 → 제외]
- 생성 시점: 빌드 시 생성 (실행 시 생성 비채택, `adr/ADR-L2-02`) — 1년분 365판 생성 중앙값 36.9초 [확인: `members/spike/spike-generate.txt`] / 실행 시 검증 365판 0.30초
- 10 MB 기준 = 원본(비압축) 총합 (GCRB 구분 기준 단위 [미확인] → 보수적으로 비압축 적용)

### 4.2 번들러 비교 (설치 여부 포함)

| 선택지 | 설치 | 장점 | 단점 | 판정 |
|---|---|---|---|---|
| N0 설치 없음: node 내장 스크립트로 ES 모듈 연결 → `index.html` + `app.js` 1개 | 없음 (node v24.11.1 기존) | 승인 불필요, 외부 요청 0, 지금 측정 가능 | 최소화·트리 셰이킹 없음 (최소화 근사 −29% gzip 미적용 [확인: `members/spike/spike-size.txt`]) | **기본** |
| N1 설치 없음: ES 모듈 직접 배포 (`<script type="module">` 다중 파일) | 없음 | 빌드 단계 0 | 요청 수 ↑, `file://` 실행 불가 [미확인: 포털 iframe 동작 미시험] | 자체 호스팅·E0 전용 |
| N2 벤더 파일 수동 포함 (`vendor/pixi.min.js`) | 다운로드 1건 → 메인 승인 | 엔진 사용 가능 | 다운로드 = 보안 규칙 대상 | PixiJS 1파일만, 반입 승인 시 (`adr/ADR-L2-01`, 요청 2027-01-15) |
| E esbuild | npm 설치 (Windows 단독 바이너리 스크립트 = Unix 전용) [확인 B1] | Go 단일 바이너리, 최소화·번들 | 설치 승인 필요 | 승인 시 대안 1순위 |
| V Vite | npm 설치 [추정] | 개발 서버·운영 빌드 Rolldown [확인 B2] | 의존 다수 [추정], 설치 승인 필요 | 비채택 (단일 HTML 게임에 과함 [추정]) |

- 크기 실측 (N0 단순 연결, 엔진 제외) [확인: 실행 `members/spike/m5_package-size.txt`, node v24.11.1]

| 파일 | 원본(B) | gzip-9(B) | brotli-11(B) |
|---|---:|---:|---:|
| `overpaint-order.html` | 73,269 | 22,136 | 18,996 |
| `overpaint-engine.js` | 30,310 | 9,249 | 8,061 |
| `symbols.js` | 2,445 | 1,359 | 1,148 |
| `daily_2027.json` | 110,036 | 17,382 | 13,817 |
| `campaign_v1.json` | 17,241 | 3,219 | 2,522 |
| 합계 (연결) | 233,301 | 52,176 | 35,137 |

- 원본 233,301 B = D13-2 상한 10 MB의 약 2.3% [계산]
- 엔진 추가 시 (Poki 표기 빈 프로젝트 크기 [확인 P1], 압축 기준 표기 불명 [미확인])
  - Phaser 290 KB → 합계 약 341 KB / PixiJS 130 KB → 약 181 KB
  - 둘 다 Poki 권장 초기 5 MB·전체 8 MB [확인 P1], CG 모바일 초기 20 MB [확인 C1] 이내

### 4.3 포털별 산출물

| 산출물 | SDK 주입 | 광고 | 제출 시점 | 비고 |
|---|---|---|---|---|
| `dist/poki/` | Poki SDK v2 스크립트 1줄 [확인 P3] | `commercialBreak`만 (보상 = 미사용 [추정]) | 동결 2027-02-23 → 제출 2027-03-30 | **동결본 = GCRB 신청본 = 제출본** (D12-8), 외부 요청 0 (SDK 제외) [확인 P2] |
| `dist/crazygames/` | CG SDK v3 [확인 C3] | Basic 출시 = 광고 비활성 [확인 C1] | Poki 거절 시 (G3) | 파일 ≤ 1,500개 [확인 C1] |
| `dist/gd/` | GD HTML5 `main.min.js` [확인 G1] | 프리롤·미드롤 `showAd()` [확인 G1] | Poki 거절 시 (G3) | 승인 최대 2주 [확인 G1] |
| `dist/self/` | 더미 어댑터 (광고 0) | 없음 (자체 AdSense 금지, D2) | 필증 2027-03-16 뒤 | 개인정보 수집 0 |

- 어댑터 = 단일 인터페이스 (초기화·로딩 완료·플레이 시작/정지·전면 광고), 메서드 대응 = `reference-implementations.md` 6장, `architecture.md` 7장
- 빌드 변수 1개 (`PORTAL=poki|cg|gd|self`) → 어댑터 파일 1개만 `app.js` 에 포함
- 포털 SDK 통신 = 포털 서버 통신 (자체 서버 통신 아님) [추정: D13-2 "비네트워크" = 대전 진행 시만, 기준값 4장 GCRB 계수]

## 5. 포털 제출 점검표

- 표기: [확인] = 공식 개발자 문서 열람 (2026-12-08) / 출처 ID = 8장

### 5.1 수치·필수 요구 비교

| 항목 | Poki | CrazyGames | GameDistribution |
|---|---|---|---|
| 초기 다운로드 | 권장 ≤ 5 MB [확인 P1], 요구 문서엔 수치 없음·점진 로딩 권장 [확인 P2] | 데스크톱 ≤ 50 MB, 모바일 홈 ≤ 20 MB [확인 C1] | 공개 수치 없음 [미확인: G1 미기재] |
| 전체 크기 | 권장 ≤ 8 MB [확인 P1] | ≤ 250 MB, 파일 ≤ 1,500개 [확인 C1] | [미확인] |
| 로딩 | 10초 초과 시 이탈 [확인 P2] | 외부 호스팅 시 플레이까지 ≤ 20초 [확인 C1] | SDK = 시작 시 로드 (버튼 뒤 로드 금지) [확인 G1] |
| SDK 필수 호출 | `gameplayStart()` 첫 입력 시, `gameplayStop()` 중단마다, 같은 이벤트 연속 금지, 광고 중 이벤트 금지 [확인 P2] | Full = 플레이 시작/정지 필수, Basic = 연동 시 플레이 시작 필수 [확인 C1] | `GD_OPTIONS.gameId`, `SDK_GAME_PAUSE` = 일시정지+음소거, `SDK_GAME_START` = 재개 [확인 G1] |
| 광고 정책 | 자사 SDK만, 내부 광고 타이머 금지, 광고 중 음소거, `commercialBreak()` = 일시정지 → 복귀 시만 [확인 P2] | SDK 광고만, 미드롤 최대 3분 1회 자동, 재생 시작 시 음소거 [확인 C2]. Basic = 광고 없음 [확인 C1] | `showAd()` = 터치업·마우스업 뒤, 플레이 밖, 빈도 = SDK 제어 [확인 G1]. 자사 SDK만 [확인: 3팀 결정 15] |
| 모바일 | 전 기기, 화면 채움(세로/가로), 16:9 640×360 기준 [확인 P2] | 모바일 지원 시 마우스·키보드·터치 전부, Safari 불량 = Safari 비활성 [확인 C1] | 터치업 규칙만 [확인 G1], 그 밖 [미확인] |
| 연령·등급 | 전 연령 안전 콘텐츠, 도박·폭력 등 제외 [확인 P4], 연령 수치 없음 | PEGI 12 준수 (13세 이상 대상) [확인 C4·C5] | [미확인] |
| 기타 | 시크릿 모드 = localStorage try/catch, 광고 차단기에서도 플레이, 외부 링크 금지·`openExternalLink` 사용, 구매 UI 금지, ESC·스페이스 일시정지 [확인 P2] | 교차 홍보 금지, 앱 스토어 링크 금지 [확인 C5] | 업로드 후 프리롤 1회 시청 → 활성화 [확인 G1] |

### 5.2 제출 전 점검 (포털 공통 → 포털별)

1) 공통: 외부 요청 0 (폰트·자산 내장), 광고 차단기·시크릿 모드 플레이 가능
2) 공통: SDK 1종만 주입, 광고 중 음소거·입력 차단
3) Poki: 첫 입력 = `gameplayStart`, 클리어·메뉴 = `gameplayStop`, 다음 판 진입 = `commercialBreak` 뒤
4) Poki: 640×360 화면 채움, 정적·애니메이션 썸네일 2종 [확인 P2]
5) CG (거절 분기): Basic 출시 = SDK 선택·광고 없음, PEGI 12 문구·교차 홍보 0
6) GD (거절 분기): `gameId` 발급(소유자 계정, G3), 프리롤 시청·최대 2주 승인 대기
7) 등급: 국내 GCRB 필증 2027-03-16 확인 후 제출 (기준값 2장)

## 6. 출시 점검표

- 판정 1차: 동결 2027-02-22 (구현 종료일, 1)~9) 항목) / 판정 2차: 2027-03-22 ~ 2027-03-26 (10)~12) 항목)
- 실패 1건 = 동결·제출 보류 → 메인 보고

1) 기능: 필수 범위 (`work-breakdown.md` 4장) 완료, 365판 묶음 `verifyBoard` 전수 통과 + 스키마 검사 통과
2) 테스트: `node --test` 실패 0 (기준 157 / 0 + 추가분)
3) 용량 (D13-2): 빌드 총용량 < 10 MB (비압축 원본 합계, 4.1 5단계 ①)
4) 통신 (D13-2): 대전·실시간 네트워크 기능 0, 자체 서버 통신 0 (4.1 5단계 ②, 포털 SDK만 허용)
5) 성능 예산: 초기 다운로드 gzip ≤ 0.5 MB (내부 목표 [추정], Poki 권장 5 MB의 10%), 첫 상호작용 ≤ 3초 저사양 Android [추정: 측정 = `work-breakdown.md` I07]
6) 360px: 폭 360px 세로에서 판 전체·버튼 표시, 가로 스크롤 0 (Poki 640×360 가로 겸용)
7) 오프라인: 첫 로드 후 네트워크 차단 → 데일리 판·저장 동작 (판 묶음 내장, 외부 요청 0)
8) 저장·개인정보 0: localStorage 실패(시크릿 모드) try/catch [확인 P2], 계정·이름·이메일 입력 0, 자체 분석·자체 광고 0 (기준값 6장 개인정보)
9) 광고: 자체 광고 코드 0, 포털 SDK 광고만, 비개인화 기본 [3팀 결정 7]
10) 등급: GCRB 필증 2027-03-16 수령 확인 + 필증 신청 빌드 sha256 = 제출 빌드 sha256 일치 (제출본 = 동결본, D12-8)
11) 포털: 5.2 점검 1)~4) 통과, 썸네일 2종 준비
12) E0 1차: 2027-02-23 ~ 03-09 결과 수령 (동결본 사용), 결과로 인한 코드 변경 0 (변경 시 재신청 여부 = 7장 R2)

- 자동 검사 대응: 1)·2)·3)·4) = `test-strategy.md` 4장·6.3 / 6) = 5.2 V1 / 8) = 6.2 T3·T5

## 7. 위험·미확인

| ID | 내용 | 영향 | 처리 |
|---|---|---|---|
| R2 | 동결 뒤 빌드 변경 허용 범위 (버그 수정·E0 1차 반영·CG/GD 어댑터 교체) | 재신청 여부 | [미확인] → U-22 GCRB 질의에 질문 추가 |
| R3 | Poki 웹 독점 (참고치 5년) ↔ 자체 호스팅 공개본 | 계약 위반 위험 | Poki 채택 시 공개 자체 호스팅 내림 [추정] |
| R4 | 엔진 파일 반입 = 다운로드, esbuild = 설치 | PixiJS·최소화 미사용 | Canvas 2D·N0 기본 경로 유지 |
| R5 | Cloudflare·Netlify 이용 약관 게임 조항 | 호스팅 선택 | [미확인] → 계정 생성 전 약관 열람 |
| R6 | GD 크기·모바일·연령 요구 | 거절 분기 산출물 | [미확인] → G3 제출 전 확인 |
| R9 | 10MB 기준 단위 (비압축/압축) | 등급 구분 | [미확인] → 비압축 적용 (현재 0.23MB) |
| R10 | 포털 SDK 통신 ↔ "비네트워크" 해석 | 등급분류 구분 | 3팀 확인 (`architecture.md` 13장 R10) |

## 8. 출처 목록 (열람 2026-12-08)

| ID | 내용 | URL |
|---|---|---|
| H1 | GitHub Pages 한도·금지 용도 | https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits |
| H2 | GitHub Pages 사용자 지정 도메인 | https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/about-custom-domains-and-github-pages |
| H3 | Cloudflare Pages 한도 | https://developers.cloudflare.com/pages/platform/limits/ |
| H4 | Cloudflare Pages 정적 요청 무료·무제한 | https://developers.cloudflare.com/pages/functions/pricing/ |
| H5 | Netlify 크레딧 플랜·소진 시 정지 | https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/credit-based-pricing-plans/ , https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/how-credits-work/ |
| H6 | Netlify 요금표 | https://www.netlify.com/pricing/ |
| P1 | Poki 웹 게임 엔진 가이드 (5 MB/8 MB, 엔진 크기) | https://developers.poki.com/guide/web-game-engines |
| P2 | Poki 요구사항 | https://developers.poki.com/guide/requirements-quality |
| P3 | Poki HTML5 SDK | https://developers.poki.com/guide/sdk-html5 |
| P4 | Poki 콘텐츠·플레이어 안전 | https://developers.poki.com/guide/content-player-safety |
| C1 | CrazyGames 기술 요구사항 | https://docs.crazygames.com/requirements/technical/ |
| C2 | CrazyGames 광고 요구사항 | https://docs.crazygames.com/requirements/ads/ |
| C3 | CrazyGames SDK 소개 | https://docs.crazygames.com/sdk/intro/ |
| C4 | CrazyGames 요구사항 개요 (Basic·Full, PEGI 12) | https://docs.crazygames.com/requirements/intro/ |
| C5 | CrazyGames 게임플레이 요구사항 | https://docs.crazygames.com/requirements/gameplay/ |
| G1 | GameDistribution SDK 구현 위키 | https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation |
| B1 | esbuild 설치 | https://esbuild.github.io/getting-started/ |
| B2 | Vite 운영 번들러 | https://vite.dev/guide/why |

- 내부: `baseline-values.md`, `commander-decisions.md` D6, `85_strategy/03_strategy-verdict.md` 3.1·4장, `30_legal/_summary.md`, `fun-audit/04_direction-options.md` 6.1, `lead-2/members/m2_stack-and-spike.md` 6장 (ADR-L2-02), `lead-2/members/m3_architecture.md` 4.4·7장, `lead-2/members/m1_reference-implementations.md` 4장, `spike/spike-size.txt`·`spike-generate.txt`·`m5_package-size.txt`
