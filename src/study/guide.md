# 학습 가이드

> Isuru Wijesiri가 쓴 《Harness Engineering 101》 1.1판([커밋 `745c433`](https://github.com/IsuruMaduranga/harness-engineering-101/commit/745c4338c3bcc08b98fcb701420b078336a97b31))의 비공식 한국어판에 딸린 학습 자료입니다. 한국어판은 AI의 도움을 받아 번역했으며, 원작자의 허락을 받아 무료로 비상업적 용도에 한해 배포합니다. 원작자는 이 번역을 검토하지 않았습니다.
>
> [영어 원서](https://isuruwijesiri.com/harness-engineering-101/) · [원본 저장소](https://github.com/IsuruMaduranga/harness-engineering-101) · [공개 허락](https://github.com/IsuruMaduranga/harness-engineering-101/issues/2#issuecomment-6577083238) · [본문 CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) · [예제 코드 MIT](https://github.com/IsuruMaduranga/harness-engineering-101/blob/745c4338c3bcc08b98fcb701420b078336a97b31/LICENSE-CODE)

**한국어판 편집자 [hoon-e](https://github.com/hoon-e)가 AI의 도움을 받아 작성한 학습 자료입니다.**

파이썬으로 파일을 읽고 함수를 호출할 수 있다면 예제를 따라갈 수 있다. 각 단계에서 먼저 무엇이 막혔는지 살펴보고, 코드가 배열과 실행 결과를 어떻게 바꾸는지 확인해 보자.

| 단계 | 읽을 장 | 읽으면서 확인할 것 |
|---|---|---|
| 대화와 도구 연결 | [1~4장](../01-its-just-a-json-array.md) | 메시지 배열에 사용자의 말과 모델 응답을 하나씩 붙여 본다. 한 번에 끝나지 않는 작업에서 도구 실행 결과가 왜 다음 요청에 들어가야 하는지 설명한다. |
| 비용과 긴 작업 | [5~9장](../05-caching.md) | 배열 앞부분을 고치는 경우와 끝에 붙이는 경우를 비교한다. 큰 결과를 자르거나, 작업을 별도 컨텍스트에 맡기거나, 이벤트가 생겼을 때 알림을 붙이는 시점을 따져 본다. |
| 기능과 관찰 | [10~12장](../10-frameworks-are-wrappers.md) | MCP로 도구를 연결하거나 스킬을 읽을 때 어떤 정보가 최종 배열에 들어오는지 확인한다. 모델이 받은 내용과 하네스가 남긴 기록을 구분한다. |
| 안전과 데이터 | [13~15장](../13-reflexes-and-guardrails.md) | 프로그램이 직접 거부해야 할 요청을 골라 보고, 어떤 경우에 문서를 미리 붙일지와 모델이 필요할 때 찾게 할지를 비교한다. |
| 한 파일로 정리 | [에필로그](../16-epilogue-build-your-own.md) | `call_llm`, `run_loop`, `execute_tool`, `gate`를 따라 읽으면서 모델 호출부터 도구 실행까지의 순서를 적어 본다. |

## 예제 읽기와 실행

- [1장의 채팅 예제](../01-its-just-a-json-array.md)부터 시작한다. 전송되는 `messages`의 길이가 사용자 메시지와 모델 응답을 붙일 때 어떻게 달라지는지 확인한다.
- 모델 API를 실제로 호출하려면 Python 3.10 이상과 `ANTHROPIC_API_KEY`가 필요하다. API 사용량에 따라 요금이 발생할 수 있다. 코드를 읽거나 메시지 배열을 손으로 만들어 보는 데는 API 키가 필요 없다.
- [에필로그의 연습 문제](../16-epilogue-build-your-own.md)에서는 캐싱, 압축, 재실행, 제공업체 변경 등 필요한 항목부터 골라도 된다. 요청과 응답을 기록하는 실험에는 공유해도 되는 입력과 파일을 쓰자.

기억이 나지 않는 표현은 [용어집](glossary.md)에서 확인하고, 한 단계를 마치면 [복습 문제](review-questions.md)에 먼저 답한 뒤 해설을 읽어 보자. 비용에 맞춰 모델을 고르거나 병렬 작업을 격리하고, 계획 모드나 스트리밍을 구현할 때는 [부록 A~D](../introduction.md#부록--심화-주제)를 참고하면 된다.
