"""Modal synthesis and shared resources for the F major version of Call Me In."""

import json
import ctypes as ct
from pathlib import Path
from functools import lru_cache
import numpy as np
import pedalboard as pb
from soundings import ROOT, SR, score
from soundings.dsp import kernel, db, trim, band, limit, rms
from soundings.dsp import put as put, room as room, auto as auto

score_data = json.loads(Path(__file__).with_name("score.json").read_text())
at = score.clock(score_data)
bars = score_data["bars"]
N = round(SR * (at(len(bars) * 4) + score_data["tail"]))
OUT = ROOT / "build/tide_v"
OUT.mkdir(exist_ok=True, parents=True)


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def zeros(n=N):
    return np.zeros((n, 2), "f")


def timeline(sec):
    return np.arange(round(sec * SR), dtype="f") / SR


def dbnorm(x, r=-20):
    return x * (db(r) / max(1.0e-8, rms(x)))


def fx(x, *plugins):
    return pb.Pedalboard(list(plugins))(
        np.ascontiguousarray(x.T, dtype="f"), SR
    ).T.copy()


def bell(f, g, q=0.85):
    return pb.PeakFilter(cutoff_frequency_hz=f, gain_db=g, q=q)


def shelf(f, g):
    return pb.HighShelfFilter(cutoff_frequency_hz=f, gain_db=g, q=0.707)


def comp(t, r, a, b):
    return pb.Compressor(threshold_db=t, ratio=r, attack_ms=a, release_ms=b)


def level(x):
    y = fx(x, shelf(1681, 4), pb.HighpassFilter(cutoff_frequency_hz=38))
    w = SR // 10
    power = (
        np.mean(y[: len(y) // w * w].reshape(-1, 2 * w) ** 2, axis=1, dtype=np.float64)
        * 2
    )
    m = np.convolve(power, np.ones(4) / 4, mode="valid")
    if m.max() < 1e-11:
        return -120
    active = m[m > 1.18e-7]
    if not len(active):
        return -100
    return 10 * np.log10(active[active > np.mean(active) / 10].mean()) - 0.691


def setlevel(x, start, end, goal):
    ref = x[round(start * SR) : round(end * SR)]
    lev = level(ref)
    if not (-99 < lev < 100):
        raise ValueError((start, end, lev))
    x *= db(goal - lev)
    return x


def finish(x, goal=-14.5):
    x = band(x, 26, 19500)
    x *= db(goal - level(x))
    x = fx(x, bell(303, -0.58), shelf(7690, 0.56), comp(-16, 1.46, 30, 144))
    x *= db(goal - level(x))
    return trim(limit(1.72 * np.tanh(x / 1.72), -1.7, 0.007, 0.076), 0.031, 0.44)


@lru_cache(None)
def modes_fn():
    f = kernel().snd_modes
    f.argtypes = [
        ct.c_void_p,
        ct.c_size_t,
        ct.c_void_p,
        ct.c_size_t,
        ct.c_size_t,
        ct.c_void_p,
        ct.c_size_t,
    ]
    f.restype = ct.c_int
    return f


def controls(n, step=96):
    return (np.arange((n + step - 1) // step) + 0.5) * step / SR


def modes(n, table, pitch=None, step=96):
    y = np.zeros(n, dtype="f")
    curve = (
        np.ones((n + step - 1) // step)
        if pitch is None
        else np.ascontiguousarray(pitch, dtype="d")
    )
    z = np.ascontiguousarray(table, dtype="d")
    assert z.ndim == 2 and z.shape[1] == 4
    result = modes_fn()(
        z.ctypes.data, len(z), curve.ctypes.data, curve.size, step, y.ctypes.data, n
    )
    if result:
        raise ValueError(f"Invalid modal data ({result})")
    return y


def edge_env(y, start, stop):
    a = min(len(y), round(SR * start))
    b = min(len(y), round(SR * stop))
    y[:a] *= np.sin(np.linspace(0, np.pi / 2, a, dtype="f")) ** 2
    if b:
        y[-b:] *= np.cos(np.linspace(0, np.pi / 2, b, dtype="f")) ** 2
    return y


def filtered_noise(rng, n, lo, hi):
    x = band(rng.standard_normal(n, dtype="f"), lo, hi)
    return x / max(rms(x), 0.000001)


def add1(x, start, y, gain=1.0):
    k = round(start * SR)
    a = max(0, -k)
    b = min(len(y), len(x) - k)
    if b > a:
        x[k + a : k + b] += gain * y[a:b]


def reflections(x, scale=1.0):
    y = zeros(len(x))
    for a, b, w in [
        (1.49, 1.75, 0.14),
        (2.39, 2.1, 0.117),
        (2.89, 3.11, -0.105),
        (4.61, 4.4, 0.078),
        (5.61, 5.99, -0.091),
        (7.51, 7.27, -0.061),
        (9.33, 9.36, 0.053),
        (11.0, 10.63, 0.055),
    ]:
        for ear, d in enumerate((a, b)):
            j = round(d * scale * SR / 343.0)
            y[j:, ear] += w * x[:-j, ear]
    return band(y, 175, 7150)
