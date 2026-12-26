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


def grown(low=55, seed=3, slack=.003):
    """The note and the figure round it: one line of sixteenths, or as many of them as there are yet. What is not the note is softer than the note, and a figure that goes up gets a little louder as it does."""
    rng, out = np.random.default_rng(seed), []
    for e in page.events("pin"):
        out.append((s.at(e.bar, e.beat), key(e, low), .42, (e.hard or .4)))
    for e in page.events("fig"):
        tones = {m % 12 for m in s.chord(e.bar)[1]} - {2}
        up = [m for m in range(low, low + 40) if m % 12 in tones and abs(m - 62) != 1]
        m = up[int(e.what) - 1]
        out.append((s.at(e.bar, e.beat), m, .36, .4 * (1 + .012 * (m - 62))))
    return sorted((max(0, t + rng.normal(0, slack)), m, d, v * rng.uniform(.9, 1.1)) for t, m, d, v in out)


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
    """Violas and cellos on the same notes, with bows that never leave the string: it is they who make it breathe."""
    got = [(t, m, .13, v * .95, "brush") for t, m, d, v in grown(55, 5, .006)]
    y = instruments.play("violas", got, T, 13, breath=CURVE, people=4)
    low = [(t, m - 12, .16, v * .8, "brush") for t, m, d, v, *_ in got if where(t)[0] not in ("run", "back", "down", "breath")]
    y = y + instruments.play("cellos", low, T, 14, breath=CURVE, people=3)
    top = [(t, m + 12, .12, v * .7, "brush") for t, m, d, v, *_ in got if summit(t) or where(t)[0] == "again" and where(t)[1] >= 2]
    return y + instruments.play("violins", top, T, 15, breath=CURVE, people=4)


def machine():
    """The same notes again from a synthesiser whose filter is the light; its repeats go from side to side."""
    got = [(t, m, .2, v) for t, m, d, v in grown(55, 9, .001)]
    got += [(t, m + 12, d, v * .6) for t, m, d, v in got if summit(t)]
    y = instruments.play("synth", got, T, 17, patch="pluck", knob=KNOB, res=.08, drive=.3, env=2.0, detune=9, amp=(.005, .4, .2, .35))
    return highpass(y + .8 * echo(y, s.long(0, 0, .75), again=.45, level=-8, dark=2600), 160)


# what is under it

def said():
    """{bar: the pitch classes of the long notes of the tune and of the line under it}."""
    out = {}
    for name in ("tune", "low"):
        for t, m, d, v in notes(name, 67, slack=0):
            if d > .9 * s.U:
                out.setdefault(s.where(t + .04)[0], set()).add(m % 12)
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
    """Violas and cellos, three notes, hardly there: nobody hears them come in."""
    got = [(t, m, d, .4) for t, chord, d in voices() for m in chord]
    low = [(t, 43 if m == 31 + 12 else m, d, .42) for t, m, d, v in notes("sub", 43, slack=0)]
    return instruments.play("violas", got, T, 21, breath=CURVE, people=3, lap=.35, grow=.9, apart=.05) + .8 * instruments.play("cellos", [(t, m, d, v) for t, m, d, v in low if m >= 36], T, 22, breath=CURVE, people=3, lap=.3, grow=.7, apart=.05)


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
    """The piano says it, in octaves once there is a band; the left hand is the ground."""
    got = []
    for t, m, d, v in tune(67, 1.0, 8):
        k, b = where(t)
        v = v * LOUD[k] * (.8 if d < s.U * .8 else .9 if d < s.U * 1.5 else 1.0) * (1.08 if summit(t) else 1)
        got.append((t, m, d, v))
        if k in ("hop", "again", "air", "breath"):
            got.append((t + .005, m - 12, d, v * .82))
    got += [(t, m, d, v * .62) for t, m, d, v in notes("lh", 43, 1.0, .004, 6)] + [(t, m - 12, d, v * .55) for t, m, d, v in notes("lh", 43, 1.0, .004, 6) if m - 12 >= 24]
    pedal = [(s.at(s.S("hop") - 1, 2.95), s.at(s.S("hop")) - .04)] + [(s.at(b) + .05, s.at(b + 1) - .04) for b in range(s.S("hop"), s.total - 2)] + [(s.at(s.total - 2) + .05, T + 9)]
    y = instruments.play("grand", leaning(got, .4), T, 11, pedal=pedal, bright=-1)
    return lowpass(y, 11000, 1)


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
    """Violas where a voice would be, from the first arrival; violins with them from its second half on. At the summit, violins an octave over that."""
    a = bow("violas", 55, lambda k, b: k in ("hop", "again", "air"), .6, 35, people=4)
    b = bow("violins", 55, lambda k, b: k == "hop" and b >= 4 or k == "again" or k == "air", .55, 23, people=6, wide=.9)
    c = bow("cellos", 43, lambda k, b: k == "air" and b >= 8 or k == "again" and b >= 2, .55, 39, people=4)
    return a + b + .9 * c


def answer():
    """The line under the tune, cellos where they sing: slow, going up while the ground goes down. Before the first arrival it is all there is of the tune, with a few violins an octave over it."""
    got = notes("low", 55, .6, .01, 41)
    y = instruments.play("cellos", [(t, m, d, v) for t, m, d, v in got if m <= 79], T, 42, breath=CURVE, people=4, lap=.2, grow=.3, apart=.03)
    return y + .6 * instruments.play("violins", [(t, m + 12, d, v * .7) for t, m, d, v in got if where(t)[0] == "feet"], T, 43, breath=CURVE, people=5, lap=.25, grow=.6, apart=.04)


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
    got = [(t + s.U / 2 * i, m + 12 * (m < 36), s.U / 2 * .8, (.6, .42, .42, .6, .42, .42, .6, .42)[i % 8]) for b in range(s.total) if where(s.at(b))[0] in ("hop", "air") or where(s.at(b)) >= ("again", 2) and where(s.at(b))[0] == "again" for t, m in [(s.at(b), s.chord(b)[0])] for i in range(8) if not (where(s.at(b)) == ("hop", 7) and i > 5)]
    return instruments.play("synth", got, T, 15, patch="sequence", knob=[(t, k - .1) for t, k in KNOB], res=.12, drive=.5, env=1.8, cutoff=320, warm=.25, amp=(.004, .3, .5, .08))


# the beat

def drums():
    return p.drums(s, page.drums(), kit="live", loose=.2, ghosts=0, room=.6, weight=10, beater=0, cloth=1.0, tone=165)


def drum():
    return instruments.play("big_drum", [(s.at(e.bar, e.beat), "drum", int(e.what) / 9) for e in page.events("bd")], T, 65)


def cymbal():
    return instruments.play("cymbal", [(s.at(e.bar, e.beat), 0, s.long(e.bar, e.beat, e.beats), .4) for e in page.events("cy")], T, 66)


PLAYERS = dict(grand=grand, said_again=said_again, felt=felt, strokes=strokes, machine=machine, held=held, glow=glow, high=high, strings=strings, answer=answer, bell_guitar=bell_guitar,
               bass=bass, sub=sub, growl=growl, drums=drums, drum=drum, cymbal=cymbal)
