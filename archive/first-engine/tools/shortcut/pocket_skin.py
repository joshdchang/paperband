"""Damped heads, wire, broken-in sticks and small hardware.

All generators return mono pressure at the close mic. Velocity changes the
physics here. The player applies the gain, timing and room in pocket.py.
"""

from __future__ import annotations

from functools import lru_cache
import numpy as np
from scipy import signal

from tools.tide.model import (
    SR,
    add1,
    band,
    controls,
    edge_env,
    filtered_noise,
    modes,
    timeline,
)


def _strike(rng, t, table, curve=None, spread=0.009):
    """Slight contact-dependent partial excitation on a fixed shell."""
    a = np.array(table, dtype=float)
    a[:, 0] *= rng.normal(1, spread, len(a))
    a[:, 1] *= rng.uniform(0.88, 1.12, len(a))
    a[:, 2] *= rng.uniform(0.92, 1.08, len(a))
    a[:, 3] += rng.normal(0, 0.07, len(a))
    return modes(len(t), a, curve, step=24)


def kick(rng, v, open_head=False):
    """Felt beater, short batter/dead pad, port, then a low outside mic."""
    t = timeline(0.79 if open_head else 0.58)
    k = controls(len(t), step=24)
    tension = rng.normal(1, 0.007)
    # The thump starts on the near head. The head heard through the port
    # comes up half a cycle later and rings at near-constant pitch.
    bend = 1 + (1.16 + 0.61 * v) * np.exp(-k / 0.0066) + 0.385 * np.exp(-k / 0.033)
    head = _strike(
        rng,
        t,
        [
            (57, 0.72, 14.7, -1.47),
            (88, 0.28, 22.2, -1.08),
            (123, 0.24, 33.8, 0.68),
            (179, 0.26, 39, 0.15),
            (252, 0.21, 50, -0.32),
            (391, 0.18, 78, -1.84),
            (658, 0.094, 141.7, 1.92),
            (1468, 0.073, 164, -0.08),
        ],
        bend * tension,
        spread=0.003,
    )
    # The outside mic supplies the weight without a second click.
    outside = _strike(
        rng,
        t,
        [
            (51.4, 1.14, 6.65 if open_head else 9.75, -1.64),
            (102.8, 0.17, 15.3, -0.48),
            (168, 0.09, 37, -1.35),
        ],
        (1 + 0.30 * np.exp(-k / 0.031)) * tension,
        spread=0.002,
    )
    pad = filtered_noise(rng, len(t), 460, 1960 + 810 * v) * np.exp(-t * 136)
    felt = filtered_noise(rng, len(t), 1650, 3760 + 1950 * v) * np.exp(-t * 318)
    close = head + pad * (0.094 + 0.073 * v) + felt * (0.038 + 0.084 * v * v)
    y = 0.77 * np.tanh(close * 1.13) + 1.12 * outside * (1 - np.exp(-t / 0.025))
    damping = 1 if open_head else np.exp(-np.maximum(t - 0.108, 0) * 8.6)
    return edge_env((np.tanh(y * 1.15) * damping).astype("f"), 0.00075, 0.065)


def floor(rng, v, tune=1.0, hand=False):
    """Deep, loose floor tom and a palm strike on the same bottom head."""
    t = timeline(0.82)
    bend = 1 + (0.18 + 0.21 * v) * np.exp(-controls(len(t), 24) / 0.014)
    y = _strike(
        rng,
        t,
        [
            (76, 0.68, 6.6, 0.15),
            (91, 0.33, 9.7, -1.1),
            (129, 0.38, 12.3, -0.82),
            (168, 0.25, 17.3, 0.07),
            (227, 0.26, 21.6, -1.73),
            (336, 0.15, 29, 1.76),
            (432, 0.13, 40, 1.02),
            (584, 0.091, 44, -0.59),
            (789, 0.05, 63, -0.17),
        ],
        bend * tune,
    )
    z = filtered_noise(rng, len(t), 178, 2250 if hand else 4590)
    x = y + z * (0.151 if hand else 0.234) * np.exp(-t * (65 if hand else 138))
    if hand:
        x *= np.exp(-t * 9.2)
    return edge_env(np.tanh(x * 1.08), 0.00143 if hand else 0.00045, 0.09)


