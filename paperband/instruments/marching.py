"""A marching band, played by hands that know what they are doing: snares, tenors, five bass drums, cymbals, brass in unison, sousaphones, feet, a whistle, and sixty people breathing.

Every sound is a recording (banks/marching, CC0: banks/tools/marching.py fetches them). What makes it a line and not a kit is here:
  - a unison is several people, each with their own drum, their own few milliseconds and their own strike, never one hit made louder;
  - what they play is rudiments, so a row on the page says how a stroke is made and not only when: a flam is a small stroke before a big one, a roll is two strokes a hand, taps live near the head;
  - a bass-drum phrase is shared out one stroke to a person, and runs up and down the line;
  - brass is written short. Each note is tongued by each player, and a phrase ends together.

Rows of a page (sheet.py), one character a sixteenth (or 32 characters a bar):
  snares   1-9 one stroke, that hard; f flam; d two strokes of one hand in the time of one; r--- open roll; z--- buzz roll; x sticks on the rim; X rim shot; k sticks against each other
  tenors   1-5 which drum, 1 the lowest. A second row called tenors.2 is the other hand
  basses   1-5 which drum, 1 the lowest and biggest; u everybody; c everybody on the rim
  cymbals  c crash and let ring; s crash and stop it on the chest; t only touch
  whistle  s short, l long
  feet     1-9
The row under it (snares!) says how hard, as for everybody else."""
from functools import lru_cache, partial

import numpy as np
import soundfile as sf
import soxr

from .. import BANKS, SR, ledger
from ..sound import band, bell, comp, db, fx, put, silence
from . import instrument

HOME = BANKS / "marching"
NOTE = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}


@lru_cache(None)
def files(folder, has=""):
    """[(file, how loud its first 60 ms are in dB)], soft to loud. The loudness tells how hard it was struck better than the name does."""
    out = []
    for p in sorted((HOME / folder).glob("*")):
        if p.suffix in (".wav", ".flac") and has in p.name:
            x = raw(p)
            out.append((p, 20 * np.log10(np.sqrt(np.mean(x[: round(.06 * SR)] ** 2)) + 1e-9)))
    assert out, f"nothing in {HOME / folder} with {has!r}: run banks/tools/marching.py"
    return sorted(out, key=lambda r: r[1])


@lru_cache(None)
def raw(p):
    """One recording, mono, 48 kHz, starting 2 ms before it is struck."""
    x, sr = sf.read(p, dtype="float32", always_2d=True)
    x = soxr.resample(x.mean(1), sr, SR)
    e = np.abs(x)
    i = int(np.argmax(e > e.max() * .08))
    x = x[max(0, i - 96):]
    x[:96] *= np.linspace(0, 1, 96, dtype="f")
    return x


@lru_cache(4000)
def tuned(p, tenths, cut):
    """The same, some tenths of a semitone higher, and stopped after `cut` seconds."""
    r = 2 ** (tenths / 120)
    x = raw(p)[: round((cut + .1) * r * SR)]
    x = soxr.resample(x, SR * r, SR) if tenths else x
    x = x[: round(cut * SR)].copy()
    m = round(min(.06, cut / 3) * SR)
    x[-m:] *= np.linspace(1, 0, m, dtype="f") ** 2
    return x


class Drum:
    """One drum on one person."""

    def __init__(self, folder, semis, cut, seed, has="", loud=10):
        self.rows, self.semis, self.cut, self.loud = files(folder, has), semis, cut, loud
        self.rng, self.last = np.random.default_rng(seed), None

    def hit(self, v):
        lo, hi = self.rows[0][1], self.rows[-1][1]
        want = lo + (hi - lo) * np.clip(v, 0, 1) ** .7
        pool = sorted(self.rows, key=lambda r: abs(r[1] - want) + self.rng.uniform(0, 3))[:3]
        pool = [r for r in pool if r[0] != self.last] or pool
        p, at = pool[int(self.rng.integers(len(pool)))]
        self.last = p
        y = tuned(p, round(10 * self.semis + self.rng.normal(0, .8)), self.cut)
        return y * db(self.loud * np.log2(max(v, .02)) - at - 22 + self.rng.normal(0, .6))


# what hands do: a character on the page becomes strokes, (beats after it, how hard, what is struck)

