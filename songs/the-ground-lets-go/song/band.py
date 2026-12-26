"""Five things, each made of several instruments that play the same notes at the same time, so that each is one sound:

    the note and what grows out of it   felt piano with the pedal down, bows that stay on the string, a machine with its filter half shut
    what is under it                    violas and cellos holding, and a warm chord from a synthesiser
    the tune                            the piano, and from the first arrival on strings and a clean guitar that rings
    the ground                          a sine, a bass guitar, the piano's left hand
    the beat                            one drummer, a big drum, a cymbal rolled with soft sticks

Nobody takes turns and nobody decorates. What they play is on the page, song.txt; how loud each is, is in mix.py. HAND is how hard the bows lean, LIGHT how far the machines' filters are open: both only ever go up on the way to an arrival."""
from itertools import combinations

import numpy as np

from paperband import ensemble as p
from paperband import instruments
from paperband.instruments.synth import echo
from paperband.sound import bell, fx, highpass, lowpass, shelf
from .score import SCORE as s, SHEET as page, UP

T = s.N / 48000

# (section, bar, how hard)
HAND = [("run", 0, .34), ("feet", 0, .5), ("feet", 4, .7), ("feet", 7.7, 1.0), ("hop", 0, .9), ("hop", 4, 1.0), ("hop", 7, .85), ("back", 0, .5), ("back", 3.5, .56), ("again", 0, .62), ("again", 3.9, 1.15), ("breath", 0, .5), ("breath", .9, .8), ("air", 0, 1.05), ("air", 6, 1.05), ("air", 8, 1.2), ("air", 15.9, 1.3), ("down", 0, .8), ("down", 1, .5), ("down", 3.9, .3)]
CURVE = [(s.at(s.S(k), b * 4), v) for k, b, v in HAND]
LIGHT = [("run", 0, .2), ("feet", 0, .32), ("feet", 4, .44), ("feet", 7.7, .62), ("hop", 0, .52), ("hop", 7, .56), ("back", 0, .34), ("back", 3.9, .4), ("again", 0, .42), ("again", 3.9, .7), ("breath", 0, .36), ("air", 0, .6), ("air", 7.9, .7), ("air", 8, .7), ("air", 15.9, .8), ("down", 0, .56), ("down", 1, .36), ("down", 3.9, .2)]
KNOB = [(s.at(s.S(k), b * 4), v) for k, b, v in LIGHT]


def where(t):
    """(section, bar in it) at a second."""
    return s.section(s.where(t + .04)[0])


def hand(t):
    return float(np.interp(t, *zip(*CURVE)))


def summit(t):
    k, b = where(t)
    return k == "air" and b >= 8


def key(e, one):
    """The midi note of one event: a step of the key, which is B flat in the air, or r, the note the bass stands on, an octave up."""
    if e.what == "r":
        return s.chord(e.bar)[0] + 12
    return page.pitch(e, one + 3 * (s.section(e.bar)[0] in UP))


def notes(name, one, hard=.5, slack=.004, seed=1, long=1.0):
    """[(seconds, midi, seconds long, how hard)]. Nobody is exactly on time or exactly as hard as the last time."""
    rng = np.random.default_rng(seed)
    return sorted((max(0, s.at(e.bar, e.beat) + rng.normal(0, slack)), key(e, one), s.long(e.bar, e.beat, e.beats) * long, (e.hard or hard) * rng.uniform(.93, 1.07)) for e in page.events(name))


