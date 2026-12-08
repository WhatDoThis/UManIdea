# ADR-004 포털 SDK 추상화: `PortalAdapter` + 자기 출처 판별, G2 동결본 범위 = 메인 결정

> 결정: **`PortalAdapter` 1개 + 어댑터(Poki·CG·GD·mock), 실행 시 판별 = 자기 출처 우선** / 동결본 범위 = 안 A·B 중 메인 결정 (MD5, 구 M5), **부서장 권고 = 안 B (Poki + mock 동결본, 거절 시 재동결·재신청)**
> 상태: 제안 · 2026-12-08 (검수 1회차 개정) / 메인 결정 기록: - / 원자료: `members/03_adr-drafts.md` 4장, `members/02_architecture.md` 4.3, 팀장 2 `ADR-L2-05`
> 검수 3회차 정정 (2026-12-08): Q4 ① 3장 h 127/135 → 131/139 ② 수수료 [확인] → [미확인: U-22] + 540,000~1,080,000원 병기 ③ 8.2 #7 CSP `script-src`·Inspector 위반 0 검사 ④ 8.2 #1 전 포털 제출 불가·mock 빌드 ⑤ E2 위치 1곳 ⑥ 2장 CG·GD 칸별 출처 ID·열람일 / Q10 처리방침 = 문구 표시 확정 / Q6 8장 = 결과·대가·위험 / Q14 메인 결정 기호 M → MD (시험 ID M1~M18·출처 ID M1 유지)
> 구분: **통합 본문 (기준안 = 2안 재판정)** / 보완본 `docs/60_engineering/adopted/` 함께 적용, 충돌 시 보완본 우선 ※ 예외: 형·시그니처 = `architecture.md` 2.5 우선 (`docs/60_engineering/_adoption.md` 2장)
> 검수 2회차 정정 (Q4): 2장 GD = 플레이 신호 없음·광고 신호 = `onPause`, `openExternalLink` 원문 인용, Inspector 계정 요건 [미확인] + 담당·기한, 8장 #9~#12 (5순위 범위·Poki 사전 광고 ↔ E4·판별 실패 수정 h·GD 업로드 필수)
> 검수 1회차 개정 (Q4): ① C-12 G3 이월 ↔ "단일 동결본 3포털" 모순 → 안 A·B 상신 ② mock `delayMs`·`skipped` ③ 이벤트 규칙 4개·광고 중 가드·`openExternalLink` ④ 자기 출처 판별·검증 일정 ⑤ 미승인 = Poki 제출 불가 ⑥ 법률 ①·CSP 위험

## 목차

1. 맥락
2. 3사 API 대응
3. 동결본 범위 선택지 (메인 결정 MD5)
4. 인터페이스
5. 이벤트 규칙·광고 중 가드
6. 포털 판별
7. mock 어댑터
8. 결과 · 대가 · 위험 (검수 3회차: 구 "위험")
9. 출처

## 1. 맥락

