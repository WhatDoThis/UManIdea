# ADR-003 InkGrid 코어 재사용: 미재사용 (설계 참고 2건)

> 결정: **C. 미재사용** — InkGrid `core-domain` 코드 0줄·테스트 0건 이식, 덧칠 엔진 원본 = 8팀 프로토타입
> 상태: 제안 · 2026-12-08 / 메인 결정 기록: - / 원자료: `members/03_adr-drafts.md` 3장 (채택, **정정 있음 = 3장 줄 수**)
> 구분: **통합 본문 (기준안 = 2안 재판정)** / 보완본 `docs/60_engineering/adopted/` 함께 적용, 충돌 시 보완본 우선 ※ 예외: 형·시그니처 = `architecture.md` 2.5 우선 (`docs/60_engineering/_adoption.md` 2장)
> 결정 범위 (검수 2회차): InkGrid **`core-domain` (Kotlin 코드·테스트)** 만, 범위 밖 자산 (`tools/` puzzlegen·판 JSON 형식·색 토큰) = 생성기·형식 결정 ADR-002 소관
> 검수 1회차 정정 (Q5): 3장 줄 수 = 455·1,028·741 로 정정 (원 1,084·435·685 = 재현 불가), 재사용률 산식 신설
> 검수 3회차 정정 (2026-12-08): Q5 = 기초 문서 대체·기한 명기, puzzlegen 판정 = ADR-002 3.1 / Q6 = 6장 결정·결과 ↔ 6.1 대가·위험 분리, 상태 줄 메인 결정 기록 칸
> **기초 문서 대체**: 이 ADR 결정 = 기초 문서(`docs/00_foundation/inkgrid-analysis.md`) 3.1 `core-domain` 판정 "수정 후 재사용" 대체 (puzzlegen = ADR-002 3.1) / 기한 = 메인 판정 갱신 2027-01-04 [제안] (D-06 승인 요청일과 같은 날), 갱신 전 두 문서 병존 = 이 ADR 우선 [제안]
> 주의: 기초 분석 `inkgrid-analysis.md` 3.1 판정 "수정 후 재사용" 과 다른 결론 → 사유 = D4 규칙 전환 → 메인 보고

## 1. 맥락

- 기초 분석: 엔진 "수정 후 재사용", 단서 "규칙이 바뀌면 함께 바뀜" [확인: 열람]
- 규칙 = 확산·혼합 → 덧칠 순서 (D4)
- 덧칠 엔진·테스트 이미 JS 존재 (686줄, 157 테스트 중 덧칠 계열)

## 2. 규칙 차이 대조

| 규칙 요소 | InkGrid | 덧칠 순서+ | 같음 |
|---|---|---|:---:|
| 확산 | 십자 ∪ 대각 ∪ 블록, 반경 가변 (`DiffusionEngine.kt` 30~46행) | 십자 1칸 고정 | 부분 |
| 겹침 | 혼합 7색/16색 (`ColorMixer.kt`) | 나중 색이 덮음 | 다름 |
| 순서 의미 | 없음 (집합) | 핵심 | 다름 |
| 색당 방울 | 여러 칸 가능 | 1개 (기준값 색 규칙) | 다름 |
| 판정 | 배치 == 목표 (`SolutionVerifier.kt`) | `paint` == T, n = K 순간 | 개념 같음 |
| 실수 처리 | 탭 토글 제거 | 되감기·불일치 기호·갈린 지점 | 다름 |
| 별 | 시간 + 힌트 | 되감기 횟수 | 다름 |
| 생성 품질 | 생성기 점수 | 유일해 + 무추측 + need | 다름 |
| 광고 | 3레벨마다 전면 | 포털 SDK 결정 | 다름 |

- 일치 1 · 부분 1 · 불일치 7

## 3. 줄 수 (InkGrid `core-domain/src`, 2026-12-08 재측정) [확인: 실행]

