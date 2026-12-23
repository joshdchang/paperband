"""Who sings. The hum of Stay Till the Static, close, telling one person something. In the chorus everybody on the hill has the same word at the same time, and only that word."""
import numpy as np

from soundings import SR
from soundings.sound import db
from soundings.voice import close
from soundings.voice.gesture import Gestures
from soundings.voice.lead import sung_by
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.2, .92, 2.4, .17, .006), pre=(.2, .92, 2.4, .17, .003), c1=(.2, .97, 1.5, .12, .0))
HARD = dict(v1=(.8, .72, .85, .66), pre=(.8, .72, .85, .6), c1=(.8, .8, .75, .85, .8, .7, .65, .7, .88, .8))  # line by line: 1 is singing out
WHO = "hum"


class Straighter(Gestures):
    """His timing and swells, half his bends: over a band the whole scoop is a French horn (three listeners of three)."""
    def perform(self, *a, **k):
        return super().perform(*a, much=.25, **k)


def meant(y, small=-4.5, end=-2.0):
    """One word in a line means more than the rest: little words are said under it, and the last note is let go. The hum alone keeps every note about as loud as the next."""
    t, v = [0.], [0.]
    for _, r in TUNE:
        for j, (a, _, d, _, lean) in enumerate(r):
            much = 0 if lean else small
            last = j == len(r) - 1
            t += [a - .03, a + .05, max(a + .06, a + d - .04)]
            v += [much, much, much + (end if last and d > .3 else 0)]
    t, i = np.unique(np.asarray(t), return_index=True)
    line = np.interp(np.arange(0, s.N, 480) / SR, t, np.asarray(v)[i])
    line = np.convolve(np.pad(line, 4, "edge"), np.hanning(9) / np.hanning(9).sum(), "valid")
    return y * db(np.interp(np.arange(s.N), np.arange(len(line)) * 480, line)).astype("f")[:, None]


def lead(who=WHO):
    return meant(sung_by(who, s, TUNE, HOW, vary=.5, reach=.03, gestures=Straighter, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)}))


def hummed():
    return lead("hum")


def crowd():
    """Everybody else, on her word and off it before she goes on."""
    return close.many(s, page.sings("crowd"), bright=.3, low=1.4)


def harm():
    """The note under hers, the second time and the last."""
    return close.many(s, page.sings("harm"), bright=.26, low=1.6)


def joiners():
    """Two people holding her note as she lets go of it."""
    return close.joiners(s, TUNE, lambda section, line: section == "v1" and line in (1, 3) or section == "pre" and line == 1 or section == "c1" and line in (4, 6), 2.0)


PLAYERS = dict(lead=lead, hummed=hummed, crowd=crowd, harm=harm, joiners=joiners)
