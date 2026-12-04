# 1장. 결국 JSON 배열 하나다

> Isuru Wijesiri가 쓴 《Harness Engineering 101》 1.1판([커밋 `745c433`](https://github.com/IsuruMaduranga/harness-engineering-101/commit/745c4338c3bcc08b98fcb701420b078336a97b31))의 비공식 한국어 번역입니다. AI의 도움을 받아 번역했으며, 원작자의 허락을 받아 무료로 비상업적 용도에 한해 배포합니다. 원작자는 이 번역을 검토하지 않았습니다.
>
> [영어 원서](https://isuruwijesiri.com/harness-engineering-101/) · [원본 저장소](https://github.com/IsuruMaduranga/harness-engineering-101) · [공개 허락](https://github.com/IsuruMaduranga/harness-engineering-101/issues/2#issuecomment-6577083238) · [본문 CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) · [예제 코드 MIT](https://github.com/IsuruMaduranga/harness-engineering-101/blob/745c4338c3bcc08b98fcb701420b078336a97b31/LICENSE-CODE)

*Harness Engineering 101, 1부 — API 너머에 마법은 없다. [목차](introduction.md) · [다음 장: 두뇌](02-the-brain.md)*

---

2023년 말, 나는 [WSO2 MI Copilot](https://mi.docs.wso2.com/en/latest/develop/mi-for-vscode/wso2-integrator-copilot/overview/)을 만들고 있었다. WSO2의 Synapse 언어로 통합 소프트웨어를 개발할 때 쓰는 GitHub Copilot 같은 코딩 도우미였다. 모델은 GPT-3.5였다. 당시에는 에이전트도 캐싱도 없었고, 도구를 호출하는 사람도 드물었다. HTTP 엔드포인트에 메시지 배열을 보내면 정해진 형식의 텍스트가 돌아왔다. 그게 전부였다. 우리는 사용자의 프로젝트 전체를 배열에 담아 메시지를 보낼 때마다 다시 보냈다.

지금도 기본 동작은 그대로다. 코드를 고치고 풀 리퀘스트까지 올려 주는 에이전트도 결국 JSON 배열을 만들어 POST하고, 응답을 읽고, 배열을 갱신한 뒤 다시 POST하는 프로그램이다. 이 책은 여기서 출발한다.

LLM은 두뇌다. 텍스트를 받아 텍스트를 내보낼 뿐이다. 모델이 현실에서 뭔가 한 것처럼 보일 때, 실제로는 다른 프로그램이 동작했다. 그 프로그램이 두뇌를 둘러싼 몸, **하네스**다. 두뇌와 몸은 오직 JSON 배열로 소통한다.

하네스 엔지니어링은 이 배열을 만들고 관리하는 일이다. 이번 장에서는 배열 자체를 살펴본다.

## API 호출

SDK와 프레임워크를 모두 걷어 내면 최신 모델을 호출하는 코드는 이렇게 생겼다.

```python
import json, os, urllib.request

def call_llm(messages, system=""):
    body = {
        "model": "claude-sonnet-5",
        "max_tokens": 4096,
        "system": system,
        "messages": messages,
    }
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(body).encode(),
        headers={
            "content-type": "application/json",
            "x-api-key": os.environ["ANTHROPIC_API_KEY"],
            "anthropic-version": "2023-06-01",
        },
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())
```

인터페이스는 HTTP POST 한 번이면 된다. 딕셔너리 리스트를 보내면 딕셔너리가 돌아온다. 따로 소켓이나 세션을 관리하거나 핸드셰이크를 할 필요는 없다.

`messages` 배열은 대화 기록이다. 각 항목에는 `role`과 `content`가 있다.

```json
[
  {"role": "user", "content": "What does HTTP 418 mean?"},
  {"role": "assistant", "content": "It means the server is a teapot. ..."},
  {"role": "user", "content": "Is it ever used seriously?"}
]
```

배열을 보내면 모델이 그 뒤를 잇는다. 응답이 다음 `assistant` 메시지가 된다.

## 이 책에서 가장 중요한 문장

**API는 상태를 유지하지 않는다. 서버는 직전 호출을 기억하지 못한다.**

모델과 ‘대화’해도 제공업체 쪽에 대화가 쌓이는 건 아니다. 프로그램이 배열을 들고 있으면서 새 메시지를 추가하고, 매 턴 *전체 기록*을 다시 보낸다. 모델은 호출할 때마다 처음부터 대화 기록을 읽고 다음에 이어질 내용을 예측한다. 앞선 메시지를 자신이 썼다는 기억은 없다. 그저 기록의 절반쯤에 `assistant`가 붙어 있는 걸 보고 ‘내가 이렇게 말했나 보네’ 하고 이어 간다.

```mermaid
sequenceDiagram
    participant H as Harness (your program)
    participant A as API (stateless)
    H->>A: POST [msg1]
    A-->>H: reply1
    Note over H: append reply1, append msg2
    H->>A: POST [msg1, reply1, msg2]
    A-->>H: reply2
    Note over H: append reply2, append msg3
    H->>A: POST [msg1, reply1, msg2, reply2, msg3]
    A-->>H: reply3
    Note over A: remembers nothing,<br/>ever
```

이 원리를 이해하면 여러 개념이 간단해진다.

- ‘대화 메모리’란 프로그램이 리스트를 보관하는 일이다.
- ‘모델이 잊어버렸다’는 말은 그 내용이 배열에서 빠졌다는 뜻이다.
- ‘컨텍스트 관리’는 배열에 어떤 내용을 넣을지 정하는 일이다.
- **컨텍스트 윈도우(context window)**는 모델이 한 번의 호출에서 처리할 수 있는 토큰 한도다. 배열에 담을 수 있는 분량도 이 한도를 따른다.
- 배열이 커지면 비용도 늘어난다. 매 턴 다시 보내야 하기 때문이다. 5장에서 이 문제를 다룬다.

이 구조에서는 세션을 파일로 보관하면 된다. 코딩 에이전트에 `--resume` 옵션을 주면 디스크에서 JSON 배열을 읽어 와 그 뒤에 메시지를 추가한다. `/clear`를 입력하면 사실상 다음 코드가 실행된다.

```python
messages = []
```

초기화할 서버 세션은 따로 없다. Claude Code는 컴퓨터의 디렉터리에 세션을 JSONL 파일로 저장한다. 할 일 목록 앱을 만들어 봤다면 AI 에이전트의 세션을 관리하는 데 필요한 원리는 이미 알고 있는 셈이다.

## 누가 말하고 있는가

배열에 등장하는 화자는 몇 가지로 정해져 있다. 모델은 역할마다 다르게 반응하도록 학습된다. 여기서 말하는 ‘학습’의 뜻은 2장에서 설명한다.

- **`system`** — 모델이 어떤 역할을 맡고 어떤 규칙을 따라야 하는지 개발자가 지시한다. 모델은 사용자 텍스트보다 이 지시를 우선하도록 학습된다. Anthropic은 최상위에 `system` 필드를 둔다. OpenAI는 `system` 역할의 메시지를 쓰고, 더 최근에 나온 Responses API에서는 이 역할을 `developer`라고 부른다. 표기는 달라도 모두 하네스 개발자가 우선순위 높은 지시를 전달하는 통로다.
- **`user`** — 사람의 차례다. 뒤에서 하네스가 이 역할을 써서 대화 도중에 정보를 넣는 방법도 살펴본다.
- **`assistant`** — 모델이 앞서 보낸 응답이다. 프로그램이 이 응답을 직접 쓰지는 않지만, 모두 저장했다가 다시 보낸다. 다시 보내기 전에 응답을 바꿔도 모델은 알아차리지 못한다. 12장에서는 이 특성을 디버깅에 활용하고, 13장에서는 여기서 생기는 안전 문제를 다룬다.
- **도구 실행 결과** — 도구가 수행한 작업의 결과다. 3장에서 추가한다.

## 콘텐츠의 단위는 블록이다

처음에 `content`는 문자열이었다. 지금도 문자열을 쓸 수 있지만 최신 API에서는 유형이 지정된 블록의 리스트로도 보낼 수 있다.

```json
{
  "role": "user",
  "content": [
    {"type": "text", "text": "What's wrong with this screenshot?"},
    {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "iVBORw0KG..."}}
  ]
}
```

텍스트, 이미지(JSON에 직접 담긴 base64 바이트), PDF, 도구 호출, 모델의 추론 내용이 모두 블록이다. 모델이 이미지를 이해하게 됐을 때도 배열 구조는 그대로였다. 대신 새 블록 유형이 생겼다. 2장에서는 모델이 이미지 블록을 어떻게 처리하는지, 3장에서는 도구 블록을 설명한다. 앞으로 어떤 모달리티나 기능이 등장해도 같은 배열에 새 블록 유형으로 들어온다는 점을 기억하면 된다.

## 같은 언어, 다른 방언

실무에서 마주치는 전송 형식은 두 가지다. 겉모습만 다르다. 같은 대화를 두 형식으로 보내 보자.

**Anthropic Messages API**

```json
POST /v1/messages
{
  "model": "claude-sonnet-5",
  "max_tokens": 1024,
  "system": "You are a terse assistant.",
  "messages": [
    {"role": "user", "content": "Capital of Sri Lanka?"}
  ]
}
```

**OpenAI Chat Completions**

```json
POST /v1/chat/completions
{
  "model": "gpt-5.2",
  "messages": [
    {"role": "system", "content": "You are a terse assistant."},
    {"role": "user", "content": "Capital of Sri Lanka?"}
  ]
}
```

| 항목 | Anthropic | OpenAI (Chat Completions) |
|---|---|---|
| 시스템 프롬프트 | 최상위 `system` 필드 | 첫 메시지에 `system` 역할 지정 |
| 응답 위치 | `response.content` (블록 리스트) | `response.choices[0].message` |
| 도구 실행 결과 | `user` 메시지의 `tool_result` 블록 | `tool` 역할의 별도 메시지 |
| 발화 순서 | `user`와 `assistant`가 번갈아야 함 | 자유롭게 구성 가능 |

OpenAI의 최신 Responses API는 형식을 한 번 더 바꾼다. `messages`가 `input`으로 바뀌고 `developer` 역할이 생긴다. 선택하면 서버에 대화 기록을 보관할 수도 있다. 마지막 항목만 무상태 원칙에서 실질적으로 벗어난다. 제공업체가 배열을 보관해 주기 때문이다. Gemini도 고유한 표기를 쓴다. 결국 모두 역할이 지정된 블록을 순서대로 모아 한 번에 보내고 다음 내용을 한 번 받아 오는 방식이다.

그래서 하네스에서 모델 제공업체를 고르는 결정은 전체 구조에 미치는 영향이 작다. 핵심 구조는 배열이고, 방언의 차이는 직렬화 방식에 있다. 내가 Claude Code를 여러 제공업체에서 쓸 수 있도록 다시 만든 [One Code](https://github.com/IsuruMaduranga/one-code)에서 제공업체를 바꿔 끼울 수 있는 이유도 전송 형식 위의 구조가 같기 때문이다.

## 실습용 하네스 v1

이 장의 내용은 1분이면 읽을 수 있는 프로그램 하나에 다 들어 있다. [`harness/v1_chat.py`](https://github.com/IsuruMaduranga/harness-engineering-101/blob/745c4338c3bcc08b98fcb701420b078336a97b31/src/harness/v1_chat.py)는 ‘메모리’가 있는 채팅 클라이언트다.

```python
#!/usr/bin/env python3
"""하네스 v1. 채팅 루프에서 배열 자체가 대화 기록이다."""
import json, os, urllib.request

API_KEY = os.environ["ANTHROPIC_API_KEY"]
MODEL = "claude-sonnet-5"
SYSTEM = "You are a concise assistant."

def call_llm(messages):
    body = {"model": MODEL, "max_tokens": 4096,
            "system": SYSTEM, "messages": messages}
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(body).encode(),
        headers={"content-type": "application/json",
                 "x-api-key": API_KEY,
                 "anthropic-version": "2023-06-01"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())

def main():
    messages = []                                   # the entire "session"
    while True:
        user_text = input("\nyou> ").strip()
        if user_text in ("/quit", ""):
            break
        if user_text == "/clear":
            messages = []                           # "new conversation"
            continue
        messages.append({"role": "user", "content": user_text})
        reply = call_llm(messages)                  # resend EVERYTHING
        text = "".join(b["text"] for b in reply["content"]
                       if b["type"] == "text")
        messages.append({"role": "assistant", "content": reply["content"]})
        print(f"\nassistant> {text}")

if __name__ == "__main__":
    main()
```

30줄쯤 되는 이 코드에 앞으로 만들 하네스의 기본 구조가 이미 있다. 루프를 돌며 배열에 메시지를 더하고, 배열 전체를 보내고, 응답을 다시 추가한다. 코드를 실행해 대화한 다음, 턴이 끝날 때마다 `print(len(json.dumps(messages)))`를 실행해 보자. 길어지는 배열만큼 앞으로 낼 API 요금도 늘어난다.

**연습 문제** — `call_llm`을 OpenAI Chat Completions 형식에 맞게 바꿔 보자. 10분이면 할 수 있다. 얼마나 적은 부분만 바꾸면 되는지 확인하는 데 목적이 있다.

> **스트리밍은 어떨까?** 채팅 화면에 응답이 한 단어씩 나타날 때도 같은 POST를 사용한다. `"stream": true`가 추가될 뿐이다. 서버가 답변을 생성하면서 작은 조각으로 나누어 보낸다. 달라지는 건 응답을 표시하는 방식이다. 배열과 무상태 원칙은 그대로고, 답변이 나뉘어 도착한다. 이 책의 본문에서는 스트리밍을 다루지 않아도 설명에 지장이 없다. 실제로 필요할 때는 부록 D에서 전송 형식, 응답 조립, 응답 도중에 끊긴 연결 처리, 긴 요청에서 스트리밍이 필요한 이유를 확인할 수 있다.

## 몸이 맡는 일

하네스는 ‘JSON 배열을 관리하는 프로그램’이다. 배열을 관리한다는 게 단순한 정리 작업처럼 들릴 수 있지만, 실제로는 다음을 결정해야 한다.

- **배열에 무엇을 넣을지** — 사용자 텍스트, 파일 내용, 도구 실행 결과, 도중에 추가하는 지시 (3·6·8장).
- **배열에서 무엇을 뺄지** — 압축, 요약, 삭제 (6장).
- **배열 구조에서 무엇을 유지할지** — 순서와 바이트 단위의 동일성이 비용에 영향을 준다 (5장).
- **두뇌가 요청한 작업 중 무엇을 실제로 실행할지** — 권한, 가드레일, 샌드박스 (13장).
- **언제 두뇌를 멈추거나 깨울지** (8·9장).

몸은 두뇌에 무엇을 보여 줄지, 언제 끼어들지, 어떤 명령을 거부할지 결정한다. 시킨 대로만 움직이는 팔다리보다 반사 신경이 있는 몸에 가깝다.

이 책의 원리가 코딩 에이전트에만 적용되지 않는 이유도 여기에 있다. 코딩 하네스는 파일을 고치고 셸 명령을 실행할 손을 주고, 로봇 하네스는 모터를, 고객 지원 하네스는 문의 대기열을 준다. 몸은 각기 달라도 신경계에 해당하는 JSON 배열과 루프는 어디서나 같다. 글로 보여 주기 쉬워서 이 책에서는 코딩 에이전트의 몸을 만들지만, 여기서 소개하는 패턴은 다른 곳에도 적용할 수 있다.

## 정리

- LLM을 호출할 때는 상태를 유지하지 않는 HTTP POST로 매번 배열 전체를 보낸다.
- 메모리, 세션, 컨텍스트는 모두 프로그램의 배열에 있다. `/clear`는 `messages = []`이고, 재개는 파일을 읽는 일이다.
- 콘텐츠는 유형이 지정된 블록의 리스트다. 제공업체마다 API 표기가 달라도 기본 구조는 같다.

하네스에 기능을 붙이기 전에 POST의 반대편부터 살펴보자. 모델이 어떻게 학습됐는지 알면 이상해 보이는 행동 대부분을 설명할 수 있다.

*[다음: 2장 — 두뇌는 다음 토큰을 예측하는 블랙박스](02-the-brain.md)*
