# 덧칠 순서+ 빌드·배포·포털 제출 (6부서 통합 설계 본문)

> 구분: **통합 본문 (기준안 = 2안 재판정)** / 보완본 `docs/60_engineering/adopted/build-and-deploy-addendum.md` 함께 적용, 충돌 시 보완본 우선 ※ 예외: 형·시그니처 = `architecture.md` 2.5 우선 (`docs/60_engineering/_adoption.md` 2장)
> 검수 1회차 보완 (Q10·Q7·Q12): 포털 SDK 허용 목록 = **B5 예외만 (V10 = 팩 검사, 예외 없음)**, 모듈 결합 = IIFE 방식 + X6·X7, 동결본 범위 = MD5 (구 M5), Poki 업로드 = Inspector [확인], 대역폭 = 판정 제외, 42,737 B → 29,372 B
> 검수 2회차 보완 (Q4·Q10): 3.1 #6 셸 CSP meta 예외 행·#3 계수식, 6.1 GD = 플레이 신호 없음·업로드 필수, 6.2 Poki 사전 광고 원문 정정, R3 = M1~M18, R13 = SDK #4 (+ 안 A 시 CG·GD 계정)·호스팅 = G3, U4 해소 시점, 1장 형 제거 후퇴 h = C-01
> 검수 3회차 정정 (2026-12-08): Q10 ① B5 예외 = 처리방침 URL 1건 추가·3.1 계수식·R16 갱신 ② 처리방침 = 문구 표시 확정·3팀 확인 U10 ③ R12 = 파일별 sha256 대조 ④ 머리 허용 목록 1/3출처·3장 제목·5장 용도 ⑤ 1장 Python 행·2장 문장·ExperimentalWarning 규칙 / Q4 수수료 [미확인: U-22]·승인 #4 미취득 = 전 포털 제출 불가·R14 CSP 위반 0 / Q14 메인 결정 기호 M5 → MD5 (시험 ID M1~M18 유지)

> 결론: node 내장 모듈 + 기존 Python (2단계 생성) 만 쓰는 빌드 7단계 (구 "node 내장 모듈만") (모듈 IIFE 결합 → 단일 HTML) → 동결본 1개(sha256, 포함 어댑터 = MD5, 권고 B = poki·mock) → 등급분류 신청·E0 1차·Poki 제출 공용, 상한 검사 B1~B9
> 호스팅: **G2 없음 (계정 0)**, G3 필요 시 Cloudflare Pages 1순위 (보완본 1장) / 외부 주소 = **허용 목록 = 안 B 1출처 / 안 A 3출처** (어댑터 파일 한정) + 처리방침 URL 1건 (설정 화면 파일) 외 0 (구 "포털 SDK 허용 목록 3출처")
> 대상: 8팀·소유자·메인 / 원자료: `members/05_test-and-release.md` 7~11장 / 외부 행위(계정·제출·원격 SDK) = 메인 → 사용자 승인

## 목차

1. 빌드 도구 확인
2. 빌드 파이프라인
3. 크기·내용 상한 (빌드 7단계 중 6단계, 검사 B1~B9)
4. 동결본·포털 선택
5. 무료 정적 호스팅 비교
6. 포털 제출 체크리스트
7. 릴리스 체크리스트·일정
8. 미확인·위험·보안 기록
- 부록. 출처

## 1. 빌드 도구 확인 [확인: 실행 2026-12-08, node v24.11.1]

| 항목 | 결과 | 영향 |
|---|---|---|
| `node t.ts` | 실행 성공 | 빌드·테스트 스크립트 TS 직접 실행 |
| `node --test a.test.ts` | pass 1 | `.test.ts` 가능 |
| `stripTypeScriptTypes` | 존재, `enum` 오류 | 번들 형 제거 = 내장, `enum` 금지 |
| `tsc` | PATH 없음 | 형 검사 = 설치 필요 → 승인 전 생략 |
| `python --version` (검수 3회차 추가) | Python 3.12.10 [확인: 실행 2026-12-08] | 2단계 생성기 (`tools/gen/`, 표준 라이브러리만) = 기존 설치분 사용, 추가 설치 0 |

