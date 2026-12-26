"""Who plays, and how each of them sits. What they play is on the page, song.txt.

One figure, several hands: a felt piano has it from the first second to the last, a marimba and a plucked synthesiser say the same notes with it, a kalimba and a muted guitar sit in its gaps.
Under them a low pulse, two clarinets breathing in eighths, and a very deep slow bass. The synthesiser's filter is the light: it is almost shut at the start and opens for three minutes."""
import numpy as np

from paperband import ensemble as p
from paperband import instruments
from paperband.instruments.synth import echo
from paperband.sound import bell, fx, highpass, lowpass, room, shelf
from .score import SCORE as s, SHEET as page

T = p.secs(s)
DO = 56  # the A flat under middle C


def at(name, bar=0):
    return s.at(s.S(name, bar) if bar else s.S(name))


# a hand on the filter, all the way through: (section, bar, how far open)
LIGHT = [(0.0, .30), (at("rise"), .34), (at("walk"), .42), (at("wide"), .56), (at("under"), .55), (at("under") + 2.5, .30), (at("climb"), .34), (at("big"), .66), (at("big", 8), .74), (at("end"), .78), (at("end") + 4, .36), (T, .3)]


def by_hand(row, seed, loose=.0045, much=.07, lean=0.0):
    """Nobody is exactly on time or exactly as hard as last time. loose, lean: seconds; much: of the strength. What is early stays early for a while."""
    rng, slow, out = np.random.default_rng(seed), 0.0, []
    for b, q, m, d, v in row:
        slow = .8 * slow + rng.normal(0, loose * .6)
        out.append((b, q + (slow + rng.normal(0, loose * .7) + lean) / s.U, m, d, float(np.clip(v * (1 + rng.normal(0, much)), .05, 1))))
    return [(b, max(q, 0) if b == 0 else q, *r) for b, q, *r in out]


# the figure

def fig():
    """The one it is all about. Close, felt on the strings, the pedal half down."""
    row = by_hand(page.notes("fig", DO, .5), 3)
    return fx(p.on(s, "piano_felt", [(b, q, m, 9 if b == s.total - 1 else max(d, 1.1), v * .82) for b, q, m, d, v in row], 3), bell(330, -4, .7), shelf(5200, 2))


def wood():
    """The same notes on rosewood, softly: what gives the figure a front."""
    return p.on(s, "marimba", by_hand([(b, q, m, .5, v * .75) for b, q, m, d, v in page.notes("fig", DO, .5) if s.section(b)[0] not in ("open", "under", "end") or v > .9], 5), 5)


def pluck():
    """The same notes again, from a machine whose filter is the light. Its repeats go from side to side, a dotted eighth apart."""
    row = page.notes("fig", DO, .5)
    row = sorted(row + [(b, q, m + 12, d, v * .8) for b, q, m, d, v in row if s.S("big", 8) <= b < s.S("end")])  # and an octave over itself, the second time round in the morning
    y = p.on(s, "synth", by_hand([(b, q, m, .3, v) for b, q, m, d, v in row], 7, .002, .04), 7, patch="pluck", knob=LIGHT, res=.18, drive=.5, env=2.6, detune=8)
    return y + 1.1 * echo(y, s.long(0, 0, .75), again=.58, level=-6, dark=3600)


def thumb():
    """In the gaps, on the right."""
    return lowpass(p.side(p.on(s, "kalimba", by_hand([(b, q, m, .6, v) for b, q, m, d, v in page.notes("thumb", DO + 12, .42)], 9), 9, wood=.6), .55), 4200)


def gtr():
    """A guitarist with the side of a hand on the strings, twice, one each side."""
    def one(seed):
        return p.on(s, "electric_guitar", [(*r, "palm") for r in by_hand([(b, q, m, .45, v) for b, q, m, d, v in page.notes("gtr", DO, .5)], seed, .006, .09)], seed, drive=5, cab="warm", touch="soft", bite=.15, push=1).mean(1, keepdims=True) * np.ones((1, 2), "f")
    return fx(p.side(one(11), -.75) + p.side(one(12), .75), bell(320, -2), shelf(3500, 2))


# what drops and rises in the light

def runs():
    """Four quick notes together, now and then: falling while it is dark, climbing afterwards. A kalimba begins them and a celesta lets them go."""
    row = by_hand([(b, q, m, 1.4, v * (.7 + .1 * (i % 4))) for i, (b, q, m, d, v) in enumerate(page.notes("runs", DO + 24, .5))], 13, .003, .08)
    y = .8 * p.on(s, "celesta", row, 13) + p.on(s, "synth", [(b, q, m, .25, v) for b, q, m, d, v in row], 14, patch="glass", voices=8, knob=LIGHT, cutoff=1700, amp=(.004, .5, .2, .5))
    y = y + .9 * echo(y, s.long(0, 0, .75), again=.62, level=-5, dark=5200, low=500)
    return y + .8 * room(highpass(y, 500), 3.4, 1.25, 7000)


