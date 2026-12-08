# Cloudflare Code Mode 적용 검토 보고서

> 결론 1: 무료 플랜 = **부분 가능** (핵심 실행부 Dynamic Workers는 Workers Paid 전용 → 실질 **불가**)
> 결론 2: 권장안 = **(c) 자체 로컬 하네스** (Claude Code 기본 기능 + 프로젝트 스크립트로 같은 효과 재현)
> 결론 3: Cloudflare 계정 연결 보류, 외부 오픈소스 "code mode" 래퍼 연결 금지 (아이디어만 재구현)

- 작성일: 2026-12-04
- 조사 방식: 웹 1차 출처 열람 (설치·실행·가입 없음)
- 표기: [확인] = 이번 세션에 출처 원문 열람 / [미확인] = 원문에서 근거 못 찾음 또는 미열람
- 대상 환경: Claude Code 데스크톱 앱, Windows 10, PowerShell + Git Bash, 서브에이전트 다수

## 목차

1. Code Mode 정의와 현재 상태
2. 플랜 요구사항
3. Claude Code 적합성
4. Cloudflare 외 동등 기법
5. 오픈소스 후보 심사
6. 실측 효과
7. 선택지 비교와 점수
8. 권장안 설계
9. 측정 방법
10. 미확인 항목

## 1. Code Mode 정의와 현재 상태

### 1.1 핵심 개념

- MCP 도구를 도구 호출로 직접 노출하지 않고 TypeScript API로 변환 [확인] https://blog.cloudflare.com/code-mode/
- 모델은 그 API를 호출하는 코드를 작성, 에이전트에는 "코드 실행" 도구 1개만 제공 [확인] https://blog.cloudflare.com/code-mode/
- 변환 방식: Agents SDK가 MCP 스키마 → TypeScript 인터페이스 + 문서 주석 생성 [확인] https://blog.cloudflare.com/code-mode/
- 실행 위치: V8 isolate(컨테이너 아님), 코드 조각마다 새 isolate [확인] https://blog.cloudflare.com/code-mode/
- 샌드박스 통신: `fetch()` · `connect()` 차단, MCP 서버 바인딩만 허용 [확인] https://blog.cloudflare.com/code-mode/
- 결과 반환: `console.log()` 출력만 모델에 전달 [확인] https://blog.cloudflare.com/code-mode/
- API 키: 감독자(에이전트 루프)가 보유, 생성 코드는 키 접근 불가 [확인] https://blog.cloudflare.com/code-mode/
- 최초 글의 한계: 전체 API를 컨텍스트에 로드 (동적 탐색은 향후 과제로 언급) [확인] https://blog.cloudflare.com/code-mode/

### 1.2 구성 요소별 상태

| 구성 요소 | 내용 | 상태 | 날짜 | 출처 |
|---|---|---|---|---|
| Code Mode 원문 | Kenton Varda, Sunil Pai 작성 | 공개 | 2025-09-26 | [확인] https://blog.cloudflare.com/code-mode/ |
| Worker Loader (최초) | `env.LOADER.get()` 로 코드 즉석 로드 | 비공개 베타 | 2025-09-26 | [확인] https://blog.cloudflare.com/code-mode/ |
| `@cloudflare/codemode` v0.1.0 | 모듈형 재작성, `Executor` 인터페이스 추가 | Experimental | 2026-02-20 | [확인] https://developers.cloudflare.com/changelog/2026-02-20-codemode-sdk-rewrite |
| Code Mode MCP 서버 | Cloudflare API 전체를 `search()` · `execute()` 2개 도구로 노출 | 사용 가능 | 2026-02-20 | [확인] https://blog.cloudflare.com/code-mode-mcp/ |
| Dynamic Workers (Worker Loader) | Worker가 런타임에 다른 Worker 생성 | 오픈 베타, 유료 사용자 한정 | 2026-03-24 | [확인] https://developers.cloudflare.com/changelog/post/2026-03-24-dynamic-workers-open-beta |
| Dynamic Workers 과금 | 생성 수 과금 시작 | 과금 시행 | 2026-05-26 | [확인] https://developers.cloudflare.com/dynamic-workers/pricing/ |
| Dynamic Workers GA 여부 | 문서에 베타/GA 표기 없음 | [미확인] | - | https://developers.cloudflare.com/dynamic-workers/llms-full.txt |

### 1.3 `@cloudflare/codemode` 패키지

