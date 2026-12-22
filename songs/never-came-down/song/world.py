"""The playground, at the hour somebody is about to be called in. Every sound here is a recording, bent a little until it agrees with D.

place    children a long way off, and one bell
swing    the swing itself: there on D, back on A, one side each, a bar apart. A 2.4 metre chain really does take two bars at 154.
feet     the scuff each time it passes the bottom
moments  things that happen once, on the word that names them
other    the far side of the bar: the same things, inside one another"""
import numpy as np

from soundings.players.field import found
from soundings.sound import band, bell, comp, fx, put, room, shelf, silence, trim
from .score import K, SCORE

s = SCORE
SR = 48000
THERE = [(4.45, .55), (7.08, .5), (9.9, .5)]  # 765867, ringing D6
BACK = [(2.95, .5), (5.8, .5), (8.42, .5)]  # 765867, ringing near A5
GRIT = [(.06, .72), (1.22, .75), (2.42, .75), (3.64, .72), (4.88, .7), (6.02, .7), (7.18, .75), (8.42, .7)]  # 747524, the one anybody would call a swing


def far(y, size=2.2, top=3200, dry=.25):
    """Across a park: mostly what comes back off the houses."""
    return dry * band(y, 200, top) + room(band(y, 220, top), size, 1.5, top)


def squeak(side, k, back=False):
    """side 0 there, 1 back. Two swings laid together: one for the note, one for the rust."""
    a, d = (THERE, BACK)[side][k % 3]
    note = band(trim(found("765867", a, d, (-.38, 1.12)[side] + K, peak=.8), .03, .15), 500, 8000)
    a, d = GRIT[(2 * k + side) % 8]
    rust = band(trim(found("747524", a, d, (0, -1.0)[side] + K, peak=.55), .05, .2), 350, 6500)
    y = silence(max(len(note), len(rust)))
    y[: len(note)] += fx(note, bell((1190, 880)[side] * 2 ** (K / 12), 5, 5))
    y[: len(rust)] += rust
    y = y.mean(1)
    return y[::-1].copy() if back else y


def place():
    out = silence(s.N)
    kids = band(found("396118", 1.0, 29.5, rms=.1), 220, 4800)
    t = np.arange(len(kids)) / SR

    def lay(a, z, up, down, vol, skip=0.0):
        n = min(round((z - a) * SR), s.N - round(a * SR), len(kids) - round(skip * SR))
        u = np.arange(n) / SR
        e = np.clip(u / up, 0, 1) * np.clip((n / SR - u) / down, 0, 1)
        y = kids[round(skip * SR): round(skip * SR) + n] * e[:, None].astype("f")
        put(out, y + .5 * room(y, 2.4, 1.5, 3500)[:n], a, vol)
    lay(0, s.at(s.S("verse", 4)), .12, 13, -6)
    lay(s.at(s.S("verse", 11), 1), s.at(s.S("hook"), 0), .5, .12, -8, 14)
    lay(s.at(s.S("hang")), s.at(s.S("inside"), 1), .8, 1, -12, 3)
    lay(s.at(s.S("coda", 3)), s.N / SR, 2.5, 5, -12, 5)
    toll = found("846302", 4.36, 5.2, -3.06 + K, peak=.5)  # a village bell, let down until it says D
    toll = trim(toll, .01, 2.5)
    for t0, v, pan in ((s.at(s.S("inside", 1), 1), -11, -.5), (s.at(s.S("spiral", 3), 3), -9, -.4), (s.at(s.S("spiral", 4), .5), -12, .4), (s.at(s.S("end"), 1), -17, -.5)):
        put(out, far(toll), t0, v, pan)
    return out


def swing():
    out = silence(s.N)
    size = dict(open=(-9, -3), verse=(-7, -11), hook=None, ohs=(-13, -13), two=(-14, -16), pre=(-17, -14), push=(-14, -9), end=(-6, -9))
    k = 0
    for bar in range(-1, s.total):  # it is going before the song is
        name, i = s.section(max(0, bar)) if bar >= 0 else ("open", 0)
        got = size.get(name)
        if bar == s.S("verse", 12):
            v = -8  # everybody is waiting
        elif got is None:
            continue
        else:
            v = got[0] + (got[1] - got[0]) * i / max(1, s.form[name][1] - 1) + (3 if bar < 2 else 0)
        side = bar % 2
        put(out, squeak(side, k), s.at(bar) - .05, v, (-.6, .6)[side])
        k += 1
    b = s.S("hang")  # over the top: the same squeak, the wrong way round
    put(out, squeak(1, 1, True), s.at(b, 1.0), -4, .1)
    put(out, squeak(0, 2, True), s.at(b, 2.9), -2, -.1)
    put(out, squeak(0, 0), s.at(s.total, 0) - .05, -10, -.6)
    out = fx(out, shelf(2600, -5))
    return out + .22 * room(band(out, 500, 5000), 1.5, 1.2, 4000)


def scuffs():
    """Heels through gravel, one pass at a time."""
    x = found("811939", 0, 7.4, peak=.8)
    return [trim(x[round(a * SR): round(b * SR)].copy(), .05, .12) for a, b in ((.7, 1.05), (2.55, 3.0), (3.5, 3.78), (4.3, 4.65), (4.98, 5.3))]


def feet():
    out, rng, drag = silence(s.N), np.random.default_rng(4), scuffs()
    for name, bars, v0, v1 in (("open", range(6), -13, -7), ("verse", range(12), -9, -9), ("two", range(10), -11, -11), ("pre", range(5), -9, -6), ("push", range(5), -8, -4)):
        for i in bars:
            v = v0 + (v1 - v0) * i / max(1, len(bars) - 1)
            put(out, band(drag[int(rng.integers(5))], 250, 9000), s.at(s.S(name, i), 2) - .11, v, (-.3, .3)[i % 2])
    return out


