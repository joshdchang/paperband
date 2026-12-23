"""One guitar figure and whoever joins in on it. 3 2 1 and a leap: page.notes("figure"). Everybody plays that in their own octave, or holds the chord, or is the kick.
The steel has one thing to say, the leap, and is there when she lets go of it."""
import numpy as np

from soundings import SR, instruments
from soundings import ensemble as p
from soundings.instruments.guitar import pedalsteel
from soundings.sound import bell, comp, fx, room, shelf
from .score import SCORE as s, SHEET as page

CAPO = 4  # shapes in G: 1 is the open G string, 3 the open B, 6 the open E
SHAPE = {"B": "320033", "B/D#": "x20033", "E": "x32033", "F#": "xx0232", "F#sus": "xx0233", "G#m": "022033", "D#m": "x24432", "C#m": "x02010", "A": "xx3213", "E/G#": "3x2013", "Em/G": "xx1013"}
LOW = {"B": "6", "F#": "4", "F#sus": "4", "G#m": "6", "A": "4", "E/G#": "6", "Em/G": "4"}
T, S = s.N / SR, s.S
F = page.notes("figure", 59, .6)


def of(*names):
    return {b for k in names if k in s.form for b in range(S(k), S(k) + s.form[k][1])}


def tune(rows, lean=1.0):
    """The leap is what is meant; the notes before it are on the way there."""
    out = []
    for b, q, m, d, v in rows:
        far = d >= .9
        out.append((b, max(q, .05) if b == 0 else q, m, d + (.6 if far else .35), lean * (.8 if far else .56 + .06 * (q % 1.5 == 0))))
    return out


def thumb(bar):
    """What the same hand does under it: the bass string, and one in the middle, quietly."""
    l = LOW.get(s.bars[bar], "5")
    if s.section(bar) == ("pre", 3):
        return [(0, 28, l, 0)]
    return [(0, 30, l, 0), (6, 17, "4", 0), (8, 24, l, 0), (14, 17, "4", 0)]


def fingers():
    lines = [(r[0][0], r[-1][0] + r[-1][2] - r[0][0], .7) for _, r in page.tune]
    return p.pick(s, SHAPE, thumb, CAPO, 4, "fingers", tune=tune(F), body="measured", hears=lines, sway=.02)


def twelve():
    """The same again on twelve strings, across from it: so the octave above is there from the third bar."""
    rows = [r for r in F if not (r[0] in of("v1") and (r[0] - S("v1")) % 2 == 0)]  # under her lines there is one guitar, and two in the holes
    return p.pick(s, SHAPE, lambda b: [(0, 24, LOW.get(s.bars[b], "5"), 0)], CAPO, 9, "twelve", tune=tune(rows, .95), body="twelve")


def mandolin():
    rows = [(b, q, m + 12, d + .3, .5 + .15 * (d >= .9), "flesh") for b, q, m, d, v in F if b in of("c1", "go")]
    return p.on(s, "mandolin", rows, 6)


