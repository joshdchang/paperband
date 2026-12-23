"""One guitar figure and whoever joins in on it. 3 2 1 and a leap: page.notes("figure"). Everybody plays that in their own octave, or holds the chord, or is the kick.
The steel has one thing to say, the leap, and is there when she lets go of it."""
import numpy as np

from soundings import SR, instruments
from soundings import ensemble as p
from soundings.instruments.guitar import pedalsteel
from soundings.sound import bell, comp, fx, room, shelf
from .score import SCORE as s, SHEET as page

# Two guitars, two ways to have F sharp ring. HIGH: shapes in D with the capo on the fourth fret, the figure on the two thinnest strings. DOWN: shapes in G on strings let down a half step, the figure an octave under that.
HIGH = dict(capo=4, one=66, low={"F#": "4", "F#/A#": "6", "B": "6", "G#m": "6", "E/G#": "6", "A": "4"}, shape={
    "F#": "xx0232", "F#/A#": "2x0232", "B": "320033", "C#": "x02220", "C#sus": "x02230", "D#m": "x24432", "G#m": "022000", "E": "x32010", "B/D#": "x20033", "Bm/D": "x10333", "F#/E": "x30232", "F#/C#": "x00232", "D": "x13331",
    "A": "xx3211", "E/G#": "032010"})
DOWN = dict(capo=-1, one=54, low={"F#": "6", "C#": "4", "C#sus": "4", "D#m": "6", "E": "4", "F#/E": "4", "F#/C#": "4", "B/D#": "6", "Bm/D": "4"}, shape={
    "F#": "320033", "F#/A#": "x20033", "B": "x32033", "C#": "xx0232", "C#sus": "xx0233", "D#m": "022033", "G#m": "x02010", "E": "xx3213", "F#/E": "xx3033", "F#/C#": "xx0033", "D": "x11343", "A": "x10331", "E/G#": "x03213",
    "B/D#": "3x2013", "Bm/D": "xx1013"})
FIRST, OTHER = HIGH, DOWN
T, S = s.N / SR, s.S
F = page.notes("figure", 54, .6)
BIG = ("c1", "go", "c2", "c3", "home")  # where everybody has the figure


def of(*names):
    return {b for k in names if k in s.form for b in range(S(k), S(k) + s.form[k][1])}


def tune(rows, up, lean=1.0):
    """The leap is what is meant; the notes before it are on the way there."""
    out = []
    for b, q, m, d, v in rows:
        far = d >= .9
        out.append((b, max(q, .05) if b == 0 else q, m + up, d + (.6 if far else .35), lean * (.8 if far else .56 + .06 * (q % 1.5 == 0))))
    return out


def thumb(bar, low):
    """What the same hand does under it: the bass string, and one in the middle, quietly."""
    l = low.get(s.bars[bar], "5")
    k, i = s.section(bar)
    if (k, i) in (("pre", 3), ("home", 3)) or (k, i) in (("v1", 1), ("v1", 5)):  # she has just said the word: the hand opens
        return [(0, 32, l, 0)]
    if k == "end" and i > 3:
        return [(0, 26, l, 0)] if i == 4 else None
    if k == "bridge" and i < 8:  # in threes, like the rest of the hand
        return [(q, 28 if q == 0 else 18, l, 0) for q in range((-16 * i) % 12, 16, 12)] + ([(0, 28, l, 0)] if (16 * i) % 12 else [])
    if k in ("c2", "c3") and i % 4 == 3:  # it digs in going round the corner
        return [(0, 34, l, 0), (6, 28, l, 0), (12, 32, l, 0)]
    return [(0, 30, l, 0), (6, 17, "4" if l != "4" else l, 0), (8, 24, l, 0), (14, 17, "4" if l != "4" else l, 0)]


