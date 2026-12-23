"""The listening page: what it says and what it looks like. soundings page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE

IDEA = "The first cold night of autumn, and the lake is still warm. One of them has jumped in; the other is on the dock with their shoes on. The voice is a stand-in humming the vowels."
NAMES = dict(run="Run", under="Under", v1="Verse 1", c1="Come in", up="Up for air", v2="Verse 2", c2="Come in", down="Right down", again="Again", c3="You're in", end="End")
# The words as a person reads them, one string per breath, in the order she sings them. "gar-den" marks the syllables of one word.
LAKE = ["Come in, come in,", "it's still Au-gust in the wa-ter.", "Come in, come in,", "no-bo-dy's told the lake."]
TEXT = dict(
    v1=["Keys in your shoe,", "shoes on the dock.", "I can see your breath from here,", "it's say-ing no.", "Don't count to three."],
    c1=LAKE,
    v2=["The trees took ev-ery-thing off", "and they still won't come in.", "There's steam off my arms,", "I'm warm as bread."],
    c2=[*LAKE[:2], "Come in,", LAKE[3]],
    down=["Down here the moon's in pie-ces", "and ev-ery piece is warm.", "No-bo-dy's cold,", "no-bo-dy's late.", "Don't count to three."],
    c3=["You're in, you're in,", "it's still Au-gust in the wa-ter.", "Stay in, stay in,", "no-bo-dy's told the lake.", "Still Au-gust in the wa-ter.", "Stay in, stay in,", "no-bo-dy tell the lake."])
MOMENTS = [("under", 0, 0, "Under. The first thing down there is the hook, before anybody has sung it."), ("c1", 0, 0, "The boards of the dock are the drum."), ("c3", 0, 0, "The other one jumps.")]
LOOK = dict(ground="#0f1a20", line="#2c4048", dim="#93a9ad", text="#dfe9e6", bright="#ffffff", light="#f0b765", title="Georgia, 'Times New Roman', serif", body="'Helvetica Neue', Arial, 'Liberation Sans', sans-serif")
CUE = dict(dive=SCORE.at(SCORE.S("under")), again=SCORE.at(SCORE.S("c3")))