def rudiment(ch, v, beats, U, way="head"):
    """beats: how long the character is held. U: seconds in a beat."""
    if ch == "f":  # the grace note comes from the other hand, low, just before
        return [(-.026 / U, .16 + .1 * v, way), (0, v, way)]
    if ch == "d":
        return [(0, v, way), (.115 * min(1, beats / .25), v * .62, way)]  # the second is a bounce: sooner than half way, and softer
    if ch in "rz":
        step = .125 if .125 * U > .07 else .25  # a hand every eighth of a beat, about as fast as people do
        step = step if step * U < .13 else step / 2
        n = max(1, round(beats / step))
        out = []
        for i in range(n):
            grow = v * (.4 + .6 * (i / max(1, n - 1)) ** 1.4) if n > 3 else v
            grow *= 1 if i * step % 1 < .01 else .8 if i % 2 == 0 else .62  # the beat is leaned on and the left hand is the weaker: a roll with every stroke alike is a motor
            if ch == "r":  # two clear strokes a hand, the second a bounce that is played
                out += [(i * step, grow, way), ((i + .46) * step, grow * .66, way)]
            else:
                out += [(i * step + k * .021 / U, grow * .8 * .72 ** k, way) for k in range(5)]
        return out
    if ch in "xXk":
        return [(0, v, dict(x="rim", X="shot", k="click")[ch])]
    return [(0, v, way)]


def strokes(s, page, name):
    """[(seconds, how hard, what)] from a row."""
    out = []
    for e in page.events(name):
        v = e.hard if e.hard is not None else int(e.what) / 9 if e.what.isdigit() else dict(X=.95, f=.85, r=.45, z=.4, d=.27, x=.5, k=.5)[e.what]
        t = s.at(e.bar, e.beat)
        out += [(t + b * s.U, h, w) for b, h, w in rudiment(e.what, v, e.beats, s.U)]
    return sorted(out)


def places(n, wide):
    return np.linspace(-wide, wide, n) if n > 1 else [0.]


def snares(s, page, name="snares", people=8, tight=.005, wide=.75, seed=3, rows=None):
    """Drums with heads as tight as a table: tuned up, very short, every stroke separate. tight: seconds of spread between them."""
    rows, out, rng = rows if rows is not None else strokes(s, page, name), silence(s.N), np.random.default_rng(seed)
    for j, pan in enumerate(places(people, wide)):
        q = seed + 50 * j
        up = rng.normal(0, .25)
        kit = dict(head=Drum("snare_13", 5.2 + up, .2, q, "sn_"), body=Drum("snare_marching", 6 + up, .16, q + 1, "snare3_"), rim=Drum("tom1", 4 + up, .1, q + 2, "rimS_v2"), shot=Drum("snare_14", 5.5 + up, .26, q + 3, "sr_"), click=Drum("snare_marching", 2 + up, .12, q + 4, "click"))
        late, left = rng.normal(0, tight * .5), rng.uniform(.62, .92)
        for k, (t, v, what) in enumerate(rows):
            t = t + late + rng.normal(0, tight)
            v = v * rng.uniform(.75, 1.15) * (left if k % 2 else 1)
            if what == "head":
                put(out, kit["head"].hit(v), t, 0, pan)
                put(out, kit["body"].hit(v), t, -4, pan)
            else:
                put(out, kit[what].hit(v), t, 1 if what == "shot" else -3, pan)
                if what == "shot":
                    put(out, kit["head"].hit(v), t, -3, pan)
    n = len(out) // 48  # the wires under the heads go on rattling for a moment after every stroke. A real line measures 23 strokes a second above 2 kHz and never falls 25 dB below them
    e, v, k = np.sqrt((out[: n * 48] ** 2).reshape(n, -1).mean(1)), 0., np.exp(-1 / 110)
    for i, q in enumerate(e.tolist()):
        v = max(q, v * k)
        e[i] = v
    wires = band(rng.standard_normal((len(out), 2)).astype("f"), 2200, 9500)
    out += wires / wires.std() * (np.interp(np.arange(len(out)) / 48, np.arange(n) + .5, e) * .11).astype("f")[:, None]
    out = fx(band(out, 170, 15500), bell(330, 2.5, .9), bell(820, -3, .8), bell(3600, 2.5, .7), comp(-20, 2.5, 3, 60))
    return out / np.sqrt(people)


TENORS = (7, 10.5, 14, 17.5, 22)  # semitones over the drums that were recorded: 14, 13, 12 and 10 inches, and the small one


