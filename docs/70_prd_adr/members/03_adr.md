# 팀원 3 산출물: ADR 색인 + 신규 ADR-101~105 초안

> **이력, 옛 일정**: 이 초안의 날짜와 작업일은 H1 승인 (D20) 전 값. 현행 = [기준값](../../00_foundation/baseline-values.md) v6 과 [PRD](../PRD.md)

> 결론: 기존 ADR 7건 = 확정(D14) 2 · 부분 확정 3 · 변경 없음(제안 유지) 2 · 대체 0 / 신규 5건 = 메인 결정 기록화, 새 결정 0
> 대상: 7팀 팀장 (절 단위 분할), 팀원 6 (마지막 절) / 작성 2026-12-08, 팀원 3
> 기준: [기준값 v4](../../00_foundation/baseline-values.md) · [결정 기록 D1~D14](../../00_foundation/commander-decisions.md), 우선순위 = 기준값·D1~D14 > 부서 보완본 > 부서 본문

## 분할 안내

| 구분 제목 | 분할 파일 |
|---|---|
| `# 파일: adr/README.md` | `docs/70_prd_adr/adr/README.md` |
| `# 파일: adr/ADR-101-….md` ~ `ADR-105-….md` | `docs/70_prd_adr/adr/` 아래 같은 이름 5개 |
| `# 팀원 6 전달` · `# 검증 기록` | 분할 제외 (취합용) |

- 상대 링크 = `members/` 와 `adr/` 의 깊이가 같아 분할 뒤에도 유효
- 신규 ADR 사이 참조 = 파일명 표기만 (분할 전 깨진 링크 방지), 분할 뒤 링크 전환 = 팀장

# 파일: adr/README.md

> 제목: ADR 색인 (기존 7건 상태 + 신규 5건)
> 결론: ADR 12건 = 기존 7건 (6부서 원문 링크) + 신규 5건 (제품 수준)
> 상태 원본 = 이 색인. 6부서 원문의 상태 줄은 D14 이전 기록 (7건 모두 "제안")
> 6부서 상태 = 검수 미통과 (3회 상한) + 정정 1회, 조건부 인계 (D14), 근거 [결정 기록 D14 머리](../../00_foundation/commander-decisions.md)

## 1. 상태어

| 상태어 | 뜻 |
|---|---|
| 확정(D14) | 핵심 결정이 D14 또는 기준값 7장에 명시됨 |
| 부분 확정 | 결정 일부만 메인 결정에 명시됨, 나머지 = 제안 |
| 대체 | 메인 결정이 다른 안을 채택함 (현재 0건) |
| 변경 없음(제안 유지) | 해당 ADR 을 승인한 메인 결정 없음 |

## 2. 기존 ADR (6부서, 본문 = 링크)

| ADR | 제목 | 원문 상태 | 현재 상태 | 근거 결정 ID |
|---|---|:---:|:---:|---|
| [ADR-001](../../60_engineering/lead-1/adr/ADR-001-stack.md) | 스택: vanilla TS + Canvas 2D, 실행 의존성 0 | 제안 | **확정(D14)** | D14-3/MR-10, [기준값 7.4](../../00_foundation/baseline-values.md) |
| [ADR-002](../../60_engineering/lead-1/adr/ADR-002-generator-location.md) | 생성기 위치: 빌드 시 생성 → 정적 팩 | 제안 | **부분 확정** | D14-3/MR-09 (3.1 만) |
| [ADR-003](../../60_engineering/lead-1/adr/ADR-003-inkgrid-reuse.md) | InkGrid 코어 미재사용 | 제안 | **확정(D14)** | D14-3/MR-09, [기준값 7.4](../../00_foundation/baseline-values.md) |
| [ADR-004](../../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md) | 포털 SDK 추상화 `PortalAdapter` | 제안 | **부분 확정** | D14-3/MD5 (안 B), D14-3/MR-08 = 승인 대기 |
| [ADR-005](../../60_engineering/lead-1/adr/ADR-005-testing.md) | 테스트: `node:test` 5계층 | 제안 | **변경 없음(제안 유지)** | - (주변 결정 = D14-3/MR-10·13) |
| [ADR-006](../../60_engineering/lead-1/adr/ADR-006-audio.md) | 오디오: Web Audio 합성, 파일 0 | 제안 | **변경 없음(제안 유지)** | - (주변 값 = D14-1/R2·R4) |
| [ADR-007](../../60_engineering/adopted/adr/ADR-007-web-app-single-codebase.md) | 웹+앱 단일 코드베이스, 앱 보류 | 제안 | **부분 확정** | D2 (앱·iOS 보류) |

### 2.1 확정 범위와 남은 제안

| ADR | 확정된 부분 | 제안으로 남은 부분 |
|---|---|---|
| ADR-001 | 스택, 실행 의존성 0, `tsc` 설치 안 함 | 형 문법 세부, Canvas·DOM 경계, 크기 예산 |
| ADR-002 | `tools/puzzlegen` 코드 미재사용 (3.1) | 빌드 시 생성·팩 내장 (3장 본 결정), Python 유지 |
| ADR-003 | 덧칠 순서+ 에 InkGrid 코드 미재사용 | 설계 참고 2건 (6장) |
| ADR-004 | G2 동결 빌드 어댑터 = Poki + mock, 거절 시 재동결·재신청 | 인터페이스, 이벤트 규칙·가드, 포털 판별, mock 세부 |
| ADR-005 | 없음 | 전체. 캡처 = D14-3/MR-13 조건 적용 (설치된 Edge, 로컬 파일만, 백그라운드 통신 차단) |
| ADR-006 | 없음 | 전체. [기준값 7.1](../../00_foundation/baseline-values.md) 적용: G2 `--audio-offset` 0 ms |
| ADR-007 | 웹 포털 우선, 앱·iOS·유료 유입 보류 | 재개 순서 (PWA → TWA → iOS), 되돌림 조건 2)·3) |

