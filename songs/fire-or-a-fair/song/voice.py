"""Who sings: the soft hum of Stay Till the Static, one person telling another. Then everybody in the truck, on the leap."""
from soundings.voice import close
from soundings.voice.gesture import Gestures
from soundings.voice.lead import sung_by
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat). Static's own numbers
HOW = dict(v1=(.16, .86, 2.9, .13, .012), pre=(.2, .88, 2.7, .14, .006), c1=(.24, .9, 2.4, .16, .002))
HARD = dict(v1=(.86, .66, .82, .6, .9), pre=(.8, .74, .8), c1=(.98, .74, .92, .78, .9, .86, .9, .95, .98, .98))


def lead():
    return sung_by("hum", s, TUNE, HOW, vary=.45, reach=.032, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)})


def hummed():
    return lead()


def everybody():
    """The same three words and the same leap, soft and wide, and an octave under."""
    return close.many(s, page.sings("all"), close.CROWD, .3, 1.3)


def doubles():
    """Herself again, one each side, when it is too big for one of her."""
    import numpy as np
    from soundings.sound import band
    rows = [(k, r) for k, r in TUNE if k == "c1"]
    out = 0
    for seed, side in ((907, -.85), (1311, .85)):
        y = band(close.lead(s, rows, dict(c1=(.42, .93, 1.2, .1, .012)), seed=seed, vary=.8, reach=.032), 190, 12000)
        out = out + y.mean(1, keepdims=True) * np.sqrt([1 - side, 1 + side]).astype("f")
    return out


def joiners():
    """Two people already holding her note as she lets go of it."""
    return close.joiners(s, TUNE, lambda k, j: (k, j) in (("v1", 1), ("v1", 4), ("pre", 0), ("c1", 5)), 2.0)


PLAYERS = dict(lead=lead, hummed=hummed, everybody=everybody, doubles=doubles, joiners=joiners)
