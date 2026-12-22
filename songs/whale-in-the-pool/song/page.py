"""The listening page."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE as s
from .world import CLIMB, DIVES  # noqa: F401

IDEA = ("Somebody climbs the high board at night. The rungs ring the tune, the board goes, and the splash is the downbeat. "
        "The other singer is a real humpback, recorded off west Maui in 2019. The voice is a stand-in that hums the vowels, so you can sing over it.")
NAMES = dict(open="The ladder", dive="In", verse="Under", lift="Hand over hand", chorus="Whale", verse2="Bees", lift2="Hand over hand", chorus2="Whale", floor="The bottom", chorus3="Whale", flood="Everybody", end="The ladder")
HAND, UP = ["Hand o-ver hand o-ver hand o-ver hand."], "I swear there's a whale in the pool,"
WHALE = "I swear there's a whale in the pool."
TEXT = dict(
    verse=["Some-bo-dy left the moon on in the shal-low end,", "the gate was on-ly lean-ing like it's talk-ing to a friend.", "Moths are read-ing out the rules to no-bo-dy.",
           "It says it's on-ly nine feet deep.", "The paint is be-ing kind.", "And my hair comes down a se-cond af-ter me."],
    lift=[*HAND, "The town gets small."],
    chorus=[UP, "slow as a room.", UP, "they built the whole town a-round her.", "Oh, oh, oh.", WHALE, "Turn-ing o-ver."],
    verse2=["Bees are a-sleep in the so-da cans,", "the fog came in with its shoes in its hand,", "and no-bo-dy's moth-er is call-ing us,", "no-bo-dy's call-ing us home.", "There's a light at the bot-tom that's on."],
    lift2=[*HAND, "The stars get loud."],
    chorus2=[UP, "old as the rain.", UP, "she hums and the street-lights come on.", "Oh, oh, oh.", WHALE, "Turn-ing o-ver."],
    floor=["Don't turn off the light.", "She thinks it's the moon.", *HAND],
    chorus3=[UP, "don't turn it off.", UP, "she thinks that the light is the moon.", "Oh, oh, oh.", WHALE],
    flood=["Oh, oh, oh.", "Oh, oh, oh."], end=HAND)
MOMENTS = [
    ("open", 0, 0, "The rungs say \"I swear there's a\". The next word is the whale."),
    ("dive", 0, 0, "The splash and the whale are the same note."),
    ("dive", 3, 0, "The whale asks. She answers."),
    ("lift", 4, 0, "She sings the hook in mid-air, with only the whales."),
    ("chorus", 0, 0, "First bass note in the song."),
    ("chorus", 8, 1, "The whale takes over her \"oh\"."),
    ("verse2", 4, 0, "Somebody joins in on \"nobody's calling us home\"."),
    ("lift2", 2, 0, "The whales run up the ladder with her."),
    ("chorus2", 12, 0, "Same words, darker chord."),
    ("floor", 0, 0, "The bottom. The whale sings the hook by itself, at its own speed."),
    ("floor", 6, 0, "\"Moon\" goes up one step when the chord clears."),
    ("flood", 4, 0, "The band lets go one hand at a time."),
    ("end", 2, 0, "The same call as the start, where the splash should be."),
]
LOOK = dict(ground="#0b1820", line="#27404a", dim="#8fb0b2", text="#d5e4df", bright="#fbf6e6", light="#ffcf7a", title="'Avenir Next Condensed', 'Arial Narrow', 'Liberation Sans Narrow', 'Helvetica Neue', sans-serif",
            body="'Avenir Next', 'Helvetica Neue', Arial, 'Liberation Sans', sans-serif")
_hands = [(0, 1), (1.5, 3), (3, 5), (4.5, 7)]
_lifts = [s.S("lift"), s.S("lift2"), s.S("floor", 8), s.S("end")]
_jumps = [s.at(0, 7), s.at(s.S("lift", 4)), s.at(s.S("lift2", 4)), s.at(s.S("floor", 10)), s.at(s.S("end", 2))]
CUE = dict(
    zero=s.at(0),
    rung=sorted([[round(s.at(0, q), 2), i] for q, i in ((0, 1), (2, 3), (4, 6), (6, 8))] + [[round(s.at(b, q), 2), i] for b in _lifts for q, i in _hands]),
    step=sorted([round(j + s.U * q, 2) for j in _jumps[1:] for q in (-3, -2, -1)]),
    jump=[round(j, 2) for j in _jumps], splash=[round(s.at(b), 2) for b in DIVES],
    under=[[round(s.at(s.S("dive")), 2), round(s.at(s.S("verse", 10)), 2)], [round(s.at(s.S("floor")), 2), round(s.at(s.S("floor", 8)), 2)]],
    lights=[[round(s.at(s.S("chorus2"), q), 2), i] for i, q in enumerate((24.5, 25.25, 26, 26.75, 27.5))],
    whale=[[round(s.at(s.S(k), a), 2), round(s.at(s.S(k), z), 2)] for k, a, z in [("dive", 0, 11.4), ("dive", 12, 15.9), ("verse", 16, 25), ("verse", 33, 39), ("verse2", 24, 32), *[(c, a, z) for c in ("chorus", "chorus2", "chorus3") for a, z in ((1.2, 4.4), (17.5, 20.6), (33, 43.5), (57, 63.6))],
                                                                                  ("floor", 0, 8.6), ("floor", 26, 33), ("flood", 0, 32.5), ("end", 12, 20.5)]])
