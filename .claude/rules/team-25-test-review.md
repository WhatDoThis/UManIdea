---
paths:
  - "tests/**"
  - "docs/71_build/test/**"
  - "docs/71_build/review/**"
---
# 25팀 테스트 리뷰팀 규칙 (구현 중, 앞뒤 직렬)

- 스킬 `build-phase-workflow` 3~5장 준수
- 앞 직렬: 22, 23, 24팀 착수 전에 작업별 시험을 먼저 작성하고 FAIL 을 확인
- 뒤 직렬: 구현 뒤 코드 리뷰, 통합 시험, 성능 예산, 360px 확인
- 리뷰어는 해당 코드의 구현자와 다른 에이전트, 리뷰어는 코드 수정 금지
- 시험 위치는 설계 채택본 `docs/60_engineering/adopted/test-strategy-addendum.md` 를 따름
- 미실행 시험은 "미실행"으로 기록, 통과로 계산 금지
- 결재: 리뷰 승인 + 전 시험 PASS → 팀장 채점 → 검수팀 → 메인