- 명령·파일별 출력 원문 = `lead-1/spike/out-inkgrid-wc.txt` (부록 A 요약)
- 검수팀 팀장 재실행 값과 일치 (main 1,028·usecase 455·test 741, `docs/90_review/engineering/round-1.md` 1장)

| 범위 | 파일 | 줄 | 재사용 줄 | 사유 |
|---|---:|---:|---:|---|
| `engine/` | 4 | 249 | 0 | 혼합·가변 확산, 십자 1칸 = 덧칠 `cross()` 8줄 존재 |
| `model/` | 7 | 324 | 0 | 16색 토큰·반경·보상 = 판 형식 다름 |
| `usecase/` | 12 | 455 | 0 (참고 94) | `UpdateStreakUseCase` 44 + `DailyDateUseCase` 50, `java.time` 의존 |
| 합계 main | 23 | **1,028** | **0** | 249 + 324 + 455 = 1,028 [계산], Kotlin → TS 줄 복사 불가 |
| 테스트 | 14 | 741 | 0 | 4장 |

- 정정 전 값 (1,084·435·685) = 원자료 `members/03_adr-drafts.md` 196~198행 측정 명령 미기록 → 재현 불가, 폐기
- 기초 분석 "약 1,000줄" ↔ 1,028 정합, "엔진·모델 약 600줄" ↔ 573 (249 + 324)

### 3.1 재사용률 산식

| 지표 | 분자 | 분모 | 값 | 용도 |
|---|---|---|---:|---|
| 코드 재사용률 (이 ADR 결정 기준) | 이식 줄 0 | InkGrid main 1,028 | **0.0%** | 결정 C 근거 |
| 설계 참고 비율 | 참고 줄 94 (44 + 50) | InkGrid main 1,028 | 9.1% [계산] | 시험 입력값만 참고, 코드 0 |
| 테스트 이식률 | 이식 `@Test` 0 | 48 | 0.0% | 4장 |
| (참고) 팀장 3 재사용 가능률 | Kotlin 재사용 가능 22줄 | 덧칠+ 필요 로직 513줄 | 4.3% | 분모 = 덧칠 엔진 기준, 이 ADR 값 아님 (`lead-3/members/inkgrid-kmp-reuse-audit.md` 134~137행) |

- 두 산식 분모가 다름 → 문서 간 인용 시 "0.0% (ADR-003)" 사용, 4.3% 인용 = 출처 "팀장 3" 병기 필수

## 4. 테스트 벡터 이식 가능 여부

| 테스트 | `@Test` | 이식 | 사유 |
|---|---:|:---:|---|
| `DiffusionEngineTest.kt` | 4 | 의미 1건 → 이식 0 | `Diffusion(1,0)` = 5칸 = 덧칠 rules 테스트 `cross()` 단언 (`test-strategy.md` 3장 R 계열, `overpaint-rules.test.js`) 이 이미 덮음 → 귀속 = R 계열, 신규 ID 0 |
| `ColorMixerTest.kt` | 2 | 불가 | 혼합 없음 |
| `SolutionVerifierTest.kt` | 2 | 불가 | 혼합 목표 |
| `ComputeVisualTest.kt` | 2 | 불가 | 투명도 렌더 규칙 |
| `GameplayUseCaseTest.kt` | 3 | 불가 | 토글·시간 별 |
| 유스케이스 9파일 | 35 | 불가 | 정책 미확정·포털 위임·GA4·순위표 폐기 |
| 합계 | **48** | **0** | - |

- `grep -c "@Test"` 14파일 합 = 48 [확인: 실행], 기초 분석 "103" = InkGrid 전체 32파일 (app 42 + core-domain 48 + tools 13) ≠ core-domain [확인: 실행 2026-12-08, `lead-1/spike/out-inkgrid-test-count.txt`]
- 대체 원본: 덧칠 테스트 (`test-strategy.md` 3장)