- 형 제거 ≠ 형 검사 (node 는 형 오류 무시) [확인: 실행]
- ExperimentalWarning 처리 규칙 (검수 3회차 확정): 빌드·테스트 node 호출 = `node --disable-warning=ExperimentalWarning` 고정 → `stripTypeScriptTypes` 경고 1줄 억제, 그 밖 경고 = 그대로 출력·빌드 기록 보존 [확인: 실행 2026-12-08 node v24.11.1, 옵션 없음 = 경고 1줄 / 옵션 있음 = 0줄]
- 형 검사 선택: ① 승인 시 `typescript` 개발 의존성 1개 ② 미승인 시 생략 + L1 확대 → 메인 결정 [미확인]
- `stripTypeScriptTypes` 후퇴 (검수 2회차): 실험 기능 제거·경고 → 오류 전환 시 **`.ts` → JS + JSDoc 전환 = C-01 안 +3 h [추정]** (전환 판정 = C-01 첫 빌드, 2027-02-01), 후퇴 시 C-01 7 → 10 h·임계 경로 +3 h → 지연 표 (보완본 2.2) 1행 하향 적용

## 2. 빌드 파이프라인

```mermaid
flowchart TD
    A([build]) --> B{1 형 검사}
    B -->|오류| Z([중단])
    B -->|승인 전 생략 / 통과| C{2 사양·시드 변경}
    C -->|예| D[Python 생성 → packs.lock 갱신]
    C -->|아니오| E[3 팩 검증 V1~V10]
    D --> E
    E -->|위반| Z
    E -->|통과| F[4 테스트 L1·L3·L5 + V-a·V-b]
    F -->|실패| Z
    F -->|통과| G[5 번들: 형 제거 → 모듈 IIFE 결합 X6·X7 → index.html 인라인]
    G --> H{6 상한 B1~B9}
    H -->|초과| Z
    H -->|통과| I([7 dist + SHA256SUMS + 빌드 기록])
```

- 1~7 = node 내장 (`fs`·`zlib`·`crypto`·`module`·`test`) + 기존 Python (2단계 생성, 1장 Python 행), 설치 0 (1단계 승인 시 예외) (구 "node 내장 … 만")
- 외부 번들러 없음 → 2.1 모듈 IIFE 결합

### 2.1 모듈 결합 방식 (검수 1회차 확정)

| 안 | 방식 | 판정 | 사유 |
|---|---|:---:|---|
| ① 모듈별 IIFE 래핑 + 모듈 표 `__m` | import → `const {a} = __m["x"]`, export → IIFE 반환 객체, 위상 정렬 순서로 연결 → 바깥 IIFE 1개 | **채택** | 모듈 범위 분리 → 최상위 이름 충돌 0, 단일 `<script>` 인라인 = CSP 해시 1개 |
| ② 다중 `<script type="module">` 인라인 | 모듈마다 인라인 태그 | 기각 | 인라인 모듈은 URL 없음 → 서로 import 불가 (import map + data: URL 필요) [추정] |
| ③ 단순 이어붙이기 (구 초안) | 형 제거 후 파일 연결 | 기각 | import/export 문 잔존 = 문법 오류, 최상위 이름 충돌 [확인: 검수 R4 지적] |

1) 허용 문법 (X6, 빌드 중단): 이름 있는 `import {…} from './x.ts'`·`import * as N`·`export function/const/let/class`·`export {a as b}` 만
2) 금지: `export default`·default import·`export *`·동적 `import()`·`import.meta`·부수효과 전용 import
3) 결합 후 검사 (X7, 빌드 중단): 줄 머리 `import`·`export` 잔존 0, 순환 의존 0
4) `import type` = 형 제거로 사라짐 → 의존 간선 0

