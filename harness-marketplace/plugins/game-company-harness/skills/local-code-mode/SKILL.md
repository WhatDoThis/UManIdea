---
name: local-code-mode
description: 토큰 절약용 로컬 선필터 절차. 큰 문서·로그·JSON·검색 결과를 통째로 읽기 전에 스크립트로 목차·일치 줄·필요 필드만 뽑아 볼 때 사용. 200줄 이상 파일, 대량 검색, 긴 명령 출력을 다룰 때 적용.
---

# 로컬 코드 모드 (선필터)

> 목적: 원자료를 컨텍스트에 넣기 전에 코드로 줄여서 필요한 부분만 읽기
> 배경: Cloudflare Code Mode 실행부는 유료 전용 → 같은 발상을 로컬 스크립트로 구현 (`docs/00_foundation/cloudflare-code-mode.md`)
> 단서: 절감 효과는 아직 미측정 (전후 비교 측정 후 유지 여부 결정)
> 강제: Read 훅으로 상시 적용 (4절)

## 1. 판단

| 상황 | 행동 |
|---|---|
| 200줄 미만 파일 | 그대로 읽기 |
| 200줄 이상 문서 | 1) 목차 추출 → 2) 필요한 절만 줄 범위로 읽기 |
| 대량 검색 | 상한 검색 (파일당·전체 상한) |
| 큰 JSON | 필요한 필드만 추출 |
| 출력이 긴 명령 | 출력 상한 실행 (앞·뒤만) |

## 2. 스크립트 (Bash)

- 위치: 이 스킬 폴더의 `scripts/`
- 실행: Bash 도구 (Git Bash)
- ※ 이 PC는 PowerShell 스크립트 실행 정책이 제한됨 → `.ps1` 대신 `.sh` 사용, 정책 우회 금지

| 스크립트 | 용도 | 인자 |
|---|---|---|
| `doc-outline.sh` | 마크다운 제목과 줄 번호 목록 | `<파일> [최대 단계=3]` |
| `search-capped.sh` | 정규식 검색, 결과 수 상한 | `<경로> <정규식> [파일당=3] [전체=30] [glob=*.md]` |
| `run-capped.sh` | 명령 실행 후 앞·뒤 N줄만 | `<앞 줄 수> <뒤 줄 수> <명령...>` |

```bash
bash .claude/skills/local-code-mode/scripts/doc-outline.sh docs/00_foundation/inkgrid-analysis.md 2
bash .claude/skills/local-code-mode/scripts/search-capped.sh docs '수수료' 3 30
bash .claude/skills/local-code-mode/scripts/run-capped.sh 30 10 git log --stat
```

- 큰 JSON: PowerShell 한 줄 명령으로 필드만 추출
  - 예: `(Get-Content a.json -Raw | ConvertFrom-Json) | Select-Object -First 20 id,name`

## 3. 서브에이전트 반환 규칙

- 반환: 15줄 이내 요약 + 산출 파일 경로
- 상세·원자료: 파일에 저장, 메시지에 붙여 넣지 않음
- 표·목록은 파일에, 메시지에는 결론과 미해결만

## 4. 상시 적용 장치 (훅)

- 위치: `.claude/settings.json` → PreToolUse(Read) → `.claude/hooks/read-guard.js`
- 동작: 200줄 이상 텍스트 파일을 offset/limit 없이 Read → 차단 + 목차 선확인 안내
- 통과: offset·limit 지정, 200줄 미만, 이미지·PDF
- 범위: 메인·서브에이전트·워크플로 에이전트 전원 (스킬 호출 여부와 무관)
- Bash 없는 검수자: `Grep(pattern "^#{1,3} ", -n)` 으로 목차 대체
- 측정: 차단 기록 `.claude/hooks/read-guard.log` (시각, 줄 수, 경로)
- 한계: Bash `cat` 등 셸 우회 읽기는 막지 않음 → 규칙으로만 관리