- ADR-004 안 A (Poki·CG·GD·mock 4종) = **채택 안 됨** (D14-3/MD5)
- 원격 포털 SDK·Poki Inspector 업로드 = **사용자 보안 승인 대기, 기한 2027-01-04** (D14-3/MR-08)
- 승인 전 = mock 빌드만, 미승인 시 = 전 포털 제출 불가 ([ADR-004 8.2 #1](../../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md))

### 2.2 원문에서 무효가 된 문구 (원문 수정 없음, 읽을 때 오른쪽 값 적용)

| ADR | 위치 (행) | 무효 문구 (요지) | 적용 값·근거 |
|---|---|---|---|
| 001 | 4 | 메인 결정 기록 "-" | D14-3/MR-10, 기준값 7.4 |
| 001 | 48 | `tsc` = 메인 승인 후 도입 | 설치 안 함 (D14-3/MR-10) |
| 002 | 4 | 메인 결정 기록 "-" | 3.1 한정 D14-3/MR-09 |
| 002 | 43·46 | puzzlegen 미재사용 [제안], 기초 문서 갱신 예정 2027-01-04 | 갱신 완료 2026-12-08 ([기초 분석 끝 절](../../00_foundation/inkgrid-analysis.md)) |
| 003 | 4 | 메인 결정 기록 "-" | D14-3/MR-09 |
| 003 | 9·10·99 | 기초 문서와 병존, 갱신 2027-01-04 [제안] | 갱신 완료 2026-12-08 ([기초 분석 끝 절](../../00_foundation/inkgrid-analysis.md)) |
| 004 | 1·3·4·53 | 어댑터 범위 = 메인 결정 대기 | 안 B 확정 (D14-3/MD5) |
| 004 | 55~66·73·130·201 | 안 A 열·안 A 채택 시 조치 | 기록 보존용, 적용 안 함 |
| 004 | 5·65·69 | PC·온라인 수수료 540,000~1,080,000원, 기준값 내부 2값 | 396,000~594,000원 VAT 포함 ([기준값 3장·6장](../../00_foundation/baseline-values.md), D14-3/MR-11) |
| 004 | 172 | 시험 대상 = 메인 결정에 포함된 어댑터 | Poki + mock |
| 004 | 182 | 원격 SDK 3출처 승인 의존 | G2 동결 빌드 = Poki 1출처, CG·GD = 거절 분기에서 추가 |
| 004 | 190 | 원격 스크립트 = 메인 결정 기한 | 메인 권한 밖, 사용자 보안 승인 대기 (D14-3/MR-08) |
| 005 | 43 | `tsc` 승인 전 = L1 범위 확대 | `tsc` 설치 안 함 → "승인 전" 조건 소멸 |
| 006 | - | 없음 | - |
| 007 | 4 | 메인 결정 기록 "-" | D2 (앱 보류 부분) |
| 목록 | [6부서 ADR 목록 7·14행](../../60_engineering/lead-1/adr/README.md) | 7건 전부 제안, ADR-004 = 메인 결정 대기 | 이 색인 2장 |
| 목록 | [6부서 ADR 목록 34행](../../60_engineering/lead-1/adr/README.md) | 후속 후보 `tsc` 도입 = 승인 후 | 후보 소멸 (D14-3/MR-10) |

- 용어: 원문의 단독 "동결본"은 두 뜻이 섞임 (D14-0)
  - ADR-001 14행 = E0-0 동결 자극물 (덧칠 HTML)
  - ADR-004 전체 = G2 동결 빌드

## 3. 신규 ADR (7팀, 제품 수준)

| ADR | 파일 | 결정 | 상태 | 결정 ID |
|---|---|---|---|---|
| ADR-101 | `ADR-101-game-direction.md` | 덧칠 순서+, 연쇄 번짐 = 대조군 | **잠정 채택** | D4, D12-12 |
| ADR-102 | `ADR-102-portal-revenue-share.md` | 웹 포털 수익 배분, Poki 우선 | 채택, 독점 조건 미결 | D2, D12-4, D14-3/MD5 |
| ADR-103 | `ADR-103-experiment-design.md` | E0-0 선행 + E0 3군 | 채택, 교란 미해소 | D6, D12-8·12, D14-2/MR-11 |
| ADR-104 | `ADR-104-rating-category.md` | 등급분류 목표 = 기타 | 목표 채택, 구분 미확정 | D13-2, D12-6 |
| ADR-105 | `ADR-105-zero-data-collection.md` | 자체 수집 0, localStorage | 채택, 법적 효과 [추정] | D13-3, 기준값 6장 |

- 상태 "채택" = 메인 결정 존재, 사람 실험·법률 회신으로 검증됐다는 뜻 아님

## 4. 후속 ADR 후보

- 목록 원문 = [6부서 ADR 목록 "후속 ADR 후보" 절](../../60_engineering/lead-1/adr/README.md) (10건)

| 후보 | 작성 시점 (원문) |
|---|---|
| i18n | 5부서 언어 결정 후 |
| `tsc` 도입 | 승인 후 → 소멸 (D14-3/MR-10) |
| 렌더 계약 | C-05 착수 전 |
| 성능 예산 | C-15 후 |
| 백엔드 0 | 수익 사업 승격 시 |
| 호스팅 | G3 착수 전 |
| 저장 방식 | 5부서 키 이름 합의 후 |
| 빌드·모듈 IIFE 결합 | C-01 첫 빌드 후 (2027-02-01~) |
| 판 묶음 v2 스키마 | 명세 수령 후 (2027-01-04 [제안]) |
| 오류 코드 계약 | C-02 착수 전 |

# 파일: adr/ADR-101-game-direction.md

> 제목: 게임 방향 = "덧칠 순서+" 잠정 채택, "연쇄 번짐" = 실험 대조군
> 상태: **잠정 채택** · 2026-12-07 결정, 2026-12-08 근거 정정 · 결정 ID D4, D12-12 (관련 D5, D6, D12-11, D14-3/MD6)
> 한계: 사람 자료 0건. 뒤집는 조건 = K-C (E0 에서 연쇄 번짐 우위 확정)

## 1. 맥락

- 프로젝트 = 저비용 검증 실험 (D1), [기준값 1장](../../00_foundation/baseline-values.md)
- 현행 덧칠 = 월~목 무추론 봇 성공률 98.8~100%, 덧칠+ 조건 = 월·화 48% → 일 8% ([기준값 4장](../../00_foundation/baseline-values.md))
- 1팀 규칙을 그대로 적용한 1순위 결과 = **보류** (관문 통과안 0) → 메인이 잠정 채택으로 해제 ([1팀 05 0장·2.4](../../10_idea/fun-audit/05_verdict.md))
- 10팀 AI 대리 검사 = 방향 판정 없음, 방향 근거 사용 금지 권고 ([10팀 요약 1·2장](../../86_playtest/_summary.md))

## 2. 대안 비교

| 속성 | A. 유지 (현행 덧칠) | **B. 보완 (덧칠 순서+)** | C. 전환 (연쇄 번짐) |
|---|---:|---:|---:|
| 기준 행렬 (100점) | 66.6 | **70.3** | 53.0 |
| 루브릭만 (100점) | 47.6 | 67.2 | **70.0** |
| 1단계 가중만 (51종) | 68.6 | 68.8 | 54.1 |
| 보완 = 데일리 설계 입력 | 66.6 | 69.4 | 53.0 |
| 작업 주 | 0 | 5.0~7.5 | 6.0~11.0 |
| 실패 관문 | G-a·G-b | G-b | G-c |
| 포털 적합 [추정] | 중간 | 중간 + 입문판 | **높음** |

- 점수·관문·작업 주 출처 = [1팀 05 1·2장](../../10_idea/fun-audit/05_verdict.md) [확인: 1팀 실행], 입력 점수 = 팀장 판단 / 포털 적합 = [1팀 04 2장](../../10_idea/fun-audit/04_direction-options.md)
- 관문: G-a = 깨달음 0% 요일 없음, G-b = 클리어 연출, G-c = 소유자 기존 요구
- 동률 규칙 (차 3점 미만 → 되돌리기 쉬운 안) 적용 시: 1단계 가중·데일리 입력 = 유지 1위, 루브릭만 = 보완 1위 (차 2.8)
- C1 = 제외, V7 = 폐기 (D4)

## 3. 결정

1) 덧칠 순서+ = 잠정 채택, 주근거 = 1팀 행렬 1위 (D12-12)
2) 연쇄 번짐 = 실험 대조군 유지, E0-0 에 대조 필수 (D12-12)
3) 색당 위치 1개 유지 ([기준값 1장](../../00_foundation/baseline-values.md))
4) 생성 조건 = G2 빌드에만 적용 (D12-11), 일정 지연 사유의 축소 불허 (D14-3/MD6)