def whoosh(up=0.0, long=1.0):
    y = found("841835", .02, 1.0, up, peak=.7)
    n = len(y)
    return trim(y * np.sin(np.pi * np.arange(n) / n)[:, None].astype("f") ** 1.5, .05, .1)


def musicbox(p, long=1.6):
    """A hand-cranked music box: the two recorded teeth nearest the note."""
    name, base, a = ("732943", 79.3, .15) if p < 84 else ("832392", 88.0, 3.12)
    return trim(found(name, a, min(long, 1.35), p - base, peak=.5), .002, .4)


def moments():
    out = silence(s.N)
    V, T, P, U = s.S("verse"), s.S("two"), s.S("pre"), s.S("push")
    slam = trim(found("870660", 1.92, .8, peak=.8), .004, .4)
    put(out, far(slam, 1.2, 4500, .5), s.at(V + 6), -8, .55)  # HOME: a screen door, two gardens away
    # the shoe goes up, turning over, smaller and smaller
    spin = found("719638", .05, 1.75, 0, peak=.8)
    n = len(spin)
    k = np.cumsum(np.linspace(.9, 1.9, n))
    k = k[k < n - 2]
    y = np.stack([np.interp(k, np.arange(n), c) for c in spin.T], 1).astype("f") * (np.linspace(1, .06, len(k))[:, None].astype("f") ** 1.1)
    put(out, y + .5 * room(y, 1.8, 1.4, 5000), s.at(V + 8, 1.5) - .05, -3, .35)
    # the lamp takes a moth
    put(out, trim(found("572431", .76, .3, peak=.6), .004, .1), s.at(T + 1, 2) - .01, -13, -.55)
    # a truck at the bottom of a lake, still playing the chorus
    wet = silence(round(7 * SR))
    for q, p in ((0, 74), (.5, 74), (1, 76), (1.5, 81), (3, 83), (3.5, 81), (4.5, 78)):
        put(wet, musicbox(p + K), q * s.U, 0, 0)
    t = np.arange(len(wet)) / SR
    k = np.clip(np.arange(len(wet)) + SR * (.0022 * np.sin(2 * np.pi * .9 * t) + .0009 * np.sin(2 * np.pi * 3.1 * t)), 0, len(wet) - 1)  # the water leans on it
    wet = np.stack([np.interp(k, np.arange(len(wet)), c) for c in wet.T], 1).astype("f")
    wet = band(wet, 250, 1700)
    wet = fx(wet, bell(900, 7, 1.2)) + 1.1 * room(wet, 2.0, 1.4, 1800)
    put(out, wet, s.at(T + 3, 2.5), -4, .15)
    for name, a, d, at0, v, pan in (("533147", .1, 1.1, (2, 3.4), -10, -.3), ("539823", .2, 1.2, (4, 3), -12, .4)):
        put(out, band(trim(found(name, a, d, -3, peak=.6), .03, .3), 90, 1800), s.at(T + at0[0], at0[1]), v, pan)
    # every kick and every lean goes past the ear
    for sec, first in ((P, 0), (U, 1)):
        for i in range(3):
            y = whoosh(first + i, 1)
            put(out, y, s.at(sec + 2 * i) - .42, -9 + 2 * i + 2 * first, (-.75, .75)[i % 2])
    pole = trim(found("335975", 0.03, 1.4, -.7 + K, peak=.5), .002, .6)
    put(out, pole, s.at(P + 5), -9, .1)  # the legs of the frame leave the ground
    put(out, trim(found("453757", 1.68, .4, -5, peak=.9), .004, .2), s.at(P + 5, .5), -9, .1)
    chain = trim(found("871608", 2.2, 1.7, peak=.6), .02, .5)
    put(out, chain, s.at(U + 5) - .02, -7, 0)  # and the chains go slack
    # the shoe
    end = s.at(s.total, 2.5)
    put(out, trim(found("429129", 0.012, .6, -2, peak=.95), .001, .1), end, 2, .3)
    put(out, trim(found("154366", 1.86, .3, 0, peak=.9), .002, .12), end - .003, -6, .3)
    return out


def other():
    """What is up there, and what can still be heard from it. Each one answers its own word, in the breath after it."""
    out, b = silence(s.N), s.S("inside")
    hoot = trim(found("465697", .24, .8, .6 + K, peak=.6), .03, .2)
    put(out, far(hoot, 2.4, 3500, .6), s.at(b, 17), -5, -.45)
    frog = trim(found("700367", .02, .16, .1, peak=.6), .003, .08)
    for q, v in ((25.5, -9), (26, -12), (27.5, -11)):
        put(out, frog + .8 * room(frog, 1.4, 1.2, 3000)[: len(frog)], s.at(b, q), v, .5)
    zap = trim(found("572431", .76, .3, peak=.6), .004, .1)
    put(out, zap, s.at(b, 33.5), -13, -.5)
    y = whoosh(-3, 1)  # the shoe goes by
    put(out, y, s.at(b, 41) - .3, -5, .7)
    put(out, y[::-1].copy(), s.at(b, 43) - .3, -9, -.7)
    bark = trim(found("813116", .03, .42, .1, peak=.6), .004, .15)
    for q, v in ((6, -11), (6.5, -13), (30, -14)):
        put(out, far(bark, 2.4, 2600, .15), s.at(b, q), v, .6)
    return out


PLAYERS = dict(place=place, swing=swing, feet=feet, moments=moments, other=other)