- 포털 순서 = Poki → 거절 시 CG + GD (D2), Poki 제출 2027-03-30
- 제출본 = 동결본, 등급분류 신청 = 동결 2027-02-23 (D12-8)
- 원격 SDK 스크립트 = 사용자 승인 필요 (전략 7장 #4) → 승인 전 = 인터페이스·mock 만, 로드 0
- 검수 지적 (치명 ①): 채택 당시 결정 "어댑터 4종 단일 동결본" ↔ WBS C-12 CG·GD 어댑터 G3 이월 (`work-breakdown.md` 66·80행) = 동결본에 CG·GD 코드 없음 → 결정 성립 불가 [확인: 열람]

## 2. 3사 API 대응

| 공통 동작 | Poki | CrazyGames (HTML5 v3) | GameDistribution |
|---|---|---|---|
| 스크립트 출처 | `https://game-cdn.poki.com/scripts/v2/poki-sdk.js` [확인: P1] | `https://sdk.crazygames.com/crazygames-sdk-v3.js` [확인: C1, 2026-12-08] | `https://html5.api.gamedistribution.com/main.min.js` [확인: G1, 2026-12-08] |
| 초기화 | `PokiSDK.init()` 실패해도 시작 [확인: P1] | `await CrazyGames.SDK.init()` [확인: C1, 2026-12-08] | `GD_OPTIONS = {gameId, onEvent}` → `SDK_READY` [확인: G1, 2026-12-08] |
| 게임 식별자 | 코드에 없음 [확인: P1] | 코드에 없음, 환경 = 실행 도메인으로 결정 [확인: C1, 2026-12-08] | **`gameId` 필수, 개발자 계정 관리 화면에서 발급** [확인: G1, 2026-12-08] |
| 로딩 시작 / 완료 | - / `gameLoadingFinished()` | `game.loadingStart()` / `loadingStop()` [확인: C2 game, 2026-12-08] | - / - [확인: G1 재열람 2026-12-08, 로딩 신호 API 원문 없음] |
| 플레이 시작 / 정지 | `gameplayStart()` / `gameplayStop()` | `game.gameplayStart()` / `gameplayStop()` [확인: C2 game, 2026-12-08] | **플레이 신호 없음** (빈 동작) [확인: G1 재열람 2026-12-08] |
| 광고 시작 / 끝 신호 (`onPause`) | `commercialBreak` 시작 / resolve | `adStarted` / `adFinished`·`adError` [확인: C2 video-ads, 2026-12-08] | `SDK_GAME_PAUSE` ("every time a video advertisement is ready to play") / `SDK_GAME_START` ("…is done playing") [확인: G1 재열람 2026-12-08] |
| 전면 광고 | `commercialBreak()` Promise | `ad.requestAd('midgame', {adStarted, adFinished, adError})` [확인: C2 video-ads, 2026-12-08] | `gdsdk.showAd()` 입력 핸들러 안 [확인: G1, 2026-12-08] |
| 보상 광고 | `rewardedBreak()` → `success` | `requestAd('rewarded')`, 보상 = `adFinished` [확인: C2 video-ads, 2026-12-08] | `preloadAd('rewarded')` → `showAd('rewarded')`, `SDK_REWARDED_WATCH_COMPLETE` [확인: G2, 열람일 미기재 → 열람일 [미확인]] |
| 축하 | - | `game.happytime()` [확인: C2 game, 2026-12-08] | - [미확인: 출처 ID 없음] |
| 저장 | 전용 API 없음 [미확인] → localStorage | `data.getItem/setItem` 1,048,576 B [확인: C2 data, 2026-12-08] | localStorage [미확인: 출처 ID 없음, `build-and-deploy.md` 6.1 GD 저장 = [미확인]] |
| 외부 링크 | `PokiSDK.openExternalLink('URL')`, 원문 "are required to fire the following SDK rather than directly leading to the URL" [확인: P2 부서장 재열람 2026-12-08] | [미확인: 출처 ID 없음] | [미확인: 출처 ID 없음] |
| 시험·업로드 | **Poki Inspector `https://inspector.poki.dev/` 업로드 후 시험 → 심사 요청** [확인: P1] / 계정 요건 = [미확인] (P3 원문 "If you are accessing the Poki Inspector directly, open your game's folder to upload it" = 직접 접근 경로 기재, 계정 언급 0 / 대시보드 Versions 탭 경로 = P4D 계정 전제 [추정]) → 확인 담당 6부서 (D-06 승인 요청서 작성 시), 기한 2027-01-04 | localhost·127.0.0.1 = `local` 환경, 그 밖 미허용 도메인 = `disabled` (init 7초 대기) [확인: C1, 2026-12-08] | **GD 서버 업로드 필수**: "you will need to upload your game first" → 업로드 화면 iframe 에서 활성화 [확인: G1 재열람 2026-12-08] / 자체·외부 호스팅 기술 = 원문 없음 |

- 검수 3회차 (Q4-6): CG·GD 열 칸별 출처 ID = 9장 C1·C2·G1·G2 재사용, 새 웹 열람 0 / C2 = 9장 "열람 2026-12-08 (취합 당시)", G2 = 열람일 기록 없음 → [미확인] / 출처 ID 없는 칸 = [미확인]

- Poki 권장 순서: `gameLoadingFinished` → `gameplayStart` / 판 끝 `gameplayStop` → `commercialBreak` → `gameplayStart` [확인: 열람]
- Poki 광고 권장 원문: "Throughout the rest of your game, we recommend calling `commercialBreak()` before every `gameplayStart()`" (첫 플레이 이후 범위), "not every commercialBreak call shows an ad" 취지 [확인: P1 재열람 2026-12-08] → E4·재도전 광고 0 과의 관계 = 8장 #10
- Poki 광고 중 소리·키 입력 비활성 [확인: P1 "audio and keyboard input are disabled during commercial breaks"]
- GD 보상 광고 = 콘솔 활성화 + 가짜 광고 시청 승인 (최대 2주) [확인: 열람]

## 3. 동결본 범위 선택지 (메인 결정 MD5, 기한 2027-01-04 = D-06 승인 요청일)

| 항목 | 안 A: C-12 를 G2 동결 전으로 | **안 B: Poki 단일 동결본 + 거절 시 재동결·재신청 (권고)** |
|---|---|---|
| 동결본 어댑터 | poki·cg·gd·mock | poki·mock |
| D12-8 동결본 = 신청본 = 제출본 | 3포털 성립 | Poki 성립 / CG·GD = 재동결본 (G3) |
| G2 코드 에이전트 h | 131 + C-12 8 = **139** [추정] (구 135) | **131** [추정] (구 127) (C-12 8 + C-19 재동결 2 = G3) |
| 임계 경로 영향 | 0 (C-12 = 트랙 C 병렬, 여유 내) | 0 |
| G2 외부 행위 | GD `gameId` 발급 = GD 계정 필요 [확인: G1], CG 개발자 포털 게임 생성 [확인: C1] → 계정 2건 승인 + 소유자 ≈ 1.0 h [추정] | 0 (`G2 계정 생성 0` 유지) |
| 원격 SDK 승인(#4) 범위 | 출처 3개 | 출처 1개 (Poki) |
| B5·CSP 허용 출처 | 3 | 1 |
| Poki 거절 시 | 동결본 그대로 CG·GD 제출, 재신청 0 | C-12 8 h + C-19 2 h + GCRB 재신청 또는 내용수정 신고 [미확인: 비용·기간 → 3팀·U-22 질의] |
| 현금 위험 | 0 추가 | 재신청 수수료 = [미확인: U-22] 목표 = 기타 구분 33,000~49,500원 (VAT 포함, D13-2) / 상한 90,000원 / PC·온라인 구분 시 540,000~1,080,000원 (상한 초과 → G2 지출 금지, D12-6) [확인: 열람 `docs/00_foundation/baseline-values.md` 3장·6장, 부서장 검수 3회차 출처 교정 = D10 단일 원본 인용] (구 "≤ 90,000원 [확인: `build-and-deploy.md` 4장]") → 80.15 USD 상한 초과 가능 [미확인] |
| 시험 가능성 | GD 어댑터 = gameId 없이 실연동 0 | Poki = Inspector 실연동 가능 |

- h 근거 (검수 3회차 Q4-1): 안 B 131 h = `adopted/work-breakdown-addendum.md` 25행·`lead-1/work-breakdown.md` 104행, 안 A 139 h = 보완본 26행·본문 108행 [확인: 열람 2026-12-08] / 구 127·135 = 검수 1회차 값 (C-20 자산 반영 +4 미반영)
- 수수료 참고: 기준값 6장 PC·온라인 = 396,000~594,000원 (VAT 포함) ↔ 3장 540,000~1,080,000원 = 기준값 내부 2값 (VAT·범위 기준 차이 [미확인]) → 메인 확인 요청 (`docs/60_engineering/_main-requests.md` MR-11), 어느 값이든 상한 90,000원 초과 = 결론 불변

- 권고 사유: ① 안 A = G2 "계정 생성 0" 결정과 충돌 + GD gameId 동결 전 확보 불가 시 GD 어댑터 시험 0 ② 안 B 위험 = 거절 분기(G3)에 한정, 기준값 D2 "Poki 우선" 경로 비용 0 ③ 재판정 기준안(팀장 2) 원결정과 같음 (`ADR-L2-05`)
- 안 B 채택 시 정정: `_adoption.md` 2.1 #3 (사유 #4 철회 완료), `build-and-deploy.md` 4장 동결본 범위, WBS C-12·C-19
- 안 A 채택 시 정정: WBS C-12 → G2 (트랙 C, 선행 C-10·O-01·계정 승인), B5 허용 출처 3개 활성, 소유자 h +1.0 → 최대 39.60 h (버퍼 0.40)

## 4. 인터페이스

```ts
// src/ports/portal/types.ts — 지울 수 있는 형 문법만
export type PortalId = 'poki' | 'cg' | 'gd' | 'mock';
export type AdResult = 'shown' | 'skipped' | 'error';          // 시간 초과 = 'error'
export interface PortalAdapter {
  readonly id: PortalId;
  init(): Promise<void>;                        // 실패해도 resolve (Poki 규칙), 3초 초과 = 셸이 진행
  loadingStart(): void;                         // Poki·GD 빈 동작
  loadingFinished(): void;                      // 1회만 (M1)
  gameplayStart(): void;                        // 5장 규칙 E1·E2·E4
  gameplayStop(): void;                         // 5장 규칙 E2·E4
  interstitial(): Promise<AdResult>;            // 5장 가드 G1~G3
  rewarded(): Promise<boolean>;                 // 성공 응답일 때만 true, 호출 지점 0 (보상 광고 미결)
  onPause(cb: (paused: boolean) => void): void; // 광고 시작 true / 끝 false, GD = SDK_GAME_PAUSE/START 이벤트 → 이 콜백
  happy(): void;
  lang(): 'ko' | 'en' | null;                   // 포털 언어, 없으면 null
  openExternalLink(url: string): boolean;       // Poki = PokiSDK.openExternalLink, 나머지·mock = false (링크 대신 문구 표시, 구 "링크 숨김")
  readonly storage: KeyValueStore;              // CG = SDK.data, 나머지 = localStorage 래퍼 (예외 → 메모리)
}
export interface KeyValueStore { getItem(k: string): string | null; setItem(k: string, v: string): void; removeItem(k: string): void; }  // 원본 = architecture.md 2.5, SavePort 생성자 주입
export function detectPortal(env: PortalEnv, included: PortalId[]): PortalId;   // 6장
export interface PortalEnv { search: string; protocol: string; hostname: string; ancestorOrigins: string[]; referrer: string; }
```

- 처리방침 링크 (법률 조건 ②): `openExternalLink` 가 false → 설정 화면 링크 숨김 대신 문구 표시 (3팀 확인 [미확인])
- 검수 3회차 (Q10-2): 표시 방식 = **"숨김 대신 문구 표시" 1안 확정** (부서장 결정 2026-12-08) / `architecture.md` 8.2 611행 "링크 숨김" = 정정 대상 (본문 담당 팀원) / 법률 조건 ② 정합 = 3팀 확인 대기 (`build-and-deploy.md` 8장 U10) / URL 문자열 위치 = B5 예외 1건 (`build-and-deploy.md` 3.1)

## 5. 이벤트 규칙·광고 중 가드

| # | 규칙 | 구현 위치 | 시험 |
|:---:|---|---|---|
| E1 | `gameplayStart` = 판표시 상태에서 첫 판 조작 입력(칸 놓기·힌트) 시만, 로드 시 금지 | 상태 기계 (보완본 4.1 #1~#4) | M2·M13 |
| E2 | 같은 신호 연속 2회 무시 (`sdkPlaying` 플래그: start = 거짓일 때만, stop = 참일 때만) | **어댑터 공통 래퍼 1곳 = `src/ports/portal/guard.ts` [제안]** (검수 3회차 확정, 셸 중복 구현 0) | M3 |
| E3 | 판 끝·메뉴·숨김 → `gameplayStop`, 광고 전 stop 선행 | 상태 기계 | M4 |
| E4 | 첫 판 클리어 전 광고 0, 판 진행 중 광고 0 | 상태 기계 광고지점 | M5·M14 |

- 시험 열 M1~M18 = 시험 ID (메인 결정 MD1~MD7 과 다름)
- E2 위치 근거 (검수 3회차 Q4-5): G1 `adActive` 가드와 같은 파일 → 플래그 2개 한 곳, 4어댑터 공용, mock 7장 `playing` 플래그와 같은 위치 / 보완본 `adopted/architecture-addendum.md` 4.1 #5 "셸에서도 강제" = 이 결정과 충돌 → 보완본 담당 정정 요청 (이 문서 범위 밖)

| # | 광고 중 가드 (`adActive` = interstitial 호출 ~ resolve) | 근거 |
|:---:|---|---|
| G1 | `adActive` 중 `gameplayStart`·`gameplayStop`·`happy` 호출 = 무시 (SDK 이벤트 0) | Poki·CG [확인: P1·C1] |
| G2 | `adActive` 중 입력 `setEnabled(false)`, 오디오 음소거 → resolve 후 복구 | Poki P1 [확인] |
| G3 | `adActive` 중 재호출 = 즉시 `'skipped'` (중복 광고 0), 시간 초과 8초 [잠정: 5부서] → `'error'` | 4.2 전이 10 |

## 6. 포털 판별

| 순서 | 수단 | 결과 | 확인 |
|:---:|---|---|---|
| 1 | URL `?portal=<id>` (포함된 id 만 허용) | 그 어댑터 | 시험·강제용 |
| 2 | **자기 출처**: `protocol = file:` 또는 `hostname ∈ {'', localhost, 127.0.0.1, [::1]}` | `mock` | 로컬·E0 1차 대면 [확인: 판단 규칙] |
| 3 | 부모 출처: `location.ancestorOrigins[0]` 호스트 → `poki.com`·`crazygames.com`·`gamedistribution.com` 접미 | 해당 어댑터 (포함 시) | ancestorOrigins = MDN "Baseline 2026 (2026-02~)" → 구형 브라우저 미지원 [확인: M1] |
| 4 | `document.referrer` 호스트 (같은 접미 규칙) | 해당 어댑터 | 포털 referrer 정책 [미확인] |
| 5 | 비로컬 + 미식별 | 안 B = `poki` (동결본 유일 포털, init 실패해도 진행) / 안 A = `mock` + 판별 실패 기록 | - |

- 안 B 효과: 판별 실패 영향 = 0 (비로컬이면 poki) → 판별 불확실성이 Poki 출시 경로를 막지 않음
- 검증 시점·담당: **2027-02-15 [제안]** (동결 02-23 전 6작업일), 8팀 C-10 이 판별 기록 화면(시험 빌드 한정) 작성 → 소유자 O-08 이 Poki Inspector 에서 `hostname`·`ancestorOrigins`·`referrer` 3값 기록
- Inspector 검사 항목 (검수 3회차 Q4-3 추가): 콘솔 CSP 위반 = `script-src` 0건·`connect-src` 0건 (위반 1건 이상 = 8.2 #7·#11 경로)
- 승인 조건: Inspector 업로드 + 원격 SDK 로드 = 승인 #4 범위 (D-06 요청서에 명기)

## 7. mock 어댑터 (node 테스트·로컬 브라우저)

```ts
export function createMockPortal(opts: { adResult?: AdResult; rewardOk?: boolean; delayMs?: number;
  wait?: (ms: number) => Promise<void> } = {}) {
  const log: string[] = []; const mem = new Map<string, string>();
  const wait = opts.wait ?? ((ms: number) => new Promise<void>((r) => setTimeout(r, ms)));  // 테스트 = 가짜 시계 주입
  let pauseCb: (p: boolean) => void = () => {};
  let playing = false; let adActive = false;
  const ad = async (kind: string, ok: boolean): Promise<boolean> => {
    adActive = true; log.push(kind + ':start'); pauseCb(true);
    await wait(opts.delayMs ?? 1000);
    log.push(kind + (ok ? ':done' : ':end')); pauseCb(false); adActive = false; return ok; };
  return { id: 'mock' as const, log,
    async init() { log.push('init'); },
    loadingStart() { log.push('loadingStart'); }, loadingFinished() { log.push('loadingFinished'); },
    gameplayStart() { if (!adActive && !playing) { playing = true; log.push('gameplayStart'); } },
    gameplayStop() { if (!adActive && playing) { playing = false; log.push('gameplayStop'); } },
    async interstitial(): Promise<AdResult> {
      if (adActive) return 'skipped';
      const r = opts.adResult ?? 'shown';
      if (r === 'skipped') { log.push('interstitial:skipped'); return 'skipped'; }
      await ad('interstitial', r === 'shown'); return r; },
    rewarded() { return ad('rewarded', opts.rewardOk !== false); },
    onPause(cb: (p: boolean) => void) { pauseCb = cb; },
    happy() { if (!adActive) log.push('happy'); }, lang() { return null; },
    openExternalLink(_url: string) { log.push('externalLink'); return false; },
    storage: { getItem: (k: string) => mem.get(k) ?? null, setItem: (k: string, v: string) => { mem.set(k, String(v)); },
      removeItem: (k: string) => { mem.delete(k); } } };
}
```

- 기대 로그 (판 클리어, `adResult` 기본): `…, gameplayStop, interstitial:start, interstitial:done, gameplayStart`
- `delayMs` 기본 1,000 ms = `architecture.md` 4.3 mock 열 "`delayMs` 후 `adResult`" 와 같은 값
- 전이 10 시험: `adResult` = `'shown'`·`'skipped'`·`'error'` 3종 × `delayMs` = 0·1,000·9,000 (9,000 > 시간 초과 8초 → 셸 시간 초과 경로)
- 실행 0회 [미확인: 구현 착수 = D6 후], 검사 목록 = M1~M18 (`test-strategy.md` 6장 M1~M12 + 보완본 4장 M13~M15 + 6.3 M16~M18), 대상 = MD5 (구 M5) 결정 포함 어댑터 + mock

## 8. 결과 · 대가 · 위험 (검수 3회차 Q6: 구 "8. 위험", README 템플릿 정렬)

### 8.1 결과 · 대가

| 구분 | 내용 | 근거 |
|:---:|---|---|
| 결과 | 포털 차이 = 어댑터 1파일 + 공통 래퍼 1파일 격리, L1·L2 SDK 직접 호출 0 | 4·5장 |
| 결과 | 동결본 1개 + 실행 시 판별 (안 B = poki·mock) | 3·6장 |
| 대가 | 원격 SDK 3출처 = 승인 #4 의존, 미승인 시 출시 경로 0 | 8.2 #1 |
| 대가 | 안 B 거절 분기 = C-12 8 h + C-19 2 h + 재신청 수수료 [미확인: U-22] | 3장 |
| 대가 | GD·CG 어댑터 = G2 실연동 시험 0 (계정 0) | 3장·8.2 #12 |

### 8.2 위험

| # | 위험 | 대응 |
|:---:|---|---|
| 1 | 원격 스크립트 승인(#4) 미취득 | **승인 #4 미취득 → 전 포털 제출 불가 (Poki·CG·GD 모두 원격 SDK 필요), 가능 산출물 = mock 빌드** (검수 3회차 Q4-4, 구 "Poki 제출 불가 (Poki SDK 미연동 제출 = 요건 W2 미충족)") → 메인 결정 기한 2027-01-04 (D-06), 미승인 확정 시 기준값 D2 거절 분기 재검토 요청 |
| 2 | 3사 API 변경 | 어댑터 1파일 격리, 제출 전 문서 재열람 |
| 3 | GD 로딩·플레이 신호 없음 (광고 신호만) | 빈 동작 명시, 광고 신호 = `onPause` (2장) |
| 4 | 부모 출처 판별 실패 | 6장 순서 2 자기 출처 + 순서 5 (안 B = 영향 0) |
| 5 | SDK 개인정보 처리 | 3팀 검토 G2 착수 전 |
| 6 | **법률 조건 ① (첫 판 완료 전 광고·분석 SDK 미초기화) ↔ Poki 로드 시 `init()`** | 3팀 판정 2027-01-04: ① 포털 SDK = 포털 동의 기준 적용 (결정 6 후단) → 현 설계 유지 / ② 문자 그대로 → `init()` 를 첫 판 클리어 후로 지연 = Poki 권장 "시작 시 init" 위반 → Poki 확인 필요 [미확인] |
| 7 | **CSP 정적 `<meta>` 에 포털 출처 처리** | 동결본 = 포함 어댑터 출처만 `script-src`·`connect-src` 에 고정 (안 B = Poki 1개), 판별 뒤 주입 스크립트도 같은 출처 → 정적 meta 1개로 충분 [제안] / SDK 가 추가 광고 도메인 호출 시 `connect-src` 차단 → 광고 실패 위험 / **(검수 3회차 추가) 포털 SDK 가 원격 스크립트를 추가 로드하고 그 출처가 CSP `script-src` 허용 목록 밖이면 차단 → 광고·`init` 실패, 허용 출처를 늘리면 B5 예외 범위 확대 (`build-and-deploy.md` 3.1 재개정 필요)** [미확인: SDK 추가 스크립트 출처] → Inspector 검증(6장)에서 콘솔 CSP 위반 `script-src` 0·`connect-src` 0 확인, 위반 시 포털 CSP 소관으로 meta 제거 = 3팀·메인 [미확인] |
| 8 | 안 B 거절 분기 재신청 비용 | U-22 GCRB 질의에 "어댑터 추가 = 내용수정 신고 여부" 질문 추가 (소유자 1.0 h 안) |
| 9 | **6장 5순위 (비로컬 미식별 = poki) 적용 범위** | 적용 = 포털 동결본(안 B) 한정 / 시험 빌드 = `?portal=` 필수 (5순위 비활성) / 무단 재호스팅·G3 자체 호스팅 = poki SDK 로드 → init·광고 동작 [미확인] → G3 자체 호스팅 시 5순위 = mock 으로 바꿔 재동결 (C-19 범위) |
| 10 | **Poki "매 `gameplayStart` 전 `commercialBreak` 권장" ↔ E4·5부서 F16 (재도전·메뉴 경로 광고 0)** | 기본 = E4·F16 유지 (첫 판 전 0·재도전 0), 결과시트 → 다음 판 경로만 호출 / 2027-02-15 Inspector QA 경고 시 → 재도전(전이 20)·메뉴 → 판표시(전이 18) 경로에 `commercialBreak` 추가 (표시 여부 = Poki 결정) = 5부서·1팀 재결정, C-13 수정 1 h [추정] |
| 11 | **판별·CSP 검증 실패 (2027-02-15)** | 수정 = 8팀 C-10 2 h [추정, 조건부 에이전트 h] → 재검증 = 소유자 O-08 재업로드 0.5 h (O-08 1.5 h 안 예비분), **2027-02-17** → 재실패 = 안 B 5순위 경로로 출시 (판별 실패 영향 0, 6장) + 메인 보고 |
| 12 | GD 업로드 필수 (G1) ↔ G2 계정 0 | 안 A 도 G2 실연동 0 → GD 미확인 항목 (`build-and-deploy.md` U4) 해소 시점 = 계정 승인 후 G3 (안 B) / MD5 (구 M5) 안 A 확정 시 2027-01-31 |

## 9. 출처 (자료로만 사용)

| ID | URL | 확인 |
|:---:|---|---|
| P1 | https://developers.poki.com/guide/sdk-html5 | [확인: 열람 2026-12-08, 스크립트·init·광고 중 입력·Inspector] |
| P2 | https://developers.poki.com/guide/requirements-quality | [확인: 부서장 재열람 2026-12-08, `openExternalLink` 원문] |
| P3 | https://developers.poki.com/guide/inspector | [확인: 부서장 열람 2026-12-08, 직접 접근 업로드 문구, 계정 언급 없음] |
| C1 | https://docs.crazygames.com/sdk/intro/ | [확인: 열람 2026-12-08, 스크립트·환경 값·도메인] |
| C2 | https://docs.crazygames.com/sdk/game/ · https://docs.crazygames.com/sdk/video-ads/ · https://docs.crazygames.com/sdk/data/ | [확인: 열람 2026-12-08 (취합 당시)] |
| G1 | https://github.com/GameDistribution/GD-HTML5/wiki/SDK-Implementation | [확인: 열람 2026-12-08, gameId·업로드 활성화 / 재열람 2026-12-08: `SDK_GAME_PAUSE/START` = 광고 신호, `GD_SDK_REFERRER_URL`·자체 호스팅 문구 없음] |
| G2 | https://github.com/GameDistribution/GD-HTML5/wiki/Rewarded-Ads | [확인: 열람 (취합 당시)] |
| M1 | https://developer.mozilla.org/en-US/docs/Web/API/Location/ancestorOrigins | [확인: 열람 2026-12-08, Baseline 2026 표기] |
