import json
import unittest
from unittest.mock import Mock, patch

from ask import Index, ask, generate


class AskTests(unittest.TestCase):
    def setUp(self):
        self.index = Index("notes")

    def test_no_matches_skip_inference(self):
        model = Mock()
        self.assertEqual(ask(self.index, "astronaut", "test", model)["status"], "no_matches")
        model.assert_not_called()

    def test_reject_invalid_output(self):
        for raw, expected in [('oops', 'invalid_json'), ('[]', 'unverified'),
                              ('{"claims":[]}', 'abstained'),
                              ('{"claims":[{"claim":"x","source":"evaluation.md#2","quote":"bogus"}]}',
                               'unverified')]:
            with self.subTest(raw=raw):
                result = ask(self.index, "p95", "test", Mock(return_value=raw))
                self.assertEqual(result, {"status": expected, "claims": []})

    @patch("ask.HTTPConnection")
    def test_local_contract(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status = 200
        claims = [{"claim": "A percentile", "source": "evaluation.md#2",
                   "quote": "95th percentile"}]
        response.read.return_value = json.dumps({"response": json.dumps({"claims": claims})}).encode()
        result = ask(self.index, "p95", "local")
        self.assertEqual(result, {"status": "quotes_located", "claims": claims})
        method, path, body, _ = connection.return_value.request.call_args.args
        self.assertEqual((method, path), ("POST", "/api/generate"))
        self.assertIn("evaluation.md#2", json.loads(body)["prompt"])
        connection.return_value.close.assert_called_once()

    @patch("ask.HTTPConnection")
    def test_model_not_found(self, connection):
        connection.return_value.getresponse.return_value.status = 404
        with self.assertRaisesRegex(ValueError, "404"):
            generate("test", "missing")
        connection.return_value.close.assert_called_once()
