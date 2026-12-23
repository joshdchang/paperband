"""The motorway: one drummer, one bass, and later the lights. What they play is on the page."""
from soundings.players import driven, ensemble as p
from soundings.sound import band, room
from .score import SCORE as s, SHEET as page

CAPO = 0
SHAPE = {"F": "xx3211", "F2": "xx3011", "Dm/F": "xx3231", "Bb/F": "xx3331", "C/F": "xx3553", "Bbm/F": "xx3321", "Bb": "x13331", "C": "x32010", "Dm": "xx0231", "Am": "x02210", "Bbm": "x13321"}  # low string to high


def bass():
    return p.bass(s, page.bass("bass"), player="fingers", kick=p.feet(s, page.drums(), loose=.35, ghosts=0), sub=.6, slides=0, ghosts=0)


def drums():
    return p.drums(s, page.drums(), kit="live", loose=.35, ghosts=0)


NEAR = {"F": 60, "F2": 60, "Dm/F": 62, "Bb/F": 62, "C/F": 60, "Bbm/F": 61, "Bb": 62, "C": 60, "Dm": 62}  # the guitar on the left moves by a step or not at all
OVER = {"F": 69, "F2": 67, "Dm/F": 69, "Bb/F": 70, "C/F": 67, "Bbm/F": 70, "Bb": 70, "C": 67, "Dm": 69}
FAR = {"F": (81, 77), "F2": (79, 77), "Dm/F": (81, 77), "Bb/F": (82, 77), "C/F": (76, 79), "Bbm/F": (82, 77), "Bb": (82, 77), "C": (76, 79), "Dm": (81, 77)}


def _in(bar, *names):
    return any(s.S(n) <= bar < s.S(n) + s.form[n][1] for n in names)


def _air(y, over):
    """The room they stand in, coming back from the other side."""
    return y + .3 * p.side(room(band(y, 250, 6000), .7, .7, 5200), over)


def left():
    """Eighths under the palm, one note to a bar. The palm lifts a little in the choruses; nothing else about it ever changes."""
    def play(bar):
        if _in(bar, "away", "lock", "dark", "brake", "off"):
            return ()
        big = _in(bar, "c1", "c2", "clouds", "c3")
        return [(q / 2, NEAR[s.bars[bar]], (.8, .5, .62, .5)[q % 4] * (1.1 if big else .9), .15 if big else .6, .48 if big else .4) for q in range(8)]  # in beats
    return _air(driven.eighths(s, play, 5, -.8, 11), .8)


def right():
    """The other hand of it: only between the left one's notes, three and three and two."""
    def play(bar):
        if not _in(bar, "pre1", "c1", "c2", "clouds", "c3", "v2") and not (_in(bar, "v1") and bar >= s.S("v1", 4)):
            return ()
        return [(q / 4, OVER[s.bars[bar]], v, .15, .7) for q, v in ((0, .7), (3, .6), (6, .72), (9, .5), (11, .6), (14, .66))]
    return _air(driven.eighths(s, play, 9, .8, 7, "twin", "both"), -.8)


def lamps():
    """Street lamps going over: one high note to a slab, ringing into the next."""
    return p.chime(s, [(s.at(b, q), FAR[s.bars[b]][q // 2], 1.5, .55 - .05 * q) for b in range(s.total) if _in(b, "c1", "c2", "clouds", "c3") for q in (0, 2)], 5, .5, 5)


PLAYERS = dict(bass=bass, drums=drums, left=left, right=right, lamps=lamps)
