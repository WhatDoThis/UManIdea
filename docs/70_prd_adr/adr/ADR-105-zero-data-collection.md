# ADR-105 개인정보 = 게임 자체 수집 0, 저장 = 기기 localStorage

| 항목 | 내용 |
|---|---|
| 문서 ID | `ADR-105` |
| 상태 | 초안 |
| 대상 독자 | 구현팀, 검수팀, 메인 |
| 정본 범위 | 이 결정의 맥락, 대안, 되돌림 조건. 결정 원문 = [결정 기록](../../00_foundation/commander-decisions.md) |
| 관련 문서 | [ADR 색인](README.md), [PRD](../PRD.md) |
| 최종 수정일 | 2026-12-09 |

| 결정 정보 | 내용 |
|---|---|
| 결정 상태 | **채택, 법적 효과 = [추정]** |
| 결정일 | 2026-12-08 |
| 결정 ID | D13-3 (02-7), 기준값 6장 (관련 D2, D12-4, D13-2, D14-3/MR-08, [기준값 7.3](../../00_foundation/baseline-values.md)) |
| 한계 | 범위 = 게임 자체 코드. 포털 SDK 가 처리하는 데이터는 별개이며 [미확인]. 법률자문 아님 |
| 인용 문서 상태 | 인용한 4, 5, 6부서 문서 = 검수 미통과 (3회 상한) + 정정 1회, 조건부 인계 (D14) |

## 한눈에 보기

1) **무엇**: 이용자 데이터를 어떻게 다룰지에 대한 결정
2) **결론**: 게임 자체 코드 수집 0, 기기 localStorage 만 사용. 포털 SDK 처리분은 별개이며 [미확인]
3) **할 일**: 3팀이 포털 SDK 조건 판정 (2027-01-04)

## 1. 맥락

- 유료 자문 제외 (D8) → GDPR 27조 대리인 확인 = 무료 경로 없음 ([3팀 06 4.1 02-7](../../30_legal/06_free-path-reclass.md))
- 웹은 EEA 접속을 막을 수 없음 → EEA·영국 규정이 출시 전 과제 ([3팀 02 결론 2](../../30_legal/02_privacy-and-consumer.md))
- Poki = 외부 요청 기본 차단·개인정보 수집 금지, GameDistribution = 추적 소프트웨어 금지 ([3팀 05 2.3](../../30_legal/05_web-portal-and-similarity.md))

## 2. 대안 비교

| 속성 | **A. 자체 수집 0** | B. 식별자 없는 집계 분석 | C. 계정, 서버, 자체 분석 |
|---|---|---|---|
| 기기 밖 전송 (자체) | 0 | 집계값 | 식별자·기록 |
| 포털 약관 | 충돌 없음 [추정] | 도구별 승인 필요 (Poki) | Poki GA 승인 불가, GD 금지 |
| 처리자 의무 | 최소 [추정] | 도구 해당성 확인 필요 | 발생 [추정] |
| 자체 서버 통신 0 (D13-2) | 충족 | 전송 방식에 따라 충돌 | 충돌 |
| 얻는 지표 | 포털 통계 + 실험 기록지 | 자체 집계 | 개인별 재방문 |
| 판정 | **채택** | 미채택 | 미채택 |

- 출처 = [3팀 05 2.3, 4장](../../30_legal/05_web-portal-and-similarity.md), [3팀 02 7장](../../30_legal/02_privacy-and-consumer.md), [6부서 보완본 1, 9장](../../60_engineering/adopted/architecture-addendum.md)

## 3. 결정

1) 계정, 자체 분석, 자체 광고 없음, 자체 코드 수집 0 ([기준값 6장](../../00_foundation/baseline-values.md))
2) 저장 = localStorage ([기준값 6장](../../00_foundation/baseline-values.md))
3) GDPR 27조 대리인 = 수집 0 설계로 비해당 처리 [추정] (D13-3)
4) 일반 대상, 비개인화 기본, 아동 지향 연출 금지 ([추정], [기준값 7.3](../../00_foundation/baseline-values.md))

| 데이터 | 처리 주체 | 상태 |
|---|---|---|
| 진행, 별, 스트릭, 설정 | 기기 안 localStorage | 설계 ([6부서 본문 7.2, 8.2](../../60_engineering/lead-1/architecture.md)) |
| 광고 식별자, 동의, 접속 정보 | 포털 SDK | **[미확인]**: 항목, 동의 신호, 국외 이전 (U-64, PRV-04) |
| E0-0·E0 참가자 기록 | 사람 기록지, 원격 수집 0 | 이 ADR 범위 밖 ([6부서 보완본 9장](../../60_engineering/adopted/architecture-addendum.md)) |

## 4. 결과