- 스케치 실행 [확인: 실행 2026-12-08 node v24.11.1]: `node docs/60_engineering/lead-1/spike/bundle-iife-sketch.cjs` → 3모듈 결합 963 B, `paint` 결과 `"RRR."` PASS, 같은 최상위 이름 2개 충돌 0, 금지 문법 2건 검출, 순환 `p → q → p` 검출 (원문 `spike/out-bundle-iife-sketch.txt`)
- 한계: 정규식 치환 = 허용 문법 고정 전제 → X6 이 먼저 걸러냄, 문자열 안 `import` 글자 = X7 오탐 가능 [추정] → 줄 머리 기준
- 빌드 기록 = node 버전·시각·커밋

## 3. 크기·내용 상한 (빌드 7단계 중 6단계, 검사 B1~B9) (검수 3회차: 구 "(6단계)")

| # | 검사 | 상한 | 근거 |
|:---:|---|---:|---|
| B1 | 초기 다운로드 gzip | ≤ 100 KB [제안] | 코어+팩 실측 29,372 B [확인: 실행 팀장 스파이크], 프로토타입 HTML 22,136 B [확인: 실행] |
| B2 | 전체 원본 | ≤ 1 MB [제안] | Poki 초기 5 MB·전체 8 MB, CG 50 MB·모바일 홈 20 MB [확인] |
| B3 | 파일 수 | ≤ 20 [제안] | CG 1,500, Cloudflare Pages 20,000 [확인] |
| B4 | 단일 파일 | ≤ 25 MiB | Cloudflare Pages [확인] |
| B5 | 외부 주소 | 0 (http·`//`·웹 글꼴·import), **예외 = 3.1 허용 목록 (SDK 안 B 1출처 / 안 A 3출처, `src/ports/portal/<id>.ts` 파일 안) + 셸 CSP meta origin (3.1 #6) + 처리방침 URL 1건 (3.1 #7)** | Poki 외부 요청 차단 [확인], H2 재사용 |
| B6 | 디버그 경로 | `?debug=1`·시험 버튼·`console.log` 0 | Poki 디버그 제거 [확인] |

- B1 = `architecture.md` 6장 예산과 같은 값 (m5 U8 충돌 해소)
- B7~B9 = 보완본 2장 (D13 < 10 MB·자체 네트워크 API 0·`eval` 0), 릴리스 R5 = B1~B9

### 3.1 B5 예외: 포털 SDK 허용 목록 (검수 1회차 신설, 2회차 "V10 예외" 표기 삭제)

| 어댑터 파일 | 허용 출처 (정확히 일치) | 근거 | 동결본 활성 |
|---|---|---|:---:|
| `src/ports/portal/poki.ts` | `https://game-cdn.poki.com/scripts/v2/poki-sdk.js` | ADR-004 P1 [확인: 2026-12-08] | 안 A·B |
| `src/ports/portal/cg.ts` | `https://sdk.crazygames.com/crazygames-sdk-v3.js` | ADR-004 C1 [확인: 2026-12-08] | 안 A |
| `src/ports/portal/gd.ts` | `https://html5.api.gamedistribution.com/main.min.js` | ADR-004 G1 [확인: 2026-12-08] | 안 A |
| 설정 화면 1곳 = `src/ports/render/settings.ts` [제안] (검수 3회차 추가) | 처리방침 URL 1건 (값 = 3팀 게시 URL [미확인: 미정]) | `architecture.md` 8.2 611행 "외부 링크 = 처리방침 1개만", 법률 조건 ② (ADR-004 4장) | 안 A·B |

1) 검사 단위 = 결합 전 원본 파일별 (B5 = 빌드 6단계) / V10 = 팩 검증 = 팩 파일 → **예외 없음** (이 표 = B5 예외만)
2) 허용 = 위 표의 해당 파일에서 해당 출처 문자열 1개만, 다른 파일·다른 출처 = 빌드 중단
3) 결합 후 산출물 계수식 (검수 2회차, 3회차 갱신): 전체 URL 일치 = N건 (어댑터 파일) **+ 1건 (처리방침, 설정 화면 파일)** + origin (`https://<호스트>`) = 2N건 (CSP meta `script-src`·`connect-src`), 그 밖 `http(s)://`·`//` = 0 / N = 동결본 포함 어댑터 수 (안 B = 1, 안 A = 3) → 합계 = 3N + 1 (안 B = 4, 안 A = 10) [계산] (구 "N건 + 2N건")
4) 주입 = 셸이 판별 뒤 `<script src>` 1개 (승인 #4 전 = mock 고정, 주입 0)
5) CSP `script-src`·`connect-src` = 같은 출처 (보완본 2.2)
6) **셸 CSP meta 예외 행** (검수 2회차 신설): 파일 `src/shell/index.html` `<meta http-equiv="Content-Security-Policy">` 안만, 값 = 위 표 SDK 출처의 origin, 개수 = 지시어 2개 × N
7) **처리방침 URL 행** (검수 3회차 신설): 설정 화면 파일 1곳 안 문자열 1개만, `openExternalLink` 인자 (true 포털) / 문구 표시 (false 포털, ADR-004 4장 확정) 공용, CSP origin 추가 0 (탐색 = `connect-src`·`script-src` 대상 아님 [추정])

