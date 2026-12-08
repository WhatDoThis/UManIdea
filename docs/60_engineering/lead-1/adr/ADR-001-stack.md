# ADR-001 스택: vanilla TypeScript + Canvas 2D, 런타임 의존성 0

> 결정: **A. vanilla TS + Canvas 2D, 런타임 의존성 0, 형 문법 = 지울 수 있는 문법만**
> 상태: 제안 · 2026-12-08 (승인 = 메인) / 메인 결정 기록: - / 원자료: `members/03_adr-drafts.md` 1장, `members/04_spike-measurements.md`, `spike/out-canvas-sketch.txt`
> 구분: **통합 본문 (기준안 = 2안 재판정)** / 보완본 `docs/60_engineering/adopted/` 함께 적용, 충돌 시 보완본 우선 ※ 예외: 형·시그니처 = `architecture.md` 2.5 우선 (`docs/60_engineering/_adoption.md` 2장)
> 검수 3회차 정정 (2026-12-08): Q6 = 상태 줄 메인 결정 기록 칸 (본문 변경 0)
> 채택 경로 (검수 2회차 재기록): 2안 K14 = 4 (ADR-L2-01 3행 "미승인 시 Canvas 2D 실행기로 출시") → 규칙 4) 비발동 / 규칙 5) 3안 K14 5점 병합 검토 → PixiJS 목표 실행기 폐기 → 2안 출시 경로 (Canvas 2D) = 이 ADR A 와 같음, 근거 실측 = 1안 (`_adoption.md` 2.1)
> 취합 정정: m3 원안 1.5 #3 "연출 Canvas 2D 로 구현 완료 [확인]" = 오류 (프로토타입 canvas 0건, DOM+SVG) → 아래 1.5 #3 로 교체

## 1. 맥락

- 대상 = 웹 포털 (D2), 360px 저사양 Android 브라우저 포함
- 프로토타입 = 단일 HTML + 순수 JS 엔진, 외부 라이브러리 0, 화면 = DOM+SVG [확인: 실행 grep canvas 0건]
- 동결본 크기 = 73,269 B / gzip 22,136 B [확인: 실행]
- 제약: 설치·다운로드 금지 (CLAUDE.md 4장), 현금 ≤ 80.15 USD (D8), G2 소유자 40 h

## 2. 선택지 비교

| 속성 | A. vanilla TS + Canvas 2D | B. Phaser | C. PixiJS | D. KMP JS/Wasm | E. Godot 웹 |
|---|---|---|---|---|---|
| 런타임 (원본 / gzip) | 엔진+기호+렌더러 스케치 [단순 제거] gzip 8,320 B [확인: 실행] | 1,375,080 / 356,203 B (v4.2.1) [확인: bundlephobia] | 995,155 / 282,430 B (v8.23.0) [확인: bundlephobia] | gzip 약 342 KB [미확인: 커뮤니티] | 압축 약 4 MB [미확인: 커뮤니티] |
| 런타임 의존성 | 0 | 1 | 1 | Kotlin 런타임 | 엔진 wasm |
| 빌드 도구 설치 | 0 (node 24 내장 형 제거) | npm | npm | Gradle·JDK | 에디터·템플릿 |
| 학습 비용 (8팀) | 최저 (프로토타입 언어) | 중 | 중 | 상 | 상 |
| 157 테스트 | 형 제거만으로 재사용 | 엔진 분리 시 | 엔진 분리 시 | 재작성 | 재작성 |
| 필요 기능 적합 | 격자 25~36칸 → 2D 충분 | 과잉 | 과잉 (WebGL) | 충분 | 과잉 |

- 핵심: A ↔ C 약 34배, A ↔ B 약 43배 (gzip) [계산]
- PixiJS 비교 단일값 = 위 표 gzip 282,430 B (검수 2회차 통일) / Poki 가이드 "압축 빌드 130 KB" (S03) = 압축 방식 미기재 → 비교 미사용

## 3. 결정

- A 채택
- 형 문법 = interface·type·형 주석만, `enum`·`namespace`·매개변수 속성 금지
- Canvas 범위 = 판·목표판·칩, 버튼·문구 = DOM (접근성·i18n)

## 4. 결과

1. `.ts` → node 내장 `module.stripTypeScriptTypes()` → `.js` (공백 치환, 크기 증가 0: 850 B → 850 B) [확인: 실행]
2. 엔진 = `overpaint-engine.js` 686줄 → TS ES 모듈 (UMD 제거)
3. 렌더러 = 새로 작성 (프로토타입 SVG → Canvas), 기호 경로 `Path2D` 재사용 [확인: 실행 스케치]
4. 번들 = HTML 1 + JS 1, 예산 ≤ 100 KB gzip (`architecture.md` 6장)

## 5. 대가 · 위험

| # | 위험 | 영향 | 대응 |
|:---:|---|:---:|---|
| 1 | tsc 없음 → 형 오류 미검출 | 중 | 테스트로 보완, tsc = 개발 의존성 1개 메인 승인 후 [미확인] |
| 2 | `stripTypeScriptTypes` 실험 기능 (경고 출력) | 중 | node v24.11.1 고정, 실패 시 JS + JSDoc `// @ts-check` 후퇴 |
| 3 | 렌더러 신규 작성 (프로토타입 = SVG) | 중 | 스케치 1,862 B 로 그리기·히트 테스트·66px 칸 확인, 클리어 연출은 C-05 에서 신규 [미확인: 연출 비용] |
| 4 | 실제 래스터 속도 미측정 | 중 | G2 C-15 브라우저 측정 |
| 5 | 앱 전환 시 네이티브 기능 부족 | 하 | 앱 보류 (D2) |

## 6. 출처

- https://bundlephobia.com/api/size?package=phaser · https://bundlephobia.com/api/size?package=pixi.js (2026-12-08) [확인: 열람]
- Kotlin/Wasm: https://slack-chats.kotlinlang.org/t/13871366/to-follow-up-with-my-previous-wasm-vs-js-findings-it-s-nice- [미확인]
- Godot: https://github.com/JohannesDeml/Godot-Web-LoadingTest , https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html [미확인]
