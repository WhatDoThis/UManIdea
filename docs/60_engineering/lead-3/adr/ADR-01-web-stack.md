# ADR-01 웹 스택: 규칙 엔진 = JS (8팀 엔진 승격), KMP·Wasm·TS 미채택

> 상태: **채택 (팀장 3, 2026-12-08)** → 부서장 채택 + E0-0 통과 후 확정
> 결론: 규칙 엔진·풀이기 = JS (현 ES5 문법 유지 또는 ES2017 정리, UMD), UI = DOM/SVG + Canvas 2D 웹 직접 구현, TypeScript = 보류
> 원자료: `members/inkgrid-kmp-reuse-audit.md` 7장 (M2 초안), 5·6장 비교·실측 / 레퍼런스 시사점 1·3·9 (`reference-implementations.md` 7장)

- 팀장 판정: 팀 차별 방향 "InkGrid Kotlin KMP 최대 재사용"은 **증거로 기각** (체크리스트 머리 단서 "근거 없으면 재사용 안 함도 정답")
- 팀원 간 충돌 정리: `members/work-breakdown.md` 의 KMP 경로(W03K·W10K~W12K·W80K) = **폐기**, TS 경로 = **JS 경로로 대체** (`work-breakdown.md` 팀장 정정)

## 1. 맥락

- 사업 = 웹 포털 P1 (D2), 앱·iOS 보류 → 웹 단독 배포 우선
- 등급분류 목표 = 빌드 < 10MB, 비네트워크, 자체 서버 없음 (D13)
- 구현 가능 기간 22일, G2 소유자 40 h, 코드 착수 = E0-0 + G0 후 (D6, D12-9)
- 8팀 JS 엔진 686줄 + 테스트 157건 통과 상태 [확인: `baseline-values.md` 4장]
- 이 PC에 JDK·Gradle·kotlinc 없음, 설치 = 메인 승인 필요

## 2. 결정

1) 규칙 엔진 = JS(현 ES5 문법 유지 또는 ES2017로 정리), 8팀 `overpaint-engine.js`·`symbols.js` 승격
2) 모듈 형식 = 현 UMD 유지 (node 테스트 `require` + 브라우저 전역 동시 지원) — 구조 분할은 M3 결정
3) TypeScript 도입 = 보류 (컴파일러 설치 필요). 필요 시 JSDoc 주석 + 메인 승인 후 `tsc --checkJs`

## 3. 대안

| 대안 | 기각 사유 |
|---|---|
| A. Kotlin/JS IR (KMP) | 재사용 4.3%로 사실상 재작성, JDK·Gradle 8.14+·Node/Yarn 다운로드 필요, 번들 크기 [미확인] |
| B. Kotlin/Wasm | A 비용 + Safari 18.2·Chrome 119 미만 미지원 (U3·U4), 성능 이점 불필요 (1판 ≤ 1.5 ms) |
| C. TypeScript 신규 작성 | 엔진·테스트 재작성 비용, 컴파일러 설치 필요. 타입 이점은 JSDoc으로 일부 확보 |

## 4. 결과

- 장점: 설치 0, 테스트 157건 그대로 회귀 기준, 엔진 gzip 7.1 KB
- 단점: 정적 타입 없음 → 판 묶음 JSON 스키마 검사 테스트로 보완 (M3·M4 범위)
- 단점: 앱(Android 네이티브) 재개 시 코드 공유 없음 → 웹 래퍼(PWA·WebView)로 같은 JS 재사용 전제

## 5. 되돌림 조건

1) 앱 경로 보류 해제 + 네이티브(Compose) 화면이 필요하다고 메인 결정 → KMP 재검토
2) 실행 시점 생성(판 생성기 브라우저 실행)이 결정되고 저사양 기기 측정에서 1판 생성 > 1 s → Wasm 재검토
3) 엔진 로직 > 2,000줄로 커져 타입 없는 유지 보수 결함이 테스트에서 반복 → TS 전환

## 6. 근거

- `members/inkgrid-kmp-reuse-audit.md` 3.2 재사용 비율, 5장 비교표, 6장 실측
- `baseline-values.md` 1장 (D2·D4·D6), 6장 (D13), `commander-decisions.md` D13-2
- `01_core-rules-spec.md` 11장 (엔진 위치·테스트 명령)

## 팀장 추가 근거

| 항목 | 값 | 출처 |
|---|---|---|
| 엔진 gzip (원본) | 9,249 B | [확인: 팀장 재실행 node zlib level 9, 2026-12-08] |
| 덧칠 테스트 76건 | pass 76 / fail 0, 2,170.8 ms | [확인: 팀장 재실행] |
| CMP Wasm 웹 실측 | 압축 해제 15,205 KB (회의 앱, 게임 아님) | `reference-implementations.md` 부록 B-2 |
| Kotlin/Wasm 최소 브라우저 | Chrome 119 / Firefox 120 / Safari 18.2 | https://kotlinlang.org/docs/wasm-faq.html [확인: M1·M2 열람] |
| Kotlin/JS IR 번들 | [미확인] (Gradle·JDK 설치 필요, 측정 금지) | https://kotlinlang.org/docs/js-ir-compiler.html (DCE 시 수 KB 서술만) |