def grown(low=55, seed=3, slack=.003, only=("pin", "fig"), late=0.0):
    """The note and the figure round it: one line of sixteenths, or as many of them as there are yet. It is played in groups: the top of each little climb is meant, the note after it is let go, and some are hardly there."""
    rng, out = np.random.default_rng(seed), []
    if "pin" in only:
        for e in page.events("pin"):
            out.append((s.at(e.bar, e.beat), key(e, low), .42, e.hard or .4))
    if "fig" in only:
        line, sung = [], said()
        for e in page.events("fig"):
            tones = {m % 12 for m in s.chord(e.bar)[1]} - {2}
            up = [m for m in range(low, low + 40) if m % 12 in tones and abs(m - 62) != 1]
            m = up[int(e.what) - 1]
            if any((m - k) % 12 in (1, 11) for k in sung.get(e.bar, ())):  # a semitone from what is being said: the nearest note of the chord that isn't
                m = min((q for q in up if not any((q - k) % 12 in (1, 11) for k in sung[e.bar])), key=lambda q: abs(q - m), default=m)
            line.append((s.at(e.bar, e.beat), m))
        for i, (t, m) in enumerate(line):
            was, then = line[i - 1][1] if i else m, line[i + 1][1] if i + 1 < len(line) else m
            top, after = m > was and m >= then, i > 1 and was > line[i - 2][1] and was >= m
            out.append((t, m, .36, (.52 if top else .27 if after else .37) * (1 + .01 * (m - 62))))
    drift = np.interp(np.arange(0, T + 4, 1.3), np.arange(0, T + 4, 2.6), rng.normal(0, 1, len(np.arange(0, T + 4, 2.6))))  # nobody leans the same for long
    return sorted((max(0, t + late + rng.normal(0, slack)), m, d * rng.uniform(.8, 1.2), v * (1 + .1 * float(np.interp(t, np.arange(0, T + 4, 1.3), drift))) * rng.uniform(.84, 1.14)) for t, m, d, v in out)


def leaning(got, share=1.0):
    """Under the one hand, for what is struck. share: how much of it they follow."""
    return [(t, m, d, float(np.clip(v * hand(t) ** share, .03, 1.2))) for t, m, d, v in got]


def pedals(every=2):
    """The foot comes up when the chord changes, and at every stop."""
    out = []
    for b in range(s.total):
        new = b == 0 or s.bars[b] != s.bars[b - 1] or not b % every
        if new:
            out.append(s.at(b))
    return [(a + .04, z - .05) for a, z in zip(out, out[1:] + [T + 9])]


# the note, and what grows out of it

def felt():
    """A piano with felt over its strings and the pedal down, so that every note is still there when the next one comes."""
    got = leaning(grown(55, 3), .8)
    got += [(t, m + 12, d, v * .6) for t, m, d, v in got if summit(t)]
    return lowpass(fx(instruments.play("piano_felt", got, T, 3, pedal=pedals()), bell(300, -2, .7)), 7000, 1)


def strokes():
    """Bows that are already moving when they meet the string. The violas have the figure, the cellos the note, an octave down and a hair early; at the summit some violins cross them in threes."""
    got = [(t, m, .2 * d / .36, v, "brush") for t, m, d, v in grown(55, 5, .007, ("fig",)) if where(t)[0] != "down"]
    y = instruments.play("violas", got, T, 13, breath=CURVE, people=4, edge=2.0)
    low = [(t, m - 12, .22, v * .8, "brush") for t, m, d, v in grown(55, 6, .008, ("pin",), -.012) if where(t)[0] in ("hop", "again", "air") or where(t) >= ("feet", 4) and where(t)[0] == "feet"]
    y = y + .8 * instruments.play("cellos", low, T, 14, breath=CURVE, people=3, edge=1.8)
    rng, top = np.random.default_rng(7), []
    for e in page.events("vns"):
        up = [m for m in range(67, 100) if m % 12 in {q % 12 for q in s.chord(e.bar)[1]}]
        top.append((s.at(e.bar, e.beat) + rng.normal(0, .007), up[int(e.what) - 1], .26, .46 * rng.uniform(.8, 1.15), "brush"))
    return y + 1.1 * instruments.play("violins", top, T, 15, breath=CURVE, people=5, edge=1.6)


def machine():
    """The same notes again from a synthesiser whose filter is the light; its repeats go from side to side."""
    got = [(t, m, .2, v) for t, m, d, v in grown(55, 9, .001)]
    got += [(t, m + 12, d, v * .6) for t, m, d, v in got if summit(t)]
    y = instruments.play("synth", got, T, 17, patch="pluck", knob=KNOB, res=.08, drive=.3, env=2.0, detune=9, amp=(.005, .4, .2, .35))
    return highpass(y + .8 * echo(y, s.long(0, 0, .75), again=.45, level=-8, dark=2600), 160)


# what is under it