- 저장소: `cloudflare/agents` 의 `packages/codemode`, MIT [확인] https://github.com/cloudflare/agents/tree/main/packages/codemode
- 저장소 지표: 별 6,220개, 최종 푸시 2026-12-04, 보관 아님 [확인] https://api.github.com/repos/cloudflare/agents
- README 경고: "Experimental — may have breaking changes. Use with caution in production." [확인] https://github.com/cloudflare/agents/tree/main/packages/codemode
- 진입점: `/ai`(Vercel AI SDK), `/mcp`, `/tanstack-ai`, `/browser`, `/vite` [확인] https://developers.cloudflare.com/agents/api-reference/codemode/
- 실행기 1: `DynamicWorkerExecutor` — Cloudflare Workers 환경 필수 [확인] https://github.com/cloudflare/agents/tree/main/packages/codemode
- 실행기 2: `IframeSandboxExecutor` — 브라우저 iframe 전용 [확인] https://developers.cloudflare.com/agents/api-reference/codemode/
- Node 실행기: 기본 제공 없음, `Executor` 인터페이스로 직접 구현 필요 [확인] https://github.com/cloudflare/agents/tree/main/packages/codemode
- `codeMcpServer()`: 기존 MCP 서버를 `code` 도구 1개로 감쌈 [확인] https://developers.cloudflare.com/agents/api-reference/codemode/
- `openApiMcpServer()`: OpenAPI 명세를 `search` · `execute` 2개 도구로 노출, 응답 약 6,000토큰 제한 [확인] https://developers.cloudflare.com/agents/api-reference/codemode/
- 기본 네트워크 정책: `globalOutbound: null` = 샌드박스 외부 통신 차단 [확인] https://developers.cloudflare.com/agents/api-reference/codemode/
- 지원 언어: JavaScript 실행만 [확인] https://github.com/cloudflare/agents/tree/main/packages/codemode

### 1.4 Cloudflare API용 Code Mode MCP 서버

- 주소: `https://mcp.cloudflare.com/mcp` [확인] https://blog.cloudflare.com/code-mode-mcp/
- 용도: **Cloudflare 계정 관리 API 호출 전용** (다른 MCP 서버를 감싸는 범용 프록시 아님) [확인] https://blog.cloudflare.com/code-mode-mcp/
- 인증: OAuth 2.1 또는 Cloudflare API 토큰(Bearer) [확인] https://blog.cloudflare.com/code-mode-mcp/
- 실행 위치: Cloudflare 서버 측 Dynamic Worker isolate [확인] https://blog.cloudflare.com/code-mode-mcp/
- 플랜 요구사항: 글에 언급 없음 [미확인] https://blog.cloudflare.com/code-mode-mcp/
- 본 프로젝트 관련성: 낮음 (퍼즐 게임 기획 단계에 Cloudflare API 관리 작업 없음)

## 2. 플랜 요구사항

### 2.1 무료 / 유료 구분

| 구성 요소 | Workers Free | Workers Paid (월 5달러~) | 출처 |
|---|---|---|---|
| Dynamic Workers (Worker Loader) | **불가** | 가능 | [확인] https://developers.cloudflare.com/dynamic-workers/pricing/ |
| Durable Objects | SQLite 백엔드만 가능 | 가능 (KV 백엔드 포함) | [확인] https://developers.cloudflare.com/durable-objects/platform/pricing/ |
| Agents SDK | 명시 문장 없음 | 가능 | [미확인] https://developers.cloudflare.com/agents/platform/limits/ |
| Workers AI | 10,000 뉴런/일 | 10,000 뉴런/일 + 초과 과금 | [확인] https://developers.cloudflare.com/workers-ai/platform/pricing/ |
| Containers / Sandbox SDK | 포함량 없음 (N/A) | 포함 | [확인] https://developers.cloudflare.com/containers/pricing/ |
| Code Mode MCP 서버 (Cloudflare API) | 명시 없음 | 명시 없음 | [미확인] https://blog.cloudflare.com/code-mode-mcp/ |

- 근거 문장: "Dynamic Workers are currently only available on the Workers Paid plan." [확인] https://developers.cloudflare.com/dynamic-workers/pricing/
- 근거 문장: "Dynamic Workers are now in open beta for all paid Workers users." [확인] https://developers.cloudflare.com/changelog/post/2026-03-24-dynamic-workers-open-beta
- Workers Paid 최소 요금: 계정당 월 5달러 [확인] https://developers.cloudflare.com/workers/platform/pricing/
- Dynamic Workers 요금: 월 1,000개 포함, 초과분 개당 0.002달러/일 [확인] https://developers.cloudflare.com/dynamic-workers/pricing/
- Sandbox SDK 요금: Containers 플랫폼 요금 따름 [확인] https://developers.cloudflare.com/sandbox/platform/pricing/
- Agents SDK 무료 사용 추정: Durable Objects 기반 + 무료에서 SQLite DO 허용 → 가능 추정 (명시 문장 없음) [미확인]

### 2.2 무료 플랜 한도

| 항목 | Workers Free | Workers Paid | 출처 |
|---|---:|---:|---|
| 요청 수 | 100,000/일 | 1,000만/월 포함 | [확인] https://developers.cloudflare.com/workers/platform/limits/ |
| 요청당 CPU 시간 | 10 ms | 기본 30초, 최대 5분 | [확인] https://developers.cloudflare.com/workers/platform/limits/ |
| 호출당 서브요청 | 50 | 10,000 | [확인] https://developers.cloudflare.com/workers/platform/limits/ |
| isolate 메모리 | 128 MB | 128 MB | [확인] https://developers.cloudflare.com/workers/platform/limits/ |
| 계정당 Worker 수 | 100 | 500 | [확인] https://developers.cloudflare.com/workers/platform/limits/ |
| DO 요청 | 100,000/일 | 100만/월 포함 | [확인] https://developers.cloudflare.com/workers/platform/pricing/ |
| DO SQLite 쓰기 행 | 100,000/일 | 5,000만/월 포함 | [확인] https://developers.cloudflare.com/workers/platform/pricing/ |
| DO SQLite 저장 | 총 5 GB | 5 GB-월 포함 | [확인] https://developers.cloudflare.com/workers/platform/pricing/ |

