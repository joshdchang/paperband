"""A six-string, its two transverse polarizations, and a radiating wooden box."""

from functools import lru_cache
import numpy as np
from scipy import signal
from .model import (
    SR,
    hz,
    controls,
    modes,
    edge_env,
    band,
    filtered_noise,
    timeline,
    add1,
)

# Written as fret numbers above a capo at 1. The open E-shape shares
# three ringing strings with the suspended F. The bass plays the inversions.
OPEN = (41, 46, 51, 56, 60, 65)
GRIPS = {
    "F": "022100",
    "F/A": "022100",
    "F/C": "x22100",
    "Fadd9": "024100",
    "Fsus2": "024400",
    "Bb": "x02220",
    "Bbmaj7": "x02120",
    "Bbadd9": "x02420",
    "Bbm": "x02210",
    "C": "x24442",
    "Csus4": "x24452",
    "Gm7": "242222",
    "Dm7": "x46454",
    "Dm/F": "046454",
    "A7/C#": "4x454x",
    "G/B": "2x4322",
    "Dbmaj7": "x32000",
    "Ebadd9": "xx0230",
}


def voicing(name):
    return [None if q == "x" else OPEN[i] + int(q) for i, q in enumerate(GRIPS[name])]


def string_note(
    p,
    s,
    length,
    vel,
    pos,
    rng,
    electric=False,
    up=False,
    muted=False,
    stop=0.03,
    extra=0.0,
    bass=False,
):
    # Displaced-string wave equation with a finite plectrum width. The
    # derivative at the saddle gives bridge force, and a magnetic pickup
    # senses velocity at two small points on the speaking length instead.
    n = round(length * SR)
    if n < 96:
        return np.zeros(n, "f")
    t = controls(n)
    cents = extra + rng.normal(0, 0.84) + (-2.1, 0.44, 0.96, -1.8, 1.29, -0.71)[s]
    f = hz(p + cents / 100)
    stiff = [0.000089, 0.000062, 0.000043, 0.000036, 0.000021, 0.000013][s] * 2 ** (
        (p - OPEN[s]) / 7.5
    )
    if bass:
        stiff = 0.000091
    count = min(128, int(15300 / f))
    m = np.arange(1, count + 1, dtype="d")
    freq = f * m * np.sqrt((1 + stiff * m * m) / (1 + stiff))
    m = m[freq < 17500]
    freq = freq[: len(m)]
    # Initial velocity and displacement. Pick location moves with fret and arm.
    fret_scale = 2 ** ((p - OPEN[s]) / 12.0) if not bass else 1
    pluck = min(pos * fret_scale, 0.44)
    a = np.sin(np.pi * pluck * m) / (m * np.sin(np.pi * pluck))
    a *= np.sinc(m * rng.uniform(0.003, 0.013)) ** 2
    # The pick yields as it leaves the string, smoothing consecutive pulses.
    corner = (3400 if not electric else 2930) * (0.66 + 0.94 * vel)
    if bass:
        corner = 1330
    a *= (1 + (freq / corner) ** 2) ** (-0.48)
    a *= rng.lognormal(0, 0.105, count if len(m) == count else len(m))
    if electric or bass:
        x = 0.17 if bass else 0.223 if not up else 0.211
        a *= (
            0.76 * np.sin(np.pi * m * x * fret_scale)
            + 0.14 * np.sin(np.pi * m * 0.105 * fret_scale)
            + 0.25 * np.sin(np.pi * m * 0.047 * fret_scale)
        ) / 0.584
        a *= np.sinc(m * 0.019 * fret_scale)
    # Loss is faster for short-wavelength disturbances and on body resonances.
    drag = (
        (1.26 - 0.075 * s if not electric else 0.77)
        + 0.00066 * freq
        + 0.000000105 * freq**2
    )
    if not electric:
        for cf, bw, d in [
            (101, 8, 0.62),
            (191, 16, 1.01),
            (222, 19, 0.7),
            (397, 19, 0.8),
            (551, 29, 0.64),
        ]:
            drag += d / (1 + ((freq - cf) / bw) ** 2)
    else:
        drag *= 0.51
    if bass:
        drag = 0.83 + 0.0018 * freq
    drag *= rng.uniform(0.88, 1.14) * rng.uniform(0.86, 1.16, len(m))
    if muted:
        drag += 8.5 + 0.003 * freq
    # Nonparallel motion around the equilibrium position leaves a second,
    # quieter and longer tail. Beating rates differ across the strings.
    phase = rng.normal(0, 0.023, len(m)) * m**0.54 - np.pi * m * pluck * 0.87
    if up:
        phase += np.pi
    table = np.column_stack((freq, a, drag, phase))
    w = min(9, len(m))
    sec = table[:w].copy()
    sec[:, 0] += freq[:w] * rng.uniform(0.00038, 0.00179) * rng.choice([-1, 1])
    sec[:, 1] *= rng.uniform(0.1, 0.33, w)
    sec[:, 2] *= 0.63
    sec[:, 3] += rng.uniform(-1.4, 1.4, w)
    # Short, initially sharp pitch excursion with string tension. Slow drift
    # stays below a few cents, specific to the tension in this stroke.
    pitch = vel**1.85 * rng.uniform(7.3, 16.7) * np.exp(
        -t / 0.046
    ) + vel * 2.3 * np.exp(-t / 0.18)
    pitch += rng.uniform(0.36, 1.52) * np.sin(
        rng.uniform(14.0, 25.0) * t + rng.uniform(-3, 3)
    )
    y = modes(n, np.vstack((table, sec)), np.exp2(pitch / 1200))
    edge_env(y, rng.uniform(0.00013, 0.00064), min(stop, 0.44 * length))
    if not bass:
        # Intermittent contact with the next fret. As the vibration drops
        # beneath the clearance this nonlinearity takes itself out of circuit.
        a = min(n, round(SR * 0.132))
        lin = np.arange(a) / SR
        displacement = np.sin(2 * np.pi * f * lin + rng.uniform(-0.24, 0.24))
        b = np.maximum(
            0, displacement + 0.22 * y[:a] - rng.uniform(0.87, 1.12) - lin * 6.7
        )
        rattle = band(b, 1050, 11500) * rng.uniform(0.53, 1.0)
        y[:a] += rattle * vel**1.63
    return y * vel**1.17


