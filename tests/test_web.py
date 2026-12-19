import unittest
from concurrent.futures import ThreadPoolExecutor

from startrail.web import create_app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.testing = True
        self.app.config["OLLAMA_MODEL"] = ""
        self.client = self.app.test_client()

    def post(self, theme="mystery", difficulty=2):
        return self.client.post("/generate-quest", json=dict(theme=theme, difficulty=difficulty))

    def test_mystery(self):
        response = self.post()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["theme"], "mystery")
        self.assertIn("level 2 challenges", response.json["quest"])
        self.assertIn(response.json["story"], response.json["quest"])
        self.assertIn("no-store", response.headers["Cache-Control"])

    def test_adventure(self):
        text = self.post("adventure", 3).json["quest"]
        self.assertIn("defeat the dragon", text)
        self.assertIn("level 3 challenges", text)

    def test_both_invalid(self):
        response = self.post("unknown", 6)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(set(response.json["fields"]), {"theme", "difficulty"})
        self.assertIn("1 to 5", response.json["error"])

    def test_both_required(self):
        for body in [{}, dict(theme="", difficulty=""), dict(theme=" ", difficulty=None)]:
            response = self.client.post("/generate-quest", json=body)
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.json["error"], "Both theme and difficulty are required.")

    def test_strict_types_and_boundaries(self):
        for value in [True, False, None, "3", " ", 1.5, 3.0, 0, -1, 6, [], {}]:
            with self.subTest(difficulty=value):
                self.assertEqual(self.post(difficulty=value).status_code, 400)
        for theme in [True, 0, None, [], {}, "  ", "<script>"]:
            with self.subTest(theme=theme):
                self.assertEqual(self.post(theme=theme).status_code, 400)
        for value in [1, 5]:
            self.assertEqual(self.post(difficulty=value).status_code, 200)

    def test_malformed_and_non_object(self):
        for data in ["", "{", "true", "null", "[]", '"adventure"', "[" * 1500]:
            response = self.client.post("/generate-quest", data=data, content_type="application/json")
            self.assertEqual(response.status_code, 400)
            self.assertIn("JSON", response.json["error"])
        self.assertEqual(self.client.post("/generate-quest", data="plain").status_code, 400)

    def test_oversize(self):
        self.assertEqual(self.post("a" * 4096).status_code, 413)

    def test_last_five_in_completion_order(self):
        self.assertEqual(self.client.get("/last-quests").json, [])
        generated = [self.post().json for _ in range(7)]
        self.post("unknown", 6)
        last = list(reversed(generated[-5:]))
        self.assertEqual(self.client.get("/last-quests").json, [q["quest"] for q in last])
        self.assertEqual(self.client.get("/last-quests?details=1").json, last)
        self.assertEqual(create_app().test_client().get("/last-quests").json, [])

    def test_parallel_generation(self):
        def generate(_):
            with self.app.test_client() as client:
                return client.post("/generate-quest", json={"theme": "survival", "difficulty": 4}).json["quest"]
        with ThreadPoolExecutor(5) as pool:
            results = set(pool.map(generate, range(30)))
        self.assertEqual(len(results), 30)
        recent = self.client.get("/last-quests").json
        self.assertEqual(len(recent), 5)
        self.assertTrue(set(recent) <= results)