### 2.3 계정 없는 로컬 실행

- 2025-09-26 원문: "Dynamic Worker Loading is fully available today when developing locally with Wrangler and `workerd`." [확인] https://blog.cloudflare.com/code-mode/
- 현재 예제: `npm install` → `npm run dev` 로 로컬 실행 (Miniflare가 로컬 `workerd` 구동) [확인] https://developers.cloudflare.com/dynamic-workers/examples/dynamic-workers-starter/
- **보안 경고**: "Miniflare is not a security boundary for untrusted code." [확인] https://developers.cloudflare.com/dynamic-workers/examples/dynamic-workers-starter/
- **보안 경고**: 신뢰 불가 코드는 Miniflare로 내 PC에서 직접 실행 금지, 가상머신 같은 샌드박스 안에서 개발 권고 [확인] https://developers.cloudflare.com/dynamic-workers/examples/dynamic-workers-starter/
- 계정 로그인 없이 `worker_loaders` 바인딩이 로컬 동작하는지: 명시 문장 없음 [미확인]
- 2026-12 현재 wrangler 버전에서 로컬 동작 유지 여부: 실행 검증 안 함 (실행 금지 조건) [미확인]
- 해석: 로컬 실행은 기능 개발용, 격리 보장은 Cloudflare 배포 환경에서만 성립

## 3. Claude Code 적합성

### 3.1 판정

- 판정: **구조 불일치** (본 프로젝트 용도 기준)
- Code Mode 대상: Agents SDK · AI SDK로 **직접 만든 에이전트** [확인] https://developers.cloudflare.com/agents/api-reference/codemode/
- Claude Code: 완성된 에이전트 하네스, 에이전트 루프 교체 불가

### 3.2 유일한 연결 경로와 한계

| 항목 | 내용 | 출처 |
|---|---|---|
| 경로 | `codeMcpServer()` 로 만든 Worker를 배포, `/mcp` 주소를 MCP 클라이언트에 등록 | [확인] https://developers.cloudflare.com/agents/model-context-protocol/guides/build-codemode-mcp-server/ |
| 필요 조건 | Workers 프로젝트, `worker_loaders` 바인딩, `nodejs_compat` 플래그 | [확인] 위와 동일 |
| 유료 여부 | 가이드에 언급 없음, 단 바인딩 자체가 Paid 전용 | [확인] https://developers.cloudflare.com/dynamic-workers/pricing/ |
| 감쌀 수 있는 대상 | 예제는 Worker 내부 `McpServer` 인스턴스만 | [확인] 가이드 동일 |
| 원격 · stdio 상위 서버 감싸기 | 가이드에 설명 없음 | [미확인] 가이드 동일 |
| Claude Code 전용 설정 안내 | 가이드에 없음 | [확인] 가이드 동일 |
| 안정성 | "Code Mode is experimental and may have breaking changes." | [확인] 가이드 동일 |

- 한계 1: 배포형 Worker는 내 PC의 로컬 stdio MCP 서버 · 로컬 파일에 접근 불가 (Worker 내부 인스턴스만 감싸는 구조에서 도출한 해석)
- 한계 2: 감쌀 MCP 서버를 Worker 코드로 다시 작성해야 함 → 1인 개발 유지비 큼
- 한계 3: 기획 단계 작업은 파일 편집 + 서브에이전트 조율 → 감쌀 MCP 도구 자체가 거의 없음
- 프로젝트 현황: `.mcp.json` 없음, `.claude/skills` 1종만 존재 (로컬 파일 확인)

### 3.3 Claude Code가 이미 가진 동등 기능

- 코드 실행 환경: Bash · PowerShell 도구 = 모델이 작성한 스크립트로 데이터 선처리 가능
- 도구 정의 지연 로드: 기본 활성 [확인] https://code.claude.com/docs/en/mcp
- 중간 결과 격리: 서브에이전트가 자체 컨텍스트에서 작업 후 요약만 반환 [확인] https://code.claude.com/docs/en/sub-agents

## 4. Cloudflare 외 동등 기법

### 4.1 Anthropic "Code execution with MCP"

- 게시: 2025-11-04, Adam Jones · Conor Kelly [확인] https://www.anthropic.com/engineering/code-execution-with-mcp
- 요지: MCP 서버를 코드 API로 제시, 필요한 도구만 로드, 실행 환경에서 데이터 가공 후 결과만 모델에 전달 [확인] 위와 동일
- 이점 5종: 점진적 공개, 결과 선필터, 제어 흐름, 개인정보 보호, 상태 · 스킬 저장 [확인] 위와 동일
- 단서: 안전한 샌드박스 · 자원 제한 · 모니터링 필요, 구현 비용과 저울질 권고 [확인] 위와 동일
- Cloudflare 언급: 같은 접근을 "Code Mode"로 부른다고 명시 [확인] 위와 동일

