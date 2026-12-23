"""A pedal steel: ten strings on a plank, metal picks on the fingers, a heavy bar that touches them and never presses them down, pedals that pull one string while its neighbours stay, a foot on the
volume, a clean bright amplifier with a spring in it.

    y = pedalsteel.play(n, strings, seed)        strings: one list for each string that sounds, of picks [(seconds, [(seconds in, midi) ..], seconds long, how hard 0-1)]
                                                  a path with one point is held; every further point is where the string is pulled to, and that is when it sets off

Measured on three free recordings of real ones and a record he loves, all alike and all unlike the first version of this, which was taken for a horn or a fiddle in a band:
colour     the first tone is the strongest, the sixth 20 dB under it, and next to nothing over 3500 Hz. Bright to 6000 Hz it is brass
strings    each overtone rings by itself, the high ones much shorter (10 dB a second at 400 Hz, 30 at 2000), each a pair a hair apart so that it breathes
foot       it doesn't hold a note level: half a second on it is 4 dB down. Held level it is a reed
pedal, bar a pedal pulls one string quickly while its neighbours stay, and the string keeps its colour. The bar moves them all, slower, goes a little too far and comes back, and changes how the pickup hears every overtone
hands      metal on wound steel, heard up to 7000 Hz, where the strings are not. Before a string is picked again a finger lies on it: 50 to 110 ms of hush with a touch in it. No two grips alike: how far, how fast, how soon it rocks, how hard
spring     high tones come back later than low ones, over and over: the drip"""
from functools import lru_cache

import numpy as np
from numba import njit
from scipy.signal import oaconvolve

from ... import SR, ledger
from ...sound import band, bell, both, comp, fx, room, shelf
from .. import instrument
from ..sings import sings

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


def pedalled(strings):
    """Which picks are pulled by a pedal and which are slid by the bar: a pedal moves one string while the ones picked with it stay. {(string, pick): True if a pedal}"""
    all_ = [(k, j, r) for k, row in enumerate(strings) for j, r in enumerate(sorted(row, key=lambda r: r[0]))]
    return {(k, j): any(abs(r[0] - q[0]) < .08 and len(q[1]) == 1 for i, _, q in all_ if i != k) for k, j, r in all_}


def grips(strings, rng, loose):
    """One hand after another: everything picked within 80 ms is one grip, and no two are alike. {(string, pick): how this grip is played}, with loose 0 for a machine and 1 for a player."""
    all_ = sorted((r[0], k, j) for k, row in enumerate(strings) for j, r in enumerate(sorted(row, key=lambda r: r[0])))
    out, last, now, some = {}, -1e9, None, lambda a, b: float(np.exp(loose * rng.uniform(np.log(a), np.log(b))))
    for at, k, j in all_:
        if at - last > .08:
            last = at
            now = dict(slow=some(.6, 1.9), past=loose * rng.uniform(-.05, .22), wait=.28 * some(.7, 2.6), rock=some(.35, 1.5), hide=some(.45, 1.5), dies=some(.7, 1.6), swell=loose * rng.uniform(-.25, .3),
                       pick=some(.75, 1.35), lift=loose * rng.uniform(.045, .11) * (rng.random() < .75), rake=loose * rng.uniform(-.004, .022), n=0, hard=some(.85, 1.12), when=some(.55, 1.35))
        out[k, j] = now | dict(order=now["n"])
        now["n"] += 1
    return out


def pulled(path, long, slow, past=0.0):
    """Where a string is, every STEP samples: it sets off at each point and gets there in slow seconds times how far it goes, quickest in the middle, with a little left to do at the end.
    A point may say how long it takes itself: (when, midi, seconds). past: how much of a semitone it goes too far (or stops short) before the ear puts it right."""
    t = np.arange(round(long * SR / STEP) + 2) * STEP / SR
    y = np.full(len(t), float(path[0][1]))
    for (_, a, *_), (u, b, *own) in zip(path, path[1:]):
        w = own[0] if own else slow * (.55 + .15 * abs(b - a))
        x = np.clip((t - u) / w, 0, 1)
        y += (b - a) * (.93 * x ** 2 * (3 - 2 * x) + .07 * (1 - np.exp(-np.maximum(0, t - u) / (w * 1.2))))
        v = np.maximum(0, t - u - .7 * w) / .11
        y += np.sign(b - a) * past * v * np.exp(1 - v)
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


