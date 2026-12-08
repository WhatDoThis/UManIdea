# ADR 목록 (6부서 통합 설계)

> 구분: **통합 본문 ADR (기준안 = 2안 재판정)**, ADR-007 = 보완본 `docs/60_engineering/adopted/adr/`, 충돌 시 보완본 우선 ※ 예외: 형·시그니처 = `architecture.md` 2.5 우선 (`docs/60_engineering/_adoption.md` 2장)
> 검수 3회차 정정 (2026-12-08): 메인 결정 기호 M5 → MD5 (시험 ID M1~M18 과 분리, Q14-5), ADR-002 3.1 puzzlegen 판정 행 (Q5), ADR-003·004·005 절 = 템플릿 정렬·ADR-005 "대가" 절 신설·전 ADR 상태 줄 "메인 결정 기록" 칸 (Q6), ADR-004 h 131/139·수수료 [미확인: U-22] (Q4), ADR-007 우선 규칙 (Q14-6)
> 검수 2회차: ADR-002 4장 #1 = "대조", ADR-003 머리 = 정정 있음, ADR-004 GD 신호·위험 #9~#12, ADR-006 4장 대가·위험 분리, 후속 후보 3행 추가

> 결론: 7건 전부 제안 상태 (ADR-004 = 메인 결정 MD5 대기, 구 M5), 승인 = 메인 / 공통 템플릿 = 맥락 · 선택지 비교 · 결정 · 결과 · 대가·위험 · 출처 / 상태 줄 = "메인 결정 기록: <MD 번호·일자> 또는 -" 칸 필수 (검수 3회차)

| ADR | 결정 | 취합 변경 |
|---|---|---|
| [ADR-001](ADR-001-stack.md) | vanilla TS + Canvas 2D, 런타임 의존성 0 | m3 [확인] 오기 정정 |
| [ADR-002](ADR-002-generator-location.md) | 빌드 시 Python 생성 → 팩 내장 | 풀이기 제외 주장 정정 / 검수 2회차: 파이프라인 aha = 대조 |
| [ADR-003](ADR-003-inkgrid-reuse.md) | InkGrid `core-domain` 미재사용 (main 1,028줄·48테스트 이식 0, 재사용률 0.0%), 범위 밖 자산 = ADR-002 | 검수 1회차: 줄 수 정정 |
| [ADR-004](ADR-004-portal-sdk-abstraction.md) | `PortalAdapter` + 자기 출처 판별, G2 동결본 = Poki + mock (권고안 B, 메인 결정 MD5) | 검수 1회차: C-12 모순 해소안 2개 상신 |
| [ADR-005](ADR-005-testing.md) | `node:test` 5계층, 설치 0 | 폐기 수 77 통일 |
| [ADR-006](ADR-006-audio.md) | Web Audio 합성, 파일 0 | 검수 2회차: 대가·위험 절 분리 |
| [ADR-007](../../adopted/adr/ADR-007-web-app-single-codebase.md) | 웹 포털 빌드 1종, 앱 보류 (재개 시 TWA 1순위) | 부서장 신설 |

```mermaid
flowchart LR
  A1[001 스택] --> A3[003 8팀 엔진 원본]
  A3 --> A5[005 테스트]
  A2[002 빌드 시 생성] --> A5
  A4[004 PortalAdapter] --> A5
  A4 --> A6[006 마스터 게인 음소거]
  A1 --> A7[007 앱 경로 보류]
```

## 후속 ADR 후보

| 후보 | 현재 결정 위치 | ADR 미작성 사유 | 작성 시점 |
|---|---|---|---|
| i18n | `architecture.md` 2.6 | 출시 언어 미결 | 5부서 언어 결정 후 |
| tsc 도입 | `build-and-deploy.md` 1장 | 설치 승인 사항 | 승인 후 |
| 렌더 계약 (순수 view + 실행기 1곳) | 보완본 3장 | 구현 전 시험 형태만 확정 | C-05 착수 전 |
| 성능 예산 (100 KB·5초) | `architecture.md` 6장 + 보완본 7장 | 실측 0 (C-15) | C-15 후 |
| 백엔드 0 | 보완본 9장 | 사업 전제(D1·D8) 고정 → 되돌림 조건만 | 수익 사업 승격 시 |
| 호스팅 (G2 없음) | `adopted/build-and-deploy-addendum.md` 1장 | 계정 생성 = G3 | G3 착수 전 |
| 저장 방식 (localStorage 단일 키) | `architecture.md` 7장 | 5부서 키 이름 합의 대기 | 합의 후 |
| 빌드·모듈 IIFE 결합 (검수 2회차) | `build-and-deploy.md` 2.1 (X6·X7) | 스케치 1건 (3모듈)만 실증, 실제 모듈 수 결합 미실행 | C-01 첫 빌드 후 (2027-02-01~) |
| 판 묶음 v2 스키마 mode 분기 (검수 2회차) | `architecture.md` 3.2 + 보완본 5장 | 연쇄 번짐 규칙 명세(1팀·8팀) 대기 → 필드 변경 가능 | 명세 수령 후 (2027-01-04 [제안]) |
| 오류 코드 계약 (`ErrorCode` 13·chain 3) (검수 2회차) | `architecture.md` 2.5·2.5.2 + 보완본 6장 | i18n 키 이름 (5부서) 미확정 | C-02 착수 전 |
