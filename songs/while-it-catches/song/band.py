"""Who plays, and how each of them sits. What they play is on the page, song.txt.

One guitar has the figure from the first second. The twelve-string, the mandolin, the banjo and the piano play the same notes with it, each a row further off; bows, reeds and the bass are the ground
under them, which is the only thing that moves."""
import numpy as np

from soundings import ensemble as p
from soundings import instruments
from soundings.sound import bell, fx, room, shelf
from . import hand
from .score import CAPO, SCORE as s, SHEET as page

ONE = 52 + CAPO  # where the hands have 1
SHAPE = {"E": "022100", "E/G#": "422100", "A": "x02220", "C#m": "x46650", "B": "x24440", "Bsus": "x24400", "F#m": "244222", "F#/A#": "x14322", "C": "x32010", "E/B": "x22100"}  # low string to high
LOW = {"E": "6", "E/G#": "6", "F#m": "6"}


def figure():
    """The one who starts it. Close, wooden, fingers."""
    return hand.guitar("figure", "figure", "thumb", SHAPE, LOW, CAPO, ONE, 4)


def twelve():
    """The next row: the same hand on twelve strings, whose thin pairs are an octave up."""
    a, b = (hand.guitar("twelve", "twelve", None, SHAPE, LOW, CAPO, ONE, seed, twelve=True) for seed in (9, 23))
    return p.side(a.mean(1, keepdims=True) * [1, 1], -.8).astype("f") + p.side(b.mean(1, keepdims=True) * [1, 1], .8).astype("f")


def mando():
    return p.on(s, "mandolin", hand.together(page.notes("mando", ONE + 12, .55)), 6, hand=.1)


def banjo():
    """With the flesh of the fingers, so that it is a glint and not a rattle."""
    return p.on(s, "banjo", [(b, q, m, d, v, "flesh") for b, q, m, d, v in hand.together(page.notes("banjo", ONE + 12, .5))], 8, hand=.3)


def strum():
    play = page.strum("strum")
    return p.strum(s, SHAPE, lambda bar: [(q, f * .82, *r) for q, f, *r in play(bar)], CAPO, body="wood")


def upright():
    play = page.bass("upright")
    rows = [(b, q, m, d, v) for b in range(s.total) for q, m, d, v in play(b)]
    y = p.on(s, "bass_upright", rows, 8)
    low = p.under(s, [(s.at(b, q), (m,), v, s.long(b, q, d)) for b, q, m, d, v in rows])
    return y + .55 * np.repeat(low[:, None], 2, 1) * (y.std() / (low.std() + 1e-9))


def _bow(row, one, at_six=-27):
    return [(b, q, n, d, at_six + 18 * (v - .6)) for b, q, n, d, v in page.notes(row, one)]


def cello():
    return p.bowed(s, _bow("cello", ONE - 12), high=2600, grow=.5)


def fiddle():
    """Two of them, low on the instrument, one each side: warm and never a sheen on top."""
    a = p.bowed(s, _bow("fiddle", ONE), "vn", 180, 3600, 1.0, .9, .35)
    b = p.bowed(s, [(x, q + .03, n - 12, d, g) for x, q, n, d, g in _bow("fiddle", ONE)], "vc", 150, 3400, 1.0, .9, .35)
    return p.side(a, .85) + p.side(b, -.85)


def reeds():
    """A harmonium under everybody. It is the ground getting warm."""
    rows = [(e.bar, e.beat, m, e.beats, .5) for e in page.events("reeds") for m in sorted(s.chord(e.bar)[1][:3])]
    return p.on(s, "harmonium", rows, 2)


def keys():
    """The upright in the packing shed: the figure in octaves, or the chord."""
    return p.piano(s, page.chords("keys", ONE, .5) + hand.together(page.notes("keyfig", ONE + 12, .5)) + [(b, q, m - 12, d, v * .8) for b, q, m, d, v in hand.together(page.notes("keyfig", ONE + 12, .5))], name="piano_upright")


def glow():
    """What the light does to the air. Nobody should notice it, only its going."""
    rows = [(e.bar, 0, m, 4.1, .5) for e in page.events("glow") for m in s.chord(e.bar)[1][1:]]
    return p.on(s, "tape_strings", rows, 2)


def drums():
    return p.drums(s, page.drums(), kit="live", loose=.3, ghosts=0, weight=7, beater=2)


PLAYERS = dict(figure=figure, twelve=twelve, mando=mando, banjo=banjo, strum=strum, upright=upright, cello=cello, fiddle=fiddle, reeds=reeds, keys=keys, glow=glow, drums=drums)
