"""Who sings: the soft hum of Stay Till the Static, close, telling one other person something. Others arrive as a line lets go, and in the second half of the chorus the valley has her line with her."""
from soundings.voice import close
from soundings.voice.gesture import Gestures
from soundings.voice.lead import sung_by
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
_ALL = dict(v1=(.17, .87, 2.8, .16, .004), pre=(.22, .9, 2.5, .16, .003), c1=(.32, .92, 1.9, .19, 0))
HOW = {k: v for k, v in _ALL.items() if any(q == k for q, _ in TUNE)}
HARD = dict(v1=(.8, .74, .78, .84, .7, .8), pre=(.8, .92, .9))


def lead():
    return sung_by("hum", s, TUNE, HOW, vary=.5, reach=.02, gestures=Gestures, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)})


def joiners():
    """Two people already holding her note and the one above as she lets go of it."""
    return close.joiners(s, TUNE, lambda section, line: section == "c1", 2.0)


def crowd():
    """Everybody in the rows: soft, wordless, wide."""
    return close.many(s, page.sings("crowd"), close.CROWD, .3, 1.7)


PLAYERS = dict(lead=lead, joiners=joiners, crowd=crowd)
