# 에이전트 팀 구성 레퍼런스

| 항목 | 내용 |
|---|---|
| 문서 ID | `AS-02` |
| 상태 | 시행 |
| 대상 독자 | 메인 세션(커맨더), 하네스 관리자 |
| 정본 범위 | 팀 전략 근거 레퍼런스 목록과 확인 상태 |
| 관련 문서 | [팀 운영 전략](01_AgentTeamStrategy.md) |
| 최종 수정일 | 2026-12-08 |

## 한눈에 보기

1) **무엇**: 팀 구성 전략과 총무부·TDD 설계에 쓴 레퍼런스 31건
2) **결론**: VERIFIED 26건, UNVERIFIED 5건. 공통 결론은 "단순하게 시작, 지휘 1명, 병렬 3~5, 생성·평가 분리, 결과만 돌려주는 도구, 테스트 먼저"
3) **할 일**: UNVERIFIED 항목은 인용 전에 원문을 열어 확인

## 1. 레퍼런스 목록

확인 열은 2026-12-08 기준입니다. VERIFIED는 원문을 직접 열어 확인한 것, UNVERIFIED는 검색 결과나 기존 지식으로만 본 것입니다.

### 1.1 에이전트 프레임워크·공식 가이드

| # | 이름 | URL | 확인 | 가져온 요점 |
|---|---|---|---|---|
| R1 | Anthropic, How we built our multi-agent research system | https://www.anthropic.com/engineering/multi-agent-research-system | VERIFIED | 오케스트레이터-워커<br>병렬 3~5, 복잡도에 비례해 인원 조정<br>다중 에이전트 약 15배 토큰 |
| R2 | Anthropic, Building effective agents | https://www.anthropic.com/engineering/building-effective-agents | VERIFIED | 패턴 5종(체이닝·라우팅·병렬·오케스트레이터·평가자-최적화)<br>가장 단순한 해법부터 |
| R3 | Claude Code, Subagents | https://code.claude.com/docs/en/sub-agents | VERIFIED | 컨텍스트 분리, 요약만 반환<br>`tools`·`model` 프런트매터로 권한·비용 제어<br>내장 `Explore`·`Plan`·`general-purpose` |
| R4 | Claude Code, Agent teams | https://code.claude.com/docs/en/agent-teams | VERIFIED | 리드 1 + 팀원, 공유 작업 목록<br>3~5명 시작, 팀원당 작업 5~6개<br>같은 파일 편집 금지, 중첩 팀 불가 |
| R5 | Claude Code, Hooks | https://code.claude.com/docs/en/hooks | VERIFIED | `SubagentStop`·`TaskCompleted` exit 2로 게이트 강제<br>`PostToolUse`로 편집 후 검사 |
| R6 | OpenAI Agents SDK, Multi-agent orchestration | https://openai.github.io/openai-agents-python/multi_agent/ | VERIFIED | LLM 지휘 vs 코드 지휘<br>에이전트-as-도구 vs 핸드오프<br>독립 작업만 병렬, 구조화 출력 |
| R7 | LangChain, Multi-agent | https://docs.langchain.com/oss/python/langchain/multi-agent | VERIFIED | 수퍼바이저(서브에이전트) vs 핸드오프<br>도구 과다·긴 전문 프롬프트일 때만 분리<br>컨텍스트 설계가 품질 좌우 |
| R8 | CrewAI, Hierarchical process | https://docs.crewai.com/en/learn/hierarchical-process | VERIFIED | 매니저 에이전트가 역할별 배정<br>매니저가 결과 품질 검증 |
| R11 | Microsoft Research, Magentic-One | https://www.microsoft.com/en-us/research/articles/magentic-one-a-generalist-multi-agent-system-for-solving-complex-tasks/ | VERIFIED | 오케스트레이터 + 작업 원장·진행 원장<br>정체 시 계획 재수립 |
| R12 | Semantic Kernel, Agent orchestration | https://learn.microsoft.com/en-us/semantic-kernel/frameworks/agent/agent-orchestration/ | VERIFIED | 패턴 5종(동시·순차·핸드오프·그룹챗·Magentic) |
| R13 | Azure Architecture Center, AI agent orchestration patterns | https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns | VERIFIED | 필요한 최저 복잡도 선택<br>메이커-체커 루프<br>에이전트 간 컨텍스트 압축 |
| R14 | AutoGen, Selector group chat | https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/selector-group-chat.html | VERIFIED | 모델이 다음 발언자 선택<br>종료 조건(키워드·최대 턴) 필수 |
| R15 | Amazon Bedrock, Multi-agent collaboration | https://docs.aws.amazon.com/bedrock/latest/userguide/agents-multi-agent-collaboration.html | VERIFIED | 수퍼바이저 + 협력 에이전트<br>역할 중복 최소화 |
| R22 | Google ADK, Multi-agent systems | https://adk.dev/agents/multi-agents/ | UNVERIFIED | 순차·병렬·루프 에이전트, 생성자-비평자(리다이렉트로 원문 미확인) |
| R23 | OpenAI Swarm | https://github.com/openai/swarm | UNVERIFIED | 경량 핸드오프·루틴 개념(교육용) |

### 1.2 연구·오픈소스

