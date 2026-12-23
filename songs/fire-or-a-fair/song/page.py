"""The listening page: what it says and what it looks like. Not built yet: this is a minute and a quarter, for choosing."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE

IDEA = "The first warm night of the year, flat country, every window down, and a glow at the end of the road. The voice is a stand-in humming the vowels."
NAMES = dict(open="Opening", v1="Verse", pre="Before it", c1="Chorus", go="Guitar")
TEXT = dict(
    v1=["Let go of the wheel.", "The road won't e-ven no-tice.", "The wheat leans in", "to see who it is.", "Roll yours down."],
    pre=["There's a light where there's no town. Is that a fire or a fair?"],
    c1=["Ei-ther way, drive.", "Is that a fire or a fair?", "Ei-ther way, drive.", "Is that a fair or a fire?", "Ei-ther way, drive.", "There's noth-ing from here to there.", "Ei-ther way, drive.", "Ei-ther way, drive.", "Ei-ther way,", "drive."])
MOMENTS = [("c1", 14, 0, "The note stays where it is and the ground moves until it belongs.")]
LOOK = dict(ground="#141a2b", line="#33405c", dim="#a3a9bd", text="#ece4d6", bright="#fff6e6", light="#ffc071", title="Georgia, 'Times New Roman', serif", body="'Helvetica Neue', Arial, 'Liberation Sans', sans-serif")
CUE = dict(chorus=SCORE.at(SCORE.S("c1")))