def shell(rng, v, tip=False):
    """Cross stick on the hoop, with a small after-bounce at higher velocity."""
    t = timeline(0.215)
    a = _strike(
        rng,
        t,
        [
            (327, 0.38, 53, 1.27),
            (521, 0.14, 53, -0.6),
            (751, 0.29, 59, -1.6),
            (1022, 0.48, 69, 1.7),
            (1480, 0.35, 83, -1.13),
            (2382, 0.17, 109, 0.72),
            (3494, 0.093, 206, 0),
        ],
        spread=0.022,
    )
    b = filtered_noise(rng, len(t), 722 if tip else 360, 4750 + v * 1730)
    y = a + b * np.exp(-155 * t) * (0.39 + 0.15 * v)
    if not tip and v > 0.56:
        add1(y, rng.uniform(0.009, 0.014), a[: round(SR * 0.085)], 0.21 * v)
    return edge_env(np.tanh(y * 1.06), 0.00038, 0.034)


def hands(rng, v, loose=False):
    """A handful of noncoincident impacts, each with its own cup resonance."""
    t = timeline(0.28)
    y = np.zeros(len(t), "f")
    count = 6 if loose else 3
    pos = np.sort(rng.uniform(0.002, 0.032 if loose else 0.013, count))
    pos[0] = 0
    for j, u in enumerate(pos):
        a = timeline(0.13)
        freq = rng.uniform(461, 873)
        roof = rng.uniform(4570, 8180) * (0.77 + 0.23 * v)
        b = filtered_noise(rng, len(a), 655, roof)
        c = _strike(
            rng,
            a,
            [
                (freq, 0.56, 51, 0.21),
                (freq * 1.41, 0.43, 64, 1.2),
                (freq * 2.24, 0.32, 121, -0.75),
                (freq * 2.72, 0.22, 161, 2.0),
            ],
        )
        d = (b + c) * np.exp(-a * rng.uniform(69, 148))
        scale = 1 if j == 0 else rng.uniform(0.51, 0.88)
        add1(y, u, edge_env(d, 0.00052, 0.018), scale)
    y += 0.20 * filtered_noise(rng, len(t), 510, 4810) * np.exp(-t * 23)
    return edge_env(np.tanh(y * 0.76), 0.00034, 0.047)


def snare(rng, v, dry=False):
    """Shallow maple drum, bottom head and a snare bed driven by that head."""
    t = timeline(0.62)
    k = controls(len(t), step=24)
    radius = rng.uniform(0.24, 0.47)
    y = _strike(
        rng,
        t,
        [
            (184, 1.1 - radius, 15.6, -1.36),
            (215, 0.40, 21, 0.46),
            (302, 0.34, 25, 1.12),
            (357, 0.31, 32, -0.52),
            (445, 0.29, 35, -1.08),
            (607, radius * 0.48, 39, -0.5),
            (780, radius * 0.39, 48, 1.54),
            (1078, 0.127, 45, -0.53),
            (1333, 0.085, 51, 1.61),
            (2322, 0.092, 156, -1.19),
        ],
        1 + (0.136 + 0.126 * v) * np.exp(-k / 0.0094),
        0.012,
    )
    stick = filtered_noise(rng, len(t), 760, 6410) * np.exp(-184 * t)
    tension = rng.normal(1, 0.033)
    bottom = _strike(
        rng,
        t,
        [
            (293, 0.38, 13.3, 1.61),
            (326, 0.23, 16.1, -1.07),
            (551, 0.31, 19.8, 0.27),
            (731, 0.14, 26.2, -1.68),
        ],
        tension + 0 * k,
    )
    # The wires lift and return. A second thin scrape follows the head.
    open_time = 0.0042 - 0.0021 * v
    contact = (1 - np.exp(-t / open_time)) * (
        0.34 + np.clip(1.7 * bottom + 0.57, 0, 1.3)
    )
    steel = filtered_noise(rng, len(t), 1730, 11700) * np.exp(
        -t * (21.2 if dry else 13.3)
    )
    wound = filtered_noise(rng, len(t), 595, 3860) * np.exp(-t * (36 if dry else 24))
    wires = (0.38 * steel + 0.45 * wound) * contact
    z = 0.83 * y + 0.144 * bottom + 0.27 * stick + (0.59 + 0.28 * v) * wires
    if dry:
        z *= np.exp(-t * 8.9)
    return edge_env(np.tanh(z * 1.18), 0.00036, 0.065)


