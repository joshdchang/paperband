"""One figure, and everybody has it:

    the throw       the piano: a low note, a short D from the ground, and what it is thrown up to
    who catches it  a few violins, who take the note over where the piano lets it die; a warm machine under them
    the answer      a second piano, with felt over its strings, while the first one's note hangs
    the run         the short note itself, over and over: the felt piano and a machine with its filter half shut
    the ground      a sine, a bass guitar, a low machine, the piano's left hand: the rhythm of the landings
    the slow one    violins and cellos, the same figure over four bars
    the beat        one drummer, a big drum, a cymbal rolled with soft sticks

What they play is on the page, song.txt; how loud each is, is in mix.py. HAND is how hard the bows lean, LIGHT how far the machines' filters are open: both only ever go up on the way to an arrival.

What a throw is made of is not chance: the hand hurries into the leap, the second landing is lighter and shorter than the first because it is a failure, and the last one is where the weight goes (see throws)."""
from functools import lru_cache
from itertools import combinations

import numpy as np

from paperband import ensemble as p
from paperband import instruments, ledger
from paperband.instruments.synth import Patch, echo
from paperband.sound import bell, fx, highpass, lowpass, room
from .score import SCORE as s, SHEET as page, UP

T = s.N / 48000
D = 62  # what everything is thrown from

# (section, bar, how hard)
HAND = [("alone", 0, .3), ("up", 0, .42), ("run", 0, .62), ("run", 3.9, 1.1), ("hop", 0, .95), ("hop", 6, .9), ("back", 0, .5), ("back", 3.5, .58), ("again", 0, .66), ("again", 3.7, 1.15), ("breath", 0, .5), ("breath", .9, .7), ("air", 0, .95), ("air", 7.9, 1.2), ("sky", 0, 1.15), ("sky", 7.9, 1.3), ("down", 0, .8), ("down", 1, .45), ("down", 4.9, .3)]
CURVE = [(s.at(s.S(k), b * 4), v) for k, b, v in HAND]
LIGHT = [("alone", 0, .2), ("up", 0, .28), ("run", 0, .4), ("run", 3.8, .66), ("hop", 0, .5), ("hop", 7, .5), ("back", 0, .3), ("back", 3.9, .4), ("again", 0, .44), ("again", 3.7, .72), ("breath", 0, .3), ("air", 0, .52), ("air", 7.9, .7), ("sky", 0, .66), ("sky", 7.9, .85), ("down", 0, .5), ("down", 1, .3), ("down", 4.9, .2)]
KNOB = [(s.at(s.S(k), b * 4), v) for k, b, v in LIGHT]
LOUD = dict(alone=(.42, .46), up=(.5, .62), run=(.62, .82), hop=(.84, .72), back=(.5, .56), again=(.6, .84), breath=(.46, .5), air=(.82, .95), sky=(.92, 1.0), down=(.6, .4))  # how hard the piano is played, from the first bar of a section to its last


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
    """The figure, played: [(seconds, midi, seconds long, how hard 0-1, what it is)]. What it is: "short" (the D), "first", "again" (the same height as the one before: it should rise and doesn't), "far" (it hangs, or it is the furthest)."""
    rng, ev, out = np.random.default_rng(seed), [(e.bar, e.beat, key(e, 67), e.beats) for e in page.events(name)], []
    last = None
    for i, (b, q, m, long) in enumerate(ev):
        t, d = s.at(b, q), s.long(b, q, long)
        if m == D and long < .3:
            n = next((j for j in range(i, len(ev)) if not (ev[j][2] == D and ev[j][3] < .3)), len(ev))  # how many short ones there are still to come before it leaves
            left = n - i - 1
            hurry = rng.uniform(.004, .026) if left == 0 else rng.uniform(0, .01)
            out.append((t + hurry, m, d * .9, rng.uniform(.26, .5) - .05 * left, "short"))
            continue
        prev = ev[i - 1][2:] if i else None
        kind = "far" if long > 1.4 or last is not None and m > last + 4 else "again" if m == last else "first"
        late = dict(first=rng.uniform(.002, .012), again=rng.uniform(-.004, .006), far=rng.uniform(-.012, -.002) if long < 1.4 else rng.uniform(.004, .02))[kind]
        hard = dict(first=rng.uniform(.66, .76), again=rng.uniform(.46, .58), far=rng.uniform(.86, .96))[kind]
        out.append((max(0, t + late), m, d * dict(first=.96, again=.72, far=1.0)[kind], hard, kind))
        last = m if kind != "far" else None
    return out


