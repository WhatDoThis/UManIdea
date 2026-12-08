# 덧칠 순서+ 주요 결정 ADR 6건 (6부서 팀장 1 · m3)

> 결론: 스택 = vanilla TS + Canvas 2D (런타임 의존성 0) / 생성 = 빌드 시 / InkGrid 코어 = **미재사용** (설계 참고만) / 포털 = 단일 `PortalAdapter` + 4어댑터 / 테스트 = `node:test` + 157 테스트 이식 / 오디오 = Web Audio 합성 (파일 0)
> 독자: 6부서 팀장 1·부서장, 8팀(구현 단일 주체), 검수팀. 채점 대상 = 체크리스트 D1~D4, C1~C4
> 상태: 전 ADR **제안** (승인 = 메인). 코드 구현 착수 = E0-0 통과 후 (`baseline-values.md` 1장 "구현 착수 조건", D6)

- 작성: m3-adr-author, 2026-12-08 / 기준 원본: `docs/00_foundation/baseline-values.md` (D1~D11)
- 표기: `[확인: 열람]` 파일·페이지 직접 확인 / `[확인: 실행]` 이번 작업에서 직접 실행 / `[미확인]` 추정·미열람·비공식 자료
- 약어: ADR(아키텍처 결정 기록) / SDK(포털 연동 코드) / CG(CrazyGames) / GD(GameDistribution) / KMP(Kotlin Multiplatform) / gzip(전송 압축 크기)

## 목차

0. 기준값 인용표 · 공통 템플릿
1. ADR-001 스택
2. ADR-002 생성기 위치
3. ADR-003 InkGrid 코어 재사용
4. ADR-004 포털 SDK 추상화
5. ADR-005 테스트
6. ADR-006 오디오
7. 결정 간 연결 · 미확인 목록
8. 보안 준수 기록 · 자체 점검

## 0. 기준값 인용표 · 공통 템플릿

### 0.1 이 문서가 쓰는 기준값 (`baseline-values.md` 키 그대로)

| 키 | 값 | 이 문서 사용처 |
|---|---|---|
| 사업 모델 (D2) | 웹 포털 수익 배분, Poki → 거절 시 CG + GD. 앱·iOS 보류 | ADR-001 앱 전환 열, ADR-004 |
| 게임 (D4) | 덧칠 순서+ 잠정 채택 | 전 ADR |
| 색 규칙 | 색당 위치 1개 유지 | ADR-003 |
| 구현 착수 조건 (D6) | E0-0 (외부 6명) 통과 후. 기획 문서·샘플은 즉시 | 전 ADR 상태 |
| 일정 G2 | 2027-01-04 ~ 2027-03-29, 소유자 40 h | ADR-001 학습 비용 |
| 일정 합계 | 88 h, 최종 판정 2027-08-31 | 7장 |
| Poki 제출일 / 등급분류 필증 | 2027-03-30 / 2027-03-16 | ADR-004 |
| 현금 상한 (D8) | ≤ 80.15 USD (2027-08-31까지) | ADR-001·002 (유료 도구·서버 0) |
| 생성 조건 | 월·화 5×5·방울 5, 월~목 need ≥ 1, 금~일 결정적 1회 + 찍기 ≥ 3 | ADR-002 |
| 8팀 테스트 | 157 통과 / 0 실패 | ADR-003·005 |

- 기준값 충돌: 0건 (이 문서는 위 값을 바꾸지 않음)
- 다른 팀 문서 수치 = 원자료 파일 경로로만 인용 (D10: 팀 간 수치 직접 인용 대신 원자료·기준값 키)

### 0.2 공통 템플릿 (`references/templates.md` 3장 확장)

| 절 | 내용 |
|---|---|
| 상태 · 날짜 | 제안 / 승인 / 폐기, YYYY-MM-DD |
| 맥락 | 결정이 필요한 이유, 제약 |
| 선택지 비교표 | 2개 이상, 속성 열 (번들·학습 비용·의존성·앱 전환 등) |
| 결정 | 1줄 결정 + 조건 |
| 결과 | 결정 뒤 생기는 구조·작업 |
| 대가 · 위험 | 잃는 것, 위험, 대응 |
| 근거 출처 | 파일·URL, 확인 수준 |

## 1. ADR-001 스택

- 상태: 제안 · 2026-12-08

### 1.1 맥락

- 대상 = 웹 포털 (D2), 360px 저사양 Android 브라우저 포함
- 프로토타입 = 단일 HTML + 순수 JS 엔진, 외부 라이브러리 0 [확인: 열람 `docs/80_gameplay/prototypes/overpaint-order.html` 1,497줄]
- 현행 동결본 크기 = 원본 73,269 B / gzip 22,136 B (엔진·화면·연출 전부 포함) [확인: 실행 node `zlib.gzipSync` level 9, 2026-12-08]
- 제약: 설치·다운로드 금지 (CLAUDE.md 4장), 현금 ≤ 80.15 USD (D8), G2 소유자 40 h

### 1.2 선택지 비교표

