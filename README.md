# KnowledgeHub

English / [简体中文](README.zh-CN.md)  
**Python · Java · Retrieval & evaluation**

Can a reader trace an answer back to the exact sentence it quotes? This local lab retrieves Markdown paragraphs, prepares a prompt and checks quotes against the retrieved passages. It runs offline with no API key.

## Try it

Run from the repository root with Python 3.10+.

```sh
python search_api.py --query "passage length"
python evidence.py p95
python evidence.py p95 --check example.json
python -m unittest -v
python evaluate.py
```

The citation example uses a hand-written answer. Change its quote to a made-up sentence and the checker exits with an error. It verifies literal text and source identity. A human still needs to judge whether the quote supports the claim.

## How it works

| Component | Implementation | Design choice |
| --- | --- | --- |
| [Search](search_api.py) | BM25 over paragraphs | English words and overlapping Chinese character pairs |
| [Evidence](evidence.py) | JSON prompt and quote validation | Skip prompt generation on zero matches |
| [Evaluation](evaluate.py) | Hit rate and reciprocal rank | Print each result so misses stay visible |
| [Java client](SearchClient.java) | JDK HTTP client | Encoded queries and bounded timeouts |

Start `python search_api.py` and run `java SearchClient.java p95` in another terminal with JDK 17+. The local endpoint [GET /search?q=p95&k=3](http://127.0.0.1:8765/search?q=p95&k=3) returns source IDs, passages and scores. The service scans all paragraphs per query and is intended for small local collections.

## One useful failure

On the [five sample passages](notes), seven of eight queries rank the target first. Both Hit@1 and MRR@3 are 0.875. Searching for `speed` misses the paragraph about `latency` even at k=3. Increasing k cannot recover a paragraph with no lexical overlap.

These eight hand-built checks are a regression fixture. They provide no estimate of performance on new documents.

## Project status

AI-generated starter implementation and tests for a learning project. Semantic retrieval and a larger held-out evaluation are planned.

## Optional local generation

With Ollama running on localhost and a local model already installed, replace MODEL_NAME with its name and run `python ask.py "What does p95 mean?" --model MODEL_NAME`. The [adapter](ask.py) sends the question and top passages to port 11434. Use trusted, locally hosted models and non-sensitive notes. No model is downloaded by the script.

Empty retrieval skips inference. Invalid JSON and unverifiable quotes suppress the answer. The status `quotes_located` means the source and exact text match, without judging whether the claim follows. [Adapter tests](test_ask.py) use simulated HTTP responses. The separate llama.cpp gateway route has been tested with a real model. See the [four-week practice guide](README.zh-CN.md).

## Live CPU run

[Run the local stack](https://github.com/Hikl3815/llm-eval#reproduce) and try `python gateway_client.py "What is reciprocal rank?"`. This route uses a [Java gateway](https://github.com/Hikl3815/llm-gateway) and llama.cpp. [Sentence selection](extractive.py) is available via the evaluation runner. See [ten real cases](https://github.com/Hikl3815/llm-eval) for failures including correct quotes with irrelevant answers. The original eight retrieval-only queries above are a separate fixture.
