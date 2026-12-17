import unittest
from search_api import Index
from extractive import select


class SelectorTests(unittest.TestCase):
    def answer(self, response):
        return select(Index("notes"), "p95", "demo", lambda *_: response)

    def test_bad_id(self):
        for x in ("true", "-1", "999", "null"):
            self.assertEqual(self.answer('{"id":' + x + '}')["status"], "unverified")

    def test_abstention(self):
        self.assertEqual(self.answer('{"id":0}')["status"], "abstained")

    def test_lookup(self):
        item = self.answer('{"id":2}')["claims"][0]
        self.assertIn("95th percentile", item["quote"])
        self.assertEqual(item["claim"], item["quote"])