| 속성 | A. vanilla TS + Canvas 2D | B. Phaser | C. PixiJS | D. KMP JS/Wasm | E. Godot 웹 |
|---|---|---|---|---|---|
| 런타임 번들 (min / gzip) | 엔진 30,310 / 9,249 B (현 JS 기준) [확인: 실행] | 1,375,080 / 356,203 B (v4.2.1) [확인: 열람 bundlephobia] | 995,155 / 282,430 B (v8.23.0) [확인: 열람 bundlephobia] | wasm 약 1.5 MB, gzip 약 342 KB (hello world) [미확인: 커뮤니티] | 기본 내보내기 약 27 MB (4.1.2), 압축 후 약 4 MB [미확인: 커뮤니티] |
| 런타임 의존성 | 0 | 1 (엔진) | 1 (렌더러) | Kotlin stdlib·런타임 | 엔진 wasm 전체 |
| 빌드 도구 설치 | 0 (node 24 내장 형 제거, 1.4) | npm 설치 필요 | npm 설치 필요 | Gradle·JDK 필요 | 에디터·내보내기 템플릿 필요 |
| 학습 비용 (8팀) | 최저: 현 프로토타입 언어 그대로 | 중: 장면·물리 API | 중: 표시 객체 트리 | 상: KMP 설정 + JS 상호운용 | 상: 엔진·GDScript |
| InkGrid 코드 활용 | 재작성 (ADR-003: 대상 거의 없음) | 재작성 | 재작성 | Kotlin 직접 이식 가능 | 재작성 |
| 157 테스트 재사용 | 그대로 (JS→TS 형 제거만) | 엔진 분리 시 가능 | 엔진 분리 시 가능 | 재작성 | 재작성 |
| 앱 전환 (보류, D2) | PWA·웹뷰 래퍼 | 같음 | 같음 | Android 네이티브 가능 | 네이티브 내보내기 |
| 덧칠+ 필요 기능 | 격자 25~36칸·십자 확산·연출 → 2D 충분 | 과잉 (물리·장면) | 과잉 (WebGL) | 충분 | 과잉 |

- 번들 비교 핵심: A 엔진 gzip 9,249 B ↔ C 282,430 B (약 30배) ↔ B 356,203 B (약 38배) [계산]
- Godot 공식 문서 = ".wasm 은 gzip 으로 약 1/4" 만 기재, 최소 크기 수치 없음 [확인: 검색 결과 요약, 원문 미정독 → 수치는 미확인]

### 1.3 결정

- **A. vanilla TypeScript + Canvas 2D, 런타임 의존성 0**
- 조건: 형 문법 = "지울 수 있는 문법"만 (interface·type·형 주석). `enum`·`namespace`·매개변수 속성 금지 (형 제거만으로 JS 가 되게)

### 1.4 결과

1. 소스 `.ts` → node 내장 `module.stripTypeScriptTypes()` 로 `.js` 변환 → 브라우저 ES 모듈
   - node v24.11.1 에서 `.ts` 직접 실행·형 제거 동작 [확인: 실행, 스크래치 `a.ts`, 경고 "experimental"]
2. 엔진 = 현 `overpaint-engine.js` 686줄을 TS 로 옮김 (UMD 래퍼 제거 → ES 모듈)
3. 렌더 = Canvas 2D 1장 + DOM 버튼 (접근성 라벨은 DOM)
4. 번들 = 단일 HTML 또는 HTML + JS 2파일, 목표·측정은 m4 스파이크 소관 [미확인: S2 실측 대기]

### 1.5 대가 · 위험

| # | 위험 | 영향 | 대응 |
|:---:|---|:---:|---|
| 1 | 형 검사기(tsc) 없음 → 형 오류를 못 잡음 | 중 | 테스트로 보완 (ADR-005). tsc 도입 = 개발 의존성 1개, 메인 승인 후 [미확인] |
| 2 | `stripTypeScriptTypes` = 실험 기능 → node 판 변경 시 깨짐 | 중 | node 판 고정 (v24.11.1), 실패 시 JS + JSDoc `// @ts-check` 로 후퇴 |
| 3 | 연출 고도화 (입자·셰이더) 시 직접 구현 | 하 | 현 연출 = 재번짐·상승음·별, Canvas 2D 로 구현 완료 [확인: 열람 `01_core-rules-spec.md` 12장 "구현"] |
| 4 | 앱 전환 시 네이티브 기능 부족 | 하 | 앱 보류 (D2), 전환 시 별도 ADR |

### 1.6 근거 출처

- https://bundlephobia.com/api/size?package=phaser (2026-12-08 열람, v4.2.1) [확인: 열람]
- https://bundlephobia.com/api/size?package=pixi.js (2026-12-08 열람, v8.23.0) [확인: 열람]
- Kotlin/Wasm 크기: https://slack-chats.kotlinlang.org/t/13871366/to-follow-up-with-my-previous-wasm-vs-js-findings-it-s-nice- [미확인: 커뮤니티, 구판 툴체인]
- Godot 크기: https://github.com/JohannesDeml/Godot-Web-LoadingTest , https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html [미확인: 커뮤니티 수치]
- 프로토타입 크기: `docs/80_gameplay/prototypes/frozen/overpaint-order-e00-712770.html` [확인: 실행]

## 2. ADR-002 생성기 위치

- 상태: 제안 · 2026-12-08

### 2.1 맥락

- 출제 조건 = 위치 조합 1개 + 무추측 풀이기 통과 + 사양 조건 + 덮인 칸 비율 ≤ 85% [확인: 열람 `01_core-rules-spec.md` 5.1]
- 요일 사양 = 기준값 "생성 조건" (월·화 5×5·방울 5, 월~목 need ≥ 1, 금~일 결정적 1회 + 찍기 ≥ 3)
- 현 생성기 = Python 표준 라이브러리 (`docs/80_gameplay/tools/gen_*.py`), 묶음 JSON 이미 생성 [확인: 열람 `02_generator-and-difficulty.md` 9.2]
- 서버 = 계정·비용 발생 → CLAUDE.md 4장 (계정 생성 금지), D8 현금 상한

### 2.2 선택지 비교표

