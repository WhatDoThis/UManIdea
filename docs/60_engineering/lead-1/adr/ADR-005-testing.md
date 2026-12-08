# ADR-005 테스트: node 내장 `node:test` + 5계층, 설치 0

> 결정: **A. `node:test` + `node:assert/strict`, `.test.ts` 형 제거 직접 실행, 5계층 (단위·생성기 속성·팩 검증·화면·포털 mock)**
> 상태: 제안 · 2026-12-08 / 메인 결정 기록: - / 원자료: `members/03_adr-drafts.md` 5장, `members/05_test-and-release.md` 2·3장
> 구분: **통합 본문 (기준안 = 2안 재판정)** / 보완본 `docs/60_engineering/adopted/` 함께 적용, 충돌 시 보완본 우선 ※ 예외: 형·시그니처 = `architecture.md` 2.5 우선 (`docs/60_engineering/_adoption.md` 2장)
> 검수 3회차 정정 (2026-12-08): Q6 = 5장 "대가" 절 신설 (구 "5. 위험" → "5. 대가 · 위험", 위험 3행 유지·대가 3행 추가), 상태 줄 메인 결정 기록 칸
> 취합 정정: 폐기 수 73(m3) → 77(m5 테스트 단위 판정) / 계층 3단(m3) → 5계층(m5)

## 1. 맥락

- 현행 157 / 157 통과 (node v24.11.1, 21.1~25.9초) [확인: 실행 m4·m5], 기준값 "157 / 0" 일치
- 폴더 인자 `node --test tests/` = 실패 → glob `tests/*.test.js` 필수 [확인: 실행]
- InkGrid 교훈: "테스트 GREEN = 완료" 가 불만 원인 (`inkgrid-analysis.md` 4.7) → 화면 계층 필수

## 2. 선택지 비교

| 속성 | A. `node:test` | B. Jest | C. Vitest |
|---|---|---|---|
| 설치 | 0 | npm | npm |
| 157 재사용 | 그대로 | 문법 변환 | 일부 변환 |
| TS 실행 | node 24 형 제거 (`node --test a.test.ts` 통과) [확인: 실행] | 변환기 | 내장 |
| 화면 검사 | Canvas 기록 대역 (자체) | jsdom 설치 | jsdom·브라우저 모드 |

## 3. 결정

- A 채택, 계층·목록 = `test-strategy.md`
- 완료 조건 = 테스트 통과 + 360px 화면 확인 기록 + 검수팀 통과 (CLAUDE.md 1장 4)
- 실행 명령 = glob 고정

## 4. 결과

- 157 = 재사용 17 · TS 이식 49 · 재작성 14 · 폐기 77 (C1·V7 제외분 75 + 빌드로 불필요 2) [확인: m5 파일별 실행]
- 폐기 원본 = `docs/80_gameplay/prototypes/tests/` 보존, 새 실행 목록에서만 제외

## 5. 대가 · 위험 (검수 3회차 Q6: 구 "5. 위험")

| # | 구분 | 내용 | 대응 |
|:---:|:---:|---|---|
| 1 | 대가 | DOM 환경(jsdom 류) 없음 → 화면 계층 Canvas 기록 대역 자체 작성 | 2장 "화면 검사" 행, `test-strategy.md` |
| 2 | 대가 | Jest·Vitest 생태계(모의·커버리지 보고 도구) 미사용 | 설치 0 유지 (CLAUDE.md 4장), 필요 시 별도 ADR |
| 3 | 대가 | `.test.ts` 직접 실행 = node 24 형 제거 의존 (형 검사 아님) | ADR-001 5장 #1·#2 와 같은 후퇴 경로 |
| 4 | 위험 | 실제 포인터·래스터 미검사 (구 #1) | V-c 캡처 + 소유자 플레이 (MS1~MS3) |
| 5 | 위험 | 형 검사 없음 (구 #2) | tsc 승인 전 = L1 범위 확대 |
| 6 | 위험 | 폐기 77 = 검증 손실 오해 (구 #3) | 폐기 = 게임 제외분 명시 |

## 6. 출처 (검수 1회차 신설)

- `docs/80_gameplay/prototypes/tests/*.test.js` 157건 실행 결과 [확인: 실행 2026-12-08, node v24.11.1, `members/spike/out-node-test.txt`]
- node `node:test` 내장 스냅샷 `t.assert.snapshot` [확인: 실행, 원문 `lead-1/spike/out-snapshot-sketch.txt` (검수 2회차 보존), 보완본 `test-strategy-addendum.md` 2장]
- `module.stripTypeScriptTypes` `enum` 오류 [확인: 실행, `build-and-deploy.md` 1장]
- 원자료 `members/03_adr-drafts.md` 5장, `members/05_test-and-release.md` 2·3장 [확인: 열람]
- 모듈별 시험 ID 55건 (검수 2회차 ST7·CL1 +2) = `adopted/test-strategy-addendum.md` 6장