## 4. 결과

| 구분 | 내용 |
|---|---|
| 좋은 점 | 기존 덧칠 엔진·시험을 출발점으로 사용, 8팀 시험 157 통과 / 0 실패 ([기준값 4장](../../00_foundation/baseline-values.md)) |
| 좋은 점 | 대조군 유지 → 방향 오류를 사람 값으로 발견할 경로 존재 |
| 대가 | 대조군 규칙·빌드 추가 제작, 코드 8 h [추정] ([6부서 WBS C-18](../../60_engineering/lead-1/work-breakdown.md)) |
| 대가 | 판 안 작은 승리 부족 (R3 = 2), 다운로드 상위 게임 유형과 어긋남 ([1팀 05 8장 #3](../../10_idea/fun-audit/05_verdict.md)) |

## 5. 불리한 근거·위험

| # | 내용 | 출처 |
|:---:|---|---|
| 1 | 10팀은 보완을 지지하지 않음: 신호표 v2 개인 신호 = 전환 2 : 보류 2 : 보완 0 (AI 가정 점수 [미확인]) | D12-12, [10팀 요약 1·3장](../../86_playtest/_summary.md) |
| 2 | 사람 재미 측정 0건 | [1팀 05 머리](../../10_idea/fun-audit/05_verdict.md) |
| 3 | 보완 − 유지 = 3.7점, 동률선 3 바로 위. 동률선 4 이상이면 유지 | [1팀 05 2.1·2.5](../../10_idea/fun-audit/05_verdict.md) |
| 4 | G-c 를 빼면 전환이 단독 통과. G-c = 과거 요구 기록, 현재 소유자 의사 [미확인] | [1팀 05 1장·2.5](../../10_idea/fun-audit/05_verdict.md) |
| 5 | 관문·가중·규칙 = 점수를 본 뒤 설정 (확증 편향 가능) | [1팀 05 8장 #9](../../10_idea/fun-audit/05_verdict.md) |
| 6 | 깨달음이 1수·1~3칸 → 사람이 못 느낄 가능성, 미검증 | [1팀 05 8장 #2](../../10_idea/fun-audit/05_verdict.md) |
| 7 | 반대쪽 약점: 연쇄 번짐 6판도 닿기 최다 봇 89.1% 성공 → 추론 없이 풀림 | [1팀 05 1장·8장 #1](../../10_idea/fun-audit/05_verdict.md) |
| 8 | Layers Puzzle 과의 유사성 = 판정 보류 | [기준값 7.3](../../00_foundation/baseline-values.md), [3팀 05 5장](../../30_legal/05_web-portal-and-similarity.md) |
| 9 | 구현 가능 기간 22일 (달력일) ↔ 1팀 작업 주 5.0~7.5주 | [기준값 6장](../../00_foundation/baseline-values.md), [1팀 05 2.1](../../10_idea/fun-audit/05_verdict.md) |

## 6. 되돌림 조건

| 조건 | 수치 | 결과 |
|---|---|---|
| **K-C 확정 (전환 조건)** | 부호 검정 p < 0.05: B·C 선택자 12명 중 C 10명 이상, 24명 중 18명 이상 | 전환 재판정, G-c 해제 = K-C 단독 |
| E0-0 미통과 (K-A 선행) | b2·f1 중 1판 이상 J3 ≥ 4 인 참가자 2명 이하 / 6 | 구현 보류, 메인 보고 |
| K-A (E0) | J3 ≥ 4 = 4명 이하 / 12 | 생성 조건 무효 → 전환 재판정 |
| R0 | B군이 A군보다 나은 참가자 6명 이하 / 12, S1~S4 미해당 | 유지 + 최소 보완 |

- 출처 = [1팀 05 6.1·7장](../../10_idea/fun-audit/05_verdict.md). J3 = "아, 그렇구나" 체감 1~5점. 그 밖의 중단 기준 (S1~S5·K-B·K-D) = 같은 장
- K-C 확정 전 단서: C군 = 손설계 판 → 판 품질 효과 가능, 생성 판 재검증 후 전환 판정 ([1팀 05 6.2](../../10_idea/fun-audit/05_verdict.md))

## 7. 관련 요구

- FR-01, FR-02, FR-06, FR-07, FR-10, FR-11, FR-12, FR-13, FR-15, FR-26, FR-27
- CON-01, EXP-01, EXP-02, GATE-E00, GATE-G1, GATE-G2, GATE-G3

## 8. 출처

- [결정 기록 D4·D12-11·D12-12·D14-3](../../00_foundation/commander-decisions.md) / [기준값 1·4·6·7장](../../00_foundation/baseline-values.md) / [1팀 05 0~3·6~8장](../../10_idea/fun-audit/05_verdict.md) / [10팀 요약 1~3장](../../86_playtest/_summary.md) / [1팀 04 2장](../../10_idea/fun-audit/04_direction-options.md)

# 파일: adr/ADR-102-portal-revenue-share.md

> 제목: 사업 모델 = 웹 포털 수익 배분 (Poki → 거절 시 CrazyGames + GameDistribution)
> 상태: **채택, Poki 독점 조건 미결 (PTL-01)** · 2026-12-07 · 결정 ID D2, D12-4, D14-3/MD5 (관련 D1, D8, D13-1, D14-3/MR-08)
> 한계: 금전 기대값은 중단보다 낮음. 채널 역할 = 수요 측정, 수익 = 미확인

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

- 출처 = [9팀 02 4.3~4.5](../../85_strategy/02_business-paths.md), [9팀 03 1.3·1.4](../../85_strategy/03_strategy-verdict.md). 앱·iOS·유료 유입 = 보류 (D2)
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

- 보류 = [3팀 04 0.3](../../30_legal/04_risk-register.md), 30일 무회신 = [9팀 03 3.3 K6](../../85_strategy/03_strategy-verdict.md). 등급·출시 전 조건은 `ADR-104-rating-category.md`

## 4. 결과

| 구분 | 내용 |
|---|---|
| 좋은 점 | 유료 유입 없이 외부 실측 가능, G2 계정 생성 0·원격 출처 1개 ([ADR-004 3장](../../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md)) |
| 대가 | Poki 독점 시 CG·GD·자체 웹 게시 불가 [추정] ([3팀 05 3장](../../30_legal/05_web-portal-and-similarity.md)) |
| 대가 | 거절 분기 = 코드 8 h + 재동결 2 h [추정] + 재신청 비용·기간 [미확인] ([ADR-004 3장](../../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md)) |
| 대가 | 자체 분석 불가, 지표 = 포털 통계 의존 ([3팀 05 3장](../../30_legal/05_web-portal-and-similarity.md)) |

## 5. 불리한 근거·위험

| # | 내용 | 출처 |
|:---:|---|---|
| 1 | **금전 기대값: 중단 0 > C→A −267.8 USD**. 양수 조건 = k > 2.577 또는 V1 ≥ 91.19 USD/월, 근거 0건 | [기준값 4장](../../00_foundation/baseline-values.md), [9팀 03 1.2](../../85_strategy/03_strategy-verdict.md) |
| 2 | 사업성 A 13 / B 12 (50점) = 14 이하 중단 구간. 메인 = D1 범위 안으로 판정 유지 | D13-1, [2팀 요약 1장](../../20_business/_summary.md) |
| 3 | 현금 손익분기 12,431 플레이/월, 시간 포함 105,649 (2팀) / 104,052 (9팀 a1·r0.5) | [기준값 2.1·4장](../../00_foundation/baseline-values.md) |
| 4 | 손익분기 도달 근거 0건, 포털 추론 퍼즐 실측 0 | [2팀 요약 1·4장](../../20_business/_summary.md) |
| 5 | PTL-01 미결: 메인 결정 요청일 2026-12-31 + Q-L9 회신 필요 | [3팀 04 0.3](../../30_legal/04_risk-register.md) |
| 6 | 재신청이 신규 수수료와 같다고 가정하면 2회 66,000~99,000원 → 상단은 상한 90,000원 초과 [계산, 가정 미확인] | [기준값 3장](../../00_foundation/baseline-values.md) 단가 × 2 |
| 7 | CG Basic 단계 = 광고 없음 → 수익 0 | [9팀 03 2장](../../85_strategy/03_strategy-verdict.md) |

- k = 실험 통과 뒤 사업 성공 확률의 배수, V1 = 웹 월 수령액 기준 입력 (9팀 정의)

## 6. 되돌림 조건

1) 보안 승인 미취득 → 포털 경로 불성립, D2 재검토 요청 ([ADR-004 8.2 #1](../../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md))
2) Player Fit 미달 (평균 ≤ 3분 또는 3분 초과 < 25%) → 수익 목적 종료, CG 로 이동하지 않음 ([9팀 03 2.1·3.2 K6P](../../85_strategy/03_strategy-verdict.md))
3) CG 분기 K7·K8·K9·K9b 발동 → 수익 목적 종료 ([9팀 03 3.2](../../85_strategy/03_strategy-verdict.md))
4) 관문 통과 → 수익 사업 재채점, 워크북·신디케이션과 비교 ([9팀 03 1.3](../../85_strategy/03_strategy-verdict.md))

## 7. 관련 요구

- FR-22, FR-23, FR-24, FR-28, NFR-02, NFR-03 / CON-02, CON-03, CON-04, CON-05, CON-06 / GATE-G2, GATE-G3

## 8. 출처

- [결정 기록 D1·D2·D8·D12·D13·D14-3](../../00_foundation/commander-decisions.md) / [기준값 1~4·7.4](../../00_foundation/baseline-values.md) / [9팀 03 1~3장](../../85_strategy/03_strategy-verdict.md) / [9팀 02 4장](../../85_strategy/02_business-paths.md) / [2팀 요약 1·2·4장](../../20_business/_summary.md) / [3팀 05 2·3장](../../30_legal/05_web-portal-and-similarity.md) / [3팀 04 0.3](../../30_legal/04_risk-register.md)

# 파일: adr/ADR-103-experiment-design.md

> 제목: 실험 설계 = 구현 전 E0-0 + 구현 후 E0 3군
> 상태: **채택, 교란·표본 한계 미해소** · 2026-12-07 ~ 12-08 · 결정 ID D6, D9, D12-2, D12-8, D12-12, D14-0, D14-2/MR-11 (관련 D14-1/R6, D14-1/M2·4, D14-3/MD2·7)
> 한계: E0-0 6명·E0 1차 6명 = 큰 차이만 거르는 검사, 방향 확정 불가

## 1. 맥락

- 사람 재미 측정 0건, AI 대리 검사 = 방향 근거 사용 금지 ([10팀 요약 1장](../../86_playtest/_summary.md))
- 덧칠+ 구현 = 5.0~7.5 작업 주 → 투입 전에 깨달음 체감을 먼저 확인할 필요 ([1팀 05 2.1·6.1](../../10_idea/fun-audit/05_verdict.md))
- E0-0 = G1 안, 소유자 6.65 h·현금 0 USD ([기준값 2장·2.1](../../00_foundation/baseline-values.md))

| 용어 (D14-0) | 뜻 | 쓰는 곳 |
|---|---|---|
| E0-0 동결 자극물 | HTML 3종 ([기준값 5장](../../00_foundation/baseline-values.md) 해시) | E0-0 |
| G2 동결 빌드 | 2027-02-23 제출본 | 등급 신청, E0 1차, Poki 제출 |

## 2. 대안 비교

| 속성 | **A. E0-0 → 구현 → E0 3군** | B. 구현 후 E0 만 | C. AI 대리 결과로 결정 | D. E0 용 별도 빌드 |
|---|---|---|---|---|
| 구현 전 사람 값 | 있음 (6명) | 없음 | 없음 | A 와 같음 |
| 실패 시 손실 | G1 예상 52.1 USD (시간 환산, 현금 0) | 구현 투입 뒤 발견 | 판단 근거 없음 | A + 빌드 추가 |
| 전환안 대조 | E0-0·E0 모두 | E0 만 | 신호 갈림 (보완 지지 0, v2) | A 와 같음 |
| 제출본과 실험본 | 같음 | 같음 가능 | - | 다름, 22일 초과 위험 |
| 판정 | **채택** | 기각 (D6) | 기각 (D6) | 불필요 (D14-1/R6) |

- 손실 = [9팀 03 1장](../../85_strategy/03_strategy-verdict.md), AI 결과 = [10팀 요약 1장](../../86_playtest/_summary.md), 별도 빌드 = [4부서 요청 R6](../../40_design/_main-requests.md)
- B·C 열 정리 = 이 ADR [추정], 기각 근거 = D6 (사람 검사 통과 후 구현)

## 3. 결정

1) 코드 구현 착수 = E0-0 통과 + IP-08 완료 뒤 (D6, D12-9)
2) E0-0 = 외부 6명, 1인 14분, 동결 자극물 3종, 연쇄 번짐 포함 (D9, D12-2, D12-12)
3) E0-0 통과 = b2·f1 중 1판 이상 J3 ≥ 4 인 참가자 3명 이상 / 6 ([1팀 05 6.1](../../10_idea/fun-audit/05_verdict.md) 판정 1 미해당, 연쇄 번짐 결과는 통과에 미사용)
4) E0 3군 = A 덧칠 현행 / B 덧칠+ / C 연쇄 번짐, 한 사람이 3군 전부, 순서 = 라틴 방격 ([1팀 05 6.2](../../10_idea/fun-audit/05_verdict.md))
5) E0 1차 = 2027-02-23 ~ 03-09, G2 동결 빌드 사용 (D12-8, D14-0)
6) C군 자극 동일성: 판 1·4·6, 시도 3, 칸 51.8 px (360폭), 입력·안내·연출 = 동결 자극물과 같음 ([기준값 7.2](../../00_foundation/baseline-values.md))
7) C군 예외 = 공유·광고·덧칠 진입 차단. 5부서 현 시안의 C군 사용 금지 (D14-2/MR-11, [5부서 병합 지시서 2.1](../../50_uiux/adopted/01_grafts.md))
8) 지연 ≥ 4작업일 → 연쇄 번짐을 제출본에서 분리, 대조군 빌드 미준비 시 E0 1차 연기 (D14-3/MD2·7)

