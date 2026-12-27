"""The listening page: a valley before the sun is in it, somebody small walking across, and the rock their voice comes back from. Every call is a ring, and it comes back off the rock when its echo is heard. No words: nobody sings."""
from . import SLUG, TITLE  # noqa: F401
from .band import said, tune
from .score import SCORE as s

IDEA = "One low breath has a tune, three notes up and hold, and a string says the end of it back. At first the answer is late and a long way off. It comes sooner and nearer, and when the ground turns from dark to light the string has it first. Then two chords from nowhere open another key, and it all comes again, higher, and lands at home."
NAMES = dict(dark="Somebody, near", reach="Straight to the high one", light="The string has it first", higher="The same, from higher up", last="Home")
TEXT = {}
MOMENTS = [
    ("dark", 0, 0, "One low breath. What it says comes back, late and far away."),
    ("reach", 0, 0, "It goes straight to the high note and stays while the ground moves."),
    ("light", 0, 0, "The same three notes over ground that isn't sad. Now the string is ahead."),
    ("light", 4, 0, "Two chords that belong nowhere."),
    ("higher", 0, 0, "They were the way here: all of it again, higher."),
    ("last", 0, 0, "The first ground that is home."),
]
LOOK = dict(ground="#141a26", line="#2c3648", dim="#9ba6b8", text="#e6e9ee", bright="#fff3dc", light="#ffcf8f", title="'Iowan Old Style','Palatino Linotype',Palatino,Georgia,'Times New Roman',serif", body="'Avenir Next','Avenir','Segoe UI','Liberation Sans',sans-serif")

_t = lambda name, bar=0, q=0: round(s.at(s.S(name, bar), q), 2)
_tops = [(t, m, d) for t, m, d, v, b in tune() if d > .9]
_said = [t for t, m, d, v, near in said() if d > .9]


def _late(t):
    """How long after this note the string is heard: before it, when that is less than nothing."""
    near = [u - t for u in _said if -.8 < u - t < 2]
    return round(min(near, key=abs), 2) if near else 1.4


# calls: when a held note is, how high, and how many seconds later it is answered. big: what lights the rock.
CUE = dict(calls=[[round(t, 2), m + 12, _late(t)] for t, m, d in _tops], big=[[round(t, 2), m + 5, round(d, 2)] for t, m, d in _tops if t > _t("light") - .1], near=_t("reach"), close=_t("reach"), still=_t("reach", 3), wall=_t("light"), ahead=_t("higher"), last=_t("last"))
