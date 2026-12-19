"""Story ingredients. Each premise travels to any location within its world."""
from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class Premise:
    title: str
    hook: str
    mission: str
    finale: str
    reward: str


@dataclass(frozen=True)
class World:
    locations: Tuple[str, ...]
    premises: Tuple[Premise, ...]
    approaches: Tuple[str, ...]
    obstacles: Tuple[str, ...]
    constraints: Tuple[str, ...]


WORLDS = {
    "adventure": World(
        ("Emberfall", "Ashen Reach", "Stormspire", "Redpeak", "Dawnwatch"),
        (
            Premise("The Ember Crown", "A dragon has stolen the crown that keeps the volcano dormant.",
                    "reclaim the crown before the mountain erupts", "Return the crown to its basalt throne", "Cinderblade"),
            Premise("Wings of Ash", "Each night, a dragon carries another watchtower into the clouds.",
                    "free the missing sentries", "Lead the sentries down the hidden stair", "Skyguard Shield"),
            Premise("The Last Beacon", "A dragon coils around the last beacon of the border forts.",
                    "warn the valley of an approaching army", "Light the beacon with a dragon scale", "Beacon Ring"),
            Premise("Oath of the Flame", "A sleeping dragon guards a sword that can break the king’s curse.",
                    "claim the sun-forged sword", "Cut the binding rune from the royal seal", "Sunsteel Helm"),
        ),
        ("Follow the trail of scorched pines", "Scale the cliffs above the lair",
         "Track the dragon through the ravine", "Cross the ruined skybridge"),
        ("Break the ward on the lair", "Disarm the sentry statues", "Recover a fireproof mantle", "Silence the alarm bells"),
        ("with a veteran knight at your side", "with a single healing flask",
         "before the last light fades", "without alerting the roost", "before sundown without taking a hit"),
    ),
    "mystery": World(
        ("Ravenport", "Gloamwick", "Veilwater", "Greyhaven", "Hollowmere"),
        (
            Premise("The Thirteenth Bell", "The clock strikes thirteen whenever a witness disappears.",
                    "solve the mystery of the missing witnesses", "Unmask the false bell keeper", "Clockwork Key"),
            Premise("Ink and Ivory", "A dead magistrate has signed three new arrest warrants.",
                    "trace the forged signatures", "Expose the forger at the hearing", "Ivory Quill"),
            Premise("The Glass Alibi", "A priceless mirror is gone and every suspect remembers buying it.",
                    "untangle the conflicting memories", "Reveal the thief in the mirror’s reflection", "Prism Lens"),
            Premise("Letters from Fog", "Sealed letters predict thefts a day before they happen.",
                    "identify the anonymous author", "Catch the author at the next delivery", "Cipher Wheel"),
        ),
        ("Interview the night watch", "Decode a note hidden in the archives",
         "Examine the wax seal on the gate", "Question the last ferryman"),
        ("Compare two conflicting alibis", "Trace footprints across the market", "Reconstruct the midnight timeline", "Find the hidden ledger"),
        ("with the constable’s notes", "before the morning trial", "without tipping off the suspects",
         "using only physical evidence", "before midnight without making a false accusation"),
    ),
    "exploration": World(
        ("Verdant Hollow", "Mistfen", "Jade Basin", "Sunken Vale", "Fernwild"),
        (
            Premise("Beyond the Falls", "A waterfall has reversed its course, revealing an ancient stair.",
                    "map the ruins above the falls", "Mark the stair on the expedition map", "Jade Compass"),
            Premise("The Wandering Grove", "An entire forest moves a mile east each morning.",
                    "discover the grove’s point of origin", "Record the coordinates of the first tree", "Living Atlas"),
            Premise("A Sea of Leaves", "A ship’s mast rises from the canopy hundreds of miles inland.",
                    "find the lost vessel", "Retrieve the captain’s chart", "Tideglass"),
            Premise("Steps to the Sun", "At noon a golden path flickers between the treetops.",
                    "chart a passage to the sun temple", "Sketch the temple entrance", "Solar Dial"),
        ),
        ("Align the moss-covered waystones", "Survey the valley from a giant cedar",
         "Trace the river to its source", "Translate the carvings on the arch"),
        ("Cross the vine bridge", "Triangulate the hidden passage", "Navigate the flooded terraces", "Unlock the stone gate"),
        ("with a local guide", "before the rains return", "without losing a survey marker",
         "without a compass", "in one day without disturbing any wildlife"),
    ),
    "survival": World(
        ("Frostveil", "Winterpass", "Snowdrift Ridge", "Ironfrost", "Whitepine"),
        (
            Premise("A Spark in Winter", "The camp’s last fire has died in a sudden whiteout.",
                    "keep the stranded caravan alive", "Rekindle the campfire under shelter", "Flint Pendant"),
            Premise("The Frozen Crossing", "A blizzard has cut the village off from its food stores.",
                    "recover the winter supplies", "Deliver the provisions to the village", "Fur Mantle"),
            Premise("Shelter from the Sky", "An avalanche has buried the mountain refuge.",
                    "build a shelter for the survivors", "Seal the shelter against the wind", "Ice Axe"),
            Premise("The Silent Patrol", "A rescue patrol has vanished beyond the snow line.",
                    "bring the patrol home", "Escort the patrol to a warm cabin", "Ranger Boots"),
        ),
        ("Gather dry wood below the pines", "Mark a safe trail across the ice",
         "Collect the abandoned rope packs", "Locate a windbreak near the ridge"),
        ("Rig a signal flare", "Reinforce the ice crossing", "Set a decoy for the wolves", "Dig out the supply sled"),
        ("with a stocked sled", "before nightfall", "on half rations",
         "without lighting a signal fire", "before dark without losing a single ration"),
    ),
}
