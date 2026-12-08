# ADR-006 오디오: Web Audio 합성, 음원 파일 0

> 결정: **A. `AudioContext` 1개 → 마스터 `GainNode` → 효과 함수, 파일 0**
> 상태: 제안 · 2026-12-08 / 메인 결정 기록: - / 원자료: `members/03_adr-drafts.md` 6장 (전량 채택)
> 구분: **통합 본문 (기준안 = 2안 재판정)** / 보완본 `docs/60_engineering/adopted/` 함께 적용, 충돌 시 보완본 우선 ※ 예외: 형·시그니처 = `architecture.md` 2.5 우선 (`docs/60_engineering/_adoption.md` 2장)
> 검수 3회차 정정 (2026-12-08): Q6 = 상태 줄 메인 결정 기록 칸 / 절 구성 = 3장 결정·결과 + 4장 대가·위험 (템플릿 충족, 변경 없음) / 4장 #4 M7 = 시험 ID (메인 결정 MD 아님)
> 검수 2회차 (Q6 후속): 4장 대가·위험 절 분리, 출처 열람일 명기
> 선택 사유: 포털 3사 "광고 중 음소거" 공통 요구 + 프로토타입 구현 근거 존재 / i18n ADR = 출시 언어 미결로 후속

## 1. 맥락

- 프로토타입 = `OscillatorNode` 삼각파 상승음, 음원 파일 0 (`overpaint-order.html` 1045~1064행, `.mp3`·`.ogg`·`.wav` 0건) [확인: 열람]
- 음량 열쇠 0.2 / 나머지 0.1, 움직임 줄이기에도 소리 유지 (CM5·CM10)
- 자동 재생 정책 = 사용자 입력 뒤 `resume()`

## 2. 선택지 비교

| 속성 | A. 합성 | B. CC0 음원 + Web Audio | C. Howler 류 라이브러리 |
|---|---|---|---|
| 번들 | 코드 수십 줄 [미확인] | 파일 수 × 크기 [미확인] | 라이브러리 + 파일 |
| 의존성 | 0 | 0 | 1 + 설치 |
| 표현력 | 단음·화음·포락선 | 녹음 질감 | 녹음 질감 |
| 라이선스 | 0 | CC0 기록 | 2중 |
| 로딩 | 0 | 요청 추가 (Poki 번들 포함 필요) | 같음 |

## 3. 결정 · 결과

- A 채택
- 음소거 경로 3개 → 마스터 게인 0: 사용자 설정 / `visibilitychange` / `PortalAdapter.onPause`
- 음원 도입 = 4부서 요청 시 B 별도 ADR

## 4. 대가 · 위험

| # | 구분 | 내용 | 대응 |
|:---:|---|---|---|
| 1 | 대가 | 녹음 질감 포기 (합성음 = 단음·화음·포락선만) | 4부서 소리 사양 대조 [미확인], 불충분 시 B 별도 ADR |
| 2 | 대가 | 효과음 추가마다 코드 작성 (파일 교체 불가) | AU1~AU4 시험 범위 안 |
| 3 | 위험 | iOS 무음 스위치·자동 재생 차단 | 첫 입력 `resume()`, 실패 = 무음 진행 |
| 4 | 위험 | 광고 중 소리 누출 → 반려 | mock `onPause(true)` → 게인 0 단언 (M7) |

## 5. 출처

- https://developers.poki.com/guide/sdk-html5 · https://docs.crazygames.com/sdk/video-ads/ · https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation [확인: 열람 2026-12-08]