def pedals(every=1):
    """The foot comes up when the chord changes, and at every stop."""
    out = [s.at(b) for b in range(s.total) if b == 0 or s.bars[b] != s.bars[b - 1] or not b % every]
    return [(a + .05, z - .05) for a, z in zip(out, out[1:] + [T + 9])]


# the throw

UNEVEN = {57: -2, 58: -3, 59: -2, 66: 2, 67: 2, 78: -2, 79: -2, 84: -2, 85: -1, 86: -3, 87: -3, 90: 2, 91: 2}  # dB by which these notes of the recorded piano stand out from the ones beside them


def given_away(t, kind):
    """The first leap after the ground has moved belongs to the violins: the piano throws and doesn't arrive."""
    return kind == "far" and where(t + .3)[0] == "air" and where(t)[1] in (0,)


def grand():
    """The piano: the throw, in octaves once there is a band, and the low note it starts from, a little before or after, never with it."""
    got, rng = [], np.random.default_rng(9)
    for t, m, d, v, kind in throws():
        if given_away(t, kind):
            continue
        k, b = where(t)
        v = v * loud_at(t)
        top = m - 12 if m > 84 else m  # the highest octave rings like a toy when it is meant: it is only touched
        got.append((t, top, d, v))
        if top != m:
            got.append((t + .012, m, d, v * .5))
        elif k in ("hop", "air", "sky") and kind != "short":
            got.append((t - rng.uniform(.004, .014), m - 12, d, v * .62))
        if k == "sky" and kind == "far":  # and the note of the chord inside it
            inside = min((c for c in range(m - 11, m - 2) if c % 12 in {q % 12 for q in s.chord(s.where(t + .3)[0])[1][:3]}), key=lambda c: abs(c - (m - 5)), default=None)
            if inside:
                got.append((t + .006, inside, d, v * .55))
    for t, m, d, v in notes("lh", 43, 1.0, .006, 6):
        k, b = where(t)
        v = loud_at(t) * (.74 if s.where(t + .03)[1] < .2 else .5) * rng.uniform(.88, 1.1)
        t = max(0, t + rng.uniform(-.008, .014))
        got += [(t, m, d * .95, v * .72)] + [(max(0, t - rng.uniform(.004, .014)), m - 12, d * .95, v)] * (m - 12 >= 24)
    got += [(s.at(s.S("down", 4)) + .03 + .03 * i, m, 4, .22) for i, m in enumerate((55, 59))]
    pedal = pedals()
    stop = s.at(s.S("again", 3), 3.9)
    pedal = [(a, min(z, stop) if a < stop else z) for a, z in pedal]
    got = [(t, m, d, float(np.clip(v * 10 ** (-UNEVEN.get(m, 0) / 28), .03, 1))) for t, m, d, v in got]
    return lowpass(instruments.play("grand", got, T, 11, pedal=pedal, bright=-3), 9500, 1)


def said_again():
    """What comes back of the piano, a dotted eighth later and darker: the room the leap is in. Only what is meant comes back, not the short notes."""
    y = instruments.play("grand", [(t, m - 12 * (m > 84), d, loud_at(t) * v * .8) for t, m, d, v, kind in throws() if kind != "short" and not given_away(t, kind)], T, 12, pedal=[], bright=-3)
    return highpass(echo(y, s.long(0, 0, .75), again=.5, level=0, dark=2200), 300)


# who catches it

@lru_cache(None)
def hanging():
    """[(seconds, midi, seconds long)] of every leap that hangs, and in the air what the bows make of it (the row slow)."""
    out = [(t, m, d) for t, m, d, v, kind in throws() if kind == "far" and d > 1.2 and where(t)[0] not in ("air", "sky")]
    return sorted(out + [(t, m, d) for t, m, d, v in notes("slow", 67, 1.0, .006, 13)])


