"""The old records, cut on their own notes and put on the song's clock. Nothing is time-stretched: a bar is sliced where its notes begin, and each slice
starts exactly where the song wants it.

mar: Dengozo (Ernesto Nazareth), Argentine Marimba Band, Cameo 462, 1923.  vic: the same tune, Victor Military Band, 1914.  said: the Edison advertising
record, spoken by Len Spencer, 1906. All cleaned and brought to B flat, in banks/records. Times below are seconds in those files."""
from functools import lru_cache

import numpy as np
from scipy.signal import butter, sosfilt

from paperband.instruments.tape import mono
from paperband import SR
from paperband.sound import band, bell, fx, put

OLD = dict(mar=("dengozo-marimbas-1923", 1), vic=("dengozo-brass-1914", 1.2649466), said=("edison-phonograph-talking-1906", 1))  # file in banks/records, and how loud


@lru_cache(None)
def record(who):
    name, loud = OLD[who]
    return mono(name) * np.float32(loud)


@lru_cache(None)
def _edge(who, t, reach):
    """Where the note near t really begins, to the millisecond: the steepest rise above 900 Hz."""
    a = round((t - reach - .03) * SR)
    y = sosfilt(butter(2, 900, fs=SR, btype="highpass", output="sos"), np.asarray(record(who)[a: a + round((2 * reach + .06) * SR)], "d"))
    e = np.sqrt((y[: len(y) // 48 * 48].reshape(-1, 48) ** 2).mean(1))
    e = np.convolve(e, np.ones(3) / 3, "same")
    r = np.log(e[4:] + .02 * e.max()) - np.log(e[:-4] + .02 * e.max())
    lo, hi = 28, len(r) - 26
    return t - reach - .03 + (lo + int(np.argmax(r[lo:hi])) + 1) / 1000


def edge(who, t, reach=.03):
    return _edge(who, round(t, 3), reach)


def cut(who, a, z, long, fade=.012):
    """From a to z of a record, made to last `long`: cut short if it is too long, let go if it is too short."""
    n = round(min(z - a, long) * SR)
    i = round((a - .004) * SR)
    y = np.array(record(who)[i: i + n + round(.004 * SR)], "f")
    k, f = round(.003 * SR), min(len(y) // 2, round(fade * SR))
    y[:k] *= np.linspace(0, 1, k, dtype="f")
    y[-f:] *= np.linspace(1, 0, f, dtype="f")
    return y


# A bar: (beat, second in the file) for every place it is sliced, then the end. The stuck bar is a long shimmer on G, then G, G, F sharp.
STUCK = {
    ("mar", 0): [(0, 10.63), (2.5, 11.62), (3, 11.78), (3.5, 12.03), (4, 12.16)],
    ("mar", 1): [(0, 13.68), (2.5, 14.69), (3, 14.84), (3.5, 15.07), (4, 15.20)],
    ("mar", 2): [(0, 168.65), (2.5, 169.67), (3, 169.81), (3.5, 170.03), (4, 170.22)],
    ("vic", 0): [(0, 26.88), (2.5, 27.92), (3, 28.10), (3.5, 28.32), (4, 28.43)],
    ("vic", 1): [(0, 29.98), (2.5, 31.02), (3, 31.23), (3.5, 31.38), (4, 31.50)],
}


@lru_cache(None)
def slices(key):
    who, rows = key[0], STUCK[key]
    t = [edge(who, s) for _, s in rows]
    return [(q, a, z, q2) for (q, _), a, z, (q2, _) in zip(rows, t, t[1:], rows[1:])]


def stuck(out, score, bar, key=("mar", 0), gain=0.0, pan=0.0, first=0.0, last=4.0, shift=0.0):
    """The stuck bar (or the part of it from beat `first` to `last`) at a place in the song."""
    for q, a, z, q2 in slices(key):
        if first <= q < last:
            put(out, cut(key[0], a, z, score.long(bar, q - first + shift, q2 - q)), score.at(bar, q - first + shift), gain, pan)


def through(out, score, bar, who, start, bars, beat=1.53 / 4, gain=0.0, pan=0.0):
    """Lets the record run on for whole bars. It is caught on every beat, on its own notes, so it keeps the song's time and still sounds like itself."""
    n = bars * 4
    grid = [start + i * beat for i in range(n + 1)]
    # follow the record's own wandering: each beat is looked for near where the last one says it should be
    t, slip = [], 0.0
    for g in grid:
        e = edge(who, g + slip, .035)
        slip = np.clip(slip + .5 * (e - g - slip), -.12, .12)
        t.append(g + slip)
    for i in range(n):
        put(out, cut(who, t[i], t[i + 1] + .012, score.long(bar, i, 1) + .012, fade=.012), score.at(bar, i), gain, pan)
    return t


@lru_cache(None)
def words(a, z):
    """A few words from the talking machine, a to z seconds, cleaned a little and brought near."""
    x = record("said")[round(a * SR): round(z * SR)].astype("f")
    k = round(.02 * SR)
    x[:k] *= np.linspace(0, 1, k, dtype="f")
    x[-2 * k:] *= np.linspace(1, 0, 2 * k, dtype="f")
    return x


def horn(y):
    """What a gramophone horn lets through."""
    return fx(band(y, 380, 2900, 2) if False else band(y, 380, 2900), bell(1100, 5, 1.1), bell(2200, 3, 2))
