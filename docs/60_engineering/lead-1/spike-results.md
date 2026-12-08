# 핵심 주장 스파이크 실측 결과 (6부서 통합 본문)

> **주의 (검수 2회차 Q12)**: 스파이크 = 참고 자료, 제품 코드는 C-xx 실패 시험부터 새로 작성, **복사 반입 금지**

> 결론: 의존성 0·최소 번들·빌드 시 생성 주장 = 설치 0 실측으로 성립. 코어(엔진+기호+Canvas 렌더러)+1년 팩+캠페인 한 파일 gzip **29,372 B**, 기기 생성은 토·일 판당 평균 약 0.29초(데스크톱 하한) → 금지
> 측정: 2026-12-08, i7-1165G7·node v24.11.1·node 내장 기능만 / 원자료: `members/04_spike-measurements.md` (m4), `spike/` (팀장)
> 구분: **통합 본문 (기준안 = 2안 재판정)** / 보완본 `docs/60_engineering/adopted/` 함께 적용, 충돌 시 보완본 우선 ※ 예외: 형·시그니처 = `architecture.md` 2.5 우선 (`docs/60_engineering/_adoption.md` 2장)
> 검수 2회차 보존 (Q8): `spike/vc-harness.html`·`vc-capture.cjs` → `out-vc-capture.txt` (Edge 360px 2회 sha256 동일), `snapshot-sketch.test.cjs` → `out-snapshot-sketch.txt`, lead-2 재실행 → `out-lead2-render-contract.txt`, `parse-cost-sketch.cjs` → `out-parse-cost-sketch.txt` (Q7), `out-inkgrid-test-count.txt` (Q5), `out-submission-hashes.txt` (Q13), `schema-check.cjs` = `__dirname` 기준 (작업 폴더 무관)
> 검수 1회차 추가 스파이크: `spike/schema-check.cjs` (mode 분기 스키마 9/9)·`spike/bundle-iife-sketch.cjs` (IIFE 결합 PASS)·`spike/out-engine-fail-grep.txt` (fail 13건)·`spike/out-inkgrid-wc.txt` (1,028·455·741), 실행 = 작업 폴더 `C:/Project/UmanIdea` 에서 `node <경로>`
> 검수 3회차 정정 (2026-12-08): Q8 drawBoard 인용 10.9 → 10.5 ms (원문 `spike/out-canvas-sketch.txt` 14행), 1회차 12.5 ms = [미확인: 출력 원문 미보존], 재현 인용 = 0장 표·번호 목록 (Q14-4)
> 미확인: 저사양 Android 실기기 시간, 압축기 최소화 크기, 실제 래스터 비용

## 0. 재현 기록 (`canvas-sketch.cjs`, 바이트 값 = 매회 전부 일치, `drawBoard` 시간만 변동)

| 회차 | 작업 폴더 | drawBoard 중앙값 | 판당 | 근거 |
|---|---|---:|---:|---|
| 원문 (팀장 1) | - | 11.6 ms | 0.0319 ms | [확인] `spike/out-canvas-sketch.txt` 4행 |
| 검수 1회차 재실행 | - | 12.5 ms | - | [미확인: 출력 원문 미보존] |
| 검수 2회차 재실행 | `/tmp` | 10.5 ms (구 인용 10.9 = 오기) | 0.0287 ms | [확인] 같은 파일 14·18행 |
| 검수 3회차 재실행 | `lead-1/spike` | 12.1 ms | 0.0331 ms | [확인: 재실행] 같은 파일 26·30행 |

1) 시간 변동 폭 10.5~12.1 ms (확인분 3회) = 판당 < 0.04 ms → 판정 불변
2) `render-sketch.js` = `canvas-sketch.cjs` 28행 `require`·49행 크기 측정 대상 (**수정 금지: 1,862 B 기준값** → 머리 주석 추가 0, 주의 문구 = `canvas-sketch.cjs` 3행)

## 1. 주장별 판정

| 주장 | 판정 | 근거 |
|---|:---:|---|
| 런타임 의존성 0 | 확인 | 엔진 4파일 require·import 0 (주석 제외) |
| 번들 작음 | 확인 | 2장 |
| '최소' (타 방식 대비) | 확인 (공개 수치 대비) | PixiJS gzip 282,430 B / Phaser 356,203 B (bundlephobia) ↔ 코어 8,320 B |
| Canvas 2D 렌더러 실현 | 부분 확인 | 스케치: 기호 6종 `Path2D`·360×640 칸 66px·히트 테스트 [확인: 실행], 실제 래스터 [미확인] |
| 빌드 도구 설치 불필요 | 확인 | `stripTypeScriptTypes` 850 B → 850 B, 실행 출력 일치 |
| 빌드 시 생성 | 확인 | 3장 |
| 시드 결정성 | 확인 | 5회 sha256 동일 |
| 기존 테스트 157 | 확인 | 157 / 0 |

## 2. 크기 (gzip level 9)

| 대상 | 원본(B) | gzip(B) |
|---|---:|---:|
| `overpaint-engine.js` + `symbols.js` | 32,756 | 10,336 |
| 위 [단순 제거] | 25,423 | 7,758 |
| Canvas 렌더러 스케치 | 1,862 | 967 |
| [단순 제거] 엔진+기호+렌더러 한 파일 | - | 8,320 |
| + `daily_2027.json` + `campaign_v1.json` 한 파일 | 154,198 | **29,372** |
| `daily_2027.json` (365판) | 110,036 | 17,382 |
| 프로토타입 단일 HTML (DOM+SVG) | 73,269 | 22,136 |

## 3. 생성·검증 속도 (5회 중앙값, 데스크톱)

