# Harness Engineering 101

> Isuru Wijesiri가 쓴 《Harness Engineering 101》 1.1판([커밋 `745c433`](https://github.com/IsuruMaduranga/harness-engineering-101/commit/745c4338c3bcc08b98fcb701420b078336a97b31))의 비공식 한국어 번역입니다. AI의 도움을 받아 번역했으며, 원작자의 허락을 받아 무료로 비상업적 용도에 한해 배포합니다. 원작자는 이 번역을 검토하지 않았습니다.
>
> [영어 원서](https://isuruwijesiri.com/harness-engineering-101/) · [원본 저장소](https://github.com/IsuruMaduranga/harness-engineering-101) · [공개 허락](https://github.com/IsuruMaduranga/harness-engineering-101/issues/2#issuecomment-6577083238) · [본문 CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) · [예제 코드 MIT](https://github.com/IsuruMaduranga/harness-engineering-101/blob/745c4338c3bcc08b98fcb701420b078336a97b31/LICENSE-CODE)

*LLM은 두뇌다. 하네스는 몸이다.*

*[Isuru Wijesiri](https://isuruwijesiri.com) 지음. 1.1판, 2026년 10월.*

> **원작자의 AI 사용 공개.** 아래에 소개하는 프로젝트를 만들며 배운 내용을 바탕으로 각 장의 초안을 직접 썼다. 모든 장에서 결론이 먼저 나오도록 순서를 바꾸고(민토 피라미드), 영어 문장을 다듬고, 다이어그램을 만들고 차트를 그리는 코드를 작성하는 데 Claude Code와 One Code를 썼다.

사람들은 AI 에이전트를 두고 새로운 종류의 소프트웨어인 것처럼 이야기한다. 도구 호출, 메모리, 계획, RAG, MCP, 멀티에이전트 오케스트레이션. 이런 단어를 한데 모아 놓으면, 그 밑에 이미 알아야 할 복잡한 시스템이 숨어 있는 것 같다.

원리는 의외로 간단하다.

> LLM API는 상태를 유지하지 않는다. 매 턴 대화 전체를 JSON 배열로 보내면 텍스트가 돌아온다. **하네스(harness)**는 단순한 루프를 돌면서 그 배열을 만들고 관리하고 보호하는 프로그램이다. 업계에서 ‘에이전트’라고 부르는 건 그 루프에 여러 패치를 붙인 것이다. 각각의 패치에는 해결해야 할 구체적인 문제가 있었다.

나는 직접 만들면서 이 원리를 배웠다. 2023년 10월, GitHub Copilot, Cursor, Claude Code와 같은 부류의 코딩 에이전트인 [WSO2 MI Copilot](https://mi.docs.wso2.com/en/latest/develop/mi-for-vscode/wso2-integrator-copilot/overview/)을 만들기 시작했다. 소프트웨어 통합용 에이전트다. 개발자들은 WSO2 Micro Integrator의 XML 기반 언어인 Synapse로 통합 기능을 개발할 때 이 도구를 쓴다. 시작은 VS Code 확장 안의 채팅 도우미였다. 갓 나온 GitHub Copilot Chat을 보고 통합 소프트웨어를 만드는 개발자에게도 같은 도구가 있으면 좋겠다고 생각했다. 내가 아이디어를 냈고 WSO2Con 2024에서 출시할 때까지 개발을 이끌었다. 처음에는 GPT-3.5와 GPT-3.5 Turbo로, 나중에는 GPT-4로 동작했다. 당시에는 에이전트도 프롬프트 캐싱도 없었다. 함수 호출 기능은 있었지만 쓰는 사람이 거의 없었다. 우리는 OpenAI SDK를 그대로 쓰고, 채팅 메시지를 하나 보낼 때마다 사용자의 프로젝트 전체를 함께 보냈다. 도구를 호출하고 싶을 때는 프롬프트에 도구를 XML 스키마로 기술하고 모델도 그 형식에 맞춰 답하게 했다.

그 채팅 도우미는 이제 본격적인 에이전트가 됐다. 지금은 같은 일을 Ballerina 언어에서 하는 [WSO2 BI Copilot](https://wso2.com/integration-platform/docs/saas/editor/copilot)을 만들고 있다. 오픈 소스 pi 하네스 위에 Claude Code의 동작을 처음부터 다시 구현한 [One Code](https://github.com/IsuruMaduranga/one-code)도 만들었다. 이 책에 나오는 문제 중 상당수는 세 프로젝트를 만들며 직접 겪었다.

각 장에서는 어떤 문제가 생겼는지, 그 문제를 해결하는 최소한의 패치는 무엇인지, 패치를 붙이면 어떤 비용이 드는지 순서대로 본다. SDK 없이 HTTP로 직접 통신하는 파이썬 실습용 하네스에도 패치를 하나씩 붙여 간다. 에필로그에 이르면 300줄가량의 코드로 동작하는 작은 코딩 에이전트가 완성된다. 그제야 스택 어디에도 마법이 없다는 걸 확인할 수 있다. 전체 소스는 [GitHub](https://github.com/IsuruMaduranga/harness-engineering-101)에 있다.

문제가 생긴 순서대로 패치를 살펴보면 복잡할 게 없다. 그래서 이 책에서는 프레임워크를 쓰지 않는다. 각 패치가 무슨 일을 하는지 코드에서 그대로 볼 수 있다.

## 읽는 순서

### 1부 — API 너머에 마법은 없다

| 장 | 제목 | 해결할 문제 |
|---|---|---|
| 1 | [결국 JSON 배열 하나다](01-its-just-a-json-array.md) | 모델에 어떻게 말을 걸지? |
| 2 | [두뇌는 다음 토큰을 예측하는 블랙박스](02-the-brain.md) | 모델이 왜 이렇게 행동할까? |
| 3 | [도구는 JSON을 함수에 연결한다](03-tools.md) | 두뇌 혼자서는 외부 세계에 손을 댈 수 없다. |
| 4 | [에이전트 루프](04-the-agent-loop.md) | 도구 호출 한 번으로 끝나지 않는다. |
| 5 | [캐싱에서 순서가 중요한 이유](05-caching.md) | 배열을 다시 보내는 비용이 커진다. |

### 2부 — 오래 실행하기

| 장 | 제목 | 해결할 문제 |
|---|---|---|
| 6 | [컨텍스트는 예산이다](06-context-is-a-budget.md) | 컨텍스트 윈도우 한도에 닿는다. |
| 7 | [서브에이전트로 컨텍스트 분리하기](07-subagents.md) | 모든 일을 배열 하나로 감당하기 어렵다. |
| 8 | [실행 중인 루프의 방향 잡기](08-steering.md) | 작업 도중에 두뇌가 방향을 잃는다. |
| 9 | [백그라운드 작업과 시간](09-background-work-and-time.md) | 루프는 동기적으로 돌지만 바깥 일은 제각각의 타이밍에 일어난다. |

### 3부 — 생태계

| 장 | 제목 | 해결할 문제 |
|---|---|---|
| 10 | [모든 프레임워크는 1장의 코드를 감싼다](10-frameworks-are-wrappers.md) | 추상화가 어디까지 이어지는지 막막하다. |
| 11 | [몸 확장하기 — MCP, 스킬, 지연 로딩, 훅](11-extending-the-body.md) | 필요한 기능을 배열에 다 넣을 수 없다. |
| 12 | [배열 디버깅](12-debugging-the-array.md) | 실제로 보낸 프롬프트를 볼 수 없으면 고치기 어렵다. |

### 4부 — 신뢰, 도메인, 데이터

| 장 | 제목 | 해결할 문제 |
|---|---|---|
| 13 | [반사 신경과 가드레일](13-reflexes-and-guardrails.md) | 루프는 결국 언젠가 엉뚱한 행동을 한다. |
| 14 | [사례 연구 — 코딩 에이전트](14-coding-agents.md) | 몸을 코딩 작업에 얼마나 특화해야 할까? |
| 15 | [RAG는 처음부터 하네스의 패턴이었다](15-rag.md) | 한 가지 원리에 이름이 너무 많이 붙었다. |

### 에필로그

| | 제목 | 내용 |
|---|---|---|
| E | [직접 만들어 보자](16-epilogue-build-your-own.md) | 실습용 하네스의 완성 코드와 해설 |

### 부록 — 심화 주제

각 주제는 따로 읽을 수 있다. 필요할 때 찾아보면 된다.

- [A. 하네스 하나, 여러 두뇌](appendix-a-one-harness-many-brains.md) — 모델 라우팅, 프롬프트 수준, 비용 관리
- [B. 워크트리와 격리](appendix-b-worktrees-and-isolation.md) — 병렬 에이전트마다 별도 작업 공간을 주는 방법
- [C. 실행 모드와 계획 모드](appendix-c-modes-and-plan-mode.md) — 코딩 에이전트에서 하네스가 실행 모드를 강제하는 방식
- [D. 재시도, 속도 제한, 스트리밍](appendix-d-retries-rate-limits-streaming.md) — 연결에 필요한 실무 처리와 스트리밍 전송 방식

## 실습용 하네스

책에서 계속 쓰는 예제는 GitHub의 [`src/harness/`](https://github.com/IsuruMaduranga/harness-engineering-101/tree/745c4338c3bcc08b98fcb701420b078336a97b31/src/harness)에 있다. 버전이 올라갈 때마다 앞의 코드에 해당 장의 패치를 더한다.

- `harness/v1_chat.py` — 1장의 30줄짜리 채팅 루프
- `harness/v2_tools.py` — 3장에서 도구를 붙인 버전
- `harness/v3_agent.py` — 4장의 에이전트 루프
- `harness/v4_subagents.py` — 7장에서 컨텍스트를 분리하는 버전
- `harness/harness.py` — 에필로그에 나오는 300줄가량의 완성 코드

파이썬 3.10 이상에서 외부 의존성 없이 표준 라이브러리 `urllib`로 Anthropic Messages API를 호출한다. 1장에는 OpenAI 형식으로 바꿔 보는 연습 문제가 있다. 실제로 바꿀 곳은 전송 형식뿐이라는 게 이 책에서 줄곧 보여 주는 내용이다.

실습 예제는 일부러 작게 만들었다. 실무 규모에서는 패치가 어떻게 생겼는지 보여 주기 위해 몇몇 장에서 One Code를 함께 소개한다.

## 이 책의 범위

모델 학습이나 파인튜닝, 터미널 UI 구현, 제공업체 과금, OAuth 연동은 다루지 않는다. 이미 있는 두뇌에 어떤 몸을 만들어 줄지 살펴보는 책이다.

## 라이선스

본문은 CC BY-NC-ND 4.0, 코드는 MIT 라이선스를 따른다. 자세한 조건은 [라이선스](license.md)에서 확인할 수 있다.