@lru_cache(4)
def body(ear):
    # Port, main plate, air/back, braces and high order modes of the top.
    # The two microphones observe different positions on one soundboard.
    rng = np.random.default_rng(39208)
    f = [
        99.8,
        179.6,
        202.8,
        229.5,
        272.0,
        336.0,
        379.0,
        433.0,
        524.0,
        593.0,
        689.0,
        754.0,
        831.0,
        943.0,
        1060.0,
        1216.0,
        1341.0,
    ]
    q = [9, 17, 22, 25, 17, 20, 29, 19, 21, 22, 25, 32, 18, 29, 23, 14, 26]
    gains = [
        1.17,
        1.38,
        1.47,
        1.66,
        0.42,
        1.06,
        0.97,
        0.54,
        0.51,
        0.46,
        0.52,
        0.39,
        0.36,
        0.46,
        0.41,
        0.34,
        0.32,
    ]
    for k in range(62):
        freq = 1460 * 1.034**k * rng.uniform(0.973, 1.027)
        f.append(freq)
        q.append(rng.uniform(18, 56))
        gains.append(rng.uniform(0.13, 0.45) * (freq / 1460) ** (-0.14))
    impulse = np.zeros(round(0.224 * SR))
    impulse[0] = 1
    ir = impulse * (0.29 + 0.035 * ear)
    for i, (fr, bw, gain) in enumerate(zip(f, q, gains)):
        num, den = signal.iirpeak(fr, bw, fs=SR)
        wave = signal.lfilter(num, den, impulse)
        mic = (1 + ear * rng.uniform(-0.34, 0.34)) * (
            1 if i < 8 else rng.choice([-1, 1])
        )
        shift = (
            0 if i < 4 else round(rng.uniform(0.00005, 0.00067) * SR * (1 + ear * 0.13))
        )
        ir[shift:] += wave[: len(wave) - shift] * gain * mic
    return edge_env(ir.astype("f"), 0, 0.04)


def wood(x):
    y = np.empty_like(x)
    for i in (0, 1):
        y[:, i] = signal.oaconvolve(x[:, i], body(i * 2 - 1))[: len(x)]
    return band(y, 73, 14300)


def contact(bus, when, vel, rng, s, hard=1.0):
    # Friction builds while the plectrum loads the string, then rapidly fades.
    dt = rng.uniform(0.0027, 0.0088)
    t = timeline(0.054 + dt) - dt
    grain = filtered_noise(rng, len(t), 1640, 11600)
    brush = filtered_noise(rng, len(t), 450, 2780)
    env = np.exp(-np.abs(t) / np.where(t < 0, dt * 0.37, 0.0068))
    y = env * (0.107 * brush + 0.33 * grain)
    k = 2 * np.pi * rng.uniform(490, 1010)
    y += np.sin(k * t) * 0.08 * env
    add1(bus, when - dt, edge_env(y, 0.0012, 0.003), vel * hard * (1.2 - 0.08 * s))


def release(bus, start, distance, rng, force):
    n = min(0.24, 0.059 + 0.019 * abs(distance))
    t = timeline(n)
    u = t / n
    # Ribbed windings turn a short left-hand slide into a rising and falling chirp.
    fr = rng.uniform(960, 1530) + rng.uniform(570, 1440) * np.sin(np.pi * u) ** 1.92
    phase = np.cumsum(fr * 2 * np.pi / SR, dtype="d")
    y = (
        np.sin(phase)
        + 0.39 * np.sin(2 * phase + 0.71)
        + 0.17 * np.sin(3 * phase - 0.42)
    )
    y += 1.21 * filtered_noise(rng, len(t), 1090, 6680) + 0.78 * filtered_noise(
        rng, len(t), 260, 1250
    )
    y *= np.sin(np.pi * u) ** 2 * (1 + 0.44 * np.sin(119 * t))
    add1(bus, start - n, y, force * rng.uniform(0.033, 0.074))