### 4.2 Anthropic API 기능

| 기능 | 동작 | 상태 | Claude Code 사용 | 출처 |
|---|---|---|---|---|
| Tool Search Tool | `defer_loading: true` 도구를 검색 시점에 로드 | 2025-11-24 베타 발표 | Claude Code에 내장 | [확인] https://www.anthropic.com/engineering/advanced-tool-use |
| Programmatic Tool Calling | 코드 실행 컨테이너 안에서 도구 호출, 중간 결과는 컨텍스트 밖 | stable | 문서에 언급 없음 [미확인] | [확인] https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling |
| Tool Use Examples | 도구 정의에 호출 예시 첨부 | 2025-11-24 베타 발표 | 해당 없음 | [확인] https://www.anthropic.com/engineering/advanced-tool-use |

- Programmatic Tool Calling 요건: `code_execution_20260120` 이상 도구 버전 [확인] https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling
- 실행 위치: Anthropic 측 컨테이너, 데이터 최대 30일 보관, ZDR 대상 아님 [확인] 위와 동일
- 보안 단서: `allowed_callers` 는 보안 경계 아님 [확인] 위와 동일
- 해석: API 직접 호출용 기능 → 자체 에이전트를 만들 때만 해당, 현 단계 불필요

### 4.3 Claude Code 도구 검색 (지연 로드)

- 기본값: "Tool search is enabled by default: MCP tools are deferred and discovered on demand." [확인] https://code.claude.com/docs/en/mcp
- 세션 시작 시 로드: 도구 이름 + 서버 안내문만 [확인] https://code.claude.com/docs/en/mcp
- 설정: `ENABLE_TOOL_SEARCH` = 미설정 / `true` / `auto` (10% 임계) / `false` [확인] https://code.claude.com/docs/en/mcp
- 서버 단위 예외: `alwaysLoad: true` → 해당 서버 도구 상시 로드 [확인] https://code.claude.com/docs/en/mcp
- MCP 출력 경고: 도구 출력 10,000토큰 초과 시 경고 [확인] https://code.claude.com/docs/en/mcp
- MCP 출력 한도: `MAX_MCP_OUTPUT_TOKENS` 로 조정 [확인] https://code.claude.com/docs/en/mcp
- 긴 텍스트 결과: 50,000자 초과 시 파일로 저장 [확인] https://code.claude.com/docs/en/mcp
- 결론: Code Mode 이점 중 "도구 정의 비대화 해소"는 **이미 적용 상태**

### 4.4 Claude Code 스킬 · 서브에이전트

- 스킬 본문: 호출 시에만 로드, 설명만 상시 컨텍스트 [확인] https://code.claude.com/docs/en/skills
- 스킬 설명 한도: `description` + `when_to_use` 합계 1,536자에서 절단 [확인] https://code.claude.com/docs/en/skills
- 스킬 스크립트: `scripts/` 파일은 "executed, not loaded" [확인] https://code.claude.com/docs/en/skills
- 스킬 본문 권장: `SKILL.md` 500줄 미만 [확인] https://code.claude.com/docs/en/skills
- 서브에이전트: 자체 컨텍스트 창, 요약만 반환 [확인] https://code.claude.com/docs/en/sub-agents
- 서브에이전트 도구 제한: `tools` · `disallowedTools` 필드 [확인] https://code.claude.com/docs/en/sub-agents
- 프로젝트 위치: `.claude/skills/<이름>/SKILL.md`, `.claude/agents/` [확인] 위 두 문서

## 5. 오픈소스 후보 심사

### 5.1 후보 지표

| 저장소 | 별 | 최종 푸시 | 라이선스 | 관리 주체 | 실행 대상 / 샌드박스 |
|---|---:|---|---|---|---|
| universal-tool-calling-protocol/code-mode | 1,757 | 2026-08-25 | MPL-2.0 | UTCP 조직 | TypeScript / "Node.js VM" |
| elusznik/mcp-server-code-execution-mode | 346 | 2025-12-05 | GPL-3.0 | 개인 | Python / rootless Podman · Docker |
| portofcontext/pctx | 293 | 2026-11-30 | MIT | Port of Context | TypeScript / Deno |
| jx-codes/codemode-mcp | 137 | 2025-10-09 | 없음 | 개인 | TS · JS / Deno |
| yoloshii/mcp-code-execution-enhanced | 48 | 2025-11-21 | 판별 불가 | 개인 | Python |
| blueman82/mcp-exec | 0 | 2026-07-03 | 없음 | 개인 | TypeScript |
| blas0/code2mcp | - | - | - | 개인 | API 404, 미열람 |

