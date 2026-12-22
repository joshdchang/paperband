"""Low bow, a heel on floorboards and the sound of a palm catching a finger.

No samples. Excitation, hand pressure and the acoustic losses of each surface
live here. The performance is written separately in pocket.py.
"""

from __future__ import annotations

import numpy as np
from tools.tide.model import (
    add1,
    band,
    controls,
    edge_env,
    filtered_noise,
    hz,
    modes,
    timeline,
)


def waves(t, rng, table, bend=None, scatter=0.02):
    p = np.array(table, dtype=float)
    p[:, 0] *= rng.normal(1, scatter, len(p))
    p[:, 1] *= rng.uniform(0.9, 1.1, len(p))
    p[:, 2] *= rng.uniform(0.87, 1.13, len(p))
    p[:, 3] += rng.normal(0, 0.12, len(p))
    return modes(len(t), p, bend, step=48)


def hand(t, rng, hz):
    n = int(t[-1] * hz) + 2
    return np.interp(t, np.arange(n) / hz, rng.standard_normal(n)).astype("f")


def bow(rng, pitch, duration, gesture, force=1.0):
    """Slow pressure changes turn the lowest harmonics into audible wood.

    A high-impedance string carries a slow standing wave. Stick/slip adds a
    second, rougher band on top. The attack and damping of that band follow
    the bow hand independently, so a new low note needn't sound like a hit.
    """
    t = timeline(duration)
    x = t / duration
    c = controls(len(t), 48)
    short = gesture == "ghost"
    dark = gesture == "drag"
    fade = gesture == "wane"
    throw = gesture == "strike"
    f = hz(pitch)
    pitch_drift = (
        hand(c, rng, 3.6) * 1.45 + hand(c, rng, 6.7) * 0.89 + hand(c, rng, 52) * 0.4
    )
    # A little extra pressure bends the string sharp as the bow starts.
    pitch_drift += (11 if throw else 4) * np.exp(-c / 0.074)
    pitch_drift += 0.91 * np.sin(2 * np.pi * rng.uniform(3.4, 4.3) * c + rng.random())
    pitch_drift -= 3.7 * (c / duration) ** 4
    curve = 2 ** (pitch_drift / 1200.0)
    main = modes(
        len(t),
        [
            (f, 1, 0.021, -1.58),
            (f * 2.00036, 0.12 + 0.16 * np.clip((64 - f) / 31, 0, 1), 0.074, -0.32),
            (f * 3.00156, 0.076, 0.20, -0.38),
        ],
        curve,
        48,
    )
    # Model the bridge response with a broad low wooden resonance and
    # progressively weaker upper modes. The long wave stays in the centre.
    h = np.arange(2, 34)
    p = f * h * np.sqrt(1 + 5.9e-5 * h**2)
    edge = rng.uniform(0.081, 0.126)
    width = np.sinc(h * edge * 0.41)
    high = np.exp(-p / 967) * (0.41 + 0.59 * abs(np.sin(np.pi * h * edge))) * width
    body = (
        1
        + 0.45 * np.exp(-(((p - 189) / 52) ** 2))
        + 0.21 * np.exp(-(((p - 517) / 124) ** 2))
    )
    levels = 0.55 * high * body / h**1.17
    decay = 0.04 + np.minimum(h**1.31 * 0.004, 0.49)
    phase = -0.42 - 0.75 * h + rng.normal(0, 0.17, len(p))
    partials = modes(len(t), np.column_stack([p, levels, decay, phase]), curve, 48)
    friction = filtered_noise(rng, len(t), 215, 1370)
    grit = filtered_noise(rng, len(t), 874, 4170)
    pressure = np.clip(
        1 + 0.16 * hand(t, rng, 5.8) + 0.047 * hand(t, rng, 47), 0.38, 1.47
    )
    rub = (0.11 * friction + 0.041 * grit) * (0.58 + 0.42 * np.minimum(abs(main), 1.0))
    bite = partials * (0.81 + 0.17 * hand(t, rng, 3))
    # A bow change still excites the body at each end of the stroke.
    bite += rub * (0.54 + 0.93 * np.exp(-t / 0.184) + 0.47 * x**13)
    bite *= pressure
    if short:
        env = np.interp(x, [0, 0.21, 0.53, 0.82, 1], [0.14, 0.81, 1, 0.33, 0])
        attack = 0.21
        release = 0.37
    elif fade:
        env = np.exp(-1.64 * x)
        attack = 0.097
        release = 0.41
    elif dark:
        env = np.interp(x, [0, 0.4, 0.74, 1], [0.56, 1, 0.91, 0.63])
        attack = 0.29
        release = 0.46
    else:
        env = np.interp(x, [0, 0.095, 0.52, 0.81, 1], [0.86, 1, 0.93, 0.88, 0.79])
        attack = 0.024 if throw else 0.095
        release = 0.25
    contact = (0.14 if short else 0.62 if dark else 0.48) * (0.76 + 0.24 * force)
    body = main + bite * contact
    # A moving pickup and mild tape saturation add audible harmonics even to D1.
    drive = 0.65 + 0.27 * force
    z = (np.tanh((body + 0.123) * drive) - np.tanh(0.123 * drive)) * 0.79 + 0.31 * body
    drift = 1 + hand(t, rng, 2.2) * 0.021
    return edge_env(
        (z * env * drift).astype("f"),
        min(attack, duration * 0.24),
        min(release, duration * 0.36),
    )


