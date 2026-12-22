"""The listening page: what it says and what it looks like. soundings page builds and hosts it."""
from . import SLUG, TITLE  # noqa: F401
from .score import HOW, SCORE

IDEA = "One or two sentences: what the song is, and that the voice is a stand-in humming the vowels."
NAMES = dict(open="Opening", verse="Verse", lift="Lift", end="End")  # section: what to call it on the bar at the bottom
# The words as a person reads them, one string per breath, in the order of HOW. "gar-den" marks the syllables of one word.
TEXT = dict(
    verse=["This is where the words go.", "Say it like you'd say it.", "Leave some room to breathe.", "And then stop."],
    lift=["And hold the long ones.", "Let the short ones run.", "And hold the long ones.", "Let it go."])
MOMENTS = [("lift", 0, 0, "Say what to listen for here.")]  # (section, bar, beat, one plain sentence)
# Colours and type belong to this song, not to the last one.
LOOK = dict(ground="#101418", line="#2f3942", dim="#9aa7b0", text="#dfe6ea", bright="#ffffff", light="#ffffff", title="Georgia, 'Times New Roman', serif", body="'Helvetica Neue', Arial, 'Liberation Sans', sans-serif")
# Anything the picture needs from the music, in seconds. song/scene.js gets it as `cue`.
CUE = dict(lift=SCORE.at(SCORE.S("lift")))
