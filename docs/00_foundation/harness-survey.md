# 하네스 후보 조사 보고서 (harness-survey)

- 결론 1: 외부 하네스는 **스킬 3종만 채택**(frontend-design, algorithmic-art, 내장 skill-creator) + **조건부 1종**(pixijs-skills, 엔진 ADR이 PixiJS일 때). 나머지는 아이디어만 흡수해 커스텀 제작.
- 결론 2: **MCP 서버는 0개 연결**. 현재 세션의 내장 도구(브라우저 패널, WebFetch/WebSearch, gh/git)와 중복이고 토큰·보안 비용이 편익보다 큼.
- 결론 3: 조직 하네스(에이전트 정의·규칙·훅·검수 절차)는 **전부 자체 제작**. 대형 프레임워크(superpowers, BMAD, ruflo, SuperClaude, Game-Studios)는 상시 로드·훅·설치 스크립트 때문에 제외.

조사일: 2026-12-04. 조사 방법: 웹 열람만(설치·클론·실행·연결 없음).
표기: [확인] = 이번 세션에 원본 페이지/원본 파일/GitHub API에서 읽음. [미확인] = 원본에서 읽지 못함.
주의: 원본 열람은 요약형 fetch 도구를 거침. 바이트 단위 검사(숨김 유니코드 등)는 아님. → 8장 참조.

---

## 1. 평가 기준표

### 1.1 항목과 가중치 (각 0~5점)

| 기호 | 항목 | 가중치 | 5점 기준 | 0점 기준 |
|---|---|---|---|---|
| F | 기능 적합 | ×3 | 지금 조직에 바로 필요 | 쓸 곳 없음 |
| T | 신뢰/유지 | ×2 | 공식·1차 출처, 최근 갱신 | 익명·방치 |
| L | 라이선스 | ×1 | Apache-2.0/MIT/CC0 명시 | 라이선스 없음 |
| S | 보안 | ×3 | 마크다운만, 코드·네트워크 없음 | 원격 스크립트·데몬·자격증명 접근 |
| C | 토큰/컨텍스트 부담 | ×2 | 호출 시에만 로드 | 대량 상시 로드 |
| O | 네이티브 중복 | ×2 | 내장 기능과 겹치지 않음 | 내장 기능과 완전 중복 |

### 1.2 계산식

- 편익 B = 3F + 2T + L (최대 30)
- 비용 K = 3(5−S) + 2(5−C) + 2(5−O) (최대 35)
- 순편익 N = B − K

### 1.3 판정 규칙

| 조건 | 판정 |
|---|---|
| N ≥ 10 그리고 게이트 G1~G3 모두 통과 | 채택 |
| 0 < N < 10, 또는 게이트 탈락이지만 쓸 아이디어 있음 | 일부만 커스텀 재구현 (원본 연결 금지) |
| N ≤ 0, 또는 쓸 아이디어 없음 | 제외 (연결 금지) |

| 게이트 | 내용 |
|---|---|
| G1 보안 | S ≥ 4. 설명 없는 네트워크 호출·원격 스크립트·설치 훅·자격증명 접근이 있으면 탈락 |
| G2 번들 | 필요 없는 기능을 끌 수 없는 묶음이면 탈락 |
| G3 무료 | 유료 계정·유료 API가 필요하면 탈락 |

- 채택 문턱 10점은 본 조사자가 정한 값임(소유자 규칙 "0 이하면 미채택"보다 보수적).
- 점수는 조사자 판단값. 근거는 각 행의 사유와 7장 점검 결과.

---

## 2. 후보 전수표

유지 상태의 날짜 = GitHub API `pushed_at`(저장소 최근 푸시) [확인]. 기본 브랜치 최종 커밋일과 다를 수 있음.
별 수 = GitHub API `stargazers_count` 2026-12-04 조회값 [확인].

### 2.1 공식/1차 (Anthropic)

| # | 후보 | URL | 유지 상태 | 라이선스 | F | T | L | S | C | O | B | K | N | 판정 | 사유 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | anthropics/skills — frontend-design | github.com/anthropics/skills | 별 204,102 / 2026-12-03 | Apache-2.0 (스킬 내 LICENSE.txt) | 5 | 5 | 5 | 5 | 4 | 4 | 30 | 4 | 26 | **채택** | 마크다운만, 약 90줄, 스크립트·URL 없음. UI/UX 목업 품질 지침 |
| 2 | 〃 — algorithmic-art | 〃 | 〃 | 〃 | 4 | 5 | 5 | 4 | 4 | 4 | 27 | 7 | 20 | **채택** | p5.js 시드 기반 절차 생성. 외부 호출은 cdnjs의 p5.js 1.7.0 하나 |
| 3 | 〃 — skill-creator | 〃 | 〃 | 저장소 README상 Apache-2.0 (스킬 frontmatter에 license 없음) | 4 | 5 | 4 | 4 | 3 | 1 | 26 | 15 | 11 | **채택(내장본 사용)** | 현재 세션에 이미 내장됨. 추가 설치 불필요 |
| 4 | 〃 — canvas-design | 〃 | 〃 | Apache-2.0 표기 | 2 | 5 | 4 | 4 | 4 | 4 | 20 | 7 | 13 | 일부만 커스텀 재구현 | G2 탈락: "필요 시 폰트 다운로드" 지시(출처 미지정), PNG/PDF 출력용 추가 도구 필요 |
| 5 | 〃 — webapp-testing | 〃 | 〃 | Apache-2.0 표기 | 3 | 5 | 5 | 3 | 4 | 1 | 24 | 16 | 8 | 일부만 커스텀 재구현 | G1 탈락: `with_server.py`가 `shell=True` 사용, SKILL.md가 "소스 읽지 말라" 지시. 내장 브라우저와 중복 |
| 6 | 〃 — docx/pdf/pptx/xlsx | 〃 | 〃 | README상 Apache-2.0 | 1 | 5 | 4 | 4 | 4 | 0 | 17 | 15 | 2 | 제외 | 세션에 이미 내장. 추가 설치 의미 없음 |
| 7 | 〃 — theme-factory, brand-guidelines, web-artifacts-builder, mcp-builder 등 | 〃 | 〃 | [미확인] | – | – | – | – | – | – | – | – | – | 미평가 | 본문 미열람 [미확인]. 필요 시 개별 재조사 |
| 8 | claude-plugins-official — code-review | github.com/anthropics/claude-plugins-official | 별 49,094 / 2026-12-03 | Apache-2.0 | 2 | 5 | 5 | 4 | 4 | 1 | 21 | 13 | 8 | 일부만 커스텀 재구현 | GitHub PR·gh CLI 전제. 세션에 내장 /code-review 있음. "병렬 독립 검토 → 검증 단계" 구조만 차용 |
| 9 | 〃 — pr-review-toolkit | 〃 | 〃 | 〃 | 3 | 5 | 5 | 5 | 3 | 2 | 24 | 10 | 14 | 일부만 커스텀 재구현 | G2 탈락: 에이전트 6개 묶음. 필요한 것은 2개 관점(무음 실패, 테스트 공백) |
| 10 | 〃 — feature-dev | 〃 | 〃 | 〃 | 3 | 5 | 5 | 5 | 3 | 1 | 24 | 12 | 12 | 일부만 커스텀 재구현 | G2 탈락: 7단계 흐름이 자체 PRD/ADR 파이프라인·Plan 모드와 겹침. 단계 구성만 참고 |
| 11 | 〃 — security-guidance | 〃 | 〃 | 〃 | 3 | 5 | 5 | 3 | 2 | 3 | 24 | 16 | 8 | 일부만 커스텀 재구현 | 매 턴 종료 시 LLM에 diff 전송(토큰 비용), Python 3.8+ 필요. 정규식 경고 훅만 자체 제작 |
| 12 | 〃 — hookify | 〃 | 〃 | 〃 | 2 | 5 | 5 | 4 | 3 | 2 | 21 | 13 | 8 | 제외 | Python 필요. settings.json 훅 직접 작성으로 대체 |
| 13 | 〃 — typescript-lsp, claude-md-management, playground 등 | 〃 | 〃 | 〃 | – | – | – | – | – | – | – | – | – | 미평가 | 본문 미열람 [미확인]. typescript-lsp는 구현 단계에서 재조사 |