def boot(rng, v, large=False):
    """Dead heel with a delayed, broad displacement of a suspended wood floor."""
    t = timeline(0.97 if large else 0.74)
    k = controls(len(t), 48)
    bend = (
        1
        + (0.43 + 0.54 * v) * np.exp(-k / 0.011)
        + (0.23 + 0.08 * v) * np.exp(-k / 0.052)
    )
    near = waves(
        t,
        rng,
        [
            (62, 0.62, 13.4, -1.21),
            (91, 0.37, 19.3, 0.34),
            (142, 0.32, 22.8, -1.68),
            (214, 0.23, 34, 0.86),
            (292, 0.12, 44.5, -1.43),
            (489, 0.093, 54, 1.11),
            (721, 0.056, 99, -0.96),
        ],
        bend,
        0.015,
    )
    planks = waves(
        t,
        rng,
        [
            (45.7, 0.91, 6.98 if large else 9.27, -0.88),
            (69.5, 0.41, 11.5, -1.17),
            (115, 0.23, 12.5, 0.62),
            (203, 0.11, 23.7, 0.09),
            (324, 0.08, 19.5, 0.94),
            (412, 0.059, 27, -0.54),
            (614, 0.047, 37, -1.39),
        ],
        1 + 0.10 * np.exp(-k / 0.058),
        0.011,
    )
    # Leather, the edge of the heel, then the sole coming to rest.
    grain = 0.155 * filtered_noise(rng, len(t), 164, 864) * np.exp(-t * 46)
    grain += 0.121 * filtered_noise(rng, len(t), 717, 3720) * np.exp(-t * 126)
    grain += 0.056 * filtered_noise(rng, len(t), 2063, 5340) * np.exp(-t * 292)
    y = near + 0.79 * grain
    add1(
        y,
        rng.uniform(0.014, 0.021),
        np.tanh(0.93 * planks) * (1 - np.exp(-t / 0.023)),
        1.28 if large else 0.91,
    )
    add1(y, rng.uniform(0.047, 0.061), grain, 0.32 * v)
    return edge_env(np.tanh(y * 1.28), 0.00104, 0.087)


def snap(rng, v):
    """A dry finger release followed by the lower, softer heel of the palm."""
    t = timeline(0.247)
    finger = waves(
        t,
        rng,
        [
            (744, 0.24, 127, 0.41),
            (1316, 0.26, 146, -0.7),
            (1780, 0.30, 151, -1.51),
            (2731, 0.19, 164, 0.6),
            (4116, 0.15, 221, -0.33),
        ],
        scatter=0.049,
    )
    palm = waves(
        t,
        rng,
        [
            (319, 0.41, 74, -0.4),
            (487, 0.43, 62, 0.81),
            (622, 0.37, 96, -1.27),
            (1021, 0.18, 117, 1.72),
            (1973, 0.17, 147, -0.77),
        ],
        scatter=0.075,
    )
    nail = filtered_noise(rng, len(t), 1330, 5260 + 1440 * v) * np.exp(-t * 176)
    flesh = filtered_noise(rng, len(t), 384, 2380) * np.exp(-t * 75)
    puff = filtered_noise(rng, len(t), 1910, 4300) * np.exp(-t * 33)
    y = 0.45 * finger + 0.33 * nail + 0.055 * puff
    add1(y, rng.uniform(0.0027, 0.0054), 0.68 * palm + 0.80 * flesh, 0.97)
    add1(y, rng.uniform(0.0087, 0.014), flesh + 0.23 * nail, 0.68)
    add1(y, rng.uniform(0.021, 0.032), palm + 0.24 * flesh, 0.15)
    return edge_env(np.tanh(y * 1.24), 0.00071, 0.037)


def swish(rng, dur, rough=False):
    """Quiet cloth and grit dragged into the step, with a few clustered contacts."""
    t = timeline(dur)
    x = t / dur
    env = np.sin(np.pi * np.clip(x, 0, 1)) ** 1.73
    grain = hand(t, rng, 47)
    grit = filtered_noise(rng, len(t), 758, 4720 if rough else 3270)
    dust = filtered_noise(rng, len(t), 2523, 8110)
    y = (0.22 * grit + 0.09 * dust) * env * (0.56 + 0.29 * grain) * x**1.21
    for _ in range(15 if rough else 7):
        u = rng.uniform(0.38, 0.85)
        tau = timeline(0.035)
        a = filtered_noise(rng, len(tau), 620, 3780)
        add1(
            y,
            dur * u,
            edge_env(a * np.exp(-tau * 178), 0.0014, 0.008),
            rng.uniform(0.08, 0.28),
        )
    return edge_env(band(y, 270, 8970), 0.014, 0.046)
