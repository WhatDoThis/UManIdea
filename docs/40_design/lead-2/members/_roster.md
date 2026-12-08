# 디자인 부서 팀장 2 팀원 편성

> 결론: 팀원 4명 병렬 편성 (작업 독립, 공통 색은 잠정값으로 시작 → 팀장 취합 때 m1 토큰으로 통일)
> 기준: `../_checklist.md` 27항목 / 방향 = 촉감 장난감 (굵은 평면·부드러운 낙하·반동·강한 기호·질감 최소)

| 팀원 | 역할 | 산출물 | 보고 파일 | 채점 항목 |
|---|---|---|---|---|
| m1 | 아트 디렉션·토큰·캐릭터 방침 | `art-direction.md`, `design-tokens.md`, `samples/tokens.html`, `samples/character-options.svg` | `members/m1-art-tokens.md` | A1~A4·A6·B1~B6 |
| m2 | 판·방울·낙하·번짐 + 대조군 견본 | `samples/board-drop.html`, `samples/drop-bloom.html`, `samples/chain-bloom-skin.html` | `members/m2-board-bloom.md` | C1·C2·C11 |
| m3 | 클리어 순간 (우선) | `samples/clear-moment.html` | `members/m3-clear-moment.md` | C3~C7 |
| m4 | 배경·아이콘·워드마크 | `samples/paper-ink-bg.html`, `samples/icons.svg`, `samples/icons.html`, `samples/wordmark.svg` | `members/m4-bg-icons-wordmark.md` | C8~C10 |

- 공통 (전원): A5 대안 2안 + 권장안, D1 외부 요청 0, D2 브라우저 검증, D4 문서 표준
- 팀장 취합: D3 `samples/_index.md` (팀원 보고 파일의 색인 행 병합)
- 의존: 없음 (병렬). 색은 잠정값 = 동결 프로토타입 CSS 6색 → CSS 변수로 두어 교체 1곳
