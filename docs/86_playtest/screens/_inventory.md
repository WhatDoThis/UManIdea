# 스크린샷 목록·해시·크기 (레퍼런스)

> 결론: 110장 = 페르소나 103 (유효 96 + 폐기 보존 7 `p1_overpaint_*`) + 팀장 재현 7 (`lead_r4_*` 6 · `lead_r5_*` 1, 5장). 바이트 동일 9묶음 25장 = 판별 독립 증거 아님 (4장). 553×828 29장 = 360 레이아웃 + 우측 단색 여백 [확인]
> 산출: 팀장 스크립트 (SHA-256 앞 12자, JPEG 헤더 크기, 파일 수정 시각), 2026-12-07
> 수정 시각 = 저장 시각 → 캡처 시각의 상한값 (팀원이 여러 장을 한 번에 저장한 경우 같은 값)

## 목차

1. 크기 분포
2. 바이트 동일 묶음
3. 전체 목록
4. 동일 해시 25장 판별 증거 대응표
5. 팀장 결함 재현 캡처 (검수 3회차)

## 1. 크기 분포

| 크기(px) | 장 수 | 의미 |
|---|---:|---|
| 393×828 | 53 | 360×760 에뮬레이션 전체 화면 캡처 [확인: 팀장 재현 동일 크기] |
| 553×828 | 29 | 캡처 틀 = 창 원래 크기(442×662 CSS × 배율 1.25). 좌측 393px = 360 레이아웃, 우측 160px 단색 [확인: `01_protocol.md` 4.3절] |
| 236×497 | 17 | 393×828 의 0.6배 축소 저장 [미확인: 추정, 도구 scale 옵션] |
| 387×579 | 2 | 553×828 의 0.7배 축소 저장 [미확인: 추정] |
| 720×1520 | 1 | 360×760 × 배율 2 캡처 [미확인: 추정] |
| 277×414 | 1 | 553×828 의 0.5배 축소 저장 [미확인: 추정] |

## 2. 바이트 동일 묶음

| 묶음 | 장 수 | 파일 | 해석 |
|---|---:|---|---|
| H1 | 4 | `p1_sample1_4_first-screen.jpg` · `p2_peel_4_start.jpg` · `p3_sample1_4_start.jpg` · `p4_sample1_4_start.jpg` | 같은 판 시작 화면 결정적 렌더링 (서로 다른 탭·출처에서 동일 바이트) |
| H2 | 4 | `p1_sample2_1_clear.jpg` · `p2_chain_1_clear.jpg` · `p3_sample2_1_clear.jpg` · `p4_sample2_1_clear.jpg` | 같은 판 클리어 화면 결정적 렌더링 (서로 다른 탭·출처에서 동일 바이트) |
| H3 | 3 | `p1_sample2_4_clear.jpg` · `p2_chain_4_clear.jpg` · `p3_sample2_4_clear.jpg` | 같은 판 클리어 화면 결정적 렌더링 (서로 다른 탭·출처에서 동일 바이트) |
| H4 | 2 | `p1_sample2_6_clear.jpg` · `p2_chain_6_clear.jpg` | 같은 판 클리어 화면 결정적 렌더링 (서로 다른 탭·출처에서 동일 바이트) |
| H5 | 3 | `p1r_overpaint_a2_first-screen.jpg` · `p2_overpaint_a2_start.jpg` · `p3_overpaint_a2_start.jpg` | 같은 판 시작 화면 결정적 렌더링 (서로 다른 탭·출처에서 동일 바이트) |
| H6 | 3 | `p1r_overpaint_b2_first-screen.jpg` · `p2_overpaint_b2_start.jpg` · `p3_overpaint_b2_start.jpg` | 같은 판 시작 화면 결정적 렌더링 (서로 다른 탭·출처에서 동일 바이트) |
| H7 | 2 | `p1r_overpaint_f1_first-screen.jpg` · `p2_overpaint_f1_start.jpg` | 같은 판 시작 화면 결정적 렌더링 (서로 다른 탭·출처에서 동일 바이트) |
| H8 | 2 | `p2_peel_1_clear.jpg` · `p3_sample1_1_clear.jpg` | 같은 판 클리어 화면 결정적 렌더링 (서로 다른 탭·출처에서 동일 바이트) |
| H9 | 2 | `p2_peel_1_start.jpg` · `p3_sample1_1_start.jpg` | 같은 판 시작 화면 결정적 렌더링 (서로 다른 탭·출처에서 동일 바이트) |

