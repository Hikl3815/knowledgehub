import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen
from search_api import Index, handler


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = Index("notes")
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler(cls.index))
        cls.url = f"http://127.0.0.1:{server.server_port}"
        threading.Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(server.shutdown)

    def test_chinese(self):
        self.assertEqual(self.index.search("引用核对")[0]["source"], "retrieval.md#2")

    def test_miss(self):
        self.assertEqual(self.index.search("astronaut"), [])

    def test_top_k(self):
        self.assertEqual(len(self.index.search("cache latency", 1)), 1)

    def test_case(self):
        self.assertEqual(self.index.search("BM25"), self.index.search("bm25"))

    def test_http(self):
        with urlopen(self.url + "/search?q=p95", timeout=3) as response:
            self.assertEqual(json.load(response)["hits"][0]["source"], "evaluation.md#2")

    def test_errors(self):
        for path, code in [("/search", 400), ("/search?q=a&k=11", 400), ("/bad", 404)]:
            with self.assertRaises(HTTPError) as error:
                urlopen(self.url + path, timeout=3)
            self.assertEqual(error.exception.code, code)
