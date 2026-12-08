# ADR-102 사업 모델 = 웹 포털 수익 배분 (Poki → 거절 시 CrazyGames + GameDistribution)

| 항목 | 내용 |
|---|---|
| 문서 ID | `ADR-102` |
| 상태 | 초안 |
| 대상 독자 | 구현팀, 검수팀, 메인 |
| 정본 범위 | 이 결정의 맥락, 대안, 되돌림 조건. 결정 원문 = [결정 기록](../../00_foundation/commander-decisions.md) |
| 관련 문서 | [ADR 색인](README.md), [PRD](../PRD.md) |
| 최종 수정일 | 2026-12-08 |

| 결정 정보 | 내용 |
|---|---|
| 결정 상태 | **채택, Poki 독점 조건 미결 (PTL-01)** |
| 결정일 | 2026-12-07 |
| 결정 ID | D2, D12-4, D14-3/MD5 (관련 D1, D8, D13-1, D14-3/MR-08) |
| 한계 | 금전 기대값은 중단보다 낮음. 채널 역할 = 수요 측정, 수익 = 미확인 |

## 한눈에 보기

1) **무엇**: 어디서 어떻게 게시할지에 대한 결정
2) **결론**: 웹 포털 광고 수익 배분, Poki 먼저. 금전 기대값은 중단보다 낮음
3) **할 일**: 보안 승인 (대기)과 독점 조건 (PTL-01) 결정

## 1. 맥락

- 주목표 = 저비용 검증 실험, 수익 사업은 관문 통과 후 재채점 (D1)
- 상한 = 현금 ≤ 80.15 USD (2027-08-31까지), 소유자 88 h ([기준값 2·3장](../../00_foundation/baseline-values.md))
- 필요한 것 = 2027-08-31 전에 플레이 시간·재방문을 잴 수 있는 채널 ([9팀 03 1.3](../../85_strategy/03_strategy-verdict.md))

## 2. 대안 비교

| 속성 | **A. 포털 (P1)** | B. 자체 웹 광고 (P0) | C. 워크북 판매 (P5a) | D. 중단 |
|---|---|---|---|---|
| 경로 점수 (기본 가중) | 57.00 | 55.00 | **63.00** | - |
| 기한 내 행동 지표 | 있음 (Poki Player Fit, CG Basic) | 없음 (유입 0) | 없음 (판매 수만) | 없음 |
| 유입 | 심사·선별 뒤 포털 이용자 | 자체 확보 | 검색 노출 | - |
| 판정 | **채택** | 금지 (D12-4) | 재채점 후보 | 기각 (D1) |

- 출처 = [9팀 02 4.3~4.5](../../85_strategy/02_business-paths.md), [9팀 03 1.3, 1.4](../../85_strategy/03_strategy-verdict.md). 앱, iOS, 유료 유입 = 보류 (D2)
- 점수 1위는 워크북. 포털은 "행동 지표 + 상한 안" 필터로 선정, 필터 도입 = 점수 공개 **뒤** ([9팀 02 4.5](../../85_strategy/02_business-paths.md))

| 포털 조건 | Poki | CrazyGames | GameDistribution |
|---|---|---|---|
| 수익 배분 | 직접 유입 100%, Poki 유입 50:50 | 비율 미공개 | 순수익 33% |
| 독점 | 웹 독점 기본 5년 (참고치, 계약서 [미확인]) | 비독점 기본 | 비독점 |
| 해지 뒤 | [미확인] | 최대 1년 게시 유지 가능 | 무기한, 30일 통지 해지 |

- 출처 = [3팀 05 2.1·결론](../../30_legal/05_web-portal-and-similarity.md) [확인-원문: 3팀장, 도구 요약]

## 3. 결정

1) Poki 먼저 제출 (2027-03-30), 거절 시 CrazyGames + GameDistribution (D2, [기준값 1·2장](../../00_foundation/baseline-values.md))
2) 자체 AdSense 운영 금지 (D2, D12-4)
3) G2 동결 빌드 어댑터 = Poki + mock, 거절 시 재동결·재신청 (D14-3/MD5)
4) 원격 SDK·Poki Inspector 업로드 = 사용자 보안 승인 대기, 기한 2027-01-04, 승인 전 mock 만 (D14-3/MR-08)

```mermaid
flowchart LR
  A{보안 승인} -->|미승인| X([전 포털 제출 불가, mock 만])
  A -->|승인| B{독점 조건 PTL-01 결정}
  B -->|미결| H([Poki 신청 보류])
  B -->|결정| P{Poki 채택}
  P -->|예| G([게재·실측])
  P -->|거절·30일 무회신| R[재동결·재신청 → CG + GD]
```

- 보류 = [3팀 04 0.3](../../30_legal/04_risk-register.md), 30일 무회신 = [9팀 03 3.3 K6](../../85_strategy/03_strategy-verdict.md). 등급·출시 전 조건은 [ADR-104-rating-category.md](ADR-104-rating-category.md)

