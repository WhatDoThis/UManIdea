# ADR-03 InkGrid core-domain 재사용 여부: 재사용 안 함 (읽기 전용 참고)

> 상태: **채택 (팀장 3, 2026-12-08)** → 부서장 채택 후 메인에 `inkgrid-analysis.md` 3.1 판정 갱신 요청
> 결론: InkGrid Kotlin 코드 이식·KMP 공유 모두 안 함. 23파일 = 재사용 0 / 수정 7 / 폐기 16, 덧칠+ 로직 재사용 가능 줄 = 22 / 513 = **4.3%**, 반례 3건 (혼합 ↔ 덮어쓰기, 순서 무관 ↔ 순서 의존, 토글 ↔ 되감기)
> 원자료: `members/inkgrid-kmp-reuse-audit.md` 2~4장 (전수표·대응표·반례·테스트 벡터), 8장 (M2 초안)

| 항목 | 내용 |
|---|---|
| 상태 | 제안 (팀장 3 채택 대기) |
| 날짜 | 2026-12-08 |
| 범위 | `C:\Project\InkGrid\core-domain` (main 23파일 1,028줄, test 14파일 48케이스) |

## 1. 맥락

- 분석 3.1·3.2 판정 = "코어 엔진 수정 후 재사용, 이식 가능성 높음" [확인: `inkgrid-analysis.md`] → 단, 덧칠+ 채택(D4) 전 판정
- 덧칠+ 규칙 = 혼합 없음·순서 의존 (01 문서 1장) ↔ InkGrid = 혼합·순서 무관
- 체크리스트 차별 방향 "최대 재사용" 은 "증거로만" 단서 부착

## 2. 결정

1) InkGrid Kotlin 코드 = **재사용 안 함** (이식·KMP 공유 모두 안 함)
2) InkGrid = 읽기 전용 참고 자료로만 유지: 확산 반경 개념, 반례 테스트 4건, `java.time` 의존 설계(UTC+9 일자 매핑) 아이디어
3) 반례 4건 → node 음성 테스트로 옮겨 "혼합 규칙 회귀" 방지 (M4 범위로 전달)

## 3. 대안

| 대안 | 기각 사유 |
|---|---|
| A. core-domain 전체 KMP 공유 (commonMain) | 폐기 16파일 727줄 포함, 규칙 반대 (반례 1·2) |
| B. 수정 7파일만 KMP 공유 | 남는 규칙 로직 22줄, 대가 = Gradle·JDK 빌드 체계 |
| C. 수정 7파일을 JS로 번역 | 8팀 엔진에 이미 동등 기능 (`cross`·`sameGrid`·상태 객체) → 중복 |

## 4. 결과

- 장점: 빌드 체계 1개 (node), InkGrid 수정 0, 규칙 단일 원본 = 01 문서 + 8팀 엔진
- 단점: 분석 3.1의 "수정 후 재사용" 판정과 다름 → 메인에 판정 갱신 요청 필요 (10장)
- 단점: InkGrid 테스트 인프라(JUnit) 경험 미활용

## 5. 되돌림 조건

1) 규칙이 혼합형으로 바뀜 (예: "연쇄 번짐" 대조군이 채택되고 그 규칙이 InkGrid 혼합과 같음 [미확인: 연쇄 번짐 규칙 미열람]) → 재감사
2) 앱(Android) 재개 + 기존 InkGrid 앱 코드 재활용 결정 → B안 재검토
3) InkGrid 퍼즐 생성기(`tools/puzzlegen`, core-domain 밖)를 덧칠+ 생성에 쓰기로 결정 → 별도 감사 (이 문서 범위 밖)

## 6. 근거

- `members/inkgrid-kmp-reuse-audit.md` 2장 전수표, 3.3 반례, 4장 테스트 벡터 표
- 원본 열람: `core-domain/src/main` 23파일, `src/test` `DiffusionEngineTest`·`GameplayUseCaseTest`·`SolutionVerifierTest` [확인: 열람]

