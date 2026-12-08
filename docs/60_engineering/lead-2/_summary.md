# 6부서 설계 · 팀장 2 요약

## 결론 (3줄 이내)

- 덧칠 순서+ = 순수 JS 코어 + 순수 view(`render(vm, viewport) → commands[]`) + 실행기 1곳 (PixiJS v8 목표 / Canvas 2D 출시 경로), 판 = 빌드 시 Python 생성 정적 묶음, 백엔드 0
- 포털 SDK = 단일 인터페이스 + 빌드 시 1구현 주입, 외부 요청 = SDK 1개, 현재 gzip 52KB (< 10MB 의 0.5%)
- 코드 착수 2027-02-01 (E0-0 + G0 후), 16작업일 × 3트랙에 필수 배치, 소유자 h 25.55~30.55 / 최대 37.60 ≤ 40 / 채점 125/130

## 결정 사항

| # | 결정 | 근거 | 확인 수준 |
|:---:|---|---|---|
| 1 | 렌더링 = PixiJS v8 목표 + Canvas 2D 출시 경로, Phaser 비채택 (ADR-L2-01) | 빈 프로젝트 PixiJS 130KB < Phaser 290KB, 반입 = 다운로드 승인 필요 | [확인: Poki 엔진 안내] / 승인 [미확인] |
| 2 | 로직·view = 엔진·DOM 참조 0 | 엔진 4파일 grep 0건, 팀장 스파이크 365판 멱등·히트 실패 0 | [확인: 실행] |
| 3 | 판 = 빌드 시 Python 생성 + node 전수 재검증, 실행 시 생성 금지 (ADR-L2-02) | 토 1판 p95 1,346.8ms·최대 2,474.9ms (데스크톱), 묶음 17,382 B gzip/년 | [확인: 실행] / 저사양 환산 [미확인] |
| 4 | 묶음 형식 `inkboards-v2` (`aha_color`·`aha_cells`·`aha_rule`, v1 승격) | JSON Schema draft 2020-12 + 코드 검사 7종 | [확인: 기존 묶음 구조 실행] |
| 5 | InkGrid 재사용 = 아니오, 참고 3건 2.5 h (ADR-L2-03) | 1,028줄·48/103 테스트 대조, 혼합·동시 규칙 ↔ 덧칠 순서·색당 1개 | [확인: `wc -l`·`@Test`] |
| 6 | 포털 SDK 단일 인터페이스 + 빌드 시 주입 (ADR-L2-05) | 3포털 호출 방향·이름 상이, 외부 요청 1개 | [확인: 공식 문서] / GD 일부 [미확인] |
| 7 | `gameplayStart` = 판 표시 후 첫 판 조작 입력 | Poki 품질 요구 | [확인] |
| 8 | 오디오 = WebAudio 합성음, 자산 0 B (ADR-L2-06) | 시제품 `AudioContext` 사용 중 | [확인: grep] |
| 9 | 테스트 = `node:test` 만, 157건 → 이전 55 / 재작성 26 / 폐기 76 (ADR-L2-04) | `node --test …/*.test.js` 157/0 | [확인: 실행] |
| 10 | 산출물 = `index.html` + `app.js` 1개 (묶음 내장, `fetch` 0) | 통신 검사 단순화, CSP `script-src 'self'` | 통합 결정 |
| 11 | 호스팅 = Cloudflare Pages / GitHub Pages 예비, 0 USD | 대역폭 무제한·한도 초과 정지 없음 | [확인: H1~H6] |
| 12 | 성능 예산 = 첫 다운로드 ≤ 500KB gzip·JS ≤ 200KB·첫 상호작용 ≤ 3초 | Poki 5MB 의 1/10 | 수치 [확인] / 360px 실측 [미확인] |

## 산출물

| 파일 | 내용 |
|---|---|
| `docs/60_engineering/lead-2/reference-implementations.md` | 레퍼런스 15종 × 7축, 포털 SDK 대응표, 시사점 14행 |
| `docs/60_engineering/lead-2/architecture.md` | 모듈 10종·API, 렌더 계약, JSON Schema, 상태도, SDK 어댑터, 저장·보안, 앱 경로, 성능 예산 |
| `docs/60_engineering/lead-2/adr/ADR-L2-01` ~ `06` | 스택·생성기 위치·InkGrid·테스트·포털 SDK·오디오 |
| `docs/60_engineering/lead-2/test-strategy.md` | TDD, 157 분류, 속성 P1~P9, 화면 V1~V9, SDK·저장·빌드 검사 |
| `docs/60_engineering/lead-2/build-and-deploy.md` | 호스팅 비교, 빌드 5단계, 포털 제출·출시 점검표 |
| `docs/60_engineering/lead-2/work-breakdown.md` | 착수 조건 3종, 작업·추정, 범위 3단, 소유자 h, 간트 |
| `docs/60_engineering/lead-2/spike/lead_render-contract.*` | 팀장 스파이크 (360px 렌더 계약 검사) |
| `docs/60_engineering/lead-2/_scorecard.md` | 2회차 채점 125/130, 잔여 결함 처리 |

## 미해결·위험

- 엔진 파일(PixiJS)·esbuild 반입 승인 미정 → 기한 2027-01-15, 미승인 시 Canvas 2D 출시
- 저사양 Android 360px 첫 상호작용 실측 0회 → I07 실기기 측정
- 법률 조건 ① (첫 판 전 SDK 미초기화) ↔ Poki 시작 시 init → 3팀 확인 (기한 2027-01-04)
- 포털 SDK 통신 ↔ 등급분류 "비네트워크" 해석 → 3팀 확인
- K4(a) 2027-02-08 = 구판 기준, 최소판 불인정 시 미충족 → 9팀 재산정 요청 (M1)
- G0 지연 ≥ 9작업일 → 동결일 이동 = 메인 결정 (M2)
- 연쇄 번짐 생성기·규칙 명세 없음 (손 제작 6판) → 1팀 결정
- GD API 일부·크기 상한 [미확인] → G3 제출 전 확인
- 레퍼런스 로딩 시간 실측 0종 (다운로드 금지)

## 다음 팀에 넘기는 입력

- 부서장: 채택 비교 시 `_scorecard.md` 5장 (팀원 간 엇갈림 해소 7건)
- 메인: 결정 요청 M1~M4 (`work-breakdown.md` 7장)
- 8팀: G0 후 착수 작업 I01~I07·V01·B01~B03, ES 모듈 변환·연쇄 번짐 코어 추출 (`architecture.md` 2.3·2.4)
- 3팀: 법률 조건 ①·비네트워크 해석 (`architecture.md` 13장 R1·R10)
- 4·5부서: 360px 배치값 (`architecture.md` 12.4), 칸 최소 크기 V2, 한글 글꼴 결정
- 7팀(PRD·ADR): `adr/` 6건 제안 상태 → 채택 기록
