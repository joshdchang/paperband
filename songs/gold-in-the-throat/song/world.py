"""The bird, at five speeds. He is a real blackbird (bigsoundbank.com, free of rights), and because he sings in tune he never had to be bent:
once at his own speed, then half, a quarter (which is the song), an eighth, and a sixteenth, which is so slow he is the bass."""
from functools import lru_cache

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d
from scipy.signal import istft, resample_poly, stft

from soundings import SR
from soundings import instruments
from soundings.world.field import path
from soundings.rides import warp
from soundings.sound import band, bell, fx, put, room, shelf, trim
from .score import SCORE

at, S, N, U = SCORE.at, SCORE.S, SCORE.N, SCORE.U


@lru_cache(None)
def only_him(take, a, z):
    """Just the whistle: follow its pitch and let nothing through that is not on it."""
    x, sr = sf.read(path(take), dtype="float32", always_2d=True)
    assert sr == SR
    x = np.pad(x.mean(1)[round(a * SR):round(z * SR)], (2400, 2400))
    f, t, Z = stft(x, SR, nperseg=1024, noverlap=896)
    m = np.abs(Z)
    use = (f > 1150) & (f < 4300)
    peak = np.where(use[:, None], m, 0)
    j = peak.argmax(0)
    top = peak.max(0)
    ok = top > np.percentile(top, 97) * .035
    line = gaussian_filter1d(np.interp(np.arange(len(j)), np.flatnonzero(ok), np.log2(f[j[ok]])), 1.2)
    wide = .2  # octaves either side, enough for his shake
    keep = np.exp(-.5 * ((np.log2(np.maximum(f, 1))[:, None] - line) / wide) ** 4) * gaussian_filter1d(ok.astype("d"), 2.5)
    floor = np.median(m, 1, keepdims=True)
    keep = keep * np.clip((m - 1.6 * floor) / (m + 1e-9) * 1.4, 0, 1)
    _, y = istft(Z * gaussian_filter1d(keep, .8, axis=0), SR, nperseg=1024, noverlap=896)
    y = resample_poly(y.astype("f"), 2, 1)
    return (y / np.abs(y).max()).astype("f")  # at 96k, so there is room to slow it


# which take, where the phrase is, and where in the cut its first note falls
PAIR = ("3499", .20, 3.10)
HOOK = ("3499", .20, 1.36)
OTHER = ("3494", .60, 2.05)


def play(cut, speed, lead_in=.05):
    """speed: a number, or a function of output seconds. Returns mono at 48k with the phrase starting `lead_in` source-seconds in."""
    y = only_him(*cut)
    n = len(y)
    if callable(speed):
        t = np.arange(round(30 * SR)) / SR
        k = np.cumsum(speed(t)) * 2
        k = k[k < n - 2]
    else:
        k = np.arange(0, n - 2, 2 * speed)
    i = k.astype(int)
    u = (k - i).astype("f")
    return trim((y[i] * (1 - u) + y[i + 1] * u).astype("f"), .003, .02)


FIRST = .045 + .05  # seconds from the start of the cut to his first note


def set_down(out, y, bar, beat, speed, vol, pan=0.0):
    """His first note lands on the beat, whatever the speed."""
    put(out, np.stack([y, y], 1), at(bar, beat) - FIRST / speed, vol, pan)


def garden(x, amount, far=2.6):
    """A walled garden: one early wall, one late one, then the trees."""
    late = np.zeros_like(x)
    put(late, x[:, ::-1], .13, -11)
    put(late, x, .29, -16)
    return x + amount * (late + 1.1 * room(band(x, 300, 5000), far, 1.4, 4200))


def bird():
    """Life size."""
    out, away = np.zeros((N, 2), "f"), np.zeros((N, 2), "f")
    one = play(HOOK, 1.0)
    window = band(np.stack([one, one], 1), 900, 5200)[:, 0]  # out past the window, at the end of the garden
    set_down(away, window, 0, 1.5, 1, -17, .45)
    set_down(away, window, 1, 3.75, 1, -15.5, .4)
    set_down(out, one, S("p1", 5), .5, 1, -8, .1)  # you held still, so he does it again
    set_down(away, window, S("out", 4), 2, 1, -13, .4)
    other = play(OTHER, 1.0)
    for sec, k, beat, v, pan in (("bridge", 1, 3, -28, .8), ("bridge", 6, 2.6, -28, -.8)):
        set_down(away, other, S(sec, k), beat, 1, v, pan)
    return garden(out, .55) + garden(away, 1.6, 3.4)


def slowed():
    """A hand on the record. Every time round he is half as fast and an octave down."""
    out = np.zeros((N, 2), "f")
    half, quarter, eighth, sixteenth = (play(HOOK, s) for s in (.5, .25, .125, .0625))
    down = lambda y, hi: band(np.stack([y, y], 1), 60, hi)[:, 0]
    for bar, v in ((4, -9), (6, -11)):
        set_down(out, quarter, bar, 0, .25, v)
    b = S("bridge")
    for bar, v in ((0, -10), (4, -9)):
        set_down(out, eighth, b + bar, 0, .125, v, -.2)
    set_down(out, down(sixteenth, 900), b, 0, .0625, -5)
    set_down(out, quarter, b + 8, 0, .25, -11)
    return garden(out, .4, 3.2)


