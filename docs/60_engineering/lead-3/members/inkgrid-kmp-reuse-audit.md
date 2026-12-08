# InkGrid core-domain 재사용·KMP 타당성 감사 + ADR 초안 2건 (M2)

> 목적: InkGrid `core-domain` Kotlin을 Kotlin Multiplatform(KMP)으로 웹에 재사용하는 안이 "덧칠 순서+"에 유효한지 증거로 판정
> 결론: **재사용 안 함 → 8팀 JS 엔진 승격(JS 경로)**. 규칙 로직 재사용 가능 줄 비율 = **22 / 513 = 4.3%**, 핵심 함수(칠하기·검증·배치·별)는 규칙이 반대라 반례 3건
> 대상: 6부서 팀장 3, M3(아키텍처)·M4(테스트)·M5(작업 분해) / 작성: M2, 2026-12-08 / 체크리스트: `lead-3/_checklist.md` K1~K5, D1(스택·재사용)

## 목차

1. 결론
2. K1 core-domain 23개 파일 전수표
3. K2 규칙 적합도
4. K3 테스트 벡터 재사용
5. K4 타깃 3안 비교
6. K5 스파이크 실측 (JS 경로 기준선)
7. ADR-6-01 웹 스택
8. ADR-6-02 InkGrid 코드 재사용 여부
9. 설치가 필요해 측정 못 한 지점
10. 기준값 인용
- 부록 A. 측정 명령·실제 출력
- 부록 B. 출처

## 1. 결론

| # | 판정 | 근거 (절) |
|:---:|---|---|
| 1 | core-domain 23개 파일: 재사용 0 / 수정 7 / 폐기 16 | 2장 |
| 2 | 규칙 로직 재사용 줄 비율 4.3% (Kotlin 22줄 / 덧칠+ 로직 513줄) | 3.2 |
| 3 | 확산 모델 일치 = 십자 반경 1뿐. 겹침 규칙 반대 (InkGrid 혼합·순서 무관 ↔ 덧칠 나중 색이 덮음) | 3.1, 3.3 |
| 4 | InkGrid 테스트 48케이스 중 덧칠+ 규칙에 그대로 의미 있는 것 3건, 3건 모두 8팀 테스트에 이미 동등 존재 | 4장 |
| 5 | 추천 타깃 = JS 재작성(8팀 엔진 승격). 엔진 gzip 7.1 KB, 1판 판정 평균 0.606 ms, 설치 0건 | 5·6장 |
| 6 | KMP 2안은 JDK·Gradle 8.14+ 설치와 Node·Yarn 자동 다운로드 필요 → 현 보안 규칙상 측정·빌드 불가 | 5장, 9장 |

- 판정 한 줄: 재사용 이득(22줄) < KMP 도입 비용(설치 3종 + 빌드 체계 + 번들 증가 [미확인])

## 2. K1 core-domain 23개 파일 전수표

- 줄 수 출처: `find src/main -name '*.kt' | xargs wc -l` 출력 (부록 A-1) [확인: 실행]
- `java.*`/`android.*` 출처: `grep -rn "^import java\|^import android\|Math\."` (부록 A-2) [확인: 실행]. `android.*` = 0건
- 덧칠+ 규칙 번호 = `docs/80_gameplay/01_core-rules-spec.md` 기준 아래 표기

| 표기 | 01 문서 위치 | 내용 |
|---|---|---|
| 1장-확산 / 1장-겹침 | 1장 글머리 | 십자 1칸 확산 / 혼합 없음, 나중 색이 덮음 |
| 2.1-(1)~(5) | 2.1 국면 판정식 | 포기 / n<K / 성공 / 불일치 / 실패 |
| 2.2-①~⑧ | 2.2 전이표 행 순서 | ①진행 ②진행(여분 없음) ③판정 ④불일치 표시 ⑤성공 ⑥실패 ⑦포기 ⑧시험용 초기화 |
| 2.2-거부 | 2.2 표 아래 글머리 | 낙하 거부 5조건 |
| 3.2 / 3.4 / 3.5 / 5장 | 각 절 | 등급 / 근거 보기 / 클리어 순간 / 무추측 풀이기 |

### 2.1 engine (4파일, 249줄)

| 파일 | 줄 | java·android | 담당 개념 | 덧칠+ 대응 (규칙 → JS 함수) | 판정 |
|---|---:|---|---|---|:---:|
| `engine/DiffusionEngine.kt` | 68 | 없음 | 확산 셀 집합, 혼합 패턴 | 1장-확산 → `cross` (`affectedCells` 반경 1만) / 1장-겹침 → `paint` (**반례 3.3-1**) | 수정 |
| `engine/SolutionVerifier.kt` | 31 | 없음 | 패턴 일치·정답 집합 일치 | 2.1-(3) → `sameGrid(paint, target)` / `matchesSolution` 은 순서 정보 없음 | 수정 |
| `engine/ColorMixer.kt` | 86 | 없음 | 감산 혼합 진리표 7·16토큰 | 없음 (1장-겹침 "혼합 없음") | 폐기 |
| `engine/CellVisual.kt` | 64 | 없음 | 혼합색 + 거리 alpha | 없음 (덧칠은 최종 색 1개, 표시 alpha = 렌더러 기법 참고만) | 폐기 |

### 2.2 model (7파일, 324줄)

