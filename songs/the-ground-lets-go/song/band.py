"""One figure, and everybody has it:

    the throw       the piano: a low note, a short D from the ground, and what it is thrown up to
    what stays      the last of those notes, which doesn't die: the piano's own sound, held open for as long as it likes, and a warm machine under it
    the answer      a second piano, with felt over its strings, while the first one's note hangs
    something round an electric piano, struck softly in the gaps of the figure, only after the ground has gone, and once more at the end
    the run         the short note itself, over and over: the felt piano and a machine with its filter half shut
    the ground      a sine, a bass guitar, a low machine, the piano's left hand: the rhythm of the landings
    the tune        what hangs comes down by steps: cellos and violas, then violins (song)
    the beat        one drummer, a big drum, a cymbal rolled with soft sticks

What they play is on the page, song.txt; how loud each is, is in mix.py. HAND is how hard the bows lean, LIGHT how far the machines' filters are open: both only ever go up on the way to an arrival.
Nobody bows anything until the ground has begun to move: strings in the first seconds said "orchestra" before the figure had said anything.

What a throw is made of is not chance: the hand hurries into the leap, the second landing is lighter and shorter than the first because it is a failure, and the last one is where the weight goes (see throws)."""
from functools import lru_cache
from itertools import combinations

import numpy as np

from scipy.signal import lfilter

from paperband import ensemble as p
from paperband import instruments, ledger
from paperband.instruments.synth import Patch, echo
from paperband.sound import bell, fx, highpass, lowpass, room
from .score import SCORE as s, SHEET as page, UP

T = s.N / 48000
D = 62  # what everything is thrown from

# (section, bar, how hard)
HAND = [("alone", 0, .3), ("up", 0, .42), ("run", 0, .55), ("run", 3.9, 1.0), ("hop", 0, .85), ("hop", 5.5, .7), ("back", 0, .5), ("again", 0, .6), ("again", 3.7, 1.1), ("breath", 0, .4), ("air", 0, .4), ("air", 3.9, .6), ("air", 7.9, 1.1), ("sky", 0, .9), ("sky", 3.9, 1.1), ("loose", 0, .5), ("loose", 1.9, 1.1), ("top", 0, 1.12), ("top", 3.4, 1.25), ("top", 3.9, 1.0), ("down", 0, .7), ("down", 1, .45), ("down", 4.9, .3)]
CURVE = [(s.at(s.S(k), b * 4), v) for k, b, v in HAND]
LIGHT = [("alone", 0, .2), ("up", 0, .28), ("run", 0, .4), ("run", 3.8, .64), ("hop", 0, .5), ("hop", 7, .5), ("back", 0, .32), ("again", 0, .42), ("again", 3.7, .7), ("breath", 0, .3), ("air", 0, .5), ("air", 7.9, .68), ("sky", 0, .56), ("sky", 3.9, .66), ("loose", 0, .7), ("loose", 1.9, .86), ("top", 0, .68), ("top", 3.9, .86), ("down", 0, .5), ("down", 1, .3), ("down", 4.9, .2)]
KNOB = [(s.at(s.S(k), b * 4), v) for k, b, v in LIGHT]
LOUD = dict(alone=(.42, .46), up=(.5, .62), run=(.6, .78), hop=(.8, .68), back=(.5, .54), again=(.58, .82), breath=(.46, .5), air=(.7, .9), sky=(.94, .96), loose=(.72, .88), top=(1.0, .96), down=(.6, .4))  # how hard the piano is played, from the first bar of a section to its last


def where(t):
    """(section, bar in it) at a second."""
    return s.section(s.where(t + .04)[0])


def hand(t):
    return float(np.interp(t, *zip(*CURVE)))


def loud_at(t):
    """What lands early belongs to what comes after it."""
    k, b = where(t)
    a, z = LOUD[k]
    return a + (z - a) * b / max(1, s.form[k][1] - 1)