## 4. 동결본·포털 선택

- 동결본 = 단일 번들 1개, 실행 시 판별 (ADR-004 6장 자기 출처 우선)
- 포함 어댑터 = 메인 결정 MD5 (기한 2027-01-04): **권고 안 B = poki·mock** / 안 A = poki·cg·gd·mock
- 근거: 제출본 = 동결본 (D12-8), 등급분류 신청본 = 제출본 증빙
- 안 B 거절 분기: C-12 CG·GD 어댑터 + C-19 재동결 → GCRB 재신청 또는 내용수정 신고 (3팀 U-22 질의, [미확인])
- Poki 업로드 경로 = Poki Inspector (`https://inspector.poki.dev/`) 업로드·시험 → 심사 요청 [확인: https://developers.poki.com/guide/sdk-html5 열람 2026-12-08]
- Inspector 업로드·원격 SDK 로드 = 승인 #4 범위 (D-06 요청서 명기), 미승인 = **전 포털 제출 불가, 가능 산출물 = mock 빌드** (구 "Poki 제출 불가", ADR-004 8.2 #1) → 메인 결정

```mermaid
flowchart LR
    A([2027-02-22 구현 종료]) --> B[2027-02-23 동결 sha256]
    B --> C[GCRB 신청 = 동결본]
    B --> D[E0 1차 = 동결본]
    C --> E{2027-03-16 필증}
    E -->|발급| F[제출 zip sha256 = 동결본]
    E -->|지연| G([Poki 제출 보류 → 메인])
    F --> H([2027-03-30 Poki 제출])
```

1) 동결 시 `SHA256SUMS` → 3팀·메인 전달
2) 동결 후 코드 변경 0 (D12-8), 불가피 시 재신청 여부 = 3팀 [미확인]
3) 필증 번호 표시 위치 = 3팀 [미확인]
4) 수수료 = [미확인: U-22] 목표 기타 구분 33,000~49,500원 (VAT 포함, D13-2) / PC·온라인 구분 시 540,000~1,080,000원 (기준값 3장) · 396,000~594,000원 VAT 포함 (기준값 6장) [확인: 열람 `docs/00_foundation/baseline-values.md`, D10 단일 원본 인용] (구 "≤ 90,000원"), 상한 90,000원 (D8), U-22 확인 기한 2027-01-31, 초과 시 G2 지출 금지 (D12-6)

## 5. 무료 정적 호스팅 비교