- 결정적 렌더링 [확인]: 판 생성 난수 0건 (`Math.random` = 덧칠 0·샘플 2 0·샘플 1 1건, 349행 색종이 연출 한정) + 같은 최종 상태 → 같은 바이트. H8 = 색종이 종료 뒤 캡처 [미확인: 추정]. 근거 = H2 (`sample2_1_clear`) 4장이 4인 서로 다른 출처(`file://` · `127.0.0.1:18732` · `:8737` · `:18904`)에서 동일
- 공유 파일 복사 흔적 아님 [미확인: 추정]: 묶음 안 저장 시각이 서로 다름 (3장)

## 3. 전체 목록 (저장 시각 순)

| 저장 시각 | 파일 | 크기(px) | 해시 | 묶음 | 판정 |
|---|---|---|---|:---:|:---:|
| 19:43:17 | `p1_overpaint_start_first-screen.jpg` | 393×828 | `58dd60c8eccb` | - | 폐기 보존 |
| 19:44:23 | `p4_overpaint_a2_first-screen.jpg` | 393×828 | `fb2b54b8447b` | - | 유효 |
| 19:44:34 | `p1_overpaint_a2_clear.jpg` | 393×828 | `4d9d744c5faf` | - | 폐기 보존 |
| 19:44:34 | `p1_overpaint_a2_first-screen.jpg` | 393×828 | `b69fd117b557` | - | 폐기 보존 |
| 19:45:06 | `p2_overpaint_a2_start.jpg` | 553×828 | `74aec4d29234` | H5 | 유효 |
| 19:45:33 | `p1_overpaint_b2_clear.jpg` | 393×828 | `3798b9b79663` | - | 폐기 보존 |
| 19:45:33 | `p1_overpaint_b2_first-screen.jpg` | 236×497 | `2d5dd2f0e0ab` | - | 폐기 보존 |
| 19:46:12 | `p1_overpaint_f1_clear.jpg` | 393×828 | `5b9ceaddb123` | - | 폐기 보존 |
| 19:46:12 | `p1_overpaint_f1_first-screen.jpg` | 393×828 | `de076e80e43f` | - | 폐기 보존 |
| 19:46:16 | `p3_overpaint_a2_clear.jpg` | 553×828 | `47d1bab1f9aa` | - | 유효 |
| 19:46:16 | `p3_overpaint_a2_rewind-preview.jpg` | 387×579 | `53a470ae93f3` | - | 유효 |
| 19:46:16 | `p3_overpaint_a2_start.jpg` | 553×828 | `74aec4d29234` | H5 | 유효 |
| 19:46:26 | `p2_overpaint_a2_clear.jpg` | 553×828 | `02237c6ed8a7` | - | 유효 |
| 19:46:37 | `p2_overpaint_b2_start.jpg` | 553×828 | `4693095580dc` | H6 | 유효 |
| 19:46:38 | `p1_sample1_1_clear.jpg` | 720×1520 | `b29a214ed7f5` | - | 유효 |
| 19:46:38 | `p1_sample1_1_first-screen.jpg` | 393×828 | `294a86c652ed` | - | 유효 |
| 19:47:05 | `p4_overpaint_a2_clear.jpg` | 393×828 | `b373e26c6bb5` | - | 유효 |
| 19:47:05 | `p4_overpaint_a2_start-isolated.jpg` | 236×497 | `745f18cb0e56` | - | 유효 |
| 19:47:41 | `p3_overpaint_b2_before-last-drop.jpg` | 553×828 | `cdab7974ff8b` | - | 유효 |
| 19:47:41 | `p3_overpaint_b2_start.jpg` | 553×828 | `4693095580dc` | H6 | 유효 |
| 19:47:41 | `p3_overpaint_board-list.jpg` | 387×579 | `f57af1f4b887` | - | 유효 |
| 19:47:46 | `p1_sample1_4_clear.jpg` | 393×828 | `d75e095d64bc` | - | 유효 |
| 19:47:46 | `p1_sample1_4_first-screen.jpg` | 393×828 | `4f0f80c168aa` | H1 | 유효 |
| 19:47:52 | `p2_overpaint_b2_clear.jpg` | 553×828 | `bf99ea903f8d` | - | 유효 |
| 19:48:00 | `p3_overpaint_b2_clear.jpg` | 553×828 | `a51ebab429d4` | - | 유효 |
| 19:48:07 | `p2_overpaint_f1_start.jpg` | 553×828 | `eb11eaf1db25` | H7 | 유효 |
| 19:48:29 | `p4_overpaint_b2_clear-cutoff.jpg` | 393×828 | `48b0e30a42d3` | - | 유효 |
| 19:48:29 | `p4_overpaint_b2_rewind-confirm-hidden.jpg` | 236×497 | `f5da3b433b16` | - | 유효 |
| 19:48:40 | `p1_sample1_6_first-screen.jpg` | 393×828 | `85c6db55db64` | - | 유효 |
| 19:48:41 | `p1_sample1_6_clear.jpg` | 393×828 | `6c65f3e5b227` | - | 유효 |
| 19:48:59 | `p1_sample2_1_clear.jpg` | 393×828 | `9a71df67ae3f` | H2 | 유효 |
| 19:48:59 | `p1_sample2_1_first-screen.jpg` | 393×828 | `ce8312c9b586` | - | 유효 |
| 19:49:04 | `p2_overpaint_f1_clear.jpg` | 553×828 | `b5ae8cb604aa` | - | 유효 |
| 19:49:05 | `p3_overpaint_f1_clear.jpg` | 553×828 | `9ef2d6a57b32` | - | 유효 |
| 19:49:05 | `p3_overpaint_f1_opened-scrolled.jpg` | 553×828 | `4179406c8438` | - | 유효 |
| 19:49:05 | `p3_overpaint_f1_spread-anim.jpg` | 553×828 | `692cfb06b5b9` | - | 유효 |
| 19:49:05 | `p3_overpaint_f1_start.jpg` | 553×828 | `92d0590ee801` | - | 유효 |
| 19:49:07 | `p4_overpaint_f1_clear.jpg` | 393×828 | `69bd222edf2e` | - | 유효 |
| 19:49:07 | `p4_overpaint_f1_wrong-order.jpg` | 236×497 | `e0198dde1e26` | - | 유효 |
| 19:49:40 | `p2_overpaint_practice1_wrong-feedback.jpg` | 553×828 | `4b84f51193b0` | - | 유효 |
| 19:49:43 | `p4_sample1_1_clear.jpg` | 393×828 | `495ac1ae990d` | - | 유효 |
| 19:49:43 | `p4_sample1_1_wrong-tap.jpg` | 236×497 | `b83fcce2332b` | - | 유효 |
| 19:49:44 | `p1_sample2_4_clear.jpg` | 393×828 | `460973b1f927` | H3 | 유효 |
| 19:49:44 | `p1_sample2_4_first-screen.jpg` | 393×828 | `1a7c93907267` | - | 유효 |
| 19:49:47 | `p2_peel_1_start.jpg` | 553×828 | `25e1b4a623fd` | H9 | 유효 |
| 19:50:06 | `p3_sample1_1_clear.jpg` | 553×828 | `0bc910870a75` | H8 | 유효 |
| 19:50:06 | `p3_sample1_1_peel-anim.jpg` | 553×828 | `95db7f0087f0` | - | 유효 |
| 19:50:06 | `p3_sample1_1_start.jpg` | 553×828 | `25e1b4a623fd` | H9 | 유효 |
| 19:50:16 | `p1_sample2_6_clear.jpg` | 393×828 | `f62a70c4317d` | H4 | 유효 |
| 19:50:16 | `p1_sample2_6_first-screen.jpg` | 393×828 | `b291b938219f` | - | 유효 |
| 19:50:16 | `p1_sample2_6_mid-chain.jpg` | 393×828 | `c60cd706436a` | - | 유효 |
| 19:50:30 | `p4_sample1_4_start.jpg` | 393×828 | `4f0f80c168aa` | H1 | 유효 |
| 19:50:38 | `p4_sample1_4_clear-3star.jpg` | 393×828 | `a2b0f8d21295` | - | 유효 |
| 19:50:52 | `p2_peel_1_clear.jpg` | 553×828 | `0bc910870a75` | H8 | 유효 |
| 19:51:27 | `p4_sample1_6_clear.jpg` | 393×828 | `a92fca655c7b` | - | 유효 |
| 19:51:27 | `p4_sample1_6_rewind-confirm.jpg` | 236×497 | `3e13c4fe3e5e` | - | 유효 |
| 19:51:52 | `p4_sample2_1_clear.jpg` | 393×828 | `9a71df67ae3f` | H2 | 유효 |
| 19:51:52 | `p4_sample2_1_start.jpg` | 393×828 | `b6bbeded1e9d` | - | 유효 |
| 19:52:25 | `p3_sample1_2_clear-confetti.jpg` | 236×497 | `d869fcedd079` | - | 유효 |
| 19:52:25 | `p3_sample1_3_input-stuck-bg-tab.jpg` | 236×497 | `81c9f14009fa` | - | 유효 |
| 19:52:44 | `p4_sample2_4_chain-x4.jpg` | 236×497 | `77114844f66a` | - | 유효 |
| 19:52:44 | `p4_sample2_4_fail-hint.jpg` | 393×828 | `22a5b8599de1` | - | 유효 |
| 19:52:45 | `p4_sample2_4_clear.jpg` | 393×828 | `d092ca3ccbe4` | - | 유효 |
| 19:53:05 | `p2_peel_4_start.jpg` | 393×828 | `4f0f80c168aa` | H1 | 유효 |
| 19:53:21 | `p3_sample1_4_clear.jpg` | 393×828 | `7cd5c20332e3` | - | 유효 |
| 19:53:21 | `p3_sample1_4_spread-anim.jpg` | 236×497 | `0c764d85571e` | - | 유효 |
| 19:53:21 | `p3_sample1_4_start.jpg` | 393×828 | `4f0f80c168aa` | H1 | 유효 |
| 19:53:25 | `p2_peel_4_clear.jpg` | 393×828 | `2f2e3d61b0e2` | - | 유효 |
| 19:53:27 | `p4_sample2_6_chain-x5.jpg` | 236×497 | `73669c74eadb` | - | 유효 |
| 19:53:27 | `p4_sample2_6_clear.jpg` | 393×828 | `643d74ae7516` | - | 유효 |
| 19:53:27 | `p4_sample2_6_fail-hint.jpg` | 393×828 | `7d923031bc34` | - | 유효 |
| 19:54:01 | `p2_peel_6_start.jpg` | 393×828 | `c3893f69c35f` | - | 유효 |
| 19:54:18 | `p3_sample1_6_clear.jpg` | 393×828 | `c1b9a64dbb9d` | - | 유효 |
| 19:54:18 | `p3_sample1_6_matchbar-drop.jpg` | 236×497 | `660bed20aaf1` | - | 유효 |
| 19:54:18 | `p3_sample1_6_start.jpg` | 393×828 | `3de266b64fff` | - | 유효 |
| 19:54:20 | `p2_peel_3_wrong-feedback.jpg` | 277×414 | `48ace4d89b12` | - | 유효 |
| 19:54:20 | `p2_peel_6_clear.jpg` | 393×828 | `9b48e4923153` | - | 유효 |
| 19:54:32 | `p2_chain_1_start.jpg` | 393×828 | `cb5987244dfe` | - | 유효 |
| 19:54:39 | `p3_sample2_1_chain-popup.jpg` | 236×497 | `2dca581bf0ca` | - | 유효 |
| 19:54:39 | `p3_sample2_1_clear.jpg` | 393×828 | `9a71df67ae3f` | H2 | 유효 |
| 19:54:39 | `p3_sample2_1_start.jpg` | 393×828 | `1cfd6b082e2d` | - | 유효 |
| 19:54:41 | `p2_chain_1_clear.jpg` | 393×828 | `9a71df67ae3f` | H2 | 유효 |
| 19:55:22 | `p2_chain_4_start.jpg` | 393×828 | `e51ab61aa556` | - | 유효 |
| 19:55:31 | `p3_sample2_4_chain-anim.jpg` | 236×497 | `20cf1c5db924` | - | 유효 |
| 19:55:31 | `p3_sample2_4_clear.jpg` | 393×828 | `460973b1f927` | H3 | 유효 |
| 19:55:31 | `p3_sample2_4_start.jpg` | 393×828 | `b9f22fba6731` | - | 유효 |
| 19:55:33 | `p2_chain_4_chain-x4.jpg` | 236×497 | `88800dec422f` | - | 유효 |
| 19:55:33 | `p2_chain_4_clear.jpg` | 393×828 | `460973b1f927` | H3 | 유효 |
| 19:55:58 | `p2_chain_6_start.jpg` | 393×828 | `ad5b74c62921` | - | 유효 |
| 19:56:05 | `p3_sample2_6_chain-anim.jpg` | 236×497 | `3d4e22cb9b67` | - | 유효 |
| 19:56:05 | `p3_sample2_6_clear.jpg` | 236×497 | `c5ceb1ea20ed` | - | 유효 |
| 19:56:05 | `p3_sample2_6_start.jpg` | 393×828 | `f48fc78a080e` | - | 유효 |
| 19:56:11 | `p2_chain_6_clear.jpg` | 393×828 | `f62a70c4317d` | H4 | 유효 |
| 19:56:20 | `p3_sample2_extra_fail-feedback.jpg` | 393×828 | `68e584c6b978` | - | 유효 |
| 19:56:22 | `p2_chain_1_wrong-feedback.jpg` | 393×828 | `5b7d54ff838e` | - | 유효 |
| 20:01:32 | `p1r_overpaint_start_first-screen.jpg` | 553×828 | `234539fd8c04` | - | 유효 |
| 20:01:50 | `p1r_overpaint_a2_first-screen.jpg` | 553×828 | `74aec4d29234` | H5 | 유효 |
| 20:02:44 | `p1r_overpaint_a2_misdrop-tool-offset.jpg` | 553×828 | `127147581421` | - | 유효 |
| 20:03:32 | `p1r_overpaint_a2_clear.jpg` | 553×828 | `832e82ded38b` | - | 유효 |
| 20:03:41 | `p1r_overpaint_b2_first-screen.jpg` | 553×828 | `4693095580dc` | H6 | 유효 |
| 20:04:47 | `p1r_overpaint_b2_clear.jpg` | 553×828 | `994bf7343cff` | - | 유효 |
| 20:05:05 | `p1r_overpaint_f1_first-screen.jpg` | 553×828 | `eb11eaf1db25` | H7 | 유효 |
| 20:05:39 | `p1r_overpaint_f1_clear.jpg` | 553×828 | `94326977cbf4` | - | 유효 |