## 5. 선택지 비교

| 속성 | A. KMP 이식 | B. 부분 (십자 확산만) | C. 미재사용 |
|---|---|---|---|
| 재사용 줄 | 249 | 약 10 (범위 = `DiffusionEngine.kt` 십자 확산 분기, 덧칠 `cross()` 8줄 대응 [추정]) | 0 |
| 규칙 일치 | 불일치 7 → 재작성 | 같음 | 덧칠 100% (157 통과) |
| 의존성 | Kotlin 런타임 | 0 | 0 |
| 테스트 이식 | 0 / 48 | 0 | 덧칠 테스트 그대로 |
| 학습 비용 | 상 | 하 | 최저 |

## 6. 결정 · 결과 (검수 3회차 Q6: 구 "결정 · 결과 · 위험" → 대가·위험 = 6.1 분리)

- C 채택, 엔진 원본 = `prototypes/engine/overpaint-engine.js` (686줄) + `symbols.js`
- 설계 참고 2건 (코드 복사 아님)
  1. 연속 출석 날짜 경계 (`UpdateStreakUseCase.kt` 28행) → 시험 입력값만 참고
  2. "배치 결과 == 목표" 단일 판정 원칙 → 덧칠 `phase` 반영 완료
- InkGrid 폴더 = 읽기 전용 자료 (CLAUDE.md 1장 6)

### 6.1 대가 · 위험

| # | 구분 | 내용 | 대응 |
|:---:|:---:|---|---|
| 1 | 대가 | InkGrid main 1,028줄·`@Test` 48건 활용 0 (재사용률 0.0%, 3.1) | 덧칠 엔진 686줄·157 테스트로 대체 (1장) |
| 2 | 대가 | 기초 문서 3.1 판정과 다른 결론 → 문서 간 불일치 기간 발생 | 머리 "기초 문서 대체", 메인 판정 갱신 2027-01-04 [제안] |
| 3 | 위험 | 연속 기록 날짜 계산 경계 결함 (구 #1) | `UpdateStreakUseCaseTest` 5건·`DailyDateUseCaseTest` 3건 입력값을 표로 옮겨 TS 테스트 [미확인: 연속 기록 도입 여부 5부서] |
| 4 | 위험 | 프로토타입 = 실험 코드 (UMD·전역) (구 #2) | ES 모듈 전환 + 테스트 이식 |

## 7. 출처

- `C:\Project\InkGrid\core-domain\src\main\kotlin\com\inkgrid\domain\engine\*.kt`, `…\model\*.kt`, `src\test\…\*.kt` [확인: 열람·wc·grep, 수정 0]
- `docs/00_foundation/inkgrid-analysis.md` 1장·3.1·3.2·4.7 [확인: 열람]
- 재측정 원문: `docs/60_engineering/lead-1/spike/out-inkgrid-wc.txt` (65줄, 명령 + 파일별 `wc -l` + `@Test` 개수)

## 부록 A. 재측정 출력 요약 (원문 = `spike/out-inkgrid-wc.txt`)

| 명령 (작업 폴더 `C:/Project/InkGrid/core-domain/src`) | 출력 |
|---|---:|
| `find main -path '*/engine/*' -name '*.kt' -print0 \| xargs -0 wc -l` | 249 total (64·86·68·31) |
| `find main -path '*/model/*' -name '*.kt' -print0 \| xargs -0 wc -l` | 324 total (42·35·40·38·50·29·90) |
| `find main -path '*/usecase/*' -name '*.kt' -print0 \| xargs -0 wc -l` | 455 total (12파일) |
| `find main -name '*.kt' -print0 \| xargs -0 cat \| wc -l` | 1,028 |
| `find test -name '*.kt' -print0 \| xargs -0 wc -l` | 741 total (14파일) |
| `grep -r -c '@Test' --include=*.kt test` 합 | 48 |