## 4. 결과

| 구분 | 내용 |
|---|---|
| 좋은 점 | 나쁜 방향을 구현 전에 중단 가능, 판정 수치를 실험 전에 고정 |
| 대가 | 구현 가능 기간 = 2027-01-31 ~ 02-22, 계획 ≤ 14작업일 ([기준값 6장](../../00_foundation/baseline-values.md)) |
| 대가 | 동결 뒤 실험 → E0 결과 반영은 내용수정 신고 대상 [추정] ([3팀 06 7장](../../30_legal/06_free-path-reclass.md)) |
| 대가 | E0-0 은 열쇠 방울 연출·별·공유의 재미를 재지 못함 ([1팀 05 6.1](../../10_idea/fun-audit/05_verdict.md)) |

## 5. 불리한 근거·위험

| # | 구분 | 내용 | 출처 |
|:---:|:---:|---|---|
| 1 | 표본 | 12명에서 1명 = 8.3%p, 20%p 차 = 우연 범위 | [1팀 05 6.3](../../10_idea/fun-audit/05_verdict.md) |
| 2 | 표본 | 12명 짝 비교 = 10명 이상 쏠려야 p = 0.039, 9명은 p = 0.146 | [1팀 05 6.3](../../10_idea/fun-audit/05_verdict.md) |
| 3 | 표본 | 실제 비율이 1/3 이어도 E0-0 통과 확률 32%, 1/2 이어도 미통과 34% | [계산: 이항 n = 6, 기준 3명] |
| 4 | 교란 | A군 = D5 기본 연출 포함 → B − A 에서 연출 효과 과소 추정 | [1팀 05 6.2](../../10_idea/fun-audit/05_verdict.md) |
| 5 | 교란 | 팔레트: B군 = 안B, A군 원안 = 동결 자극물 색 → 색 차이가 B − A 에 섞임 | D14-1/R6, [1팀 05 0·6.2](../../10_idea/fun-audit/05_verdict.md) |
| 6 | 교란 | 판 출처: A·B = 생성 판, C = 손설계 판 | [1팀 05 6.2](../../10_idea/fun-audit/05_verdict.md) |
| 7 | 교란 | 덧칠 쪽 장식이 많아 평가 편향 가능 → "화면 매력" 항목 분리 (D14-1/M2) | [4부서 요약 미해결 #11](../../40_design/_summary.md) |
| 8 | 미결 | A군을 G2 동결 빌드에 넣는지, E0-0 동결 자극물로 보여 주는지 명시 없음 [미확인] | D12-8 ↔ [1팀 05 6.2](../../10_idea/fun-audit/05_verdict.md) |
| 9 | 준비 | 집계 고정 파일 미작성 (기한 2026-12-21), 작성자 = AI 결과 비열람자 | [1팀 05 6.1](../../10_idea/fun-audit/05_verdict.md) |
| 10 | 법률 | E0 1차 = 필증 (03-16) 전 외부 공개 → 면제 확인 또는 시험용 확인 필요 | [3팀 04 0.3 RAT-02](../../30_legal/04_risk-register.md) |

## 6. 되돌림 조건

1) E0-0 실시 0명 (연장 2027-01-04까지) → 보관 ([9팀 03 3.1 K1](../../85_strategy/03_strategy-verdict.md))
2) E0-0 미통과 → 구현 미투입, 중단·보관 ([9팀 03 3.1 K2](../../85_strategy/03_strategy-verdict.md))
3) E0 1차 S1·S2 발동 → 포털 제출 취소 ([9팀 03 3.1 K5](../../85_strategy/03_strategy-verdict.md))
4) 12명에서 C − B ≥ +1 이고 확정 미달 → 24명으로 확대 ([1팀 05 6.3](../../10_idea/fun-audit/05_verdict.md))