def tenors(s, page, name="tenors", people=3, tight=.004, wide=.5, seed=7):
    """Five drums on one person, and three such people who go round them alike."""
    out, rng = silence(s.N), np.random.default_rng(seed)
    got = [e for k in (name, name + ".2") for e in page.events(k)]
    for j, pan in enumerate(places(people, wide)):
        set_ = [Drum("tom1" if i % 2 else "tenor_high", u - (1 if i % 2 else 0) + rng.normal(0, .15), .34 - .035 * i, seed + 31 * j + i, "HitS" if i % 2 else "") for i, u in enumerate(TENORS)]
        late = rng.normal(0, tight * .5)
        for e in got:
            v = e.hard if e.hard is not None else .5
            put(out, set_[int(e.what) - 1].hit(v * rng.uniform(.9, 1.08)), s.at(e.bar, e.beat) + late + rng.normal(0, tight), 0, np.clip(pan + .08 * (int(e.what) - 3), -1, 1))
    return fx(band(out, 110, 13000), bell(420, -3, .8), bell(4200, 3, .7), comp(-20, 2.5, 5, 80)) / np.sqrt(people)


BASSES = (34, 39, 43, 46, 51)  # tuned to one chord, low to high, which is why a run down the line is a tune


def basses(s, page, name="basses", tune=BASSES, wide=.7, seed=9, tight=.004):
    """Five people, a drum each, a stroke each. They stand low to high from right to left."""
    out, rng = silence(s.N), np.random.default_rng(seed)
    line = [Drum("bass1", m - 40.6, .75 - .08 * i, seed + i) for i, m in enumerate(tune)]
    rims = [Drum("tom2", 1.5 * i, .12, seed + 20 + i, "rimS_v4") for i in range(5)]
    pans = -places(5, wide)
    for e in page.events(name):
        v = e.hard if e.hard is not None else .7
        who = range(5) if e.what in "uc" else [int(e.what) - 1]
        for i in who:
            t = s.at(e.bar, e.beat) + rng.normal(0, tight)
            put(out, (rims if e.what == "c" else line)[i].hit(v * (.8 if e.what == "u" and i else 1)), t, -2 * (e.what == "u"), pans[i] * (.5 if i == 0 else 1))
    return fx(band(out, 34, 9000), bell(62, 2.5, .9), bell(330, -4, .8), bell(2300, 4, .8), comp(-18, 2.5, 10, 110))


def cymbals(s, page, name="cymbals", people=3, seed=11, wide=.8):
    out, rng = silence(s.N), np.random.default_rng(seed)
    for j, pan in enumerate(places(people, wide)):
        kit = dict(c=Drum("clash", rng.normal(0, .5), 3.2, seed + j, "crash2"), s=Drum("clash", rng.normal(0, .5), .55, seed + 9 + j, "short"), t=Drum("clash", rng.normal(1, .5), 1.4, seed + 19 + j, "pp"))
        for e in page.events(name):
            v = e.hard if e.hard is not None else .7
            put(out, kit[e.what].hit(v), s.at(e.bar, e.beat) + rng.normal(0, .006), 0, pan)
    return fx(band(out, 240, 16000), bell(480, -4, .8)) / np.sqrt(people)


def whistle(s, page, name="whistle", pan=.1):
    """A drum major's. The recording is a real one with a pea in it."""
    out = silence(s.N)
    for e in page.events(name):
        y = raw(HOME / "whistle" / ("Main_BallWhistle_Short-001.wav" if e.what == "s" else "Main_BallWhistle_Long-001.wav"))
        put(out, y / (np.abs(y).max() + 1e-9) * .3 * (e.hard or .7), s.at(e.bar, e.beat) - .012, 0, pan)
    return out


# brass

SEATS = dict(trumpet=("trumpet", "trumpet_long", 12), trombone=("trombone", "trombone_long", 12), old=("oldtrombone", None, 0), horn=("horn", "horn_long", 12), tuba=("tuba", "tuba_long", 12))  # their files are named an octave low, all but the old trombone's


@lru_cache(None)
def blown(folder, up):
    """{midi: [(file, how loud)]}"""
    out = {}
    for p, at in files(folder):
        name = next((q for q in p.stem.split("_") if q[0] in "ABCDEFG" and q[-1].isdigit() and q[:-1] in NOTE), None)
        if name:
            out.setdefault(12 * (int(name[-1]) + 1) + NOTE[name[:-1]] + up, []).append((p, at))
    return out


