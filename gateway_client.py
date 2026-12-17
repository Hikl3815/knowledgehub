"""Run KnowledgeHub through the local Java gateway and llama.cpp."""
import json
from http.client import HTTPConnection
from argparse import ArgumentParser

from ask import ask, Index


def chat(prompt, model):
    data = {"model": model, "messages": [{"role": "user", "content": prompt}],
            "temperature": 0, "seed": 42, "stream": False, "max_tokens": 160,
            "response_format": {"type": "json_object"}}
    if prompt.startswith("Choose one sentence"):
        data["response_format"] = {"type": "json_object", "schema": {
            "type": "object", "properties": {"id": {"type": "integer"}},
            "required": ["id"], "additionalProperties": False}}
    conn = HTTPConnection("127.0.0.1", 18765, timeout=100)
    try:
        conn.request("POST", "/v1/chat/completions", json.dumps(data),
                     {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Gateway returned HTTP {response.status}")
        return json.loads(response.read())["choices"][0]["message"]["content"]
    finally:
        conn.close()


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--docs", default="notes")
    opts = parser.parse_args()
    print(json.dumps(ask(Index(opts.docs), opts.question, "local", chat),
                     ensure_ascii=False, indent=2))