def fingers():
    lines = [(r[0][0], r[-1][0] + r[-1][2] - r[0][0], .7) for _, r in page.tune]
    return p.pick(s, FIRST["shape"], lambda b: thumb(b, FIRST["low"]), FIRST["capo"], 4, "fingers", tune=tune(F, FIRST["one"] - 54), body="measured", hears=lines, sway=.02)


def twelve():
    """The same again on twelve strings, across from it: so the octave above is there from the third bar."""
    alone = {S("v1") + k for k in (0, 2, 4, 6)} | {S("v2") + k for k in (0, 1, 2, 3)} | (of("bridge") - {S("bridge") + k for k in (3, 9, 10, 11)}) | {S("end") + k for k in (0, 1, 3, 5, 6)}
    rows = [r for r in F if r[0] not in alone]  # under her lines there is one guitar, and two in the holes; and when she sees their FAces
    return p.pick(s, OTHER["shape"], lambda b: [] if b in alone else [(0, 24, OTHER["low"].get(s.bars[b], "5"), 0)], OTHER["capo"], 9, "twelve", tune=tune(rows, OTHER["one"] - 54, .95), body="twelve")


def mandolin():
    rows = [(b, q, 66 if m == 57 else m + 12, d + .3, .48 + .08 * (d >= .9), "flesh") for b, q, m, d, v in F if b in of(*BIG)]
    for b, q, m in ((S("pre"), 1.5, 71), (S("v2"), 2.5, 73), (S("bridge", 3), 2.5, 78)):  # LIGHT, SUgar, FAces: one glint each
        rows += [(b, q, m, 1.4, .5, "flesh"), (b, q + .5, m + (7 if m == 78 else -5), 1.2, .38, "flesh")]
    return p.on(s, "mandolin", sorted(rows), 6, hand=.3)