class Horn:
    """One person with one instrument."""

    def __init__(self, kind, seed):
        short, long, up = SEATS[kind]
        self.short, self.held = blown(short, up), blown(long, up) if long else None
        self.rng = np.random.default_rng(seed)
        self.cents, self.late, self.last = self.rng.normal(0, 13), self.rng.normal(.01, .017), None
        self.lip, self.puff = self.rng.uniform(0, 45), self.rng.uniform(-.5, .6)  # cents under the note he starts, and whether he leans on the front of a note or on the middle of it

    def pick(self, have, midi, v, cut):
        """(a recording near that note and about that hard, brought to the note, how loud it was)"""
        near = min(have, key=lambda m: abs(m - midi) + self.rng.uniform(0, 1.6))
        rows = have[near]
        lo, hi = rows[0][1], rows[-1][1]
        want = lo + (hi - lo) * np.clip(1.15 * v - .1, 0, 1)
        pool = sorted(rows, key=lambda r: abs(r[1] - want) + self.rng.uniform(0, 4))[:2]
        p, at = next((r for r in pool if r[0] != self.last), pool[0])
        self.last = p
        return tuned(p, round(10 * (midi - near) + .1 * self.cents + self.rng.normal(0, .35)), cut), at

    def note(self, midi, long, v):
        """Short notes are recordings of short notes; a longer one starts with that and is carried by a held one under it."""
        x, at = self.pick(self.short, midi, v, long + .07)
        if long >= .42 and self.held:  # a held recording begins with a swell, and twelve swells are an organ: take its middle, everybody a different stretch, and put a tongue on the front
            skip, meet = self.rng.uniform(.3, 1.1), round(self.rng.uniform(.05, .11) * SR)
            y, on = self.pick(self.held, midi, v, long + .07 + skip)
            y = y[round(skip * SR):]
            m = meet + round(.05 * SR)
            if len(x) >= m and len(y) > m:
                level = lambda q: np.sqrt((q[meet: m] ** 2).mean()) + 1e-6
                y = y * level(x) / level(y) * .85
                w = np.clip((np.arange(len(y)) - meet) / (m - meet), 0, 1).astype("f")
                y = y * np.sin(np.pi / 2 * w)
                k = min(len(x), m)
                y[:k] += x[:k] * np.cos(np.pi / 2 * w[:k])
                x = y
        x = x.copy()
        n = len(x)
        u = np.arange(n, dtype="f") / SR
        bend = -self.lip * self.rng.uniform(.2, 1.3) * np.exp(-u / .045) + 5 * np.sin(2 * np.pi * self.rng.uniform(.6, 1.6) * u + self.rng.uniform(0, 6.3))
        x = np.interp(np.cumsum(2 ** (bend / 1200)) - 1, np.arange(n), x).astype("f")  # nobody arrives exactly on it, and nobody stays exactly on it
        lean = self.puff + self.rng.normal(0, .25)
        x *= np.exp(.45 * lean * np.sin(np.pi * np.clip(u / max(long, .12), 0, 1))).astype("f")
        off = np.clip((long * self.rng.uniform(.78, 1.05) + .05 - u) / .05, 0, 1)  # the tongue ends it
        fall = 1 - .22 * np.clip(u / max(long, .2), 0, 1) if long > .42 else 1
        x *= (np.sin(np.pi / 2 * off) ** 2 * fall).astype("f")
        return x * db(8 * np.log2(max(v, .05)) - at - 24)


def brass(s, notes, kinds, seed=17, wide=.8, tight=.011, who="brass", up=None):
    """A section saying one thing together. notes: [(bar, beat, midi, beats, how hard)]. kinds: {"trumpet": 5, "trombone": 3}. up: {"trombone": -12}, octaves by instrument.
    Several people a few cents and a few milliseconds apart is the whole sound: one of them twice is a keyboard."""
    out, rng = silence(s.N), np.random.default_rng(seed)
    people = [(k, i) for k, n in kinds.items() for i in range(n)]
    pans = rng.permutation(places(len(people), wide))
    for (kind, i), pan in zip(people, pans):
        one = Horn(kind, seed + 101 * i + len(kind))
        for bar, beat, midi, beats, v in notes:
            long = s.long(bar, beat, beats)
            m = midi + (up or {}).get(kind, 0)
            put(out, one.note(m, long * .93, v * one.rng.uniform(.88, 1.06)), s.at(bar, beat) + one.late + one.rng.normal(0, tight) * (.7 if beat % 1 == 0 else 1), 0, pan)
    for bar, beat, midi, beats, v in notes:
        for add in {(up or {}).get(k, 0) for k in kinds}:
            ledger.note(who, s.at(bar, beat), midi + add, s.long(bar, beat, beats))
    return out / np.sqrt(len(people))