| 측정 | 값 |
|---|---:|
| 365판 일괄 생성 (기준 B·C·D 제외 = 하한) | 31,471.4 ms |
| 토 판당 평균 / 수율 | 294.5 ms / 0.231% |
| 일 판당 평균 / 수율 | 287.0 ms / 0.232% |
| 365판 `verifyBoard` 재판정 | 302.8 ms (판당 0.83 ms), 365/365 통과 |
| 365판 `drawBoard` (대역 ctx, JS 호출만) | 11.6 ms (판당 0.032 ms) |

## 4. 실제 출력 원문

```text
# canvas-sketch  node v24.11.1
판 D2027-01-01 paint(answer)=target: true | 360x640 칸 크기 66px (>=44: true) | fillRect 26회 | 그리기 호출 총 102회
히트 테스트 (2.5칸, 3.5칸) → r3 c2
365판 drawBoard 5회 중앙값 11.6 ms (판당 0.0319 ms, 대역 ctx)
렌더러 스케치 원본 1862 B / gzip 967 B / [단순 제거] gzip 713 B
[단순 제거] 엔진+기호+렌더러 한 파일 gzip 8320 B
위 + daily_2027 + campaign_v1 한 파일 원본 154198 B / gzip 29372 B (UI·상태 기계·i18n·오디오·포털 어댑터 미포함)
```

```text
[1] 365판 일괄 생성 (시드 20262027, 출제 조건 A + 요일 사양, 기준 B·C·D 제외)
회차별 총 ms: 37522.0 / 31465.6 / 30810.2 / 31471.4 / 31721.2  → 중앙값 31471.4 ms
회차별 결과 sha256 앞 12자: 6b9ed9587f66 / 6b9ed9587f66 / 6b9ed9587f66 / 6b9ed9587f66 / 6b9ed9587f66  → 전 회차 동일 (결정적)
[3] daily_2027.json 365판 JS verifyBoard (실행 시 검증 비용)
회차별 총 ms: 316.0 / 300.6 / 293.5 / 303.2 / 302.8  → 중앙값 302.8 ms, 판당 0.8296 ms
```

- 팀장 재실행: `bundle-size.cjs`·`ts-strip.cjs` 출력 m4 원문과 바이트 일치 [확인: 실행]

## 5. 재현 명령 (작업 폴더 `C:\Project\UmanIdea`)

1. `node docs/60_engineering/lead-1/members/spike/bundle-size.cjs`
2. `node docs/60_engineering/lead-1/members/spike/gen-speed.cjs 5` (약 3.5분)
3. `node docs/60_engineering/lead-1/members/spike/ts-strip.cjs`
4. `node docs/60_engineering/lead-1/spike/canvas-sketch.cjs`
5. `node --test "docs/80_gameplay/prototypes/tests/*.test.js"`
6. `node docs/60_engineering/lead-1/spike/schema-check.cjs` (작업 폴더 무관, 2회차 `/tmp` 실행 = `out-schema-check.txt` 와 동일 [확인: diff 0])
7. `node docs/60_engineering/lead-1/spike/vc-capture.cjs <스크래치 Windows 경로>` (기존 설치 Edge, 외부 접속 0)
8. `node --test --test-reporter=tap [--test-update-snapshots] docs/60_engineering/lead-1/spike/snapshot-sketch.test.cjs`
9. `node docs/60_engineering/lead-2/spike/lead_render-contract.js` (원본 수정 0, 출력 = `lead-1/spike/out-lead2-render-contract.txt`)
10. `node docs/60_engineering/lead-1/spike/parse-cost-sketch.cjs`

## 6. 한계

| # | 항목 | 상태 |
|:---:|---|---|
| 1 | 저사양 Android 환산 배수 | [미확인] (web.dev 2~5배 = 구문 분석 기준, v8.dev 저사양 실행 6배 = 실행 기준) → 보완본 7.2 가정치에만 사용 |
| 2 | 압축기(terser·esbuild) 최소화 | [미확인] (설치 금지) |
| 3 | 렌더러 = 스케치 (클리어 연출·DOM UI 제외) | 하한값 |
| 4 | 생성 = 현행 8장 사양, 기준 B·C·D 제외 | 하한값 |
| 5 | 브라우저 실측 | [미확인] (node V8 만) |
| 6 | 기기 1대, 5회 | 단서 |

## 7. 검수 2회차 추가 실측 (2026-12-08, node v24.11.1, i7-1165G7)

| # | 대상 | 결과 | 원문 |
|:---:|---|---|---|
| 1 | Edge 360px iframe 캡처 2회 | PNG 600×800 25,714 B, sha256 `2db5011243804ce8…` 2회 동일 | `spike/out-vc-capture.txt` |
| 2 | 내장 스냅샷 | 1회 pass → 재실행 pass 1/fail 0 → 변조 fail 1 → 복원 pass 1 | `spike/out-snapshot-sketch.txt` |
| 3 | 팀장 2 렌더 계약 재실행 | 멱등 실패 0·히트 30,807·최소 칸 56px·`view_gzip9_bytes=670` | `spike/out-lead2-render-contract.txt` |
| 4 | 파싱·컴파일·최상위 실행·JSON | 합 1.43 ms (compile 0.59·run 0.35·JSON 0.49, 7회 중앙값) | `spike/out-parse-cost-sketch.txt` |
| 5 | InkGrid 전체 `@Test` | 103 = 32파일 (app 42·core-domain 48·tools 13) | `spike/out-inkgrid-test-count.txt` |
| 6 | 제출본·원자료 해시 | 2회차 수정 전 sha256 목록 | `spike/out-submission-hashes.txt` |
