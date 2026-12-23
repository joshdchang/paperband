"""A pedal steel: ten strings on a plank, metal picks on the fingers, a heavy bar that touches them and never presses them down, pedals that pull one string while its neighbours stay, a foot on the
volume, a clean bright amplifier with a spring in it.

    y = pedalsteel.play(n, strings, seed)        strings: one list for each string that sounds, of picks [(seconds, [(seconds in, midi) ..], seconds long, how hard 0-1)]
                                                  a path with one point is held; every further point is where the string is pulled to, and that is when it sets off

What makes it that and nothing else, and what each is here:
picks      metal on wound steel: a hard bright start that the foot hides half of. Hide all of it and people hear a horn or a bow
strings    every overtone rings by itself, the high ones shorter, each a pair a hair apart so that it breathes. Picked a hand from the bridge, heard two fingers from the bridge
bar        one bar: all strings rock together, slowly at first and only once the note has arrived. Pulls take a quarter of a second and are not straight
foot       gives back what the string loses, so a note stands still or grows
spring     high tones come back later than low ones, over and over: the drip"""
from functools import lru_cache

import numpy as np
from numba import njit
from scipy.signal import oaconvolve

from ... import SR, ledger
from ...sound import band, bell, both, comp, fx, room, shelf
from .. import instrument

SCALE, PICK, COIL, STEP = .61, .125, .034, 64  # metres: string, picking hand, pickup; and how often the hands are looked at
OPEN = (47, 50, 52, 54, 56, 59, 64, 68, 63, 66)  # E9, low to high: B D E F# G# B E G# D# F#


@njit(cache=True, fastmath=True)
def ring(f, a, die, wob, stiff, phase, coil):
    """f: Hz every STEP samples. a, wob, phase: (partials, 2). die: 1/seconds for each partial.
    coil: how far along what is left of the string the pickup is, every STEP samples: it moves when the bar does, so every overtone gets louder or softer on the way. (samples,)"""
    n = (len(f) - 1) * STEP
    out = np.zeros(n, np.float32)
    for k in range(a.shape[0]):
        r = (k + 1) * np.sqrt(1 + stiff * (k + 1) ** 2)
        for e in range(2):
            ph, g, fall = phase[k, e], a[k, e], np.exp(-die[k, e] / SR)
            seen = abs(np.sin(np.pi * (k + 1) * coil[0])) + .04
            for j in range(len(f) - 1):
                w0, w1 = f[j] * r * (1 + wob[k, e]), f[j + 1] * r * (1 + wob[k, e])
                if w0 > 11000:
                    ph += 2 * np.pi * (w0 + w1) / 2 * STEP / SR
                    g *= fall ** STEP
                    continue
                s0, s1 = seen, abs(np.sin(np.pi * (k + 1) * coil[j + 1])) + .04
                seen = s1
                for i in range(STEP):
                    ph += 2 * np.pi * (w0 + (w1 - w0) * i / STEP) / SR
                    out[j * STEP + i] += g * (s0 + (s1 - s0) * i / STEP) * np.sin(ph)
                    g *= fall
            if ph > 1e9:
                return out
    return out


def pulled(path, long, slow):
    """Where a string is, every STEP samples: it sets off at each point and gets there in slow seconds times how far it goes, quickest in the middle, with a little left to do at the end."""
    t = np.arange(round(long * SR / STEP) + 2) * STEP / SR
    y = np.full(len(t), float(path[0][1]))
    for (_, a), (u, b) in zip(path, path[1:]):
        w = slow * (.55 + .15 * abs(b - a))
        x = np.clip((t - u) / w, 0, 1)
        y += (b - a) * (.93 * x ** 2 * (3 - 2 * x) + .07 * (1 - np.exp(-np.maximum(0, t - u) / (w * 1.2))))
    return t, y


