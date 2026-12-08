# ADR-L2-01 렌더링 스택: PixiJS v8 목표 + Canvas 2D 출시 경로, 로직 = 엔진 무관 순수 JS

> 결론: **PixiJS v8 (MIT) = 목표 실행기**, 엔진 파일 반입 미승인 시 **Canvas 2D 실행기로 출시**, 코어·view = 두 경우 동일
> 상태: 제안 (팀장 2 통합 확정, 부서장 채택 대기) / 날짜 2026-12-08 / 원자료 m2 5장 + m5 1장 5·9장 R4 (통합 수정)

## 1. 맥락

- 팀장 2 접근 = 검증된 오픈소스 2D 엔진(Phaser 또는 PixiJS, MIT) 렌더링 + 엔진 무관 순수 JS 로직
- 화면 = 5×5·6×6 격자 턴제, 연출 = 재번짐 220ms 간격·열쇠 방울 강조 → 물리·장면 관리 불필요 [확인: m2 열람 `01_core-rules-spec.md` 3.5]
- 로직 = 이미 순수 JS (`overpaint-engine.js`, 화면 요소 0) [확인: 열람 머리 주석]
- 1순위 배포 = 웹 포털 (D2), 초기 다운로드 내부 예산 ≤ 500KB gzip (`architecture.md` 12.2)
- **제약**: 엔진 파일 반입 = 다운로드 → CLAUDE.md 4장상 메인 경유 사용자 승인 필요 (m5 R4)

## 2. 선택지

| 선택지 | gzip 크기 | 폴백 | 연출 표현력 | 학습·구현 비용 | 위험 |
|---|---|---|---|---|---|
| A. Phaser 4 | 빈 290KB / 전체 356KB | Canvas 사용 중단 예고 [미확인: 검색 요약] | 높음 (트윈 내장) | 높음 | 4.0 출시 2026-04, Poki 플러그인 = 장면 단위 자동 start (첫 입력 규칙 충돌) |
| B. PixiJS v8 | 빈 130KB / 전체 282KB | WebGL→Canvas 자동 (v8.16, 실험) | 높음 (셰이더·필터) | 중간, 트윈 직접 구현 | Canvas 폴백 실험 단계, 반입 승인 필요 |
| C. 순수 Canvas 2D | 0 + 화면 코드 | 해당 없음 | 중간 | 낮음 | 팀장 2 차별점 약화 |
| D. DOM/SVG (현 시제품) | 0 + 화면 코드 | 해당 없음 | 낮음~중간 | 가장 낮음 | 연출 확장 한계 [추정] |
| **E. B 목표 + C 출시 경로 (통합안)** | 승인 시 ≈ 181KB / 미승인 ≈ 52KB (`architecture.md` 12.3) | 실행기 교체 | B 또는 C | B + C 실행기 2벌 (각 100~250줄 [추정]) | 실행기 2벌 유지 |

- 크기 출처: Poki 엔진 안내 https://developers.poki.com/guide/web-game-engines [확인], bundlephobia phaser 4.2.1 gzip 356,203 B·pixi.js 8.23.0 gzip 282,430 B [확인: m2 #1·#4]
- 라이선스: phaser 4.2.1 MIT, pixi.js 8.23.0 MIT [확인: npm 레지스트리, m2 #3·#5]

## 3. 결정

- **E 채택**: 코어·view(순수 `render(vm, viewport) → commands[]`) 1벌 + 실행기 2벌
  1) Canvas 2D 실행기 = 시험·기본 출시용, 승인 여부와 무관하게 구현
  2) PixiJS v8 실행기 = 반입 승인(요청 2027-01-15) 시 추가, 동결(2027-02-23) 전 기본 전환
  3) Phaser = 비채택 (크기 +160KB, 플러그인 자동 start 충돌)

## 4. 결과

- 좋음: 승인 지연이 일정·출시를 막지 않음 (Canvas 2D 경로)
- 좋음: 실행기 교체 = 셸 설정 1줄 (`createRenderer: pixi∣canvas2d`), 코어 테스트 영향 0 (`architecture.md` 3.2)
- 좋음: view 순수성 실증 — 365판 360×640 멱등 실패 0·히트 실패 0·DOM/엔진 참조 0 (`spike/lead_render-contract.txt`)
- 나쁨: PixiJS 트윈 없음 → 재번짐 단계 = Ticker 기반 `play(frames)` 직접 구현
- 나쁨: PixiJS 채택 시 +130KB gzip, 예산 JS ≤ 200KB 안 (130 + 7.4 + 30 [추정])

## 5. 되돌림 조건

1) G2 빌드 gzip 에서 PixiJS 몫 > 150KB → C 단독
2) 저사양 Android 실측 첫 상호작용 > 3초 → C 단독
3) 5부서 연출 설계가 셰이더·필터 불필요 판정 → C 또는 D
4) Canvas 폴백 실험 기능 오류 (목표 기기 1대 이상) → C 단독
5) 반입 미승인 2027-02-08 (K4(a) 판정일) 경과 → C 단독 확정, PixiJS = G3 재검토
