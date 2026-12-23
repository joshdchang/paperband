"""The listening page: what it says and what it looks like. paperband page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE

IDEA = "One or two sentences: what the picture is, and what the music does under it."
NAMES = dict(open="Opening", walk="Walking", wide="Wide", end="End")  # section: what to call it on the bar at the bottom
TEXT = {}  # nobody sings
MOMENTS = [("wide", 0, 0, "Say what to listen for here.")]  # (section, bar, beat, one plain sentence)
# Colours and type belong to this score, not to the last one.
LOOK = dict(ground="#101418", line="#2f3942", dim="#9aa7b0", text="#dfe6ea", bright="#ffffff", light="#ffffff", title="Georgia, 'Times New Roman', serif", body="'Helvetica Neue', Arial, 'Liberation Sans', sans-serif")
# Anything the picture needs from the music, in seconds. song/scene.js gets it as `cue`.
CUE = dict(wide=SCORE.at(SCORE.S("wide")))