### 2.2 커뮤니티 하네스

| # | 후보 | URL | 유지 상태 | 라이선스 | F | T | L | S | C | O | B | K | N | 판정 | 사유 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 14 | obra/superpowers | github.com/obra/superpowers | 별 332,350 / 2026-11-28 | MIT | 4 | 5 | 5 | 3 | 2 | 2 | 27 | 18 | 9 | 일부만 커스텀 재구현 | G1·G2 탈락: SessionStart 훅이 "스킬 반드시 사용" 강제문을 시작·clear·compact마다 주입, 텔레메트리(옵트아웃) 존재. TDD·디버깅·완료 전 검증 아이디어만 차용 |
| 15 | wshobson/agents | github.com/wshobson/agents | 별 43,198 / 2026-12-02 | MIT | 3 | 4 | 5 | 3 | 3 | 3 | 22 | 14 | 8 | 일부만 커스텀 재구현 | 플러그인 93·에이전트 199 규모. 게임 플러그인 없음. 에이전트 정의 문체만 참고 |
| 16 | VoltAgent/awesome-claude-code-subagents | github.com/VoltAgent/awesome-claude-code-subagents | 별 26,908 / 2026-11-02 | MIT | 3 | 4 | 5 | 3 | 4 | 3 | 22 | 12 | 10 | 일부만 커스텀 재구현 | G1 탈락: 관리자가 "보안·정확성 감사 안 함" 명시. game-developer 등 정의는 읽고 자체 작성 |
| 17 | BMAD-METHOD | github.com/bmad-code-org/BMAD-METHOD | 별 56,141 / 2026-12-04 | README는 MIT, API는 NOASSERTION, 상표 있음 | 3 | 4 | 3 | 2 | 1 | 2 | 20 | 23 | −3 | **제외(연결 금지)** | npx 설치기·Node 22+·uv 필요, `_bmad/` 대량 설치, 자체 조직 구조와 충돌 |
| 18 | github/spec-kit | github.com/github/spec-kit | 별 153,708 / 2026-12-03 | MIT | 3 | 5 | 5 | 3 | 3 | 2 | 24 | 16 | 8 | 일부만 커스텀 재구현 | uv로 CLI 설치 필요, 네트워크 동작 문서 불명확. "헌법 → 명세 → 계획 → 작업" 문서 흐름만 PRD/ADR 팀에 차용 |
| 19 | ruvnet/ruflo (구 claude-flow) | github.com/ruvnet/ruflo | 별 82,833 / 2026-12-03 | MIT | 2 | 3 | 5 | 1 | 0 | 1 | 17 | 30 | −13 | **제외(연결 금지)** | curl\|bash 설치, 데몬·MCP·훅 27개·에이전트 98개·벡터 DB 설치. 범위 과대 |
| 20 | SuperClaude_Framework | github.com/SuperClaude-Org/SuperClaude_Framework | 별 23,982 / 2026-12-03 | MIT | 2 | 4 | 5 | 3 | 1 | 1 | 19 | 22 | −3 | **제외(연결 금지)** | 명령 30·에이전트 20·모드 7 설치, 외부 MCP 9종 권장. 중복 과다 |
| 21 | Donchitos/Claude-Code-Game-Studios | github.com/Donchitos/Claude-Code-Game-Studios | 별 41,905 / 2026-11-09 | MIT | 4 | 4 | 5 | 2 | 1 | 2 | 25 | 23 | 2 | 일부만 커스텀 재구현 (**연결 금지**) | G1·G2 탈락: 훅 스크립트 18개(bash), `update-check.sh`가 세션 시작 시 api.github.com 호출. 에이전트 49·스킬 75 묶음. 조직도·경로별 규칙·산출물 검증 훅 아이디어만 차용 |
| 22 | gamedev-skills/awesome-gamedev-agent-skills | github.com/gamedev-skills/awesome-gamedev-agent-skills | 별 13,111 / 2026-11-30 | Apache-2.0 | 3 | 3 | 5 | 3 | 3 | 4 | 20 | 12 | 8 | 일부만 커스텀 재구현 (보류) | 개인 관리자, 스킬 79개+라우터. 개별 스킬 본문 미열람. 엔진 ADR 뒤 해당 엔진 스킬만 읽고 재작성 |
| 23 | pixijs/pixijs-skills | github.com/pixijs/pixijs-skills | 별 397 / 2026-11-12 | MIT | 3 | 4 | 5 | 4 | 3 | 4 | 22 | 9 | 13 | **조건부 채택** | PixiJS 공식 조직. 스킬 2개(pixijs, pixijs-3d), 마크다운. 엔진 ADR이 PixiJS v8일 때만 `pixijs` 폴더만 복사 |
| 24 | flutter/agent-plugins (flutter/skills에서 이동) | github.com/flutter/agent-plugins | 별 3,233 / 2026-12-03 | BSD-3-Clause | 2 | 5 | 5 | 3 | 3 | 4 | 21 | 12 | 9 | 보류 | 본문 미열람 [미확인]. 엔진 ADR이 Flutter/Flame일 때만 재조사 |
| 25 | callstackincubator/agent-skills (React Native) | github.com/callstackincubator/agent-skills | 별 1,726 / 2026-10-08 | MIT | 1 | 4 | 5 | 3 | 3 | 4 | 16 | 12 | 4 | 제외 | 퍼즐 게임에 RN 선택 가능성 낮음. 선택 시 재평가 |
| 26 | Yakoub-ai/phaser4-gamedev | github.com/Yakoub-ai/phaser4-gamedev | 별 32 / 2026-11-21 | 없음(null) | 2 | 1 | 0 | 3 | 3 | 4 | 8 | 12 | −4 | **제외(연결 금지)** | 라이선스 없음, 신뢰 근거 부족 |
| 27 | phaserjs/phaser-game-agent | github.com/phaserjs/phaser-game-agent | 별 10 / 2026-07-01 | MIT | – | – | – | – | – | – | – | – | – | 미평가 | 본문 미열람 [미확인] |
| 28 | @capgo/capgo-skills (Capacitor) | [미확인] | [미확인] | [미확인] | – | – | – | – | – | – | – | – | – | 미평가 | 검색 요약에서만 확인. 제3자 회사 제작 |