def said():
    """{bar: the pitch classes of the long notes of the tune and of the line under it, also those that hang over from the bar before}."""
    out = {}
    for name in ("tune", "low"):
        for t, m, d, v in notes(name, 67, slack=0):
            for b in range(s.where(t + .04)[0], s.where(min(t + d, T - 1) - .04)[0] + 1):
                if min(t + d, s.at(b + 1)) - max(t, s.at(b)) > .9 * s.U:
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
    """The note, an octave above, from a few violins that hardly touch the string. It is what stays when the ground goes."""
    got = notes("high", 55, .3, 0, 31)
    y = instruments.play("violins", [(t, m, d, v) for t, m, d, v in got], T, 32, breath=CURVE, people=4, lap=.3, grow=1.6, apart=.05)
    return y + .5 * instruments.play("synth", [(t, m, d, .4) for t, m, d, v in got], T, 33, patch=dict_sine(), amp=(1.2, 2, .9, 1.4))


def dict_sine():
    from paperband.instruments.synth import Patch
    return Patch((("sine", 0, 0, 1), ("sine", .05, -3, 1)), cutoff=4000, env=0, res=0, drive=0, low=200, amp=(1.2, 2, .9, 1.4), filt=(.5, 1, 1, 1), drift=2)


# the tune

LOUD = dict(feet=.5, hop=.68, back=.44, again=.66, breath=.5, air=.82, down=.44)


def tune(one, hard, seed, when=None, slack=.005):
    return [(t, m, d, v * hard) for t, m, d, v in notes("tune", one, 1.0, slack, seed) if when is None or when(*where(t))]


def grand():
    """The piano. It tries the gesture out while everything grows, then says the tune, in octaves once there is a band. The leap that lands early is what is meant; no two arrivals are leaned on alike."""
    got, rng = [], np.random.default_rng(9)
    for t, m, d, v in tune(67, 1.0, 8, slack=.007):
        k, b = where(t)
        beat = (s.where(t + .02)[1]) % 4
        early = beat > 3.3 and d > s.U
        v = v * LOUD[k] * (.68 if d < s.U * .8 else .84 if d < s.U * 1.5 else 1.06 if early else .92) * (1.06 if summit(t) else 1) * (1 - .06 * (b % 4 == 2)) * rng.uniform(.93, 1.05)
        got.append((t, m, d, v))
        if k in ("hop", "again", "air") and m < 88:
            got.append((t + rng.uniform(.002, .012), m - 12, d, v * .78))
    got += [(t, m, d, .36 + .02 * b * (k == "feet")) for t, m, d, v in notes("low", 67, 1.0, .006, 10) for k, b in [where(t)] if k in ("run", "feet")]
    got += [(t, m, min(d, 1.6), v * .5) for t, m, d, v in notes("lh", 43, 1.0, .004, 6)] + [(t, m - 12, min(d, 1.6), v * .5) for t, m, d, v in notes("lh", 43, 1.0, .004, 6) if m - 12 >= 24]
    on = sorted({round(n[0], 2) for n in got})
    pedal = [(on[0] - .05, s.at(s.S("feet")) - .04)] + [(s.at(b) + .05, s.at(b + 1) - .04) for b in range(s.S("feet"), s.S("breath") - 1)]
    pedal += [(s.at(s.S("breath") - 1) + .05, s.at(s.S("breath"), 2.9))] + [(s.at(b) + .05, s.at(b + 1) - .04) for b in range(s.S("air"), s.total - 3)] + [(s.at(s.total - 3) + .05, s.at(s.total - 1) - .04), (s.at(s.total - 1) + .05, T + 9)]  # what was struck just before everything stopped goes on ringing
    y = instruments.play("grand", leaning(got, .4), T, 11, pedal=pedal, bright=-2.5)
    return lowpass(y, 9000, 1)


def said_again():
    """What comes back of the piano, a dotted eighth later and darker: the room the tune is in."""
    y = instruments.play("grand", leaning([n for n in tune(67, .6, 8)], .4), T, 12, pedal=[], bright=-3)
    return highpass(echo(y, s.long(0, 0, .75), again=.55, level=0, dark=2200), 300)