## 7. 관련 요구

- FR-06, FR-11, FR-12, FR-26, FR-27, NFR-06 / CON-01, CON-03, CON-04 / EXP-01, EXP-02 / GATE-E00, GATE-G1, GATE-G2, GATE-G3

## 8. 출처

- [결정 기록 D5·D6·D9·D12·D14](../../00_foundation/commander-decisions.md) / [기준값 2·5~7장](../../00_foundation/baseline-values.md) / [1팀 05 6·7장](../../10_idea/fun-audit/05_verdict.md) / [9팀 03 1·3장](../../85_strategy/03_strategy-verdict.md) / [5부서 병합 지시서 2.1](../../50_uiux/adopted/01_grafts.md) / [10팀 요약 1장](../../86_playtest/_summary.md) / [3팀 04 0.3](../../30_legal/04_risk-register.md) / [3팀 06 7장](../../30_legal/06_free-path-reclass.md)

# 파일: adr/ADR-104-rating-category.md

> 제목: 등급분류 목표 구분 = 기타 (10 MB 미만, 비네트워크)
> 상태: **목표 채택, 실제 구분 미확정 (U-22)** · 2026-12-08 · 결정 ID D13-2, D12-6, D13-5, D14-3/MR-11 (관련 D8, D12-8)
> 한계: 목표일 뿐 GCRB 판정 아님. 확인 기한 2027-01-31. 법률자문 아님

## 1. 맥락

- 포털 게시본 = 국내 접속 가능한 광고 게임 → 등급분류 쟁점, 의무 주체 (개발자·포털) 미정 [추정] ([3팀 05 결론·4장](../../30_legal/05_web-portal-and-similarity.md))
- 등급분류 수수료 상한 = 90,000원, 현금 합계 ≤ 80.15 USD (D8, [기준값 3장](../../00_foundation/baseline-values.md))
- 브라우저 게임이 기타인지 PC·온라인인지 GCRB 공개 자료에 언급 없음 ([3팀 06 5.1](../../30_legal/06_free-path-reclass.md))

## 2. 대안 비교

| 속성 | **A. 기타 목표** | B. PC·온라인 수용 | C. 등급 불요 확정 (Q-L7) | D. 포털 공개 연기 |
|---|---|---|---|---|
| 수수료 (VAT 포함) | 33,000~49,500원 | 396,000~594,000원 | 0원 [추정] | 0원 |
| 현금 합계 (도메인 포함) | 36.87~49.40 USD | 312.49~462.84 USD | 11.81 USD [계산] | 11.81 USD [계산] |
| 상한 대비 | 이내 | 수수료 4.4~6.6배 초과 | 이내 | 이내 |
| 불확실성 | 구분 [미확인] | 상한 예외 필요 | 회신 전 불명 | G3 실측 불가 |
| 판정 | **목표 채택** (D13-2) | 지출 금지 (D12-6) | 초과 시 대안 | 초과 시 대안 |

