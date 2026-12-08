# 레퍼런스 보완본 (기준안 = 2안 재판정)

> 구분: **보완본 (기준안 = 2안 재판정)** / 통합 본문 = `lead-1/reference-implementations.md`, 충돌 시 이 문서 우선
> 결론: 통합 본문 15사례·시사점 I1~I8 유지, 탈락안의 실측·사례 **7건** (A1~A7, 검수 1회차 6 → 7 정정)을 근거 보강으로 추가 (결정 변경 0)
> 검수 2회차: 통합 본문 출처 등급 = 1차 33 / 2차 6 / 검색 요약 5 로 재분류 (본문 부록 A), 이 표 A5 = [미확인] 유지
> 작성: 설계 부서장, 2026-12-08 / 출처 = 각 팀장 문서 부록 (열람일 = 행별 열, 원 기록 위치 병기)
> 검수 3회차 정정 (2026-12-08): Q1 행별 열람일 열 추가, A1 → 통합 본문 2.3 로딩 행·U4 반영 / Q12 A1·A2 실측 보안 판정 기록 (표 아래)

| # | 근거 | 값 | 확인 | 출처 | 열람일 (원 기록) | 보강 대상 |
|:---:|---|---|---|---|---|---|
| A1 | 2048 공식 사이트 브라우저 실측 | 요청 171, 전송 737 KB (자체 호스트 383 KB), DOMContentLoaded 1,155 ms, 광고 포함 1회 | [확인: 팀장 3 실측 B-1] | https://play2048.co/ | 2026-12-08 [확인: `lead-3/reference-implementations.md` 333행 B-1] | I6 로딩 근거 → 통합 본문 2.3 로딩 행 참고 1건·U4 14 → 13건 반영 (검수 3회차), 단 운영 사이트 = 광고 포함·`canvas` 1개 ≠ 저장소판 G7 → G7 로딩 칸 미기입 |
| A2 | Compose Multiplatform Wasm 웹 (KotlinConf 앱, 게임 아님) | 압축 해제 15,205 KB, 요청 20 | [확인: 팀장 3 실측 B-2] / 전송량 = 캐시 적중 무효 | https://jetbrains.github.io/kotlinconf-app/ | 2026-12-08 [확인: `lead-3/reference-implementations.md` 334행 B-2] | ADR-001 D 열·ADR-003 (Kotlin 웹 크기 반증) |
| A3 | Kotlin/Wasm 최소 브라우저 | Chrome 119·Firefox 120·Safari 18.2 | [확인: 팀장 3 열람] | https://kotlinlang.org/docs/wasm-faq.html | 2026-12-08 [확인: `lead-3/reference-implementations.md` 316행 S32, 281행 "전부 열람일"] | ADR-001 D 열 |
| A4 | BoxRob (Poki, Defold) 레벨 JSON | 46.65 KB = 빌드 5,800 KB 의 약 0.8% | [확인: 팀장 3 열람] | https://defold.com/2022/08/04/The-making-of-Boxrob/ | 2026-12-08 [확인: `lead-3/reference-implementations.md` 288행 S4, 281행 "전부 열람일"] | I3 판 내장 선례 |
| A5 | Puzzmo iOS = 웹뷰 래퍼 + Swift 약 3k줄 브리지 | - | [미확인: 원본 접근 실패, 사본만 열람 (팀장 3)] | https://blog-puzzmo-com-staging.vercel.app/posts/2025/06/01/ios-app-architecture | 2026-12-08 사본 열람 [확인: `lead-3/reference-implementations.md` 311행 S27, 281행 "전부 열람일"] | ADR-007 D·4.2 대응 |
| A6 | PixiJS open-games Puzzling Potions `src/match3` ↔ `src/screens` 분리 | - | [확인: 팀장 2 열람] | https://github.com/pixijs/open-games/tree/main/puzzling-potions | 2026-12-08 [확인: `lead-2/reference-implementations.md` 231행 S13, 215행 "열람일 전부"] | 렌더 계약 (로직·화면 분리 선례) |
| A7 | Flazm: 다포털 시기 "포털마다 다른 API 통합" 이 주 부담 | - | [확인: 팀장 2·3 열람] | https://www.defold.com/2021/06/01/Developer-Case-Study-Flazm-and-Poki/ | 2026-12-08 [확인: `lead-2/reference-implementations.md` 242행 S24·215행 / `lead-3/reference-implementations.md` 289행 S5·281행] | ADR-004 근거 |

- 채택안과 수치 충돌 0 (Poki 5 MB/8 MB·CG 50/20 MB·엔진 빈 프로젝트 크기 = 3안 동일)
- A1·A2 보안 판정 (검수 3회차 Q12): 브라우저 페이지 열람 계측 = 다운로드·설치·계정 0 [판단: `90_review/engineering/round-3.md` 3장 단독 지적 R5 처리] / 실측 일시 기록 = `lead-3/reference-implementations.md` 333·334행, 계측 도구·원시 기록(HAR 등) 원문 = [미확인: 원문 미보존]