| # | 이름 | URL | 확인 | 가져온 요점 |
|---|---|---|---|---|
| R9 | MetaGPT (arXiv 2308.00352) | https://arxiv.org/abs/2308.00352 | VERIFIED | SOP를 프롬프트로 인코딩<br>역할별 조립 라인, 중간 산출물 검사 |
| R10 | ChatDev (arXiv 2307.07924) | https://arxiv.org/abs/2307.07924 | VERIFIED | 설계 → 코딩 → 테스트 단계 체인<br>대화 기반 환각 억제 |
| R16 | SWE-agent (arXiv 2405.15793) | https://arxiv.org/abs/2405.15793 | VERIFIED | 에이전트 전용 인터페이스(ACI)가 성능 좌우 → 로컬 CLI 우선 |
| R21 | OpenHands, Don't sleep on single-agent systems | https://www.openhands.dev/blog/dont-sleep-on-single-agent-systems | UNVERIFIED | 단일 에이전트 + 좋은 도구로 충분한 경우 많음(검색 요약) |
| R24 | CAMEL (arXiv 2303.17760) | https://arxiv.org/abs/2303.17760 | UNVERIFIED | 역할극 2인 협업, 역할 뒤집힘·대화 루프 위험 |
| R25 | AgentVerse (arXiv 2308.10848) | https://arxiv.org/abs/2308.10848 | UNVERIFIED | 전문가 모집 단계로 팀 구성 동적 결정 |

### 1.3 조직·품질 공학

| # | 이름 | URL | 확인 | 가져온 요점 |
|---|---|---|---|---|
| R17 | Team Topologies, Key concepts | https://teamtopologies.com/key-concepts | VERIFIED | 팀 유형 4개·상호작용 3개<br>인지 부하 관리 → 총무부 = 플랫폼 팀 |
| R18 | Google SRE Book, Evolving SRE engagement model | https://sre.google/sre-book/evolving-sre-engagement-model/ | VERIFIED | PRR: 의존성·변경 관리·모니터링·용량 점검 후 운영 인수 |
| R19 | Microsoft Engineering Playbook, Code reviews | https://microsoft.github.io/code-with-engineering-playbook/code-reviews/ | VERIFIED | 모든 변경 동료 검토<br>결함 조기 발견과 지식 공유 |
| R20 | ISO/IEC 25010 | https://iso25000.com/en/iso-25000-standards/iso-25010 | VERIFIED | 품질 특성 9개(기능 적합성·성능 효율 등) → QA 체크리스트 축 |

### 1.4 토큰 효율·도구 설계·TDD (총무부 근거)

| # | 이름 | URL | 확인 | 가져온 요점 |
|---|---|---|---|---|
| R27 | Cloudflare, Code Mode | https://blog.cloudflare.com/code-mode/ | VERIFIED | 도구를 코드 API로 노출해 모델이 코드로 호출<br>중간 결과를 모델에 되돌리지 않아 토큰·시간 절약 |
| R28 | Anthropic, Code execution with MCP | https://www.anthropic.com/engineering/code-execution-with-mcp | VERIFIED | 도구 정의 선로딩·중간 결과 경유가 토큰 낭비 주원인<br>필요할 때 읽고 코드에서 걸러 요약만 반환 |
| R29 | Anthropic, Writing effective tools for agents | https://www.anthropic.com/engineering/writing-tools-for-agents | VERIFIED | 정확도·호출 수·토큰을 평가로 측정<br>간결한 응답, 행동을 알려 주는 오류, 적고 굵은 도구 |
| R30 | Anthropic, Effective context engineering | https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents | VERIFIED | 컨텍스트는 유한한 주의 예산<br>필요 시 로딩, 외부 메모, 요약만 반환하는 서브에이전트 |
| R31 | Claude Code, Best practices | https://code.claude.com/docs/en/best-practices | VERIFIED | 실행해서 PASS/FAIL을 주는 검증 수단 제공<br>절대 규칙은 훅·deny로 |
| R32 | Martin Fowler, Test Driven Development | https://martinfowler.com/bliki/TestDrivenDevelopment.html | VERIFIED | Red-Green-Refactor 반복<br>테스트 목록 먼저, 인터페이스를 먼저 생각 |

## 2. 전략 반영 요약

레퍼런스가 반복해서 지지한 결론만 전략에 넣었습니다.

| 결론 | 지지 레퍼런스 | 전략 위치 |
|---|---|---|
| 최저 복잡도부터 | R2, R7, R13, R21 | 전략 §1.1 원칙 1, §4.3 |
| 지휘 1명 | R1, R4, R8, R11, R15 | 전략 §1.2 |
| 병렬 3~5 | R1, R4 | 전략 §4.2 |
| 생성·평가 분리 | R2, R13, R19 | 전략 Q1 팀 |
| 산출물 SOP | R9, R10, R11 | 전략 §2.2 |
| 게이트 자동화 | R5, R16 | 전략 §1.1 원칙 9 |
| 운영 준비 점검 | R18, R20 | 전략 §5.2 |
| 플랫폼 팀(총무부) | R17, R29 | 전략 §3 |
| 결과만 돌려주는 도구 | R16, R27, R28, R30 | 전략 §1.1 원칙 10, `general-affairs` §5 |
| 측정 기반 도구 개선 | R29 | `general-affairs` §4 |
| 테스트 먼저 | R31, R32 | 전략 §4.4 |

## 용어

| 용어 | 뜻 |
|---|---|
| VERIFIED | 원문을 직접 열어 내용을 확인함 |
| UNVERIFIED | 검색 결과·기존 지식으로만 확인함 |
| SOP | 표준 작업 절차 |
| ACI | 에이전트가 쓰기 좋게 만든 도구 인터페이스 |

## 변경 이력

| 버전 | 일자 | 내용 |
|---|---|---|
| 1.0 | 2026-12-08 | 최초 작성 |
| 1.1 | 2026-12-08 | R27~R32 추가(총무부·TDD 근거), 미사용 R26 삭제 |