- 출처 = [3팀 06 5.2·5.3](../../30_legal/06_free-path-reclass.md), [기준값 4장·6장](../../00_foundation/baseline-values.md). A·B 금액 = [계산], C·D 합계 = 도메인 11.81 USD 만 포함
- 금액 폭 = 제출 자료가 전부 한글이면 하단, 비한글 계수 적용 시 상단

## 3. 결정

1) 등급분류 목표 = 기타 구분 (D13-2)
2) 설계 제약 = 빌드 총용량 < 10 MB, 대전·실시간 네트워크 기능 없음, 자체 서버 통신 없음 ([기준값 6장](../../00_foundation/baseline-values.md))
3) 구분 질의 (U-22) = 소유자 실행, 기한 2027-01-31 (D13-5)
4) PC·온라인 판명 시 G2 지출 금지 → 3팀 대안 판정 → 메인 재결정 (D12-6)
5) 신청 = 2027-02-23 (G2 동결 빌드), 필증 = 2027-03-16 (D12-8, [기준값 2장](../../00_foundation/baseline-values.md))

```mermaid
flowchart LR
  Q[U-22 질의] -->|기타| A[33,000~49,500원 지출]
  Q -->|PC·온라인| S[G2 지출 금지]
  Q -->|01-31 미회신| S
  S --> L[Q-L7·대안 판정] --> M([메인 재결정])
  A --> F([2027-02-23 신청])
```

- "미회신 = 지출 금지" = 3팀 흐름도 ([3팀 06 5.3](../../30_legal/06_free-path-reclass.md)). D12-6 원문은 초과 판명 시만 명시

## 4. 결과

| 구분 | 내용 |
|---|---|
| 좋은 점 | 현금 상한 안에서 등급 절차 가능 (기타로 확정될 때) |
| 좋은 점 | 용량 여유: 코어 + 1년 팩 + 캠페인 gzip 29,372 B [확인: 6부서 실행], 전체 빌드 실측 0 ([6부서 요약 결정 #1](../../60_engineering/_summary.md)) |
| 대가 | 순위표·대전·서버 동기화 포기 |
| 대가 | 소유자 시간 +2.0 h (U-22 질의 + 게임제작업 등록), G2 40 h 안 (D14-3/MD3) |
| 대가 | 동결 뒤 코드 변경 = 내용수정 신고 대상 [추정] ([3팀 06 7장](../../30_legal/06_free-path-reclass.md)) |

## 5. 불리한 근거·위험

| # | 내용 | 출처 |
|:---:|---|---|
| 1 | 구분이 PC·온라인이면 상한 초과, PTL-09 = 6점·차단급·보류 | [3팀 06 6장](../../30_legal/06_free-path-reclass.md) |
| 2 | 10 MB·비네트워크를 이 게임에 대입한 것 = [추정] | [3팀 06 5.2](../../30_legal/06_free-path-reclass.md) |
| 3 | 포털 SDK 통신이 있어도 "비네트워크"인지 = [미확인] | [6부서 보완본 1장](../../60_engineering/adopted/architecture-addendum.md) |
| 4 | 10 MB 기준이 압축 전인지 후인지 = [미확인], 설계는 비압축 적용 | [6부서 보완본 1장](../../60_engineering/adopted/architecture-addendum.md) |
| 5 | 상한 90,000원의 VAT 포함 여부 미기재 (기타 경로는 어느 쪽이든 이내) | [3팀 06 5.2](../../30_legal/06_free-path-reclass.md) |
| 6 | Poki 거절 시 재신청·내용수정 신고 비용 = [미확인] | [ADR-004 3장·8.2 #8](../../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md) |
| 7 | 포털 게시본 등급 의무 (RAT-03) = 9점·보류, Q-L7 회신 전 | [3팀 04 0.3](../../30_legal/04_risk-register.md) |
| 8 | E0 1차 (02-23 시작) 는 필증 전 → 시험용 확인 신청 2027-02-16 또는 면제 확인 2027-02-09 | [3팀 06 7장](../../30_legal/06_free-path-reclass.md) |

## 6. 되돌림 조건

1) PC·온라인 구분 회신 → 지출 금지, 메인 재결정 (D12-6). 대안 8개 = [3팀 06 5.3](../../30_legal/06_free-path-reclass.md)
2) Q-L7 "개발자 의무 아님" 회신 → RAT-01·RAT-03 재판정 ([3팀 04 0.3.2](../../30_legal/04_risk-register.md))
3) 빌드 ≥ 10 MB 또는 네트워크 기능 추가 요구 → 목표 구분 전제 소멸, 메인 재결정

- 3) = D13-2 제약의 반대 조건을 적은 것, 새 결정 아님

## 7. 관련 요구

- FR-28, NFR-01, NFR-02 / CON-02, CON-03, CON-04, CON-05 / GATE-G2, GATE-G3

## 8. 출처

- [결정 기록 D8·D12·D13·D14-3](../../00_foundation/commander-decisions.md) / [기준값 2·3·4·6장](../../00_foundation/baseline-values.md) / [3팀 06 5~7장](../../30_legal/06_free-path-reclass.md) / [3팀 04 0.3](../../30_legal/04_risk-register.md) / [3팀 05 4장](../../30_legal/05_web-portal-and-similarity.md) / [6부서 보완본 1장](../../60_engineering/adopted/architecture-addendum.md)
- 주의: [3팀 05 4장](../../30_legal/05_web-portal-and-similarity.md)·[3팀 04 0.3 하단](../../30_legal/04_risk-register.md) 의 45,000~1,080,000원 = 3팀 폐기값, 사용 금지

# 파일: adr/ADR-105-zero-data-collection.md

> 제목: 개인정보 = 게임 자체 수집 0, 저장 = 기기 localStorage
> 상태: **채택, 법적 효과 = [추정]** · 2026-12-08 · 결정 ID D13-3 (02-7), 기준값 6장 (관련 D2, D12-4, D13-2, D14-3/MR-08, [기준값 7.3](../../00_foundation/baseline-values.md))
> 한계: 범위 = 게임 자체 코드. 포털 SDK 가 처리하는 데이터는 별개이며 [미확인]. 법률자문 아님

## 1. 맥락

- 유료 자문 제외 (D8) → GDPR 27조 대리인 확인 = 무료 경로 없음 ([3팀 06 4.1 02-7](../../30_legal/06_free-path-reclass.md))
- 웹은 EEA 접속을 막을 수 없음 → EEA·영국 규정이 출시 전 과제 ([3팀 02 결론 2](../../30_legal/02_privacy-and-consumer.md))
- Poki = 외부 요청 기본 차단·개인정보 수집 금지, GameDistribution = 추적 소프트웨어 금지 ([3팀 05 2.3](../../30_legal/05_web-portal-and-similarity.md))

