import json
import unittest
from unittest.mock import patch

from startrail.web import create_app


@patch("startrail.narrator.HTTPConnection")
class NarrationTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["OLLAMA_MODEL"] = "local-test-model"
        self.client = self.app.test_client()

    def generate(self):
        return self.client.post("/generate-quest", json={"theme": "adventure", "difficulty": 3}).json

    def test_no_connection_by_default(self, http):
        self.app.config["OLLAMA_MODEL"] = ""
        self.assertEqual(self.generate()["source"], "procedural")
        http.assert_not_called()

    def test_model_cannot_replace_rules(self, http):
        response = http.return_value.getresponse.return_value
        response.status = 200
        line = "Ash drifts like snow over the gate."
        response.read.return_value = json.dumps({"response": line}).encode()
        result = self.generate()
        self.assertEqual(result["source"], "ollama")
        for fragment in (line, "defeat the dragon", "level 3 challenges"):
            self.assertIn(fragment, result["quest"])
        self.assertEqual(self.client.get("/last-quests").json, [result["quest"]])

    def test_timeout_and_malformed_output_fall_back(self, http):
        response = http.return_value.getresponse.return_value
        response.status = 200
        response.read.side_effect = [TimeoutError(), b'bad JSON', b'[]',
                                     b'{"response":"<img>Run away."}', b'{"response":42}']
        for _ in range(5):
            self.assertEqual(self.generate()["source"], "procedural")
        response.status = 503
        self.assertEqual(self.generate()["source"], "procedural")