- 지표 출처: [확인] https://api.github.com/repos/universal-tool-calling-protocol/code-mode
- 지표 출처: [확인] https://api.github.com/repos/elusznik/mcp-server-code-execution-mode
- 지표 출처: [확인] https://api.github.com/repos/portofcontext/pctx
- 지표 출처: [확인] https://api.github.com/repos/jx-codes/codemode-mcp
- 지표 출처: [확인] https://api.github.com/repos/yoloshii/mcp-code-execution-enhanced
- 지표 출처: [확인] https://api.github.com/repos/blueman82/mcp-exec
- 지표 출처: [미확인] https://api.github.com/repos/blas0/code2mcp (HTTP 404)

### 5.2 보안 우려와 판정

| 저장소 | 보안 우려 | 판정 |
|---|---|---|
| UTCP code-mode | `npx` 가 실행마다 최신 버전 내려받음, README의 "Zero network access"와 HTTP 도구 호출 설명 상충, 샌드박스 구현체 불명, 상위 서버 토큰을 설정 파일 · `.env` 로 전달 | 연결 금지 |
| elusznik | 설정 약 12곳 자동 탐색(`~/.claude.json` 포함), 프록시된 서버는 호스트 프로세스로 컨테이너 밖 실행, Windows 안내 없음, 1년간 푸시 없음, GPL-3.0 | 연결 금지 |
| pctx | 설치 경로에 `curl … | sh` 포함, 상위 MCP 인증을 pctx가 보유, 허용 호스트 네트워크 접근, Claude Code 설정 안내 없음 | 연결 금지 |
| jx-codes | 작성자가 개발 중단 선언, 라이선스 없음, Deno 샌드박스가 네트워크 접근 허용, 로컬 HTTP 프록시(3001번 포트) 개방 | 연결 금지 |
| yoloshii | 라이선스 불명, 1년간 푸시 없음, 별 48개 | 연결 금지 |
| blueman82 | 별 0개, 라이선스 없음 | 연결 금지 |
| blas0 | 원문 미열람 | 판단 보류 = 연결 금지 |

- 근거: [확인] https://github.com/universal-tool-calling-protocol/code-mode
- 근거: [확인] https://github.com/elusznik/mcp-server-code-execution-mode
- 근거: [확인] https://github.com/portofcontext/pctx
- 근거: [확인] https://github.com/jx-codes/codemode-mcp
- 전 후보 공통: postinstall 스크립트 · 텔레메트리 · 원격 엔드포인트 유무는 소스 감사 안 함 [미확인]
- 전 후보 공통 구조 위험: 모델 작성 코드를 내 PC에서 실행 + 상위 MCP 자격증명 중계
- 소유자 규칙 적용 결과: **전 후보 연결 금지**, 아이디어(검색 → 실행 → 요약 반환)만 자체 구현

## 6. 실측 효과

### 6.1 보고된 수치

| 수치 | 조건 | 측정 주체 | 출처 |
|---|---|---|---|
| 입력 토큰 99.9% ↓ (117만 → 약 1,000) | Cloudflare API 2,500개 이상 엔드포인트를 도구로 노출하는 경우 대비 | Cloudflare | [확인] https://blog.cloudflare.com/code-mode-mcp/ |
| 토큰 81% ↓ | MCP 서버를 TypeScript API로 변환 | Cloudflare (영상 인용, 방법 미제시) | [확인] https://blog.cloudflare.com/dynamic-workers/ |
| 150,000 → 2,000토큰 (98.7% ↓) | Google Drive → Salesforce 예시 1건 | Anthropic (예시) | [확인] https://www.anthropic.com/engineering/code-execution-with-mcp |
| 10,000행 → 5행 | 대형 시트 필터 예시 | Anthropic (예시) | [확인] 위와 동일 |
| 43,588 → 27,297토큰 (37% ↓) | 복잡한 조사 작업 평균, Programmatic Tool Calling | Anthropic (측정자 미기재) | [확인] https://www.anthropic.com/engineering/advanced-tool-use |
| 약 77K → 약 8.7K토큰 ("85% ↓") | MCP 서버 5개 · 도구 58개, Tool Search Tool | Anthropic | [확인] 위와 동일 |
| 도구 선택 정확도 49% → 74% (Opus 4) | Tool Search Tool, 내부 MCP 평가 | Anthropic | [확인] 위와 동일 |
| 추론 19회 이상 제거 | 도구 20회 이상을 코드 1블록으로 처리 | Anthropic | [확인] 위와 동일 |
| 반복 3→1 / 8→1 / 16→1회 | 16개 시나리오 | 개인 벤치마크 (UTCP README 인용) | [확인] https://github.com/universal-tool-calling-protocol/code-mode |
| 약 30K → 약 200토큰 | MCP 서버 11개 · 도구 약 100개 | 프로젝트 자체 주장 | [확인] https://github.com/elusznik/mcp-server-code-execution-mode |

- 원문 Code Mode 글(2025-09-26): 토큰 · 벤치마크 수치 없음 [확인] https://blog.cloudflare.com/code-mode/
- 독립 제3자의 동일 조건 재현 측정: 찾지 못함 [미확인]
- 주의: 77K → 8.7K는 계산상 약 89% ↓, 원문 표기 85%와 불일치

### 6.2 효과가 큰 조건과 작은 조건