def banjo():
    """Rolled softly with the flesh of the fingers, the figure and the open strings round it."""
    rows = []
    for b in sorted(of("c1", "go") - {S("go", 3)}):
        mine = {round(q * 4): m for bb, q, m, d, v in F if bb == b}
        ch = sorted(s.chord(b)[1])
        for k in range(0, 16, 1):
            if k in mine:
                rows.append((b, k / 4, mine[k] + (12 if mine[k] < 62 else 0) * 0, .4, .55, "flesh"))
            elif k % 2:
                rows.append((b, k / 4, ch[(k // 2) % 3 + 0], .3, .3, "flesh"))
    return p.on(s, "banjo", rows, 8)


def piano():
    """Both hands on the figure when everybody has it, and the floor of the chord."""
    rows = []
    for b, q, m, d, v in F:
        if b in of("c1", "go"):
            v = .62 if d >= .9 else .46
            rows += [(b, q, m, d + .2, v), (b, q, m + 12, d + .2, v * .95)]
    for b in sorted(of("pre", "c1", "go")):
        low = s.chord(b)[0]
        rows += [(b, 0, low + 12 * (low < 32), 3.9, .55), (b, 0, low + 12 + 12 * (low < 32), 3.9, .5)]
    return instruments.play("piano_felt", [(s.at(b, q), m, s.long(b, q, d), v) for b, q, m, d, v in rows], T, 3)


def strum():
    play = page.strum("strum")
    return p.strum(s, SHAPE, lambda bar: [(q, f * .7, *r) for q, f, *r in play(bar)], CAPO, body="wood", air=0)


def upright():
    play = page.bass("upright")
    return instruments.play("bass_upright", [(s.at(b, q), m, s.long(b, q, d), v * .85) for b in range(s.total) for q, m, d, v in play(b)], T, 8)


def sub():
    """Under the upright, the note a speaker moves for. Not heard as anything."""
    play = page.bass("upright")
    st = [(s.at(b, q), [m], .75, s.long(b, q, d)) for b in range(s.total) for q, m, d, v in play(b)]
    y = p.under(s, st)
    return np.stack([y, y], 1)


def held(up=0, only=None):
    """The chord, tied over wherever the next bar has the same note."""
    out = []
    for m in range(40, 90):
        start = None
        for b in range(s.total + 1):
            on = b < s.total and (only is None or b in only) and any(x + up == m for x in s.chord(b)[1])
            if on and start is None:
                start = b
            if not on and start is not None:
                out.append((start, 0, m, 4 * (b - start) - .05, .55))
                start = None
    return out


def harmonium():
    way = [(0, .35), (s.at(S("v1")), .4), (s.at(S("pre")), .4), (s.at(S("c1")), .85), (s.at(S("go", 2)), .8), (T, .1)]
    return instruments.play("harmonium", [(s.at(b, q), m, s.long(b, q, d), v) for b, q, m, d, v in held()], T, 2, bellows=way)


def cello():
    """Under everybody from the first bar: the bottom of the chord. In the chorus a second one has the leaps with her."""
    rows = []
    for b in range(s.total):
        low = s.chord(b)[0]
        n = low + 12 if low + 12 >= 38 else low + 24
        rows.append((b, 0, n, 4.05, -27))
        if b not in of("open"):
            rows.append((b, 0, s.chord(b)[1][0], 4.05, -31))
    return p.bowed(s, rows, high=2300, grow=.8)


def fiddle():
    """Two of them, with the people: they only have what everybody sings."""
    rows = page.notes("all", 59, .7)
    out = 0
    for j, (pan, up, g) in enumerate(((-.6, 0, -26), (.6, 12, -31))):
        y = p.bowed(s, [(b, q + .01 * j, m + up, d, g + 2 * (d > 1)) for b, q, m, d, v in rows], "vn", 180, 3400, .9)
        out = out + p.side(y, pan)
    return out


def steel():
    """The leap, in her own octave: it comes up to her note from the one next door, the way a pedal pulls, and is still there when she lets go. A string underneath stays where it is.
    An octave's slide was a cartoon ("somebody demonstrating how far they can bend a note")."""
    one, two = [], []

    def leap(b, to, beats, hard, under, q=0, then=()):
        t = s.at(b, q)
        one.append((t - .02, [(0, to - 2), (.09, to)], s.long(b, 0, beats), hard))
        two.append((t - .035, [(0, under), *((s.long(b, q, u), m) for u, m in then)], s.long(b, 0, beats), hard * .6))
    o, c, g = S("open"), S("c1"), S("go")
    leap(o + 3, 71, 7.6, .5, 63)
    leap(c, 66, 3.8, .7, 63)
    leap(c + 2, 68, 4.4, .75, 64, 3.5)
    leap(c + 6, 71, 7.4, .8, 64)
    leap(c + 12, 66, 1.9, .7, 63)
    leap(c + 12, 68, 2.4, .75, 64, 3.5)
    leap(c + 14, 73, 7.0, .85, 67, .5, then=((3.4, 66),))
    leap(g, 71, 7.6, .7, 66)
    return p.side(pedalsteel.play(s.N, [one, two], 5, bright=.75, rock=.12), .15)


def glow():
    """Warm, under the wood. If anybody notices it, it is too loud."""
    rows = held(12, of("pre", "c1", "go"))
    return instruments.play("synth", [(s.at(b, q), m, s.long(b, q, d), .5) for b, q, m, d, v in rows], T, patch="warm", who="glow", knob=[(0, .4), (s.at(S("c1")), .55), (T, .4)])


def drums():
    return p.drums(s, page.drums(), kit="live", loose=.25, ghosts=0, room=.45, weight=8, beater=0, cloth=.8, tone=165)


PLAYERS = dict(fingers=fingers, twelve=twelve, mandolin=mandolin, banjo=banjo, piano=piano, strum=strum, upright=upright, sub=sub, harmonium=harmonium, cello=cello, fiddle=fiddle, steel=steel, glow=glow, drums=drums)