def curved(got, first, top, last, rise=.5):
    """A bow for each note: it comes out of nothing where the piano has already let go, leans in its middle, and is gone before the next low note."""
    out = [(0, .05)]
    for t, m, d in got:
        h = hand(t + .3)
        out += [(max(out[-1][0] + .001, t - .02), first * h), (t + d * rise, top * h), (t + d * .97, last * h)]
    return out + [(T, .05)]


def catch():
    """A few violins, one desk each, not agreeing about when: they find the note a little after the piano has struck it."""
    y, got = 0, [n for n in hanging() if where(n[0])[0] not in ("air", "sky")]
    for i, (late, share) in enumerate(((.10, 1.0), (.24, .8), (.36, .7))):
        mine = [(t + late, m if m < 80 else m - 12 * (i == 2), d - late - .12 * i) for t, m, d in got]
        y = y + share * instruments.play("one_violin", [(t, m, d, .5) for t, m, d in mine], T, 71 + i, breath=curved(mine, .35, 1.0, .3, .45 + .12 * i), people=1 + (i == 2), lap=.2, grow=.55, apart=.03, wide=.5)
    return lowpass(y, 6500, 1)


def slow():
    """The same figure over four bars: violins, and cellos an octave and more below them. Everything else is running."""
    got = [(t, m, d) for t, m, d in hanging() if where(t)[0] in ("air", "sky", "down")]
    line = lambda up, low: [(t, m + up if m + up >= low else m + up + 12, d * 1.0, .62 if d < .4 else .8) for t, m, d in got]
    y = instruments.play("violins", line(0, 55), T, 35, breath=CURVE, people=6, lap=.16, grow=.12, apart=.05)
    y = y + .8 * instruments.play("violas", line(-12, 48), T, 36, breath=CURVE, people=4, lap=.18, grow=.14, apart=.05)
    return y + .9 * instruments.play("cellos", line(-24, 36), T, 39, breath=CURVE, people=4, lap=.18, grow=.14, apart=.04)


def body():
    """What a piano lacks: the note goes on in a warm machine, an octave down. Nobody should notice it; without it the leaps are a row of hits."""
    got = [(t + .02, m - 12 * (m > 76), d, .55) for t, m, d in hanging()]
    y = instruments.play("synth", got, T, 28, patch="warm", knob=[(t, k * .8 + .12) for t, k in KNOB], res=.06, amp=(.25, 1.6, .8, .7), filt=(.3, 1.4, .7, .6))
    return highpass(y, 150)


def rewind():
    """The piano backwards into what is about to be landed on: for a second or two it is as if time ran the other way."""
    into = [(("hop", 0, 0), (71, 59, 55, 64), 2.4), (("air", 0, 0), (62, 58, 65, 74), 1.5), (("sky", 0, 0), (74, 62, 58, 65), 2.2)]
    with ledger.quietly():  # these seconds are not the song's
        y = instruments.play("grand", [(1 + 5 * i, m, 2.6, .7) for i, (_, chord, _) in enumerate(into) for m in chord], 5 * len(into) + 2, 5, pedal=[(.9 + 5 * i, 3.9 + 5 * i) for i in range(len(into))], bright=-3)
    y, out = y + .8 * room(y, 2.4, 1.1, 4500), np.zeros((s.N, 2), "f")
    for i, ((k, b, q), _, long) in enumerate(into):
        n, end = round(long * 48000), round(s.at(s.S(k, b), q) * 48000)
        shape = np.linspace(0, 1, n, dtype="f") ** .7 * np.minimum(1, np.arange(n)[::-1] / 1400)  # it lets go a moment before the landing: cut on it, it clicked
        out[end - n: end] += y[(1 + 5 * i) * 48000 + 2400:][:n][::-1] * shape[:, None].astype("f")
    return out


# the answer, and the run

def answers():
    """A second piano, felt over its strings. In "back" it has the figure itself, a bar behind."""
    got = [(t, m, d * 1.1, v * loud_at(t) * (.8 if kind == "short" else .95)) for t, m, d, v, kind in throws("leap2", 23)]
    y = instruments.play("piano_felt", got, T, 3, pedal=pedals())
    return lowpass(fx(y, bell(300, -2, .7)), 7500, 1)