| 조건 | 효과 | 근거 |
|---|:---:|---|
| 도구 정의 10K토큰 초과, MCP 서버 다수, 도구 10개 이상 | 큼 | [확인] https://www.anthropic.com/engineering/advanced-tool-use |
| 대형 데이터 처리, 의존 호출 3회 이상, 결과 필터 · 변환 | 큼 | [확인] 위와 동일 |
| 도구 10개 미만, 정의가 짧음, 매 세션 전부 사용 | 미미 | [확인] 위와 동일 |
| 단순 호출 1회, 작은 응답, 중간 결과 전부를 모델이 추론해야 함 | 미미 | [확인] 위와 동일 |

- 본 프로젝트 기획 단계: 파일 읽기 · 편집 + 서브에이전트 조율 중심 → **미미 구간**
- 도구 정의 비용: Claude Code 지연 로드로 이미 제거 [확인] https://code.claude.com/docs/en/mcp
- 남은 실제 낭비원: 큰 파일 통독, 긴 웹 · 명령 출력, 서브에이전트 장문 반환 (해석)
- 개발 단계 전환 후: 빌드 로그 · 테스트 출력 · 에셋 목록 증가 → 선필터 효과 상승 (해석)

## 7. 선택지 비교와 점수

### 7.1 채점 방식

- 척도: 각 항목 1~5점, **높을수록 유리**
- 설치 비용 · 보안 위험 · 유지 부담: 낮을수록 높은 점수 (역채점)
- 합계: 단순 합 (25점 만점), 가중치 없음
- 근거: 1~6장의 확인 사실 + 본 환경(1인, Windows, 무료 계정, 기획 단계) 적용 판단
- 성격: 정량 측정값 아님, 조사자 판단 점수

### 7.2 결정표

| 선택지 | 효과 | 토큰 절감 | 설치 비용 | 보안 위험 | 유지 부담 | 합계 |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| (a) Cloudflare 무료 계정 + Code Mode | 1 | 1 | 2 | 3 | 2 | 9 |
| (b) 로컬 workerd · wrangler | 2 | 2 | 1 | 2 | 1 | 8 |
| **(c) 자체 로컬 하네스** | 4 | 4 | 4 | 5 | 4 | **21** |
| (d) 현상 유지 | 2 | 2 | 5 | 5 | 5 | 19 |

### 7.3 선택지별 근거

1) (a) 무료 계정 + Code Mode
   - Dynamic Workers가 Paid 전용 → 무료로는 실행부 동작 불가
   - 무료로 닿는 것은 Cloudflare API용 MCP 서버뿐, 본 프로젝트 작업과 무관
   - OAuth 권한 부여 필요 → 계정 권한 노출면 추가
2) (b) 로컬 workerd · wrangler
   - Node 패키지 설치 + Worker 프로젝트 + `Executor` 연결 + MCP 서버 재작성 필요
   - Miniflare는 보안 경계 아님 → 격리 이점 상실
   - Experimental 패키지 → 파손성 변경 추적 부담
   - 감쌀 MCP 도구가 거의 없어 절감 대상 부족
3) (c) 자체 로컬 하네스
   - 추가 의존성 0, 외부 통신 0, 계정 0
   - 실제 낭비원(큰 출력 · 통독 · 장문 반환)을 직접 겨냥
   - 스크립트 · 규칙 작성과 측정이 필요 (비용 4점 사유)
4) (d) 현상 유지
   - 지연 로드 · 서브에이전트 요약은 이미 동작 → 기본 점수 확보
   - 큰 출력 · 통독 낭비는 그대로 남음

### 7.4 판단 흐름

```mermaid
flowchart TD
    A([시작]) --> B{Code Mode 실행부<br/>무료 플랜 동작?}
    B -- 아니오: Paid 전용 --> C{계정 없는 로컬 실행이<br/>격리 보장?}
    C -- 아니오: Miniflare 경계 아님 --> D{연결 가능한 안전한<br/>오픈소스 래퍼 존재?}
    D -- 아니오: 전 후보 탈락 --> E[자체 로컬 하네스 구현]
    E --> F[전후 토큰 측정]
    F --> G([종료])
```

## 8. 권장안 설계

### 8.1 설계 원칙

| Code Mode 원리 | 로컬 대응 수단 |
|---|---|
| 도구 정의를 필요할 때만 로드 | Claude Code 도구 검색 기본값 유지, `alwaysLoad` 사용 금지 |
| 코드로 여러 단계를 한 번에 실행 | 프로젝트 스크립트 1회 호출로 탐색 · 집계 완료 |
| 큰 결과를 실행 환경에서 선필터 | 스크립트가 행 수 · 글자 수 상한을 걸어 요약만 출력 |
| 중간 결과를 모델 밖에 보관 | 원자료는 파일 저장, 모델에는 경로 + 요약만 전달 |
| 재사용 코드를 스킬로 축적 | `.claude/skills` 에 절차 + 스크립트 묶음 |

### 8.2 구성 요소와 생성 파일