def key(e, one):
    """The midi note of one event: a step of the key, which is B flat from the breath on, or r, the note the bass stands on, an octave up."""
    if e.what == "r":
        return s.chord(e.bar)[0] + 12
    return page.pitch(e, one + 3 * (s.section(e.bar)[0] in UP))


def notes(name, one, hard=.5, slack=.004, seed=1, long=1.0):
    """[(seconds, midi, seconds long, how hard)]. Nobody is exactly on time or exactly as hard as the last time."""
    rng = np.random.default_rng(seed)
    return sorted((max(0, s.at(e.bar, e.beat) + rng.normal(0, slack)), key(e, one), s.long(e.bar, e.beat, e.beats) * long, (e.hard or hard) * rng.uniform(.93, 1.07)) for e in page.events(name))


@lru_cache(None)
def throws(name="leap", seed=5):
    """The figure, played: [(seconds, midi, seconds long, how hard 0-1, what it is)]. What it is: "short" (the D), "first", "again" (the same height as the one before: it should rise and doesn't), "far" (it hangs, or it is the furthest), "sung" (it comes by step from what hung), "home" (on the first beat, with the ground: only at the top)."""
    rng, ev, out = np.random.default_rng(seed), [(e.bar, e.beat, key(e, 67), e.beats) for e in page.events(name)], []
    last = None
    for i, (b, q, m, long) in enumerate(ev):
        t, d = s.at(b, q), s.long(b, q, long)
        if long < .3:
            n = next((j for j in range(i, len(ev)) if ev[j][3] >= .3), len(ev))  # how many short ones there are still to come before it leaves
            left = n - i - 1
            hurry = rng.uniform(.004, .026) if left == 0 else rng.uniform(0, .01)
            out.append((t + hurry, m, d * .9, rng.uniform(.32, .54) - .05 * left, "short"))
            continue
        steps = i and ev[i - 1][3] >= .3 and s.at(b, q) - s.at(*ev[i - 1][:2]) - s.long(*ev[i - 1][:2], ev[i - 1][3]) < .05  # nobody threw it: it comes by step from the one before, and is sung
        kind = "home" if where(t)[0] == "top" and q < .1 else "sung" if steps else "far" if long > 1.4 or last is not None and m > last + 4 else "again" if m == last else "first"
        late = dict(home=rng.uniform(-.004, .004), sung=rng.uniform(-.002, .012), first=rng.uniform(.002, .012), again=rng.uniform(-.004, .006), far=rng.uniform(-.012, -.002) if long < 1.4 else rng.uniform(.004, .02))[kind]
        hard = dict(home=.97 if where(t)[1] == 0 else .8, sung=rng.uniform(.6, .72), first=rng.uniform(.66, .76), again=rng.uniform(.46, .58), far=rng.uniform(.86, .96))[kind]
        out.append((max(0, t + late), m, d * dict(home=1.0, sung=1.0, first=.96, again=.72, far=1.0)[kind], hard, kind))
        last = m if kind != "far" else None
    return out


def pedals(every=1):
    """The foot comes up when the chord changes, and at every stop."""
    out = [s.at(b) for b in range(s.total) if b == 0 or s.bars[b] != s.bars[b - 1] or not b % every]
    return [(a + .05, z - .05) for a, z in zip(out, out[1:] + [T + 9])]


# the throw

UNEVEN = {57: -2, 58: -3, 59: -2, 66: 2, 67: 2, 78: -2, 79: -2, 84: -2, 85: -1, 86: -3, 87: -3, 90: 2, 91: 2}  # dB by which these notes of the recorded piano stand out from the ones beside them


def rounder(y, how):
    """The hammer a little softer and the string a little longer: what comes at once is held back, what goes on is not. how 0-1. The recorded piano has the same hard front on every loud note, and there it sounded pasted on."""
    e = np.sqrt((y ** 2).mean(1) + 1e-9)
    quick, slow = (lfilter([1 - a], [1, -a], e) for a in (np.exp(-1 / (48000 * .004)), np.exp(-1 / (48000 * .09))))
    g = np.clip(((slow + 1e-4) / (quick + 1e-4)) ** how, .5, 1.35)
    a = np.exp(-1 / (48000 * .003))
    return y * lfilter([1 - a], [1, -a], g)[:, None].astype("f")


