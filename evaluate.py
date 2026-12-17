"""One relevant paragraph per query. A tiny regression set only."""
from search_api import Index

CASES = [
    ("passage length", "retrieval.md#1"),
    ("引用核对", "retrieval.md#2"),
    ("清理缓存", "retrieval.md#3"),
    ("reciprocal rank", "evaluation.md#1"),
    ("p95 latency", "evaluation.md#2"),
    ("response time", "evaluation.md#2"),
    ("source ranking", "retrieval.md#2"),
    ("speed", "evaluation.md#2"),
]


def evaluate(index, cases, k):
    scores = []
    for query, target in cases:
        ids = [row["source"] for row in index.search(query, k)]
        rank = ids.index(target) + 1 if target in ids else 0
        scores.append(1 / rank if rank else 0)
        print(query, "=>", rank or "miss", ids)
    return sum(bool(s) for s in scores) / len(scores), sum(scores) / len(scores)


if __name__ == "__main__":
    for k in (1, 3):
        hit, mrr = evaluate(Index("notes"), CASES, k)
        print(f"Hit@{k}={hit:.3f} MRR@{k}={mrr:.3f}")
