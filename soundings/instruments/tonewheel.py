"""A Hammond organ and the cabinet with the turning horn, made from how they are built.

Ninety-one steel wheels turn at speeds set by gears, so nothing is exactly in tune and nothing ever drifts. A key closes nine contacts, never quite together (that is the click), each to a wheel; nine drawbars say
how loud each of the nine is. Wheels leak into their neighbours. Then a valve, driven by the foot on the swell pedal, and a cabinet: over 800 Hz a horn that turns, under it a drum that turns the other way. What comes past
you changes pitch, loudness and brightness at once, and the wooden box answers. The horn gets up to speed in a second, the drum takes five: that climb is what an organist plays with.

    instruments.play("organ", notes, seconds)                                      the foot leans into every chord, and the horn is let go where one is held
    instruments.play("organ", notes, seconds, stops="868000000", turn=[(0, "slow"), (12, "fast")], swell=[(0, .3), (12, 1)])

There is no touch on an organ: how hard a note is only tells the foot what to do."""
import numpy as np
from numba import njit

from .. import SR
from ..sound import add, between, db, fade, highpass, lowpass, room
from . import instrument
from .playing import FULL, RANGE, STEP, chords, drawn, grid, leaned, smooth
from .sings import sings
from .synth import warm

# teeth on the driving and driven gears of each of the twelve semitones (C to B), for a shaft at 20 turns a second
GEARS = [(85, 104), (71, 82), (67, 73), (105, 108), (103, 100), (84, 77), (74, 64), (98, 80), (96, 74), (88, 64), (67, 46), (108, 70)]
BARS = (-12, 7, 0, 12, 19, 24, 28, 31, 36)  # semitones from the key: 16' 5 1/3' 8' 4' 2 2/3' 2' 1 3/5' 1 1/3' 1'
SPEED = dict(slow=(.80, .67), fast=(6.75, 5.75), still=(0.0, 0.0))  # turns a second: horn, drum
ROOMY = "868400000"


def wheels():
    """Hz of each of the 91, the lowest being the C that sounds at midi 24."""
    out = []
    for w in range(91):
        octave, semi = divmod(w, 12)
        a, b = GEARS[semi] if octave < 7 else GEARS[(semi + 5) % 12]  # the top seven have 192 teeth on the gears of the F above
        out.append(20 * a / b * (2 ** (octave + 1) if octave < 7 else 192))
    return np.array(out)


def wheel(midi):
    """Which wheel sounds this note; past either end the organ folds back by octaves, and so do we."""
    w = int(round(midi)) - 24
    while w < 0:
        w += 12
    while w > 90:
        w -= 12
    return w


def drawbars(stops, n):
    """How loud each of the nine is, 0-1: a number, or n of them where a hand pulls the bars out as it plays."""
    loud = lambda s: np.array([db(-3.0 * (8 - int(c))) if c != "0" else 0.0 for c in s])
    if isinstance(stops, str):
        return loud(stops)
    when, how = [], []
    for i, (at, s) in enumerate(sorted(stops)):
        if i:  # it takes a hand most of a second to draw them
            when, how = when + [at - .35], how + [how[-1]]
        when, how = when + [at + (.35 if i else 0)], how + [loud(s)]
    u = np.arange(n) / SR
    return [np.interp(u, when, [h[k] for h in how]) for k in range(9)]


def smear(at, chord, long=.45, down=17):
    """The flat of the hand drawn up the keys into a chord that begins at `at`: [(when, midi, seconds, how hard)], white keys only."""
    top = max(m for m in chord)
    keys = [m for m in range(top - down, top) if m % 12 in (0, 2, 4, 5, 7, 9, 11)]
    return [(at - long * (1 - (i / len(keys)) ** .8), m, .11, .7) for i, m in enumerate(keys)]


