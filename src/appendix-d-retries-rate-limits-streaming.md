# 부록 D. 재시도, 속도 제한, 스트리밍

> Isuru Wijesiri가 쓴 《Harness Engineering 101》 1.1판([커밋 `745c433`](https://github.com/IsuruMaduranga/harness-engineering-101/commit/745c4338c3bcc08b98fcb701420b078336a97b31))의 비공식 한국어 번역입니다. AI의 도움을 받아 번역했으며, 원작자의 허락을 받아 무료로 비상업적 용도에 한해 배포합니다. 원작자는 이 번역을 검토하지 않았습니다.
>
> [영어 원서](https://isuruwijesiri.com/harness-engineering-101/) · [원본 저장소](https://github.com/IsuruMaduranga/harness-engineering-101) · [공개 허락](https://github.com/IsuruMaduranga/harness-engineering-101/issues/2#issuecomment-6577083238) · [본문 CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) · [예제 코드 MIT](https://github.com/IsuruMaduranga/harness-engineering-101/blob/745c4338c3bcc08b98fcb701420b078336a97b31/LICENSE-CODE)

*Harness Engineering 101, 부록 — 심화 주제. [목차](introduction.md)*

---

본문에서는 두 가지를 가정했다. `call_llm`은 언제나 응답을 반환하고, 스트리밍은 1장의 보충 설명에서 말했듯 당장 신경 쓸 일이 없다고 했다. 운영 환경에서는 호출이 제대로 끝나지 않는 일이 잦다. 사용자가 로딩 표시만 90초 동안 보고 있으면 스트리밍도 당장 해결할 문제가 된다. 이 부록에서는 무엇이 실패하고 어떻게 대응해야 하는지, 스트리밍으로 데이터가 실제 어떻게 전송되는지, 일반적인 재시도 요령이 LLM API에서 어디까지 통하는지 살펴본다. 이런 실무가 하네스를 이해하는 기본 틀을 바꾸지는 않아서 부록에 넣었다. 다만 데모를 실제 서비스로 만들려면 꼭 챙겨야 한다.

## 실패 유형

| 실패 | 신호 | 대응 |
|---|---|---|
| 과부하 / 서버 오류 | 500/529, 또는 Anthropic의 `overloaded_error` | 백오프를 적용해 재시도 |
| 속도 제한 초과 | 429, 흔히 `retry-after` 헤더가 함께 옴 | *헤더에 적힌 시간만큼* 기다렸다가 재시도 |
| 타임아웃 / 연결 끊김 | 응답 없음 | 아래 방법에 따라 안전하게 재시도 |
| 컨텍스트 길이 초과 | 이유를 명시한 400 | 재시도하지 않고 컨텍스트를 압축하거나(6장) 상위 호출자에게 오류 전달 |
| 잘못된 요청 | 그 밖의 400 오류 | 코드 버그이므로 재시도하지 않고 요청을 캡처(12장) |
| 인증 / 결제 | 401/403 | 중단하고 사람에게 알림 |

먼저 일시적인 실패와 계속될 실패를 구분한다. 529는 재시도하면 된다. 400을 재시도하면 같은 오류를 반복하면서 예산을 태우고 실제 원인을 묻어 버린다. 래퍼를 만들 때부터 이 둘을 구분해야 한다.

일반 API 클라이언트와 같은 방식을 쓰면 된다. 대기 시간을 1초, 2초, 4초처럼 지수적으로 늘리되 약간의 무작위 편차(지터)를 둔다. 그래야 여러 서브에이전트의 재시도가 한꺼번에 몰리지 않는다. `retry-after` 헤더가 있으면 그 값을 따르고, 전체 시도 횟수에 상한을 둔다. 더 시도할 수 없으면 ‘재시도 횟수를 모두 소진했다’는 메시지 대신 *마지막으로 발생한 실제 오류*를 알려 준다.

## 스트리밍이 실제로 동작하는 방식

1장의 보충 설명에서는 스트리밍을 써도 결과를 보여 주는 방식만 달라진다고 했다. 실제 전송 과정은 이렇다.

`"stream": true`를 설정하면 모델 제공업체가 HTTP 연결을 열어 둔 채 **서버 전송 이벤트**(SSE)를 보낸다. JSON 본문 하나를 보내는 대신 짧은 `data: {...}` 줄을 길게 이어 보낸다. 이벤트 하나하나가 응답의 조각이다. Anthropic의 스트림을 조금 단순화하면 다음과 같다.

```
event: message_start          → shell of the reply (id, model, empty content)
event: content_block_start    → block 0 begins (type: "text")
event: content_block_delta    → {"text": "The bug"}
event: content_block_delta    → {"text": " is on line"}
event: content_block_delta    → {"text": " 12: ..."}
event: content_block_stop     → block 0 done
event: message_delta          → stop_reason, output token usage
event: message_stop           → the reply is complete
```

OpenAI는 `choices[0].delta` 조각을 담은 청크를 연달아 보낸다. 이름은 달라도 방식은 같다. 하네스가 맡는 일은 조각을 *모아 조립하는 것*이다. 델타가 올 때마다 해당 블록 뒤에 붙인다. 스트림이 끝나면 스트리밍을 쓰지 않은 호출이 반환했을 `assistant` 메시지와 *정확히 같은* 메시지가 완성된다. 이 메시지를 배열에 추가하고 평소대로 루프를 돌린다. 스트리밍이 표시 방식만 바꾼다는 말의 정확한 뜻이 이것이다. 응답이 *전송되는* 방식만 달라지고 배열에 *저장하는* 내용은 같다. 모델도, `call_llm`을 호출하는 상위 코드도 스트리밍 여부를 알 필요가 없다.

실제로 마주치기 전에 알아 둘 점이 두 가지 있다.

- **도구 호출도 불완전한 JSON 조각으로 스트리밍된다.** `tool_use` 블록의 인수는 문자열 조각(`{"pa`, `th": "ma`, `in.py"}`)으로 전송된다. 블록이 완성되고 나서야 파싱할 수 있다. 따라서 도구 *실행*은 `content_block_stop`이 올 때까지 기다려야 한다. 인수가 도착하는 동안 어떤 도구를 호출하는지 사용자에게 보여 줄 수 있다는 점은 스트리밍의 장점이다. 조립이 덜 된 도구 호출은 절대 실행하면 안 된다. 불완전한 출력은 출력으로 취급하지 않는다는 이 부록의 원칙이 가장 중요한 순간이다.
- **요청이 커지면 스트리밍이 필수가 된다.** 모델 제공업체는 스트리밍을 쓰지 않는 요청에 타임아웃을 적용한다. 에이전트가 흔히 보내는 요청처럼 컨텍스트가 크고 출력이 길면 그 시간 한도를 넘길 수 있다. Anthropic은 `max_tokens` 값이 클 때 스트리밍을 요구하고, SDK는 오래 걸리는 호출에 내부적으로 스트리밍을 쓴다. 운영 환경의 하네스는 UI에서 델타를 쓸 일이 없어도 *모든* 응답을 스트리밍으로 받아 조립하게 된다. 실습용 하네스는 출력이 짧아서 스트리밍 없이도 쓸 수 있다.

화면에 표시할 필요가 없는 호출에도 스트리밍을 쓰는 이유는 첫 토큰이 도착하기까지 걸리는 시간으로 요청 상태를 알 수 있기 때문이다. 스트림에서 60초 동안 아무것도 오지 않는 경우와 모델이 오래 추론하는 경우를 구분할 수 있다. 모델이 추론하는 동안에는 추론 델타와 세분화된 이벤트가 계속 도착한다. 연결 하나로 답변을 받는 동시에 연결과 요청이 살아 있는지 확인할 수 있다.

## LLM API에서 따로 챙겨야 할 점

LLM API가 일반 HTTP 서비스와 다른 점이 네 가지 있다.

**API가 상태를 유지하지 않기에 재시도가 안전하다.** 1장에서 본 무상태 원칙이 여기서 힘을 발휘한다. 서버가 상태를 보관하지 않으므로 요청을 다시 보냈을 때 서버 상태에 미치는 효과는 첫 시도와 *같다*. API 수준에서는 ‘첫 시도가 중간까지 적용됐나?’를 걱정할 필요가 없다. 조심할 곳은 하네스의 루프다. 재시도에서 앞선 응답과 비슷한 것이 돌아왔다고 해서 같은 도구를 두 번 실행하면 안 된다. 루프 아래의 `call_llm` 계층에서 재시도하고 라운드 전체를 다시 돌리는 일은 피한다.

**속도 제한은 토큰 사용량에도 적용된다.** 모델 제공업체는 분당 입력 토큰과 출력 토큰을 따로 센다. 그래서 배열이 큰 에이전트는 *호출이 얼마 안 된 것 같은데도* 한도를 다 써 버린다. 부록 D와 6장이 연결되는 지점이다. 배열이 커져 분당 토큰 한도를 소진하면 429 오류가 나타난다. 7장처럼 병렬로 일을 여럿 나눠 맡기면 배열 크기가 클수록 한도를 더 빠르게 소진한다. 그래서 운영 환경의 하네스는 서브에이전트 생성 로직보다 위에서 동시 실행 수에 상한을 두고 토큰 예산을 공유하며, 그 아래에서는 백오프를 적용한다.

**스트리밍은 응답 *도중에도* 실패할 수 있다.** 1장의 보충 설명에서 미뤄 둔 실질적인 문제다. `"stream": true`를 쓰면 답변이나 도구 호출을 절반쯤 받은 뒤 연결이 끊길 수 있다. 원칙은 간단하다. 불완전한 출력은 출력으로 취급하지 않는다. 스트림이 끊기면 요청이 실패한 것으로 본다. 조각을 버리고 모델의 응답인 것처럼 배열에 넣지 않는다. 잘린 도구 호출을 ‘되는 데까지’ 실행하는 것은 통신 처리 때문에 13장에서 본 최악의 상황이 생기는 경우다. 그다음 호출 전체를 재시도한다. 모델 제공업체의 캐시 덕분에 부담이 크지 않다. 재시도하면 이미 보낸 접두사가 캐시에 적중하므로(5장) 같은 요청을 원래 비용의 일부만 내고 다시 보낼 수 있다. 무상태 원칙과 프롬프트 캐싱이 함께 적용되므로 호출 전체를 다시 시도하는 방식이 구조에도 맞고 비용도 아낀다.

**긴 요청에는 넉넉한 타임아웃이 필요하다. 어느 쪽에서 끊었는지도 구분해야 한다.** 최신 모델이 큰 배열을 두고 깊게 추론하면 정상적으로도 몇 분이 걸릴 수 있다. REST API에 맞춘 타임아웃으로는 정상적인 요청도 끊어 버린다. 한도를 넉넉하게 잡자. 이때 스트리밍이 운영에 도움이 된다. 첫 토큰이 도착하기까지 걸리는 시간으로 상태를 가늠하고, 스트림이 멈춘 경우와 모델이 오래 추론하는 경우를 구별할 수 있다. 요청이 *하네스 쪽에서* 끊기면 캡처에 하네스 쪽에서 끊겼다고 적는다. 12장의 캡처에는 실패와 재시도도 기록해야 한다. 그래야 소켓 설정이 원인인 문제를 모델의 이상 행동으로 오해하고 디버깅하느라 헤매지 않는다.

## 재시도 래퍼

에필로그에서 만든 하네스를 그대로 쓸 수 있다. 연결을 열던 한 줄만 재시도할 수 있는 호출로 바꾼다. 실행 파일 전체는 [`harness/appendix-d/harness.py`](https://github.com/IsuruMaduranga/harness-engineering-101/blob/745c4338c3bcc08b98fcb701420b078336a97b31/src/harness/appendix-d/harness.py)에 있고, 전과 똑같이 `python3 harness.py`로 실행한다. 일시적인 네트워크 오류가 발생해도 프로그램이 바로 종료되지 않는다. 짧은 함수 두 개가 이 일을 맡는다.

```python
RETRYABLE_STATUS = {408, 409, 429, 500, 502, 503, 504, 529}

class ApiError(Exception):
    def __init__(self, kind, status=None, retry_after=None, body=""):
        super().__init__(f"{kind} error (status={status}): {body[:200]}")
        self.kind = kind             # "http" = a status came back; "network" = nothing did
        self.status = status
        self.retry_after = retry_after
        self.retryable = kind == "network" or status in RETRYABLE_STATUS

def call_once(body):
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(body).encode(),
        headers={"content-type": "application/json", "x-api-key": API_KEY,
                 "anthropic-version": "2023-06-01"})
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:          # the server answered, with an error
        after = e.headers.get("retry-after")
        raise ApiError("http", status=e.code,
                       retry_after=float(after) if after else None,
                       body=e.read().decode(errors="replace")) from e
    except (urllib.error.URLError, http.client.HTTPException, OSError) as e:
        raise ApiError("network", body=str(e)) from e   # dropped, refused, timed out

def call_with_retries(body, max_attempts=6):
    for attempt in range(max_attempts):
        try:
            return call_once(body)
        except ApiError as e:
            if not e.retryable or attempt == max_attempts - 1:
                raise                            # your problem, or out of tries
            delay = e.retry_after or min(30.0, 2 ** attempt) + random.random()
            time.sleep(delay)
```

`call_once`는 POST를 한 번 보내고 돌아온 응답, 오류 상태 코드, 소켓 끊김을 판별한다. 원하던 JSON을 반환하거나, ‘재시도’ 또는 ‘중단’으로 표시한 `ApiError`를 낸다. `call_with_retries`는 이를 루프에서 실행하며 재시도할 만한 오류만 다시 시도한다. 하네스 안의 `call_llm`은 전과 같이 요청 본문을 만들고 캐시 중단점을 설정하고 사용량을 한 줄로 출력한다. 네트워크 요청을 보내는 한 줄에서는 `urlopen`을 직접 호출하던 자리에 `call_with_retries(body)`를 쓴다.

실수하기 쉬운 줄이 두 곳 있다. 첫째는 `retryable`이다. 네트워크가 끊기거나 `RETRYABLE_STATUS`에 속하는 상태 코드가 나오면 다시 시도할 만하다. 400이나 401은 코드나 인증 키의 문제이므로 첫 시도에서 바로 예외를 낸다. 같은 요청을 다섯 번 시도하느라 실제 오류를 가릴 이유가 없다. 둘째는 `except`가 있는 줄이다. `urllib.error.URLError`에 더해 `http.client.HTTPException`도 잡는다. 실제로 가장 흔한 연결 끊김인 응답 도중의 `RemoteDisconnected`는 `HTTPException` 계열이라 `URLError`로 잡히지 않는다. `URLError`만 잡으면 이 루프를 만든 이유인 연결 끊김을 놓친다.

함수 하나로 처리할 수 없는 정책도 두 가지다. 병렬 실행을 나누는 계층 위에서 토큰 예산에 맞춰 동시 실행 수를 제한하고, 스트림이 중간에 끊기면 조각을 버리고 호출 전체를 다시 시도한다. 이게 전부다. 함수에 넣을 수 있는 기본 통신 처리는 SDK나 게이트웨이에 맡겨도 좋다. 10장에서 본 프레임워크의 기본 처리 기능을 쓰기 좋은 경우다. 어떤 방식을 택하든 정책은 하네스 개발자가 정한다.

## 정리

일시적인 실패와 재시도해도 해결되지 않는 실패를 구분하고, 일시적 오류만 재시도한다. API가 상태를 유지하지 않아 재시도에 따른 부작용은 없다. 도구를 두 번 실행하지 않으려면 재시도를 루프 아래에 둔다. 한도를 소진하는 것은 호출 횟수보다 컨텍스트 크기와 병렬 호출 수다. 한도를 토큰 단위로 재기 때문이다. 스트리밍으로 받은 조각은 응답이 끝나야 출력으로 취급할 수 있다. 요청을 캡처하듯 실패도 기록하자. ‘모델이 이상하다’고 생각한 일이 알고 보면 정상적으로 동작하지 않는 소켓 탓일 때도 있다.

*[목차](introduction.md)*
