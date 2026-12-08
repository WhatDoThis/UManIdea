# 외부 스킬 수령·점검 기록

> 출처: github.com/anthropics/skills 커밋 `6e83444ffacecd38b93d1be8381967de84a427f6` (2026-12-04 수령, 소유자 승인)
> 라이선스: Apache-2.0 (각 폴더 `LICENSE.txt`)

| 스킬 | 파일 수 | 점검 결과 | 처리 |
|---|---:|---|---|
| `frontend-design` | 2 | 지침 글만 있음, 코드·외부 주소·숨김 문자 0건, 본문 전체 열람 | 원본 그대로 `.claude/skills/frontend-design/` 편입 |
| `algorithmic-art` | 4 | 숨김 문자·위험 코드 패턴 0건, 본문 전체 열람. 단 CDN(p5.js)·Google Fonts 로드와 Anthropic 브랜딩 템플릿 사용을 강제 | 미편입. 방법만 차용해 `.claude/skills/procedural-art-generation/` 자체 제작 |

- 점검 항목: 숨김·제어 문자, 외부 URL, `fetch`/`eval`/저장소 접근/설치 명령 패턴, 머리말
- 미열람: `algorithmic-art/templates/` 2개 파일은 패턴 검사만 수행 (사용하지 않음)