def keyed(notes, n, stops, rng, click, perc):
    """How loud each wheel is, summed over keys and drawbars, as sound: one phase for each wheel all song long, as they never stop turning."""
    hz, out = wheels(), np.zeros(n, "d")
    phase, t0 = rng.uniform(0, 2 * np.pi, 91), 0
    bars = [(b, g) for b, g in zip(BARS, drawbars(stops, n)) if np.max(g) > 0]
    ends = [(when, when + long) for when, _, long, _ in notes]
    for i, (when, midi, long, _) in enumerate(notes):
        a = int(when * SR)
        m = min(n - a, int((long + .03) * SR))
        if m < 200:
            continue
        t = np.arange(a, a + m) / SR
        for b, g in bars:
            w = wheel(midi + b)
            on, off = max(0, rng.normal(.004, .0025)), long + max(0, rng.normal(.004, .003))  # each contact when it is reached
            env = np.zeros(m)
            i0, i1 = int(on * SR), min(m, int(off * SR))
            env[i0:i1] = 1
            k = int(SR * rng.uniform(.0004, .0016) / click)
            env = np.convolve(env, np.ones(k) / k, "same") if k > 1 else env
            bounce = int(.0015 * SR)
            if rng.uniform() < .5 * click:
                env[i0 + bounce: i0 + 2 * bounce] *= rng.uniform(.2, .8)
            y = np.sin(2 * np.pi * hz[w] * t + phase[w])
            if hz[w] < 90:  # the lowest wheels are nearly square
                y = y + .22 * np.sin(3 * (2 * np.pi * hz[w] * t + phase[w])) + .08 * np.sin(5 * (2 * np.pi * hz[w] * t + phase[w]))
            y += .012 * np.sin(2 * np.pi * hz[max(0, w - 1)] * t + phase[max(0, w - 1)]) + .012 * np.sin(2 * np.pi * hz[min(90, w + 1)] * t + phase[min(90, w + 1)])
            out[a: a + m] += (g[a: a + m] if np.ndim(g) else g) * env * y
        if perc and not any(x < when - .03 and z > when + .01 for x, z in ends):  # only when nothing else is held down
            w = wheel(midi + (12 if perc == 2 else 19))
            u = np.arange(m) / SR
            out[a: a + m] += .9 * np.exp(-u / .22) * np.minimum(1, u / .001) * np.sin(2 * np.pi * hz[w] * t + phase[w])
    return out


@njit(cache=True)
def _read(x, at):
    out = np.zeros(len(at))
    for i in range(len(at)):
        p = i - at[i]
        k = int(np.floor(p))
        if 1 <= k < len(x) - 2:
            f = p - k
            a, b, c, d = x[k - 1], x[k], x[k + 1], x[k + 2]
            out[i] = b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))
    return out


def scanner(y, much):
    """The organ's own vibrato and chorus: a line of coils read back and forth 6.9 times a second, with the note beside it."""
    t = np.arange(len(y)) / SR
    return y if not much else .75 * (y + _read(y, (.55 + .5 * np.sin(2 * np.pi * 6.87 * t)) * much * SR / 1000))


