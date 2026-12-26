"""The listening page: a beach before the wind, and something with wings that keeps running along it. No words: nobody sings, and the page only says what is happening."""
from . import SLUG, TITLE  # noqa: F401
from .band import notes, tune, where
from .score import SCORE as s

IDEA = "One note that never moves. It starts alone, everything grows out of it, and it is there to the end. Something slides off it in the first seconds, and lands on it in the last. The moment the piece is about is when the note stays exactly where it is and the ground under it goes somewhere else."
NAMES = dict(run="One note", feet="Growing", hop="Off the ground", back="Home", again="Climbing", breath="Only the note", air="Air", down="The note is still there")
TEXT = {}
MOMENTS = [
    ("run", 0, 0, "One note, in pairs. It will be here until the end."),
    ("run", 1, .5, "Something lets go of it, and slides up an octave."),
    ("run", 3, 2.5, "Two quick notes, and a leap that lands early."),
    ("feet", 1, 2.5, "Again, higher, and then sooner."),
    ("feet", 4, 0, "The low pulse doubles, and doubles again."),
    ("hop", 0, 0, "The tune, and for the first time the bass leaves G."),
    ("hop", 1, 2, "Its answer lands a whole beat early."),
    ("back", 0, 0, "Home again. Only the pianos."),
    ("again", 0, 0, "Up, a chord a bar."),
    ("breath", 0, 0, "Everything stops but the note, and the leap lands on it."),
    ("air", 0, 0, "The same note. The ground is on B flat, and going down."),
    ("air", 8, 0, "The bass turns and climbs. A beat on two and four."),
    ("air", 12, 0, "The rhythm of the first second, played by everybody."),
    ("down", 0, 0, "The note, held through the cut."),
    ("down", 3, .6, "And what let go of it comes down again."),
]
LOOK = dict(ground="#1b2430", line="#33414f", dim="#a3b0ba", text="#e8ebea", bright="#fff6e6", light="#ffd9a0", title="'Iowan Old Style','Palatino Linotype',Palatino,Georgia,'Times New Roman',serif", body="'Avenir Next','Avenir','Segoe UI','Liberation Sans',sans-serif")

_t = lambda name, bar=0, q=0: round(s.at(s.S(name, bar), q), 2)


def tries():
    """Every long note before it flies: (when, how long it hangs)."""
    got = sorted([n for n in tune(67, 1, 1, slack=0)] + [n for n in notes("under", 55, slack=0) if where(n[0])[0] in ("run", "feet")])
    return [[round(at, 2), round(long, 2)] for at, _, long, _ in got if at < _t("breath") and long > 1.9 * s.U]


CUE = dict(beat=round(s.U, 4), tries=tries(), hop=[_t("hop"), _t("back")], again=_t("again"), breath=_t("breath"), air=_t("air"), slow=[_t("air", 8), _t("air", 9), _t("air", 10), _t("air", 11)], down=_t("down"), other=_t("down", 1), end=_t("down", 3) + 3)