- 3장 합계 (페르소나) 103장 = 유효 96 + 폐기 보존 7. 팀장 재현 6장 = 5장

## 4. 동일 해시 25장 판별 증거 대응표 (검수 2회차 추가)

> 결론: 25장 = **판별 독립 증거 아님** (같은 바이트 = 누가 찍었는지 구분 불가). 페르소나·판별 실재 증거 = 아래 대체 증거(고유 해시)
> 예외 1건: P2 샘플 1 1판 = 고유 해시 캡처 0장 → 판별 독립 증거 없음 [미확인]

| 묶음 | 페르소나 · 판 | 동일 해시 파일 (독립 증거 아님) | 대체 증거 (고유 해시) |
|:---:|---|---|---|
| H1 | P1 · 샘플 1 4판 | `p1_sample1_4_first-screen.jpg` | `p1_sample1_4_clear.jpg` |
| H1 | P2 · 샘플 1 4판 | `p2_peel_4_start.jpg` | `p2_peel_4_clear.jpg` |
| H1 | P3 · 샘플 1 4판 | `p3_sample1_4_start.jpg` | `p3_sample1_4_clear.jpg`, `p3_sample1_4_spread-anim.jpg` |
| H1 | P4 · 샘플 1 4판 | `p4_sample1_4_start.jpg` | `p4_sample1_4_clear-3star.jpg` |
| H2 | P1 · 샘플 2 1판 | `p1_sample2_1_clear.jpg` | `p1_sample2_1_first-screen.jpg` |
| H2 | P2 · 샘플 2 1판 | `p2_chain_1_clear.jpg` | `p2_chain_1_start.jpg` |
| H2 | P3 · 샘플 2 1판 | `p3_sample2_1_clear.jpg` | `p3_sample2_1_start.jpg`, `p3_sample2_1_chain-popup.jpg` |
| H2 | P4 · 샘플 2 1판 | `p4_sample2_1_clear.jpg` | `p4_sample2_1_start.jpg` |
| H3 | P1 · 샘플 2 4판 | `p1_sample2_4_clear.jpg` | `p1_sample2_4_first-screen.jpg` |
| H3 | P2 · 샘플 2 4판 | `p2_chain_4_clear.jpg` | `p2_chain_4_start.jpg`, `p2_chain_4_chain-x4.jpg` |
| H3 | P3 · 샘플 2 4판 | `p3_sample2_4_clear.jpg` | `p3_sample2_4_start.jpg`, `p3_sample2_4_chain-anim.jpg` |
| H4 | P1 · 샘플 2 6판 | `p1_sample2_6_clear.jpg` | `p1_sample2_6_first-screen.jpg`, `p1_sample2_6_mid-chain.jpg` |
| H4 | P2 · 샘플 2 6판 | `p2_chain_6_clear.jpg` | `p2_chain_6_start.jpg` |
| H5 | P1 · a2 (재) | `p1r_overpaint_a2_first-screen.jpg` | `p1r_overpaint_a2_misdrop-tool-offset.jpg`, `p1r_overpaint_a2_clear.jpg` |
| H5 | P2 · a2 | `p2_overpaint_a2_start.jpg` | `p2_overpaint_a2_clear.jpg` |
| H5 | P3 · a2 | `p3_overpaint_a2_start.jpg` | `p3_overpaint_a2_clear.jpg`, `p3_overpaint_a2_rewind-preview.jpg` |
| H6 | P1 · b2 (재) | `p1r_overpaint_b2_first-screen.jpg` | `p1r_overpaint_b2_clear.jpg` |
| H6 | P2 · b2 | `p2_overpaint_b2_start.jpg` | `p2_overpaint_b2_clear.jpg` |
| H6 | P3 · b2 | `p3_overpaint_b2_start.jpg` | `p3_overpaint_b2_before-last-drop.jpg`, `p3_overpaint_b2_clear.jpg` |
| H7 | P1 · f1 (재) | `p1r_overpaint_f1_first-screen.jpg` | `p1r_overpaint_f1_clear.jpg` |
| H7 | P2 · f1 | `p2_overpaint_f1_start.jpg` | `p2_overpaint_f1_clear.jpg` |
| H8·H9 | P2 · 샘플 1 1판 | `p2_peel_1_start.jpg` (H9), `p2_peel_1_clear.jpg` (H8) | **없음** → 판별 독립 증거 없음 [미확인] |
| H8·H9 | P3 · 샘플 1 1판 | `p3_sample1_1_start.jpg` (H9), `p3_sample1_1_clear.jpg` (H8) | `p3_sample1_1_peel-anim.jpg` |