def turning(turn, n, which):
    """Where the horn (0) or the drum (1) is pointing, in turns, for somebody's hand on the switch. turn: [(second, slow, fast or still)]."""
    up, down = ((.85, 1.2), (4.2, 3.5))[which]
    t = np.arange(n // STEP + 3) * STEP / SR
    want = np.zeros(len(t))
    for a, way in sorted(turn):
        want[t >= a] = SPEED[way][which]
    v, now = np.zeros(len(t)), want[0]
    for i in range(len(t)):
        now += (want[i] - now) * (1 - np.exp(-STEP / SR / ((up if want[i] > now else down) / 2.2)))
        v[i] = now
    return smooth(np.cumsum(v) * STEP / SR, n)[:, 0].astype("d")


def cabinet(y, turn, seed=0, apart=1.0):
    """What two microphones hear, a yard from the box, one to each side."""
    rng, n = np.random.default_rng([seed, 41]), len(y)
    low, high = between(y, None, 800, 4).astype("d"), between(y, 800, None, 4).astype("d")
    horn, drum = turning(turn, n, 0) + rng.uniform(), turning(turn, n, 1) + rng.uniform()
    out = np.zeros((n, 2))
    away = between(high, None, 2300, 1).astype("d")  # the horn turned away from you is a dull horn
    for ear, side in enumerate((-1, 1)):
        for bounce, (late, g, about) in enumerate(((0, 1.0, 0), (2.9, .24, .5), (4.7, .15, .27), (7.3, .1, .73))):  # straight, then off the inside of the box
            where = 2 * np.pi * (horn + about + side * .21 * apart)
            facing = .5 + .5 * np.cos(where)
            at = (1.2 + late - .19 / .343 * np.cos(where)) * SR / 1000  # its mouth is 19 cm from the middle
            near = _read(high, at)
            dull = _read(away, at)
            out[:, ear] += g * ((.45 + .55 * facing) * near * (.35 + .65 * facing) + (1 - facing) * .45 * dull)  # turned away it is duller more than it is quieter: deeper than this, chords were "an engine"
        where = -2 * np.pi * (drum + side * .19 * apart)
        out[:, ear] += (.86 + .14 * np.cos(where)) * _read(low, (1.4 - .12 / .343 * np.cos(where)) * SR / 1000)
    return out.astype("f")


def lets_go(notes, seconds):
    """What an organist does with the switch when nobody says: slow, and up to speed under a chord that is held, back again when it is left."""
    out = [(0.0, "slow")]
    for a, z, _, _ in chords(notes):
        if z - a > 1.6 and out[-1][1] == "slow":
            out.append((a + .35 * (z - a), "fast"))
        elif z - a < 1.0 and out[-1][1] == "fast":
            out.append((a, "slow"))
    return out


@instrument("organ", 36, 96)
def play(notes, seconds, seed=0, stops=ROOMY, turn=None, swell=None, drive=.35, click=1.0, perc=0, shiver=0.0, near=.12, apart=1.0):
    """A tonewheel organ through a cabinet whose horn turns. stops: the nine drawbars, 0-8, or [(second, drawbars), ..] for a hand that pulls more of them as it goes. turn: [(second, "slow" or "fast" or "still")], a hand on the switch. swell: [(second, 0-1)], the foot.
    drive: how hard the valve is pushed when the foot is down. click: the contacts. perc: 2 or 3 for that harmonic struck on every note begun afresh. shiver: the organ's own chorus, 0-1. apart: how far apart the two microphones are heard; over 1, wider than the cabinet. smear() is the hand sliding up into a chord."""
    rng, n = np.random.default_rng(seed), round(seconds * SR)
    t = grid(seconds)
    foot = drawn(swell, t) if swell else leaned(notes, t, rng, start=.7, end=.8)
    hands, late = [], 0.0
    for a, z, v, chord in chords(notes):  # fingers of one hand, not one switch
        late = .7 * late + rng.normal(0, .004)
        hands += [(max(0, when + late + rng.normal(0, .005)), midi, long, x) for when, midi, long, x in chord]
    y = keyed(hands, n, stops, rng, click, perc)
    y = scanner(y, shiver)
    one = np.sqrt((drawbars(stops if isinstance(stops, str) else sorted(stops)[0][1], 1) ** 2).sum() / 2)
    push = smooth(10 ** (RANGE * .75 * np.log10(np.maximum(foot, .02)) / 20), n)[:, 0]
    y = y / one * push
    y = between(y, None, 6500, 1) * .7 + y * .3  # the pedal and the valve before it lose the top
    k = .1 + .8 * drive  # four keys come to it at once: pushed harder they are a distorted guitar
    y = (np.tanh(k * y + .1) - np.tanh(.1)) / k
    y = highpass(y, 32)
    x = cabinet(y, turn or lets_go(notes, seconds), seed)
    x = (1 - apart) * x.mean(1, keepdims=True) + apart * x
    x = lowpass(warm(np.pad(x, ((SR // 2, 0), (0, 0))), .1)[SR // 2:], 6800, 2)
    # FULL is one key as hard as it goes
    return fade((x * np.float32(db(FULL) * 1.25) + near * room(x * np.float32(db(FULL) * 1.25), .6, .4, 4200)).astype("f"), .002, .02)


@sings("organ", up=12)
def singing(lines, seconds, seed=0, stops="828000000", turn=None, drive=1.0, perc=0, apart=.45, **how):
    """A tune on it, one finger at a time: the words are in the foot and in which notes are joined; the horn is let go on the long ones."""
    from .breathing import performed
    from ..voice.throat import RATE
    rng, notes, hand = np.random.default_rng([seed, 2]), [], [(0.0, "slow")]
    for line in lines:
        for i, w in enumerate(line):
            after = line[i + 1] if i + 1 < len(line) else None
            until = w.at + w.long * (1 if after or w.long < .6 else .87) + (.03 if after and (after.more or after.shut > .55) else -.05 if after else 0)
            notes.append((w.at + rng.normal(0, .004), w.key, max(.08, until - w.at), 1.0))
            if w.long > 1.0 and w.lean and after:
                hand += [(w.at + .25 * w.long, "fast"), (w.at + w.long + min(.5, w.rest), "slow")]
    b = performed(lines, seconds, seed)
    foot = np.clip(b.force, 0, 1.1) * float(np.median([w.hard for line in lines for w in line])) * 1.2
    foot, u, before = np.maximum(.5 * foot.max(), foot), np.arange(len(foot)) / RATE, set()
    for line in lines:  # what a foot can say: less for a line that begins as another did, a held note that is left, small words under the breath
        opening, last = tuple(w.key for w in line[:3]), line[-1]
        for w in line:
            if not w.lean and w.long < .4:
                foot = foot * np.interp(u, [w.at - .04, w.at + .01, w.at + w.long - .02, w.at + w.long + .04], [1, .66, .66, 1], 1, 1)
        if opening in before and len(line) > 3:
            foot = foot * np.interp(u, [line[0].at - .1, line[0].at, line[2].at, line[2].at + .3], [1, .6, .7, 1], 1, 1)
        before.add(opening)
        if last.long > .6:
            foot = foot * np.interp(u, [last.at + .3 * last.long, last.at + .85 * last.long, last.at + last.long + .1], [1, .2, 1], 1, 1)
    swell = list(zip(u[::8], foot[::8]))
    return play(notes, seconds, seed, stops=stops, turn=turn or hand, swell=swell, drive=drive, perc=perc, apart=apart, **how)