| 구분 | 내용 |
|---|---|
| 좋은 점 | 개발자 보유 개인정보 ≈ 0 [추정], 서버, 유출 통지 부담 축소 ([3팀 02 결론 6, 7장](../../30_legal/02_privacy-and-consumer.md)) |
| 좋은 점 | 한국 기준 첫 화면 동의 0개 [추정], 조건 4개 충족 시 ([3팀 02 6.3](../../30_legal/02_privacy-and-consumer.md)) |
| 대가 | 개인별 재방문·이탈 지점 측정 불가, 포털 통계 의존 ([6부서 보완본 9장](../../60_engineering/adopted/architecture-addendum.md)) |
| 대가 | 기기·포털 사이 기록 이동 불가, Safari 7일 무상호작용 시 삭제 ([6부서 본문 7.4](../../60_engineering/lead-1/architecture.md)) |
| 남는 일 | 처리방침 게시·국외 이전 고지는 수집 0 이어도 필요 ([3팀 02 6.3](../../30_legal/02_privacy-and-consumer.md), [6부서 보완본 2.1](../../60_engineering/adopted/architecture-addendum.md)) |

## 5. 불리한 근거·위험

| # | 내용 | 출처 |
|:---:|---|---|
| 1 | "자체 수집 0" ≠ "게임 이용 중 수집 0": 포털 SDK 가 광고를 처리 | [6부서 본문 8.2·8.3](../../60_engineering/lead-1/architecture.md) |
| 2 | GDPR 27조 비해당 = [추정], 포털이 광고 주체라는 확인 없음 | D13-3, [3팀 06 4.1](../../30_legal/06_free-path-reclass.md) |
| 3 | 3팀 조건 ① (첫 판 전 SDK 미초기화) ↔ Poki 는 로드 시 `init()` → 3팀 판정 2027-01-04 | [6부서 보완본 2.1](../../60_engineering/adopted/architecture-addendum.md) |
| 4 | 3팀 조건 ② (처리방침 1탭 링크) ↔ mock·일부 포털은 주소 문구 표시 → 3팀 확인 대기 | [6부서 보완본 2.1](../../60_engineering/adopted/architecture-addendum.md) |
| 5 | EEA·영국 = 광고 로드 전 동의 필요. 포털이 동의를 받는지 [미확인] (PRV-03 차단급) | [3팀 02 결론 2](../../30_legal/02_privacy-and-consumer.md), [3팀 05 2.3](../../30_legal/05_web-portal-and-similarity.md) |
| 6 | 광고 사업자 이전 = 국외 제3자 제공 해당 여부 보류 (PRV-04, 6점) | [3팀 04 0.3](../../30_legal/04_risk-register.md) |
| 7 | 거절 분기의 CG 어댑터 = 진행 저장을 `SDK.data` 로 보내는 제안 → "저장 = localStorage" 와 불일치 ([DX-51](../open-issues.md)) | [6부서 본문 7.2](../../60_engineering/lead-1/architecture.md), [ADR-004 4장](../../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md) |
| 8 | 조문 열람 = 팀원 수준, 확신도 중~하 | [3팀 02 결론 7](../../30_legal/02_privacy-and-consumer.md) |

## 6. 되돌림 조건

1) 포털 확인 결과 개발자가 광고·데이터 처리 주체 → 27조 비해당 전제 소멸, 메인 재결정
2) 수익 사업 승격 + 동기화·순위표 요구 → 새 ADR ([6부서 보완본 9장](../../60_engineering/adopted/architecture-addendum.md))
3) 혼합, 아동 대상 판정 → 연령 화면, 광고 가설 재검토 ([3팀 02 5.2](../../30_legal/02_privacy-and-consumer.md))

- 1) = [3팀 06 4.1](../../30_legal/06_free-path-reclass.md) 의 처리 조건 ("광고 주체 = 포털" 확인) 을 뒤집은 것, 새 결정 아님

## 7. 관련 요구

- FR-15, FR-16, FR-22, FR-23, FR-25, FR-28
- NFR-02, NFR-03, NFR-10
- CON-05, CON-06
- GATE-G2

- 내용 = [PRD](../PRD.md), 연결 = [추적표](../traceability.md)

## 8. 출처

- [결정 기록 D2, D8, D13, D14-3](../../00_foundation/commander-decisions.md)
- [기준값 6·7.3](../../00_foundation/baseline-values.md)
- [3팀 02 결론·5~7장](../../30_legal/02_privacy-and-consumer.md)
- [3팀 05 2.3·4장](../../30_legal/05_web-portal-and-similarity.md)
- [3팀 06 4.1](../../30_legal/06_free-path-reclass.md)
- [3팀 04 0.3](../../30_legal/04_risk-register.md)
- [6부서 본문 7·8장](../../60_engineering/lead-1/architecture.md)
- [6부서 보완본 1, 2, 9장](../../60_engineering/adopted/architecture-addendum.md)

## 용어

| 용어 | 뜻 |
|---|---|
| localStorage | 브라우저가 기기 안에 저장하는 작은 공간 |
| GDPR 27조 대리인 | 유럽 밖 사업자가 유럽에 두는 개인정보 대리인 |
| CSP | 브라우저가 허용된 주소만 불러오게 하는 보안 설정 |

- 전체 용어 = [용어집](../glossary.md)

## 변경 이력

| 버전 | 일자 | 내용 |
|---|---|---|
| 0.1 | 2026-12-08 | 7팀 통합 1회차: 팀원 초안을 팀장이 통합, 검수 전 |
| 0.2 | 2026-12-08 | 검수 1회차 반영: 결정 정보에 인용 문서 상태 추가 |
| 0.4 | 2026-12-09 | 검수 3회차 반영: 5장 #7 에 DX-51 링크 |
