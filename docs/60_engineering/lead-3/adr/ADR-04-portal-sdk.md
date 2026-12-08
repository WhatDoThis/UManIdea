# ADR-04 포털 SDK 추상화: 단일 `PortalPort` + 빌드별 어댑터 4종

> 상태: **채택 (팀장 3, 2026-12-08)**. SDK 원격 스크립트 사용·로컬 테스트 = 메인 → 사용자 승인 후 (`85_strategy/03_strategy-verdict.md` 7장 #4)
> 결론: Poki / CrazyGames / GameDistribution / 로컬 더미 어댑터를 빌드 시점에 1개 선택, 공통 감시기가 이벤트 불변식 강제 (`architecture.md` 4.3)
> 원자료: `members/architecture.md` 11.2 (M3 초안) / 레퍼런스 시사점 4 (Flazm "포털마다 다른 API 통합" 부담, `reference-implementations.md` 7.4)

| 항목 | 내용 |
|---|---|
| 상태 | 제안 (2026-12-08). SDK 스크립트 사용 = 메인 → 사용자 승인 후 (`03_strategy-verdict.md` 7장 #4) |
| 맥락 | 경로 = Poki → 거절 시 CG + GD (D2), 포털마다 SDK·호출 규칙 다름, Poki 이벤트 규칙 엄격 (W-P3) |
| 결정 | 단일 `PortalPort` + 어댑터 4종, **빌드 시점 선택** (포털별 산출물 1개), 공통 감시기가 4.3 불변식 강제 |
| 대안 1 | 단일 빌드 + 실행 시 호스트 감지: 쓰지 않는 SDK 코드 동봉·오감지 위험 → 기각 |
| 대안 2 | SDK 직접 호출 분산: 포털 교체 시 전 화면 수정, 불변식 강제 불가 → 기각 |
| 결과 (+) | 포털 교체 = 어댑터 1개 + 빌드 설정, 로컬 더미로 SDK 없이 전 흐름 시험 |
| 결과 (−) | 포털별 빌드 3개 관리, 포털 고유 기능(CG 로그인 등)은 공통 인터페이스 밖 |
| 되돌림 조건 | 포털 1곳만 남고 6개월 변경 없음 → 어댑터 1개로 축소 (인터페이스 유지) |
| 근거 | `architecture.md` 4장, 아래 매핑표 |

```text
interface PortalPort {
  id: "poki" | "crazygames" | "gamedistribution" | "local"
  init(): Promise<{ ok: boolean }>          // 5초 초과 → ok:false, 더미 동작
  loadingStart(): void
  loadingFinished(): void
  gameplayStart(): void
  gameplayStop(): void
  commercialBreak(onPause, onResume): Promise<{ shown: boolean }>
  rewardedBreak(onPause, onResume): Promise<{ rewarded: boolean }>   // 미사용
  openExternalLink(url): void
  storage: { get(key): string|null, set(key, value): void, remove(key): void }
}
```

| `PortalPort` | Poki | CrazyGames | GameDistribution | 로컬 더미 |
|---|---|---|---|---|
| `loadingFinished` | `gameLoadingFinished()` | `SDK.game.loadingStop()` | 없음 (no-op) | 기록 |
| `gameplayStart/Stop` | `gameplayStart/Stop()` | `SDK.game.gameplayStart/Stop()` | 없음 (no-op) [미확인] | 기록 + 불변식 단언 |
| `commercialBreak` | `commercialBreak()` | `SDK.ad.requestAd("midgame", {adStarted, adFinished, adError})` | `gdsdk.showAd()` + `SDK_GAME_PAUSE`/`SDK_GAME_START` | 0~2초 가짜 광고 |
| `storage` | localStorage | `SDK.data.getItem/setItem` | localStorage | localStorage |
| `openExternalLink` | `PokiSDK.openExternalLink()` | 외부 링크 금지 (교차 홍보 금지) → no-op | [미확인] → no-op | 새 창 |
| 출처 | https://developers.poki.com/guide/sdk-overview · requirements-quality [확인: 열람] | https://docs.crazygames.com/sdk/game/ · /sdk/video-ads/ · /sdk/data/ [확인: 열람] | https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation [확인: 검색 요약, 원문 미열람] | - |

- 초기화 함수명(`PokiSDK.init`·CG `SDK.init`)·Poki `commercialBreak` 콜백 인자 = [미확인] (해당 쪽 미열람)
- 광고 빈도 = 포털 제어 (CG 중간 광고 최대 3분당 1회, `30_legal/05_…` 2.3) → 앱은 기회만 신호

- 팀장 정정: GD 열 = [미확인] 취급 (원문 미열람, `reference-implementations.md` 팀장 정정 2)
