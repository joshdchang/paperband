"""The listening page: a beach before the wind, and something with wings that keeps running along it. Every leap of the piano is a hop. No words: nobody sings, and the page only says what is happening."""
from . import SLUG, TITLE  # noqa: F401
from .band import throws, where
from .score import SCORE as s

IDEA = "One figure, and everything is made of it: a low note, a short one thrown up from the ground, thrown up again to the same height, and then, sooner than you expect, much further, where it hangs. Halfway, the short note runs and runs and the leap doesn't come. When the ground comes back, it is somewhere else."
NAMES = dict(alone="A throw", up="Somebody answers", run="No time to hang", hop="Off the ground", back="Home, and followed", again="Once more", breath="Nothing comes", air="Air", sky="Three speeds at once", down="Down")
TEXT = {}
MOMENTS = [
    ("alone", 0, 0, "Up, up again, and then much further."),
    ("alone", 2, 2.5, "The second one is left out. The short note goes alone."),
    ("up", 1, 1.25, "A second piano answers while the first one hangs."),
    ("run", 0, 0, "Once a bar now, a step higher every time."),
    ("hop", 0, 0, "Off the ground: everybody has the rhythm."),
    ("back", 1, 1.25, "Home. The second piano is a bar behind."),
    ("again", 3, 3, "The short note runs, and nothing comes."),
    ("breath", 0, 0, "What it was thrown from, alone."),
    ("air", 0, 0, "The same note, over another ground."),
    ("air", 0, 3.5, "The piano throws; the violins arrive."),
    ("sky", 0, 0, "The figure at three speeds at once."),
    ("sky", 7, 3.5, "All three land together, on the note."),
    ("down", 1, 0, "Once more, as it began."),
    ("down", 4, 0, "The note it was all thrown from."),
]
LOOK = dict(ground="#1b2430", line="#33414f", dim="#a3b0ba", text="#e8ebea", bright="#fff6e6", light="#ffd9a0", title="'Iowan Old Style','Palatino Linotype',Palatino,Georgia,'Times New Roman',serif", body="'Avenir Next','Avenir','Segoe UI','Liberation Sans',sans-serif")

_t = lambda name, bar=0, q=0: round(s.at(s.S(name, bar), q), 2)


def tries():
    """Every hop before it flies: (when, how long, how high, as a share of the picture)."""
    return [[round(t, 2), round(d, 2), round(.012 + (m - 62) * .0042 * (1 if kind == "far" else .45), 3)] for t, m, d, v, kind in throws() if kind != "short" and t < _t("breath") and where(t)[0] != "hop"]


CUE = dict(beat=round(s.U, 4), tries=tries(), hop=[_t("hop"), _t("back")], again=_t("again"), breath=_t("breath"), air=_t("air"), slow=[_t("sky"), _t("sky", 1), _t("sky", 2), _t("sky", 3)], down=_t("down"), other=_t("down", 1), end=_t("down", 4) + 3)