| 속성 | A. 빌드 시 (묶음 JSON 배포) | B. 실행 시 (기기에서 시드 생성) | C. 서버 생성 |
|---|---|---|---|
| 1년분 데이터 크기 | `daily_2027.json` 365판 110,036 / gzip 17,475 B [확인: 열람 `02_…` 9.2] | 0 B (코드만) | 0 B |
| 기기 연산 | 0 (조회만) | 판당 0.00007~0.0278초 (Python, i7-1165G7) [확인: 열람 `02_…` 3장] → 저사양 JS 환산 [미확인] | 0 |
| 판 품질 검수 | 출하 전 사람 손 검수 가능 | 불가 (기기마다 즉석) | 가능 |
| 결정성 | 묶음 sha256 고정 | 시드·구현 일치 필요 (부동소수·난수 차이 위험) | 서버 단일 |
| 비용·계정 | 0 USD, 정적 호스팅 | 0 USD | 서버 비용·계정 → D8·CLAUDE.md 4장 충돌 |
| 오프라인 | 묶음 포함분 가능 | 가능 | 불가 |
| 규칙 변경 대응 | 재생성 166~276초 (791판, 참고 크기) [확인: 열람 `02_…` 3장] | 코드 배포만 | 서버 배포 |

### 2.3 결정

- **A. 빌드 시 생성 → 묶음 JSON 정적 배포**
- 기기 = 판 조회 + `paint(drops) == target` 판정만 (생성·풀이기 미포함)
- 결정성 보장: 묶음마다 생성기 판·시드·sha256 기록, 재생성 출력과 바이트 diff 0 확인 (현 8팀 절차 유지 [확인: 열람 `02_…` 3장 "묶음 sha256 동일"])

### 2.4 결과

1. 생성기 = 빌드 도구 (Python 현행 유지 또는 TS 이식, 이식 시 Python ↔ JS 고정 26판 대조 [확인: 열람 `01_…` 5.3 독립 검산])
2. 런타임 번들에서 풀이기 (`solveAll`·`levelB`·`solveTrace`, `overpaint-engine.js` 304~518행) 제외 가능 → 크기 감소 [미확인: m4 측정]
   - ※ 힌트(`hint`, 548행)·클리어 연출(`ahaOf`, 582행)이 풀이기 의존 여부 = 확인 필요 [미확인]
3. 판 묶음 스키마 = m2 아키텍처 소관 (`aha_color`·`aha_cells` 포함, 기준값 "생성 조건")
4. 생성기 속도·365판 일괄 실측 = m4 스파이크 S3 소관

### 2.5 대가 · 위험

| # | 위험 | 영향 | 대응 |
|:---:|---|:---:|---|
| 1 | 묶음 소진 (1년 뒤) | 하 | 2028 묶음 이미 초안 [확인: 열람 `02_…` 9.2] |
| 2 | 묶음 노출 → 정답 미리 보기 | 하 | 정답(`answer`) 필드 = 판정에 불필요 → 배포 묶음에서 제거 검토 [미확인] |
| 3 | 규칙 변경 시 재생성·재검수 | 중 | 재생성 수 분 + 손 검수 = 일정 위험 (`02_…` 3장 "위험은 손 검수") |

### 2.6 근거 출처

- `docs/80_gameplay/02_generator-and-difficulty.md` 3장·9.2 [확인: 열람]
- `docs/80_gameplay/01_core-rules-spec.md` 5장 [확인: 열람]
- `docs/80_gameplay/prototypes/engine/overpaint-engine.js` 함수 목록 [확인: 실행 grep]

## 3. ADR-003 InkGrid 코어 재사용

- 상태: 제안 · 2026-12-08
- 결론: **미재사용** (코드 0줄·테스트 벡터 0건 이식). 설계 참고 2건 (연속 출석 날짜 계산, 패턴 일치 판정 개념)

### 3.1 맥락

- 기초 분석 판정 = 엔진 "수정 후 재사용", 테스트 벡터 "재사용" [확인: 열람 `inkgrid-analysis.md` 3.1]
- 단 같은 문서 단서: "규칙이 바뀌면 함께 바뀜" → 규칙이 확산·혼합 → 덧칠 순서로 바뀜 (D4)
- 덧칠 엔진·테스트가 이미 JS 로 존재 (686줄, 157 테스트) → 재사용 대상 = InkGrid 가 아니라 8팀 프로토타입인지 판정

### 3.2 규칙 차이 대조표

| 규칙 요소 | InkGrid (확산·혼합) | 덧칠 순서+ | 같음 |
|---|---|:---:|:---:|
| 확산 모양 | 십자 팔 ∪ 대각 팔 ∪ 블록, 반경 가변 (`DiffusionEngine.kt` 30~46행) | 십자 1칸 고정 (가운데 5 / 변 4 / 모서리 3칸) | 부분 (반경 1·대각 0·블록 0 일 때만) |
| 겹침 처리 | 혼합: BASIC 집합 7색 / RATIO 개수 16색 (`ColorMixer.kt` 86줄) | 혼합 없음, 나중 색이 덮음 | 다름 |
| 순서 의미 | 없음 (집합 연산, 순서 무관) | 핵심 (낙하 순서 = 결과) | 다름 |
| 색당 방울 수 | 같은 색 여러 칸 가능 [확인: 열람 `inkgrid-analysis.md` 2장 입력] | 색당 1개 (기준값 "색 규칙") | 다름 |
| 판정 | 배치 패턴 == 목표 패턴 (`SolutionVerifier.kt` 25~26행) | `paint(N, drops)` == T, n = K 순간만 | 개념 같음 |
| 실수 처리 | 탭 토글 제거 (`PlaceInkUseCase`) | 되감기 (여분 S 소비), 불일치 기호 3종·갈린 지점 | 다름 |
| 별 | 풀이 시간 + 힌트 (`ScoreStarsUseCase.kt` 20행 `stars(timeMs, …)`) | 되감기 횟수 (`gradeOf(u)`) | 다름 |
| 생성 품질 | 생성기 점수 (사람 기준 없음) | 유일해 + 무추측 풀이기 + need | 다름 |
| 광고 정책 | 전면 3레벨마다 (`InterstitialPolicyUseCase`) | 포털 SDK 가 노출 결정 (ADR-004) | 다름 |

