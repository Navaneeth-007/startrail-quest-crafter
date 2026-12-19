import unittest
from random import Random

from startrail.generator import InvalidQuest, QuestGenerator, generate_quest
from startrail.worlds import WORLDS


class GeneratorTests(unittest.TestCase):
    def test_adventure_acceptance(self):
        text = generate_quest("adventure", 3)
        self.assertIn("defeat the dragon", text)
        self.assertIn("level 3 challenges", text)

    def test_complete_decks(self):
        generator = QuestGenerator(Random(41))
        for theme, world in WORLDS.items():
            for level in range(1, 6):
                with self.subTest(theme=theme, level=level):
                    quests = [generator.create(theme, level) for _ in range(80)]
                    self.assertEqual(len({q.description for q in quests}), 80)
                    for quest in quests:
                        self.assertIn(world.constraints[level - 1], quest.description)
                        self.assertIn(f"level {level} challenges", quest.description)
                        self.assertEqual(len(set(quest.objectives)), max(2, level))
                    self.assertTrue(generator.create(theme, level).description)

    def test_normalizes_theme(self):
        self.assertEqual(QuestGenerator().create("  MysTery ", 2).theme, "mystery")

    def test_invalid_direct_calls(self):
        for pair in [("unknown", 6), ("", ""), (None, 1), ("survival", False)]:
            with self.subTest(pair=pair), self.assertRaises(InvalidQuest):
                generate_quest(*pair)