@lru_cache(None)
def spring(seconds=2.4, seed=5):
    """Two springs in a tank, (samples, 2), each of its own length. A turn of the spring takes 60-80 ms, and longer the higher the tone."""
    n = 1 << 18
    f = np.fft.rfftfreq(n, 1 / SR)
    out = []
    for turn, bendy, phase in ((.0665, .052, .3), (.0785, .047, 1.1)):
        H = np.zeros(len(f), complex)
        for k in range(1, 26):
            late = (k - .5) * turn * f + (k - .5) * bendy * f * (f / 4300) ** 2 / 3  # the whole of the delay so far, in turns
            H += .80 ** (k - 1) * np.exp(-2j * np.pi * late + 1j * phase * k) * np.exp(-(f / (3900 - 60 * k)) ** 6)
        out.append(np.fft.irfft(H * np.clip(f / 160, 0, 1) ** 1.5, n)[: round(seconds * SR)])
    y = np.stack(out, 1)
    y *= np.clip((seconds - np.arange(len(y)) / SR) / .4, 0, 1)[:, None]
    m = np.array([[.8, .45], [.45, .8]])
    return (y @ m / np.sqrt((y ** 2).sum(0).mean())).astype("f")


def foot(y, hold, hide, grow):
    """A hand's worth of volume pedal: it is part way up when the string is picked, and follows it down."""
    e = np.sqrt(np.convolve(y ** 2, np.ones(1921) / 1921, "same") + 1e-12)
    u = np.arange(len(y)) / SR
    top = e[round(.03 * SR): round(.12 * SR)].max() if len(y) > SR // 5 else e.max()
    back = np.minimum(top / np.maximum(e, 1e-9), 10 ** (hold / 20))
    back = np.where(u < .1, np.minimum(back, 1.0), back)
    return y * back ** .85 * (1 - hide * np.exp(-u / .075)) * (1 + grow * np.clip(u / 1.1, 0, 1))