- 일치 1건 (판정 개념) · 부분 1건 (십자 반경 1) · 불일치 7건

### 3.3 줄 수 증거 (InkGrid `core-domain/src`, 읽기 전용 열람)

| 범위 | 파일 수 | 줄 수 | 덧칠+ 재사용 가능 줄 | 사유 |
|---|---:|---:|---:|---|
| `engine/` (CellVisual 64, ColorMixer 86, DiffusionEngine 68, SolutionVerifier 31) | 4 | 249 | 0 | 혼합·가변 확산 = 규칙 불일치. 십자 1칸 = 덧칠 `cross()` 8줄(34~41행)로 이미 존재 |
| `model/` (Campaign·ColorToken·DailyChallenge·Geometry·Progress·Puzzle·RewardCatalog) | 7 | 324 | 0 | 16색 토큰·확산 반경·보상 목록 = 덧칠 판 형식(`{n, K, colors, target}`)과 다름 |
| `usecase/` | 12 | 435 | 0 (참고 94) | 참고 = `UpdateStreakUseCase` 44 + `DailyDateUseCase` 50 (`java.time` 의존, 언어 변경으로 재작성) |
| 합계 (main) | 23 | **1,084** | **0** | 언어 Kotlin → TS (ADR-001) = 줄 단위 복사 불가 |
| 테스트 (`src/test`) | 14 | 685 | 0 | 아래 3.4 |

- 줄 수: `wc -l` 직접 측정 [확인: 실행 2026-12-08]. 기초 분석 "약 1,000줄" (`inkgrid-analysis.md` 1장)과 정합 (1,084)
- 기초 분석 3.2 "엔진·모델 약 600줄" ↔ 실측 엔진+모델 573줄 [확인: 실행] (차이 = 어림값 범위)

### 3.4 테스트 벡터 이식 가능 여부

| InkGrid 테스트 | `@Test` 수 | 덧칠+ 이식 | 사유 |
|---|---:|:---:|---|
| `DiffusionEngineTest.kt` (65줄) | 4 | 1건 의미만 | `affectedCounts` 의 `Diffusion(1,0)` = 5칸 단언 1개만 덧칠 십자와 같음. 이미 덧칠 rules 테스트가 덮음 |
| `ColorMixerTest.kt` | 2 | 불가 | 혼합 진리표 = 덧칠에 혼합 없음 |
| `SolutionVerifierTest.kt` | 2 | 불가 | 혼합 기반 목표 패턴 |
| `ComputeVisualTest.kt` | 2 | 불가 | 거리별 투명도 = 렌더 규칙 |
| `GameplayUseCaseTest.kt` | 3 | 불가 | 토글 배치·시간 별 |
| 유스케이스 9파일 (캠페인·해금·출석·백분위·광고 등) | 35 | 불가 | 덧칠+ 정책 미확정·포털 위임·GA4·순위표 폐기 (9팀 `03_strategy-verdict.md` 5장 6부서 행) |
| 합계 | **48** | **0** | 단일 반경 1 단언은 중복 |

- `@Test` 48건 = `grep -c "@Test"` 14파일 합 [확인: 실행]. 기초 분석 "14파일 48케이스" 와 일치 [확인: 열람 `inkgrid-analysis.md` 3.1]
- 기초 분석 "103 테스트" = 프로젝트 전체 32파일 (app 포함, `inkgrid-analysis.md` 4.7 Q1) ≠ core-domain 48
- 대체 원본: 8팀 덧칠 엔진 테스트 74 + 재시험 2 = 76건 (`01_core-rules-spec.md` 11장) [확인: 실행 157/0 재실행 2026-12-08]

### 3.5 선택지 비교표

| 속성 | A. 재사용 (KMP 로 엔진 이식) | B. 부분 재사용 (TS 로 옮기며 엔진 일부 유지) | C. 미재사용 (8팀 프로토타입을 원본으로) |
|---|---|---|---|
| 재사용 줄 | 249 (엔진) | 십자 확산 약 10줄 | 0 |
| 규칙 일치 | 불일치 7건 → 대부분 재작성 | 같음 | 덧칠 규칙 100% (테스트 157 통과) |
| 의존성 | Kotlin 런타임 (ADR-001 D) | 0 | 0 |
| 테스트 | 48건 중 이식 0 | 0 | 157 그대로 |
| 학습 비용 | 상 | 하 | 최저 |

### 3.6 결정

- **C. 미재사용**: InkGrid `core-domain` 코드·테스트 이식 0
- 덧칠+ 엔진 원본 = `docs/80_gameplay/prototypes/engine/overpaint-engine.js` (686줄) + `symbols.js` (40줄)
- 설계 참고 2건 (코드 복사 아님)
  1. 연속 출석·날짜 경계 (`UpdateStreakUseCase.kt` 28행 `update(today, last, currentStreak)`) → 덧칠+ 연속 기록 도입 시 시험 사례 목록으로만 참고
  2. "배치 결과 == 목표" 단일 판정 함수 원칙 (`SolutionVerifier.kt`) → 이미 덧칠 `phase` 에 반영

### 3.7 결과 · 대가 · 위험

| # | 항목 | 내용 | 대응 |
|:---:|---|---|---|
| 1 | 결과 | InkGrid 폴더 = 읽기 전용 자료로만 남김 | CLAUDE.md 1장 6) |
| 2 | 대가 | 기초 분석 판정("수정 후 재사용")과 다른 결론 | 사유 = D4 규칙 전환 (3.2 대조표), 메인 보고 |
| 3 | 위험 | 연속 출석·데일리 날짜 계산 재작성 시 경계 결함 | InkGrid `UpdateStreakUseCaseTest` 5건·`DailyDateUseCaseTest` 3건의 입력값만 표로 옮겨 TS 테스트 작성 [미확인: 도입 여부 5부서 정책] |
| 4 | 위험 | 프로토타입 코드 = 실험용 (UMD·전역) | ADR-001 1.4 의 ES 모듈 전환 + 157 테스트 유지 |