def relay(rng, closing=False):
    """A spring clip springing back into its housing. The return is quieter."""
    t = timeline(0.199)
    a = _strike(
        rng,
        t,
        [
            (569, 0.24, 64, 0.44),
            (889, 0.29, 101, -0.61),
            (1578, 0.20, 134, -1.4),
            (2678, 0.18, 108, 0.39),
            (3763, 0.079, 72, -0.3),
            (5180, 0.063, 92, 1.23),
        ],
        np.full(len(controls(len(t), 24)), 0.88 if closing else 1),
        0.0044,
    )
    y = 0.66 * a + 0.53 * filtered_noise(rng, len(t), 817, 7834) * np.exp(-t * 238)
    add1(
        y, rng.uniform(0.008, 0.011) if closing else rng.uniform(0.014, 0.017), a, 0.38
    )
    add1(y, 0.004, filtered_noise(rng, len(t), 2407, 9510) * np.exp(-t * 115), 0.121)
    case = _strike(
        rng,
        t,
        [(347, 0.184, 69, -0.84), (431, 0.213, 78, 1.3), (679, 0.107, 82, 0.74)],
        spread=0.014,
    )
    add1(y, 0.0028, case, 0.52 if closing else 0.85)
    # The case responds to a second, much smaller impact.
    add1(y, 0.027, case, 0.28)

    return edge_env(y, 0.00031, 0.031)


@lru_cache(16)
def _sleeve(seed):
    """Very short impulse response of a shaker body, excited once per seed."""
    rng = np.random.default_rng(seed)
    t = timeline(0.025)
    return edge_env(
        _strike(
            rng,
            t,
            [
                (1233, 0.27, 325, 0.77),
                (2638, 0.28, 460, 0.52),
                (4528, 0.26, 438, -0.33),
                (7032, 0.33, 441, -1.2),
                (9153, 0.24, 520, 0.51),
                (12560, 0.13, 381, 1.7),
            ],
        )
        + filtered_noise(rng, len(t), 2890, 15110) * np.exp(-t * 621),
        0.00012,
        0.011,
    )


def shake(rng, v, forward=True, long=False):
    """Impacts bunch against the leading wall then dribble down the sides."""
    n = round((0.25 if long else 0.143) * SR)
    width = (0.119 if long else 0.078) * rng.uniform(0.91, 1.21)
    count = int(rng.uniform(104, 165) * (0.68 + 0.4 * v))
    arrivals = rng.beta(2.68 if forward else 4.9, 5.6 if forward else 3.89, count)
    speeds = rng.uniform(0.33, 1.15, count) * np.exp(-arrivals * 1.24)
    # Two walls respond differently to the rolling seeds.
    y = np.zeros(n, "f")
    for side in [0, 1]:
        impulse = np.zeros(n, "f")
        np.add.at(
            impulse, (arrivals[side::2] * SR * width).astype(int), speeds[side::2]
        )
        y += signal.oaconvolve(impulse, _sleeve(3 * side + int(forward)))[:n]
    y = band(y, 2400 if forward else 1650, 14300)
    return edge_env(np.tanh(y * 0.7), 0.001, 0.031)


def bronze(rng, v, kind="pedal"):
    """Coupled noisy modes of the hats, or a spreading crash at the peak."""
    crash = kind == "crash"
    loose = kind == "loose"
    t = timeline(2.12 if crash else 0.44 if loose else 0.19)
    count = 123 if crash else 43
    h = rng.uniform(0.98, 1.02)
    f = np.exp(rng.uniform(np.log(670 if crash else 1790), np.log(14980), count))
    damping = (2.4 if crash else 12 if loose else 36) * rng.uniform(0.84, 1.9, count)
    weights = np.minimum(f / 3800, 1) * np.exp(-f / 14900)
    plate = _strike(
        rng,
        t,
        np.stack(
            (
                f * h,
                weights * 1.4 / np.sqrt(count),
                damping * (1 + 0.38 * f / 9000),
                rng.uniform(-3, 3, count),
            ),
            axis=1,
        ),
    )
    # The diffused part of the cymbal rises after the metallic transient.
    fine = filtered_noise(rng, len(t), 3490, 15600)
    soft = filtered_noise(rng, len(t), 1560, 6580)
    attack = 0.024 if crash else 0.007 if loose else 0.0021
    loss = 2.73 if crash else 14.2 if loose else 34
    contact = filtered_noise(rng, len(t), 1310, 10120) * np.exp(-172 * t)
    y = 0.41 * plate + (0.39 * soft + 0.54 * fine) * np.exp(-loss * t) * (
        1 - np.exp(-t / attack)
    )
    y += contact * (0.22 + 0.12 * v)
    return edge_env(y, 0.0027 if crash else 0.00057, 0.25 if crash else 0.058)