| 파일 | 역할 | 비고 |
|---|---|---|
| `CLAUDE.md` 의 "토큰 절약 규칙" 절 (10줄 이내) | 상시 규칙 요약 + 상세 규칙 파일 링크 | 본문 상시 로드 → 짧게 유지 |
| `.claude/rules/token-economy.md` | 상세 규칙 (8.3) | `.claude/rules` 자동 로드 여부 [미확인] → `CLAUDE.md` 에서 명시 참조 |
| `.claude/skills/local-code-mode/SKILL.md` | 스크립트 선택표 + 사용 절차 | 본문은 호출 시에만 로드 |
| `.claude/skills/local-code-mode/scripts/doc-outline.ps1` | 문서 제목 + 줄 번호 목록 출력 | 통독 대체 |
| `.claude/skills/local-code-mode/scripts/doc-find.ps1` | 패턴 검색, `파일:줄:발췌` 최대 N건 출력 | 상한 기본 30건 |
| `.claude/skills/local-code-mode/scripts/data-pick.ps1` | JSON · CSV에서 지정 필드 · 상위 N행만 출력 | 대형 데이터 선필터 |
| `.claude/skills/local-code-mode/scripts/run-capped.ps1` | 명령 실행 후 전체 출력은 파일 저장, 끝 N줄 + 오류 줄만 출력 | 빌드 · 테스트 로그용 |
| `scripts/measure/token-report.ps1` | 세션 기록에서 토큰 사용량 합산 | 9장 측정용 |
| `.claude/agents/doc-researcher.md` | 조사 전용 서브에이전트, 반환 형식 고정 | `tools` 로 읽기 도구만 허용 |
| `docs/00_foundation/token-baseline.md` | 전후 측정 기록표 | 9장 결과 기록 |

- 스크립트 언어: Windows PowerShell 5.1 (추가 설치 0)
- 스크립트 공통 규칙: 외부 통신 없음, 프로젝트 폴더 밖 쓰기 없음, 출력 상한 인자 필수
- 스킬 스크립트 실행 허용: `allowed-tools` 에 스크립트 경로 지정 방식 [확인] https://code.claude.com/docs/en/skills

### 8.3 규칙 내용 (`token-economy.md` 초안 항목)

1) 200줄 초과 파일: `doc-outline.ps1` → 필요한 절만 줄 범위로 읽기
2) 검색: `doc-find.ps1` 또는 Grep, 결과 30건 초과 시 패턴 축소
3) 명령 출력 100줄 초과 예상: `run-capped.ps1` 경유
4) JSON · CSV 5KB 초과: `data-pick.ps1` 로 필드 지정 추출
5) 서브에이전트 반환: 결론 10줄 이내 + 파일 경로, 원문 인용 금지
6) 서브에이전트 지시문: 목표, 배제 사항, 읽을 파일 경로, 반환 형식 4항목 고정
7) MCP 서버: 신규 연결 전 도구 수 · 용도 검토, `alwaysLoad` 금지
8) 3회 이상 반복한 탐색 절차: 스크립트로 승격 후 스킬 선택표에 등록

### 8.4 구축 절차

1) 기준 측정: 9장 절차로 현재 토큰 사용량 기록
2) `scripts/measure/token-report.ps1` 작성 · 검증
3) 스크립트 4종 작성, 각 스크립트 출력 상한 동작 확인
4) `local-code-mode` 스킬 작성 (선택표 20줄 이내)
5) `token-economy.md` + `CLAUDE.md` 요약 절 작성
6) `doc-researcher` 서브에이전트 정의 작성
7) 동일 과제로 재측정, `token-baseline.md` 에 기록
8) 절감 10% 미만 항목: 규칙 · 스크립트 삭제 (유지 부담 제거)

### 8.5 재검토 조건

- Dynamic Workers가 Workers Free에 개방되는 경우
- 개발 단계에서 MCP 서버 5개 이상 · 도구 정의 10K토큰 이상이 되는 경우
- 자체 에이전트를 Claude API로 직접 구현하는 경우 → Programmatic Tool Calling 우선 검토

## 9. 측정 방법

### 9.1 측정 절차

1) 대표 과제 3종 고정
   - 과제 A: 기존 문서 1건 요약 보고
   - 과제 B: 문서 3건 교차 검토 (서브에이전트 2개 사용)
   - 과제 C: 웹 조사 1건 + 보고서 작성
2) 과제마다 새 세션에서 실행, 지시문 문구 동일 유지
3) 종료 직후 `/context` 로 컨텍스트 구성 확인 [확인] https://code.claude.com/docs/en/mcp
4) `token-report.ps1` 로 세션 합계 추출
5) 하네스 적용 후 같은 과제 · 같은 모델 · 같은 지시문으로 반복
6) 과제당 3회 실행, 중앙값 비교

### 9.2 기록 지표

| 지표 | 단위 | 수집 방법 |
|---|---|---|
| 입력 토큰 (캐시 미적중) | 토큰 | 세션 기록 합산 |
| 캐시 읽기 토큰 | 토큰 | 세션 기록 합산 |
| 캐시 쓰기 토큰 | 토큰 | 세션 기록 합산 |
| 출력 토큰 | 토큰 | 세션 기록 합산 |
| 도구 호출 수 | 회 | 세션 기록 집계 |
| 최대 단일 도구 결과 크기 | 자 | 세션 기록 집계 |
| 소요 시간 | 분 | 시작 · 종료 시각 |
| 결과물 품질 | 통과 / 실패 | 문서 표준 체크리스트 |