def firm(got):
    """Struck as hard as it is meant to be heard: some notes of this piano stand out, and the higher ones ring like glass when they are hit, so they are touched, and the octave under them does the work."""
    return [(t, m, d, float(np.clip(v * 10 ** (-UNEVEN.get(m, 0) / 28) * np.interp(m, (72, 86), (1, .74)), .03, 1))) for t, m, d, v in got]


def grand():
    """The piano's right hand: the throw, and as soon as there is a band the octave under it, which is where the weight is."""
    got, rng = [], np.random.default_rng(9)
    for t, m, d, v, kind in throws():
        k, b = where(t)
        v = v * loud_at(t)
        got.append((t, m, d, v))
        if kind == "short":
            if k in ("sky", "top"):
                got.append((t + rng.uniform(0, .006), m - 12, d, v * .7))
            continue
        if k in ("run", "hop", "air", "sky", "loose", "top") or k == "again" and b:
            got.append((t - rng.uniform(.004, .014), m - 12, d, v * (.95 if k in ("sky", "loose", "top") else .72)))
        if k in ("sky", "loose", "top") and kind in ("far", "home"):  # and the note of the chord inside it
            inside = min((c for c in range(m - 11, m - 2) if c % 12 in {q % 12 for q in s.chord(s.where(t + .3)[0])[1][:3]}), key=lambda c: abs(c - (m - 5)), default=None)
            if inside:
                got.append((t + .006, inside, d, v * .6))
    got += [(t, m, d, v * loud_at(t) * .8) for t, m, d, v, kind in throws("leap2", 23) if where(t)[0] == "top"]  # and under the tune, the figure, as it was in the first bar
    got += [(s.at(s.S("down", 4)) + .03 + .03 * i, m, 4, .22) for i, m in enumerate((55, 59))]
    return lowpass(rounder(instruments.play("grand", firm(got), T, 11, pedal=held_down(), bright=-3), .4), 9000, 1)


def held_down():
    stop = s.at(s.S("again", 3), 3.9)
    return [(a, min(z, stop) if a < stop else z) for a, z in pedals()]


def fits(b, m):
    """In the chord of this bar, and not a semitone from anything that is sung in it."""
    return m % 12 in {q % 12 for q in s.chord(b)[1]} and not any((m - k) % 12 in (1, 11) for k in said().get(b, ()))


def left():
    """The left hand: the first beat is where the weight is, and no two of the others weigh the same. From the hop on it stays above the bass, which owns the bottom."""
    got, rng, turn = [], np.random.default_rng(6), 0
    for t, m, d, v in notes("lh", 43, 1.0, .006, 6):
        k, b = where(t)
        b_, q = s.where(t + .03)
        turn += 1
        v = loud_at(t) * (.7 if q < .2 else (.5, .4, .46, .36)[turn % 4]) * rng.uniform(.88, 1.1)
        t = max(0, t + rng.uniform(-.008, .014))
        own = (k in ("alone", "up", "back", "breath", "down", "run", "again") or k in ("hop", "sky") and not b % 2 or k == "air" and b < 4) and q < .2  # where the low note is all there is, it is the whole piano
        got.append((t, m, d * .95, v * (.8 if own else 1)))
        if own and m - 12 >= 24:
            got.append((max(0, t - rng.uniform(.004, .014)), m - 12, d * .95, v * .9))
        elif k == "top" or q < .2 and k in ("hop", "air", "sky", "loose"):
            got += [(t + .008, m + up, d * .95, v * .55) for up in (7, 12) if fits(b_, m + up)][:1]
        if k == "top":  # both hands on every landing
            got += [(t + .004 * i, c, d * .95, v * .6) for i, c in enumerate(sorted(55 + (n - 55) % 12 for n in s.chord(b_)[1][:4] if fits(b_, n))[:3])]
    dull = lowpass(instruments.play("grand", [(t, m, d, float(np.clip(v, .03, .9))) for t, m, d, v in got], T, 13, pedal=held_down(), bright=-4), 2600, 1)
    return dull


