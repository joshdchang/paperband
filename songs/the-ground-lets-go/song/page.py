"""The listening page: a beach before the wind, and something with wings that keeps running along it. Every leap of the piano is a hop. No words: nobody sings, and the page only says what is happening."""
from . import SLUG, TITLE  # noqa: F401
from .band import throws, where
from .score import SCORE as s

IDEA = "One figure, and everything is made of it: a low note, a short one thrown up from the ground, thrown up again to the same height, and then, sooner than you expect, much further, where it hangs. What hangs comes down by three steps, and that is the tune. Halfway the ground is taken away. When it comes back it is somewhere else, and at the top the leaps leave from where the last one landed."
NAMES = dict(alone="A throw", up="Somebody answers", run="No time to hang", hop="Off the ground", back="Home", again="Once more", breath="Nothing comes", air="Nothing hits the ground", sky="The first four seconds, big", loose="No ground at all", top="Higher each time", down="Down")
TEXT = {}
MOMENTS = [
    ("alone", 0, 0, "Up, up again, and then much further."),
    ("alone", 0, 3.5, "The last note doesn't die. It is still the piano."),
    ("alone", 2, 2.5, "The second one is left out. The short note goes alone."),
    ("run", 0, 0, "Once a bar now, a step higher every time."),
    ("hop", 0, 0, "Off the ground."),
    ("hop", 1, 1.5, "What hung comes down by three steps."),
    ("back", 0, 0, "Home, as it began."),
    ("again", 3, 3, "The short note runs, and nothing comes."),
    ("breath", 0, 0, "What it was thrown from, alone."),
    ("air", 0, 0, "The same note, over another ground. Something round in the gaps."),
    ("sky", 0, 0, "The first four seconds, with everybody on the low note."),
    ("sky", 3, 1.5, "This time the three steps go up."),
    ("loose", 0, 0, "Each leap leaves from where the last one landed."),
    ("top", 0, 0, "The tune and the ground land together for the first time."),
    ("top", 2, 0, "The furthest it goes."),
    ("down", 1, 0, "Once more, as it began."),
    ("down", 4, 0, "The note it was all thrown from."),
]
LOOK = dict(ground="#1b2430", line="#33414f", dim="#a3b0ba", text="#e8ebea", bright="#fff6e6", light="#ffd9a0", title="'Iowan Old Style','Palatino Linotype',Palatino,Georgia,'Times New Roman',serif", body="'Avenir Next','Avenir','Segoe UI','Liberation Sans',sans-serif")

_t = lambda name, bar=0, q=0: round(s.at(s.S(name, bar), q), 2)


def tries():
    """Every hop before it flies: (when, how long, how high, as a share of the picture)."""
    return [[round(t, 2), round(d, 2), round(.012 + (m - 62) * .0042 * (1 if kind == "far" else .45), 3)] for t, m, d, v, kind in throws() if kind != "short" and t < _t("breath") and where(t)[0] != "hop"]


CUE = dict(beat=round(s.U, 4), tries=tries(), hop=[_t("hop"), _t("back")], again=_t("again"), breath=_t("breath"), air=_t("air"), slow=[_t("sky"), _t("sky", 3), _t("loose", 1), _t("top", 2)], down=_t("down"), other=_t("down", 1), end=_t("down", 4) + 3)