| 파일 | 줄 | java·android | 담당 개념 | 덧칠+ 대응 | 판정 |
|---|---:|---|---|---|:---:|
| `model/Geometry.kt` | 38 | 없음 | `Pos`, `Diffusion`, `InkDrop` | 상태 `drops [{color,r,c}]` (1장 상태표). `Diffusion` 3반경 → 불필요 | 수정 |
| `model/ColorToken.kt` | 35 | 없음 | 원색 3종·혼합 토큰 17종 | 덧칠 색 6종 R B Y G P O 모두 "원색" 취급 → enum 교체 | 수정 |
| `model/Puzzle.kt` | 29 | 없음 | 판 정의 (확산·혼합 모델·시간 별 기준) | 판 `{n,K,colors,target}` + 여분 S. `starThresholdsMs`·`colorModel` 폐기 | 수정 |
| `model/Progress.kt` | 50 | 없음 | 레벨 진행·데일리 결과·보상 | 저장 판 기록 (1장 저장 글머리) [조건부: M3 저장 설계]. `percentileCached` 폐기 | 수정 |
| `model/Campaign.kt` | 42 | 없음 | 챕터 맵 UI 모델 | 없음 (2.2-⑧ 판 목록은 프로토타입 전용) | 폐기 |
| `model/DailyChallenge.kt` | 40 | 없음 | 특수 조건(시간 제한·반경+1) | 없음 (덧칠+ 요일 사양 = 생성 조건, 런타임 규칙 아님, 12장 #1~3) | 폐기 |
| `model/RewardCatalog.kt` | 90 | `java.util.Locale` | 스킨·팔레트 해금 | 없음 (01 문서에 해금 보상 없음) | 폐기 |

### 2.3 usecase (12파일, 455줄)

| 파일 | 줄 | java·android | 담당 개념 | 덧칠+ 대응 | 판정 |
|---|---:|---|---|---|:---:|
| `usecase/DailyDateUseCase.kt` | 50 | `java.time.Instant`·`LocalDate`·`ZoneOffset`, `Math.floorMod` | UTC+9 일자·일일 인덱스 | 일일 판 전달 시 날짜 → 판 번호 [조건부: M3 일일 묶음] | 수정 |
| `usecase/VerifySolutionUseCase.kt` | 30 | 없음 | 개수 + 좌표 집합 + 패턴 | 2.1-(2)(3) → `phase` 가 흡수. 순서 무관 단언 = **반례 3.3-2** | 폐기 |
| `usecase/PlaceInkUseCase.kt` | 30 | 없음 | 재탭 토글 제거, 개수 상한 | 2.2-① 낙하 / 2.2-거부 → `drop`·`rewind` (**반례 3.3-3**) | 폐기 |
| `usecase/ScoreStarsUseCase.kt` | 30 | 없음 | 시간 기준 별 + 힌트 상한 | 3.2 → `gradeOf`·`starsOf` = 되감기 횟수 기준 (3.5 "시간 기준 금지") | 폐기 |
| `usecase/DailyRulesUseCase.kt` | 33 | 없음 | 특수 조건 → 시간 제한·힌트 금지 | 3.4 `hintsLeft` 와 형태만 유사, 규칙 없음 | 폐기 |
| `usecase/BuildCampaignUseCase.kt` | 70 | 없음 | 매니페스트 → 챕터 맵 (1001 고정) | 없음 | 폐기 |
| `usecase/UnlockNextUseCase.kt` | 37 | 없음 | 챕터별 판 수 하드코딩 다음 판 | 2.2-⑤ "다음 판" 은 목록 순번이면 충분 | 폐기 |
| `usecase/CheckChapterRewardUseCase.kt` | 27 | 없음 | 챕터 ★3 → 스킨 | 없음 | 폐기 |
| `usecase/StreakRewardUseCase.kt` | 24 | 없음 | 연속 출석 → 팔레트 | 없음 | 폐기 |
| `usecase/UpdateStreakUseCase.kt` | 44 | `java.time.LocalDate`·`ChronoUnit` | 연속 출석 갱신 | 없음 (01 문서에 연속 출석 없음) [미확인: 5부서 메타 결정] | 폐기 |
| `usecase/PercentileUseCase.kt` | 43 | 없음 | 서버 버킷 백분위 | 없음 (D13 자체 서버 통신 없음) | 폐기 |
| `usecase/InterstitialPolicyUseCase.kt` | 37 | 없음 | 전면 광고 주기 가드 | 없음 (D2 자체 AdSense 금지, 광고 = 포털 SDK) | 폐기 |

### 2.4 집계

| 판정 | 파일 수 | 줄 합계 | 비율(줄, /1,028) |
|---|---:|---:|---:|
| 재사용 (무수정) | 0 | 0 | 0.0% |
| 수정 | 7 | 301 | 29.3% |
| 폐기 | 16 | 727 | 70.7% |
| 합계 | 23 | 1,028 | 100% |

- `java.*` 의존 3파일 (RewardCatalog·DailyDate·UpdateStreak) = 분석 3.2 "java.time 2파일 + Locale 1파일" 과 일치 [확인]
- 추가 발견: `DailyDateUseCase.kt:33` `Math.floorMod` = `java.lang` 암묵 의존 (import 없음) → 공통 코드 이식 시 컴파일 오류 대상 [추정: kotlin.math `mod` 로 대체]
- 수정 7파일 301줄도 **파일 전체가 남는 것이 아님** → 실제 남는 규칙 줄은 3.2의 22줄

## 3. K2 규칙 적합도

### 3.1 InkGrid 확산·혼합 ↔ 덧칠 순서 규칙 대응표

| 규칙 요소 | InkGrid (Kotlin) | 덧칠+ (01 문서) | 일치 |
|:---|---|---|:---:|
| 확산 모양 | 십자·대각·블록 3반경 조합 (`Diffusion`) | 십자 반경 1 고정 (1장-확산) | 부분 (반경 1 특수형) |
| 판 밖 처리 | 경계 밖 제외 | 판 밖 잘림 (가운데 5 / 변 4 / 모서리 3) | 일치 |
| 겹침 | 원색 집합·개수 혼합, 순서 무관 | 혼합 없음, 나중 색이 덮음 (1장-겹침) | **반대** |
| 잉크 색 | 원색 3종 R B Y → 혼합 17토큰 | 6색 R B Y G P O, 각자 독립 색 | 불일치 |
| 색당 방울 수 | 제한 없음 (`inkCount` 총량만) | 색당 1개 (2.2-거부) | 불일치 |
| 배치 취소 | 재탭 토글 제거 (임의 위치) | 되감기 = 고른 방울과 그 뒤 전부 회수, 여분 1 소모 (2.2-①④) | 불일치 |
| 판정 시점 | 호출 시 (`inkCount` 일치 시) | n = K 순간 자동 (2.1) | 부분 |
| 정답 판정 | 좌표 집합 일치 ∧ 패턴 일치 | 결과판 = 목표판 (순서 자유 정답 허용, 5.1) | 부분 |
| 실패·여분 | 없음 (시간 제한만) | 여분 s, 실패 ⇔ n=K ∧ 불일치 ∧ s=0 (2.1-(5)) | 없음 |
| 별·등급 | 시간 임계 + 힌트 상한 | 되감기 횟수 (3.2, 3.5) | **반대** |
| 불일치 피드백 | 없음 | 기호 3종 + 갈린 지점 (4장) | 없음 |
| 풀이기 | 없음 (생성기 `tools/puzzlegen` 별도, core-domain 밖) | 무추측 풀이기 4규칙 + 깊이 1 귀류 (5장) | 없음 |

### 3.2 재사용 가능 줄 비율

산출식

```text
재사용 가능 줄 비율 = (재사용 + 수정 판정 Kotlin 중 덧칠+ 규칙 로직으로 남는 줄)
                    ÷ (덧칠+ 필요 로직 줄)
```

1) 분자 (Kotlin, 줄 번호는 원본 파일) [확인: 열람 + grep -n, 부록 A-3]
   - `DiffusionEngine.affectedCells` 30~46행 = 17줄 (반경 1·블록 0 경로만 사용)
   - `Geometry.kt` `Pos` 22행 + `InkDrop` 38행 = 2줄
   - `SolutionVerifier.producesTargetPattern` 25~26행 = 2줄 (비교 골격만, `computePattern` 은 교체)
   - `ColorToken.kt` `BaseColor` 22행 = 1줄 (값 6종으로 교체)
   - 합계 = **22줄**
