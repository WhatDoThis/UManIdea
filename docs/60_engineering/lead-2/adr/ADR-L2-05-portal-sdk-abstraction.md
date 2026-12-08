# ADR-L2-05 포털 SDK 추상화: 단일 인터페이스 + 빌드 시 1구현 주입

> 결론: **셸은 단일 인터페이스만 호출**, 빌드 인자 `portal=` 로 구현 1개 + SDK `<script>` 1개만 포함
> 상태: 제안 (팀장 2 통합 확정, 부서장 채택 대기) / 날짜 2026-12-08 / 원자료 m3 16.1 / 인터페이스·대응표 = `../architecture.md` 7장

| 항목 | 내용 |
|---|---|
| 맥락 | 포털 3곳 (Poki → 거절 시 CG + GD, D2) SDK 이름·이벤트·광고 호출 차이 (`architecture.md` 7.2) / 외부 요청 = 포털 SDK 1개 (`architecture.md` 9.1) / Poki 첫 입력 start 규칙 (`architecture.md` 6.1) |
| 결정 | **A. 단일 인터페이스 + 빌드 시 1구현 주입** |

| 기준 | A. 단일 인터페이스 + 빌드 시 1구현 주입 | B. 단일 인터페이스 + 런타임 포털 감지 | C. 포털 전용 직접 호출 (Poki Phaser 플러그인 등) |
|---|---|---|---|
| 방식 | 빌드 인자 `portal=` → 구현 1개 + SDK `<script>` 1개 포함 | 도메인·`window` 객체 검사 후 구현 선택, 3구현 모두 포함 | 셸·장면에서 `PokiSDK.*` 직접 호출, Phaser 는 `@poki/phaser-3` 플러그인 [확인: https://developers.poki.com/guide/sdk-phaser] |
| 외부 요청 | 빌드당 SDK 1개 (`architecture.md` 9.1 충족) | 감지 전 후보 SDK 로드 위험 [추정] | 1개 |
| 셸 포털 분기 | 0 | 0 (감지부 1곳) | 포털 수만큼 |
| 첫 입력 start 규칙 (https://developers.poki.com/guide/requirements-quality) | 셸이 시점 통제 → 충족 | 충족 | 플러그인 = 장면 시작 시 자동 `gameplayStart` + `autoCommercialBreak` 기본 켬 [확인: https://developers.poki.com/guide/sdk-phaser] → 첫 입력 규칙과 어긋남 [추정] |
| 엔진 결합 | 0 (엔진 무관) | 0 | Phaser 고정 (ADR-L2-01 과 충돌) |
| 시험 | 로컬 더미 `calls[]` 단언 | 감지 분기 시험 추가 | 포털별 실기 시험만 |
| 오감지 위험 | 0 (빌드 시 고정) | 포털 iframe 도메인 변경 시 오감지 [추정] | 0 |
| 크기 | 구현 1개분 | 구현 3개분 (수 KB [추정]) | 플러그인 + 엔진 |

- 결과 (좋음): 셸 = `architecture.md` 7.1 인터페이스만 호출, 상태도 SDK 지점 시험 = Node 에서 로컬 더미로 자동화
- 결과 (좋음): D13-2 "자체 서버 통신 0" 검증 단순 (빌드 산출물 외부 주소 = SDK 1개)
- 결과 (나쁨): 포털 수만큼 빌드 산출물 (3 + 로컬 1 = 4종) → 빌드 스크립트·제출 관리 필요 (`build-and-deploy.md` 4.3)
- 결과 (나쁨): Poki 플러그인의 자동 음소거·입력 차단 이점 상실 → `architecture.md` 7.3 규칙을 셸에서 직접 구현
- 되돌림 조건 1: 포털 1곳이 "빌드 1개로 여러 포털 배포" 를 요구 → B 로 전환 (감지부만 추가, 셸 불변)
- 되돌림 조건 2: (Phaser 비채택, ADR-L2-01) 엔진 변경으로 Phaser 확정 + Poki 가 플러그인 사용을 심사 요건화 → C 를 Poki 구현 내부에만 한정 적용 (인터페이스 유지)
- 되돌림 비용: A → B = 감지 함수 1개 + 구현 3개 동시 포함 [추정], 셸·코어 변경 0
