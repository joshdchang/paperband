"""String radiation after the attack, driven entirely by the guitar score.

The low modes drive the top hard, then decay faster than some of the fine
partials heard at the neck. Keep that motion independent of the mix compressor.
"""

import numpy as np
from scipy.ndimage import uniform_filter1d
from soundings.dsp import db, spread, band, room
from tools.tide.model import (
    SR,
    modes,
    hz,
    edge_env,
    add1,
    filtered_noise,
    fx,
    bell,
    shelf,
    level,
)


def tails(events, n):
    """A pair of off-axis mics pick up the remaining tangential motion."""
    g = np.random.default_rng(53936)
    y = np.zeros((n, 2), dtype="f")
    for e in sorted(events, key=lambda e: e.start):
        if e.start >= n / SR:
            break
        f = hz(e.pitch)
        length = round(SR * min(2.3, e.stop - e.start + 0.05))
        if length < SR * 0.04:
            continue
        t = np.arange(length, dtype="f") / SR
        # A reflecting pair of waves, with fewer fast modes when the thumb
        # damps the string. The finger may land back on the course mid-decay.
        thumb = e.kind == "thumb"
        sweep = e.kind in ("up", "down")
        legato = e.kind in ("pull", "hammer", "harmonic")
        frac = 0.54 if legato else 0.74 if thumb else 1.23 if sweep else 1.0
        intensity = e.force**1.16 * frac * g.uniform(0.8, 1.18)
        stiff = [0.000082, 0.000042, 0.000033, 0.000021, 0.000024, 0.000018][e.string]
        h = np.arange(max(2, int(920 / f)), int(10200 / f) + 1)
        nu = h * f * np.sqrt((1 + stiff * h**2) / (1 + stiff))
        pick = 0.27 + 0.73 * np.abs(np.sin(np.pi * h * e.x))
        amp = (
            pick
            * g.lognormal(0, 0.32, len(h))
            * (f / 175) ** 0.46
            * (1950 / nu) ** 0.94
        )
        amp *= np.interp(
            nu,
            [500, 900, 1450, 2300, 3800, 6800, 9400, 12500],
            [0, 0.51, 0.68, 0.53, 0.88, 1.0, 0.51, 0.0],
        )
        decay = (1.06 + nu * 0.000235 + 5.8 * e.felt) * g.uniform(0.64, 1.41, len(h))
        ph = g.uniform(0, 2 * np.pi, len(h))
        table = np.column_stack(
            [nu * (1 + g.normal(0, 0.00071, len(nu))), amp, decay, ph]
        )
        a = modes(length, table)
        # Wound courses have aperiodic motion correlated with each note.
        # Let the winding excite a raspy, brief decay only while it moves.
        fine = filtered_noise(g, length, 4060, 9850)
        rasp = filtered_noise(g, length, 1370, 4160)
        activity = np.exp(-(3.57 + e.felt * 13) * t) * (
            0.77 + 0.23 * np.sin(2 * np.pi * f * t)
        )
        rub = (0.36 * fine + 0.61 * rasp) * activity
        x = (0.59 * a + rub) * intensity
        edge_env(x, 0.007 if sweep else 0.015, 0.054)
        pan = g.uniform(-0.31, 0.31) + 0.094 * (e.string - 2.5)
        add1(y[:, 0], e.start, x, 1 - pan)
        add1(y[:, 1], e.start + 0.00012 * pan, x, 1 + pan)
    return y + 0.76 * room(band(y, 920, 9800), 1.17, 0.86, 7680)


def radiation(x, events):
    """Keep the quiet spaces, extend only the string ring, and match loudness."""
    timbre = fx(
        spread(x, 1.19),
        bell(231, -1.3, 0.98),
        bell(748, 3.58, 0.78),
        bell(1420, 1.97, 0.97),
        shelf(3546, 0.6),
    )
    # Estimate note pressure once per millisecond. All gain moves link the
    # two channels so that the stereo position of the instrument doesn't jump.
    step = SR // 1000
    frames = np.pad(timbre, ((0, -len(x) % step), (0, 0))).reshape(-1, 2 * step)
    energy = np.mean(frames**2, axis=1, dtype="d")
    fast = uniform_filter1d(energy, 19)
    last = uniform_filter1d(energy, 250, origin=122)
    strength = np.maximum(uniform_filter1d(energy, 83), 1.0e-12)
    high = np.quantile(strength, 0.86)
    if high < 1e-10:
        return x.copy()
    shape = 0.25 * np.clip(10 * np.log10(strength / high), -23, 5)
    attacks = np.clip(
        10
        * np.log10(
            (np.maximum(fast, 0) + high * 0.003) / (np.maximum(last, 0) + high * 0.003)
        ),
        0,
        13,
    )
    curve = uniform_filter1d(shape + 0.27 * attacks, 14)
    timbre *= np.interp(
        np.arange(len(x)), np.arange(len(curve)) * step, db(curve)
    ).astype("f")[:, None]
    ring = tails(events, len(x))
    timbre += ring * np.sqrt(high) * 0.018
    return timbre * db(level(x) - level(timbre))