## 4. 결과

| 구분 | 내용 |
|---|---|
| 좋은 점 | 유료 유입 없이 외부 실측 가능, G2 계정 생성 0·원격 출처 1개 ([ADR-004 3장](../../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md)) |
| 대가 | Poki 독점 시 CG, GD, 자체 웹 게시 불가 [추정] ([3팀 05 3장](../../30_legal/05_web-portal-and-similarity.md)) |
| 대가 | 거절 분기 = 코드 8 h + 재동결 2 h [추정] + 재신청 비용·기간 [미확인] ([ADR-004 3장](../../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md)) |
| 대가 | 자체 분석 불가, 지표 = 포털 통계 의존 ([3팀 05 3장](../../30_legal/05_web-portal-and-similarity.md)) |

## 5. 불리한 근거·위험

| # | 내용 | 출처 |
|:---:|---|---|
| 1 | **금전 기대값: 중단 0 > C→A −267.8 USD**. 양수 조건 = k > 2.577 또는 V1 ≥ 91.19 USD/월, 근거 0건 | [기준값 4장](../../00_foundation/baseline-values.md), [9팀 03 1.2](../../85_strategy/03_strategy-verdict.md) |
| 2 | 사업성 A 13 / B 12 (50점) = 14 이하 중단 구간. 메인 = D1 범위 안으로 판정 유지 | D13-1, [2팀 요약 1장](../../20_business/_summary.md) |
| 3 | 현금 손익분기 12,431 플레이/월, 시간 포함 105,649 (2팀) / 104,052 (9팀 a1, r0.5) | [기준값 2.1, 4장](../../00_foundation/baseline-values.md) |
| 4 | 손익분기 도달 근거 0건, 포털 추론 퍼즐 실측 0 | [2팀 요약 1·4장](../../20_business/_summary.md) |
| 5 | PTL-01 미결: 메인 결정 요청일 2026-12-31 + Q-L9 회신 필요 | [3팀 04 0.3](../../30_legal/04_risk-register.md) |
| 6 | 재신청이 신규 수수료와 같다고 가정하면 2회 66,000~99,000원 → 상단은 상한 90,000원 초과 [계산, 가정 미확인] | [기준값 3장](../../00_foundation/baseline-values.md) 단가 × 2 |
| 7 | CG Basic 단계 = 광고 없음 → 수익 0 | [9팀 03 2장](../../85_strategy/03_strategy-verdict.md) |

- k = 실험 통과 뒤 사업 성공 확률의 배수, V1 = 웹 월 수령액 기준 입력 (9팀 정의)

## 6. 되돌림 조건

1) 보안 승인 미취득 → 포털 경로 불성립, D2 재검토 요청 ([ADR-004 8.2 #1](../../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md))
2) Player Fit 미달 (평균 ≤ 3분 또는 3분 초과 < 25%) → 수익 목적 종료, CG 로 이동하지 않음 ([9팀 03 2.1·3.2 K6P](../../85_strategy/03_strategy-verdict.md))
3) CG 분기 K7, K8, K9, K9b 발동 → 수익 목적 종료 ([9팀 03 3.2](../../85_strategy/03_strategy-verdict.md))
4) 관문 통과 → 수익 사업 재채점, 워크북·신디케이션과 비교 ([9팀 03 1.3](../../85_strategy/03_strategy-verdict.md))

## 7. 관련 요구

- FR-22, FR-23, FR-24, FR-28
- NFR-02, NFR-03, NFR-13
- CON-02, CON-03, CON-04, CON-05, CON-06
- GATE-G2, GATE-G3

- 내용 = [PRD](../PRD.md), 연결 = [추적표](../traceability.md)

## 8. 출처

- [결정 기록 D1, D2, D8, D12, D13, D14-3](../../00_foundation/commander-decisions.md)
- [기준값 1~4·7.4](../../00_foundation/baseline-values.md)
- [9팀 03 1~3장](../../85_strategy/03_strategy-verdict.md)
- [9팀 02 4장](../../85_strategy/02_business-paths.md)
- [2팀 요약 1, 2, 4장](../../20_business/_summary.md)
- [3팀 05 2·3장](../../30_legal/05_web-portal-and-similarity.md)
- [3팀 04 0.3](../../30_legal/04_risk-register.md)

## 용어

| 용어 | 뜻 |
|---|---|
| Player Fit | Poki 가 500명에게 노출해 플레이 시간을 재는 검사 |
| PTL-01 | Poki 독점 조건에 관한 3팀 위험 번호 |
| CG, GD | CrazyGames, GameDistribution |

- 전체 용어 = [용어집](../glossary.md)

## 변경 이력

| 버전 | 일자 | 내용 |
|---|---|---|
| 0.1 | 2026-12-08 | 7팀 통합 1회차: 팀원 초안을 팀장이 통합, 검수 전 |