> 용도: **G3 이후 보조** (구 "E0 1차 URL·보조" → G2 = 호스팅 없음·E0 1차 = 동결본 대면, 보완본 1장). 포털 출시본 = 포털 호스팅. 계정 생성 = 승인 사항

| 항목 | Cloudflare Pages | GitHub Pages | Netlify Free |
|---|---|---|---|
| 비용 | 0 USD | 0 USD | 0 USD |
| 대역폭 (판정 제외) | 무제한 [미확인: 검색 요약] | 월 100 GB 소프트 [확인] | 월 300 크레딧 → 최대 15 GB [계산] |
| 용량 | 파일 20,000, 파일당 25 MiB | 사이트 1 GB | [미확인] |
| 배포 | 월 500회 | 시간당 10회 소프트 | 1회 = 15 크레딧 |
| 상업 이용 | [미확인] | 사업·SaaS 무료 호스팅 불허 | [미확인] |
| 확인 | 한도 문서 [확인] | 한도 문서 [확인] | 크레딧 문서 [확인] |

1) 1순위 [제안]: Cloudflare Pages (근거 = 파일 20,000·25 MiB·배포 월 500회 [확인], 대역폭 = 판정 근거 제외)
2) 2순위 [제안]: GitHub Pages (E0 시험 한정, 광고 수익 페이지 미사용)
3) 제외: Netlify (크레딧 문서 [확인]: 배포 1회 = 15 크레딧, 월 300 크레딧 → 배포 20회 상한)
- 적용 시점 = G3 (G2 호스팅 없음, 보완본 1장)

- 초기 다운로드 29,372 B (코어+팩 실측, 6장 B1) 기준 100 GB(10⁹ B 가정) = 약 340만 회 [계산] → E0 규모 영향 0 / 구 42,737 B = 구 묶음 합(members/05 302행) → 폐기
- 현금 영향 0 (도메인 11.81 USD/년 별도, `baseline-values.md` 3장)

## 6. 포털 제출 체크리스트

### 6.1 기술·파일

| 항목 | Poki | CrazyGames | GameDistribution | 우리 값 |
|---|---|---|---|---|
| 초기 다운로드 | ≤ 5 MB, 전체 8 MB [확인] | ≤ 50 MB, 모바일 홈 ≤ 20 MB [확인] | [미확인] | ≤ 100 KB gzip |
| 파일 수 | - | 1,500개, 250 MB [확인] | [미확인] | ≤ 20 |
| 외부 요청·호스팅 | 기본 차단 [확인] | 상대 경로만 [확인] | **GD 서버 업로드 필수** ("you will need to upload your game first" [확인: G1 재열람 2026-12-08]), 구 "자체 호스팅 시 `GD_SDK_REFERRER_URL`" = 현 wiki 원문 없음 → 삭제 | 0, 포털 SDK = 3.1 허용 목록 (B5) |
| 기기 | 데스크톱·모바일·태블릿, 16:9 [확인] | 데스크톱 가로 필수 [확인] | [미확인] | V-b 5해상도 |
| 저장 | try/catch [확인] | Data 모듈 [확인] | [미확인] | M12 |
| 스크롤·선택 | 부모 스크롤 방지 [확인] | `user-select: none` [확인] | [미확인] | V-b 추가 |
| SDK 이벤트 | `gameLoadingFinished`·`gameplayStart/Stop` [확인] | Full Launch `gameplayStart/Stop` [확인] | **플레이 신호 없음**, 광고 신호 = `SDK_GAME_PAUSE`(시작)·`SDK_GAME_START`(끝) → `onPause` [확인: G1] | M1~M4 |

### 6.2 광고 지점

