import json
import unittest
from html.parser import HTMLParser

from startrail.web import create_app
from startrail.worlds import WORLDS


class StudioParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.assets = set()
        self.inputs = []
        self.example = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "input":
            self.inputs.append(attrs)
        if "data-example" in attrs:
            self.example = json.loads(attrs["data-example"])
        if tag in ("link", "img", "script"):
            self.assets.add(attrs.get("src") or attrs.get("href"))


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()
        self.page = StudioParser()
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.page.feed(response.get_data(as_text=True))

    def test_editor_matches_generator(self):
        choices = {name: [i["value"] for i in self.page.inputs if i["name"] == name]
                   for name in ("theme", "difficulty")}
        self.assertEqual(choices["theme"], list(WORLDS))
        self.assertEqual(choices["difficulty"], list("12345"))

    def test_open_does_not_change_history(self):
        self.assertIn("defeat the dragon", self.page.example["quest"])
        self.assertEqual(self.client.get("/last-quests").json, [])

    def test_assets_are_served_locally(self):
        for asset in self.page.assets | {"/static/art/realm.webp"}:
            with self.subTest(asset=asset), self.client.get(asset) as response:
                self.assertTrue(asset.startswith("/static/"))
                self.assertEqual(response.status_code, 200)
                self.assertGreater(len(response.data), 100)