2) 분모 (덧칠+ 필요 로직) = `overpaint-engine.js` 최상위 블록 코드 줄 573 − 판 데이터 55 (`LEVELS`·`FIXTURES`·`boardOf`) − UMD 머리 5 = **513줄** [확인: 실행, 부록 A-4]
   - 코드 줄 = 빈 줄·주석 줄 제외
   - `symbols.js` (색각 기호, 40줄)는 InkGrid 대응물이 없어 분모 제외 → 포함 시 비율 더 낮아짐
3) 결과 = 22 ÷ 513 = **4.3%**

교차 검산 (JS 쪽에서 본 대응 범위)

| 범위 | JS 함수 | 코드 줄 | 비율(/513) |
|---|---|---:|---:|
| 하한: 의미까지 같은 것 | `cross`·`crossIdx` 11 + `sameGrid` 5 | 16 | 3.1% |
| 상한: 골격만 같은 것 포함 | 하한 + `paint` 8 + `phase` 7 | 31 | 6.0% |

- 줄 단위 혼합(Kotlin 분자 ↔ JS 분모)의 한계: 언어별 줄 밀도 차이 → 교차 검산 3.1~6.0% 범위 안이라 결론 불변
- 해석: 덧칠+ 로직의 94% 이상(되감기·여분·불일치 기호·갈린 지점·풀이기·힌트·열쇠 방울·클리어 순간)은 InkGrid에 대응물 없음

### 3.3 반례 (InkGrid 규칙을 그대로 쓰면 덧칠+ 판정이 틀어지는 입력)

| # | 입력 | InkGrid 결과 | 덧칠+ 결과 (01 문서) | 출처 |
|:---:|---|---|---|---|
| 1 | 5×5, R@(1,1) 다음 B@(1,3), 반경 1 | (1,2) = **P** (혼합) | (1,2) = **B** (나중 색이 덮음) / 순서 반대면 R | InkGrid `DiffusionEngineTest.l4_mixToPurple` 56~64행 [확인: 열람] ↔ 8팀 `R2 덮임 순서` 테스트 [확인: 열람·실행 통과] |
| 2 | 같은 L4 판, 정답과 순서만 반대 `[B@(1,3), R@(1,1)]` | `isCorrect = true` ("순서 무관" 단언) | 결과판 (1,2) = R ≠ 목표 B → 불일치 표시 | `GameplayUseCaseTest.verify_l1_l4_correctAndWrong` 66행 [확인: 열람] ↔ 01 문서 2.1-(4) |
| 3 | 놓인 방울 칸을 다시 탭 | 방울 제거 (토글) | 낙하 거부 "방울이 있는 칸", 취소는 되감기로만 (여분 1 소모) | `PlaceInkUseCase.toggle` ↔ 01 문서 2.2-거부, `drop`·`rewind` 186~218행 |

- 반례 4 (참고): 별 — InkGrid 20,001 ms → ★2 (시간), 덧칠+ 되감기 0회 → ★3 (시간 무관) (`scoreStars_boundariesAndHintCap` ↔ `starsOf`)

## 4. K3 테스트 벡터 재사용

- 기준: InkGrid 전체 103 테스트 (32파일) [확인: `inkgrid-analysis.md` 4.7 Q1], 그중 core-domain 14파일 48케이스 [확인: `grep -c @Test` 합계 48, 부록 A-5]
- 나머지 55건 = `app` 모듈 (분석 3.1 "폐기 권고") [미확인: 파일 미열람]

