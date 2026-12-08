---
paths:
  - "src/ports/render/**"
  - "src/ports/input/**"
  - "src/ports/audio/**"
  - "src/ports/clock/**"
  - "src/ports/save/**"
  - "src/shell/**"
  - "src/main*"
---
# 23팀 클라이언트팀 규칙 (구현 중, 병렬)

- 스킬 `build-phase-workflow` 3장 준수: 테스트 먼저, 최소 구현, 정리
- 범위: Canvas 판 렌더, DOM 화면, 입력(터치, 마우스, 키보드), 소리, 저장
- 디자인 채택본 `docs/40_design/adopted/` 와 UI/UX 채택본 `docs/50_uiux/adopted/` 의 토큰과 화면 흐름을 그대로 반영
- 360px 과 데스크톱 화면을 내장 브라우저로 열어 확인한 캡처를 증거로 제출
- 게임 규칙 로직 작성 금지 (22팀 공개 형만 호출)
- 작업 1건 = 체크포인트 커밋 1건
- 진행: 22, 24팀과 병렬, 소유 파일 밖 수정 금지
- 결재: 25팀 코드 리뷰 승인 → 팀장 채점 → 검수팀
