"""Validated, finite story decks. No HTTP, database or model dependency."""
from dataclasses import dataclass
from itertools import product
from random import Random
from threading import Lock
from typing import Tuple

from .worlds import WORLDS


class InvalidQuest(ValueError):
    def __init__(self, errors):
        self.errors = errors
        if all(errors.get(k, "").endswith("is required.") for k in ("theme", "difficulty")):
            super().__init__("Both theme and difficulty are required.")
        else:
            super().__init__(" ".join(errors.values()))


def validate(theme, difficulty):
    errors = {}
    if isinstance(theme, str):
        theme = theme.strip().lower()
    if theme is None or theme == "":
        errors["theme"] = "Theme is required."
    elif not isinstance(theme, str) or theme not in WORLDS:
        errors["theme"] = "Invalid theme. Choose " + ", ".join(WORLDS) + "."
    if difficulty is None or (isinstance(difficulty, str) and not difficulty.strip()):
        errors["difficulty"] = "Difficulty is required."
    elif type(difficulty) is not int or not 1 <= difficulty <= 5:
        # bool is an int subclass and must not count as level one.
        errors["difficulty"] = "Difficulty must be an integer from 1 to 5."
    if errors:
        raise InvalidQuest(errors)
    return theme, difficulty


@dataclass(frozen=True)
class Quest:
    theme: str
    difficulty: int
    title: str
    location: str
    story: str
    objectives: Tuple[str, ...]
    reward: str
    source: str = "procedural"

    @property
    def description(self):
        steps = ", then ".join(step[0].lower() + step[1:] for step in self.objectives)
        return f"{self.story} Take on these level {self.difficulty} challenges: {steps}."


class QuestGenerator:
    """Shuffle combinations once per theme/level. Draw without replacement."""

    def __init__(self, rng=None):
        self._rng = rng or Random()
        self._decks = {}
        self._lock = Lock()

    def create(self, theme, difficulty):
        theme, level = validate(theme, difficulty)
        world = WORLDS[theme]
        with self._lock:
            deck = self._decks.setdefault((theme, level), [])
            if not deck:
                deck.extend(product(world.locations, world.premises, world.approaches))
                self._rng.shuffle(deck)
            place, premise, approach = deck.pop()
            obstacles = self._rng.sample(world.obstacles, max(0, level - 2))

        goal = premise.mission
        if theme == "adventure":
            goal = "defeat the dragon and " + goal
        hook = f"In {place}, {premise.hook[0].lower()}{premise.hook[1:]}"
        story = f"{hook} You must {goal} {world.constraints[level - 1]}."
        return Quest(theme, level, premise.title, place, story,
                     (approach, *obstacles, premise.finale), premise.reward)


_default = QuestGenerator()


def generate_quest(theme, difficulty):
    """Return a plain quest description for callers outside the web app."""
    return _default.create(theme, difficulty).description