def string(rng, note, low, hard, by_foot, pick, bright, dies):
    """One string of its own, picked and left alone: note is where it is, every STEP samples, and low the lowest it goes."""
    open_ = max((o for o in OPEN if o <= low - 3), default=47)
    cut = 2 ** (-(note[0] - open_) / 12)  # how much of the string is left in front of the bar
    f = 440 * 2 ** ((note - 69) / 12)
    top = min(48, int(10500 / f.min()))
    k = np.arange(1, top + 1)
    hz = k * f[0]
    a = np.sin(np.pi * k * min(.49, PICK * pick * rng.uniform(.95, 1.05) / SCALE / cut)) / k ** .92
    a *= (1 + (hz / (bright * (1500 + 3300 * hard))) ** 2) ** -.8
    pair = np.stack([a, a * rng.uniform(.3, .75, top)], 1) * rng.choice([-1, 1], (top, 1))
    die = dies * (.32 + .0014 * hz)
    where = np.full(len(note), note[0]) if by_foot else note  # a pedal stretches the string and leaves its length alone: it goes up and keeps its colour. The bar shortens it
    coil = np.minimum(.49, COIL / SCALE * 2 ** ((where - open_) / 12))
    y = ring(f, pair, np.stack([die, die * 1.7], 1), np.stack([0 * k, rng.normal(0, .0006, top)], 1), 2.2e-5, np.zeros((top, 2)), coil)
    return y / (np.abs(y[: SR // 4]).max() + 1e-9)


def noise(rng, m, lo, hi):
    return band(rng.standard_normal(m).astype("f"), lo, hi)


def amplifier(strings, touch, drive, scoop, treble, cone, echo, wet, far):
    """What the pickup hears, and beside it the picks and the bar on the strings, through the amplifier, its spring and the room it stands in: (samples, 2)."""
    push = 10 ** (drive * 12 / 20)
    x = strings * .32
    x = fx(both(x), bell(420, scoop, .6), shelf(1700, treble))[:, 0]
    x = (np.tanh(push * x + .06) - np.tanh(.06)) / push
    x = band(x, 85, cone, 3) + band(touch * .32, 300, 7500)  # the strings stop where the loudspeaker does. The picks and the bar don't
    x = fx(both(x.astype("f")), comp(-22, 2, 12, 180))
    if echo:
        for r, side in ((1, .35), (2, -.35)):
            d = round(echo[0] * r * SR)
            x[d:] += band(x[:-d], 250, 3400 / r) * echo[1] ** r * np.sqrt([1 - side, 1 + side]).astype("f")
    s = spring()
    tank = np.stack([oaconvolve(x[:, e], s[:, e])[:len(x)] for e in (0, 1)], 1).astype("f")
    tank *= np.sqrt((x ** 2).mean() / ((tank ** 2).mean() + 1e-12))
    y = x + wet * tank
    return (y + far * room(y, 2.4, 1.1, 4500)).astype("f")


def play(n, strings, seed=0, who="steel", rock=.18, speed=5.1, slow=.25, hold=4.0, hide=.45, grow=0.0, bright=1.0, click=1.3, drive=.35, wet=.5, far=.25, echo=None, falls=.9, scoop=-1.0, treble=2.0, cone=3300, loose=1.0):
    """rock: semitones the bar rolls each way when a note has settled. slow: seconds a pull takes, about. hold: dB the foot has to give. hide: how much of the pick it covers, 0-1. bright: the picks.
    drive: how hard the amplifier is pushed. wet: the spring. far: the room it stands in. echo: (seconds, how loud), once or twice behind the player. falls: how fast the strings die, 1 is a real one's.
    scoop, treble: dB the amplifier takes out at 420 Hz and puts in above 1700. cone: Hz where the loudspeaker stops. loose: how unlike each other the grips are, 0 is a machine."""
    rng = np.random.default_rng(seed)
    t = np.arange(n // STEP + 4) * STEP / SR
    wander = lambda every, draw: np.interp(t, (at := np.arange(0, t[-1] + 1, every)), draw(len(at)))
    turn = np.cumsum(speed * (1 + .09 * wander(.5, rng.standard_normal))) * STEP / SR
    bar = np.sin(2 * np.pi * turn)  # one bar for all of them
    lean = wander(.4, lambda k: rng.normal(0, .025, k))
    dry, touch = np.zeros(n, "f"), np.zeros(n, "f")
    m = round(.012 * SR)  # how long a pick or a finger is on a string
    feet, hands = pedalled(strings), grips(strings, np.random.default_rng(seed + 100), loose)
    for s, row in enumerate(strings):
        row = sorted(row, key=lambda r: r[0])
        for j, (at, path, long, hard) in enumerate(row):
            h, by_foot = hands[s, j], feet[s, j]
            at, hard = at + h["rake"] * h["order"], min(1, hard * h["hard"])
            after = hands[s, j + 1] if j + 1 < len(row) else None  # the hand comes down on a string before it picks it again: a short hush with a finger in it
            stop = min(at + long, row[j + 1][0] - .012 - (after["lift"] if row[j + 1][0] - at > .45 else 0) if after else 1e9)
            long = stop - at
            if long < .05 or at < 0 or at + long + .2 > n / SR:
                continue
            path = [path[0], *((u, p, *own) if own else (u * h["when"], p) for u, p, *own in path[1:])]  # it doesn't wait equally long before every slide
            for (u, p, *_), (w, *_) in zip(path, [*path[1:], (long, 0)]):
                ledger.note(who, at + u, p, min(w, long) - u)
            # where it is: pulled there, and rocked once it has settled
            u, note = pulled(path, long + .15, slow * h["slow"] * (.6 if by_foot else 1.1), 0 if by_foot else h["past"])
            still = np.exp(-np.abs(np.gradient(note, u)) / 2.5)
            still = np.convolve(np.pad(still, 90, "edge"), np.ones(181) / 181, "same")[90:-90]
            i = np.minimum(round(at * SR / STEP) + np.arange(len(u)), len(bar) - 1)
            come = np.clip((u - h["wait"]) / .6, 0, 1)
            note = note + rock * h["rock"] * bar[i] * still ** 2 * come + lean[i]
            # what it sounds like, and what the foot lets through
            y = string(rng, note, min(p for _, p, *_ in path), hard, by_foot, h["pick"], bright, falls * h["dies"])
            tick = noise(rng, m, 1800, 6500) * np.exp(-np.arange(m) / (.0016 * SR))  # the pick leaves the last string and lands on this one
            y = foot(y, hold, min(.95, hide * h["hide"] * (1.15 - .4 * hard)), grow + h["swell"])
            q = np.arange(len(y)) / SR
            y *= np.clip(q / .0012, 0, 1) * np.clip((long - q) / .07, 0, 1) ** 1.5
            force, o = .3 + .7 * hard, round(at * SR)
            if not by_foot:
                slide = np.interp(q, u, np.minimum(np.abs(np.gradient(note, u)) / 14, 1) * (1 - come * .3))
                touch[o: o + len(y)] += (force * .006 * slide * noise(rng, len(y), 1200, 4200)).astype("f")[: n - o]
            dry[o: o + len(y)] += (y * force).astype("f")[: n - o]
            if after and row[j + 1][0] - stop < .2 and row[j + 1][0] - at > .45:
                e = round(stop * SR)
                touch[e: e + 4 * m] += (.022 * force * click * noise(rng, 4 * m, 250, 3800) * np.exp(-np.arange(4 * m) / (.006 * SR))).astype("f")[: n - e]
            touch[o: o + m] += (.16 * click * hard * force * tick).astype("f")[: n - o]
    return amplifier(dry, touch, drive, scoop, treble, cone, echo, wet, far)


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


@sings("pedal_steel", up=0)
def telling(lines, seconds, seed=0, **how):
    from .telling import steel
    return steel(lines, seconds, seed, **how)
