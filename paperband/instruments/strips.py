"""A keyboard with one strip of tape under every key: flutes and strings, recorded once, a long time ago."""
from functools import lru_cache, partial

import numpy as np

from .. import SR
from ..recordings import index, read
from ..sound import db, fade, lowpass, passband, render_voice
from . import instrument
from .hold import contour, go_on
from .playing import FULL, STEP, drawn, grid, leaned, smooth, wander

TAPES = dict(tape_flutes=dict(low=55, high=91, top=6500, level=0), tape_strings=dict(low=43, high=88, top=9000, level=-1))


@lru_cache(maxsize=256)
def strip(name, midi, machine=0):
    """What was recorded for this key, once, a long time ago: eight seconds with its own start, its own level and its own idea of the pitch. Never looped."""
    rng, seconds = np.random.default_rng([midi, len(name), machine]), 8.0
    n = int((seconds + 0.2) * SR)
    y = np.zeros(n, "f")
    if name == "tape_flutes":
        takes = [("flute", r, (1.0, 0.45)[j]) for j, r in enumerate(sorted(index("flute"), key=lambda r: (abs(r["midi"] - midi), r["take"]))[machine: machine + 2])]
    else:
        part = "cello" if midi < 55 else "viola" if midi < 64 else "violin"
        close = sorted((r for r in index("strings") if r["part"] == part), key=lambda r: (abs(r["midi"] - midi), r["layer"]))[machine: machine + 2]
        takes = [("strings", r, (1.0, 0.5)[j]) for j, r in enumerate(close)]  # three as loud as each other sounded like keys held down
    for folder, row, g in takes:
        speed = 2 ** ((midi - row["midi"] - row["cents"] / 100 + rng.normal(0, 0.06)) / 12)
        x, _ = read(folder, row, speed, seconds + 0.2, 0.05)
        x = go_on(x, n, rng, 440 * 2 ** ((midi - 69) / 12))
        add_at = int(rng.uniform(0, 0.03) * SR)
        x = x.mean(1) / (10 ** (row["level"] / 20)) * g
        y[add_at:] += x[: n - add_at]
    y = passband(y, 110, TAPES[name]["top"], 1)
    e = np.sqrt(np.convolve(y**2, np.ones(4800, "f") / 4800, "same") + 1e-9)
    y = y * (e / np.median(e)) ** -0.2  # recorded hot, and levelled a little
    y = y * smooth(db(contour("bowed", seconds, rng)(np.linspace(0, 1, n // STEP + 3)) * .8), n)[:, 0]
    return (np.tanh(y / (2.6 * y.std())) * db(rng.normal(0, 1.6)) / .62).astype("f")


def tape(name, notes, seconds, seed=0, wide=.85, pedal=None):
    """The part played twice on the same machine on two different days, one to each side, with a foot on the volume pedal: that is how such keys stand on Feels Like, Wildest Dreams and Watch, where
    what is different between the two speakers is within 2 or 3 dB of what they share, and a held note moves by 2 to 4 dB. pedal: [(seconds, 0-1)], the foot."""
    n, t = int(seconds * SR), grid(seconds + 1)
    foot = drawn(pedal, t) if pedal else np.convolve(leaned(notes, t, np.random.default_rng(seed + 5), .5, .6, .5), np.hanning(41) / 20, "same") / max(np.mean([r[3] for r in notes]), .05)
    foot = smooth(np.clip(.38 + .68 * foot + .05 * wander(np.random.default_rng(seed + 9), len(t), .4), .15, 1.1), n)
    one, two = (_machine(name, notes, seconds, seed + 100 * j, j) for j in (0, 1))
    sides = np.stack([one * np.sqrt(1 + wide) + two * np.sqrt(1 - wide), one * np.sqrt(1 - wide) + two * np.sqrt(1 + wide)], 1) * np.float32(.72)
    return fade(sides * foot, 0, .02)


def _machine(name, notes, seconds, seed, machine):
    """Pressing a key pulls its tape past its head from the beginning, every time; after eight seconds there is no more tape. All the keys share one motor, so they waver together,
    and each strip slips a little on its own. How hard the key is held only presses the tape closer."""
    how, rng, n = TAPES[name], np.random.default_rng(seed), int(seconds * SR)
    t = grid(seconds + 9)
    motor = 6.5 * np.sin(2 * np.pi * 0.72 * t + rng.uniform(0, 6)) + 4 * wander(rng, len(t), 0.7) + 2.2 * np.sin(2 * np.pi * 7.1 * t)
    out = np.zeros(n, "f")
    for when, midi, long, v in sorted(notes):
        if not how["low"] <= midi <= how["high"]:
            raise ValueError(f"{name} covers midi {how['low']}-{how['high']}, not {midi}")
        x = strip(name, midi, machine)
        long = min(long, 8.0 - 0.1)
        m = min(int((long + 0.09) * SR), len(x) - 4000)
        k = max(0, round(when * SR / STEP))
        slip = 5 * wander(rng, m // STEP + 3, 1.2) - 45 * np.exp(-np.arange(m // STEP + 3) * STEP / SR / 0.025)
        u = np.arange(m // STEP + 3) * STEP / SR
        gain = np.clip(u / 0.012, 0, 1) * np.clip((long + 0.07 - u) / 0.07, 0, 1) * (1 + 0.05 * wander(rng, len(u), 0.3))
        y = render_voice(x, np.stack([2 ** ((motor[k : k + len(u)] + slip) / 1200), gain], 1), STEP, m, 0.0)
        y = lowpass(y, 2600 + 8000 * v, 1)
        thud = lowpass(rng.normal(size=2400).astype("f"), 180) * np.exp(-np.arange(2400, dtype="f") / 420)
        y[:2400] += thud / np.abs(thud).max() * 0.012
        hiss = passband(rng.normal(size=m).astype("f"), 900, 7000, 1)
        y += hiss / hiss.std() * db(-54) * smooth(gain, m)[:, 0]
        i = round((when + rng.normal(0, 0.013)) * SR)
        a, b = max(0, -i), min(m, n - i)
        if b > a:
            out[i + a : i + b] += y[a:b] * db(FULL + 12 * np.log10(max(v, 0.05)) + how["level"])
    return passband(out, 90, 11000, 1)


for name, how in TAPES.items():
    instrument(name, how["low"], how["high"])(partial(tape, name))
