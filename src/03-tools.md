# 3장. 도구는 JSON을 함수에 연결한다

> Isuru Wijesiri가 쓴 《Harness Engineering 101》 1.1판([커밋 `745c433`](https://github.com/IsuruMaduranga/harness-engineering-101/commit/745c4338c3bcc08b98fcb701420b078336a97b31))의 비공식 한국어 번역입니다. AI의 도움을 받아 번역했으며, 원작자의 허락을 받아 무료로 비상업적 용도에 한해 배포합니다. 원작자는 이 번역을 검토하지 않았습니다.
>
> [영어 원서](https://isuruwijesiri.com/harness-engineering-101/) · [원본 저장소](https://github.com/IsuruMaduranga/harness-engineering-101) · [공개 허락](https://github.com/IsuruMaduranga/harness-engineering-101/issues/2#issuecomment-6577083238) · [본문 CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) · [예제 코드 MIT](https://github.com/IsuruMaduranga/harness-engineering-101/blob/745c4338c3bcc08b98fcb701420b078336a97b31/LICENSE-CODE)

*Harness Engineering 101, 1부 — API 너머에 마법은 없다. [목차](introduction.md) · [이전 장](02-the-brain.md) · [다음 장: 에이전트 루프](04-the-agent-loop.md)*

---

**문제.** 두뇌는 텍스트만 내보낼 수 있다. ‘테스트가 통과하는지 확인해 줘’라고 해도 기껏해야 짐작할 뿐이다. 직접 실행하거나 읽거나 건드릴 수 있는 게 없다.

**해결.** 모델이 정해진 형식으로 요청하면 프로그램이 실제 작업을 실행하게 한다. 도구의 원리는 이게 전부다. 오늘날 AI의 여러 기능은 그 어떤 기법보다 이 원리에 많이 의존한다. 양쪽에서 주고받는 건 결국 JSON이다.

## 두뇌와 몸이 지키는 약속

도구를 쓰려면 두뇌와 몸이 세 단계의 약속을 지켜야 한다.

1. 모델에 어떤 함수를 쓸 수 있는지 알려 준다. 함수 이름과 설명, 매개변수 스키마를 메시지와 함께 요청에 넣는다.
2. 모델은 문장으로 답하는 대신 **도구 호출**을 보낼 수 있다. 호출 블록에는 함수 이름과 JSON 형식의 인수가 들어 있다.
3. 프로그램이 실제 함수를 실행하고 출력을 **도구 실행 결과**로 배열에 넣는다. API를 다시 호출하면 모델은 그 결과를 보고 이어서 응답한다.

```mermaid
sequenceDiagram
    participant B as Brain (model)
    participant H as Harness (your code)
    participant W as World (filesystem, shell, ...)
    H->>B: messages + tool definitions
    B-->>H: tool_use: read_file {"path": "main.py"}
    H->>W: open("main.py").read()
    W-->>H: file contents
    H->>B: messages + tool_result: "import sys\n..."
    B-->>H: "The bug is on line 12: ..."
```

**모델이 하는 일은 실행을 요청하는 데까지다.** 도구 호출은 기계가 읽을 수 있게 작성한 정중한 요청이다. 그 요청을 받아들일지 판단하고 코드를 실행해 결과를 알리는 쪽은 하네스다. 에이전트가 할 수 있는 모든 일은 개발자가 작성해 공개하기로 한 함수에 달려 있다. 안전을 하네스에서 책임지는 이유도 여기에 있다(13장). 몸이 손을 움직인다.

## 실제로 주고받는 데이터

도구를 정의할 때는 이름과 설명, 인수의 JSON 스키마를 적는다.

```json
{
  "name": "read_file",
  "description": "Read a file from the local filesystem and return its contents.",
  "input_schema": {
    "type": "object",
    "properties": {
      "path": {"type": "string", "description": "Path to the file"}
    },
    "required": ["path"]
  }
}
```

모델이 볼 수 있는 문서는 이 설명이 전부다. 그래서 도구 설명을 잘 쓰는 것도 프롬프트 엔지니어링이다. 설명이 모호하면 모델은 도구를 잘못 쓴다.

모델이 도구를 쓰려 할 때는 텍스트 대신 `tool_use` 블록을 응답에 넣는다. 텍스트와 함께 보낼 수도 있다.

```json
{
  "role": "assistant",
  "content": [
    {"type": "text", "text": "Let me look at the file first."},
    {"type": "tool_use", "id": "toolu_01A", "name": "read_file",
     "input": {"path": "main.py"}}
  ]
}
```

함수를 실행한 뒤 그 결과를 다음 `user` 메시지로 추가한다.

```json
{
  "role": "user",
  "content": [
    {"type": "tool_result", "tool_use_id": "toolu_01A",
     "content": "import sys\n\ndef main():\n    ..."}
  ]
}
```

그다음 전체 배열을 다시 POST한다. 두 가지를 기억해 두자. 첫째, 도구 실행 결과는 `user` 메시지에 실린다. 모델 입장에서는 바깥 세계가 사용자 채널로 응답한 셈이다. 둘째, 1장의 루프에 새 블록 유형 하나만 들어갔다. 전송 형식은 그대로다.

2장에서 살펴봤듯 모델은 수백만 건의 도구 호출 예시로 강화 학습을 했기 때문에 스키마에 맞는 깔끔한 JSON을 내보낸다. 자유 형식 텍스트를 파싱하며 형식이 맞길 바랄 필요가 없다. 최신 모델 제공업체는 인수를 JSON으로 파싱할 수 있다고까지 보장한다. (GPT-3.5 시절에는 프롬프트에 ‘반드시 JSON으로만 응답해’라고 사정했다. 모델이 사과부터 할 때를 대비해 정규식으로 답을 건져 내는 코드도 짰다. 함수 호출에서는 그 요령이 학습에 들어갔다. 차이는 그게 전부다.)

## 실습용 하네스 v2

[`harness/v2_tools.py`](https://github.com/IsuruMaduranga/harness-engineering-101/blob/745c4338c3bcc08b98fcb701420b078336a97b31/src/harness/v2_tools.py)는 v1에 도구 두 개를 더한다. 새 부분은 코드에 표시해 두었다.

```python
TOOLS = [                                            # NEW: the menu
    {"name": "read_file",
     "description": "Read a text file and return its contents.",
     "input_schema": {"type": "object",
                      "properties": {"path": {"type": "string"}},
                      "required": ["path"]}},
    {"name": "run_command",
     "description": "Run a shell command and return stdout+stderr.",
     "input_schema": {"type": "object",
                      "properties": {"command": {"type": "string"}},
                      "required": ["command"]}},
]

def execute_tool(name, args):                        # NEW: the dispatch
    """Map the model's JSON request to a real function call."""
    try:
        if name == "read_file":
            return open(args["path"]).read()
        if name == "run_command":
            out = subprocess.run(args["command"], shell=True,
                                 capture_output=True, text=True, timeout=60)
            return out.stdout + out.stderr
        return f"ERROR: unknown tool {name}"
    except Exception as e:
        return f"ERROR: {e}"                         # errors go BACK to the model
```

이제 `call_llm`은 요청 본문에 `"tools": TOOLS`도 담는다. 추가한 것은 도구 목록과 이름을 함수에 연결하는 디스패치 테이블뿐이다. ‘도구’라고 하면 별도의 기반 시스템이 필요할 것 같지만, 실제로는 딕셔너리에서 함수를 찾으면 된다.

`execute_tool`에서 눈여겨볼 부분이 있다. 예외를 잡은 뒤 다시 일으키지 않고 오류를 *문자열*로 반환한다. 그 문자열이 도구 실행 결과로 모델에 돌아간다. 2장에서 모델이 실패에 대응하도록 학습했다고 설명했다. 4장에서는 그 대응을 가능하게 하는 루프를 만든다. 도구 오류를 삼키거나 오류 때문에 루프가 죽으면 모델이 복구에 활용할 가장 좋은 단서를 놓친다.

v2는 한 턴에 도구 호출을 딱 한 번 처리하고 입력 프롬프트로 돌아간다. ‘이 디렉터리에 어떤 파일이 있어?’라고 물어보자. 모델이 `ls`를 인수로 넘겨 `run_command`를 호출하는 모습을 볼 수 있다. 그다음 ‘여기서 가장 큰 파일을 읽어 줘’처럼 두 단계가 필요한 일을 시켜 보면 실패한다. `ls`의 결과를 받아야 `read_file`을 호출할 수 있는데, 프로그램이 한 번 호출하고 나면 제어권을 사용자에게 넘기기 때문이다. 4장에서 이 문제를 해결한다.

## 사용자도 도구가 될 수 있다

도구가 ‘모델의 요청에 바깥 세계가 응답하는 방식’이라는 걸 이해하면, 사람도 그 바깥 세계의 일부로 볼 수 있다.

실제 서비스에서 쓰는 에이전트는 다음과 같은 도구를 열어 둔다.

```json
{
  "name": "ask_user_question",
  "description": "Ask the user a clarifying question when you are blocked on a decision only they can make.",
  "input_schema": {
    "type": "object",
    "properties": {
      "question": {"type": "string"},
      "options": {"type": "array", "items": {"type": "string"}}
    },
    "required": ["question"]
  }
}
```

구현은 질문을 화면에 띄우고 입력을 기다린 뒤, 답을 일반적인 도구 실행 결과로 돌려보내면 된다. 사람이 루프에 참여하는 **휴먼 인 더 루프(human-in-the-loop)**의 가장 단순한 형태다. 몸이 참고할 대상이 하나 늘었을 뿐이고, 파일 시스템과 통신할 때와 전송 형식은 같다. Claude Code의 객관식 질문 창이 바로 이 도구다. 별도 채널이나 특별한 동작이 들어갈 필요가 없다. 모델은 언제 파일을 읽어야 할지 배운 것과 같은 방식으로 언제 사람에게 물어야 할지 배웠다.

사람이 루프에 관여하는 또 다른 지점이 있다. 더 중요한 건 승인이다. ‘모델이 `rm -rf` 실행을 요청했다. 몸은 그 요청을 따라야 할까?’ 도구가 아니라 하네스가 내릴 결정이다. 13장에서 별도로 다룬다.

> **구조화 출력.** 작업을 시키는 대신 `{"sentiment": "negative", "score": 0.87}`처럼 기계가 읽을 수 있는 데이터로 모델의 *답변*을 받고 싶을 때도 있다. 모델 제공업체는 이를 위해 JSON 모드를 제공한다. 예전부터 쓰던 방법도 여전히 잘 통한다. 원하는 출력 형식을 입력 스키마로 갖는 `report_answer` 도구 하나를 정의하고 모델이 반드시 호출하게 한다. 도구는 아무것도 실행하지 않는다. 인수 자체가 출력이다. 구조화 출력과 도구 호출은 학습한 능력 하나를 서로 다른 목적에 쓰는 방식이다. 하나는 원하는 형태의 데이터를 얻고, 다른 하나는 작업을 요청한다.

> **서버 측 도구.** 하네스 코드가 없어도 실행되는 도구가 있다. Anthropic API에 `web_search`를 요청하면 *모델 제공업체*의 인프라가 요청을 처리하는 도중에 검색하고, 그 결과를 대화에 끼워 넣은 뒤 사용한 토큰에 대한 요금을 청구한다. 돌려받은 배열에는 도구를 실행한 라운드가 이미 처리돼 있다. 약속은 같다. 다만 개발자가 만들지 않은 팔다리로 제공업체의 몸이 일을 처리한 셈이다. 그만큼 제어권은 줄어든다. 서버 측 도구 호출에는 실행 조건을 걸거나 기록을 남기거나 내용을 바꿀 수 없다. 개발자가 만든 권한 시스템(13장)에도 호출이 보이지 않는다. 검색에는 편리하지만, 내 시스템에 손이 닿는 기능에 쓸 때는 한 번 더 생각해 볼 일이다.

## 정리

- 도구에는 세 가지 JSON 조각이 필요하다. 요청의 스키마, 응답의 `tool_use` 블록, 다음 메시지의 `tool_result` 블록이다.
- 모델이 요청하고 하네스가 실행하므로, 에이전트의 능력과 안전은 모두 하네스에 달려 있다.
- 도구에서 오류가 나면 예외를 일으키는 대신 도구 실행 결과에 텍스트로 담아 돌려보낸다.

v2는 한 번만 행동할 수 있다. 실제 작업에서는 사람이 단계마다 엔터를 누르지 않아도 모델이 행동하고 결과를 본 뒤 다시 행동해야 한다. 다음 장에서 해결할 문제다. 해결책에 붙은 이름은 거창하지만 코드는 네 줄이다.

*[다음: 4장 — 에이전트 루프](04-the-agent-loop.md)*
