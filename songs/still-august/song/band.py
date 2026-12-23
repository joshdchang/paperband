"""One low guitar in the air, and everything else is under the water.

The guitar's strings are let down six frets, shapes in E, the two top strings open and ringing in every chord (F and B flat). DEEP is what is heard from below: a felt piano and a little harmonium saying the call, cellos and strings holding
its chord, all of it through song/water.py. Nobody doubles anybody loosely: a line has one player, or a section that was recorded as one."""
import numpy as np

from soundings import SR, instruments
from soundings import ensemble as p
from soundings.sound import band, bell, comp, db, fx, put, room, shelf, silence, trim
from soundings.instruments.guitar import pedalsteel
from . import water
from .score import SCORE as s, SHEET as page

CAPO = -6
SHAPE = {"Bb": "022100", "Bb/D": "4x2100", "Eb": "x02200", "Ebm": "x02210", "Gm": "x46600", "F": "x24442", "Fsus": "x24400", "Dm": "466444", "Cm": "244200", "F/A": "x6444x", "Ab": "x00232", "Gb": "x32010", "C": "244300", "Eb/F": "x22200"}
LOW = {"Bb": "6", "Bb/D": "6", "Dm": "6", "Cm": "6", "C": "6", "Ab": "4"}
T, S = s.N / SR, s.S
WET = [k for k in ("under", "c1", "c2", "down", "c3", "end") if k in s.form]


def bars(*names):
    return [b for k in names if k in s.form for b in range(S(k), S(k) + s.form[k][1])]


def thumb():
    """Close, low, thumb and the flesh of the fingers. It eases off under her and speaks in the holes."""
    hears = [(r[0][0], r[-1][0] + r[-1][2] - r[0][0], .5) for _, r in page.tune]
    return p.pick(s, SHAPE, page.pick("thumb", LOW, .6), CAPO, 4, "thumb", body="measured", hears=hears, sway=.02)


def strum():
    return p.strum(s, SHAPE, page.strum("strum"), CAPO, body="wood", air=0)


def held(where, up=0, hard=.55):
    """The chord, tied over wherever the next bar has the same note."""
    out, where = [], set(where)
    for m in range(36, 90):
        start = None
        for b in range(s.total + 1):
            on = b < s.total and b in where and any(x + up == m for x in s.chord(b)[1])
            if on and start is None:
                start = b
            if not on and start is not None:
                out.append((start, 0, m, 4 * (b - start) + .1, hard))
                start = None
    return out


def play(name, rows, **k):
    return instruments.play(name, [(s.at(b, q), m, s.long(b, q, d), v) for b, q, m, d, v in rows], T, 3, **k)


def dry(where):
    """Everybody who is under the water, before the water: (the call on a felt piano, the reeds, the held chord)."""
    call = [r for r in page.notes("call", 58) if r[0] in where]
    keys = [(b, q + (.03 if up else 0), m + up, min(d + 1, 4 - q), v) for b, q, m, d, _ in call for up, v in ((0, .62), (12, .5))]
    keys += [(b, 0, s.chord(b)[0] + (12 if s.chord(b)[0] < 34 else 0), 4, .5) for b in where]
    keys += [(b, q, s.chord(b)[1][j], 4 - q, .34) for b in where for q, j in ((1, 1), (1.5, 2), (2.5, 3), (3, 2))]
    sung = [[(s.at(b, q), m, s.long(b, q, d) * .98, "OH", 1)] for b, q, m, d, _ in call]
    joined = []
    for r in sung:  # one breath as long as the notes touch
        if joined and abs(joined[-1][-1][0] + joined[-1][-1][2] - r[0][0]) < .08:
            joined[-1] += r
        else:
            joined.append(r)
    reeds = instruments.play("harmonium", [(t, m, d, .5) for r in joined for t, m, d, *_ in r], T, 3)
    chord = play("strings", held(where, 0, .5)) * 1.0
    low = p.bowed(s, [(b, 0, (lambda n: n if n >= 38 else n + 12)(s.chord(b)[0]), 4.1, -24) for b in where], high=1800, grow=.4)
    # the same low guitar, down there with them: every chord rolled and left to ring
    hand = {b: [(0, 40, "654", 0), (1, 34, "3", 0), (2, 34, "2", 0), (3, 36, "1", 0), (6, 28, "4", 0), (8, 30, "3", 0), (10, 30, "2", 0), (12, 30, "1", 0), (14, 24, "3", 0)] for b in where}
    guitar = p.pick(s, SHAPE, lambda b: hand.get(b, []), CAPO, 11, "drowned", body="measured", sway=.02)
    still = lambda b: (72, 77, 72, 77, 84) if s.bars[b] in ("F", "F/A") else (70, 77, 82, 77, 77 if b + 1 < s.total and s.bars[b + 1] in ("F", "F/A", "Fsus") else 70)  # the two open strings of the guitar, in bells: they stay where they are while the chords go by under them
    bars_of_wood = p.vibes(s, [(b, q, m, .3 - .03 * i) for b in where for i, (q, m) in enumerate(zip((.5, 1.5, 2, 3, 3.5), still(b)))])
    return play("piano_felt", keys), reeds, chord, low, guitar, bars_of_wood