### 2.3 MCP 서버

| # | 후보 | URL | 유지 상태 | 라이선스 | F | T | L | S | C | O | B | K | N | 판정 | 사유 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 29 | context7 | github.com/upstash/context7 | 별 65,851 / 2026-12-03 | MIT | 3 | 4 | 5 | 3 | 4 | 2 | 22 | 14 | 8 | 제외 (네이티브로 대체) | 원격 서버로 질의 전송, 문서는 커뮤니티 기여(정확성·보안 무보증 명시). WebFetch로 공식 문서 직접 열람이 대체재 |
| 30 | Playwright MCP | github.com/microsoft/playwright-mcp | 별 40,490 / 2026-12-01 | Apache-2.0 | 3 | 5 | 5 | 4 | 1 | 1 | 24 | 19 | 5 | 제외 | 기본 도구 약 25개(전체 약 72개). README가 코딩 에이전트에는 CLI+스킬이 토큰 효율적이라고 명시. 내장 브라우저 패널과 중복 |
| 31 | chrome-devtools-mcp | github.com/ChromeDevTools/chrome-devtools-mcp | 별 60,394 / 2026-12-03 | Apache-2.0 | 2 | 5 | 5 | 2 | 2 | 1 | 21 | 23 | −2 | **제외(연결 금지)** | 사용 통계 수집 기본 켜짐, 성능 도구가 URL을 Google CrUX로 전송(둘 다 플래그로 끔). 내장 브라우저와 중복 |
| 32 | GitHub MCP | github.com/github/github-mcp-server | 별 34,948 / 2026-12-03 | MIT | 2 | 5 | 5 | 3 | 2 | 1 | 21 | 20 | 1 | 제외 | PAT/OAuth 토큰 필요. git·gh CLI로 충분. 현재 프로젝트는 git 저장소도 아님 |
| 33 | 참조 서버 (filesystem / memory / sequential-thinking) | github.com/modelcontextprotocol/servers | 별 92,506 / 2026-11-30 | MIT→Apache-2.0 전환 중 | 1 | 3 | 4 | 3 | 3 | 0 | 13 | 20 | −7 | 제외 | 저장소가 "교육용 참조 구현, 운영용 아님" 명시. Read/Write/자동 메모리/확장 사고와 완전 중복 |
| 34 | Figma MCP, 이미지 생성 MCP | – | – | – | – | – | – | – | – | – | – | – | – | 범위 밖 | 유료 전제(G3). 평가하지 않음. Figma 무료 한도는 [미확인] |

### 2.4 무거움/가벼움 분류

| 분류 | 후보 | 근거 |
|---|---|---|
| 무거움 (상시 로드·훅 주입) | superpowers | SessionStart 훅이 using-superpowers 전문(약 450~500단어) 주입 + 스킬 16개 설명 상시 [확인] |
| 무거움 | ruflo | 에이전트 98·명령 60+·스킬 30·훅 27·데몬·MCP [확인] |
| 무거움 | SuperClaude | 명령 30·에이전트 20·모드 7 [확인] |
| 무거움 | BMAD | 설치기가 `_bmad/` 생성, 코어 에이전트 상시 포함 [확인]. 파일 수는 [미확인] |
| 무거움 | Claude-Code-Game-Studios | 에이전트 49·스킬 75·규칙 14·훅 스크립트 18 [확인] |
| 중간 | wshobson/agents, awesome-gamedev-agent-skills, spec-kit | 개별 설치 가능하나 묶음 단위가 큼 [확인] |
| 가벼움 | anthropics/skills 개별 스킬, pixijs-skills, VoltAgent 단일 md | 폴더/파일 단위 복사, 호출 시 로드 [확인] |

---

## 3. Claude Code 공식 구조 확인 사항

출처: code.claude.com/docs (skills, sub-agents, hooks, memory, plugins-reference, output-styles) [확인]