- 행 수 = 23 (H8·H9 = 페르소나별 1행 통합), 파일 수 = 25 [확인: 계수]
- P2 샘플 1 1판 처리: 원문 판별 기록(P2 3장·4.2) + 저장 시각 상이(19:49:47·19:50:52 ↔ P3 19:50:06) = 자기 보고 수준. 결과 ★3 은 신호 입력 아님 → 신호 영향 0
- 대체 증거 전부 고유 해시 [확인: 3장 묶음 열 `-`]

## 5. 팀장 결함 재현 캡처 (검수 3회차)

> 재현 조건: 2026-12-07 21:17~21:19, 새 출처 `http://127.0.0.1:18961` (사이트 데이터 삭제), 360×760, 전면 탭 1개. 상세 = `04_play-evidence.md` 8장

| 저장 시각 | 파일 | 크기(px) | 해시 | 결함 | 장면 |
|---|---|---|---|:---:|---|
| 21:19:04 | `lead_r4_overpaint_b2_g7-before-tap.jpg` | 393×828 | `c752204beeeb` | G7 | b2 주황 1방울 놓은 뒤, 칩 줄 "1번" 탭 전 |
| 21:19:04 | `lead_r4_overpaint_b2_g7-used-chip-tap.jpg` | 393×828 | `adecb0e80d4c` | G7 | 쓴 칩 칸 "1번" 탭 직후, 하단 안내 "이미 놓은 색…", 판 변화 0 |
| 21:19:21 | `lead_r4_sample1_1_g11-double-tap-0s.jpg` | 393×828 | `46289bb0c2a6` | G11 | 1판 파랑 탭 직후 빨강 탭 (연속 2호출) |
| 21:19:21 | `lead_r4_sample1_1_g11-double-tap-1s.jpg` | 393×828 | `1d1bb5279579` | G11 | 1초 뒤 남은 방울 0 = 둘째 탭 반영 (미재현) |
| 21:19:33 | `lead_r4_sample2_1_g18-empty-tap.jpg` | 393×828 | `d247ef2adb6f` | G18 | 먼 빈 칸 1탭 → 시도 ●●○ |
| 21:19:33 | `lead_r4_sample2_1_g20-footer.jpg` | 393×828 | `d70037d7ff80` | G20 | 바닥글 "문서 5장 표" |

- 6장 전부 고유 해시, 기존 동일 해시 묶음 9개 불변 [확인: 2026-12-07 재계산]
- G7 = 8팀 D5 수정본 (`overpaint-order.html` SHA-256 `712770cedb8e`) 에서 촬영 → AI 4인 플레이본 (`64edec406ba1`) 과 판본 다름
- 합계 110장 = 페르소나 103 + 팀장 7 (검수 4회차 1장 추가)

| 저장 시각 | 파일 | 크기(px) | 해시 | 결함 | 장면 |
|---|---|---|---|:---:|---|
| 2026-12-08 00:56:35 | `lead_r5_overpaint_1_g1-g2-clear-fixed.jpg` | 450×950 | `41977dd50b64` | G1·G2 | D5 수정본 `712770cedb8e` 1판 클리어: 별 3·열쇠 방울 강조, "다음 판" top 696 < 760 (`04` 8.1) |

- 고유 해시 [확인: 2026-12-08 재계산, 동일 해시 묶음 9개 불변]
