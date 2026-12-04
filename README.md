# Harness Engineering 101 한국어판

> Isuru Wijesiri가 쓴 《Harness Engineering 101》 1.1판([커밋 `745c433`](https://github.com/IsuruMaduranga/harness-engineering-101/commit/745c4338c3bcc08b98fcb701420b078336a97b31))의 비공식 한국어 번역입니다. AI의 도움을 받아 번역했으며, 원작자의 허락을 받아 무료로 비상업적 용도에 한해 배포합니다. 원작자는 이 번역을 검토하지 않았습니다.
>
> [영어 원서](https://isuruwijesiri.com/harness-engineering-101/) · [원본 저장소](https://github.com/IsuruMaduranga/harness-engineering-101) · [공개 허락](https://github.com/IsuruMaduranga/harness-engineering-101/issues/2#issuecomment-6577083238) · [본문 CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) · [예제 코드 MIT](https://github.com/IsuruMaduranga/harness-engineering-101/blob/745c4338c3bcc08b98fcb701420b078336a97b31/LICENSE-CODE)

**한국어판 번역·검수** [hoon-e](https://github.com/hoon-e). 공개된 번역은 번역자가 원문과 대조하며 검수하고 있습니다.

LLM 에이전트가 어떻게 동작하는지 실습용 파이썬 하네스를 만들며 살펴보는 책입니다.

**[GitHub에서 한국어판 읽기](src/introduction.md)**

## 학습 자료

한국어판 편집자 [hoon-e](https://github.com/hoon-e)가 AI의 도움을 받아 작성한 별도 자료입니다.

- [학습 가이드](src/study/guide.md)
- [용어집](src/study/glossary.md)
- [복습 문제](src/study/review-questions.md)

## 로컬에서 책 보기

[mdBook](https://github.com/rust-lang/mdBook)과 [mdbook-mermaid](https://github.com/badboy/mdbook-mermaid)를 설치한 뒤 저장소의 루트에서 실행합니다.

```sh
mdbook serve --open
```

`mdbook build`로 정적 사이트를 `book/`에 생성할 수 있습니다. 파이썬 예제와 원본 그림은 각각 [`src/harness/`](src/harness/)와 [`src/diagrams/`](src/diagrams/)에 있습니다. 예제의 설명용 docstring은 한국어로 옮겼습니다.

## 라이선스

- 원문과 한국어 번역 본문은 [CC BY-NC-ND 4.0](LICENSE)을 따릅니다. 번역본 공개에는 [원작자의 별도 허락과 조건](https://github.com/IsuruMaduranga/harness-engineering-101/issues/2#issuecomment-6577083238)이 적용됩니다.
- 예제 코드 및 그림 생성 코드는 [MIT 라이선스](LICENSE-CODE)를 따릅니다.

© 2026 Isuru Wijesiri.