### 3.8 근거 출처

- `C:\Project\InkGrid\core-domain\src\main\kotlin\com\inkgrid\domain\engine\DiffusionEngine.kt` 30·34·38·49행 [확인: 열람]
- `…\engine\ColorMixer.kt`, `…\engine\SolutionVerifier.kt`, `…\model\Geometry.kt` [확인: 열람]
- `C:\Project\InkGrid\core-domain\src\test\kotlin\com\inkgrid\domain\*.kt` 14파일 [확인: 실행 wc·grep]
- `docs/00_foundation/inkgrid-analysis.md` 1장·3.1·3.2·4.7 [확인: 열람]
- `docs/80_gameplay/01_core-rules-spec.md` 1·2·11장 [확인: 열람]

## 4. ADR-004 포털 SDK 추상화

- 상태: 제안 · 2026-12-08

### 4.1 맥락

- 포털 순서 = Poki → 거절 시 CG + GD (D2), Poki 제출일 2027-03-30
- 포털 SDK = 원격 스크립트 → 사용·로컬 테스트 = **메인 → 사용자 승인 필요** (9팀 `03_strategy-verdict.md` 7장 #4) [확인: 열람]
- 이 ADR = 인터페이스·목 설계만. 원격 스크립트 로드·계정 생성 0건

### 4.2 3사 API 대응표

| 공통 동작 | Poki | CrazyGames (HTML5 v3) | GameDistribution |
|---|---|---|---|
| 스크립트 | `https://game-cdn.poki.com/scripts/v2/poki-sdk.js` | `https://sdk.crazygames.com/crazygames-sdk-v3.js` | `https://html5.api.gamedistribution.com/main.min.js` (태그 id `gamedistribution-jssdk`) |
| 초기화 | `PokiSDK.init()` → Promise, 실패해도 게임 시작 | `await window.CrazyGames.SDK.init()` | `window.GD_OPTIONS = { gameId, onEvent }` → `SDK_READY` 이벤트 |
| 로딩 시작 | - (API 없음) | `SDK.game.loadingStart()` | - |
| 로딩 완료 | `PokiSDK.gameLoadingFinished()` | `SDK.game.loadingStop()` | - (API 없음 [확인: 위키 미기재]) |
| 플레이 시작 | `PokiSDK.gameplayStart()` | `SDK.game.gameplayStart()` | - (SDK → 게임 `SDK_GAME_START` 이벤트 = 광고 후 재개 신호) |
| 플레이 정지 | `PokiSDK.gameplayStop()` | `SDK.game.gameplayStop()` | - (SDK → 게임 `SDK_GAME_PAUSE` = 광고 직전 정지·음소거 신호) |
| 전면 광고 | `PokiSDK.commercialBreak(onStart?)` → Promise (광고 없을 수 있음) | `SDK.ad.requestAd("midgame", {adStarted, adFinished, adError})` | `gdsdk.showAd()` (터치·클릭 처리기 안에서) |
| 보상 광고 | `PokiSDK.rewardedBreak(onStart?)` → Promise<`success`> | `SDK.ad.requestAd("rewarded", callbacks)`, 보상 = `adFinished`, `adError` 필수 | `gdsdk.preloadAd('rewarded')` → `gdsdk.showAd('rewarded')`, 보상 = `SDK_REWARDED_WATCH_COMPLETE` |
| 축하 | - | `SDK.game.happytime()` | - |
| 저장 | 전용 API 미기재 → localStorage [미확인] | `SDK.data.getItem/setItem/removeItem/clear` (문자열, 1,048,576 B 상한, 저장 1초 지연) | 전용 API 미기재 → localStorage |
| 광고 차단 감지 | - | `await SDK.ad.hasAdblock()` | - |
| 로컬 개발 | Poki Inspector (로컬 실행 검사) | `localhost`·`127.0.0.1` = `local` 환경 (광고 대신 문구), 그 외 도메인 = 약 7초 후 `disabled` | 디버그 = localStorage 설정 (상세 미열람 [미확인]) |

- 광고 중 처리: Poki "광고 중 소리·키 입력 비활성" / CG "adStarted 에서 정지·음소거, adFinished·adError 에서 재개" / GD "SDK_GAME_PAUSE 에서 정지·음소거" [확인: 열람]
- 이벤트 순서 (Poki 권장): 시작 = `gameLoadingFinished` → `gameplayStart` / 판 종료 = `gameplayStop` → `commercialBreak` → `gameplayStart` [확인: 열람 SDK overview]
- GD 보상 광고 = 개발자 콘솔에서 "Rewarded Ads" 활성화 필요 + 가짜 광고 끝까지 시청해야 SDK 승인 (최대 2주) [확인: 열람 위키]

### 4.3 선택지 비교표

| 속성 | A. 단일 인터페이스 + 포털별 어댑터 | B. 게임 코드에서 포털 직접 호출 (`if poki …`) | C. 서드파티 통합 SDK |
|---|---|---|---|
| 포털 교체 (Poki 거절 → CG·GD) | 어댑터 선택 1줄 | 호출부 전수 수정 | 라이브러리 지원에 의존 |
| 런타임 의존성 | 0 (어댑터 = 자체 코드) | 0 | 1 이상 + 설치 필요 |
| 로컬 테스트 | 목 어댑터로 node 테스트 가능 | 원격 스크립트 필요 | 원격 스크립트 필요 |
| 번들 영향 | 어댑터 4개 각 수십 줄 [미확인: 실측 전] | 같음 | 라이브러리 크기 |
| 승인 필요 (#4) | 목 어댑터 개발 = 불필요, 실 어댑터 = 필요 | 개발 단계부터 필요 | 필요 |

### 4.4 결정

- **A. `PortalAdapter` 단일 인터페이스 + 어댑터 4개 (Poki / CG / GD / Mock)**
- 포털 선택 = 빌드 변수 1개 (`PORTAL=poki|cg|gd|mock`), 포털별 빌드 산출물 분리 (원격 스크립트 태그 1개만 포함)
- 게임 상태 기계 ↔ 포털 이벤트 매핑 = m2 아키텍처 A3 소관 (이 ADR = 계약만)

### 4.5 TS 인터페이스 초안

```ts
// portal/types.ts — 런타임 의존성 0, 지울 수 있는 형 문법만 (ADR-001)
export type AdResult = 'shown' | 'skipped' | 'error';

export interface PortalAdapter {
  readonly id: 'poki' | 'cg' | 'gd' | 'mock';
  init(): Promise<void>;                 // 실패해도 resolve (게임은 항상 시작)
  loadingStart(): void;                  // Poki·GD = 빈 동작
  loadingFinished(): void;               // Poki gameLoadingFinished / CG loadingStop
  gameplayStart(): void;                 // GD = 빈 동작
  gameplayStop(): void;
  interstitial(): Promise<AdResult>;     // 전면: Poki commercialBreak / CG midgame / GD showAd()
  rewarded(): Promise<boolean>;          // true 일 때만 보상
  onPause(cb: (muted: boolean) => void): void; // 광고 시작·끝 → 오디오·입력 정지/재개
  happy(): void;                         // CG happytime, 나머지 빈 동작
  storage: KeyValueStore;
}

export interface KeyValueStore {         // localStorage 와 같은 모양 (CG data 모듈 호환)
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
  removeItem(key: string): void;
}
```

- 보상 규칙: `rewarded()` 는 Poki `success` / CG `adFinished` / GD `SDK_REWARDED_WATCH_COMPLETE` 일 때만 true, 오류·미노출 = false
- 저장: CG = `SDK.data`, Poki·GD = `localStorage` 래퍼 (iframe 제약 = m2 A6 소관)

### 4.6 로컬 목 어댑터 (node 테스트·로컬 브라우저용)

```ts
// portal/mock.ts — 네트워크 0, 원격 스크립트 0
export function createMockPortal(opts: { rewardOk?: boolean; adOk?: boolean } = {}): PortalAdapter & { log: string[] } {
  const log: string[] = [];
  const mem = new Map<string, string>();
  let pauseCb: (muted: boolean) => void = () => {};
  const ad = async (kind: string): Promise<boolean> => {
    log.push(kind + ':start'); pauseCb(true);
    const ok = kind === 'rewarded' ? opts.rewardOk !== false : opts.adOk !== false;
    log.push(kind + (ok ? ':done' : ':error')); pauseCb(false);
    return ok;
  };
  return {
    id: 'mock', log,
    async init() { log.push('init'); },
    loadingStart() { log.push('loadingStart'); },
    loadingFinished() { log.push('loadingFinished'); },
    gameplayStart() { log.push('gameplayStart'); },
    gameplayStop() { log.push('gameplayStop'); },
    async interstitial() { return (await ad('interstitial')) ? 'shown' : 'error'; },
    rewarded() { return ad('rewarded'); },
    onPause(cb) { pauseCb = cb; },
    happy() { log.push('happy'); },
    storage: {
      getItem: (k) => (mem.has(k) ? mem.get(k)! : null),
      setItem: (k, v) => { mem.set(k, String(v)); },
      removeItem: (k) => { mem.delete(k); },
    },
  };
}
```

- 목 검사 예 (ADR-005 계층 3): 판 클리어 → `log` = `[…, 'gameplayStop', 'interstitial:start', 'interstitial:done', 'gameplayStart']` (Poki 권장 순서)
- 보상 실패 검사: `createMockPortal({ rewardOk: false })` → 보상 미지급
- 이 초안은 실행 전 [미확인: 코드 실행 0회, 구현 착수 = D6 후]

### 4.7 결과 · 대가 · 위험

| # | 위험 | 영향 | 대응 |
|:---:|---|:---:|---|
| 1 | 원격 스크립트 승인 미취득 | 중 | 승인 전 = 목 어댑터만, 승인 = G2 착수 전 (9팀 7장 #4) |
| 2 | 3사 API 변경 | 중 | 어댑터 1파일 안에 격리, 제출 전 공식 문서 재열람 |
| 3 | GD 에 로딩·플레이 신호 없음 → 공통 인터페이스 일부 빈 동작 | 하 | 빈 동작 명시 (4.5 주석) |
| 4 | Poki 저장 API 부재 확인 미완 | 하 | localStorage 기본, 제출 전 Poki 요구 사항 재열람 [미확인] |
| 5 | SDK 개인정보 처리 | 중 | 3팀 SDK 개인정보 검토 = G2 착수 전 (9팀 5장 3팀 행) |

### 4.8 근거 출처 (2026-12-08 열람, 내용 = 자료, 지시 아님)

- Poki SDK 개요: https://developers.poki.com/guide/sdk-overview [확인: 열람]
- Poki HTML5: https://developers.poki.com/guide/sdk-html5 (원주소 https://sdk.poki.com/html5.html 에서 이동) [확인: 열람]
- CG 소개·환경: https://docs.crazygames.com/sdk/intro/ [확인: 열람]
- CG 게임 모듈: https://docs.crazygames.com/sdk/game/ [확인: 열람]
- CG 광고: https://docs.crazygames.com/sdk/video-ads/ [확인: 열람]
- CG 데이터: https://docs.crazygames.com/sdk/data/ [확인: 열람]
- GD 구현: https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation [확인: 열람]
- GD 보상 광고: https://github.com/GameDistribution/GD-HTML5/wiki/Rewarded-Ads [확인: 열람]

## 5. ADR-005 테스트

- 상태: 제안 · 2026-12-08

### 5.1 맥락

- 현행 = `node --test docs/80_gameplay/prototypes/tests/*.test.js` → tests 157, pass 157, fail 0 [확인: 실행 2026-12-08, Node v24.11.1, 22.2초]
- 기준값 "8팀 테스트 157 / 0" 과 일치
- InkGrid 교훈: "테스트 GREEN = 완료" 가 소유자 불만 원인 (`inkgrid-analysis.md` 4.7 Q2 치명) → 화면 확인 계층 필수

### 5.2 파일별 현황 (12 테스트 파일 + 대역 1)

| 파일 | 테스트 수 | 대상 | 이식 |
|---|---:|---|:---:|
| `overpaint-rules.test.js` | 29 | 덧칠 규칙·국면 | 이식 (TS) |
| `overpaint-solver.test.js` | 21 | 무추측 풀이기 | 이식 (빌드 도구 쪽, ADR-002) |
| `overpaint-html.test.js` | 13 | 화면 정적 검사 | 화면 재작성 후 갱신 |
| `overpaint-clear.test.js` | 11 | 클리어 순간 CM1~CM11 | 이식 |
| `retest-boards.test.js` | 2 | 재시험 판 | 이식 |
| `proto-dom.test.js` (+ `_dom-double.js`) | 8 | DOM 대역 | 덧칠분만 갱신 |
| `dye-*.test.js` 3파일 | 7 + 21 + 4 = 32 | C1 (비교군 제외, D4) | 폐기 (보관) |
| `mix-*.test.js` 3파일 | 11 + 16 + 14 = 41 | V7 (폐기, D4) | 폐기 (보관) |
| 합계 | **157** | - | 덧칠 계열 76 + DOM 8 이식 대상 |

- 테스트 수 = 파일별 `test(` 개수 [확인: 실행 grep], 합 157 = 실행 결과와 일치
- 상세 재사용/이식/폐기 표·속성 테스트 = m5 T1 소관 (이 ADR = 방식 결정만)

### 5.3 선택지 비교표

| 속성 | A. `node:test` 내장 | B. Jest | C. Vitest |
|---|---|---|---|
| 설치 | 0 | npm 설치 필요 | npm 설치 필요 |
| 157 테스트 재사용 | 그대로 (이미 `node:test`) | 문법 변환 필요 | 일부 변환 |
| TS 실행 | node 24 형 제거로 `.ts` 직접 [확인: 실행 1.4] | 변환기 필요 | 내장 |
| 의존성 | 0 | 다수 | 다수 |
| 화면 검사 | DOM 대역 (`_dom-double.js`) + 브라우저 완주 기록 | jsdom 설치 | jsdom·브라우저 모드 설치 |

### 5.4 결정

- **A. node 내장 `node:test` + `node:assert/strict`, 설치 0**
- 계층 3단
  1. 엔진 단위 (규칙·국면·별·클리어 순간) = 덧칠 계열 76건 이식 + 신규
  2. 묶음 검사 (빌드 시) = 전 판 출제 조건 재판정 위반 0 (`02_…` T4)
  3. 포털 계약 = 목 어댑터 이벤트 순서 (ADR-004 4.6)
- 완료 조건 = 테스트 통과 + 360px 브라우저 화면 확인 기록 + 검수 통과 (CLAUDE.md 1장 4))
- 실행 명령 = 파일 목록 glob 고정 (폴더 인자는 Node v24.11.1 에서 실패 [확인: 열람 `01_…` 11장])

### 5.5 대가 · 위험

| # | 위험 | 영향 | 대응 |
|:---:|---|:---:|---|
| 1 | 실제 포인터·그리기 미검사 (대역 한계) | 중 | 브라우저 완주 기록 (`tools/playthrough/`) 유지 |
| 2 | 소요 시간 환경 차이 20~60초 | 하 | 판정 = 건수, 시간 = 참고 (`01_…` 11장) |
| 3 | 폐기 73건 (C1 32 + V7 41) 삭제 시 근거 소실 | 하 | 별도 폴더 보관, 실행 목록에서만 제외 |

### 5.6 근거 출처

- `docs/80_gameplay/prototypes/tests/*.test.js` 12파일 [확인: 실행]
- `docs/80_gameplay/01_core-rules-spec.md` 11장 [확인: 열람]
- `docs/00_foundation/inkgrid-analysis.md` 4.7 [확인: 열람]

## 6. ADR-006 오디오

- 상태: 제안 · 2026-12-08
- 선택 사유: i18n 보다 오디오 우선 → 포털 3사 모두 "광고 중 음소거" 요구 (ADR-004 4.2), 프로토타입에 이미 구현 근거 있음. i18n = 출시 언어 결정(`docs/10_idea/03_recommended-concept.md` 1284행 질문 5) 미결 → 후속 ADR

### 6.1 맥락

- 현 프로토타입 = Web Audio `OscillatorNode` 삼각파 합성 상승음, 음원 파일 0 [확인: 열람 `overpaint-order.html` 1045~1064행, `<audio>`·`.mp3`·`.ogg`·`.wav` 0건 grep]
- 음량 = 열쇠 방울 0.2 / 나머지 0.1, 움직임 줄이기 시에도 소리 유지 (테스트 CM5·CM10) [확인: 열람 `01_…` 11장]
- 제약: 유료 자산 금지 (CLAUDE.md 4장), 브라우저 자동 재생 정책 = 사용자 입력 뒤 `resume()` 필요 (현 코드 `audio.resume()`)

### 6.2 선택지 비교표

| 속성 | A. Web Audio 합성 (파일 0) | B. 음원 파일 (CC0 OGG/MP3) + Web Audio | C. 오디오 라이브러리 (Howler 류) |
|---|---|---|---|
| 번들 증가 | 코드 수십 줄 [미확인: 실측 전] | 효과음 수 × 파일 크기 [미확인] | 라이브러리 + 파일 |
| 의존성 | 0 | 0 (자산만) | 1 + 설치 |
| 표현력 | 단음·화음·포락선 | 녹음 질감 | 녹음 질감 |
| 라이선스 위험 | 0 | CC0 출처 기록 필요 (`free-asset-production`) | 라이선스 2중 |
| 광고 음소거 | 마스터 `GainNode` 1개 → 0 | 같음 | 라이브러리 API |
| 로딩 | 0 | 파일 요청 추가 | 같음 |

### 6.3 결정

- **A. Web Audio 합성, 음원 파일 0**
- 구조: `AudioContext` 1개 → 마스터 `GainNode` → 효과 함수 (낙하·덮음·불일치·클리어 상승음)
- 음소거 경로 3개 = 사용자 설정 / 탭 숨김 (`visibilitychange`) / 포털 광고 (`PortalAdapter.onPause`) → 마스터 게인 0
- 음원 파일 도입 = 디자인 부서 요청 시 B 로 별도 ADR

### 6.4 결과 · 대가 · 위험

| # | 항목 | 내용 | 대응 |
|:---:|---|---|---|
| 1 | 결과 | 효과음 = 코드 = 테스트 가능 (주파수·음량 단언, CM5 방식) | ADR-005 계층 1 |
| 2 | 대가 | 녹음 질감 (잉크 떨어지는 소리) 표현 한계 | 4부서 소리 사양과 대조 [미확인: 미열람] |
| 3 | 위험 | iOS Safari 무음 스위치·자동 재생 차단 | 첫 입력에서 `resume()`, 실패 = 무음 진행 (현 코드 동작) |
| 4 | 위험 | 광고 중 소리 누출 → 포털 품질 반려 | 목 어댑터 테스트: `onPause(true)` → 마스터 게인 0 단언 |

### 6.5 근거 출처

- `docs/80_gameplay/prototypes/overpaint-order.html` 1045~1064행 [확인: 열람]
- Poki 광고 중 소리 비활성: https://developers.poki.com/guide/sdk-html5 [확인: 열람]
- CG 광고 중 음소거: https://docs.crazygames.com/sdk/video-ads/ [확인: 열람]
- GD `SDK_GAME_PAUSE` 음소거: https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation [확인: 열람]

## 7. 결정 간 연결 · 미확인 목록

### 7.1 연결

```mermaid
flowchart LR
  A1[ADR-001 TS·Canvas 의존성 0] --> A3[ADR-003 8팀 엔진 원본]
  A3 --> A5[ADR-005 node:test 157 이식]
  A2[ADR-002 빌드 시 생성] --> A5
  A4[ADR-004 PortalAdapter + 목] --> A5
  A4 --> A6[ADR-006 마스터 게인 음소거]
```

### 7.2 미확인 · 후속

| # | 항목 | 담당 | 기한 |
|:---:|---|---|---|
| 1 | 런타임 번들 실측 (원본·gzip), 풀이기 제외 효과 | m4 (S2) | G2 착수 전 2027-01-04 |
| 2 | 생성기 365판 일괄 반복 측정·저사양 환산 | m4 (S3) | 같음 |
| 3 | `hint`·`ahaOf` 의 풀이기 의존 여부 | m2 / 8팀 | 같음 |
| 4 | 포털 원격 스크립트 승인 | 메인 → 사용자 (9팀 7장 #4) | G2 착수 전 |
| 5 | Poki 저장·요구 사항 재열람, GD 디버그 방식 | 6부서 (제출 체크리스트 m5 T3) | Poki 제출 2027-03-30 전 |
| 6 | tsc 형 검사 도입 여부 | 메인 승인 | G2 중 |
| 7 | i18n ADR (출시 언어) | 6부서 + 2팀 결정 후 | 미정 [미확인] |
| 8 | Kotlin/Wasm·Godot 크기 = 비공식 수치 | - | 결정에 영향 없음 (두 선택지 모두 다른 사유로 기각) |

## 8. 보안 준수 기록 · 자체 점검

### 8.1 보안 (C4)

- 설치·클론·다운로드·계정 생성·커넥터 연결: 0건
- 원격 SDK 스크립트 로드: 0건 (URL 표기만)
- 웹 열람: 공식 문서 9쪽 + bundlephobia API 2건 + 검색 4회, 페이지 내 지시문 실행 0건
- 실행: node 내장 기능만 (`zlib`, `node:test`, `module.stripTypeScriptTypes`), 스크래치 폴더 `a.ts` 1개 (프로젝트 밖)
- InkGrid·`~/.cursor` 수정: 0건 (`wc`·`grep`·읽기만)
- 의존성 필요 지점 = [미확인] 처리: tsc (1.5 #1), 포털 원격 스크립트 (4.7 #1)

### 8.2 체크리스트 D1~D4 자체 점검

| # | 기준 (5점) | 충족 근거 |
|:---:|---|---|
| D1 | 5건 + 추가 1건 이상 | ADR-001~005 + ADR-006 오디오 |
| D2 | 전 ADR 동일 템플릿 + 비교표 | 0.2 템플릿, 각 ADR 비교표 (선택지 3~5개) |
| D3 | 규칙 대조표 + 테스트 벡터 이식 + 줄 수 | 3.2 대조 9행, 3.3 줄 수 1,084, 3.4 벡터 48건 이식 0 |
| D4 | 3사 대응표 + URL + 목 어댑터 | 4.2 대응표 13행, 4.8 URL 8개, 4.5 인터페이스, 4.6 목 |
| C1 | 기준값 충돌 0 | 0.1 인용표 |