## 2. 대안 비교

| 속성 | **A. 자체 수집 0** | B. 식별자 없는 집계 분석 | C. 계정·서버·자체 분석 |
|---|---|---|---|
| 기기 밖 전송 (자체) | 0 | 집계값 | 식별자·기록 |
| 포털 약관 | 충돌 없음 [추정] | 도구별 승인 필요 (Poki) | Poki GA 승인 불가, GD 금지 |
| 처리자 의무 | 최소 [추정] | 도구 해당성 확인 필요 | 발생 [추정] |
| 자체 서버 통신 0 (D13-2) | 충족 | 전송 방식에 따라 충돌 | 충돌 |
| 얻는 지표 | 포털 통계 + 실험 기록지 | 자체 집계 | 개인별 재방문 |
| 판정 | **채택** | 미채택 | 미채택 |

- 출처 = [3팀 05 2.3·4장](../../30_legal/05_web-portal-and-similarity.md), [3팀 02 7장](../../30_legal/02_privacy-and-consumer.md), [6부서 보완본 1·9장](../../60_engineering/adopted/architecture-addendum.md)

## 3. 결정

1) 계정·자체 분석·자체 광고 없음, 자체 코드 수집 0 ([기준값 6장](../../00_foundation/baseline-values.md))
2) 저장 = localStorage ([기준값 6장](../../00_foundation/baseline-values.md))
3) GDPR 27조 대리인 = 수집 0 설계로 비해당 처리 [추정] (D13-3)
4) 일반 대상, 비개인화 기본, 아동 지향 연출 금지 ([추정], [기준값 7.3](../../00_foundation/baseline-values.md))

| 데이터 | 처리 주체 | 상태 |
|---|---|---|
| 진행·별·스트릭·설정 | 기기 안 localStorage | 설계 ([6부서 본문 7.2·8.2](../../60_engineering/lead-1/architecture.md)) |
| 광고 식별자·동의·접속 정보 | 포털 SDK | **[미확인]**: 항목·동의 신호·국외 이전 (U-64, PRV-04) |
| E0-0·E0 참가자 기록 | 사람 기록지, 원격 수집 0 | 이 ADR 범위 밖 ([6부서 보완본 9장](../../60_engineering/adopted/architecture-addendum.md)) |

## 4. 결과

| 구분 | 내용 |
|---|---|
| 좋은 점 | 개발자 보유 개인정보 ≈ 0 [추정], 서버·유출 통지 부담 축소 ([3팀 02 결론 6·7장](../../30_legal/02_privacy-and-consumer.md)) |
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
| 7 | 거절 분기의 CG 어댑터 = 진행 저장을 `SDK.data` 로 보내는 제안 → "저장 = localStorage" 와 불일치 | [6부서 본문 7.2](../../60_engineering/lead-1/architecture.md), [ADR-004 4장](../../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md) |
| 8 | 조문 열람 = 팀원 수준, 확신도 중~하 | [3팀 02 결론 7](../../30_legal/02_privacy-and-consumer.md) |

## 6. 되돌림 조건

1) 포털 확인 결과 개발자가 광고·데이터 처리 주체 → 27조 비해당 전제 소멸, 메인 재결정
2) 수익 사업 승격 + 동기화·순위표 요구 → 새 ADR ([6부서 보완본 9장](../../60_engineering/adopted/architecture-addendum.md))
3) 혼합·아동 대상 판정 → 연령 화면·광고 가설 재검토 ([3팀 02 5.2](../../30_legal/02_privacy-and-consumer.md))

- 1) = [3팀 06 4.1](../../30_legal/06_free-path-reclass.md) 의 처리 조건 ("광고 주체 = 포털" 확인) 을 뒤집은 것, 새 결정 아님

## 7. 관련 요구

- FR-16, FR-22, FR-23, FR-25, FR-28, NFR-02, NFR-03, NFR-10 / CON-05, CON-06 / GATE-G2

## 8. 출처

- [결정 기록 D2·D8·D13·D14-3](../../00_foundation/commander-decisions.md) / [기준값 6·7.3](../../00_foundation/baseline-values.md) / [3팀 02 결론·5~7장](../../30_legal/02_privacy-and-consumer.md) / [3팀 05 2.3·4장](../../30_legal/05_web-portal-and-similarity.md) / [3팀 06 4.1](../../30_legal/06_free-path-reclass.md) / [3팀 04 0.3](../../30_legal/04_risk-register.md) / [6부서 본문 7·8장](../../60_engineering/lead-1/architecture.md) / [6부서 보완본 1·2·9장](../../60_engineering/adopted/architecture-addendum.md)

# 팀원 6 전달

> OI·DX·OA 번호 미부여 (체크리스트 9.5), 타 팀 문서 수정 0

## 1. 원문 잔존 구값

