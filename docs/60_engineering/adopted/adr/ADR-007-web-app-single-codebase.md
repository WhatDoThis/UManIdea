# ADR-007 웹+앱 단일 코드베이스: 웹 포털 빌드 1종, 앱 경로 보류 (재개 시 TWA 1순위)

> 결정: **지금 = 포털 웹 단일 번들 + mock 빌드만**, 앱 전부 보류 (D2). 재개 시 순서 = PWA 검토 → Android TWA → iOS 래퍼(4.2 대응 조건 충족 시만)
> 구분: **보완본 ADR (기준안 = 2안 재판정)** / 상태: 제안 · 2026-12-08 (승인 = 메인) / 메인 결정 기록: - / 작성: 설계 부서장 (6부서 규칙 "웹+앱 단일 코드베이스 대안 비교 → ADR")
> 우선 규칙: 통합 본문(`lead-1/`) ↔ 보완본(`adopted/`) 충돌 시 **보완본 우선**, 단 형·시그니처 정의 = `lead-1/architecture.md` 2.5 우선 (`docs/60_engineering/_adoption.md` 2장)
> 검수 3회차 정정 (2026-12-08): Q14-6 = 머리 우선 규칙 1줄 추가, Q6 = 상태 줄 메인 결정 기록 칸
> 검수 2회차: 도메인 11.81 USD/년 출처 = `baseline-values.md` 3장 ← 2팀 `20_business/01_market-and-benchmarks.md` 294행 (porkbun .com 등록가 [확인], 주기 [추정: 연])
> 원자료: 채택안 `lead-1/architecture.md` 9장 + 팀장 2 `architecture.md` 10장 (Capacitor·데스크톱 래퍼 행 병합)

## 1. 맥락

- 사업 = 웹 포털 P1, 앱·iOS·유료 유입 보류 (D2)
- 현금 ≤ 80.15 USD (D8), Apple 개발자 연 99 USD [확인: https://developer.apple.com/programs/ 열람 2026-12-08] → 상한 초과
- Poki 웹 독점 기본 5년 참고치 (3팀 결정 15) → 자체 PWA 공개와 충돌 가능
- iOS 4.2 최소 기능: "재포장 웹사이트" 수준 앱 거절 위험 [확인: https://developer.apple.com/app-store/review/guidelines/]

## 2. 선택지 비교

| 대안 | 재사용 | 스토어 | 4.2 위험 | 비용 | 판정 |
|---|---|---|:---:|---|:---:|
| A 포털 웹 단일 번들 | 100% | 없음 | - | 0 | **채택 (현재)** |
| B PWA 자체 호스팅 | 100% + 매니페스트·SW | 없음 | - | 도메인 11.81 USD/년 [확인: 기준값 3장, 주기 추정] | 보류 (Poki 독점·자체 AdSense 금지 → 수익 0) |
| C Android TWA | 웹 100% + 껍데기, Digital Asset Links | Play | - | Play 1회 25 USD [확인] | 재개 시 1순위 |
| D Capacitor (iOS·Android) | 웹 + 네이티브 런타임 | 둘 다 | **높음** | Apple 99 USD/년 [확인] | 조건부 |
| E Cordova | 웹뷰 래퍼 | 둘 다 | 높음 | 같음 | 기각 (D 의 이전 세대 [미확인]) |
| F Electron·Tauri | 브라우저 동봉 | PC | - | 크기 ↑ | 기각 (포털 모델 무관) |
| G 네이티브 재작성 (KMP 포함) | 규칙 명세만 | 둘 다 | 낮음 | 개발 h 큼 | 기각 (ADR-003) |

## 3. 결정 · 결과

- A 채택, 플랫폼 차이 = 어댑터 경계에만 (`PortalAdapter`·`SavePort`), 앱 추가 시 `StorePort`·`HapticPort` 신설, L1·L2 변경 0 [제안]
- iOS 제출 조건 = 채택안 9장 표 6개 전부 충족 (전 판 내장·오프라인 = 충족 / 네이티브 기능·별도 콘텐츠·개인정보 매니페스트·현금 상한 = 미충족)

## 4. 되돌림 조건

1) 관문 통과 후 수익 사업 승격 + 메인이 D2 보류 해제
2) Poki 거절 + CG·GD 수익 기준 미달 → TWA 재검토
3) 현금 상한 재설정 (Apple 연회비 수용)

## 5. 대가 · 위험 (검수 1회차 신설)

| # | 위험 | 대응 |
|:---:|---|---|
| 1 | 앱 보류 → 모바일 설치형 유입 0 | 포털 모바일 웹으로 대체 (360px 기준 설계) |
| 2 | Poki 웹 독점 기본 5년 → PWA·TWA 재개 제약 | 계약서 확인 = 3팀 [미확인] |
| 3 | iOS 4.2 거절 | 표 D = 조건 6개 충족 시만 |
| 4 | 현금 상한 (Apple 99 USD/년 > 80.15 USD) | 되돌림 조건 3) 전까지 iOS 0 |

## 6. 출처

- https://developer.apple.com/programs/ ("$99 annual membership") [확인: 열람 2026-12-08]
- https://support.google.com/googleplay/android-developer/answer/6112435 ("US$25 one-time registration fee") [확인: 열람 2026-12-08]
- https://developer.apple.com/app-store/review/guidelines/ 4.2 [확인: 채택안 9장 열람]
- 도메인 11.81 USD: `docs/00_foundation/baseline-values.md` 3장 "도메인 11.81 USD/년, 2팀" ← `docs/20_business/01_market-and-benchmarks.md` 294행 (https://porkbun.com/tld/com 2026-12-05 재열람, 등록가 [확인] / 갱신 주기 [추정: 연], 갱신가 추정 상한 20 USD) [확인: 열람 2026-12-08]
- `lead-1/architecture.md` 9장, 팀장 2 `architecture.md` 10장 [확인: 열람]
