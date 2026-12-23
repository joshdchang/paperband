"""An electric guitar up to its socket: the string engine of flattop.py on a plank, what the magnets see of it, and the hands. What comes out goes into electric.amp().

    di = played(n, notes, seed)     # notes: [(seconds, midi, seconds long, how hard 0-1, string 0-5 low to high, how)]

how     "pick" a pick or a nail, "flesh" a fingertip, "tap" a finger coming down on the fret so hard that it sounds, "pull" one leaving a string and plucking it as it goes, "slide" the
        finger that is there already going to this note without letting up.
midi    may be a path, [(seconds in, midi), ...], and then the finger pushes the string there from the first of them.
palm    a seventh number if you want it, 0-1: how much of the hand lies on the strings at the bridge while the note sounds.

A pickup at x from the bridge sees the string move there: the wave on its way in less the same one on its way out. That one difference makes a neck pickup round, a bridge pickup thin and two of them
hollow. What makes it sound played is the rest: a hand can't hold what it can't reach, so notes end when the hand has to leave them, and no two are alike. Four guitarists alone on three records
(American twinkle: tapped, picked and slid) were 2 to 7 dB from one note to the next where a careful page is under 1, and every note began with a small thump of the finger on the wood."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace

import numpy as np
from scipy import signal

from . import STANDARD
from ... import SR
from ...sound import filtered_noise
from .hand import Hand, Planned
from .flattop import STEEL, Touch, bend, left

SCALE, STEP = .648, 96
KNOCK = .3  # a finger knocks no louder than this against its own note; without it the soft high notes were all wood, "a recurring little plunk"
OPEN = (41, 45, 48, 55, 60, 64)  # F A C G C E
# Light nickel strings, and nothing takes their movement away but themselves and the finger that holds them.
PLANK = replace(STEEL, mass=tuple(m * SCALE * 1e-3 for m in (6.4, 4.2, 2.5, 1.55, .62, .40)), stiff=(5e-5, 4.2e-5, 3.4e-5, 6e-5, 3e-5, 1.8e-5),
                loss=((.45, .9, 1.5),) * 3 + ((.5, .6, 1.45), (.55, .55, 1.4), (.6, .55, 1.3)), drain=())
# (metres from the bridge, how wide a piece of string it sees): one coil sees 8 mm, two side by side 26
PICKUPS = dict(bridge=((.041, .008),), middle=((.095, .008),), neck=((.158, .009),), both=((.041, .008), (.158, .009)), humbucker=((.048, .026),), warm=((.15, .026),))


def seen(force, open_, where, blend=.5):
    """The voltage. force: (n, 3), out of the body, along it, and lengthways."""
    x = force[:, 0] + .22 * force[:, 1]
    speed = 2 * SCALE * 440 * 2 ** ((open_ - 69) / 12)  # of the wave, metres a second
    size = 512
    f = np.fft.rfftfreq(size, 1 / SR)
    h = 0
    for (at, wide), much in zip(where, (1,) if len(where) == 1 else (1 - blend, blend)):
        h = h + much * 2j * np.sin(2 * np.pi * f * at / speed) * np.sinc(f * wide / speed)
    ir = np.roll(np.fft.irfft(h), size // 2)
    return signal.oaconvolve(x, ir)[size // 2:size // 2 + len(x)].astype("f")


def coil(x, hz=3900, q=1.9):
    """The coil and the cable: a small peak and nothing over it."""
    w = 2 * np.pi * hz
    b, a = signal.bilinear([w * w], [1, w / q, w * w], SR)
    return signal.lfilter(b, a, x).astype("f")


@dataclass(frozen=True)
class Struck:
    """One note as the hand makes it. feel: how much harder or softer than the page it came out, and the way of playing the hand was in just then."""
    at: float
    note: int
    long: float
    hard: float
    string: int
    how: str
    palm: float
    fret: int
    feel: tuple = (1., 0.)


def reach(rows, span=5):
    """When each note stops, for notes as they are played. span: the frets a hand covers; None for one that is told by the page when to let go. A finger holds its fret until the hand has to be somewhere else; a tapping finger until it is wanted on another string; an open string until it is played again."""
    out = []
    for i, x in enumerate(rows):
        end = x.at + x.long
        for y in rows[i + 1:]:
            if y.at >= end:
                break
            if y.string == x.string:
                end = y.at
            elif span and x.fret and y.fret and (x.how == "tap") == (y.how == "tap") and (x.how == "tap" or abs(y.fret - x.fret) > span) and y.at > x.at + .02:
                end = min(end, y.at + .015)
        out.append(end)
    return out


def by_hand(notes, tuning, clock, push, rng, late):
    """The page as somebody plays it, in order: nobody aims at a grid, time drifts and is gathered in slowly. A note that moves is written into push, [semitones at each moment of the clock, for each string]."""
    out, after, off, was = [], {}, 0., 0.
    notes = sorted(notes, key=lambda r: r[0])
    for t, _, _, _, s, *_ in notes:
        after.setdefault(s, []).append(t)
    for t, m, long, v, s, how, *palm in notes:
        if t - was > .03:
            off, was = .82 * off + rng.normal(0, .57 * late), t
        t = max(.02, t + off)
        if np.ndim(m):
            at, to = np.array(m, float).T
            m = int(round(to[0]))
            until = min([t + long + .3] + [u + off - .004 for u in after[s] if u + off > t + .01][:1])  # the finger keeps pushing until the string is wanted again
            here = (clock > t - .004) & (clock < until)
            push[s] = np.zeros(len(clock)) if push[s] is None else push[s]
            push[s][here] += np.interp(clock[here] - t, at, to) - m
        out.append(Struck(t, m, long, v, s, how, palm[0] if palm else 0., m - tuning[s]))
    return out


def moods(k, rng, uneven):
    """How much harder than the page each of k notes comes out, and the hand's mood: it gets into a way of playing and out of it again."""
    arm = rng.normal(0, 1, k + 1)
    for i in range(1, len(arm)):
        arm[i] = .75 * arm[i - 1] + .66 * arm[i]
    return [(float(np.exp(uneven * (.2 * arm[i] + rng.normal(0, .24)) - (uneven * rng.uniform(.5, 1.1) if rng.random() < .07 else 0))), arm[i]) for i in range(k)]