| InkGrid 테스트 파일 | 케이스 | 덧칠+ 의미 | 8팀 동등 테스트 |
|---|---:|---|---|
| `DiffusionEngineTest` | 4 | `l1_singlePlus` 1 = 유효 / `affectedCounts` 1 = 부분 (반경 1 단언 1개만) / `l4_mixToPurple` = 반례 / `blockCounts` = 무관 | R1 십자 5칸, R1 모서리 3칸·변 4칸 |
| `SolutionVerifierTest` | 2 | 2 유효 (방울 1개 판이라 겹침 없음) | R4 판정, R3 낙하 |
| `GameplayUseCaseTest` | 3 | `verify_l1_l4` = 부분 (L1 유효, L4 반례) / `placeInk` = 반례 / `scoreStars` = 반례 | R3, 3.2 등급 테스트 |
| `DailyDateUseCaseTest` | 3 | 조건부 (일일 판 날짜 매핑 채택 시) | 없음 |
| 나머지 10파일 | 36 | 무관 (혼합 2, 시각 2, 캠페인·보상·연속·백분위·광고·데일리 규칙 32) | - |
| 합계 | 48 | 유효 3 / 부분 2 / 조건부 3 / 반례 4 / 무관 36 | - |

- 결론: 그대로 의미 있는 3건(유효)은 8팀 `overpaint-rules.test.js` R1·R3·R4 에 이미 동등 → **새로 이식할 규칙 벡터 0건**
- 반례 4건 = "InkGrid 규칙 회귀 방지" 음성 테스트로 가치 있음 → node 테스트로 이식 권장 (예: R@(1,1)→B@(1,3) 결과 (1,2) ≠ P)
- 8팀 덧칠 테스트 76건 [확인: 부록 A-6 파일별 29·21·11·13·2] / 8팀 전체 157 [확인: `baseline-values.md` 4장 "8팀 테스트"]

이식 경로

| 경로 | 방법 | 조건 |
|---|---|---|
| node 테스트 (추천) | 반례 4건 → `node:test` 파일 1개 추가, 기존 `node --test docs/80_gameplay/prototypes/tests/*.test.js` 로 실행 | 설치 0 |
| Kotlin `commonTest` | `kotlin-test` 로 48 중 유효 3 + 반례 4 이식 | KMP 채택 시만, JDK·Gradle 필요 (9장) |

## 5. K4 타깃 3안 비교

| 항목 | A. Kotlin/JS IR | B. Kotlin/Wasm (wasmJs) | C. JS 재작성 = 8팀 엔진 승격 |
|---|---|---|---|
| 안정성 | Stable (1.3.0~) [확인: U1] | Stable (2.5.0~) [확인: U1] | 해당 없음 (표준 JS) |
| 엔진 번들 (gzip) | [미확인] 로컬 빌드 불가. 커뮤니티 보고 hello world 422 KB (비압축) [미확인: U9, 비공식] | [미확인] 로컬 빌드 불가. 커뮤니티 보고 .wasm 497 KB + .js 17 KB [미확인: U9, 비공식] | **7.1 KB** (주석·들여쓰기 제거 gzip) / 원본 9.2 KB [확인: 실측 A-7] |
| 브라우저 지원 | ES5·ES2015·ES2020 출력 → JS 실행 환경 전반 [확인: U2] | Wasm GC + 예외 처리 필요: Chrome 119 / Firefox 120 / Safari 18.2 [확인: U3, U4] | 8팀 엔진 = ES5 문법 (`var`·`function`, `Array.fill` 사용) → 구형 브라우저 폭넓음 [확인: 열람] |
| 구형 Android WebView | 지원 [추정: ES5 출력] | WebView = Chromium 기반 [확인: U7] → 119 미만 WebView 미지원 [추정] | 지원 [추정] |
| 구형 iOS Safari | 지원 [추정] | 18.2 미만 미지원 [확인: U3·U4 Safari 18.2] | 지원 [추정] |
| 필요 도구 | Gradle 8.14+ (KGP 2.5.0) [확인: U5], JDK [확인: U5 "컴파일러는 Gradle 데몬 JDK에서 실행"], Node·Yarn 자동 다운로드 [확인: U6] | A와 같음 + Wasm 브라우저 | node (설치됨 v24.11.1) [확인: 실행] |
| 이 PC 상태 | `java`·`kotlinc`·`gradle` 없음 [확인: which, A-8] / InkGrid 래퍼 = Gradle 8.11.1 < 8.14, Kotlin 2.0.21 [확인: 열람 A-9] | 같음 | 즉시 실행 가능 |
| 보안 규칙 | 설치 3종 + 래퍼 다운로드 = 메인 승인 대상 (CLAUDE.md 4장) | 같음 | 위반 0 |
| D13 10MB 제약 | 충족 [추정: 수백 KB 규모] | 충족 [추정] | 충족 [확인: 7.1 KB] |
| 소유자 시간 (G2 40 h 중) | 추가 [추정 2~4 h]: 설치 승인·도구 문제 확인 + Kotlin 재작성 검토 (재사용 4.3%라 사실상 신규 작성) | A + Wasm 미지원 기기 대응 판단 [추정 3~5 h] | 추가 0 h [추정]: 엔진·테스트 이미 존재, 에이전트 승격 작업 |
| 에이전트 작업 | 덧칠+ 로직 513줄 Kotlin 재작성 + 테스트 76건 재작성 | A와 같음 + JS 연동 코드 | 모듈화·판 묶음 연결 (M3 범위) |
| 총평 | 재사용 이득 22줄, 비용 큼 | 비용 최대, 지원 범위 최소 | **추천** |

- 소유자 시간 추정 근거: 구현 가능 기간 22일 (`baseline-values.md` 6장) 안에 설치·빌드 체계 구축이 들어가면 일정 위험 → 수치는 [추정], 실측 불가
- KMP 번들 수치: 공식 문서(U1~U6)에 크기 수치 없음 [확인: 열람] → 비공식 값만 존재, 판정 근거로 쓰지 않음

## 6. K5 스파이크 실측 (JS 경로 기준선, 설치 0)

- 환경: Node v24.11.1, Windows 10, 스크립트 = scratch (`…/scratchpad/m2/spike.js`, `fnlines.js`) — 프로젝트 파일 수정 없음
- 측정일: 2026-12-08, 1회 실행 값 (반복 측정 아님 → 기기·부하 따라 변동)

### 6.1 크기