| # | 위치 | 잔존 값 | 적용 값 | 담당 |
|:---:|---|---|---|---|
| 1 | [ADR-004 5·65·69행](../../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md) | 540,000~1,080,000원 | 396,000~594,000원 VAT 포함 (D14-3/MR-11) | 6부서 |
| 2 | [3팀 05 4장 145행](../../30_legal/05_web-portal-and-similarity.md), [3팀 04 48·113·114·131행](../../30_legal/04_risk-register.md) | 45,000~1,080,000원 계열 | 33,000~49,500 / 396,000~594,000원 | 3팀 |
| 3 | [9팀 03 8장 #14](../../85_strategy/03_strategy-verdict.md) | 최대 1,080,000원 | 594,000원 | 9팀 |
| 4 | [9팀 03 3.1 K4(a)](../../85_strategy/03_strategy-verdict.md) | 2027-02-08 | 코드 착수 + 10작업일 (D14-3/MD1) | 9팀 |
| 5 | [ADR-001 48행](../../60_engineering/lead-1/adr/ADR-001-stack.md), [ADR-005 43행](../../60_engineering/lead-1/adr/ADR-005-testing.md), [6부서 ADR 목록 34행](../../60_engineering/lead-1/adr/README.md) | `tsc` 승인 후 도입 | 설치 안 함 (D14-3/MR-10) | 6부서 |
| 6 | [6부서 ADR 목록 7·14행](../../60_engineering/lead-1/adr/README.md), [ADR-004 1·3·53행](../../60_engineering/lead-1/adr/ADR-004-portal-sdk-abstraction.md) | 어댑터 범위 결정 대기 | 안 B 확정 (D14-3/MD5) | 6부서 |
| 7 | [ADR-002 46행](../../60_engineering/lead-1/adr/ADR-002-generator-location.md), [ADR-003 9·99행](../../60_engineering/lead-1/adr/ADR-003-inkgrid-reuse.md) | 기초 문서 갱신 예정 | 갱신 완료 ([기초 분석 끝 절](../../00_foundation/inkgrid-analysis.md)) | 6부서 |
| 8 | [6부서 본문 8.2](../../60_engineering/lead-1/architecture.md), [6부서 보완본 2.1](../../60_engineering/adopted/architecture-addendum.md) 의 "ADR-004 87·95행" | 행 번호 어긋남 | 현행 93·101·102행 | 6부서 |

- 2~4 = ADR 밖 문서, 작성 중 발견분

## 2. 문서 간 불일치

| # | 항목 | 한쪽 | 다른 쪽 | 이 문서 처리 |
|:---:|---|---|---|---|
| 1 | 사업성 점수 | [기준값 4장·4.1 #1](../../00_foundation/baseline-values.md): A 18 / B 16, 13 / 12 는 판정 대기 | D13-1: 13 / 12 를 인정하고 판정 유지 | 13 / 12 + D13-1 병기, 기준값 갱신 = 메인 |
| 2 | 대조군 판 수 | [6부서 WBS C-18](../../60_engineering/lead-1/work-breakdown.md): 팩 6판 | [기준값 7.2](../../00_foundation/baseline-values.md): 판 1·4·6 | 기준값 (C군 노출 3판) |
| 3 | 대조군 진입 주소 | [6부서 빌드 보완본 3장 #1](../../60_engineering/adopted/build-and-deploy-addendum.md): `mode=chain` | [5부서 병합 지시서 2.1](../../50_uiux/adopted/01_grafts.md): `?arm=chain` | 미선택, 담당 확인 |
| 4 | 대조군 저장 위치 | [6부서 본문 7.2](../../60_engineering/lead-1/architecture.md): `overpaint-plus` 안 `.chain` | [5부서 병합 지시서 2.1](../../50_uiux/adopted/01_grafts.md): 별도 키 `chain-bloom-arm-v1` | 미선택 |
| 5 | 덧칠 저장 키 | [6부서 본문 7.2](../../60_engineering/lead-1/architecture.md): `overpaint-plus` | [5부서 흐름 저장 표](../../50_uiux/lead-1/user-flows.md): `overpaint-plus-v1` | 미선택 |
| 6 | CG 저장 | [6부서 본문 7.2](../../60_engineering/lead-1/architecture.md): `SDK.data` | [기준값 6장](../../00_foundation/baseline-values.md): localStorage | 기준값, 거절 분기 전 확인 |
| 7 | K-C 확정 뒤 행동 | [1팀 05 6.2·7장](../../10_idea/fun-audit/05_verdict.md): 생성 판 재검증 후 전환 재판정 | [9팀 03 3.2 K5c](../../85_strategy/03_strategy-verdict.md): 전환안 채택 | 1팀 문구 사용 |
| 8 | E0-0 비대면 대체 | [9팀 03 8장 #11](../../85_strategy/03_strategy-verdict.md): 화상 + 자극물 URL | [3팀 04 0.3.4](../../30_legal/04_risk-register.md): 파일·URL 배포 0, 대면 기기만 | 미선택, 실행 전 3팀 확인 |
| 9 | 앱 재검토 조건 | [ADR-007 4장 2)](../../60_engineering/adopted/adr/ADR-007-web-app-single-codebase.md): CG·GD 미달 → TWA 재검토 | [9팀 03 3.2](../../85_strategy/03_strategy-verdict.md): 수익 목적 종료 | ADR-007 조건 = 제안 유지 |

## 3. 미결

| # | 미결 | 막는 대상 | 담당 | 기한 |
|:---:|---|---|---|---|
| 1 | 원격 포털 SDK·Poki Inspector 업로드 승인 (OA-03) | 전 포털 제출 | 사용자 | 2027-01-04 |
| 2 | Poki 독점·비독점 결정 (PTL-01) + Q-L9 회신 | Poki 신청 | 메인 | 2026-12-31 (요청일) |
| 3 | GCRB 구분 질의 U-22 (OA-02) | 등급 지출 | 소유자 | 2027-01-31 |
| 4 | U-22 미회신 시 처리: 3팀 = 지출 금지, D12-6 = 명시 없음 | 등급 지출 | 메인 | 2027-01-31 전 |
| 5 | E0 A군 자극 출처 (G2 동결 빌드 / E0-0 동결 자극물) | E0 1차 | 1팀·메인 | 2027-02-23 전 |
| 6 | E0 1차 팔레트: A·C군에도 안B 를 쓰는지 (D14-1/R6 은 군별 명시 없음) | B − A, B − C 해석 | 1팀·4부서·메인 | 2027-02-23 전 |
| 7 | 집계 고정 파일 `e0-0_aggregation-lock.md` 미작성 [확인: 폴더 조회 2026-12-08] | E0-0 모집 | 메인 지정자 | 2026-12-21 |
| 8 | 법률 조건 ① ↔ Poki `init()`, 조건 ② ↔ 문구 표시 | 포털 빌드 | 3팀 | 2027-01-04 |
| 9 | 포털 SDK 데이터 항목·동의 (U-64), 광고 주체 확인 (02-7) | ADR-105 전제 | 3팀 | U-64 = 2027-02-23 / 02-7 = 웹 출시 전 |
| 10 | 거절 시 재신청·내용수정 신고 비용, 상한 초과 가능 | CG·GD 제출 | 3팀·소유자 (U-22 에 질문 추가) | 2027-01-31 |
| 11 | 참가자 기록지의 개인정보 처리 기준: 기록지 r2·공통 규칙·3팀 문서 grep 0건 [확인: 검색식 한정] | E0-0 | 1팀·3팀 | E0-0 첫 참가자 전 [추정] |
| 12 | ADR-002·005·006 본 결정 = 메인 승인 기록 없음 | 구현 착수 범위 | 메인 | C-01 착수 전 [추정] |

# 검증 기록

> 실행 2026-12-08, 팀원 3. 자기 점검이며 검수 통과 아님

| 점검 | 결과 | 확인 수준 |
|---|---|---|
| 상대 링크 실존 | 214건 (고유 파일 30개), 깨짐 0. `members/`·`adr/` 두 위치 기준 모두 | [확인: 스크립트] |
| 링크 안 장·행 번호 | 열람한 원문 기준 기재, 전수 자동 대조 안 함 | [확인: 열람] |
| 신규 ADR 길이 | 5건 모두 90행 이내 (76~88행) | [확인: 스크립트] |
| 요구 ID | 체크리스트 9.1·9.2 에 없는 ID 0건 | [확인: 스크립트] |
| 단독 "동결본" | 금지어 설명 1건만 | [확인: 스크립트] |
| 이항 확률 (ADR-103 5장 #3) | 0.3196 / 0.34375 | [확인: 계산] |
| E0-0 동결 자극물 해시 | `712770cedb8e`·`6bd9cd7e0e0b`·`375e3b32c8c7` = 기준값 5장과 일치 | [확인: sha256] |
| 기준값·결정 기록 | `c43205693ed7`·`a21293ec46b8`, 작성 전후 같음 | [확인: sha256] |
| 새 결정 | 0건. 정리·해석한 줄은 [추정] 또는 "새 결정 아님" 표기 | 자기 점검 |
| 외부 URL 재열람 | 0건, 외부 사실 = 부서 원문의 확인 수준 승계 | - |