def touched(x, t, was, short, own, uneven):
    """How the string is set going: a finger hammered on, one pulled off, one sliding, flesh or a pick."""
    much, mood = x.feel
    s, hard = x.string, x.hard * much
    bright = own.normal(0, .3) * uneven + .25 * mood
    if x.how == "tap":
        return Touch(s, t + .001, 3.3 * hard, float(short * own.uniform(.84, .94)), float(.0006 * np.exp(-bright)), .005, .4 + own.normal(0, .2), .0025, .8, .1)
    if x.how == "pull":
        return Touch(s, t + .001, 2.7 * hard, float(2 ** (-max(0, was) / 12) * own.uniform(.88, .95)), float(.00055 * np.exp(-bright)), .005, 1.0 + own.normal(0, .2), .003, .7, .15)
    if x.how == "slide":
        return Touch(s, t, .25 * hard, float(short * .9), .0009, .008, .3, .003, .1, .4)
    soft = x.how == "flesh"
    return Touch(s, t, 3.2 * hard, float(np.clip((.17 if soft else .12) + .025 * mood + own.normal(0, .02), .05, .3)), float((.0009 if soft else .0003) * np.exp(-bright - .5 * (hard - .6))),
                 .008 if soft else .0025, float((.5 if soft else .9) * own.choice((-1, 1)) + own.normal(0, .15)), float(own.uniform(.006, .02) if soft else own.uniform(.003, .009)), 1., .1 if soft else .2)


def one_string(n, mine, ends, open_, push, own, uneven, worn, kind, pickup):
    """Everything one string does, as the pickup hears it. mine: its notes. ends: when each is let go."""
    s, size, when = mine[0].string, n, float
    if push is not None:  # a string pulled tighter for a while is one that goes faster for a while: play it straight, read it at that speed, and put everything where it will be on time
        pace = np.cumsum(2 ** (np.interp(np.arange(n), np.arange(len(push)) * STEP, push) / 12))
        size, when = int(pace[-1]) + 2, lambda t: float(np.interp(t * SR, np.arange(n), pace)) / SR
    grips, touches, hits, stops = [(0., open_)], [], [], []
    for x, end, after in zip(mine, ends, [*mine[1:], None]):
        t, m, was = when(x.at), x.note, grips[-1][1]
        if x.how == "slide":
            step = 1 if m > was else -1
            steps, wide = range(was, m, step), min(.022 * abs(m - was), .16)
            for k, p in enumerate(steps):
                at = t - wide * .6 + wide * k / max(1, len(steps))
                grips.append((at, p + step))
                hits.append(at)
        else:
            grips.append((t - (0 if x.how in ("tap", "pull") else .02), m))
            if x.how in ("tap", "pull"):
                hits.append(t)
        touches.append(touched(x, t, was - open_, 2 ** (-x.fret / 12), own, uneven))
        later, stop = when(after.at) if after else 1e9, when(end)
        if x.palm:
            stops.append((t + .002, min(stop, later - .012), 11. * x.palm))
        if stop < later - .03:  # lifted, not cut: skin stays on the string a moment and takes the top first
            stops.append((stop, min(later - .012, stop + .5), own.uniform(22, 60) if x.fret else own.uniform(14, 30)))
    spans = left(0, [(t, (m,)) for t, m in grips], stops, hits, open_, size / SR)
    y = seen(bend(size, s, spans, touches, None, open_, worn, own, kind), open_, pickup[0], pickup[1])
    return y if push is None else np.interp(pace, np.arange(size), y).astype("f")