| 대상 | 바이트 | gzip -9 | brotli |
|---|---:|---:|---:|
| `overpaint-engine.js` 원본 (686줄) | 30,310 | 9,249 | 8,061 |
| 주석 제거 | 26,634 | 7,358 | 6,445 |
| 주석 + 들여쓰기·빈 줄 제거 | 23,803 | 7,123 | 6,208 |
| `symbols.js` | 2,445 | 1,359 | - |
| 참고: `overpaint-order.html` (엔진 인라인 포함 화면 전체) | 73,269 | 22,136 | - |

- 주석 제거본 동작 대조: 13판 `verifyBoard` 결과 13/13 일치 [확인: 실행]
- 진짜 최소화(terser 등)는 설치 필요 → 미측정 (9장)

### 6.2 속도 (13판, `verifyBoard` = 전수 탐색 + 무추측 풀이기)

| 판 | n | K | verifyBoard (ms) | 정답 1판 플레이 + 클리어 연출 (ms) |
|---|---:|---:|---:|---:|
| p1 | 3 | 1 | 0.017 | 0.0129 |
| a2 | 5 | 4 | 0.079 | 0.0255 |
| b2 | 6 | 6 | 1.387 | 0.1094 |
| u1 (일 사양) | 5 | 6 | 1.467 | 0.0514 |
| 13판 평균 | - | - | **0.606** | **0.0386** |

- 전체 13행 = 부록 A-7
- 해석: 실행 시점 판정·힌트 비용 = 1판 1.5 ms 이하 → Wasm 성능 이점이 필요한 부하 아님 [추정: 저사양 기기 배수 미측정]

### 6.3 테스트 시간

- 덧칠 테스트 5파일 76건: pass 76 / fail 0, `duration_ms 2091.99`, real 2.184 s [확인: 실행 A-6]

## 7. ADR-6-01 웹 스택 (초안)

| 항목 | 내용 |
|---|---|
| 상태 | 제안 (팀장 3 채택 대기) |
| 날짜 | 2026-12-08 |
| 범위 | 덧칠 순서+ 규칙 엔진·풀이기의 웹 구현 언어·타깃 |

### 7.1 맥락

- 사업 = 웹 포털 P1 (D2), 앱·iOS 보류 → 웹 단독 배포 우선
- 등급분류 목표 = 빌드 < 10MB, 비네트워크, 자체 서버 없음 (D13)
- 구현 가능 기간 22일, G2 소유자 40 h, 코드 착수 = E0-0 + G0 후 (D6, D12-9)
- 8팀 JS 엔진 686줄 + 테스트 157건 통과 상태 [확인: `baseline-values.md` 4장]
- 이 PC에 JDK·Gradle·kotlinc 없음, 설치 = 메인 승인 필요

### 7.2 결정

1) 규칙 엔진 = JS(현 ES5 문법 유지 또는 ES2017로 정리), 8팀 `overpaint-engine.js`·`symbols.js` 승격
2) 모듈 형식 = 현 UMD 유지 (node 테스트 `require` + 브라우저 전역 동시 지원) — 구조 분할은 M3 결정
3) TypeScript 도입 = 보류 (컴파일러 설치 필요). 필요 시 JSDoc 주석 + 메인 승인 후 `tsc --checkJs`

### 7.3 대안

| 대안 | 기각 사유 |
|---|---|
| A. Kotlin/JS IR (KMP) | 재사용 4.3%로 사실상 재작성, JDK·Gradle 8.14+·Node/Yarn 다운로드 필요, 번들 크기 [미확인] |
| B. Kotlin/Wasm | A 비용 + Safari 18.2·Chrome 119 미만 미지원 (U3·U4), 성능 이점 불필요 (1판 ≤ 1.5 ms) |
| C. TypeScript 신규 작성 | 엔진·테스트 재작성 비용, 컴파일러 설치 필요. 타입 이점은 JSDoc으로 일부 확보 |

### 7.4 결과

- 장점: 설치 0, 테스트 157건 그대로 회귀 기준, 엔진 gzip 7.1 KB
- 단점: 정적 타입 없음 → 판 묶음 JSON 스키마 검사 테스트로 보완 (M3·M4 범위)
- 단점: 앱(Android 네이티브) 재개 시 코드 공유 없음 → 웹 래퍼(PWA·WebView)로 같은 JS 재사용 전제

### 7.5 되돌림 조건

1) 앱 경로 보류 해제 + 네이티브(Compose) 화면이 필요하다고 메인 결정 → KMP 재검토
2) 실행 시점 생성(판 생성기 브라우저 실행)이 결정되고 저사양 기기 측정에서 1판 생성 > 1 s → Wasm 재검토
3) 엔진 로직 > 2,000줄로 커져 타입 없는 유지 보수 결함이 테스트에서 반복 → TS 전환

### 7.6 근거

- 3.2 재사용 비율, 5장 비교표, 6장 실측
- `baseline-values.md` 1장 (D2·D4·D6), 6장 (D13), `commander-decisions.md` D13-2
- `01_core-rules-spec.md` 11장 (엔진 위치·테스트 명령)

## 8. ADR-6-02 InkGrid 코드 재사용 여부 (초안)

| 항목 | 내용 |
|---|---|
| 상태 | 제안 (팀장 3 채택 대기) |
| 날짜 | 2026-12-08 |
| 범위 | `C:\Project\InkGrid\core-domain` (main 23파일 1,028줄, test 14파일 48케이스) |

### 8.1 맥락

- 분석 3.1·3.2 판정 = "코어 엔진 수정 후 재사용, 이식 가능성 높음" [확인: `inkgrid-analysis.md`] → 단, 덧칠+ 채택(D4) 전 판정
- 덧칠+ 규칙 = 혼합 없음·순서 의존 (01 문서 1장) ↔ InkGrid = 혼합·순서 무관
- 체크리스트 차별 방향 "최대 재사용" 은 "증거로만" 단서 부착

### 8.2 결정