@lru_cache(None)
def running():
    """The short note, over and over: [(seconds, seconds long, how hard)]. Leaning where the figure lands, and never two alike."""
    rng, drift = np.random.default_rng(31), np.random.default_rng(32).normal(0, 1, 200)
    return [(max(0, s.at(e.bar, e.beat) + rng.normal(0, .0035)), s.long(e.bar, e.beat, e.beats), int(e.what) / 9 * rng.uniform(.8, 1.2) * (1 + .1 * drift[round(s.at(e.bar) / 1.9)])) for e in page.events("ka")]


def ka():
    """On the felt piano: hardly struck, the pedal half down."""
    return lowpass(instruments.play("piano_felt", [(t, D, .3, v * .9) for t, d, v in running()], T, 41, pedal=pedals()), 5200, 1)


def machine():
    """And from a synthesiser whose filter is the light; its repeats go from side to side. In the sky an octave above as well."""
    got = [(t, D, .2, v) for t, d, v in running()] + [(t, D + 12, .2, v * .5) for t, d, v in running() if where(t)[0] == "sky"]
    y = instruments.play("synth", got, T, 17, patch="pluck", knob=KNOB, res=.08, drive=.3, env=2.0, detune=9, amp=(.005, .4, .2, .3))
    return highpass(y + .7 * echo(y, s.long(0, 0, .75), again=.4, level=-8, dark=2600), 160)


# what is under it

def said():
    """{bar: the pitch classes of what is long in it: the leap that hangs, the slow one and the line under it}."""
    out = {}
    for t, m, d in hanging() + [n[:3] for n in notes("under", 67, slack=0)] + [n[:3] for n in throws() if n[1] != D]:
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
        want, free = set(have[:2]), [q for q in range(51, 73) if q % 12 in have and abs(q - 62) != 1]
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
    """The line under it, cellos where they sing; at the top it climbs past everybody, with violas."""
    got = [n for n in notes("under", 55, .6, .012, 41) if n[1] <= 79]
    y = instruments.play("cellos", got, T, 42, breath=CURVE, people=4, lap=.2, grow=.14, apart=.03)
    return y + .55 * instruments.play("violas", [(t + .02, m, d, v * .8) for t, m, d, v in got if where(t)[0] == "sky"], T, 44, breath=CURVE, people=3, lap=.22, grow=.16, apart=.05)


# the ground

def rowed(name):
    fn = page.bass(name)
    return [(s.at(b, q), m, s.long(b, q, d), v) for b in range(s.total) for q, m, d, v in fn(b)]


def bass():
    """Fingers on an electric bass, long notes, with the foot."""
    fn = page.bass("bass")
    return p.bass(s, lambda b: [(q, m + 12 * (m < 28), d, v * .74) for q, m, d, v in fn(b)], 8, player="fingers", kick=p.feet(s, page.drums()))


def sub():
    got = [(t, m + 12 * (m < 26), d * .98, .8) for t, m, d, v in rowed("sub")]
    y = instruments.play("synth", got, T, 19, patch="sub", fall=(0, .02), amp=(.03, 2.5, .85, .2), glide=.06, warm=.4)
    return p.both(y.mean(1))


def growl():
    """The root, an octave over the bass, from a machine with its filter nearly shut: on the landings, and then on the short notes as well."""
    got = []
    for b in range(s.total):
        for e in page.by_bar("bass").get(b, []):
            m, q = s.chord(b)[0], e.beat
            got.append((s.at(b, q), m + 12 * (m < 36), min(.9, s.long(b, q, e.beats)) * .8, .7 if q in (0,) else .55))
            if where(s.at(b))[0] in ("run", "again", "air", "sky") and q > .3:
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


PLAYERS = dict(grand=grand, said_again=said_again, catch=catch, slow=slow, body=body, rewind=rewind, answers=answers, ka=ka, machine=machine, held=held, glow=glow, high=high, under=under,
               bass=bass, sub=sub, growl=growl, drums=drums, drum=drum, cymbal=cymbal)