def said_again():
    """What comes back of the piano, a dotted eighth later and darker: the room the leap is in. Only what is meant comes back, not the short notes."""
    y = instruments.play("grand", firm([(t, m, d, loud_at(t) * v * .8) for t, m, d, v, kind in throws() if kind != "short"]), T, 12, pedal=[], bright=-3)
    return highpass(echo(y, s.long(0, 0, .75), again=.5, level=0, dark=2200), 300)


# what stays

@lru_cache(None)
def hanging():
    """[(seconds, midi, seconds long)] of every leap that hangs while the piano has nothing but the figure."""
    return [(t, m, d) for t, m, d, v, kind in throws() if kind == "far" and d > .9 and where(t)[0] not in ("breath", "loose")]


@lru_cache(None)
def open_note(m, long):
    """One note of the piano that doesn't die: its own sound a third of a second after the hammer, held still and let through again in a thousand random orders (each window keeps what is in it and loses when). (samples, 2)."""
    with ledger.quietly():
        y = instruments.play("grand", [(0, m, 4, .5)], 4.4, 5, pedal=[(0, 4.3)], bright=-3)
    n, rng = 2 ** 14, np.random.default_rng(m)
    win = np.hanning(n).astype("f")[:, None]
    size = round(long * 48000) + n
    out = np.zeros((size + n, 2), "f")
    for i, a in enumerate(range(0, size, n // 4)):
        at = round((.3 + 1.7 * a / size + rng.uniform(-.02, .02)) * 48000)
        spec = np.abs(np.fft.rfft(y[at: at + n] * win, axis=0))
        piece = np.fft.irfft(spec * np.exp(2j * np.pi * rng.random(spec.shape)), axis=0).astype("f") * win
        out[a: a + n] += piece / (np.sqrt((piece ** 2).mean()) + 1e-6) * .05  # it is as loud at the end as at the start
    return out[n // 2: n // 2 + round(long * 48000)]


def stay():
    """What the piano threw up, still there: it comes out of the note as that dies, swells, and is still in the air when the next low note falls."""
    y = np.zeros((s.N, 2), "f")
    held = [(t, m, d, .5 + .5 * hand(t)) for t, m, d in hanging()] + [(t, m, d, .8) for t, m, d, v in notes("high", 55, .3, 0, 31)]
    for t, m, d, v in held:
        ledger.note("stay", t, m, d)
        long = d + 1.1
        z = open_note(m, round(long, 2)) + .5 * open_note(m - 12, round(long, 2))
        x = np.arange(len(z)) / 48000
        shape = np.interp(x, (0, .12, d * .62, d * .95, long - .05), (0, .1, 1, .62, 0)) ** 1.2
        a = round(t * 48000)
        z = (z * shape[:, None].astype("f") * v)[: max(0, s.N - a)]
        y[a: a + len(z)] += z
    return highpass(lowpass(y, 5200, 1), 180)


def body():
    """What a piano lacks: the note goes on in a warm machine, an octave down. Nobody should notice it; without it the leaps are a row of hits."""
    all_ = {(round(t, 1), m): (t, m, d) for t, m, d in hanging() + sung()}
    got = [(t + .02, m - 12 * (m > 76), d, .55) for t, m, d in sorted(all_.values())]
    y = instruments.play("synth", got, T, 28, patch="warm", knob=[(t, k * .8 + .12) for t, k in KNOB], res=.06, amp=(.12, 1.6, .85, .5), filt=(.25, 1.4, .7, .6))
    return highpass(y, 150)


# the tune

@lru_cache(None)
def sung():
    """[(seconds, midi, seconds long)] of the row song: what of the figure is sung, and what comes after it."""
    return [(t, m, d) for t, m, d, v in notes("song", 67, 1.0, .006, 13)]


def tune():
    """Bowed, and lower than it is written: cellos and violas have it, the violins only join where it is high, and then it is theirs an octave under the piano. High violins on every note were a sheen over everything."""
    y, k = 0, lambda n: where(n[0] + .05)[0]
    def line(low, high, ok, hard=.7):
        out = []
        for n in sung():
            if ok(k(n)):
                m = n[1]
                while m > high:
                    m -= 12
                while m < low:
                    m += 12
                out.append((n[0], m, n[2], hard))
        return out
    y = instruments.play("cellos", line(46, 67, lambda k: True), T, 39, breath=CURVE, people=4, lap=.16, grow=.12, apart=.04)
    y = y + .9 * instruments.play("violas", line(55, 79, lambda k: k != "hop"), T, 36, breath=CURVE, people=4, lap=.16, grow=.12, apart=.05)
    return y + .6 * instruments.play("violins", line(67, 82, lambda k: k in ("air", "loose", "top")), T, 35, breath=CURVE, people=6, lap=.16, grow=.14, apart=.05)


def rewind():
    """The piano backwards into what is about to be landed on: for a second or two it is as if time ran the other way."""
    into = [(("hop", 0, 0), (71, 59, 55, 64), 2.4), (("air", 0, 0), (62, 58, 65, 74), 1.5), (("sky", 0, 0), (74, 62, 58, 65), 2.2), (("top", 0, 0), (74, 62, 58, 70), 1.7)]
    with ledger.quietly():  # these seconds are not the song's
        y = instruments.play("grand", [(1 + 5 * i, m, 2.6, .7) for i, (_, chord, _) in enumerate(into) for m in chord], 5 * len(into) + 2, 5, pedal=[(.9 + 5 * i, 3.9 + 5 * i) for i in range(len(into))], bright=-3)
    y, out = y + .8 * room(y, 2.4, 1.1, 4500), np.zeros((s.N, 2), "f")
    for i, ((k, b, q), _, long) in enumerate(into):
        n, end = round(long * 48000), round(s.at(s.S(k, b), q) * 48000)
        shape = np.linspace(0, 1, n, dtype="f") ** .7 * np.minimum(1, np.arange(n)[::-1] / 1400)  # it lets go a moment before the landing: cut on it, it clicked
        out[end - n: end] += y[(1 + 5 * i) * 48000 + 2400:][:n][::-1] * shape[:, None].astype("f")
    return out


# the answer, and the run

def something_round():
    """An electric piano, tines struck softly: it has not been heard before the ground goes, and it is there once more at the end."""
    got = [(t, m, d * 1.3, v * (1.15 if i % 3 == 0 else .85)) for i, (t, m, d, v) in enumerate(notes("round", 55, .42, .005, 51))]
    y = instruments.play("rhodes", got, T, 51)
    return highpass(y + .4 * echo(y, s.long(0, 0, .75), again=.35, level=-6, dark=2400), 140)


def answers():
    """A second piano, felt over its strings. In "back" it has the figure itself, a bar behind."""
    got = [(t, m, d * 1.1, v * loud_at(t) * (.8 if kind == "short" else .95)) for t, m, d, v, kind in throws("leap2", 23) if where(t)[0] != "top"]
    y = instruments.play("piano_felt", got, T, 3, pedal=pedals())
    return lowpass(fx(y, bell(300, -2, .7)), 7500, 1)


@lru_cache(None)
def running():
    """The short note, over and over: [(seconds, seconds long, how hard)]. Leaning where the figure lands, and never two alike."""
    rng, drift = np.random.default_rng(31), np.random.default_rng(32).normal(0, 1, 200)
    return [(max(0, s.at(e.bar, e.beat) + rng.normal(0, .0035)), s.long(e.bar, e.beat, e.beats), int(e.what) / 9 * rng.uniform(.62, 1.25) * (1 + .1 * drift[round(s.at(e.bar) / 1.9)]) * (1.25 if round(e.beat * 4) in (0, 6, 11, 14) else .85)) for e in page.events("ka")]


def ground(t):
    """What the short note is: always the same D, but for the two bars in which nobody needs the ground."""
    return D if where(t)[0] != "loose" else 70


def ka():
    """On the felt piano: hardly struck, the pedal half down."""
    return lowpass(instruments.play("piano_felt", [(t, ground(t), .3, v * .9) for t, d, v in running()], T, 41, pedal=pedals()), 5200, 1)


def machine():
    """And from a synthesiser whose filter is the light; its repeats go from side to side. In the sky an octave above as well."""
    got = [(t, ground(t), .2, v) for t, d, v in running()] + [(t, D + 12, .2, v * .4) for t, d, v in running() if where(t)[0] == "top"]
    y = instruments.play("synth", got, T, 17, patch="pluck", knob=KNOB, res=.06, drive=.15, env=1.6, detune=7, amp=(.009, .45, .2, .35))
    return highpass(y + .7 * echo(y, s.long(0, 0, .75), again=.4, level=-8, dark=2600), 160)


# what is under it

@lru_cache(None)
def said():
    """{bar: the pitch classes of what is long in it: the leap that hangs, the slow one and the line under it}."""
    out = {}
    for t, m, d in list(hanging()) + sung() + [n[:3] for n in notes("under", 67, slack=0)] + [n[:3] for n in throws() if n[4] != "short"]:
        for b in range(s.where(t + .04)[0], s.where(min(t + d, T - 1) - .04)[0] + 1):
            if min(t + d, s.at(b + 1)) - max(t, s.at(b)) > .7 * s.U:
                out.setdefault(b, set()).add(m % 12)
    return out


def voices():
    """[(seconds, [three notes], seconds long)], each chord as near to the last as it can be, always with the two notes that make it that chord, and without what the tune would rub against."""
    out, last, sung = [], (55, 62, 67), said()
    for t, m, d, v in notes("bed", 55, slack=0):
        b = s.where(t + .04)[0]
        order = [q % 12 for q in s.chord(b)[1]]
        have = [q for q in order if not any((q - k) % 12 in (1, 11) for k in sung.get(b, ()))]
        have = have if len(have) > 1 else order
        want, free = set(have[:2]), [q for q in range(51, 74) if q % 12 in have and abs(q - ground(t)) != 1]
        ways = [c for c in combinations(free, 3) if min(c[1] - c[0], c[2] - c[1]) > 2 and want <= {q % 12 for q in c}]
        last = min(ways, key=lambda c: sum(abs(x - y) for x, y in zip(c, last)) + .1 * abs(sum(c) - 184))
        out.append((t, list(last), d))
    return out


def held():
    """Violas and cellos, three notes, hardly there: nobody hears them come in. Each has a breath of its own, and one always moves to the next chord before the others."""
    rng, y = np.random.default_rng(20), 0
    for i in range(3):
        slow = [(t, v * (1 + .22 * np.sin(2 * np.pi * (t / (5.3 + 1.7 * i) + .31 * i)))) for t, v in ((t, hand(t)) for t in np.arange(0, T, .5))]
        first = [float(rng.uniform(-.16, .16)) for _ in voices()] + [0]
        got = [(max(0, t + first[j]), chord[i], d + first[j + 1] - first[j], .4) for j, (t, chord, d) in enumerate(voices())]
        y = y + instruments.play("violas", got, T, 21 + 5 * i, breath=slow, people=3, lap=.4, grow=.9, apart=.06)
    low = {}
    for t, m, d, v in notes("bed", 43, slack=0):
        low.setdefault(s.where(t + .04)[0], (t, s.chord(s.where(t + .04)[0])[0] + 12, d, .42))
    return y + .8 * instruments.play("cellos", [n for n in low.values() if n[1] >= 36], T, 22, breath=CURVE, people=3, lap=.3, grow=.7, apart=.05)


def glow():
    """The same chord from a machine, wide."""
    got = [(t, m, d * 1.02, .5) for t, chord, d in voices() for m in chord]
    y = instruments.play("synth", got, T, 23, patch="warm", knob=[(t, k * .9 + .03) for t, k in KNOB], res=.08, amp=(.5, 2, .9, 1.1), filt=(.7, 2, .8, .9))
    return highpass(y, 130)


def high():
    """The note, an octave above, from a machine that is nearly a sine. It is what stays when the ground goes."""
    sine = Patch((("sine", 0, 0, 1), ("sine", .05, -3, 1)), cutoff=4000, env=0, res=0, drive=0, low=200, amp=(.05, 2, .9, 1.4), filt=(.5, 1, 1, 1), drift=2)
    return instruments.play("synth", [(t, m, d, .4) for t, m, d, v in notes("high", 55, .3, 0, 31)], T, 33, patch=sine, amp=(.08, 2, .9, 1.6))


def under():
    """The line under it, cellos where they sing. At the top there is only the tune."""
    got = [n for n in notes("under", 55, .6, .012, 41) if n[1] <= 79]
    y = instruments.play("cellos", got, T, 42, breath=CURVE, people=4, lap=.2, grow=.14, apart=.03)
    return y


# the ground

def rowed(name):
    fn = page.bass(name)
    return [(s.at(b, q), m, s.long(b, q, d), v) for b in range(s.total) for q, m, d, v in fn(b)]


def bass():
    """Fingers on an electric bass, long notes, with the foot."""
    fn = page.bass("bass")
    return p.bass(s, lambda b: [(q, m + 12 * (m < 28), d * .82, v * .74) for q, m, d, v in fn(b)], 8, player="fingers", kick=p.feet(s, page.drums()))


def sub():
    got = [(t, m + 12 * (m < 26), d * .8, .8) for t, m, d, v in rowed("sub")]
    y = instruments.play("synth", got, T, 19, patch="sub", fall=(0, .02), amp=(.03, 2.5, .85, .12), glide=.06, warm=.4)
    return p.both(y.mean(1))


def growl():
    """The root, an octave over the bass, from a machine with its filter nearly shut: on the landings, and then on the short notes as well."""
    got = []
    for b in range(s.total):
        for e in page.by_bar("bass").get(b, []):
            m, q = s.chord(b)[0], e.beat
            got.append((s.at(b, q), m + 12 * (m < 36), min(.9, s.long(b, q, e.beats)) * .8, .7 if q in (0,) else .55))
            if where(s.at(b))[0] in ("run", "again", "air", "top") and q > .3:
                got.append((s.at(b, q - .25), m + 12 * (m < 36), .09, .3))
    return instruments.play("synth", sorted(got), T, 15, patch="sequence", knob=[(t, k - .1) for t, k in KNOB], res=.12, drive=.5, env=1.8, cutoff=320, warm=.25, amp=(.004, .3, .5, .08))


# the beat

def drums():
    return p.drums(s, page.drums(), kit="live", loose=.2, ghosts=0, room=.6, weight=10, beater=0, cloth=1.0, tone=165)


def drum():
    """The big drum, which is what the arrivals weigh."""
    return instruments.play("big_drum", [(s.at(e.bar, e.beat), "drum", int(e.what) / 9) for e in page.events("bd")], T, 65)


def cymbal():
    return instruments.play("cymbal", [(s.at(e.bar, e.beat), 0, s.long(e.bar, e.beat, e.beats), .4) for e in page.events("cy")], T, 66)


PLAYERS = dict(grand=grand, left=left, said_again=said_again, stay=stay, body=body, tune=tune, rewind=rewind, answers=answers, round=something_round, ka=ka, machine=machine, held=held, glow=glow, high=high, under=under,
               bass=bass, sub=sub, growl=growl, drums=drums, drum=drum, cymbal=cymbal)