1) InkGrid Kotlin 코드 = **재사용 안 함** (이식·KMP 공유 모두 안 함)
2) InkGrid = 읽기 전용 참고 자료로만 유지: 확산 반경 개념, 반례 테스트 4건, `java.time` 의존 설계(UTC+9 일자 매핑) 아이디어
3) 반례 4건 → node 음성 테스트로 옮겨 "혼합 규칙 회귀" 방지 (M4 범위로 전달)

### 8.3 대안

| 대안 | 기각 사유 |
|---|---|
| A. core-domain 전체 KMP 공유 (commonMain) | 폐기 16파일 727줄 포함, 규칙 반대 (반례 1·2) |
| B. 수정 7파일만 KMP 공유 | 남는 규칙 로직 22줄, 대가 = Gradle·JDK 빌드 체계 |
| C. 수정 7파일을 JS로 번역 | 8팀 엔진에 이미 동등 기능 (`cross`·`sameGrid`·상태 객체) → 중복 |

### 8.4 결과

- 장점: 빌드 체계 1개 (node), InkGrid 수정 0, 규칙 단일 원본 = 01 문서 + 8팀 엔진
- 단점: 분석 3.1의 "수정 후 재사용" 판정과 다름 → 메인에 판정 갱신 요청 필요 (10장)
- 단점: InkGrid 테스트 인프라(JUnit) 경험 미활용

### 8.5 되돌림 조건

1) 규칙이 혼합형으로 바뀜 (예: "연쇄 번짐" 대조군이 채택되고 그 규칙이 InkGrid 혼합과 같음 [미확인: 연쇄 번짐 규칙 미열람]) → 재감사
2) 앱(Android) 재개 + 기존 InkGrid 앱 코드 재활용 결정 → B안 재검토
3) InkGrid 퍼즐 생성기(`tools/puzzlegen`, core-domain 밖)를 덧칠+ 생성에 쓰기로 결정 → 별도 감사 (이 문서 범위 밖)

### 8.6 근거

- 2장 전수표, 3.3 반례, 4장 테스트 벡터 표
- 원본 열람: `core-domain/src/main` 23파일, `src/test` `DiffusionEngineTest`·`GameplayUseCaseTest`·`SolutionVerifierTest` [확인: 열람]

## 9. 설치가 필요해 측정 못 한 지점

| # | 값 | 필요 설치·다운로드 | 대체 근거 |
|:---:|---|---|---|
| 1 | Kotlin/JS IR 덧칠 엔진 번들 KB | JDK + Gradle 8.14+ + Node/Yarn 자동 다운로드 | U9 (비공식) → [미확인] |
| 2 | Kotlin/Wasm 번들 KB·로딩 시간 | 같음 | U9 (비공식) → [미확인] |
| 3 | Kotlin 컴파일 시간·`commonTest` 실행 시간 | 같음 | 없음 |
| 4 | InkGrid core-domain 테스트 48건 재실행 | JDK + Gradle 래퍼 8.11.1 배포판 다운로드 (`gradlew` 실행 금지) | 원본 열람만 |
| 5 | terser 최소화 후 엔진 크기 | npm 패키지 설치 | 6.1 주석·공백 제거값 7.1 KB |
| 6 | 저사양 Android 실기 속도 | 기기·원격 도구 | 6.2 PC 값 [추정] |

- 보안 준수: 설치·다운로드·계정·커넥터 0건, `gradlew`/`gradlew.bat` 실행 0건, InkGrid 쓰기 0건 (읽기 명령만: `find`·`wc`·`grep`·`cat`·`sed -n`)

## 10. 기준값 인용

| 키 (`baseline-values.md`) | 값 | 이 문서 사용처 |
|---|---|---|
| D2 사업 모델 | 웹 포털 P1, 앱·iOS 보류, 자체 AdSense 금지 | 2.3 Interstitial 폐기, 7.1 |
| D4 게임 | 덧칠 순서+ 잠정, 연쇄 번짐 대조군 | 8.5 되돌림 1 |
| D6·D12-9 구현 착수 | E0-0 통과 + G0 (2027-01-31 [추정]) | 7.1 |
| G2 소유자 시간 | 40 h (2027-01-04 ~ 2027-03-29) | 5장 소유자 시간 |
| 현금 상한 | ≤ 80.15 USD | 3안 모두 현금 0 (무료 도구) [추정] |
| Poki 제출일 | 2027-03-30, 빌드 동결 2027-02-23 | 7.1 일정 위험 |
| D13 설계 제약 | < 10MB, 비네트워크, 자체 서버 없음 | 2.3 Percentile 폐기, 5장 |
| 6장 구현 가능 기간 | 22일 | 5장 |
| 8팀 테스트 | 157 / 0 | 4장, 7.4 |

메인 요청 (조용한 수정 안 함)

1) `inkgrid-analysis.md` 3.1 "코어 엔진 수정 후 재사용" → 덧칠+ 기준 "참고만" 갱신 여부 (근거 = 이 문서 3장)

## 부록 A. 측정 명령·실제 출력

A-1 줄 수 (`cd C:/Project/InkGrid/core-domain`)

```text
$ find src/main -name '*.kt' | xargs wc -l
   64 .../engine/CellVisual.kt          86 .../engine/ColorMixer.kt
   68 .../engine/DiffusionEngine.kt     31 .../engine/SolutionVerifier.kt
   42 .../model/Campaign.kt             35 .../model/ColorToken.kt
   40 .../model/DailyChallenge.kt       38 .../model/Geometry.kt
   50 .../model/Progress.kt             29 .../model/Puzzle.kt
   90 .../model/RewardCatalog.kt        70 .../usecase/BuildCampaignUseCase.kt
   27 .../usecase/CheckChapterRewardUseCase.kt   50 .../usecase/DailyDateUseCase.kt
   33 .../usecase/DailyRulesUseCase.kt  37 .../usecase/InterstitialPolicyUseCase.kt
   43 .../usecase/PercentileUseCase.kt  30 .../usecase/PlaceInkUseCase.kt
   30 .../usecase/ScoreStarsUseCase.kt  24 .../usecase/StreakRewardUseCase.kt
   37 .../usecase/UnlockNextUseCase.kt  44 .../usecase/UpdateStreakUseCase.kt
   30 .../usecase/VerifySolutionUseCase.kt
 1028 total
```

