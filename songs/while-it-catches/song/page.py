"""The listening page: what it says and what it looks like. paperband page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE

IDEA = "The night the blossom would freeze, everybody runs the rows lighting small fires under it. The voice is a stand-in humming the vowels."
NAMES = dict(open="Opening", v1="Verse", pre="Look at me", c1="Chorus", go="All of it lit")
TEXT = dict(
    v1=["Two be-low in the a-pri-cots.", "You've got my coat on,", "I've got the match.", "Put your back to the wind a min-ute.", "There's a moon in the buck-et."],
    pre=["Look at me while it catch-es.", "Look at me, not the flame."],
    c1=["We're the weath-er to-night.", "We're the weath-er to-night.", "We're the weath-er to-night, light it and run,", "and not one of them falls.", "We're the weath-er to-night.", "We're the weath-er to-night.", "We're the weath-er to-night. Look at me,", "and not one of them falls."])
MOMENTS = [("c1", 0, 0, "The octave: the whole valley is lit."), ("go", 0, 0, "The last word stays up while the chord under it changes colour.")]
LOOK = dict(ground="#14110f", line="#3d322a", dim="#b9a797", text="#f0e4d6", bright="#fff6ea", light="#ffb45e", title="Georgia, 'Times New Roman', serif", body="'Helvetica Neue', Arial, 'Liberation Sans', sans-serif")
CUE = dict(lit=SCORE.at(SCORE.S("c1")))