def play(n, strings, seed=0, who="steel", rock=.2, speed=5.1, slow=.34, hold=15.0, hide=.8, grow=.6, bright=1.0, click=1.0, drive=.35, wet=.8, far=.25, echo=None):
    """rock: semitones the bar rolls each way when a note has settled. slow: seconds a pull takes, about. hold: dB the foot has to give. hide: how much of the pick it covers, 0-1. bright: the picks.
    drive: how hard the amplifier is pushed. wet: the spring. far: the room it stands in. echo: (seconds, how loud), once or twice behind the player."""
    rng = np.random.default_rng(seed)
    t = np.arange(n // STEP + 4) * STEP / SR
    turn = np.cumsum(speed * (1 + .09 * np.interp(t, np.arange(0, t[-1] + 1, .5), rng.standard_normal(len(np.arange(0, t[-1] + 1, .5)))))) * STEP / SR
    bar = np.sin(2 * np.pi * turn)  # one bar for all of them
    lean = np.interp(t, np.arange(0, t[-1] + 1, .4), rng.normal(0, .025, len(np.arange(0, t[-1] + 1, .4))))
    dry = np.zeros(n, "f")
    for row in strings:
        row = sorted(row, key=lambda r: r[0])
        for j, (at, path, long, hard) in enumerate(row):
            stop = min(at + long, row[j + 1][0] - .012 if j + 1 < len(row) else 1e9)
            long = stop - at
            if long < .05 or at < 0 or at + long + .2 > n / SR:
                continue
            for (u, m), (w, _) in zip(path, [*path[1:], (long, 0)]):
                ledger.note(who, at + u, m, min(w, long) - u)
            u, note = pulled(path, long + .15, slow)
            still = np.exp(-np.abs(np.gradient(note, u)) / 2.5)
            still = np.convolve(np.pad(still, 90, "edge"), np.ones(181) / 181, "same")[90:-90]
            i = np.minimum(round(at * SR / STEP) + np.arange(len(u)), len(bar) - 1)
            come = np.clip((u - .28) / .6, 0, 1)
            note = note + rock * bar[i] * still ** 2 * come + lean[i]
            f = 440 * 2 ** ((note - 69) / 12)
            open_ = max((o for o in OPEN if o <= min(m for _, m in path) - 3), default=47)
            cut = 2 ** (-(note[0] - open_) / 12)  # how much of the string is left in front of the bar
            top = min(48, int(10500 / f.min()))
            k = np.arange(1, top + 1)
            hz = k * f[0]
            a = np.sin(np.pi * k * min(.49, PICK * rng.uniform(.9, 1.12) / SCALE / cut)) / k ** .92
            a *= (1 + (hz / (bright * (1500 + 3300 * hard))) ** 2) ** -.8
            pair = np.stack([a, a * rng.uniform(.3, .75, top)], 1) * rng.choice([-1, 1], (top, 1))
            die = .32 + .00042 * hz + 5e-8 * hz ** 2
            coil = np.minimum(.49, COIL / SCALE * 2 ** ((note - open_) / 12))
            y = ring(f, pair, np.stack([die, die * 1.7], 1), np.stack([0 * k, rng.normal(0, .0006, top)], 1), 2.2e-5, np.zeros((top, 2)), coil)
            y = y / (np.abs(y[: SR // 4]).max() + 1e-9)
            m = round(.012 * SR)  # the pick leaves the last string and lands on this one
            tick = band(rng.standard_normal(m).astype("f"), 1800, 6500) * np.exp(-np.arange(m) / (.0016 * SR))
            y[:m] += .16 * click * hard * tick
            y = foot(y, hold, hide * (1.15 - .4 * hard), grow)
            q = np.arange(len(y)) / SR
            y *= np.clip(q / .0012, 0, 1) * np.clip((long - q) / .07, 0, 1) ** 1.5
            slide = np.interp(q, u, np.minimum(np.abs(np.gradient(note, u)) / 14, 1) * (1 - come * .3))
            y += .006 * slide * band(rng.standard_normal(len(y)).astype("f"), 1200, 4200)
            o = round(at * SR)
            dry[o: o + len(y)] += (y * (.3 + .7 * hard)).astype("f")[: n - o]
    push = 10 ** (drive * 12 / 20)
    x = dry * .32
    x = fx(both(x), bell(420, -3, .6), shelf(1700, 3.5))[:, 0]  # an amplifier with its middle scooped and its treble up
    x = (np.tanh(push * x + .06) - np.tanh(.06)) / push
    x = band(x, 85, 5600, 2)
    x = fx(both(x.astype("f")), bell(1500, -2.5, .8), bell(3400, 1, .8), comp(-22, 2, 12, 180))
    if echo:
        for r, side in ((1, .35), (2, -.35)):
            d = round(echo[0] * r * SR)
            x[d:] += band(x[:-d] if r == 1 else x[:-d], 250, 3400 / r) * echo[1] ** r * np.sqrt([1 - side, 1 + side]).astype("f")
    s = spring()
    tank = np.stack([oaconvolve(x[:, e], s[:, e])[:n] for e in (0, 1)], 1).astype("f")
    tank *= np.sqrt((x ** 2).mean() / ((tank ** 2).mean() + 1e-12))
    y = x + wet * tank
    return (y + far * room(y, 2.4, 1.1, 4500)).astype("f")


@instrument("pedal_steel", 47, 88, ways=("pull",))
def picked(notes, seconds, seed=0, rock=.2, slow=.34, hide=.8, bright=1.0, drive=.35, wet=.8, far=.25):
    """Ten strings under one bar, a pedal for some of them. "pull": a string that is sounding is pulled there without being picked again, the nearest one. rock: semitones the bar rolls when a note
    has settled. slow: seconds a pull takes. hide: how much of the pick the foot covers. wet: the spring. far: the room."""
    strings = [[] for _ in OPEN]
    for at, key, long, hard, how in sorted(notes):
        ringing = [row for row in strings if row and row[-1][0] + row[-1][2] > at - .05]
        if how and ringing:
            last = min((row[-1] for row in ringing), key=lambda p: abs(p[1][-1][1] - key))
            last[1].append((at - last[0], key))
            last[2] = at + long - last[0]
            continue
        free = [row for row in strings if row not in ringing] or [min(strings, key=lambda row: row[-1][0])]
        free[0].append([at, [(0, key)], long, hard])
    n = round(seconds * SR)
    return play(n + SR // 2, strings, seed, rock=rock, slow=slow, hide=hide, bright=bright, drive=drive, wet=wet, far=far)[:n]