- 실제 출력은 파일당 1줄, 지면상 2열로 배치 (값 변경 없음)

A-2 플랫폼 의존

```text
$ grep -rn "^import java\|^import android\|Math\.\|System\.\|String.format\|synchronized\|@JvmStatic" main
model/RewardCatalog.kt:21:import java.util.Locale
usecase/DailyDateUseCase.kt:20:import java.time.Instant
usecase/DailyDateUseCase.kt:21:import java.time.LocalDate
usecase/DailyDateUseCase.kt:22:import java.time.ZoneOffset
usecase/DailyDateUseCase.kt:33:        return (Math.floorMod(days, count.toLong())).toInt()
usecase/UpdateStreakUseCase.kt:19:import java.time.LocalDate
usecase/UpdateStreakUseCase.kt:20:import java.time.temporal.ChronoUnit
```

A-3 분자 줄 위치

```text
$ grep -n "fun affectedCells\|^    }$\|fun computePattern" engine/DiffusionEngine.kt
30:    fun affectedCells(center: Pos, d: Diffusion, size: Int): Set<Pos> {
46:    }
49:    fun computePattern(
67:    }
model/Geometry.kt:22:data class Pos(val row: Int, val col: Int)
model/Geometry.kt:38:data class InkDrop(val pos: Pos, val color: BaseColor)
engine/SolutionVerifier.kt:25:    fun producesTargetPattern(playerInks: List<InkDrop>, puzzle: Puzzle): Boolean =
model/ColorToken.kt:22:enum class BaseColor { R, B, Y }
```

A-4 분모 (JS 함수별 코드 줄)

```text
$ node scratchpad/m2/fnlines.js docs/80_gameplay/prototypes/engine/overpaint-engine.js '{...}'
api=5 RULES=1 RULE_TEXT=6 PHASE=7 MARKS=1 DIRS=1 cross=8 crossIdx=3 paint=8 layerGrid=8 maxLayers=3
sameGrid=5 colorsOf=5 parseBoard=11 mismatchMarks=10 divergeBy=14 diverge=3 divergeAlt=8 newGame=5
copyState=6 hasSpare=1 phase=7 isTerminal=4 allowedActions=11 chipsLeft=5 fail=1 drop=13
rewindPreview=6 rewind=11 giveUp=6 retry=9 viewAnswer=6 usedSpare=1 gradeOf=1 grade=8 feedback=6
visibleCells=5 shapeCands=9 blankOk=3 firstBlank=5 permutations=10 solveAll=37 samePos=1 levelA=20
closure=17 fixedRelations=14 contradiction=21 levelB=19 needOrderCount=5 candidateStages=10
solveTrace=53 revealedPairs=12 verifyBoard=8 answerOf=4 hint=12 useHint=11 starsOf=4 ahaOf=10
CLEAR_STEP_MS=1 PENTA=1 clearMoment=12 LEVELS=50 boardOf=1 FIXTURES=4
확산(cross,crossIdx) 11
칠하기(paint) 8
비교(sameGrid) 5
판정(phase) 7
낙하(drop) 13
등급(gradeOf,grade,starsOf) 13
데이터(LEVELS,FIXTURES,boardOf) 55
클리어상수 2
합계(함수·상수 블록) 573
```

- 513 = 573 − 55 (데이터) − 5 (`api` = UMD 머리)
- 출력 줄바꿈은 지면상 조정 (값 변경 없음)

A-5 InkGrid 테스트 케이스 수

```text
$ for f in test/kotlin/com/inkgrid/domain/*.kt; do ... grep -c '@Test' ...; done   (파일 @Test 줄)
BuildCampaignUseCaseTest.kt 5 / CheckChapterRewardUseCaseTest.kt 4 / ColorMixerTest.kt 2
ComputeVisualTest.kt 2 / DailyDateUseCaseTest.kt 3 / DailyRulesUseCaseTest.kt 4
DiffusionEngineTest.kt 4 / GameplayUseCaseTest.kt 3 / InterstitialPolicyUseCaseTest.kt 5
PercentileUseCaseTest.kt 4 / SolutionVerifierTest.kt 2 / StreakRewardUseCaseTest.kt 2
UnlockNextUseCaseTest.kt 3 / UpdateStreakUseCaseTest.kt 5
$ grep -rh "@Test" test | wc -l
48
```

A-6 8팀 덧칠 테스트

```text
$ node --test overpaint-rules.test.js ... retest-boards.test.js (파일별)
overpaint-rules ℹ tests 29
overpaint-solver ℹ tests 21
overpaint-clear ℹ tests 11
overpaint-html ℹ tests 13
retest-boards ℹ tests 2
$ time node --test (5파일 함께)
ℹ tests 76  ℹ pass 76  ℹ fail 0  ℹ duration_ms 2091.9934
real 0m2.184s
```

A-7 스파이크 (`node scratchpad/m2/spike.js docs/80_gameplay/prototypes/engine/overpaint-engine.js`)

