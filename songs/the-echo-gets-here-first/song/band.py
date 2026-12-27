"""One low breath with a tune, and a string that answers it.

    tune     a saxophone near a whisper, close and steady, in the middle of the room. It arrives on its notes instead of bending into them. From higher on there is a second one an octave under it
    over     the same tune an octave up on two flutes with no beginnings to their notes, far back: from the light on it is the tune's own air
    far      the string that says the end of a line back while it is still a place: dark, soft, mostly room
    wood     the string when it is somebody: a fingertip on nylon and felt on a piano's strings, on the same notes, low, heard as one. LATE says how long after the breath it comes; from the light on that is less than nothing
    hands    two people on the same kind of string, one near each ear, muted: root, fifth, ninth, fifth, round and round. It starts before you notice and never stops
    push     a piano with felt in it, both hands; the lid comes up as it goes
    deep     a sine that starts with a knock, and one person's fingers on an electric bass: one note a bar, held, then eighths on the same note. It never walks
    ring     what all of those leave in the air: the strings of the chord that nobody is touching (sympathy)
    under    more breaths, far apart and behind, holding the chord from the moment the tune goes up; none of them has the tune
    drums    one person in the room, sticks in cloth, at half the speed of the hands
    rewind   the ringing backwards, into the places where something opens

Taken out because blind listeners heard "product music" and "jazzy" in it: a solo for the string high up, and a bass with ideas of its own.
What is played is on the page, song.txt; how loud each is, is in mix.py."""
from functools import lru_cache

import numpy as np
from scipy.signal import lfilter

import paperband.ensemble as p
from paperband import instruments
from paperband.sound import bell, fx, highpass, hz, lowpass, room, shelf
from .score import SCORE as s, SHEET as page

T = s.N / 48000
S16 = s.U / 4
# (section, bar, how many sixteenths later the string is, how near it is 0-1)
LATE = [("dark", 0, 8, .15), ("dark", 2, 8, .35), ("reach", 0, 6, .6), ("light", 0, -2, 1), ("higher", 0, -2, 1)]
HARD = [("dark", 0, .5), ("reach", 0, .58), ("reach", 3, .72), ("light", 0, .76), ("light", 5, .86), ("higher", 0, .92), ("higher", 7, 1.0), ("last", 0, 1.0)]
UP = {"higher": 3, "last": 3}  # half steps
KEY = {"Dbmaj7": {0, 3, 10}, "Ebadd9": {0, 2, 5}, "Emaj7": {3, 6, 1}, "F#add9": {3, 5, 8}} | {k: {0, 1, 3, 5, 7, 8, 10} for k in ("Dbadd9", "Ab/C", "Bbm9", "Eb6", "Ab")}  # what may be said over a chord besides its own notes; everything in F over the others


def bar_of(k, b=0):
    return s.S(k) + b


CURVE = [(s.at(int(bar_of(k)) + b) if b == int(b) else s.at(bar_of(k) + int(b), (b % 1) * 4), v) for k, b, v in HARD]


def hard(t):
    return float(np.interp(t, *zip(*CURVE)))


def tone(bar, m):
    """The same note, or the nearest one that fits the ground it comes back over."""
    cs = {c % 12 for c in s.chord(min(bar, s.total - 1))[1]}
    scale = cs | KEY.get(s.bars[min(bar, s.total - 1)], {0, 2, 4, 5, 7, 9, 10})
    return m if m % 12 in scale else min((k for k in range(m - 3, m + 4) if k % 12 in cs), key=lambda k: abs(k - m))


@lru_cache(None)
def tune():
    """[(seconds, midi, seconds long, how hard, bar)]: a little behind the beat, the longest leaned on."""
    rng, out = np.random.default_rng(12), []
    for e in page.events("tune"):
        t = s.at(e.bar, e.beat)
        out.append((max(0, t + .008 + rng.normal(0, .006)), page.pitch(e, 53) + UP.get(s.section(e.bar)[0], 0), s.long(e.bar, e.beat, e.beats), float(np.clip(hard(t) * (1.05 if e.beats >= 1 else .86) * rng.uniform(.95, 1.04), .1, 1)), e.bar))
    return out


