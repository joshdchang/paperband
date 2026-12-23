"""Who the players are. Two guitarists with the arm in the hand, an acoustic doubling the strum for air, a bass with a tune, one drummer. That is the whole wall."""
import numpy as np

from soundings.players import arm, ensemble as p
from soundings.sound import SR, band, bell, fx, shelf, silence
from . import road
from .score import SCORE as s, SHEET as page

# tuned so that D and A ring on top of everything; low string to high
LEFT = {"D": [45, 50, 57, 62, 64, 69], "Bm7": [47, 54, 57, 62, 64, 69], "G": [43, 50, 57, 62, 66, 69], "Asus": [45, 52, 57, 62, 64, 69], "A": [45, 52, 57, 61, 64, 69], "Em7": [40, 47, 55, 62, 64, 69]}
RIGHT = {"D": [50, 57, 62, 66, 69, 74], "Bm7": [47, 57, 62, 66, 69, 74], "G": [50, 55, 62, 66, 69, 74], "Asus": [45, 57, 62, 64, 69, 74], "A": [45, 57, 61, 64, 69, 76], "Em7": [47, 55, 62, 66, 69, 74]}
SHAPE = {"D": "x54232", "Bm7": "x24232", "G": "320002", "Asus": "x02230", "A": "x02220", "Em7": "022033"}
SHAPE |= {k + "^": "".join("x" if c == "x" else str(int(c) + 1) for c in v) for k, v in SHAPE.items()}


def chord(book, bar):
    k = s.bars[bar]
    return [m + (k[-1] == "^") + (.5 if page.up(bar) == .5 else 0) for m in book[k.rstrip("^")]]


def hands(name, book, seed, deep, wet, dry, side, drive, only=None, long=.26, tag="soft", cab="chime", bite=.4, keep=False):
    """One guitarist: what the page says, and the arm: a sag after every stroke, on top of what the van does to everybody."""
    how, rows, leans = dict(D=.9, d=.5, U=.8, u=.45, H=.95), [], []
    for e in page.events(name):
        if only and s.section(e.bar)[0] not in only:
            continue
        v = e.hard or how[e.what]
        rows.append((s.at(e.bar, e.beat), chord(book, e.bar), v, s.long(e.bar, e.beat, max(e.beats, .5) if e.what in "dDuU" else e.beats) * 1.05, e.what in "DdH"))
        if e.what in "DH":
            leans.append((s.at(e.bar, e.beat), v))
        if keep and e.what == "H":  # the hand doesn't stop: one big stroke let ring sounds bowed
            for i in range(1, int(e.beats * 2)):
                rows.append((s.at(e.bar, e.beat + i / 2), chord(book, e.bar)[(2 if i % 2 else 0):], v * (.62 if i % 2 == 0 else .48), s.U * 1.1, i % 2 == 0))
    a = arm.lean(s, leans, seed, deep) + road.lean(arm.STEP)[: s.N // arm.STEP + 2]
    y = arm.guitar(s, rows, a, seed, side, drive, cab, wet, dry, long, tag, bite=bite)
    if S0 in {round(r[0], 3) for r in rows}:  # the first chord, backwards into itself, still a semitone up
        first = next(r for r in rows if round(r[0], 3) == S0)
        z = arm.guitar(s, [(*first[:3], 1.6 * s.U, True)], np.ones(len(a)), seed + 5, side, drive, cab, wet, dry, long, tag)
        y = y + arm.swell(z, s, road.T, 5, -1)
    return y


S0 = round(road.T, 3)


def wall():
    """On the left, strumming. You hear the pick."""
    return hands("wall", LEFT, 11, .45, .4, .95, -.85, 6, bite=.5)


def wide():
    """On the right, one big stroke a bar and the hand still going under it."""
    return hands("wall.2", RIGHT, 23, .6, .36, .95, .8, 6, long=.3, bite=.5, keep=True)


def shine():
    """An acoustic strummed under the wall for the top of it, where the amplifiers have nothing."""
    loud = ("pass", "c1", "after", "c2", "wheel", "c3", "bet")
    play = page.strum("wall")
    return p.strum(s, SHAPE, lambda bar: [r for r in play(bar) if s.section(bar)[0] in loud], 0, body="wood")


def bass():
    return p.bass(s, page.bass("bass", 38), player="fingers", kick=p.feet(s, page.drums()), sub=.45)


def drums():
    return p.drums(s, page.drums(), kit="live")


PLAYERS = dict(wall=wall, wide=wide, shine=shine, bass=bass, drums=drums)