def even(y, vol):
    a = np.abs(y).max(1) > 1e-4
    return y * np.float32(db(vol) / (y[a].std() + 1e-9)) if a.any() else y


def deep():
    out = silence(s.N)
    piano, reeds, chord, low, guitar, bells = dry(bars(*WET))
    y = even(piano, -15) + even(reeds, -33) + even(chord, -46) + even(low, -40) + even(guitar, -13) + even(bells, -20)
    y = water.under(y.astype("f"))
    # The line that is there from the first footstep, both times: this same music, backwards, coming up through the boards
    for a in (s.at(S("under")), s.at(S("c3"))):
        n = round(min(a - .02, 4.3) * SR)
        back = y[round(a * SR): round(a * SR) + n][::-1].copy()
        t = np.linspace(0, 1, len(back), dtype="f")[:, None]
        back = band(back, 60, 1400) * (1 - t) + band(back, 60, 6000) * t
        put(out, trim(back * (.03 + .97 * t ** 3), .3, .03), a - len(back) / SR - .02, -1)
    t = np.arange(s.N) / SR
    for a in (s.at(S("under")), s.at(S("c3"))):  # the water is heard first, for as long as it takes to be under it
        y *= np.interp(t, [a - .05, a, a + .3, a + .9], [1, .1, .2, 1]).astype("f")[:, None]
    return out + y


def upright():
    row = page.bass("upright")
    return instruments.play("bass_upright", [(s.at(b, q), m, s.long(b, q, d), v * .85) for b in range(s.total) for q, m, d, v in row(b)], T, 8)


def sub():
    row = page.bass("upright")
    y = p.under(s, [(s.at(b, q), [m], .75, s.long(b, q, d)) for b in range(s.total) for q, m, d, v in row(b)])
    return np.stack([y, y], 1)


def cello():
    """One of them, up in the air with her: the bottom of the chord, arriving so slowly that nobody sees it come."""
    rows = [(b, 0, s.chord(b)[1][0], 4.05, -27) for b in bars("v1", "v2") if s.section(b)[1] > 0]
    return p.bowed(s, rows, high=2600, grow=1.2)


def steel():
    """A long way down the shore. It has the call too, slower, and only when nobody is singing."""
    rows, one = [], []

    def says(b, path, long, hard=.55):
        rows.append((s.at(b, path[0][0]), [(s.long(b, path[0][0], q - path[0][0]), m) for q, m in path], s.long(b, path[0][0], long), hard))
    u, v = S("up"), S("v1")
    says(u, [(0, 67), (.8, 70)], 3.6)
    says(u + 1, [(0, 72), (1.4, 70), (2.4, 67)], 3.8, .5)
    says(S("c1", 8), [(0, 65), (.7, 67), (2.2, 70)], 4, .5)
    return p.side(pedalsteel.play(s.N, [rows], 5, bright=.7, rock=.12), .25)


def harmonium():
    """The warm in the air: under the second verse, and under all of the last chorus."""
    rows = held(bars("v1", "v2", "c2", "c3"), 0, .5)
    return play("harmonium", rows, bellows=[(0, .2), (s.at(S("v1", 1)), .3), (s.at(S("v1", 5)), .6), (s.at(S("v2")), .3), (s.at(S("c2")), .7), (s.at(S("down")), .3), (s.at(S("c3")), .8), (s.at(S("end")), .7), (T, .2)])


def piano():
    """High and few: one note after each of her long ones, where the light comes through."""
    rows = []
    for c in ("c2", "c3"):
        for b in bars(c):
            ch = s.chord(b)[1]
            rows += [(b, 1, ch[2] + 12, 2.5, .5), (b, 1.5, ch[3] + 12, 2, .55), (b, 3, ch[1] + 12, 1.5, .42)]
    return play("piano_felt", rows)


def drums():
    return p.drums(s, page.drums(), kit="live", loose=.2, ghosts=0, room=.45, weight=8, beater=-2, cloth=.8, tone=160, note=50)


PLAYERS = dict(thumb=thumb, strum=strum, deep=deep, upright=upright, sub=sub, cello=cello, steel=steel, harmonium=harmonium, piano=piano, drums=drums)