| 지점 | 허용 | 근거 |
|---|:---:|---|
| 클리어 → 다음 판 전 | 예 | Poki·CG·GD [확인] |
| 첫 판 시작 (사전 광고) | 아니오 (E4) | GD = 업로드 화면 사전 광고로 활성화 [확인: G1] / Poki = 첫 플레이 **이후** 매 `gameplayStart` 전 `commercialBreak` 권장 ("Throughout the rest of your game") [확인: P1 재열람 2026-12-08] → 재도전·메뉴 경로 = ADR-004 8장 #10 |
| 판 진행 중 | 아니오 | 3사 [확인] |
| 메뉴·설정·판 선택 | 아니오 | Poki·CG [확인] |
| 보상 광고 | 조건부 | Poki 일반 버튼 병기·🎬 표시 [확인], CG 진행 화면 금지 [확인], GD 플래그 [미확인] |
| 배너 | 미사용 [제안] | CG 진행 중 금지 [확인] |

### 6.3 썸네일·영상·문구

| 자산 | Poki | CrazyGames | GameDistribution |
|---|---|---|---|
| 정지 썸네일 | 정사각 ≥ 628×628 [확인] | 1920×1080·800×1200·800×800 [확인] | 512×512 등 [미확인: 비공식] |
| 영상 | 정사각 ≥ 1080, 4~6초, ≥ 50 fps, mp4, 무음, ≤ 100 MB [확인] | 15~20초, ≤ 50 MB, 16:9·2:3 1080p, 무음 [확인] | [미확인] |
| 설명·조작법 | [미확인] | 제출 [확인] | [미확인] |
| 연령 | [미확인] | PEGI 12 준수 [확인] | [미확인] |

- 자산 = 4부서 (`free-asset-production`), 기한 2027-02-15, 촬영 대상 = 동결본

## 7. 릴리스 체크리스트·일정

| 날짜 | 행위 | 주체 |
|---|---|---|
| 2027-01-04 | 6부서 사양 완료 | 6부서 |
| E0-0 + IP-08 다음 날 | TDD 착수 | 8팀 |
| 2027-02-15 | 4·5부서 최종 화면·자산 → V-a 기준 확정 | 4·5부서 |
| 2027-02-22 | 구현 종료·후보 빌드 | 8팀 |
| 2027-02-23 | 동결 + GCRB 신청 + E0 1차 | 8팀·소유자 |
| 2027-03-09 | E0 1차 종료 | 1팀·소유자 |
| 2027-03-16 | 필증 | GCRB |
| 2027-03-30 | Poki 제출 | 소유자 (메인 승인) |

