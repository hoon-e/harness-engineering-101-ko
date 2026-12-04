# 용어집

> Isuru Wijesiri가 쓴 《Harness Engineering 101》 1.1판([커밋 `745c433`](https://github.com/IsuruMaduranga/harness-engineering-101/commit/745c4338c3bcc08b98fcb701420b078336a97b31))의 비공식 한국어판에 딸린 학습 자료입니다. 한국어판은 AI의 도움을 받아 번역했으며, 원작자의 허락을 받아 무료로 비상업적 용도에 한해 배포합니다. 원작자는 이 번역을 검토하지 않았습니다.
>
> [영어 원서](https://isuruwijesiri.com/harness-engineering-101/) · [원본 저장소](https://github.com/IsuruMaduranga/harness-engineering-101) · [공개 허락](https://github.com/IsuruMaduranga/harness-engineering-101/issues/2#issuecomment-6577083238) · [본문 CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) · [예제 코드 MIT](https://github.com/IsuruMaduranga/harness-engineering-101/blob/745c4338c3bcc08b98fcb701420b078336a97b31/LICENSE-CODE)

**한국어판 편집자 [hoon-e](https://github.com/hoon-e)가 AI의 도움을 받아 작성한 학습 자료입니다.**

| 용어 | 이 책에서의 뜻 | 관련 장 |
|---|---|---|
| 하네스(harness) | 모델이 읽을 메시지를 조립하고, 모델이 요청한 동작을 실행할지 결정하며, 결과를 다시 입력에 넣는 프로그램. | [1장](../01-its-just-a-json-array.md) |
| 두뇌와 몸(brain and body) | 두뇌는 다음 토큰을 생성하는 모델, 몸은 그 모델을 둘러싸고 실제 작업을 수행하는 하네스다. | [1장](../01-its-just-a-json-array.md) |
| 무상태(stateless) | 요청 사이의 대화 기록에 의존하지 않는 방식. 1장의 API 예에서는 하네스가 대화에 필요한 메시지를 요청마다 보낸다. | [1장](../01-its-just-a-json-array.md) |
| 메시지 배열(messages) | 사용자 입력, 모델 응답, 도구 실행 결과 등을 순서대로 담은 배열. 각 메시지는 역할과 콘텐츠를 갖는다. | [1장](../01-its-just-a-json-array.md) |
| 토큰(token) | 모델이 처리하는 텍스트의 단위. 입력과 출력 사용량, 컨텍스트 한도를 토큰으로 센다. | [2장](../02-the-brain.md) |
| 도구 호출(tool call) | 모델이 도구의 이름과 인수를 내보내면 하네스가 권한과 형식을 확인한 뒤 대응하는 함수를 실행하고 결과를 되돌려 주는 방식. | [3장](../03-tools.md) |
| 에이전트 루프(agent loop) | 모델 호출, 도구 실행, 결과 추가를 다음 종료 조건까지 반복하는 흐름. | [4장](../04-the-agent-loop.md) |
| 종료 사유(stop reason) | 모델이 왜 출력을 멈췄는지 응답에 표시하는 값. 하네스는 이를 보고 도구를 실행할지, 턴을 끝낼지 결정한다. | [4장](../04-the-agent-loop.md) |
| 접두사(prefix) | 입력의 처음부터 특정 지점까지 이어지는 부분. 요청 사이에 그대로 유지하면 프롬프트 캐싱에 활용할 수 있다. | [5장](../05-caching.md) |
| 프롬프트 캐싱(prompt caching) | 반복 요청에서 동일한 접두사를 처리한 계산 결과를 재사용하는 방식. | [5장](../05-caching.md) |
| 캐시 중단점(cache breakpoint) | 어디까지를 캐시할지 구분하기 위해 요청에 표시하는 지점. | [5장](../05-caching.md) |
| 컨텍스트 윈도우(context window) | 모델이 한 번의 호출에서 사용할 수 있는 입력과 출력의 전체 토큰 한도. | [1장](../01-its-just-a-json-array.md), [6장](../06-context-is-a-budget.md) |
| context rot | 컨텍스트가 길어지면서 모델이 앞서 받은 지시나 세부 정보를 제대로 활용하기 어려워지는 현상. | [6장](../06-context-is-a-budget.md) |
| 컨텍스트 압축(compaction) | 오래된 메시지를 요약해 배열을 줄이고 작업에 필요한 정보를 남기는 처리. 컴팩션이라고도 한다. | [6장](../06-context-is-a-budget.md) |
| 서브에이전트(subagent) | 부모 에이전트가 정한 범위의 작업을 별도 컨텍스트에서 수행하고 결과를 돌려주는 에이전트. | [7장](../07-subagents.md) |
| 스티어링(steering) | 실행 중인 에이전트에 파일 변경이나 모드 전환 등 이후 판단에 필요한 정보를 전달하는 방식. | [8장](../08-steering.md) |
| 시스템 알림(system reminder) | 하네스가 넣은 정보임을 태그 등으로 표시한 메시지. | [8장](../08-steering.md) |
| MCP(Model Context Protocol) | 하네스가 별도 프로세스나 서비스의 도구 등을 발견하고 호출하는 데 쓰는 프로토콜. | [11장](../11-extending-the-body.md) |
| 스킬(skill) | 특정 작업에 필요한 지시를 문서로 묶어, 그 작업을 맡았을 때 읽어 들이는 방식. | [11장](../11-extending-the-body.md) |
| 지연 로딩(deferred loading) | 도구 전체 스키마를 처음부터 넣지 않고 필요한 도구의 스키마를 나중에 불러오는 방식. | [11장](../11-extending-the-body.md) |
| 훅(hook) | 파일 수정 등 정해진 이벤트가 일어났을 때 하네스가 실행하는 코드. | [11장](../11-extending-the-body.md) |
| 재실행(replay) | 실제 요청을 기록해 뒀다가 그대로 또는 일부를 바꿔 다시 보내 차이를 살피는 방법. | [12장](../12-debugging-the-array.md) |
| 가드레일(guardrail) | 허용 범위를 벗어난 행동을 하네스가 막거나 사람의 승인으로 넘기는 장치. | [13장](../13-reflexes-and-guardrails.md) |
| 샌드박스(sandbox) | 실행 프로세스가 접근할 수 있는 파일, 권한, 자원 등의 범위를 제한하는 환경. | [13장](../13-reflexes-and-guardrails.md) |
| RAG(검색 증강 생성) | 검색으로 찾은 텍스트를 모델의 입력에 함께 넣어 답변의 근거로 삼게 하는 방식. | [15장](../15-rag.md) |
| 푸시와 풀(push and pull) | 푸시는 하네스가 판단해 모델 호출 전에 넣는다. 풀은 모델이 작업 도중 도구로 필요한 자료를 가져온다. | [15장](../15-rag.md) |
| 워크트리(worktree) | 한 Git 저장소에서 별도의 디렉터리에 체크아웃한 작업 공간. 각 에이전트가 파일을 고치는 작업 공간을 나눌 수 있다. | [부록 B](../appendix-b-worktrees-and-isolation.md) |
| 계획 모드(plan mode) | 실행에 앞서 탐색하고 계획을 작성하는 동안 하네스가 쓸 수 있는 도구를 제한하는 상태. | [부록 C](../appendix-c-modes-and-plan-mode.md) |
| 속도 제한(rate limit) | API가 일정 시간에 허용하는 호출량의 한도. Claude Messages API는 분당 요청 수와 입력·출력 토큰 수를 각각 제한한다. | [부록 D](../appendix-d-retries-rate-limits-streaming.md) |
| 백오프(backoff) | 요청을 다시 보낼 때 시도 사이의 대기 시간을 늘려 혼잡을 줄이는 방식. | [부록 D](../appendix-d-retries-rate-limits-streaming.md) |
| 스트리밍(streaming) | 응답 전체가 끝날 때까지 기다리지 않고 도착하는 조각부터 처리하는 방식. | [부록 D](../appendix-d-retries-rate-limits-streaming.md) |