def wood(n, rows, strings, size, thump, rng, tuning):
    """What the plank hears: a finger landing, a pick going through, skin along a wound string. size: how loud all the strings are together. thump: how much of this there is against them."""
    out = np.zeros(n, "f")
    for x in rows:
        a, k = round((x.at - .0015) * SR), round(.06 * SR)
        if 0 <= a < n - k and x.how != "slide":
            u, hard = np.arange(k) / SR, x.hard * x.feel[0] * rng.uniform(.5, 1.4)
            low = np.sin(2 * np.pi * rng.uniform(85, 150) * u + rng.uniform(0, 6)) * np.exp(-u / rng.uniform(.006, .014)) * np.minimum(1, u / .001)
            top = filtered_noise(rng, k, 500, 4500) * np.exp(-u / (.0022 if x.how in ("tap", "pull") else .0012))
            knock = hard * (2.2 * low * dict(tap=1., pull=.35).get(x.how, .5) + 1.1 * top)
            over = np.sqrt(np.mean(knock[:1200] ** 2)) * size * thump / (np.sqrt(np.mean(strings[x.string][a:a + 1200] ** 2)) + 1e-9)
            out[a:a + k] += (knock * min(1., KNOCK / (over + 1e-9))).astype("f")
        if x.how == "slide" and tuning[x.string] < 58:
            k = round(.12 * SR)
            if 0 <= a - k // 2 < n - k:
                out[a - k // 2:a + k - k // 2] += (.5 * x.hard * filtered_noise(rng, k, 900, 4000) * np.sin(np.pi * np.linspace(0, 1, k)) ** 2).astype("f")
    return out


def played(n, notes, seed=0, tuning=OPEN, pickup="both", blend=.5, worn=.8, uneven=1.5, thump=1.3, late=.007, kind=PLANK, bar=None, span=5, parts=False):
    """One dry channel, or with parts one for each string. uneven: how unlike each other the notes are. thump: finger and pick on the wood. late: seconds the hand wanders from the page. bar: semitones the arm has all strings at, one value every STEP samples. span: see reach()."""
    rng, clock = np.random.default_rng(seed + 401), np.arange(n // STEP + 2) * STEP / SR
    push = [None if bar is None else np.interp(np.arange(len(clock)), np.arange(len(bar)), bar) for _ in tuning]
    rows = by_hand(notes, tuning, clock, push, rng, late)
    ends = reach(rows, span)
    rows = [replace(x, feel=q) for x, q in zip(rows, moods(len(rows), rng, uneven))]
    seeds = rng.integers(1, 2 ** 31, len(tuning))

    def one(s):
        mine = [i for i, x in enumerate(rows) if x.string == s]
        return one_string(n, [rows[i] for i in mine], [ends[i] for i in mine], tuning[s], push[s], np.random.default_rng(seeds[s]), uneven, worn, kind, (PICKUPS[pickup], blend)) if mine else np.zeros(n, "f")
    with ThreadPoolExecutor(2) as crew:
        strings = list(crew.map(one, range(len(tuning))))
    size = np.sqrt(np.mean(np.sum(strings, 0) ** 2)) + 1e-9
    noise = wood(n, rows, strings, size, thump, rng, tuning)
    noise *= size * thump
    if parts:
        return [coil(y) for y in strings], coil(noise)
    return coil(np.sum(strings, 0) + noise + size * .004 * rng.standard_normal(n).astype("f"))


def strings(notes, tuning=STANDARD, low=0):
    """Which string each note of a chord is on, low to high, one string a note: [(string, midi)]. low: the lowest fret the hand wants."""
    out, free = [], len(tuning)
    for m in sorted(notes, reverse=True):
        s = max((k for k in range(free) if m - tuning[k] >= low), default=max((k for k in range(free) if m >= tuning[k]), default=None))
        if s is not None:
            out, free = [(s, m), *out], s
    return out


def strummed(strokes, seed=0, loose=1.0):
    """A pick going across, as notes for played(). strokes: [(seconds, bar, beat, [notes low to high, one a string, None to leave it], how hard 0-1, seconds long, down?)].

    The hand is the one the acoustic strum has, learned from six guitarists: which strings a stroke misses, how it drags and hurries, how hard each string is caught, and how one stroke leans on the
    ones round it. loose: how much of its unevenness in strength."""
    rng = np.random.default_rng(seed + 57)
    strokes = sorted(strokes, key=lambda r: r[0])
    plan = [Planned(t, beat, bar, "down" if down else "up", tuple(k for k, m in enumerate(chord) if m is not None), "riff", False) for t, bar, beat, chord, _, _, down in strokes]
    return [(x.time, chord[x.string], long, float(v * 10 ** (np.clip(loose * x.level, -14, 7) / 20)), x.string, "pick")
            for (_, _, _, chord, v, long, _), hit in zip(strokes, Hand.load().perform(plan, rng)) for x in hit]
