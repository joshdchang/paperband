"""Who sings. The one who milks, close and dry and rather low: she talks to somebody a yard away, over machines, without stopping work. She only opens up when she asks.

The other one never says a word. They hum: only in the breakdown, because she asks for it, and again under the last chorus."""
from soundings.voice import close, people
import numpy as np

from .score import SCORE as s, SHEET as page, TUNE

S = s.S

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
_ALL = {"v1": (.26, .9, 2.3, .16, .004), "pre1": (.3, .92, 2.1, .17, .002), "c1": (.42, .95, 1.8, .2, .002), "v2": (.27, .9, 2.3, .16, .004), "pre2": (.34, .93, 2.0, .18, 0), "c2": (.48, .96, 1.6, .22, 0),
        "ask": (.22, .9, 2.5, .16, .006), "hum": (.2, .88, 2.6, .16, .008), "open": (.24, .9, 2.4, .16, .006), "bed": (.32, .93, 2.0, .18, 0), "c3": (.5, .97, 1.5, .24, -.002), "c4": (.56, .98, 1.4, .28, -.004), "off": (.1, .8, 3.4, .13, .02)}
HOW = {k: v for k, v in _ALL.items() if any(q == k for q, _ in TUNE)}
HARD = dict(v1=(.8, .72, .78, .66, .7, .95, .74, .8, .6), pre1=(.68, .8), ask=(.6, .5), hum=(.5, .45), open=(.6,), off=(.5, .36))


def lead():
    return close.lead(s, TUNE, HOW, vary=.3, reach=.012, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)})


def hummer():
    """The dancer: one voice, further off than hers, with its mouth shut."""
    return close.many(s, page.sings("hummer"), ((75, .3, .02, .97, 0),), .22, 1.6)


def joiners():
    """Two others are already holding her note when she lets go of it."""
    return close.joiners(s, TUNE, lambda section, line: section in ("c1", "c2", "c3") and line in (3, 4), 2.0)


def crowd():
    """Everybody who was there, on the one word."""
    notes = [(s.at(e, 0), m, s.long(e, 0, d), "ah", .9) for k, bars in (("c3", ((0, 72, 2.6), (1, 74, 2.4), (6, 76, 3.4))), ("sky", ((0, 72, 3), (1, 74, 3.6), (4, 72, 3), (5, 77, 3.6))), ("c4", ((4, 72, 2.6), (5, 74, 2.4)))) if k in s.form for b, m, d in bars for e in (S(k) + b,)]
    return people.sing(s.N, dict(all=notes), people.crowd(12)) if notes else np.zeros((s.N, 2), "f")


PLAYERS = dict(crowd=crowd, lead=lead, hummer=hummer, joiners=joiners)