def wings():
    """Something takes off when the verse starts, and again at the end."""
    out = np.zeros((N, 2), "f")
    x, _ = sf.read(path("0476"), dtype="float32", always_2d=True)
    m = x.mean(1)
    w = 480
    e = np.sqrt((m[: len(m) // w * w].reshape(-1, w) ** 2).mean(1))
    i = max(0, int(np.argmax(np.convolve(e, np.ones(60), "same"))) * w - round(.5 * SR))
    y = trim(m[i:i + round(1.5 * SR)].copy(), .05, .9)
    y = band(np.stack([y, y], 1), 180, 6500)
    y = y / np.abs(y).max()
    for bar, beat, v, pan in ((S("intro", 9), 2.4, -13, -.4), (S("c1") - 1, 3.1, -17, .5), (S("c3") - 1, 3.1, -16, -.5), (S("out", 6), .6, -9, .3)):
        put(out, y, at(bar, beat), v, pan)
    return out + .5 * room(out, 1.4, 1.1, 4000)


# where a touch of the spoon is in the recording, and how sharp to turn it: the mug itself rings C sharp, a fifth of a semitone flat
MUG = [(5.65, 547), (14.74, 548), (13.64, 549), (0.40, 0), (42.26, 1140), (19.64, 1143), (45.87, 1139), (29.63, 1143), (35.64, 1152), (44.37, 1175), (30.96, 1123), (1.15, 1097), (33.99, 1075)]
NOTE = {547: 554.4, 548: 554.4, 549: 554.4, 1140: 1108.7, 1143: 1174.7, 1139: 1108.7, 1152: 1174.7, 1175: 1174.7, 1123: 1108.7, 1097: 1108.7, 1075: 1108.7, 0: 0}


@lru_cache(None)
def touch(a, hz, to=0, length=.42, take="0410"):
    x, sr = sf.read(path(take), dtype="float32", always_2d=True, start=0)
    i = round((a - .004) * sr)
    x = x.mean(1)[i:i + round((length + .1) * sr)]
    rate = (to or NOTE.get(hz, 0) or 1) / (hz or 1) if hz else 1.0
    k = np.arange(0, len(x) - 2, rate * sr / SR)
    y = np.interp(k, np.arange(len(x)), x).astype("f")
    y = trim(y[:round(length * SR)], .002, .16)
    return y / np.abs(y).max()


def stirred(a, rate, beats):
    """Somebody really stirring a real mug of coffee, in one take. These are the stretches where the hand happened to keep nearly our time."""
    x, sr = sf.read(path("0410"), dtype="float32", always_2d=True)
    x = x.mean(1)
    k = np.arange(max(0, (a - .03) * sr), min(len(x) - 2, (a + beats * U * rate) * sr), rate * sr / SR)
    return trim(np.interp(k, np.arange(len(x)), x).astype("f"), .012, .05), .03 / rate


HAND = [(1.67, 1.08), (10.42, 1.11), (29.98, 1.09), (38.87, 1.14)]


def cup():
    """Somebody in a kitchen, stirring. The spoon keeps time until she tells you to hold still."""
    out = np.zeros((N, 2), "f")

    def stir(bar, beat, which, beats, v, skip=0):
        a, rate = HAND[which]
        y, early = stirred(a + skip * U * rate, rate, beats)
        put(out, y / .5, at(bar, beat) - early, v, -.3)
    stir(0, 0, 0, 13.6, -5)
    for q, v in ((2, -10), (3, -9)):  # two on the rim, and everybody comes in
        put(out, touch(48.04, 1346, 1318.5, .5), at(3, q), v, -.3)
    stir(4, 0, 1, 12, -9)
    stir(7, 0, 2, 12, -8)
    v1, end = S("v1"), S("out")
    stir(v1, 0, 1, 5.6, -8)
    stir(v1 + 2, 0, 0, 13.7, -8.5)
    stir(v1 + 6, 0, 2, 14, -8.5)
    stir(v1 + 9, 2, 0, 1.8, -8.5)
    stir(end, 0, 1, 5.6, -8)
    out = fx(band(out, 220, 13000), shelf(6500, -1.5))
    near = np.zeros_like(out)
    for d, g, flip in ((.007, -12, 1), (.013, -14, 0), (.021, -16, 1)):  # a small room with a table in it
        put(near, out[:, ::-1] if flip else out, d, g)
    return out + near + .14 * room(band(out, 300, 6000), .5, .5, 5000)


def old():
    """The upright in the next room. It hears him, tries it, gets half of it, listens again and has it."""
    half = lambda beat, notes, f: [(SCORE.lead + (beat + q) * U + .006, p, d * U, f * v) for q, p, d, v in ((0, 73, .9, .9), (.75, 73, 1.1, .85), (1.75, 69, .4, .75), (2.25, 73, .3, .7), (2.5, 76, 4, 1))[:notes]]
    up = lambda rows, f: rows + [(t, p + 12, d, v * f) for t, p, d, v in rows]
    low = lambda beat, notes, f, d=3.9: [(SCORE.lead + beat * U + .025 * j, n, d * U, f * (.92 if j else 1.05)) for j, n in enumerate(notes)]
    rows = low(4, (38, 45, 54, 57, 62), .46) + up(half(5, 3, .5), .6) + low(8, (47, 54, 57, 62), .5) + up(half(9.5, 5, .6), .6) + low(12, (43, 50, 59, 62), .52)
    o, w = S("out", 5) * 4, S("p2", 5) * 4  # the second time she asks for quiet, it is the piano that answers
    rows += up(half(w + .5, 5, .5), .5) + up(half(o + .5, 5, .42), .5) + low(o + 3, (45, 52, 61, 64), .32, 8)
    y = instruments.play("piano_upright", rows, N / SR, seed=5)
    y = warp(np.asarray(y, "f"), .7, 9)
    y = fx(band(y, 60, 5600), bell(320, -2), bell(1400, 2, .8))
    return y + .5 * room(band(y, 200, 4200), 2.4, 1.2, 3800)


PLAYERS = dict(bird=bird, slowed=slowed, wings=wings, cup=cup, old=old)
