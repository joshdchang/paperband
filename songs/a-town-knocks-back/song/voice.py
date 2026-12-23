"""Who sings: one person, an inch from an ear, who never raises their voice, however many people arrive. Only in the last chorus do they sing out, because nobody could hear them otherwise. All vowels until somebody real sings it."""
import numpy as np

from soundings.players.field import found
from soundings.sound import band, bell, fx, put, silence, trim
from soundings.voice import close
from soundings.voice.gesture import Gestures
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(open=(.18, .84, 2.6, .2, .006), v1=(.22, .88, 2.4, .2, .008), c1=(.34, .93, 2.0, .22, 0), v2=(.28, .9, 2.2, .2, .006), c2=(.42, .95, 1.7, .24, 0), stairs=(.18, .85, 2.6, .2, .012), c3=(.52, .97, 1.4, .26, -.002), c4=(.55, .98, 1.3, .26, -.002))
HARD = dict(open=(.8,), v1=(.72, .78, .8, .74, .7, .7), c1=(.92, .86, .95, .7), v2=(.8,) * 6, stairs=(.66,) * 8)


class Plainer(Gestures):
    """His way of moving, but only some of it: a listener heard the sliding between notes as "a cartoon ghost". Most notes are now simply arrived at."""
    def perform(self, *a, **k):
        return super().perform(*a, much=.45, **k)


def lead():
    return close.lead(s, TUNE, HOW, vary=.55, reach=.032, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)}, gestures=Plainer())


def high():
    """The harmony, as loud as the tune: one person on each side of your head."""
    return close.many(s, page.sings("high"), [(211, .8, .010, .96, 0), (212, -.8, .016, 1.04, 0)], bright=.3, low=1.3)


def joiners():
    """Two people already holding the note as the singer lets go of it."""
    return close.joiners(s, TUNE, lambda section, line: section in ("v1", "v2", "stairs") and line % 2 == 1)


def air():
    """The breath before a line, an inch from your ear. Only where there is time for one."""
    out, rng, last = silence(s.N), np.random.default_rng(3), -9
    for section, row in TUNE:
        t, gap = row[0][0], row[0][0] - last
        last = row[-1][0] + row[-1][2]
        if gap < .42 or section in ("c3", "c4"):
            continue
        name, a, z = (("br10", .2, .72), ("br3", .12, .46), ("br10", .24, .7))[rng.integers(3)]
        x = trim(found(name, a, z - a, semis=rng.normal(0, .6), rms=.05), .12, .05)
        put(out, x, t - len(x) / 48000 - .05, -2 if gap > 1.2 else -6, .06)
    return fx(band(out, 300, 9000), bell(5200, -3, .8))


PLAYERS = dict(air=air, lead=lead, high=high, joiners=joiners)
