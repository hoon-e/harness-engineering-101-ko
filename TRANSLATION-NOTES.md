# Harness Engineering 101 한국어판 용어 검수 메모

이 문서는 Isuru Wijesiri의 [《Harness Engineering 101》 1.1판](https://github.com/IsuruMaduranga/harness-engineering-101/tree/745c4338c3bcc08b98fcb701420b078336a97b31) 한국어판에서 주요 용어와 표현을 어떻게 옮겼는지 설명한다. AI 보조 번역을 원문과 대조한 뒤, 한국어 기술 독자에게 원문의 뜻이 자연스럽게 전달되도록 단어와 서술어를 다듬었다.

## 주요 용어

| 원어 | 한국어판 표기 | 해당 문맥에서의 뜻과 선택 이유 |
|---|---|---|
| context window | 컨텍스트 윈도우 | 모델이 한 번의 호출에서 쓸 수 있는 토큰 한도를 뜻한다. 국내 개발자 글과 한국어 공식 문서에서 확인한 표기를 썼다. [Claude 문서](https://platform.claude.com/docs/ko/build-with-claude/context-windows) · [카카오페이 기술 블로그](https://tech.kakaopay.com/post/ai-agent-1/) |
| harness | 하네스 | 메시지 배열을 관리하고 모델이 요청한 도구를 실행할지 결정하는 프로그램이다. 원문의 두뇌와 몸 비유를 살렸다. [1장](src/01-its-just-a-json-array.md) · [OpenAI 기술 글](https://openai.com/ko-KR/index/harness-engineering/) |
| prefix / cache breakpoint | 접두사 / 캐시 중단점 | 접두사는 프롬프트의 시작부터 한 지점까지 이어지는 부분이고, 캐시 중단점은 그 부분을 어디까지 캐시에 넣을지 표시하는 위치다. [5장](src/05-caching.md) · [Claude 캐싱 문서](https://platform.claude.com/docs/ko/build-with-claude/prompt-caching) |
| compaction | 컨텍스트 압축 | 오래된 대화 내용을 요약으로 바꿔 작업에 필요한 정보를 남기고 토큰 여유를 확보하는 방식이다. [6장](src/06-context-is-a-budget.md) · [Claude 압축 문서](https://platform.claude.com/docs/ko/build-with-claude/compaction) |
| context rot | context rot | 컨텍스트가 길어질 때 모델이 앞선 지시나 정보를 놓치는 현상이다. 원어를 쓰고, 6장의 사례로 뜻을 풀었다. [6장](src/06-context-is-a-budget.md) · [Chroma 연구](https://www.trychroma.com/research/context-rot) |
| steering | 스티어링 | 작업 중인 에이전트에 새 정보를 전달해 이후 판단의 방향을 조정하는 방식이다. [8장](src/08-steering.md) |
| rate limit | 속도 제한 | 일정 시간 동안 얼마나 API를 쓸 수 있는지를 가리킨다. 부록 D에서는 요청에 담긴 토큰이 많을 때 분당 토큰 한도에 더 빨리 닿는다는 설명을 살렸다. [부록 D](src/appendix-d-retries-rate-limits-streaming.md) · [Claude API 문서](https://platform.claude.com/docs/ko/api/rate-limits) |

## 표현 검수 예시

- 모델이 외부 작업을 한 것처럼 보이는 문장에서 “실제로는 다른 프로그램이 동작했다”로 옮겨 실제 동작의 주체를 드러냈다. [1장](src/01-its-just-a-json-array.md)
- 캐시 중단점이 옮겨 간다는 표현은 “세 번째 중단점의 위치는 라운드마다 바뀐다”로 풀어 무엇이 달라지는지 밝혔다. [5장](src/05-caching.md)
- “이벤트에 반응하는 하네스”라고 써 하네스가 이벤트를 받아 처리한다는 뜻을 살렸다. [8장](src/08-steering.md)