| 구성 | 위치 | 핵심 사실 |
|---|---|---|
| 프로젝트 스킬 | `.claude/skills/<이름>/SKILL.md` | frontmatter 전부 선택. `description` 권장 |
| 개인 스킬 | `~/.claude/skills/<이름>/SKILL.md` | 이름 충돌 시 개인이 프로젝트보다 우선 |
| 스킬 로드 | – | 설명만 상시 로드, 본문은 호출 시 로드 |
| 스킬 설명 한도 | – | `description`+`when_to_use` 합쳐 1,536자에서 잘림 |
| 스킬 본문 권장 | – | SKILL.md 500줄 미만. 보조 파일은 필요 시 로드 |
| 스킬 주요 필드 | – | `disable-model-invocation`(설명도 컨텍스트에서 제거), `user-invocable`, `allowed-tools`, `context: fork`, `agent`, `paths`, `hooks`, `model`, `effort` |
| 서브에이전트 | `.claude/agents/*.md` (프로젝트), `~/.claude/agents/` (개인) | 프로젝트가 개인보다 우선. 하위 폴더 허용. 식별은 `name` |
| 서브에이전트 필드 | – | 필수는 `name`, `description`. 선택: `tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `skills`, `mcpServers`, `hooks`, `memory`, `omitClaudeMd`, `effort`, `isolation`, `color` 등 |
| 스킬 사전 로드 | 에이전트 `skills:` | 나열한 스킬 전문이 시작 시 주입됨(최대 32개) |
| 서브에이전트 중첩 | – | 기본 3단계까지. `Agent` 도구를 빼면 하위 생성 불가 |
| 규칙 | `CLAUDE.md`, `.claude/CLAUDE.md`, `.claude/rules/*.md` | CLAUDE.md는 파일당 200줄 미만 권장. `@경로` import는 컨텍스트 절약 안 됨 |
| 경로 한정 규칙 | `.claude/rules/*.md`의 `paths:` | 해당 파일을 다룰 때만 로드 |
| 훅 설정 위치 | `.claude/settings.json`, `.claude/settings.local.json`, `~/.claude/settings.json`, 플러그인 `hooks/hooks.json`, 스킬·에이전트 frontmatter | – |
| 훅 종류 | – | `command`, `http`, `mcp_tool`, `prompt`, `agent`(실험) |
| 훅 종료 코드 | – | 0 = 성공, 2 = 차단(PreToolUse는 도구 호출 차단), 그 외 = 비차단 오류 |
| 훅 주의 | – | `if` 필터는 최선 노력. 강제 차단은 권한 시스템 사용 권고 |
| 플러그인 구조 | `.claude-plugin/plugin.json` + 루트의 `skills/`, `agents/`, `hooks/hooks.json`, `.mcp.json`, `output-styles/`, `bin/` | 매니페스트는 선택. 플러그인 루트의 CLAUDE.md는 로드되지 않음 |
| 플러그인 등록 | `/plugin marketplace add <저장소>` → `/plugin install <이름>@<마켓>` | 공식 디렉터리 경고: 설치 전 신뢰 확인, Anthropic이 내용 통제·검증 안 함 |
| 출력 스타일 | `.claude/output-styles/`, `~/.claude/output-styles/` | 데스크톱 앱은 설정 파일의 `outputStyle` 필드로 지정. 서브에이전트에는 적용 안 됨(fork 제외) |

설계 시사점
- 팀원별 하네스 = 에이전트 정의 1개 + `skills:` 사전 로드 목록 + `tools` 허용 목록.
- 팀별 하네스 = 경로 한정 규칙(`paths:`) + 팀 스킬. 상시 로드 없음.
- 회사 공통 = 짧은 CLAUDE.md + 설정 파일의 권한·훅.
- 플러그인으로 묶을 필요 없음(1인 개발, 단일 프로젝트). 프로젝트 `.claude/`로 충분.

---

## 4. 계층별 추천 구성

### 4.1 회사 공통 (상시 로드는 여기만)

| 구성 | 내용 | 출처 | 로드 |
|---|---|---|---|
| 규칙 | `CLAUDE.md` 80줄 이내: 조직도 요약, 산출물 폴더 지도, 보고 문체, 무료 도구 원칙, 설치·연결 금지 원칙, 온디맨드 스킬 색인 | 커스텀 | 상시 |
| 규칙 | `.claude/rules/security.md` (paths 없음): 외부 코드 실행·자격증명·네트워크 금지 목록 | 커스텀 | 상시 |
| 권한 | `.claude/settings.json`의 `permissions.deny`: 전역 설치, 원격 스크립트 실행, 비밀 파일 읽기 | 커스텀 | 상시(토큰 0) |
| 훅 | PreToolUse(Bash/PowerShell) 위험 명령 차단 스크립트 | 커스텀 (security-guidance 1계층 아이디어) | 토큰 0 |
| 훅 | PostToolUse(Write\|Edit) 산출물 머리말 검사 | 커스텀 (Game-Studios 아이디어) | 토큰 0 |
| 훅 | SubagentStop 산출물 존재·형식 검사 | 커스텀 | 토큰 0 |
| 스킬 | `handoff-packet`, `decision-record`, `review-request` | 커스텀 | 호출 시 |
| 스킬 | skill-creator | 내장본 | 호출 시 |
| 에이전트 | 없음 (공통 에이전트 두지 않음) | – | – |
| MCP | 없음 | – | – |

### 4.2 팀별

| 팀 | 규칙 (경로 한정) | 스킬 | 훅 | MCP | 출처 |
|---|---|---|---|---|---|
| 아이디어/전략 | `rules/strategy.md` → `docs/10_strategy/**` | `concept-brief`, `competitor-scan`(WebSearch 사용) | 없음 | 없음 | 커스텀 |
| 사업성 | `rules/business.md` → `docs/20_business/**` | `unit-economics-sheet`, `store-fee-check` | 없음 | 없음 | 커스텀 |
| 법무 | `rules/legal.md` → `docs/30_legal/**` | `license-ledger`(자산·폰트·라이브러리 라이선스 대장), `store-policy-check` | PostToolUse: `assets/` 추가 시 대장 누락 경고 | 없음 | 커스텀 |
| 아트 디자인 | `rules/art.md` → `design/art/**`, `assets/**` | **algorithmic-art**(채택), `svg-asset`, `pixel-procgen`, `palette-tokens` | 없음 | 없음 | 채택 1 + 커스텀 3 |
| UI/UX | `rules/uiux.md` → `design/ui/**` | **frontend-design**(채택), `html-mockup`, `design-tokens`, `a11y-check` | 없음 | 없음 | 채택 1 + 커스텀 3 |
| 엔지니어링 설계 | `rules/engineering.md` → `src/**`, `docs/50_engineering/**` | `tdd-loop`, `systematic-debug`, `verify-before-done`, `e2e-smoke`; 조건부 **pixijs**(ADR 후) | PostToolUse: 편집 후 린트·타입체크(구현 단계부터) | 없음 | 커스텀 4 (superpowers·webapp-testing 아이디어) + 조건부 채택 1 |
| PRD/ADR 문서 | `rules/docs.md` → `docs/60_prd/**`, `docs/70_adr/**` | `prd-template`, `adr-template`, `spec-to-tasks` | PostToolUse: 필수 절 누락 검사 | 없음 | 커스텀 (spec-kit·feature-dev 아이디어) |
| 검수(QA) | `rules/review.md` → `docs/90_review/**` | `review-rubric`, `vote-tally` | SubagentStop: 점수표 JSON 형식 검사 | 없음 | 커스텀 (code-review·pr-review-toolkit·llm-council 아이디어) |

- 폴더 번호는 제안값. 기존 `docs/00_foundation`에 맞춘 것.
- 팀 규칙은 전부 `paths:` 지정 → 해당 폴더 작업 때만 로드.

### 4.3 팀원별 (에이전트 정의 `.claude/agents/<팀>/<이름>.md`)

공통 원칙
- `description` 1~2문장(상시 로드되는 유일한 부분).
- `tools` 허용 목록 최소화. 하위 에이전트 생성이 필요 없는 역할은 `Agent` 제외.
- `skills:`에 그 역할 전용 스킬 1~3개만 사전 로드.
- `mcpServers` 없음. `model`은 역할 난이도에 따라 지정.

| 팀 | 팀원(에이전트) | tools | 사전 로드 스킬 | 비고 |
|---|---|---|---|---|
| 전략 | strategy-lead | Read, Write, Grep, Glob, WebSearch, WebFetch | concept-brief | – |
| 전략 | market-researcher | Read, Write, WebSearch, WebFetch | competitor-scan | – |
| 사업성 | biz-analyst | Read, Write, WebSearch, WebFetch | unit-economics-sheet | – |
| 사업성 | monetization-planner | Read, Write | store-fee-check | – |
| 법무 | license-auditor | Read, Grep, Glob, Write, WebFetch | license-ledger | 자산 반입 전 필수 통과 |
| 법무 | policy-checker | Read, Write, WebFetch | store-policy-check | 법률 자문 아님 명시 |
| 아트 | art-director | Read, Write, Glob | palette-tokens | – |
| 아트 | svg-artist | Read, Write, Edit | svg-asset | – |
| 아트 | procgen-artist | Read, Write, Edit, Bash | algorithmic-art, pixel-procgen | – |
| UI/UX | ux-designer | Read, Write | html-mockup | – |
| UI/UX | ui-builder | Read, Write, Edit | frontend-design, design-tokens | – |
| UI/UX | a11y-reviewer | Read, Grep, Glob | a11y-check | 읽기 전용 |
| 엔지니어링 | tech-architect | Read, Write, Grep, Glob, WebFetch | adr-template | 엔진 선택 ADR 담당 |
| 엔지니어링 | gameplay-engineer | Read, Write, Edit, Bash, Grep, Glob | tdd-loop, verify-before-done | 구현 단계부터 |
| 엔지니어링 | platform-engineer | Read, Write, Edit, Bash, Grep, Glob | e2e-smoke | 웹·스토어 빌드 |
| 문서 | prd-writer | Read, Write, Edit, Grep, Glob | prd-template | – |
| 문서 | adr-writer | Read, Write, Edit, Grep, Glob | adr-template | – |
| 검수 | reviewer-1 요구사항 적합 | Read, Grep, Glob | review-rubric | 5명 모두 읽기 전용 |
| 검수 | reviewer-2 사용자 경험 | Read, Grep, Glob | review-rubric | 〃 |
| 검수 | reviewer-3 기술 실현성 | Read, Grep, Glob | review-rubric | 〃 |
| 검수 | reviewer-4 법무·라이선스·보안 | Read, Grep, Glob | review-rubric | 〃 |
| 검수 | reviewer-5 반대 심문(결함 찾기 전담) | Read, Grep, Glob | review-rubric | 〃 |

- 팀원 구성·인원은 제안값. 조직 확정 문서가 우선.
- 집계(`vote-tally`)는 에이전트가 아니라 주 세션이 스킬로 수행(검수자끼리 서로의 점수를 보지 않게).

### 4.4 상시 로드 예산

| 항목 | 상시 로드량 |
|---|---|
| CLAUDE.md | 80줄 이내 |
| 상시 규칙 | security.md 1개(30줄 이내) |
| 스킬 설명 | 약 25개 × 1~2문장 |
| 에이전트 설명 | 약 22개 × 1~2문장 |
| 훅·권한 | 0 (하네스가 실행, 컨텍스트 미사용) |
| MCP 도구 스키마 | 0 |

---

## 5. 무료 자산 제작 경로

| 경로 | 용도 | 라이선스/조건 | 상업 게임 사용 | 표기 |
|---|---|---|---|---|
| 손으로 쓴 SVG | 아이콘, 블록, 로고, UI 부품 | 자체 저작물 | 가능 | – |
| HTML/CSS/Canvas 프로토타입 | 화면 목업, 인터랙션 시안 | 자체 저작물. 내장 브라우저로 확인 | 가능 | – |
| 절차적 픽셀아트(시드 고정 Canvas 스크립트) | 타일, 파티클, 배경 | 자체 저작물 | 가능 | – |
| p5.js (algorithmic-art 스킬이 cdnjs 1.7.0 사용) | 시안용 생성 아트 | p5.js 라이선스 | 시안 전용 권장. 출시물 포함 전 확인 필요 | 스킬의 CDN 사용 [확인], p5.js 라이선스 [미확인] |
| Kenney 자산 | 스프라이트, UI 팩, 효과음 | CC0. 출처 표기 의무 없음 | 가능 | [확인] kenney.nl/support |
| SIL OFL 폰트 | UI·로고 글꼴 | 앱·게임 번들 가능, 폰트 단독 판매 금지, 재배포 시 저작권·라이선스 문서 포함, 수정본은 예약 이름 사용 금지 | 가능 | [확인] openfontlicense.org FAQ |
| Google Fonts | 폰트 공급처 | OFL/Apache/UFL 혼재 | 폰트별 확인 | [미확인] (FAQ 리다이렉트로 미열람) |
| 한글 폰트(Pretendard, Noto Sans KR 등) | 한글 UI | OFL로 알려짐 | 폰트별 확인 | [미확인] |
| jsfxr | 8비트 효과음 생성 | 코드: Unlicense. 생성음 소유권 문구 없음 | 코드 사용 가능. 생성음 권리는 문서 없음 | 코드 [확인], 생성음 [미확인] |
| Web Audio API 직접 합성 | 효과음, 간단한 음악 | 브라우저 표준, 자체 저작물 | 가능 | – |
| LottieFiles 무료 애니메이션 | UI 애니메이션 | Lottie Simple License: 상업 사용·수정·배포 가능, 표기 권장(의무 아님), 경쟁 서비스 구축용 수집 금지 | 가능 | [확인] lottiefiles.com/page/license. 런타임 라이선스 [미확인] |
| Rive | 벡터 애니메이션 | 무료 플랜 내보내기에 Rive 스플래시 포함. 유료 최저 월 9달러/좌석. 런타임 MIT | 출시물에는 부적합(스플래시) → **제외** | [확인] rive.app/pricing |
| game-icons.net | 게임 아이콘 | CC BY(일부 퍼블릭 도메인). 저작자 표기 필수 | 가능(크레딧 화면 필요) | [확인] FAQ. 버전 3.0 여부 [미확인] |
| Lucide | UI 아이콘 | API상 NOASSERTION | 확인 후 사용 | [미확인] (ISC로 알려짐) |
| Open Props | CSS 토큰 참고 | MIT (별 5,593 / 2026-10-11) | 가능 | [확인] API |
| Style Dictionary | 디자인 토큰 변환기 참고 | Apache-2.0 (별 4,925 / 2026-11-03) | 가능. 초기에는 JSON 토큰 자체 작성으로 충분 | [확인] API |
| Phaser | 게임 엔진 후보 | MIT (별 40,941 / 2026-12-04) | 가능 | [확인] API |
| PixiJS | 렌더러 후보 | MIT (별 49,014 / 2026-12-01) | 가능 | [확인] API |
| OpenGameArt | 보조 자산 | 자산마다 다름(CC0/CC BY/GPL 등) | 자산별 확인 | [미확인] |

운용 규칙(제안)
- 자산은 CC0·자체 제작 우선. CC BY는 크레딧 대장 등록 후 사용.
- 반입 전 `license-ledger`에 출처 URL·라이선스·취득일 기록.
- 출처 미지정 폰트 다운로드 금지(canvas-design의 해당 지시는 따르지 않음).

---

## 6. 검수/합의 패턴

### 6.1 참고한 공개 사례

| 사례 | 구조 | 차용점 | 표기 |
|---|---|---|---|
| 공식 code-review 플러그인 (README) | 병렬 에이전트 4개, 신뢰도 0~100 중 80 이상만 보고 | 임계값 필터 | [확인] |
| 공식 code-review 플러그인 (명령 파일) | Haiku 2 + Sonnet 3 + Opus 2 → 검증 에이전트. 수치 기준 없음, "검증 통과분만 유지" | 발견 → 별도 검증 2단계 | [확인]. README와 명령 파일 내용이 서로 다름 |
| 공식 pr-review-toolkit | 역할별 에이전트 6개. 일부 1~10점, 일부 0~100점 | 관점별 전문 검수자 | [확인] |
| karpathy/llm-council | 여러 모델 답변 → 익명 상호 순위 → 의장 모델이 종합 | 익명화, 단계 분리 | [확인: 저장소 메타(별 27,256 / 2025-11-22 / 라이선스 없음)]. 구조 설명은 검색 요약 [미확인] |
| 다중 에이전트 토론 연구 (arXiv 2509.05396, 2606.29270, 2610.35930 등) | 토론이 불일치를 줄이고 같은 오류에 수렴. 다수결은 오류 독립성 전제 | 아래 함정 목록 | [미확인] (검색 요약만, 논문 본문 미열람) |

- llm-council은 유료 다중 모델 API 전제 + 라이선스 없음 → 제외. 아이디어만 사용.

### 6.2 알려진 함정

| 함정 | 설명 | 대응 |
|---|---|---|
| 동조 편향 | 같은 모델 5명은 오류가 상관됨. 5표가 실질 1~2표일 수 있음 | 검수자별 관점·평가표를 다르게, 1명은 반대 심문 전담 |
| 토론 수렴 | 서로의 의견을 보면 소수 정답이 묻힘 | 1차 채점은 완전 독립. 상호 열람 금지 |
| 작성자 호의 | 작성 팀·의도를 알면 관대해짐 | 작성 팀명·자기평가를 가린 산출물만 전달 |
| 근거 없는 점수 | 숫자만 내고 이유 없음 | 점수마다 파일·줄 근거 필수. 근거 없으면 무효표 |
| 평균의 함정 | 치명 결함 1건이 평균에 묻힘 | 중앙값 사용 + 치명 결함 1건이면 점수와 무관하게 반려 |
| 비용 | 산출물마다 5회 전체 열람 | 관문 문서만 5인, 일반 문서는 2인. 형식 검사는 훅으로 선처리 |
| 자기 검수 | 만든 에이전트가 자기 결과를 검수 | 검수자는 읽기 전용, 작성 권한 없음 |

### 6.3 5인 검수 절차(제안)

- 1단계: 훅으로 형식·필수 절·라이선스 대장 검사. 실패 시 검수 미개시.
- 2단계: 검수자 5명 병렬·독립 채점(0~10, 항목별 근거 포함, JSON).
- 3단계: 주 세션이 `vote-tally`로 집계. 통과 = 7점 이상이 3명 이상 그리고 치명 결함 0건. 수치는 제안값.
- 4단계: 소수 의견 원문 보존. 최고·최저 차 4점 이상이면 소유자에게 올림.
- 5단계: 재검수는 최대 2회. 이후 소유자 결정.

---

## 7. 보안 점검 결과

### 7.1 채택 후보

| 후보 | 실제로 읽은 것 | 확인 결과 | 읽지 못한 것 |
|---|---|---|---|
| frontend-design | `SKILL.md` 원본, `LICENSE.txt` 원본 | 스크립트·URL·원격 가져오기·자격증명 지시 없음. Apache-2.0 | 없음(스킬이 두 파일로 구성되는지는 폴더 목록 미확인) |
| algorithmic-art | `SKILL.md` 원본 | 번들 스크립트 없음. 외부 URL은 cdnjs p5.js 1.7.0 하나. "오랜 시간 다듬은 작품처럼" 표현 유도 문구 있음(해롭지 않으나 과장) | `templates/viewer.html`, `templates/generator_template.js` |
| skill-creator (내장본) | 저장소판 `SKILL.md` 원본 | 악성 지시 없음. 스크립트가 `claude -p` 하위 프로세스 실행, 로컬 리뷰 서버 기동, `~/Downloads` 읽기, `/tmp` 쓰기, macOS `open` 사용 | `scripts/*.py`, `eval-viewer/*`. 세션 내장본과 저장소판의 동일성 |
| pixijs-skills (조건부) | 저장소 페이지, `skills/pixijs/SKILL.md` 원본 | 스크립트 없음. 런타임에 `pixijs.download`(공식 문서 호스트)에서 API 페이지를 가져오라고 지시. `npx tsc`, `npm create pixi.js` 언급 | 참조 가이드 파일들, `pixijs-3d`, `examples/` |

채택 시 조건
- 플러그인 설치가 아니라 해당 스킬 폴더만 `.claude/skills/`로 복사.
- 복사 전에 소유자가 원본 파일을 직접 열람(8장 한계 때문).
- algorithmic-art: p5.js는 고정 버전 URL 유지 또는 로컬 사본. 템플릿 2개는 복사 전 열람.
- skill-creator: 평가 스크립트(run_loop, run_eval)는 쓰지 않고 작성 지침만 사용.
- pixijs: 런타임 문서 가져오기는 `pixijs.download` 도메인만 허용.

### 7.2 미채택 후보에서 확인한 위험 신호

| 후보 | 읽은 것 | 확인된 사실 |
|---|---|---|
| webapp-testing | `SKILL.md`, `scripts/with_server.py` | 서버 명령을 `shell=True`로 실행. 네트워크는 localhost 포트 확인뿐. SKILL.md에 스크립트 소스를 읽지 말라는 지시 |
| canvas-design | `SKILL.md` | 폰트를 필요 시 다운로드하라고 지시(출처 미지정). 폰트 라이선스 언급 없음 |
| superpowers | `hooks/hooks.json`, `hooks/session-start`, `skills/using-superpowers/SKILL.md`, README | 훅 스크립트 자체는 네트워크·자격증명 접근 없음. 시작·clear·compact마다 강제문 주입. README에 브레인스토밍 시각 도구가 제작사 사이트에서 로고를 불러온다는 설명과 텔레메트리 끄기 변수(`SUPERPOWERS_DISABLE_TELEMETRY`) 존재 |
| Claude-Code-Game-Studios | README, `.claude/hooks/update-check.sh` | 세션 시작 시 백그라운드로 api.github.com 릴리스 조회(하루 1회 캐시, 설정으로 끔). 프로젝트 데이터 전송 없음 |
| chrome-devtools-mcp | README | 사용 통계 기본 수집(`--no-usage-statistics`로 끔), CrUX로 URL 전송(`--no-performance-crux`로 끔) |
| context7 | README | 원격 서버 방식, 문서는 커뮤니티 기여이며 정확성·보안 무보증 명시. Upstash로 가는 데이터 범위는 문서에 없음 |
| VoltAgent | README | "어떤 서브에이전트도 보안·정확성을 감사·보증하지 않음" 명시. 설치 스크립트 `install-agents.sh` 존재 |
| ruflo | README | curl\|bash 설치 경로, 데몬, MCP, 훅 27개 |
| security-guidance | README | 매 턴 종료 시 diff를 모델로 전송, `~/.claude/security/log.txt` 기록 |
| code-review | README, `commands/code-review.md` | 네트워크는 gh CLI뿐. "도구 테스트하지 말 것" 문구 있음 |

- 프롬프트 주입으로 볼 문구(사용자 지시 무시, 자격증명 요구, 외부 전송 지시)는 읽은 파일 범위에서 발견하지 못함.
- 가장 강한 행동 강제문은 superpowers의 using-superpowers("스킬이 해당되면 반드시 사용"). 악성은 아니나 자체 하네스 계층과 충돌.

---

## 8. 커스텀 제작 목록

### 8.1 규칙·설정

| 이름 | 종류 | 한 줄 사양 |
|---|---|---|
| CLAUDE.md | 규칙 | 조직도·폴더 지도·보고 문체·무료 도구 원칙·스킬 색인을 80줄 이내로 기술 |
| rules/security.md | 규칙 | 설치·원격 실행·비밀 파일·외부 전송 금지와 예외 승인 절차 |
| rules/<팀>.md × 8 | 규칙 | `paths:`로 팀 폴더에만 적용되는 산출물 형식·완료 조건 |
| settings.json 권한 | 설정 | 전역 설치, 원격 스크립트 파이프, `.env`·자격증명 경로 읽기를 deny |

### 8.2 훅 (PowerShell 스크립트, 네트워크 없음)

| 이름 | 이벤트 | 한 줄 사양 |
|---|---|---|
| guard-command | PreToolUse (Bash, PowerShell) | 원격 스크립트 실행·전역 설치·재귀 삭제 패턴이면 종료 코드 2로 차단 |
| check-doc-header | PostToolUse (Write\|Edit) | `docs/**` 문서에 결론 3줄·작성 팀·상태 머리말이 없으면 경고 |
| check-asset-ledger | PostToolUse (Write) | `assets/**`에 파일이 생겼는데 라이선스 대장에 없으면 경고 |
| check-review-json | SubagentStop | 검수자 출력이 점수표 JSON 형식이 아니면 재작성 요구 |
| lint-typecheck | PostToolUse (Write\|Edit) | 구현 단계부터 `src/**` 편집 후 린트·타입체크 실행 |

### 8.3 스킬

| 이름 | 팀 | 한 줄 사양 | 아이디어 출처 |
|---|---|---|---|
| handoff-packet | 공통 | 팀 간 인계 문서(목적·입력·결정 필요 사항·미확인)를 고정 양식으로 작성 | 자체 |
| decision-record | 공통 | 결정 1건을 배경·선택지·결정·영향 4절로 기록 | 자체 |
| review-request | 공통 | 작성 팀 정보를 가린 검수 의뢰 묶음 생성 | llm-council(익명화) |
| concept-brief | 전략 | 게임 콘셉트를 핵심 재미·대상·차별점 1쪽으로 정리 | 자체 |
| competitor-scan | 전략 | 경쟁작 조사 표(출처 URL·확인 여부 포함) 작성 | 자체 |
| unit-economics-sheet | 사업성 | 수익·비용 가정과 손익분기 계산표 작성 | 자체 |
| store-fee-check | 사업성 | 스토어 수수료·등록비를 공식 페이지에서 확인해 기록 | 자체 |
| license-ledger | 법무 | 자산·폰트·라이브러리의 출처·라이선스·표기 의무 대장 관리 | 자체 |
| store-policy-check | 법무 | 스토어 정책 점검표(연령 등급, 결제, 개인정보) 작성 | 자체 |
| svg-asset | 아트 | 격자·팔레트 토큰을 지킨 SVG 자산 작성 규칙과 점검표 | canvas-design(철학→제작 2단계) |
| pixel-procgen | 아트 | 시드 고정 Canvas 스크립트로 픽셀 타일 생성, 재현 가능 | algorithmic-art |
| palette-tokens | 아트 | 색·간격·모서리 토큰을 JSON 하나로 정의 | Open Props, Style Dictionary |
| html-mockup | UI/UX | 단일 HTML 파일 화면 목업 작성과 내장 브라우저 확인 절차 | frontend-design 보완 |
| design-tokens | UI/UX | 토큰 JSON을 CSS 변수로 옮기는 규칙 | Style Dictionary |
| a11y-check | UI/UX | 대비·터치 영역·글자 크기 점검표 | 자체 |
| tdd-loop | 엔지니어링 | 실패 테스트 → 최소 구현 → 정리 순서를 강제하는 짧은 절차 | superpowers |
| systematic-debug | 엔지니어링 | 재현 → 원인 가설 → 검증 → 수정 4단계 | superpowers |
| verify-before-done | 엔지니어링 | 완료 선언 전 실행 증거(명령·출력) 첨부 요구 | superpowers |
| e2e-smoke | 엔지니어링 | 로컬 서버 기동 후 내장 브라우저로 핵심 흐름 확인(관찰 후 조작) | webapp-testing |
| prd-template | 문서 | PRD 고정 목차와 수용 기준 작성 규칙 | spec-kit |
| adr-template | 문서 | ADR 고정 목차(맥락·결정·대안·결과) | 자체 |
| spec-to-tasks | 문서 | PRD를 검증 가능한 작업 목록으로 분해 | spec-kit, feature-dev |
| review-rubric | 검수 | 관점별 0~10 평가표, 근거 필수, 치명 결함 정의, JSON 출력 형식 | pr-review-toolkit |
| vote-tally | 검수 | 5표 집계(중앙값·통과 조건·소수 의견 보존·상신 조건) | code-review, 연구 요약 |

### 8.4 에이전트 정의

| 묶음 | 수 | 한 줄 사양 |
|---|---|---|
| 팀원 에이전트 | 약 17 | 4.3 표대로 `tools` 최소·`skills` 사전 로드·MCP 없음 |
| 검수자 에이전트 | 5 | 읽기 전용, 관점 고정, 서로의 출력 열람 불가, `Agent` 도구 없음 |

- VoltAgent의 game-developer·mobile-app-developer 정의, Game-Studios의 조직도는 읽고 참고만. 복사하지 않음.

---

## 9. 미확인 사항

| # | 항목 | 상태 |
|---|---|---|
| 1 | 각 저장소의 기본 브랜치 최종 커밋일 | `pushed_at`만 확인. 커밋 이력 미열람 |
| 2 | 원본 파일의 숨김 문자·비가시 유니코드 | 요약형 fetch라 검사 불가. 복사 전 소유자 직접 열람 필요 |
| 3 | algorithmic-art 템플릿 2개, skill-creator 스크립트, pixijs 참조 파일 | 미열람 |
| 4 | 세션 내장 skill-creator·docx 등과 저장소판의 동일성 | 미확인 |
| 5 | anthropics/skills 루트 라이선스 | API는 null. README 문구와 frontend-design의 LICENSE.txt만 확인 |
| 6 | BMAD 라이선스 | README는 MIT, API는 NOASSERTION. 설치 파일 수 미확인 |
| 7 | spec-kit의 Claude Code 통합 키·설치 위치·네트워크 동작 | README에서 확인 못 함 |
| 8 | hookify가 등록하는 훅 이벤트 범위 | README에 없음 |
| 9 | wshobson, awesome-gamedev-agent-skills, flutter/agent-plugins, phaser-game-agent, capgo-skills의 개별 파일 | 미열람 |
| 10 | theme-factory 등 anthropics/skills 나머지 스킬, typescript-lsp 등 공식 플러그인 | 미열람 |
| 11 | context7 무료 한도와 전송 데이터 범위 | README에 없음 |
| 12 | GitHub MCP 도구 수·잠금 모드, chrome-devtools-mcp 도구 수 | README 일부만 열람 |
| 13 | Playwright MCP 텔레메트리 | README에 언급 없음 |
| 14 | Google Fonts FAQ, 한글 폰트 라이선스, Lucide 라이선스, p5.js 라이선스, lottie 런타임 라이선스, OpenGameArt | 미열람 |
| 15 | jsfxr 생성음의 권리 문구 | 저장소에 없음 |
| 16 | game-icons.net CC BY 버전 | FAQ에 버전 없음 |
| 17 | 검수 편향 관련 논문 | 검색 요약만. 본문 미열람 |
| 18 | llm-council 구조 상세 | 검색 요약만 |
| 19 | 경로 한정 규칙(`paths:`)이 서브에이전트 안에서도 같은 방식으로 로드되는지 | 문서에서 확인 못 함. 시험 필요 |
| 20 | Windows 10에서 PowerShell 훅 동작(실행 정책 등) | 미시험 |
| 21 | 소유자 PC의 Python·Node 설치 여부 | 미확인(훅을 PowerShell로 제안한 이유) |
| 22 | Figma 무료 한도, 유료 이미지 생성 MCP | 범위 밖, 미조사 |
| 23 | code-review 플러그인 README와 명령 파일의 불일치 원인 | 미확인 |
