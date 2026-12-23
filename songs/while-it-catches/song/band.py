"""Who plays, and how each of them sits. What they play is on the page, song.txt.

One guitar has the figure from the first second. The twelve-string, the mandolin, the banjo and the piano play the same notes with it, each a row further off; bows, reeds and the bass are the ground
under them, which is the only thing that moves."""
import numpy as np

from soundings import ensemble as p
from soundings import instruments
from soundings.sound import bell, fx, room, shelf
from .score import SCORE as s, SHEET as page

CAPO = 2  # shapes in G
SHAPE = {"A": "320033", "A/C#": "x20033", "D": "x32033", "Dadd9": "x32033", "D/F#": "x32033", "F#m": "022033", "E": "xx0232", "E/G#": "200232", "Esus": "xx0233", "Bm": "x02210", "B/D#": "x42220", "F": "x65343", "G": "133211", "Dm": "x35543", "A/E": "xx0033"}  # low string to high
LOW = {"A": "6", "F#m": "6", "E": "4", "Esus": "4", "E/G#": "6", "A/E": "4"}
HEARS = [(r[0][0], r[-1][0] + r[-1][2] - r[0][0], .7) for _, r in page.tune]


def _figure(row, body, seed, thumb, **k):
    return p.pick(s, SHAPE, page.pick(thumb, LOW, .55), CAPO, seed, row, tune=[(b, q or .03, *r) for b, q, *r in page.notes(row, 57, .62)], body=body, **k)


def figure():
    """The one who starts it. Close, wooden, fingers."""
    return _figure("figure", "measured", 4, "thumb", hears=HEARS, sway=.02)


def twelve():
    """The next row: the same notes on twelve strings, whose thin pairs are an octave up."""
    return _figure("twelve", "twelve", 9, "none", uneven=.8)


def mando():
    return p.on(s, "mandolin", [(b, q, m, d, v) for b, q, m, d, v in page.notes("mando", 69, .55)], 6, hand=.3)


def banjo():
    """With the flesh of the fingers, so that it is a glint and not a rattle."""
    return p.on(s, "banjo", [(b, q, m, d, v, "flesh") for b, q, m, d, v in page.notes("banjo", 57, .5)], 8, hand=.3)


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
    return p.bowed(s, _bow("cello", 45), high=2600, grow=.5)


def fiddle():
    """Two of them, low on the instrument, one each side: warm and never a sheen on top."""
    a = p.bowed(s, _bow("fiddle", 57), "vn", 180, 3600, 1.0, .9, .35)
    b = p.bowed(s, [(x, q + .03, n - 12, d, g) for x, q, n, d, g in _bow("fiddle", 57)], "vc", 150, 3400, 1.0, .9, .35)
    return p.side(a, .6) + p.side(b, -.6)


def reeds():
    """A harmonium under everybody. It is the ground getting warm."""
    rows = [(e.bar, e.beat, m, e.beats, .5) for e in page.events("reeds") for m in sorted(s.chord(e.bar)[1][:3])]
    return p.on(s, "harmonium", rows, 2)


def keys():
    """The upright in the packing shed: the figure in octaves, or the chord."""
    return p.piano(s, page.chords("keys", 57, .5) + page.notes("keyfig", 69, .5) + [(b, q, m - 12, d, v * .8) for b, q, m, d, v in page.notes("keyfig", 69, .5)], name="piano_upright")


def glow():
    """What the light does to the air. Nobody should notice it, only its going."""
    rows = [(e.bar, 0, m, 4.1, .5) for e in page.events("glow") for m in s.chord(e.bar)[1][1:]]
    return p.on(s, "tape_strings", rows, 2)


def drums():
    return p.drums(s, page.drums(), kit="live", loose=.3, ghosts=0, weight=7, beater=2)


PLAYERS = dict(figure=figure, twelve=twelve, mando=mando, banjo=banjo, strum=strum, upright=upright, cello=cello, fiddle=fiddle, reeds=reeds, keys=keys, glow=glow, drums=drums)
