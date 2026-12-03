# 4장. 에이전트 루프

> Isuru Wijesiri가 쓴 《Harness Engineering 101》 1.1판([커밋 `745c433`](https://github.com/IsuruMaduranga/harness-engineering-101/commit/745c4338c3bcc08b98fcb701420b078336a97b31))의 비공식 한국어 번역입니다. AI의 도움을 받아 번역했으며, 원작자의 허락을 받아 무료로 비상업적 용도에 한해 배포합니다. 원작자는 이 번역을 검토하지 않았습니다.
>
> [영어 원서](https://isuruwijesiri.com/harness-engineering-101/) · [원본 저장소](https://github.com/IsuruMaduranga/harness-engineering-101) · [공개 허락](https://github.com/IsuruMaduranga/harness-engineering-101/issues/2#issuecomment-6577083238) · [본문 CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) · [예제 코드 MIT](https://github.com/IsuruMaduranga/harness-engineering-101/blob/745c4338c3bcc08b98fcb701420b078336a97b31/LICENSE-CODE)

*Harness Engineering 101, 1부 — API 너머에 마법은 없다. [목차](introduction.md) · [이전 장](03-tools.md) · [다음 장: 캐싱](05-caching.md)*

---

**문제.** v2 하네스는 도구 호출을 한 번 실행해 모델이 결과에 응답하게 한 뒤 사람에게 제어권을 넘긴다. ‘이 프로젝트에서 버그를 찾아 고쳐 줘’라고 하면 첫 단계에서 멈춘다. 두 번째 단계에 첫 단계의 결과가 필요한데, 대화를 이어 줄 주체가 없기 때문이다.

**해결.** 대화가 저절로 이어지도록 루프를 돌린다.

이 장의 내용은 사실 이게 전부다. 처음부터 분명히 말하는 이유는 이쯤부터 업계에서 쓰는 말이 거창해지기 때문이다. ‘에이전틱 AI’, ‘자율 시스템’, ‘오케스트레이션’이라는 말이 코드에서는 이렇게 생겼다.

```python
while True:
    reply = call_llm(messages)
    messages.append(assistant_message(reply))
    if reply["stop_reason"] != "tool_use":       # model is done talking
        break
    results = [execute_tool(b) for b in tool_calls(reply)]
    messages.append(tool_results_message(results))
```

모델을 호출한다. 도구 사용을 요청하면 도구를 실행한 뒤 결과를 배열에 넣고 모델을 다시 호출한다. 요청이 멈출 때까지 반복한다. **에이전트는 채팅 응답 생성을 감싸는 while 루프다.** 이 책의 나머지 내용은 전부 이 루프를 보완하는 방법이다.

## 이렇게 작은 루프로 많은 일을 할 수 있는 이유

루프가 너무 단순해서 코딩 에이전트가 코드베이스를 탐색하고 계획을 세우고, 오류가 나면 방법을 바꿔 일을 끝내는 데 어떻게 쓰이나 싶을 수 있다. 2장에서 모델이 바로 이런 여러 단계의 작업을 강화 학습으로 연습했다는 점을 떠올려 보자. 결과를 관찰하고 다음 행동을 정하는 패턴이다. 판단하는 쪽은 두뇌다. 루프는 모델이 학습한 대로 행동할 수 있게 결과를 계속 돌려준다.

이를 알고 나면 어디에 공을 들여야 할지 알 수 있다. 에이전트가 일을 잘 못하면 처음 만드는 사람은 오케스트레이션부터 추가한다. 단계 순서를 하드코딩하고 계획 모듈이나 상태 머신으로 모델을 감싼다. 대개는 배열을 고치는 편이 낫다. 도구 설명을 명확하게 쓰고, 더 나은 오류 메시지를 보내고, 작업에 맞는 컨텍스트를 넣는 식이다. 루프 자체를 더 똑똑하게 만들어야 할 일은 드물지만, 메시지는 더 잘 써야 한다. 10장에서 프레임워크를 살펴보며 이 이야기를 다시 한다.

## 종료 사유로 루프를 멈출 때를 판단한다

API 응답에는 모델이 왜 생성을 멈췄는지 알려 주는 `stop_reason`이 있다. 루프는 이 필드의 값에 따라 다음 행동을 고른다.

| `stop_reason` | 뜻 | 루프가 할 일 |
|---|---|---|
| `tool_use` | ‘도구를 실행해 줘’ | 실행하고 결과를 배열에 추가한 뒤 계속 진행 |
| `end_turn` | ‘끝났어’ | 루프를 끝내고 사용자에게 텍스트 표시 |
| `max_tokens` | 응답이 길이 한도에 도달함 | 이어지는 내용이 잘렸으므로 한도를 높여 다시 요청하거나 이어서 생성 |
| `refusal` / 안전상 중단 | 모델이 거절함 | 루프를 끝내고 메시지 표시 |

핵심 상태는 두 가지다. `tool_use`는 턴이 아직 진행 중이라는 뜻이고, `end_turn`은 두뇌가 작업을 마쳤다고 판단했다는 뜻이다. 에이전트의 ‘턴’은 사용자 요청 하나를 받아 `end_turn`에 이르기까지 모델과 도구를 오가며 진행하는 모든 라운드를 아우른다. ‘테스트를 고쳐 줘’라는 요청 한 번에 API가 40번 호출될 수 있다. 사용자는 답변 하나를 보지만, 그사이 배열은 40번 왕복했다. (1장에서 설명했듯 배열 전체를 40번 다 보냈다. 5장에서 다시 다룬다.)

```mermaid
flowchart TD
    U[user message] --> A[append to array]
    A --> C[call LLM]
    C --> S{stop_reason?}
    S -- tool_use --> E[execute each tool call]
    E --> R[append tool_results]
    R --> C
    S -- end_turn --> D[show reply, wait for user]
    D --> U
```

## 오류는 다음 행동의 단서다

에이전트를 만들 때 생기는 가장 의외의 습관은 도구 실패를 모델에 알려 줄 정보로 여기는 것이다.

일반 소프트웨어에서는 *프로그래머*가 예외를 해결한다. 에이전트에서는 명령 실패를 *모델*이 해결한다. 모델은 이런 일에 능하다. 컴파일러 오류나 스택 트레이스, ‘파일을 찾을 수 없음’ 같은 메시지를 도구가 내놓은 그대로 돌려주면, 모델은 이를 읽고 경로의 오타를 고치거나 빠진 패키지를 설치하거나 다른 방법을 시도한다. 에이전트는 스스로 디버깅할 수 있다. 루프가 실패 사실을 전달할 때만 가능한 일이다.

내가 코드를 검토할 때 마주치는 실수 세 가지를 가장 드문 것부터 나열하면 이렇다.

- **도구에서 오류가 나면 루프가 죽는다.** 모델은 무슨 일이 있었는지도 모르는 채 턴이 끝난다.
- **오류를 삼키고** ‘명령 실패’처럼 모호한 말만 돌려준다. 모델이 가장 필요로 하는 단서를 의미 없는 메시지로 바꿔 버린 셈이다.
- **하네스에서 조용히 고친다.** 맞을 것 같은 인수를 짐작해 다시 시도하는 식이다. 그러면 모델이 아는 상태와 실제 상태가 달라진다. 모델은 상황이 바뀐 줄도 모르고 다음 작업을 진행한다.

내가 따르는 원칙은 단순하다. 도구 실행 결과에는 실제 출력이나 실제 오류를 그대로 담는다. 오류에는 오류임을 표시하고, 사람이 보고 조치할 수 있을 만큼 자세한 정보를 넣는다. 모델에도 같은 수준의 정보를 준다.

나는 MI Copilot의 에이전트 모드를 만들다가 이 원칙을 배웠다. 파일 쓰기에 실패했지만 모델은 그 사실을 전혀 몰랐다. 모델은 쓰기에 성공했다고 가정하고, 예상한 내용이 들어 있지 않은 파일을 계속 수정했다. 이 상황을 감지할 안전장치도 없어서 모델은 파일을 망가뜨렸다.

루프에는 최대 라운드 수를 정해야 한다. 예를 들어 50번이라고 정한다. 실패하는 두 접근법을 번갈아 시도하는 모델에 한도를 두지 않으면 API 예산을 끝없이 써 버린다. 한도에 닿으면 멈추고 사용자에게 알린다. 이 한도는 모델을 위한 게 아니라 하네스를 운영하는 사람이 실패를 감지하기 위한 신호다.

## 에이전트 루프의 전신 ReAct

**ReAct**라는 이름을 접할 일이 있을 것이다. 2022년 논문의 ‘Reasoning + Acting’에서 나온 말이다. 지금 만드는 루프와 어떤 관계인지 짚어 보자.

모델이 도구 사용을 학습하기 전에는 프롬프트에서 응답 형식을 지정해 에이전트처럼 움직이게 했다. 모델에 다음처럼 엄격한 패턴으로 답하라고 지시했다.

```
Thought: I should check what files exist here.
Action: run_command["ls"]
Observation: main.py  test_main.py
Thought: Now I should read main.py.
Action: ...
```

하네스는 문자열 매칭으로 `Action:` 줄을 읽어 작업을 실행하고, `Observation:` 줄을 만들어 덧붙인 뒤 모델을 다시 호출했다. 지금 만든 루프와 구조는 같았다. 다만 자연어로 도구 사용 규약을 적어 놓고 모델이 잘 따라 주길 바라는 수밖에 없었다. 모델이 표현을 바꿀 때마다 루프가 깨졌고, 그런 일은 자주 일어났다.

ReAct를 알아 둘 이유는 두 가지다. 우선 ‘추론하고 행동한 뒤 관찰한다’는 순환이 2장에서 설명한 강화 학습을 통해 모델에 자리 잡았다. 모델에 내장된 도구 호출은 프롬프트에 적던 ReAct를 가중치로 옮긴 것이다. 순환 구조는 남기고 문자열 파싱은 덜어 냈다. 또 지금 ReAct 방식의 프롬프트를 가르치는 프레임워크나 튜토리얼을 만났다면, 도구 사용을 학습하지 않은 모델을 대상으로 한 기법이거나 보기보다 오래된 자료일 가능성이 있다. 최신 모델에서는 추론(Thinking 블록), 행동(`tool_use` 블록), 그리고 이 루프를 기본으로 쓸 수 있다.

## 실습용 하네스 v3

[`harness/v3_agent.py`](https://github.com/IsuruMaduranga/harness-engineering-101/blob/745c4338c3bcc08b98fcb701420b078336a97b31/src/harness/v3_agent.py)는 v2를 본격적인 에이전트로 만든다. 달라지는 핵심 부분은 다음과 같다.

```python
def run_turn(messages):
    """One user turn = as many model/tool rounds as the task needs."""
    for _ in range(MAX_ROUNDS):                      # NEW: the agent loop
        reply = call_llm(messages)
        messages.append({"role": "assistant", "content": reply["content"]})
        for block in reply["content"]:
            if block["type"] == "text" and block["text"].strip():
                print(f"\nassistant> {block['text']}")

        if reply["stop_reason"] != "tool_use":       # done: hand back to user
            return

        results = []                                 # run EVERY requested tool
        for block in reply["content"]:
            if block["type"] == "tool_use":
                print(f"[tool] {block['name']}({json.dumps(block['input'])})")
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block["id"],
                    "content": execute_tool(block["name"], block["input"]),
                })
        messages.append({"role": "user", "content": results})
    print("\n[harness] hit MAX_ROUNDS, stopping this turn")
```

v3에는 `write_file` 도구도 하나 추가된다. 이제 에이전트는 바깥 세계를 관찰하는 데서 그치지 않고 바꿀 수도 있다. 도구 세 개와 루프 하나, 총 90줄쯤 되는 프로그램이 실제 작업을 해낸다. 작은 저장소를 골라 ‘이 저장소를 복제하고 테스트가 왜 실패하는지 찾아 고쳐 줘’라고 해 보자. 직접 만든 코드 90줄이 그 일을 해내는 모습을 보면 이 분야가 더는 신비롭게 느껴지지 않는다.

실행해서 화면을 지나가는 대화 기록을 보자. 도구 호출, 결과, 도구 호출, 결과, 그리고 텍스트가 이어진다. 이 흐름 자체가 에이전트다. 이제부터는 루프가 오래 돌거나 비용이 많이 들거나 엉뚱한 행동을 할 때도 제대로 작동하도록 관리하는 방법을 다룬다.

> **병렬 도구 호출.** 모델은 파일 세 개를 한꺼번에 읽는 것처럼 한 응답에 여러 도구를 요청하기도 한다. 그래서 코드는 API를 다시 호출하기 전에 모든 `tool_use` 블록을 모은다. `assistant` 메시지 하나에 대한 모든 결과는 ID를 맞춰 하나의 `user` 메시지로 돌려보내야 한다. 실행은 병렬로 해도 되지만 결과는 함께 전달한다.

## 정리

- 에이전트는 while 루프다. 모델을 호출하고, 요청받은 도구를 실행하고, 결과를 배열에 넣는 과정을 `end_turn`까지 반복한다.
- 사용자 턴 하나에 API를 수십 번 호출할 수 있으므로 라운드 수에 한도를 둔다.
- 도구가 실패했다는 사실도 모델의 입력이다. 실패 메시지를 그대로 돌려보낸다.

루프가 동작하니 이제 비용을 따져 보자. 40라운드 동안 점점 커지는 배열 전체를 매번 다시 보낸다. 작업 중반에 배열이 50,000토큰에 이른다면, 사용자 요청 한 번에 40라운드를 거치며 입력 토큰을 약 200만 개 전송하게 된다. 프롬프트 캐싱으로 이 비용을 줄일 수 있다. 그래서 배열의 *순서*가 API 요금에 영향을 준다.

*[다음: 5장 — 캐싱에서 순서가 중요한 이유](05-caching.md)*