def banjo():
    """Rolled softly with the flesh of the fingers, the figure and the open strings round it."""
    rows = []
    for b in sorted(of(*BIG, "v2") - {S("go", 3), S("home", 3)}):
        mine = {round(q * 4): m for bb, q, m, d, v in F if bb == b}
        ch = [m + 12 for m in sorted(s.chord(b)[1])]
        for k in range(0, 16, 1):
            if k in mine:
                rows.append((b, k / 4, mine[k] + 12, .4, .55, "flesh"))
            elif k % 2:
                rows.append((b, k / 4, ch[(k // 2) % 3 + 0], .3, .3, "flesh"))
    return p.on(s, "banjo", rows, 8, hand=.3)


def piano():
    """Both hands on the figure when everybody has it, and the floor of the chord."""
    rows = []
    for b, q, m, d, v in F:
        if b in of(*BIG):
            v = .62 if d >= .9 else .46
            rows += [(b, q, m, d + .2, v), (b, q, m + 12, d + .2, v * .95)]
    for b in sorted(of("pre", *BIG)):
        low = s.chord(b)[0]
        rows += [(b, 0, low, 3.9, .55), (b, 0, low + 12, 3.9, .5)]
    return instruments.play("piano_felt", [(s.at(b, q), m, s.long(b, q, d), v) for b, q, m, d, v in rows], T, 3)


def strum():
    play = page.strum("strum")
    return p.strum(s, HIGH["shape"], lambda bar: [(q, f * .7, *r) for q, f, *r in play(bar)], HIGH["capo"], body="wood", air=0)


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
            on = b < s.total - 1 and (only is None or b in only) and any(x + up == m for x in s.chord(b)[1])
            if on and start is None:
                start = b
            if not on and start is not None:
                out.append((start, 0, m, 4 * (b - start) - .05, .55))
                start = None
    return out


def harmonium():
    way = [(0, .35), (s.at(1), .4), (s.at(2), .85), (s.at(4), .5), (s.at(S("v1")), .4), (s.at(S("pre")), .4), (s.at(S("c1")), .85), (s.at(S("go", 2)), .8), (s.at(S("v2")), .45), (s.at(S("c2")), .85), (s.at(S("bridge")), .4), (s.at(S("bridge", 8)), .5), (s.at(S("c3")), .95), (s.at(S("home", 3)), .9), (s.at(S("end")), .35), (s.at(S("end", 2)), .7), (s.at(S("end", 4)), .5), (T, .1)]
    return instruments.play("harmonium", [(s.at(b, q), m, s.long(b, q, d), v) for b, q, m, d, v in held()], T, 2, bellows=way)


def cello():
    """Under everybody from the first bar: the bottom of the chord. In the chorus a second one has the leaps with her."""
    rows = []
    for b in range(s.total - 1):
        low = s.chord(b)[0]
        n = low + 12 if low + 12 >= 38 else low + 24
        rows.append((b, 0, n, 4.05, -27))
        if b not in of("open"):
            rows.append((b, 0, s.chord(b)[1][0], 4.05, -31))
    return p.bowed(s, rows, high=2300, grow=.8)


def fiddle():
    """Two of them, with the people: they only have what everybody sings."""
    rows = page.notes("all", 54, .7)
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
        one.append((t - .02, [(0, to - 7), (.09, to - 5)], s.long(b, 0, beats), hard))
        two.append((t - .035, [(0, under - 5), *((s.long(b, q, u), m - 5) for u, m in then)], s.long(b, 0, beats), hard * .6))
    o, end, br, h = S("open"), S("end"), S("bridge"), S("home")
    leap(o + 2, 73, 7.6, .55, 67, then=((3.4, 66),))  # what hurts, in the first five seconds
    for c, under in ((S("c1"), 63), (S("c2"), 63), (S("c3"), 63)):
        leap(c, 66, 3.8, .7, under)
        leap(c + 2, 68, 4.4, .75, 64, 3.5)
        leap(c + 6, 71, 7.4, .8, 63 if c == S("c3") else 64, then=((4, 64),) if c == S("c3") else ())
    for c in (S("c1", 12),):
        leap(c, 66, 1.9, .7, 63)
        leap(c, 68, 2.4, .75, 64, 3.5)
        leap(c + 2, 73, 7.0, .85, 67, .5, then=((3.4, 66),))
    leap(S("c3", 12), 73, 7.0, .85, 67, .5, then=((3.4, 66),))
    leap(S("go"), 71, 7.6, .7, 66)
    leap(S("go", 2), 68, 6.5, .65, 63)
    # the bridge is the two of them: she says a thing and it looks where she is looking
    leap(br + 1, 69, 3.4, .6, 62, 1.5)
    leap(br + 3, 71, 1.4, .7, 68, 2.5)
    leap(br + 5, 69, 3.4, .6, 62, 1.5)
    leap(br + 7, 73, 4.0, .7, 66, 1)
    leap(br + 8, 66, 3.6, .5, 64, 1)
    leap(h, 71, 7.6, .85, 66)  # home
    leap(end + 2, 73, 6.0, .55, 67, then=((3.4, 66),))
    leap(end + 4, 71, 9.0, .5, 66)
    return p.side(pedalsteel.play(s.N, [one, two], 5, bright=.75, rock=.12), .15)


def glow():
    """Warm, under the wood. If anybody notices it, it is too loud."""
    rows = held(12, of("pre", *BIG))
    return instruments.play("synth", [(s.at(b, q), m, s.long(b, q, d), .5) for b, q, m, d, v in rows], T, patch="warm", who="glow", knob=[(0, .4), (s.at(S("c1")), .55), (s.at(S("v2")), .4), (s.at(S("c2")), .55), (T, .4)])


def drums():
    return p.drums(s, page.drums(), kit="live", loose=.25, ghosts=0, room=.45, weight=8, beater=0, cloth=.8, tone=165)


PLAYERS = dict(fingers=fingers, twelve=twelve, mandolin=mandolin, banjo=banjo, piano=piano, strum=strum, upright=upright, sub=sub, harmonium=harmonium, cello=cello, fiddle=fiddle, steel=steel, glow=glow, drums=drums)
