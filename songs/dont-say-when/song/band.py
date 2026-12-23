"""Who the players are and how each of them sits. What they play is on the page, song.txt. All wood, strings and hands; the tape strings are only a glow under them.
The number after a name is the midi note that 1 is for that player."""
import numpy as np

from soundings import ensemble as p
from soundings.instruments.guitar import folk
from .score import SCORE as s, SHEET as page

CAPO = 0
SHAPE = {"C": "x32010", "C/E": "032010", "F": "133211", "G": "320003", "Gsus": "3x0013", "G/B": "x20003", "Am7": "x02010", "Am": "x02210", "Dm7": "xx0211", "Em7": "022030", "D/F#": "2x0232"}  # low string to high
LOW = {"C/E": "6", "F": "6", "G": "6", "Gsus": "6", "Em7": "6", "D/F#": "6", "Dm7": "4"}
ROLLS = {"C": "20120", "C/E": "20120", "F": "32130", "G": "00000", "G/B": "00000", "Gsus": "00010", "Am7": "22120", "Am": "22120", "Dm7": "02330", "D/F#": "0234x", "Em7": "20020"}
LINES = [(r[0][0], r[-1][0] + r[-1][2] - r[0][0], .8) for _, r in page.tune]


def fig(one=60, hard=.62):
    return [(b, q, n, d, v) for b, q, n, d, v in page.notes("fig", one, hard)]


def fingers():
    """The guitar in the first bar, and the last: the figure on the top strings, the thumb walking under it."""
    tune = [(b, max(q, .03) if b == 0 else q, n, max(d, 1), v) for b, q, n, d, v in fig(60, .95)]  # a hair after the first chord is held
    return p.pick(s, SHAPE, page.pick("fingers", LOW, .5), CAPO, 4, "fingers", tune, body="measured", hears=LINES, sway=.02)


def second():
    """The same figure on another guitar, across the room."""
    return p.on(s, "guitar", [(b, q, n, max(d, 1), v, "flesh") for b, q, n, d, v in page.notes("twelve", 60, .6)], 9)


def twelve():
    return p.on(s, "twelve_string", [(b, q, n, max(d, 1), v) for b, q, n, d, v in page.notes("twelve", 60, .6)], 3)


def mando():
    return p.on(s, "mandolin", [(b, q, n, max(d, .75), v, "flesh") for b, q, n, d, v in page.notes("mando", 60, .5)], 6)


def trem():
    """The other thing a mandolin does: hold a note by never leaving it alone. Far back, only under the long word."""
    return folk.mandolin(s, [(b, q, n, d, .5, True) for b, q, n, d, v in page.notes("trem", 72)], 11)


def high():
    """The last time, somebody takes the fiddle's line up where nobody has been."""
    return p.strings(s, [(b, q, n, d, .5) for b, q, n, d, v in page.notes("high", 72)], 5) + p.bowed(s, [(b, q, n, d, -31) for b, q, n, d, v in page.notes("high", 72)], "vn", 200, 4200, .9)


def banjo():
    play = page.pick("banjo", {}, .6)
    return folk.banjo(s, p.hands(ROLLS), lambda bar: [(q, .5 + .1 * (q % 6 == 0), k) for q, v, k, _ in play(bar)], 5, CAPO, soft=1, hears=LINES)


def strum():
    play = page.strum("strum")
    return p.strum(s, SHAPE, lambda bar: [(q, f * .82, *r) for q, f, *r in play(bar)], CAPO, body="wood")


def loud(v, at_six=-27):
    return at_six + 22 * (v - .67)


def fiddle():
    return p.bowed(s, [(b, q, n, d, loud(v)) for b, q, n, d, v in page.notes("fiddle", 60)], "vn", 180, 3400, .8)


def cello():
    return p.bowed(s, [(b, q, n, d, loud(v)) for b, q, n, d, v in page.notes("cello", 48)], high=2300)


def section():
    """The rest of the bows: the fiddle's line, and an octave under it, by a roomful."""
    return p.strings(s, [(b, q, n + o, d, .5) for b, q, n, d, v in page.notes("fiddle", 60) for o in (0, -12) if s.section(b)[0] in ("open", "pre", "c1", "out")])


def reeds():
    """A harmonium: the page has its low note, and it holds two of the chord's over that."""
    rows = [(b, q, m, d, .5) for b, q, m, d, v in page.notes("reeds", 48)]
    rows += [(b, 0, m, 3.97, .42) for b in range(s.total) if any(r[0] == b or r[0] == b - 1 and r[3] > 4 for r in rows) for m in s.chord(b)[1][:3]]
    return p.on(s, "harmonium", rows, 2)


def glow():
    rows = [(b, 0, m, 3.98, .5) for b in range(s.total) if s.section(b)[0] in ("c1", "dark", "pre") or s.section(b)[0] == "open" and s.section(b)[1] >= 4 for m in s.chord(b)[1]]
    return p.on(s, "tape_strings", rows, 2)


def piano():
    return p.piano(s, page.chords("piano", 60, .5))


def low():
    return [(b, q, n, d * .96, v) for b, q, n, d, v in page.notes("upright", 36, .7)]


def upright():
    return p.on(s, "bass_upright", low(), 8)


def under():
    """What a speaker moves for: the same notes, as one soft tone each, from the first big bar on."""
    y = p.under(s, [(s.at(b, q), [n], v, s.long(b, q, d)) for b, q, n, d, v in low()])
    return np.repeat(y[:, None], 2, 1)


def drums():
    return p.drums(s, page.drums(), kit="live", loose=.4, ghosts=0, weight=6, room=.45)


PLAYERS = dict(fingers=fingers, second=second, twelve=twelve, mando=mando, trem=trem, high=high, banjo=banjo, strum=strum, fiddle=fiddle, cello=cello, section=section, reeds=reeds, glow=glow, piano=piano, upright=upright, under=under, drums=drums)
