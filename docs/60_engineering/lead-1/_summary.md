# 설계 부서 팀장 1 요약 (덧칠 순서+ 기술 설계, vanilla TS + Canvas 2D 안)

> **구판 (검수 3회차 표기, 2026-12-08)**: 팀장 1 원 제출 시점 요약 = 참고만. 현행 = `docs/60_engineering/_summary.md` (채택 = 기준안 2안 98 / 110, 1안 83 = 본문 골격만, 구현 창 ≤ 14작업일). 아래 수치 (G2 소유자 h 36.60, 단일 번들 등) = 갱신 안 함

## 결론 (3줄 이내)

- vanilla TS + Canvas 2D·런타임 의존성 0·빌드 시 생성 팩 내장·`PortalAdapter` 단일 번들 → 코어+1년 팩 gzip 29,372 B (Poki 초기 5 MB 의 0.6%) [확인: 실행]
- 채점 135 → 133 / 140 (검수 1회차 D3 정정, 재작업 0), InkGrid 코드 미재사용 (main 1,028줄·48테스트 이식 0, 검수 1회차 정정: 구 1,084 재현 불가), G2 소유자 h 최대 36.60 ≤ 40
- 미해결 핵심 = 저사양 Android 첫 상호작용 실측 0, IP-08 2027-01-31 시 코드 기간 22일 부족

## 결정 사항

| # | 결정 | 근거 | 확인 수준 |
|:---:|---|---|---|
| 1 | 스택 = vanilla TS + Canvas 2D, 의존성 0, 형 문법 지울 수 있는 것만 | PixiJS gzip 282,430 B ↔ 코어 8,320 B, 형 제거 850→850 B (ADR-001) | [확인: 실행·bundlephobia] |
| 2 | 보드 = 빌드 시 Python 생성 → v2 팩 내장, 기기 생성 0 | 토·일 판당 287~294 ms·수율 0.23%, 1년 팩 gzip 17,382 B (ADR-002) | [확인: 실행] |
| 3 | `aha_*` 빌드 시 계산, `hint` 용 `solveTrace` 런타임 유지 | `hint`·`ahaOf` → `solveTrace` 호출 (549·583행) | [확인: 실행 grep] |
| 4 | InkGrid 미재사용, 설계 참고 2건 | 규칙 불일치 7/9, main 1,028줄 재사용 0 (재사용률 0.0% = 0 / 1,028), 48테스트 이식 0 (ADR-003, 검수 1회차 정정) | [확인: 실행 wc·grep] |
| 5 | 포털 = `PortalAdapter` + Poki/CG/GD/mock, 단일 번들 실행 시 판별 | 제출본 = 동결본 1개 (D12-8) (ADR-004) | [제안] |
| 6 | 테스트 = `node:test` 5계층, 157 → 재사용 17·이식 49·재작성 14·폐기 77 | ADR-005, `test-strategy.md` | [확인: 실행] |
| 7 | 오디오 = Web Audio 합성, 파일 0, 음소거 3경로 | ADR-006 | [확인: 열람] |
| 8 | 성능 예산 = 초기 ≤ 100 KB gzip, 로딩 < 10초, 첫 상호작용 ≤ 5초 | Poki W2·RAIL W7 | 크기 [확인] / 시간 [미확인] |
| 9 | 저장 = localStorage 단일 키 + 버전 + 이전 + 손상 보관 + 메모리 폴백 | Poki try/catch, Safari iframe 1/10 | [확인: 열람] |
| 10 | 앱 보류 (D2), 재개 시 TWA 1순위, iOS 래퍼 = 4.2 + Apple 99 USD > 80.15 USD | `architecture.md` 9장 | [확인: 열람] / 비용 [미확인] |
| 11 | 보조 호스팅 = Cloudflare Pages 1순위, GitHub Pages 2순위, Netlify 제외 | 공식 한도 문서 | [확인] / 대역폭 [미확인] |

## 산출물

| 파일 | 내용 |
|---|---|
| `docs/60_engineering/lead-1/reference-implementations.md` | 15개 사례 × 7속성, 포털 3사 요구, 시사점 8개 |
| `docs/60_engineering/lead-1/architecture.md` | 모듈·인터페이스·JSON Schema·상태 기계·예산·저장·보안·앱 경로 |
| `docs/60_engineering/lead-1/adr/` (README + ADR-001~006) | 스택·생성 위치·InkGrid·포털 SDK·테스트·오디오 |
| `docs/60_engineering/lead-1/test-strategy.md` | 5계층, 157 판정표, P1~P14·V1~V10·M1~M12·X1~X4 |
| `docs/60_engineering/lead-1/build-and-deploy.md` | 빌드 7단계, 상한 B1~B6, 호스팅 비교, 포털 제출·릴리스 R1~R16 |
| `docs/60_engineering/lead-1/work-breakdown.md` | WBS 37행, 간트, D6 분리, 소유자 h 검증 |
| `docs/60_engineering/lead-1/spike-results.md` + `spike/` | 크기·속도·Canvas 스케치 실측 원문 |
| `docs/60_engineering/lead-1/_scorecard.md` | 28항목 133점 (검수 1회차 정정), 충돌 6건 취합 결정 |
| `docs/60_engineering/lead-1/members/` | 팀원 원자료 6건 + 스파이크 |

## 미해결·위험

| # | 항목 | 영향 | 처리 |
|:---:|---|---|---|
| 1 | 360px 저사양 Android 첫 상호작용 실측 0 (A5 3점) | 예산 검증 불가 | G2 C-15 |
| 2 | IP-08 2027-01-31 [추정] → 코드 22일 < 에이전트 5.0주 | 구현 종료 02-22 위험 | **메인 결정**: IP-08 앞당김 / 범위 축소 / 병렬 |
| 3 | SDK 원격 스크립트 승인 (#4) | Poki 어댑터 차단 | D-06 → 메인 → 사용자 |
| 4 | tsc 설치 승인 | 형 검사 생략 | 메인 → 사용자 |
| 5 | 포털 iframe 에서 부모 출처 판별 가능 여부 | 단일 동결본 판별 | 제출 전 포털 문서 |
| 6 | Poki 거절 시 CG·GD 코드 (G3) ↔ 동결본 원칙 | 재신청 여부 | 3팀 |
| 7 | 기초 분석 "InkGrid 수정 후 재사용" 과 반대 결론 | foundation 문서 불일치 | 메인 보고 |
| 8 | 연쇄 번짐 규칙 명세 없음 (동결본만) | `ChainRules` | 8팀 |
| 9 | 저장 키 이름·별 저장·보상 광고 사용 | 저장·광고 세부 | 5부서·1팀 |
| 10 | GCRB 신청 소유자 1.0 h 전략 표 미등재 | 소유자 h | 9팀 |

## 다음 팀에 넘기는 입력

- 부서장: `_scorecard.md` 133/140 (검수 1회차), 차별점 = 실측 바이트 단위 근거 (단일 동결본 3포털 결정 = 검수 치명 ① 로 철회, ADR-004 3장)
- 8팀 (E0-0 + IP-08 후): `architecture.md` 2·3·4장 인터페이스·스키마, `test-strategy.md` TDD 순서, `work-breakdown.md` C-01~C-17
- 5부서: 저장 키 합의 (`overpaint-plus` + `.v`), 광고 시간 초과 값, 별 저장 여부
- 3팀: 동결 후 변경·Poki 거절 시 재신청 여부, SDK 개인정보 검토
- 메인: 위험 #2 결정, 승인 3건 (#4 SDK, tsc, 호스팅 계정)