| # | 항목 (R1~R10 동결 전 / R11~R16 제출 전) | 기준 |
|:---:|---|---|
| R1 | 전체 테스트 | fail 0, 출력 원문 첨부 |
| R2 | 팩 검증 | V1~V10 위반 0, 손 검수 44판 |
| R3 | 포털 mock | 시험 M1~M18 × (메인 결정 MD5 포함 어댑터 + mock) 통과 |
| R4 | 화면 | V-a·V-b 통과, V-c 5화면 첨부 |
| R5 | 크기·내용 | B1~B9 |
| R6 | 정리 | 외부 주소 = 허용 목록만 (B5), debug 0 |
| R7 | 저장 | 시크릿 모드 진행 |
| R8 | 광고 차단 | 진행 가능, 자체 안내 0 |
| R9 | 동결 기록 | `SHA256SUMS`·node 버전·커밋 전달 |
| R10 | 검수 | 검수팀 5인 합의 |
| R11 | 필증 | 2027-03-16 발급 |
| R12 | 제출본 대조 | zip 해제 후 파일별 sha256 = 동결 `SHA256SUMS` 전 행 일치 (행 수 같음, 추가 파일 0) (구 "zip sha256 = 동결본": 컨테이너 해시 ≠ 파일 해시) |
| R13 | 승인 | SDK #4 (+ 안 A 시 CG·GD 계정) 기록, 호스팅 계정 = G3 (보완본 1장) |
| R14 | 실연동 | Poki Inspector 업로드·시험 [확인: 경로 P1], 판별 3값 기록 2027-02-15 (O-08), 콘솔 CSP 위반 `script-src` 0·`connect-src` 0 (검수 3회차, ADR-004 6장), 승인 #4 범위 |
| R15 | 자산 | 6.3 규격 |
| R16 | 비용·예외 | ≤ 80.15 USD, 외부 주소 예외 = B5 만 = SDK N출처 + CSP origin 2N + 처리방침 1 (3.1 #3 계수식 3N + 1, V10 예외 0) 재확인 |

## 8. 미확인·위험·보안 기록

| # | 미확인 | 해소 |
|:---:|---|---|
| U1 | tsc 설치 승인 | 메인 → 사용자 |
| U3 | V-c 캡처 실행 방법 | 8팀 재시도, 실패 시 수동 |
| U4 | GD 공식 요건 (크기·기기·저장·스크롤) | GD 업로드 필수 (G1) → 계정 승인 후: 안 B = G3 (Poki 거절 확정 시), 안 A = MD5 확정 후 2027-01-31 |
| U5 | Cloudflare 무제한 대역폭 1차 출처 | 가격 페이지 재열람 |
| U6 | 동결 후 변경 재신청·필증 표시 | 3팀 |
| U7 | 보상 광고 사용 | 1팀·5부서 |
| U9 | 포털 판별 실환경 값 | 2027-02-15 Inspector (안 B = 비로컬 → poki, 영향 0) |
| U10 | 법률 조건 ② (처리방침) ↔ false 포털 "숨김 대신 문구 표시" 정합 (검수 3회차) | 3팀 확인 대기, 처리방침 게시 URL 확정 포함 |

- 해소됨: U2 생성기 언어 = Python (ADR-002), U8 B1 ↔ 예산 = 100 KB 통일

| 위험 | 대응 |
|---|---|
| 형 검사 없이 출하 | L1 확대, U1 조기 결정 |
| 필증 지연 | 4장 분기 → 메인 |
| SDK 승인 미취득 | **전 포털 제출 불가, 가능 산출물 = mock 빌드** (구 "Poki 제출 불가") → 메인 결정 기한 2027-01-04 (ADR-004 8.2 #1) |

- 보안: 설치·다운로드·계정·커넥터 0, 실행 = `node --test`·스파이크·로컬 Edge 헤드리스 1회(외부 접속 없음), 웹 = 읽기만

## 부록. 출처 (열람 2026-12-08)

| 대상 | URL | 확인 |
|---|---|:---:|
| Poki 요건 | https://developers.poki.com/guide/requirements-quality | [확인] |
| Poki 크기 | https://developers.poki.com/guide/web-game-engines | [확인] |
| Poki SDK·Inspector | https://developers.poki.com/guide/sdk-html5 | [확인: 2026-12-08 재열람] |
| Poki 썸네일 | https://developers.poki.com/guide/thumbnail | [확인] |
| Poki 영상 | https://developers.poki.com/guide/your-game-page | [확인] |
| CG 기술 | https://docs.crazygames.com/requirements/technical/ | [확인] |
| CG 광고 | https://docs.crazygames.com/requirements/ads/ | [확인] |
| CG 표지 | https://docs.crazygames.com/requirements/game-covers/ | [확인] |
| CG 개요 | https://docs.crazygames.com/requirements/intro/ | [확인] |
| GD SDK | https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation | [확인] |
| GD 썸네일 | https://ulisesfreitas.itch.io/template-for-gamedistribution-assets | [미확인] |
| Cloudflare 한도 | https://developers.cloudflare.com/pages/platform/limits/ | [확인] |
| Cloudflare 대역폭 | https://www.cloudflare.com/developer-platform/pages/ | [미확인] |
| GitHub Pages | https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits | [확인] |
| Netlify | https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/credit-based-pricing-plans/ · https://www.netlify.com/pricing/ | [확인] |

- [확인] = 공식 문서 열람 (가져오기 도구 경유, 수치·조항만 인용) / 검색 결과 요약만 = [미확인: 검색 요약] (검수 Q14 정정)