# what they stand on

def pulse():
    """Eighths, low, on the root an octave over the sub: a string under a palm, made by a machine that opens with everything else."""
    play = page.bass("pulse")
    rows = by_hand([(b, q, m + 12, d * .8, v) for b in range(s.total) for q, m, d, v in play(b)], 15, .0025, .05)
    return p.on(s, "synth", rows, 15, patch="sequence", knob=[(t, .30 + .8 * (k - .3)) for t, k in LIGHT], res=.25, drive=.5, env=2.2, cutoff=360, warm=.2)


def reeds():
    """Two clarinets saying one chord in eighths for as long as a breath lasts, coming up and going away."""
    row = [(e.bar, e.beat, e.hard or .4) for e in page.events("reeds")]
    out = 0
    for k, (which, where) in enumerate(((1, -.6), (2, .6))):
        notes = by_hand([(b, q, sorted(s.chord(b)[1])[which], .36, .2 + .6 * v) for b, q, v in row], 17 + k, .006, .08)
        y = p.on(s, "clarinet", notes, 17 + k, soft=1.0)
        g = np.ones(s.N, "f")
        t = [s.at(b, q) for b, q, _ in row]
        g = np.interp(np.arange(s.N) / 48000, t, [v for *_, v in row]).astype("f")
        out = out + p.side((y * (g[:, None] ** 1.1)).mean(1, keepdims=True) * np.ones((1, 2), "f"), where)
    return lowpass(out, 3600)


def held(name):
    return [(e.bar, e.beat, e.beats, e.hard or .5) for e in page.events(name)]


def sub():
    """Very deep and slow. Its warmth is what a small speaker hears of it."""
    play = page.bass("sub")
    y = p.on(s, "synth", [(b, q, m, d, .8) for b in range(s.total) for q, m, d, v in play(b)], 19, patch="sub", fall=(0, .02), amp=(.05, 3, .9, .3), glide=.09, warm=.5)
    return p.both(y.mean(1)) if y.ndim > 1 else p.both(y)


def root():
    """An open piano's lowest octave when the ground moves."""
    play = page.bass("root")
    return p.on(s, "piano_open", [(b, q, m + o + 12 * (m < 33), 9 if b == s.total - 1 else d, v) for b in range(s.total) for q, m, d, _ in play(b) for o, v in ((0, .5), (12, .42))], 21)


def glow():
    """A machine's warm chord and two takes of tape strings, wide. It is the colour of the wall."""
    row = [(b, q, m, d * 1.02, .5) for b, q, d, _ in held("glow") for m in s.chord(b)[1]]
    a = p.on(s, "synth", row, 23, patch="warm", knob=[(t, k + .06) for t, k in LIGHT], amp=(.5, 2, .9, 1.4), filt=(.9, 2, .8, 1.2))
    b = p.on(s, "tape_strings", [r for r in row if r[2] >= 58], 24, wide=1.0)
    return fx(highpass(a * .1 / (a.std() + 1e-9) + .55 * b * .1 / (b.std() + 1e-9), 160), bell(340, -4, .7))


def thread():
    """One high note that hardly moves."""
    rows = [(b, q, m, d, .45) for b, q, m, d, v in page.notes("thread", DO + 24, .45)]
    y = p.on(s, "synth", rows, 25, patch="glass", amp=(.8, 2, .9, 1.6), filt=(.8, 2, .8, 1), cutoff=900, knob=LIGHT, shake=(4, 4.6, .6)) + .8 * p.on(s, "tape_flutes", [r for r in rows], 26, wide=1.0)
    return y + .6 * room(y, 3, 1.2, 6000)


def keys():
    """The tune in octaves on an open piano: morning only."""
    row = page.notes("keys", DO + 12, .62)
    return p.piano(s, [(b, q, m + o, max(d, .8), v * g) for b, q, m, d, v in row for o, g in ((0, 1), (-12, .8))], 27, name="piano_open")


def cello():
    return p.bowed(s, [(b, q, n, d, -30 + 20 * (v - .6)) for b, q, n, d, v in page.notes("cello", DO - 12)], high=2300, grow=.8)


def drums():
    """Soft feet and hands. Nobody hits anything hard until morning."""
    return p.drums(s, page.drums(), kit="live", loose=.3, ghosts=0, room=.5, weight=8, beater=0, cloth=.9, tone=165)


PLAYERS = dict(fig=fig, wood=wood, pluck=pluck, thumb=thumb, gtr=gtr, runs=runs, pulse=pulse, reeds=reeds, sub=sub, root=root, glow=glow, thread=thread, keys=keys, cello=cello, drums=drums)
