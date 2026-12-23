"""Who the players are. Two guitarists with the arm in the hand, an acoustic doubling the strum for air, a bass with a tune, one drummer. That is the whole wall."""
import numpy as np

from paperband import ensemble as p
from paperband.instruments.guitar import arm
from paperband import SR
from paperband.sound import band, room
from . import road
from .score import SCORE as s, SHEET as page

# Each has a tuning of their own for this song, so that D and A ring through everything; low string to high. None: leave that one alone.
TUNED = (40, 45, 50, 57, 62, 66), (38, 45, 57, 62, 66, 74)
_ = None
LEFT = {"D": [_, 45, 50, 57, 62, 66], "Bm7": [_, 47, 54, 57, 62, 66], "G": [43, 50, 55, 62, 66, _], "Asus": [_, 45, 52, 57, 62, 69], "A": [_, 45, 52, 61, 64, 69], "Em7": [40, 47, 55, 62, 64, 66], "D/F#": [42, 45, 54, 57, 62, 69]}
RIGHT = {"D": [_, 50, 57, 62, 66, 74], "Bm7": [_, 47, 57, 62, 69, 74], "G": [_, 50, 59, 62, 69, 74], "Asus": [_, 45, 57, 64, 69, 74], "A": [_, 52, 61, 64, 69, 76], "Em7": [40, 47, 59, 64, 67, 74], "D/F#": [_, 54, 57, 62, 69, 78]}
SHAPE = {"D": "x54232", "Bm7": "x24232", "G": "320002", "Asus": "x02230", "A": "x02220", "Em7": "022033", "D/F#": "200232"}
SHAPE |= {k + "^": "".join("x" if c == "x" else str(int(c) + 1) for c in v) for k, v in SHAPE.items()}