- 세션 기록 위치: `C:\Users\<사용자>\.claude\projects\<프로젝트>\*.jsonl` (이번 세션의 도구 결과 저장 경로에서 폴더 존재 확인)
- 기록 내 토큰 필드명(`usage.input_tokens` 계열): 공식 문서 미열람 [미확인] → 스크립트 작성 시 실제 파일로 검증
- 판정 기준: 품질 통과 유지 + 총 토큰 중앙값 15% 이상 ↓ = 채택 (기준값은 조사자 제안)

## 10. 미확인 항목

| 항목 | 상태 | 확인 방법 |
|---|---|---|
| Dynamic Workers GA 전환 여부 | 문서에 표기 없음 | Cloudflare 변경 기록 재확인 |
| 계정 로그인 없이 `worker_loaders` 로컬 동작 | 명시 문장 없음 | 실행 검증 필요 (이번 조사 범위 밖) |
| Agents SDK의 Workers Free 지원 | 명시 문장 없음 | Agents 문서 · 요금표 재확인 |
| Code Mode MCP 서버의 플랜 요구 | 글에 언급 없음 | Cloudflare MCP 서버 문서 확인 |
| `codeMcpServer()` 의 원격 · stdio 서버 감싸기 | 가이드에 설명 없음 | 패키지 소스 확인 |
| Programmatic Tool Calling의 Claude Code 내 사용 | 문서에 언급 없음 | Claude Code 문서 확인 |
| 오픈소스 후보의 postinstall · 텔레메트리 | 소스 감사 안 함 | 연결 금지 판정이라 추가 확인 불필요 |
| blas0/code2mcp 지표 | API 404 | 저장소 직접 열람 |
| `.claude/rules` 자동 로드 동작 | 미열람 | Claude Code 메모리 문서 확인 |
| 독립 제3자 토큰 절감 재현 측정 | 찾지 못함 | 9장 자체 측정으로 대체 |

## 11. 상시 적용 점검 (2026-12-06)

### 11.1 점검 결과 (적용 전)

| 항목 | 값 | 출처 |
|---|---|---|
| 공통 스킬 반영 | `local-code-mode` 존재, CLAUDE.md 5절·6절 명시 | [확인] 파일 열람 |
| 사전 로드 에이전트 | team-member 1종만 (팀장·부서장·검수·디자인 미로드) | [확인] `.claude/agents/*.md` |
| 강제 장치 | 없음 (훅 0개) | [확인] `.claude/settings.json` 부재 |
| 스크립트 사용 에이전트 | 197개 중 28개 (14%) | [확인] 서브에이전트 기록 집계 |
| 200줄 이상 파일 통째 Read | 443회 / 범위 Read 267회 (통째 62%) | [확인] 같은 집계, 줄 수는 현재 파일 기준(근사) |
| 결론 | 반영은 됨, 상시 사용은 안 됨 | - |

### 11.2 보완

- PreToolUse(Read) 훅 `.claude/hooks/read-guard.js`: 200줄 이상 통째 Read 차단 → 목차·범위 읽기 유도
- 점수 비교 (하네스 규칙 2): 차단 1회 = 짧은 안내 1회 추가 vs 통째 읽기 회피 → 이득 > 손실 판단 [미확인: 실측 전]
- 효과 측정: 다음 부서(4·5·6) 실행 후 `read-guard.log` 차단 수, 통째 Read 비율 62% → 목표 20% 미만 재집계

### 11.1 훅 적용 후 재측정 (2026-12-08, 4·5·6 부서 워크플로 150개 기록)

- 판정: 개선, 단 **목표 20% 미만 미달** (24.9%)

| 지표 (200줄 이상 파일) | 훅 전 | 훅 후 | 확인 |
|---|---|---|---|
| 범위 미지정 통째 Read | 443 / 710 = 62% | 2건 통과, 56건 차단 | [확인: 에이전트 기록의 실제 결과] |
| 파일의 90% 이상을 반환한 Read | 미집계 | 49 / 197 = **24.9%** | [확인] 줄 수 = 현재 파일 기준 (근사) |
| `limit` ≥ 1000 지정 (전체 파일) | 미집계 | 81건 | [확인] 훅 우회 경로 |
| 선필터 스크립트 사용 | 28 / 197 | 16 / 150 | [확인] |

- 한계: 훅 전후 지표 정의가 달라 62% ↔ 24.9% 는 직접 비교 불가, 나눠 읽기로 전체를 읽은 경우 미집계
- 해석: 훅은 무의식적 통째 읽기를 막음. 큰 `limit` 로 전체를 읽는 길은 의도적으로 열려 있음 (검수자·팀장 원문 전체 열람 필요)
- 선필터 스크립트는 여전히 "항상 사용" 아님 (10.7%)
