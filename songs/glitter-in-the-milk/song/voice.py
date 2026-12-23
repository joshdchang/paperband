"""Who sings. The one who milks, close and dry and rather low: she talks to somebody a yard away, over machines, without stopping work. She only opens up when she asks.

The other one never says a word. They hum: only in the breakdown, because she asks for it, and again under the last chorus."""
from soundings.voice import close, worded

from .score import SCORE as s, SHEET as page, TUNE

S = s.S

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
_ALL = {"v1": (.26, .9, 2.3, .16, .004), "pre1": (.3, .92, 2.1, .17, .002), "c1": (.42, .95, 1.8, .2, .002), "v2": (.27, .9, 2.3, .16, .004), "pre2": (.34, .93, 2.0, .18, 0), "c2": (.48, .96, 1.6, .22, 0),
        "ask": (.22, .9, 2.5, .16, .006), "hum": (.2, .88, 2.6, .16, .008), "open": (.24, .9, 2.4, .16, .006), "bed": (.32, .93, 2.0, .18, 0), "c3": (.5, .97, 1.5, .24, -.002), "c4": (.56, .98, 1.4, .28, -.004), "off": (.1, .8, 3.4, .13, .02)}
HOW = {k: v for k, v in _ALL.items() if any(q == k for q, _ in TUNE)}
HARD = dict(v1=(.8, .72, .78, .66, .7, .95, .74, .8, .6), pre1=(.68, .8), ask=(.6, .5), hum=(.5, .45), open=(.6,), off=(.5, .36))


DRY = dict(v1=.62, v2=.62, ask=.7, hum=.7, open=.8, bed=.7, off=.6)  # how much of the last note of a line is held where somebody is talking with their forehead on a cow
TOUCH = {(k, j): v for k, row in HARD.items() for j, v in enumerate(row)}


def said():
    """The page from somebody half awake: a line is let go of, falling, as soon as it has been said. From the title on the notes are held as written."""
    out = []
    for k, r in TUNE:
        *before, (t, p, d, w, v, *more) = r
        if k in DRY and d > .3:
            d, w = max(.3, d * DRY[k]), w + "_"
        out.append((k, [*before, (t, p, d, w, v, *more)]))
    return out


def words(who, **k):
    """Somebody made up, with the words, on the same line."""
    return worded.lead(s, said(), HOW, vary=.5, reach=.03, touch=TOUCH | {("c2", 0): .72}, who=who, **k)


def lead():
    """The one who milks: a man who doesn't exist, an octave under the page. The second time round, the first "was it loud" is only asked."""
    return words("tenor", seeds=dict(v2=3, open=3))  # of three takes of each, the ones where he stays one person when the tune falls an octave


def hummed():
    """The same line without its words: the version to sing over."""
    return close.lead(s, TUNE, HOW, vary=.3, reach=.012, touch=TOUCH)


def hummer():
    """The dancer: one voice, further off than hers, with its mouth shut."""
    return close.many(s, page.sings("hummer"), ((75, .3, .02, .97, 0),), .22, 1.6)


def joiners():
    """Two others are already holding her note when she lets go of it."""
    return close.joiners(s, TUNE, lambda section, line: section in ("c1", "c2", "c3") and line in (3, 4), 2.0)


PLAYERS = dict(lead=lead, hummed=hummed, hummer=hummer, joiners=joiners)