def ups():
    """How far up the page everybody is, a value every arm.STEP samples: like a capo, but in the arm, so that it can lean on the way."""
    out = np.zeros(s.N // arm.STEP + 2)
    for b in range(s.total):
        out[int(s.at(b) * SR / arm.STEP):] = page.up(b)
    return out


def rows(name, book):
    """The hand, off the page: (seconds, bar, beat, notes, how hard, seconds long, stroke). H is one that rings; the others are over when the next begins or the hand comes down."""
    how, out = dict(D=.95, d=.62, U=.8, u=.5, H=.95), []
    for e in page.events(name):
        long = s.long(e.bar, e.beat, max(e.beats, .5))
        out.append((s.at(e.bar, e.beat), e.bar, e.beat, book[s.bars[e.bar].rstrip("^")], e.hard or how[e.what], long * (.62 if e.what == "u" else .9 if e.what in "dU" else 1.02), "D" if e.what == "H" else e.what))
    return out


def held(x, a):
    """The last thing before a downbeat: the first chord backwards into itself, still a semitone up."""
    i = round(road.T * SR)
    y = x.copy()
    y[:i] = 0
    return band(arm.swell(y, s, road.T, 5, 1), 60, 3000)  # a rush, not a grinder


def hands(name, book, tuned, seed, deep, side, howls=(), **sound):
    """One guitarist: what the page says, and the arm: every big stroke dips and comes back, on top of what the van does to everybody."""
    play = rows(name, book)
    bar = arm.dips(s, [(t, v, long * 1.5) for t, _, _, _, v, long, c in play if c in "DU" and v > .7], seed, deep) + road.lean(arm.STEP)[: s.N // arm.STEP + 2] + ups()
    di = arm.strummed(s, play, bar, tuned, seed, who=name)
    extra = arm.howl(s, [(s.at(*at), m + page.up(at[0]), long, v) for at, m, long, v in howls], seed) if howls else None
    y = arm.stack(di, seed, side, extra=extra, **sound)
    return y + held(y, 0)


S = s.S
HOWL = [((S("v1", 6), 1), 81, 2.2, .5), ((S("c1", 3), 2), 74, .9, .5), ((S("wheel", 6), 1), 78, 1.4, .7), ((S("half", 6), 0), 78, 1.5, .5), ((S("back", 2), 0), 81, 3.1, .7), ((S("bet", 2), 0), 81, 3.1, .7)]


def wall():
    """On the left. You hear the pick."""
    return hands("wall", LEFT, TUNED[0], 11, .42, -.85, HOWL[::2], drive=20, cab="fuzz", clean=.3, wet=.3)


def wide():
    """On the right, other strings, other strokes, the arm further down."""
    return hands("wall.2", RIGHT, TUNED[1], 23, .55, .85, HOWL[1::2], drive=25, cab="fuzz", clean=.24, wet=.4, long=.3)


def wash():
    """What their two amplifiers leave in the room: the same chords with no hand in them, backwards and far behind."""
    loud = ("pass", "c1", "after", "c2", "wheel", "half", "c3", "bet")
    play = []
    for b in range(s.total):
        if s.section(b)[0] in loud and page.by_bar("wall").get(b):
            play.append((s.at(b), [m for m in RIGHT[s.bars[b].rstrip("^")] if m], .8, s.long(b, 0, 4), True))
    a = arm.lean(s, [(r[0], .8) for r in play], 31, .5) + road.lean(arm.STEP)[: s.N // arm.STEP + 2] + ups()
    return arm.guitar(s, play, a, 31, 0, 6, "warm", 1.0, .1, .34)


def sweep():
    """The van going by, the last four bars of the last chorus and the van stopping: both of them once more, every string let ring and only the arm moving. Weight, where there is nothing to play but the moment."""
    y = np.zeros((s.N, 2), "f")
    for k, book, seed, deep, side, dry in (("wall", LEFT, 11, .45, -.85, .95), ("wall.2", RIGHT, 23, .6, .8, .95)):
        play = []
        for b in [b for b in range(s.total) if (s.section(b)[0] in ("pass", "bet") or S("c3", 12) <= b < S("bet")) and page.by_bar(k).get(b)]:
            ring = [m for m in book[s.bars[b].rstrip("^")] if m]
            play.append((s.at(b), ring, .95, s.long(b, 0, 4) * 1.05, True))
            if b < S("bet", 2):  # and the hand doesn't stop
                play += [(s.at(b, i / 2), ring[(2 if i % 2 else 0):], .58 if i % 2 == 0 else .45, s.U * 1.1, i % 2 == 0) for i in range(1, 8)]
        a = arm.lean(s, [(r[0], .9) for r in play if r[2] > .9], seed, deep) + road.lean(arm.STEP)[: s.N // arm.STEP + 2] + ups()
        y += arm.guitar(s, play, a, seed, side, 6, "chime", .4, dry, bite=.5)
    return y + arm.swell(y, s, road.T, 5, -1)


def tune():
    """The half nobody had heard: one string high up, pushed hard, with the arm in it."""
    from paperband.instruments.guitar import solid
    got = page.notes("lead", 62, .8)
    if not got:
        return np.zeros((s.N, 2), "f")
    n = [(s.at(b, q), m, s.long(b, q, d) * 1.02, .95 if q % 1 == 0 else .75, 4 if m < 74 else 5, "pick") for b, q, m, d, v in got]
    bar = arm.dips(s, [(t, .8, long) for t, _, long, *_ in n if long > .3], 41, .22)
    di = solid.played(s.N, n, 41, tuning=(38, 45, 50, 57, 62, 66), pickup="warm", bar=bar, span=None, uneven=.5, late=.003)
    y = arm.stack(di, 41, -.12, drive=24, cab="sing", clean=.12, wet=.5, long=.2)
    return y + .5 * room(band(y, 300, 6000), 2.2, 1.1, 5000)


def shine():
    """An acoustic strummed under the wall for the top of it, where the amplifiers have nothing."""
    loud = ("pass", "c1", "after", "c2", "wheel", "half", "c3", "bet")
    play = page.strum("wall")
    return p.strum(s, SHAPE, lambda bar: [r for r in play(bar) if s.section(bar)[0] in loud], 0, body="wood")


def bass():
    return p.bass(s, page.bass("bass", 38), player="fingers", kick=p.feet(s, page.drums()), sub=.45)


def drums():
    return p.drums(s, page.drums(), kit="live", weight=8, flams=.4)


PLAYERS = dict(wall=wall, wide=wide, wash=wash, sweep=sweep, tune=tune, shine=shine, bass=bass, drums=drums)
