import json
import unittest
from pathlib import Path
from evidence import Index, check


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.hits = Index("notes").search("p95")
        self.claims = json.loads(Path("example.json").read_text(encoding="utf-8"))

    def test_exact(self):
        self.assertTrue(check(self.hits, self.claims))

    def test_wrong_source(self):
        self.claims[0]["source"] = "retrieval.md#1"
        self.assertFalse(check(self.hits, self.claims))

    def test_invented_quote(self):
        self.claims[0]["quote"] = "p95 is the mean."
        self.assertFalse(check(self.hits, self.claims))

    def test_empty(self):
        self.assertFalse(check(self.hits, []))
