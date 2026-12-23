"""The listening page: what it says and what it looks like. Not built yet."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE

IDEA = "The first warm night of the year, flat country, every window down, and a glow at the end of the road. The voice is a stand-in humming the vowels."
NAMES = dict(open="Opening", v1="Verse", pre="Before it", c1="Chorus", go="Guitars", v2="Second verse", c2="Second chorus", bridge="Close enough to see", c3="Last chorus", home="Home", end="Ending")
TEXT = dict(
    v1=["Let go of the wheel.", "The road won't e-ven no-tice.", "The wheat leans in", "to see who it is.", "Roll yours down."],
    pre=["There's a light where there's no town. Is that a fire or a fair?"],
    c1=["Ei-ther way, drive.", "Is that a fire or a fair?", "Ei-ther way, drive.", "Is that a fair or a fire?", "Ei-ther way, drive.", "There's noth-ing from here to there.", "Ei-ther way, drive.", "Ei-ther way, drive.", "Ei-ther way,", "drive."],
    v2=["I can smell su-gar.", "I can smell smoke.", "You try to count them.", "They won't hold still.", "Is that a fire or a fair?"],
    c2=["Ei-ther way, drive.", "Is that a fire or a fair?", "Ei-ther way, drive.", "Is that a fair or a fire?", "Ei-ther way, drive.", "Ei-ther way, drive.", "Ei-ther way, drive.", "Ei-ther way,", "drive."],
    bridge=["There's a ring of peo-ple,", "dark on their backs,", "light on their fa-ces,", "and one of them's wa-ving", "like they know who it is."],
    c3=["Ei-ther way, drive.", "Is that a fire or a fair?", "Ei-ther way, drive.", "Is that a fair or a fire?", "Ei-ther way, drive.", "There's sing-ing from here to there.", "Ei-ther way, drive.", "Ei-ther way, drive.", "Ei-ther way,", "drive."],
    home=["Ei-ther way, drive.", "Is that a fire or a fair?"],
    end=["Ei-ther way.", "Ei-ther way."])
MOMENTS = [("open", 2, 0, "Somebody a long way off answers the guitar."), ("c1", 8, 0, "There is nothing from here to there."), ("c3", 8, 0, "The same bar. Now there is singing."), ("home", 0, 0, "Home, for the first time."), ("end", 4, 0, "She says either way. They say drive.")]
LOOK = dict(ground="#141a2b", line="#33405c", dim="#a3a9bd", text="#ece4d6", bright="#fff6e6", light="#ffc071", title="Georgia, 'Times New Roman', serif", body="'Helvetica Neue', Arial, 'Liberation Sans', sans-serif")
CUE = dict(chorus=SCORE.at(SCORE.S("c1")))