def blow(kind, notes, seconds, seed=17, people=1, wide=.5):
    """Recorded brass, tongued. people: how many of them; two or more are a section, each a little early or late and a few cents off."""
    out = silence(round(seconds * SR))
    for i, pan in enumerate(places(people, wide)):
        one = Horn(kind, seed + 101 * i)
        if people == 1:
            one.cents = 0  # there is nobody to be out of tune with
        for at, key, long, hard in sorted(notes):
            put(out, one.note(key, long, hard * one.rng.uniform(.9, 1.05)), at + one.late * (people > 1), 0, pan)
    return out / np.sqrt(people)


for kind, called, low, high in (("trumpet", "march_trumpet", 53, 86), ("trombone", "trombone", 34, 67), ("horn", "french_horn", 33, 79), ("tuba", "tuba", 27, 64)):
    instrument(called, low, high)(partial(blow, kind))


# people, not instruments

STEPS = (("platoon", 1.0), ("army", 1.0), ("group", 1.0))


@lru_cache(None)
def soles():
    """Single boots on a road, cut out of recordings of men marching."""
    from ..world.foley import events
    out = []
    for name, _ in STEPS:
        out += list(events(name, .3, .012, .19, top=14, floor=.35))
    return out


def feet(s, page, name="feet", people=22, tight=.016, wide=.85, seed=23):
    """Everybody's left and then everybody's right. The ones at the back come down a little late."""
    out, rng, have = silence(s.N), np.random.default_rng(seed), soles()
    for j, pan in enumerate(places(people, wide)):
        late, up = rng.normal(.004, .011), rng.normal(0, 1.4)
        mine = [have[k] for k in rng.choice(len(have), 5)]
        mine = [soxr.resample(m.astype("f"), SR * 2 ** (up / 12), SR) for m in mine]
        for e in page.events(name):
            v = e.hard if e.hard is not None else int(e.what) / 9
            y = mine[int(rng.integers(5))]
            put(out, y * v ** 1.3 * 1.5 * rng.random() ** 1.6, s.at(e.bar, e.beat) + late + rng.normal(0, tight), 0, pan)
    return fx(band(out, 60, 11000), bell(110, 3, .8), comp(-20, 2, 5, 90)) / np.sqrt(people)


def breathing(n, spans, people=60, hold=None, seed=29, wide=.95, every=(2.6, 4.6)):
    """n samples of a crowd breathing. spans: [(from, to)] seconds in which they breathe, each at their own pace; hold: a second at which every one of them breathes in and stops, and a later one at which they all let go: (in, out).
    The breaths are recordings of about twenty people (found/ of A Town Knocks Back), each person bent to their own size."""
    from ..world.foley import mono
    INS = [("br1", 2.2, 2.62), ("br1", 6.45, 6.95), ("br2", .98, 1.9), ("br10", .15, .8), ("br3", .1, .5), ("br2", 6.4, 6.9)]
    OUTS = [("ex1", .35, 1.4), ("ex3", .28, 1.0), ("ex7", .2, .85), ("ex9", 1.1, 1.9), ("ex4", .98, 1.6), ("ex10", .2, .9), ("ex8", .4, 1.1), ("sleepbr", 8.1, 8.9), ("sleepbr", 9.7, 10.4), ("br1", .6, 1.3)]

    @lru_cache(None)
    def bit(q, semis):
        x = mono(q[0])[round(q[1] * SR): round(q[2] * SR)]
        x = band(np.repeat(x[:, None], 2, 1), 140, 14000).mean(1)
        x = soxr.resample(x.astype("f"), SR * 2 ** (semis / 12), SR)
        m = min(len(x) // 3, round(.12 * SR))
        x = x / (np.sqrt((x ** 2).mean()) + 1e-9) * .05
        x[:m] *= np.linspace(0, 1, m, dtype="f") ** 1.5
        x[-m:] *= np.linspace(1, 0, m, dtype="f") ** 1.5
        return x
    out, rng = silence(n), np.random.default_rng(seed)
    for j in range(people):
        pan, size, far = rng.uniform(-wide, wide), round(rng.normal(-1, 2)), rng.uniform(-10, 0)
        i, o, pace = INS[rng.integers(len(INS))], OUTS[rng.integers(len(OUTS))], rng.uniform(*every)
        for a, z in spans:
            t = a + rng.uniform(0, 1) * min(pace, 1.8)
            while t < z - .7:
                put(out, bit(i, size), t, far - 3, pan)
                put(out, bit(o, size), t + pace * .4 + rng.normal(0, .08), far, pan)
                t += pace * rng.uniform(.9, 1.12)
        if hold:
            put(out, bit(i, size), hold[0] + rng.normal(0, .09), far, pan)
            put(out, bit(o, size), hold[1] + abs(rng.normal(0, .22)), far + 1.5, pan)
    return out / np.sqrt(people) * 3