def bow(name, one, when, hard, seed, **more):
    """Bowed, joined, leaned into: the long notes grow a little and the short ones pass."""
    low = dict(violins=55, violas=48, cellos=36)[name]
    got = [(t, m, d, v * (.82 if d < s.U * .8 else 1)) for t, m, d, v in tune(one, hard, seed, when, .01) if m >= low]
    return instruments.play(name, got, T, seed, breath=CURVE, lap=.16, grow=.1, apart=.03, **more)


def strings():
    """Violas where a voice would be, from the first arrival; violins with them from the second half of each big part on, and cellos under them at the summit."""
    a = bow("violas", 55, lambda k, b: k in ("hop", "again", "air"), .6, 35, people=4)
    b = bow("violins", 55, lambda k, b: k == "hop" and b >= 4 or k == "again" or k == "air" and b >= 4, .52, 23, people=6, wide=.9)
    c = bow("cellos", 43, lambda k, b: k == "air" and b >= 8 or k == "again" and b >= 2, .55, 39, people=4)
    return a + b + .9 * c


def answer():
    """The line under the tune, cellos where they sing. In the beginning it is they who try the gesture out, low, and from the third time a few violins with them an octave up; at the summit they climb past everybody."""
    got = [n for n in notes("low", 55, .6, .012, 41) if n[1] <= 79]
    y = instruments.play("cellos", got, T, 42, breath=CURVE, people=4, lap=.2, grow=.14, apart=.03)
    y = y + .55 * instruments.play("violas", [(t + .02, m, d, v * .8) for t, m, d, v in got if summit(t)], T, 44, breath=CURVE, people=3, lap=.22, grow=.16, apart=.05)
    return y + .6 * instruments.play("violins", [(t, m + 12, d, v * .7) for t, m, d, v in got if where(t)[0] == "feet" and where(t)[1] >= 3], T, 43, breath=CURVE, people=5, lap=.25, grow=.3, apart=.05)


def bell_guitar():
    """A clean guitar, fingertips, that lets the tune ring: only where it flies."""
    got = [(t, m, d, v * .5, "flesh") for t, m, d, v in tune(55, 1.0, 25, lambda k, b: k in ("hop", "air")) if 41 <= m <= 84]
    y = instruments.play("clean_guitar", got, T, 26, drive=7)
    return lowpass(y + .9 * echo(y, s.long(0, 0, .75), again=.45, level=-6, dark=2600), 6000, 1)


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
    """The root in eighths, an octave over the bass, from a machine: what makes the arrivals move."""
    got = [(t + s.U / 2 * i, m + 12 * (m < 36), s.U / 2 * .8, (.6, .42, .42, .6, .42, .42, .6, .42)[i % 8]) for b in range(s.total) if where(s.at(b))[0] in ("hop", "air") or where(s.at(b))[0] == "feet" and where(s.at(b))[1] >= 4 or where(s.at(b)) >= ("again", 2) and where(s.at(b))[0] == "again" for t, m in [(s.at(b), s.chord(b)[0])] for i in range(8) if not (where(s.at(b)) in (("hop", 7), ("feet", 7)) and i > 5)]
    return instruments.play("synth", got, T, 15, patch="sequence", knob=[(t, k - .1) for t, k in KNOB], res=.12, drive=.5, env=1.8, cutoff=320, warm=.25, amp=(.004, .3, .5, .08))


# the beat

def drums():
    return p.drums(s, page.drums(), kit="live", loose=.2, ghosts=0, room=.6, weight=10, beater=0, cloth=1.0, tone=165)


def drum():
    """The big drum, which is what the arrivals weigh."""
    return instruments.play("big_drum", [(s.at(e.bar, e.beat), "drum", int(e.what) / 9) for e in page.events("bd")], T, 65)


def cymbal():
    return instruments.play("cymbal", [(s.at(e.bar, e.beat), 0, s.long(e.bar, e.beat, e.beats), .4) for e in page.events("cy")], T, 66)


PLAYERS = dict(grand=grand, said_again=said_again, felt=felt, strokes=strokes, machine=machine, held=held, glow=glow, high=high, strings=strings, answer=answer, bell_guitar=bell_guitar,
               bass=bass, sub=sub, growl=growl, drums=drums, drum=drum, cymbal=cymbal)