@lru_cache(None)
def said():
    """What the string says: [(seconds, midi, seconds long, how hard, how near)]. Until the light, the last two notes of a line, back again; from there on, the note the breath is about to land on."""
    rng, out, rows = np.random.default_rng(5), [], tune()
    for i, (t, m, d, v, bar) in enumerate(rows):
        late, near = [r[2:] for r in LATE if bar_of(r[0], r[1]) <= bar][-1]
        ends = i + 1 == len(rows) or rows[i + 1][0] - t > .95
        if s.section(bar)[0] == "last" or not (ends if late < 0 else ends or i + 2 >= len(rows) or rows[i + 2][0] - rows[i + 1][0] > .95):
            continue
        at = t + late * S16
        b = s.where(at + .02)[0]
        if late > 0 and s.section(b)[0] == "light":
            continue
        out.append((max(0, at + rng.normal(0, .004)), tone(b, m) if late > 0 else m, min(d, 1.6) + max(0, -late) * S16, float(v * (.62 + .2 * near)), near))
    return sorted(out)


def lead():
    """The breath; and when it is all higher, a second one under it where the first began, so that going up doesn't make it thin. A long note that would lean on the chord from below it has a third lower."""
    y = instruments.play("saxophone", [r[:4] for r in tune()], T, 41, soft=1.0, hide=.1, plain=.85)
    low = [(t + .012, m - (16 if d > .9 and (m + 1) % 12 in {c % 12 for c in s.chord(b)[1]} else 12), d, v) for t, m, d, v, b in tune() if s.section(b)[0] in ("higher", "last")]
    return .85 * y + instruments.play("saxophone", low, T, 47, soft=1.0, hide=.2, plain=.85)


def even(y, dbfs):
    """At one level while it plays, so that the parts of one instrument can be weighed against each other."""
    e = highpass(y, 60)
    loud = np.abs(e).max(1) > 1e-3
    return y * 10 ** (dbfs / 20) / (np.sqrt((e[loud] ** 2).mean()) + 1e-6)


def over():
    """Two flutes, an octave up."""
    out = np.zeros((s.N, 2), "f")
    for side in (-1, 1):
        rows = [(t + .02 + .015 * (side > 0), m + 12, d, .6 * v) for t, m, d, v, b in tune() if s.section(b)[0] in ("light", "higher", "last")]
        out += p.side(instruments.play("flute", rows, T, 260 + side, soft=1.0, hide=1.0, plain=1.0)[: s.N], .7 * side)
    return lowpass(out, 5200, 1)


def struck(got, seed, soft=0.0, wire=True):
    """A fingertip on a nylon string, felt on a piano's, and a little wire behind them. soft: 1 is somebody gentler."""
    got = [(max(0, t), m, d, float(np.clip(v, .05, 1))) for t, m, d, v in got]
    y = even(instruments.play("guitar", [(t, m - 12 * (m > 83), d, v, "flesh") for t, m, d, v in got], T, seed, worn=1.6, space=.4), -23 - 2 * soft)
    y = y + even(instruments.play("piano_felt", got, T, seed + 1, pedal=[], close=1.0, air=0), -27)
    if wire:
        y = y + even(instruments.play("piano_open", got, T, seed + 2, pedal=[]), -33)
    return y


def far():
    y = struck([(t, m, d, v * (1 - near) ** .5) for t, m, d, v, near in said() if near < .7], 21, soft=1)
    y = lowpass(y, 2200, 1)
    return y + 1.4 * highpass(room(y, 3.0, 1.1, 3500), 220)


def wood():
    return struck([(t, m, d, v * near ** .5) for t, m, d, v, near in said() if near > .3], 31)


