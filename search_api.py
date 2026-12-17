"""Local passage retrieval. Python 3.10+, standard library only."""
import argparse
import json
import math
import re
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def terms(text):
    for token in re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]+", text.casefold()):
        if token.isascii() or len(token) == 1:
            yield token
        else:
            yield from (token[i:i+2] for i in range(len(token)-1))


class Index:
    def __init__(self, folder):
        self.rows = []
        self.df = Counter()
        for path in sorted(Path(folder).glob("*.md")):
            for number, part in enumerate(path.read_text(encoding="utf-8").split("\n\n"), 1):
                counts = Counter(terms(part))
                if counts:
                    self.rows.append((f"{path.name}#{number}", part.strip(), counts))
                    self.df.update(counts.keys())
        if not self.rows:
            raise ValueError("No searchable Markdown paragraphs")
        self.avg = sum(c.total() for _, _, c in self.rows) / len(self.rows)

    def search(self, query, k=3):
        if not 1 <= k <= 10 or len(query) > 512:
            raise ValueError("Use k=1..10 and at most 512 characters")
        words = sorted(set(terms(query)))
        if not words:
            raise ValueError("Enter English or Chinese search terms")
        results = []
        for source, passage, counts in self.rows:
            norm = 1.2 * (0.25 + 0.75 * counts.total() / self.avg)
            score = 0
            for word in words:
                tf = counts[word]
                if tf:
                    idf = math.log((len(self.rows) + 1) / (self.df[word] + 0.5))
                    score += idf * tf * 2.2 / (tf + norm)
            if score:
                results.append(dict(source=source, passage=passage, score=score))
        return sorted(results, key=lambda r: (-r["score"], r["source"]))[:k]


def handler(index):
    class Search(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlsplit(self.path)
            if url.path != "/search":
                return self.reply(404, {"error": "Use /search"})
            try:
                params = parse_qs(url.query, max_num_fields=4)
                hits = index.search(params.get("q", [""])[0], int(params.get("k", ["3"])[0]))
            except ValueError:
                return self.reply(400, {"error": "Invalid q or k"})
            self.reply(200, {"hits": hits})

        def reply(self, status, payload):
            data = json.dumps(payload, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass  # Keep queries out of access logs.
    return Search


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--docs", default="notes")
    parser.add_argument("--query")
    args = parser.parse_args()
    index = Index(args.docs)
    if args.query is not None:
        print(json.dumps(index.search(args.query), ensure_ascii=False, indent=2))
    else:
        with ThreadingHTTPServer(("127.0.0.1", 8765), handler(index)) as server:
            print("http://127.0.0.1:8765/search?q=ranking")
            server.serve_forever()