```text
[크기] 원본 bytes=30310 gzip9=9249 brotli=8061
[크기] 주석 제거 bytes=26634 gzip9=7358 brotli=6445
[크기] 주석+들여쓰기·빈 줄 제거 bytes=23803 gzip9=7123 brotli=6208
[줄] 전체=686 코드(빈 줄·주석 제외)=589 판 데이터(LEVELS~FIXTURES, 코드 줄)=55 로직 코드=534
[대조] 주석 제거본 verifyBoard 일치 13/13
[속도] node v24.11.1, 판 13개, 각 반복 측정 평균 ms
  p1 n=3 K=1 unique=true noGuess=true | verifyBoard(전수+풀이기) 0.017 ms | 정답 플레이+클리어 연출 0.0129 ms
  p2 n=3 K=2 unique=true noGuess=true | verifyBoard(전수+풀이기) 0.046 ms | 정답 플레이+클리어 연출 0.0201 ms
  p3 n=4 K=3 unique=true noGuess=true | verifyBoard(전수+풀이기) 0.036 ms | 정답 플레이+클리어 연출 0.0285 ms
  a1 n=5 K=3 unique=true noGuess=true | verifyBoard(전수+풀이기) 0.083 ms | 정답 플레이+클리어 연출 0.0196 ms
  a2 n=5 K=4 unique=true noGuess=true | verifyBoard(전수+풀이기) 0.079 ms | 정답 플레이+클리어 연출 0.0255 ms
  a3 n=5 K=4 unique=true noGuess=true | verifyBoard(전수+풀이기) 0.053 ms | 정답 플레이+클리어 연출 0.0157 ms
  b1 n=6 K=6 unique=true noGuess=true | verifyBoard(전수+풀이기) 0.612 ms | 정답 플레이+클리어 연출 0.0483 ms
  b2 n=6 K=6 unique=true noGuess=true | verifyBoard(전수+풀이기) 1.387 ms | 정답 플레이+클리어 연출 0.1094 ms
  f1 n=5 K=6 unique=true noGuess=true | verifyBoard(전수+풀이기) 1.072 ms | 정답 플레이+클리어 연출 0.0409 ms
  f2 n=5 K=6 unique=true noGuess=true | verifyBoard(전수+풀이기) 0.994 ms | 정답 플레이+클리어 연출 0.0416 ms
  f3 n=5 K=6 unique=true noGuess=true | verifyBoard(전수+풀이기) 1.027 ms | 정답 플레이+클리어 연출 0.0429 ms
  s1 n=5 K=6 unique=true noGuess=true | verifyBoard(전수+풀이기) 0.999 ms | 정답 플레이+클리어 연출 0.0450 ms
  u1 n=5 K=6 unique=true noGuess=true | verifyBoard(전수+풀이기) 1.467 ms | 정답 플레이+클리어 연출 0.0514 ms
[속도] 평균 verifyBoard 0.606 ms / 1판 플레이 0.0386 ms
```

- `로직 코드=534` (줄 단위 주석 제거) ≠ 분모 513 (함수 블록 기준, UMD 머리·닫는 줄 차이) → 비율 계산은 A-4 기준, 534 사용 시 22/534 = 4.1%
- 측정 방법: 각 판 1회 예열 후 `verifyBoard` 20회·플레이 200회 평균 (`process.hrtime`)
- scratch 경로: `C:\Users\whi21\AppData\Local\Temp\claude\b01342b1555cf385\65af76ea-50da-4b49-ab2b-030afcc86da6\scratchpad\m2\` (재부팅 시 삭제 가능 → 위 출력이 보존본)

A-8 도구 유무

```text
$ which java kotlinc gradle node
which: no java in (...)
which: no kotlinc in (...)
which: no gradle in (...)
/c/Program Files/nodejs/node
```

A-9 InkGrid 빌드 버전 (읽기 전용)

```text
$ grep -n "^kotlin\|^agp" gradle/libs.versions.toml ; grep -n distributionUrl gradle/wrapper/gradle-wrapper.properties
8:agp = "8.9.1"
9:kotlin = "2.0.21"
3:distributionUrl=https\://services.gradle.org/distributions/gradle-8.11.1-bin.zip
```

## 부록 B. 출처 (열람일 2026-12-08)

| # | URL | 사용 값 | 수준 |
|:---:|---|---|:---:|
| U1 | https://kotlinlang.org/docs/components-stability.html | Kotlin/JS Stable 1.3.0, Kotlin/Wasm Stable 2.5.0 | [확인] |
| U2 | https://kotlinlang.org/docs/js-overview.html | Kotlin/JS 출력 ES5·ES2015·ES2020, 구형 브라우저는 Kotlin/JS로 확장 | [확인] |
| U3 | https://kotlinlang.org/docs/wasm-faq.html | Chrome 119 / Firefox 120 / Safari 18.2, WasmGC·예외 처리 필요 | [확인] |
| U4 | https://raw.githubusercontent.com/WebAssembly/website/main/features.json | gc: Chrome 119·Firefox 120·Safari 18.2 / 예외(legacy): 95·100·15.2 | [확인] |
| U5 | https://kotlinlang.org/docs/gradle-configure-project.html | KGP 2.5.0 = Gradle 8.14~9.8.1, 컴파일러는 Gradle 데몬 JDK에서 실행 | [확인] |
| U6 | https://kotlinlang.org/docs/js-project-setup.html | Gradle 필수, Node.js·Yarn 자동 다운로드, 기본 Node 24.22.1, 운영 빌드 = DCE + 최소화 | [확인] |
| U7 | https://developer.android.com/develop/ui/views/layout/webapps/webview | WebView = Chromium 기반 엔진 | [확인] |
| U8 | https://kotlinlang.org/docs/wasm-overview.html | Wasm이 JS보다 빠를 수 있음 (수치 없음, 그래프만) | [확인] |
| U9 | https://slack-chats.kotlinlang.org/t/16144550/what-optimizations-can-are-still-yet-to-be-done-for-the-jetb?t=v2 / https://slack-chats.kotlinlang.org/t/15996748/introducing-a-new-project-i-m-working-on-for-a-few-weeks-kil | 커뮤니티 hello world: K/JS 422 KB, K/Wasm 497 KB + 17 KB (검색 요약, 원문 미열람) | [미확인] |
| L1 | `docs/00_foundation/inkgrid-analysis.md` 3.1·3.2·4.7 | 재사용 판정, 103 테스트 | [확인: 열람] |
| L2 | `docs/00_foundation/baseline-values.md` 1·2·4·6장 | D2·D4·D6·D13, G2 40 h, 80.15 USD, 157 테스트 | [확인: 열람] |
| L3 | `docs/80_gameplay/01_core-rules-spec.md` 1·2·5·11·12장 | 전이표·규칙 | [확인: 열람] |
