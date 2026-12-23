"""The listening page: what it says and what it looks like. soundings page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import SCORE

IDEA = "Two people on a mountainside in June, waiting for every firefly on it to flash at once. The voice is a stand-in humming the vowels."
NAMES = dict(open="Opening", v1="Verse", pre="The lean", dark="The dark", c1="Chorus", out="End")
# The words as a person reads them, one string per breath, in the order she sings them. "gar-den" marks the syllables of one word.
TEXT = dict(
    v1=["One by the creek.", "One on your sleeve.", "And the moun-tain's got its eyes shut", "but it's not a-sleep."],
    pre=["And then ev-ry-one goes dark.", "Give me your hand.", "No-bo-dy counts them in."],
    c1=["Now", "and the whole hill stands.", "No-bo-dy counts them in.", "Now", "and the whole hill stands.", "Don't say when.", "I'll feel it in your hand.", "No-bo-dy counts them in.", "Now", "and the whole hill stands."])
MOMENTS = [("c1", 0, 0, "The word she stopped on, and everybody has it.")]
# Colours and type belong to this song, not to the last one.
LOOK = dict(ground="#101418", line="#2f3942", dim="#9aa7b0", text="#dfe6ea", bright="#ffffff", light="#ffffff", title="Georgia, 'Times New Roman', serif", body="'Helvetica Neue', Arial, 'Liberation Sans', sans-serif")
# Anything the picture needs from the music, in seconds. song/scene.js gets it as `cue`.
CUE = dict(lift=SCORE.at(SCORE.S("c1")))