def hands():
    """Left goes root, fifth, ninth, fifth on the eighths; right does the same from somewhere else in it on the sixteenths between, once there are any. Muted with the side of the hand."""
    rng, sides = np.random.default_rng(8), ([], [])
    for b in range(s.total):
        r = s.chord(b)[0]
        r += 12 * -(-(48 - r) // 12)
        ninth = 14 if (r + 14) % 12 in KEY.get(s.bars[b], {0, 2, 4, 5, 7, 9, 10}) | {c % 12 for c in s.chord(b)[1]} else 12
        fifth = 7 if (r + 7) % 12 in KEY.get(s.bars[b], {0, 2, 4, 5, 7, 9, 10}) | {c % 12 for c in s.chord(b)[1]} else 12
        turn = (0, fifth, ninth, fifth)
        for st, c in enumerate(page.cells.get(("hands", b), "") or ""):
            if c != "x":
                continue
            right, t = st % 2, s.at(b, st / 4)
            m = r + turn[(st // 2 + 2 * right) % 4] + 0 * right
            sides[right].append((t + rng.normal(0, .004), m, (1.5 if right else 2.2) * S16, float(np.clip(hard(t) * (.8 if st % 8 == 0 else .6 if not right else .5) * rng.uniform(.88, 1.1), .05, 1))))
    out = 0
    for i, got in enumerate(sides):
        out = out + p.side(struck(got, 71 + 9 * i, soft=1, wire=False), (-.75, .75)[i]) * (1, .8)[i]
    return out


# the ground

def row(name):
    """[(bar, sixteenth, how hard 0-1, sixteenths until the next)] of a row of digits."""
    got = []
    for b in range(s.total):
        cells = page.cells.get((name, b), "") or ""
        hits = [(q, int(c) / 9) for q, c in enumerate(cells) if c.isdigit()]
        end = 32 if s.section(b) == ("last", 0) else 16  # the last chord is left to ring; mix.py lets it die
        got += [(b, q, v, (hits[i + 1][0] if i + 1 < len(hits) else end) - q) for i, (q, v) in enumerate(hits)]
    return got


def lows():
    return [(b, q, s.chord(b)[0], v, n) for b, q, v, n in row("deep")]


def bass():
    rows = {}
    for b, q, m, v, n in lows():
        rows.setdefault(b, []).append((q / 4, m + 12 * (m < 28), n / 4 * (.99 if n > 12 else .92), v))
    return p.bass(s, lambda b: rows.get(b, []), 8, player="fingers", dirt=.1, kick=p.feet(s, page.drums()))


def floor():
    got = [(s.at(b, q / 4), m, s.long(b, q / 4, n / 4) * (1.0 if n > 12 else .93), .45 + .5 * v) for b, q, m, v, n in lows()]
    return p.both(instruments.play("synth", got, T, 43, patch="sub", fall=(7, .03), amp=(.008, 2.5, .8, .1), warm=.5, glide=.03).mean(1))


def push():
    rng, got = np.random.default_rng(9), []
    for b, q, v, n in row("push"):
        for i, m in enumerate(s.chord(b)[1]):
            got.append((s.at(b, q / 4) + .006 * i + rng.normal(0, .005), m, s.long(b, q / 4, n / 4) * (1.08 if n > 8 else .97), float(np.clip(v * (1 if i == 3 else .85), .05, 1))))
    y = instruments.play("piano_felt", got, T, 44, pedal=[], air=0)
    top = [(0, 1500), (s.at(bar_of("reach")), 2200), (s.at(bar_of("light")), 4500), (s.at(bar_of("light", 4)), 6500), (s.at(bar_of("higher")), 9000), (T, 7000)]
    dark, k = lowpass(y, 1500, 1), np.interp(np.arange(len(y)) / 48000, [a for a, _ in top], [(c - 1500) / 7500 for _, c in top])[:, None].astype("f")
    return dark + (y - dark) * k


# what is held

LONGER = [("dark", 0, 3.0, 3200), ("reach", 0, 2.8, 4200), ("light", 0, 3.4, 7500), ("higher", 0, 4.2, 10500), ("last", 0, 5.0, 9000)]


def sympathy(x, seed=17):
    """Every string of the chord that nobody is touching, driven by what is played: each a loop that only its own note and that note's overtones can feed, two a note, one nearer each ear. They are damped when the chord goes."""
    out, rng, mono = np.zeros((s.N, 2), "f"), np.random.default_rng(seed), highpass(x.mean(1), 90)
    changes = [b for b in range(s.total) if b == 0 or s.bars[b] != s.bars[b - 1]] + [s.total]
    at = [s.at(bar_of(k, b)) for k, b, *_ in LONGER]
    for a, z in zip(changes, changes[1:]):
        i = round(s.at(a) * 48000)
        n = (s.N if z == s.total else min(s.N, round((s.at(z) + .9) * 48000))) - i
        t60, top = (float(np.interp(s.at(a), at, [r[k] for r in LONGER])) for k in (2, 3))
        feed, damp = mono[i: i + n].copy(), np.ones(n, "f")
        if z != s.total:
            stop = round((s.at(z) - s.at(a)) * 48000)
            feed[stop:] = 0
            feed[max(0, stop - 1400): stop] *= np.cos(np.linspace(0, np.pi / 2, min(1400, stop), dtype="f")) ** 2  # let go, not cut: cut, it clicked at every change of chord
            damp = np.interp(np.arange(n), (stop - 2000, stop + 9000, n), (1, .25, 0)).astype("f")
        feed[:200] *= np.linspace(0, 1, 200, dtype="f")
        chord = {q % 12 for q in s.chord(a)[1]}
        for m in (m for m in range(48, 87) if m % 12 in chord):
            f = hz(m) * 2 ** (rng.normal(0, 2.5) / 1200)
            for ear in (0, 1):
                period = 48000 / (f * 2 ** ((ear - .5) * 2.4 / 1200))
                whole = int(period - .5)
                frac, g = period - .5 - whole, 10 ** (-3 * period / 48000 / t60)
                b1 = (1 - float(np.clip(top / 14000, .08, .85))) * .35
                den = np.zeros(whole + 3)
                den[0], den[1] = 1, -b1
                den[whole] -= g * (1 - b1) * (1 - frac)
                den[whole + 1] -= g * (1 - b1) * frac
                out[i: i + n, ear] += (lfilter([1], den, feed) * (1 - g) * 14 * damp * (.72 if m % 2 == ear else .5)).astype("f")
    return out


def ring():
    got = [(t, m, d, float(np.clip(v, .05, 1))) for t, m, d, v, _ in said()] + [(t, m + 12, d, float(np.clip(v * .8, .05, 1))) for t, m, d, v, _ in tune()]
    return highpass(sympathy(instruments.play("piano_felt", sorted(got), T, 61, pedal=[], air=0)), 130)


def under():
    """Breaths with no beginning, one to a note of the chord, each somewhere else in the room."""
    out = np.zeros((s.N, 2), "f")
    bars = [b for b in range(s.total) if s.section(b)[0] != "dark" and s.section(b) != ("last", 1)]
    for i, side in enumerate((-.8, .75, -.4, .5)):
        got = [(s.at(b) + .04 * i, max(44, s.chord(b)[1][i]), s.long(b, 0, 8 if s.section(b)[0] == "last" else 4) * .985, float(.55 * hard(s.at(b)))) for b in bars]
        out += p.side(instruments.play("saxophone", got, T, 210 + i, soft=1.0, hide=1.0)[: s.N], side)
    return highpass(out, 140)


def rewind():
    src, out = ring(), np.zeros((s.N, 2), "f")
    src = src + .7 * room(src, 2.2, 1.0, 6000)
    for (k, b), long in ((("reach", 0), 1.5), (("light", 0), 2.2), (("higher", 0), 1.6)):
        n, end = round(long * 48000), round(s.at(bar_of(k, b)) * 48000)
        take = src[end + 2000: end + 2000 + n][::-1]
        take = take / (np.sqrt((take ** 2).mean()) + 1e-6) * .06
        out[end - n: end] += (take * (np.linspace(0, 1, n) ** 1.8 * np.minimum(1, np.arange(n)[::-1] / 1800))[:, None]).astype("f")
    return highpass(out, 160)


# the beat

def drums():
    """One person in the room, sticks wrapped in cloth."""
    return p.drums(s, page.drums(), kit="live", loose=.3, ghosts=.05, room=.6, weight=10, beater=0, cloth=.9, tone=165)


PLAYERS = dict(tune=lead, high=over, far=far, wood=wood, hands=hands, push=push, bass=bass, floor=floor, under=under, ring=ring, rewind=rewind, drums=drums)
