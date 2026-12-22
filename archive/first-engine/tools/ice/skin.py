"""A close pop kit for the acoustic arrangement. All sources generated here.

The profiles of the two skins, dry clicks and hands come from measuring the
attack and decay of the reference songs in octave fractions. No recording,
impulse response, session data, or ML model is loaded by this instrument.
"""

from functools import lru_cache
import numpy as np
from scipy import signal

SR = 48000
TAU = np.pi * 2


@lru_cache(16)
def _time(ms):
    t = np.arange(round(ms * SR / 1000)) / SR
    t.flags.writeable = False
    return t


@lru_cache(96)
def _bands(a, b, order):
    return signal.butter(order, (a, b), "bandpass", fs=SR, output="sos")


def _filter(x, lo, hi, order=2):
    return signal.sosfilt(_bands(lo, hi, order), x, axis=0)


def _grain(g, n, lo, hi, order=2):
    y = _filter(g.standard_normal(n), lo, hi, order)
    return y / max(1e-7, np.sqrt(y @ y / n))


def _curve(t, ms, values):
    return np.interp(t, np.asarray(ms) * 0.001, values)


def _phase(f):
    return TAU / SR * np.cumsum(f)


def _attack(t, d):
    return np.minimum(t / d, 1.0) ** 1.25


def _stage(x, side=None, wet=0.14, pan=0):
    """One common pair of room mics, with shorter path to the left wall."""
    y = x[:, None] * np.sqrt([1 - pan, 1 + pan])
    if side is not None:
        y[:, 0] += side
        y[:, 1] -= side
    if wet:
        bounce = _filter(x, 280, 7940)
        for dt, energy, p in [
            (3.76, 0.43, -0.83),
            (6.3, -0.39, 0.68),
            (10.73, 0.26, 0.46),
            (16.21, -0.23, -0.54),
            (23.02, 0.16, 0.74),
            (31.3, 0.13, -0.67),
            (43.89, 0.08, 0.16),
            (59.37, -0.056, 0.51),
            (78.41, 0.033, -0.61),
        ]:
            j = round(dt * 0.001 * SR)
            if j < len(y):
                y[j:, 0] += wet * energy * (1 - p) * bounce[:-j]
                y[j:, 1] += wet * energy * (1 + p) * bounce[:-j]
    return y


def _kick(v, g):
    """Membrane, the beater's tiny second bounce, and an open port.

    The strike starts high enough to be felt through little speakers. The
    low note arrives 30 ms later and clears the next eighth-note pickup.
    """
    t = _time(253)
    u = t * g.uniform(0.993, 1.011)
    force = 0.80 + 0.20 * v
    f0 = _curve(
        u,
        [0, 3, 8, 12, 17, 22, 29, 36, 47, 61, 77, 95, 122, 170, 230],
        [177, 151, 145, 141, 124, 98, 76, 61, 58, 54, 52.3, 49.5, 47.8, 46.5, 46],
    )
    # Keep the sub phase close from one stroke to the next.
    phase = _phase(f0 * (1 - (1 - force) * np.exp(-t / 0.013))) - 2.62
    a = _curve(
        u,
        [0, 3, 7, 12, 17, 24, 33, 43, 58, 69, 79, 90, 104, 114, 131, 164, 195, 245],
        [
            0,
            0.13,
            0.34,
            0.72,
            0.91,
            0.86,
            0.7,
            0.84,
            0.80,
            0.89,
            0.76,
            0.58,
            0.32,
            0.16,
            0.07,
            0.019,
            0.006,
            0,
        ],
    )
    skin = a * np.cos(phase)
    head = _curve(
        t,
        [0, 2, 4, 6, 9, 14, 17, 23, 37, 53],
        [0, 0.045, 0.29, 0.55, 0.48, 0.23, 0.15, 0.055, 0.021, 0],
    )
    p = _phase(
        _curve(t, [0, 3, 6, 10, 15, 22, 40], [506, 314, 242, 197, 172, 160, 151])
        * force
    )
    skin += head * np.cos(p - 5.27)
    body = (
        0.115
        * np.cos(_phase(212 + 54 * np.exp(-t / 0.038)) + 0.59)
        * _attack(t, 0.004)
        * np.exp(-t / 0.047)
    )
    # A little pressure-dependent asymmetry gives a second harmonic, even on
    # a laptop where the fundamental is attenuated.
    wet = skin + body + 0.074 * skin**2
    x = 0.954 * np.tanh((1.12 + 0.36 * v) * wet)
    x += 0.093 * np.sin(phase * 3 + 0.87) * a * (0.27 + np.exp(-t / 0.076))
    slap = _grain(g, len(t), 315, 1740, 2)
    tip = _grain(g, len(t), 1150, 3900, 3)
    x += (
        force
        * (0.13 * slap + 0.049 * v * tip)
        * _attack(t, 0.00172)
        * np.exp(-t / 0.0081)
    )
    x += (
        0.047
        * np.sin(TAU * 1330 * t + 26 * np.sin(t * 470))
        * np.exp(-(((t - 0.0056) / 0.0032) ** 2))
    )
    x += 0.079 * slap * _attack(t, 0.007) * np.exp(-t / 0.021)
    # The beater presses into a felt patch before it lifts. The first two
    # shell modes ring through the felt and catch the pitch of that contact.
    patch = 0.132 * np.sin(_phase(401 + 192 * np.exp(-t / 0.014)) + 0.22)
    patch += 0.061 * np.sin(_phase(893 + 319 * np.exp(-t / 0.009)) + 0.34)
    x += patch * _attack(t, 0.002) * np.exp(-t / 0.014)
    x += (
        0.188
        * (0.38 + 0.62 * v)
        * _grain(g, len(t), 415, 1620, 3)
        * _attack(t, 0.003)
        * np.exp(-t / 0.010)
    )
    x = _filter(x, 21, 11500, 1)
    return _stage(x, wet=0.074)


def _wood(v, g, rim):
    """A cupped finger click or the same hand with a stick across a hoop."""
    t = _time(161)
    x = np.zeros_like(t)
    side = np.zeros_like(t)
    # A succession of short, split modes gives the woody double contact.
    sharp = g.random() < 0.49
    strokes = (
        [
            (4.1, 1.33, 0.92, 1210, -91, 170),
            (8.5, 1.6, 0.58, 1490, -31, 238),
            (13.1, 1.49, 0.66, 1305, 31, 148),
            (18.9, 2.19, 0.22, 1242, -29, 208),
            (23.6, 1.21, 0.23, 1810, 73, 221),
        ]
        if sharp
        else [
            (5.2, 1.66, 0.99, 1340, 26, 299),
            (10.2, 2.08, 0.47, 1140, -28, 148),
            (21.3, 1.85, 0.31, 1750, 54, 201),
            (33.2, 1.68, 0.15, 1717, 31, 244),
        ]
    )
    touch = 0.975 + 0.027 * v + g.normal(0, 0.009)
    for start, dur, power, hz, skid, b in strokes:
        s = 1000 * t - start - g.normal(0, 0.147)
        f = touch * hz + g.normal(0, 13) + skid * 0.5 * s
        a, beta = g.uniform(-np.pi, np.pi, 2)
        z = (
            power
            * np.exp(-0.5 * (s / dur) ** 2)
            * (
                0.81 * np.sin(TAU * 0.001 * s * (f - 0.63 * b) + a)
                + 0.59 * np.sin(TAU * 0.001 * s * (f + b) + beta)
            )
        )
        x += z
        side += z * g.uniform(-0.066, 0.066)
    grain = _grain(g, len(t), 690, 2660 if not rim else 4460, 3)
    x += 0.19 * grain * _attack(t, 0.0024) * np.exp(-t / 0.0092)
    # A few milliseconds of lower wood prevent a pinched, all-treble tick.
    grain2 = _grain(g, len(t), 492, 1270, 3)
    x += 0.29 * grain2 * _attack(t, 0.0028) * np.exp(-t / 0.0135)
    x += (
        0.24
        * np.sin(_phase(717 + 117 * np.exp(-t / 0.003)))
        * _attack(t, 0.0021)
        * np.exp(-t / 0.011)
    )
    if rim:
        span = 0.022 * max(0.45, v**0.47)
        x *= 0.73
        # A whack on the hoop and a muted head just below it.
        for hz, amp, life in [
            (348, 0.29, 1.05),
            (586, 0.39, 0.91),
            (808, 0.21, 1.08),
            (1122, 0.29, 0.55),
            (1842, 0.34, 0.49),
            (2692, 0.23, 0.42),
            (3910, 0.16, 0.35),
            (4975, 0.104, 0.29),
        ]:
            p = g.uniform(-np.pi, np.pi)
            f = hz * touch + g.normal(0, 1.21)
            x += (
                amp
                * np.sin(TAU * f * t + p)
                * np.exp(-t / (span * life))
                * _attack(t, 0.0008)
            )
        x += 0.42 * grain * _attack(t, 0.00093) * np.exp(-t / 0.0117)
        x += 0.44 * grain2 * _attack(t, 0.0014) * np.exp(-t / 0.0162)
        x += (
            0.14
            * _grain(g, len(t), 2250, 8260, 3)
            * _attack(t, 0.0018)
            * np.exp(-t / 0.0147)
        )
        side += (
            0.055
            * _grain(g, len(t), 991, 4510)
            * _attack(t, 0.001)
            * np.exp(-t / 0.021)
        )
    if not rim:
        x = _filter(x, 280, 3650, 2)
    return _stage(np.tanh(x * 1.14), side, wet=0.32 if rim else 0.19)


def _palms(v, g, n):
    """Staggered fingers and heels of three hands in a short bright room."""
    t = np.arange(n) / SR
    x = np.zeros(n)
    side = np.zeros(n)
    high = _grain(g, n, 1630, 7650)
    middle = _grain(g, n, 590, 1970, 3)
    for number, (dt, s, power, pan) in enumerate(
        [
            (0.8, 4.4, 0.82, -0.24),
            (3.4, 3.9, 1.0, 0.15),
            (6.8, 6.2, 0.81, 0.33),
            (10.8, 6.2, 0.93, -0.38),
            (14.6, 6.7, 0.61, -0.19),
            (20.9, 7.1, 0.42, 0.52),
            (29.4, 7.8, 0.18, -0.61),
            (34.9, 9.0, 0.12, 0.22),
        ]
    ):
        j = round((dt + g.uniform(-0.46, 0.46)) * 0.001 * SR)
        u = t[: n - j]
        hi = high[: len(u)] if number % 2 else high[j:]
        mid = middle[j:] if number % 3 else middle[: len(u)]
        attack = power * _attack(u, 0.00046) * np.exp(-u / (s * 0.001))
        z = attack * (0.29 * hi * (0.53 + 0.47 * v) + 0.84 * mid)
        x[j:] += z
        side[j:] += z * pan
    palms = _grain(g, n, 420, 1360)
    x += 0.49 * palms * _attack(t, 0.0025) * np.exp(-t / 0.014)
    x += 0.116 * _grain(g, n, 834, 5200) * _attack(t, 0.014) * np.exp(-t / 0.037)
    side += 0.131 * _grain(g, n, 870, 4110) * _attack(t, 0.013) * np.exp(-t / 0.043)
    return x, side


def _snare(v, g, clap):
    t = _time(265 if clap else 354)
    hands, side = _palms(v, g, len(t))
    if clap:
        return _stage(np.tanh(0.86 * hands), 0.797 * side, wet=0.325)
    stiff = g.uniform(0.978, 1.019)
    body = np.zeros_like(t)
    for hz, power, ms, shift in [
        (185, 1.0, 36, 52),
        (297, 0.44, 31, 57),
        (391, 0.32, 28, 38),
        (527, 0.32, 19, 32),
        (767, 0.21, 16, 60),
        (1094, 0.13, 15, 70),
        (1591, 0.09, 19, 90),
        (2370, 0.07, 11, 210),
    ]:
        f = hz * stiff + shift * v * np.exp(-t / 0.0066)
        body += (
            power * np.sin(_phase(f) + g.uniform(-0.6, 0.6)) * np.exp(-t / (ms * 0.001))
        )
    body *= _attack(t, 0.00096)
    # The wire pack goes taut twice, when the bottom skin moves down and back.
    wires = _grain(g, len(t), 1240, 7600, 3)
    brass = _grain(g, len(t), 5660, 12800, 3)
    paper = _grain(g, len(t), 436, 2190, 3)
    stretch = 0.56 + 0.44 * v
    cloth = (0.192 * wires + 0.229 * paper + 0.079 * brass * v) * np.exp(
        -t / (0.048 * stretch)
    )
    flutter = 0.77 + 0.23 * np.sin(TAU * 198 * t + 0.71) * np.exp(-t / 0.012)
    cloth *= (
        _curve(
            t,
            [0, 1.2, 3.4, 6.8, 12.8, 17, 33, 60, 84, 114, 167],
            [0, 0.91, 0.73, 0.53, 1.12, 0.91, 0.90, 0.91, 0.68, 0.38, 0],
        )
        * flutter
    )
    # Several wire resonances bend briefly as the bottom head stretches.
    wire = np.zeros_like(t)
    for hz in [1321, 1710, 1961, 2452, 2818, 3664, 4011, 5161, 6724, 7419]:
        f = hz * g.uniform(0.92, 1.08)
        p = _phase(f * (1 + 0.067 * np.exp(-t / 0.009)))
        wire += np.sin(p + g.uniform(-np.pi, np.pi)) * 0.026
    buzz = 0.24 * paper + 0.11 * brass + 0.11 * wires + wire
    buzz *= np.sin(TAU * 103 * t + 1.74) ** 2 * _attack(t, 0.0019) * np.exp(-t / 0.025)
    knock = _grain(g, len(t), 327, 1370) * _attack(t, 0.0012) * np.exp(-t / 0.021)
    x = 0.57 * body + 0.83 * cloth + 0.33 * hands + buzz + 0.198 * knock
    x = np.tanh(x * 1.24)
    x = _filter(x, 92, 9980, 2)
    side = side * 0.33 + 0.109 * _grain(g, len(t), 1790, 9060) * _attack(
        t, 0.008
    ) * np.exp(-t / 0.051)
    return _stage(x, side, wet=0.335)


def _tom(v, g):
    t = _time(623)
    stiff = g.uniform(0.988, 1.012)
    y = np.zeros_like(t)
    for hz, power, sec, shift in [
        (109.8, 1.0, 0.107, 37),
        (171, 0.39, 0.083, 35),
        (213, 0.19, 0.089, 25),
        (244, 0.21, 0.058, 40),
        (327, 0.18, 0.035, 51),
        (460, 0.1, 0.039, 59),
        (644, 0.14, 0.017, 23),
        (883, 0.05, 0.019, 36),
    ]:
        f = hz * stiff + shift * (0.65 + 0.35 * v) * np.exp(-t / 0.024)
        p = _phase(f)
        y += power * np.sin(p) * np.exp(-t / (sec * (0.75 + 0.25 * v)))
    stick = _grain(g, len(t), 830, 4020)
    y += stick * 0.22 * v * np.exp(-t / 0.012)
    y += _grain(g, len(t), 250, 980) * 0.14 * np.exp(-t / 0.039)
    x = np.tanh(0.94 * y * _attack(t, 0.00166))
    return _stage(x, wet=0.42, pan=-0.112)


def _sand(v, g, long):
    """Two thin disks rattle as the hand closes them."""
    t = _time(335 if long else 164)
    span = (0.051 if long else 0.0177) * g.uniform(0.88, 1.1) * (0.79 + 0.21 * v)
    x = _grain(g, len(t), 4950, 11230, 4)
    teeth = _grain(g, len(t), 8110, 14910, 4)
    cloth = _grain(g, len(t), 2790, 7510, 4)
    jingle = np.zeros(len(t))
    for hz in (4387, 5270, 5721, 7017, 8443, 9300, 10213, 11733, 13009, 15116):
        p = _phase(hz * g.uniform(0.961, 1.043) * (1 + 0.011 * np.exp(-t / 0.009)))
        jingle += g.uniform(0.061, 0.18) * np.sin(p + g.uniform(-np.pi, np.pi))
    # Two rattles as the hand reverses, with a slight opening on a hard hit.
    return_hit = g.uniform(0.008, 0.017)
    env = _attack(t, 0.0018) * np.exp(-t / span)
    env += np.exp(-abs(t - return_hit) / (0.0058 if long else 0.0043)) * 0.46
    a = 0.71 * x + 0.49 * teeth * (0.45 + 0.55 * v) + 0.37 * cloth + 0.84 * jingle
    side = 0.27 * _grain(g, len(t), 5410, 12760) * env
    # Each disk has a slightly different travel before the edges meet again.
    # Give the low pressure strokes less top, near a brush through the wire.
    dry = a * env
    for delay, reflection in [
        (0.00077, 0.17),
        (0.00131, -0.18),
        (0.0023, 0.16),
        (0.00317, -0.103),
    ]:
        k = round(SR * delay * g.uniform(0.91, 1.09))
        dry[k:] += a[:-k] * env[:-k] * reflection
    return _filter(_stage(dry, side, wet=0.18, pan=0.204), 2040, 12710, 2)


def _plate(v, g, rise):
    """A small, thin plate. A darker spread of modes outlasts the white flash."""
    t = _time(2000 * 60 / 126 if rise else 1830)
    n = len(t)
    bass = _grain(g, n, 905, 2980, 4)
    mids = _grain(g, n, 2840, 6570, 4)
    air = _grain(g, n, 5230, 12500, 3)
    y = np.zeros(n)
    side = np.zeros(n)
    # Struck radial modes, circles and orthogonal splits. The low and high
    # surfaces approach one another as the initial tension relaxes.
    for j, hz in enumerate(np.geomspace(934, 11900, 37)):
        f = hz * g.uniform(0.955, 1.045)
        u = f * t + f * 0.00092 * v * (1 - np.exp(-t / 0.039))
        ring = np.sin(TAU * u + g.uniform(-np.pi, np.pi))
        mode = ring * np.exp(-t / (g.uniform(0.12, 0.41) / (1 + hz / 28000)))
        y += mode * 0.107
        side += mode * g.uniform(-0.12, 0.12)
    eb = np.exp(-t / 0.365) * _attack(t, 0.051)
    em = np.exp(-t / 0.276) * _attack(t, 0.028)
    ea = np.exp(-t / 0.196) * _attack(t, 0.012)
    smudge = _grain(g, n, 4400, 6470, 5)
    # A few midrange groups peak later than the strike. As the plate
    # wobbles, their relative weight swaps between the two microphones.
    wobble = np.sin(37.1 * t + 0.46 * np.sin(23.2 * t))
    shimmer = smudge * em * (0.74 + (0.12 + 0.13 * np.exp(-t / 0.17)) * wobble)
    flash = air * ea * (0.71 + 0.18 * v)
    bell = _attack(t, 0.014) * np.exp(-t / 0.435)
    wash = mids * em
    y = y * _attack(t, 0.004) + 0.85 * bass * eb + 0.891 * wash + flash + shimmer
    side = side * _attack(t, 0.016) + 0.712 * _grain(g, n, 2030, 8500) * em
    side += 0.279 * shimmer * wobble
    # Bending waves reflect off the bell and the two rims.
    img = y.copy()
    for k, coef in [
        (27, -0.18),
        (46, 0.22),
        (81, -0.13),
        (147, 0.14),
        (175, -0.16),
        (368, 0.14),
        (700, -0.116),
    ]:
        y[k:] += coef * img[:-k]
    if rise:
        y = 1.22 * y - 0.71 * bass * eb + 0.65 * shimmer
        opening = _curve(
            t,
            [0, 21, 105, 192, 310, 470, 830, 1000],
            [0.9, 0.93, 1.07, 1.1, 0.98, 0.31, 0.13, 0],
        )
        y *= opening
        side *= opening
    else:
        y += (0.225 * _grain(g, n, 3640, 5060, 3) + 0.28 * bass) * bell
        y += 0.32 * mids * _attack(t, 0.0006) * np.exp(-t / 0.007)
        y += 0.23 * air * _attack(t, 0.0006) * np.exp(-t / 0.019)
    x = _filter(_stage(y, side, wet=0.32), 1100, 12050, 3)
    if rise:
        x = x[::-1].copy()
        x *= np.minimum(1.0, t[:, None] / 0.17)
    return x


# The first 80 ms set the balance of the kit. Peak-safe soft shoulders keep
# surprising grain or an off-centre pair of hits from stealing the downbeat.
_LEVELS = {
    "kick": (0.451, 0.93),
    "snare": (0.154, 0.725),
    "clap": (0.069, 0.455),
    "rim": (0.077, 0.462),
    "click": (0.062, 0.412),
    "tom": (0.246, 0.762),
    "hat": (0.025, 0.161),
    "open": (0.047, 0.227),
    "crash": (0.081, 0.404),
    "swell": (0.077, 0.346),
}


def hit(name: str, velocity: float = 1.0, seed: int = 0):
    """Return a new 48 kHz (frame, 2) float32 sound, aligned at the hand motion.

    velocity is from 0 to 1. The optional 'swell' ends on the desired beat
    and should be placed two beats early at 126 BPM. No other anticipations.
    """
    if name not in _LEVELS:
        raise ValueError(f"Choose a drum in {tuple(_LEVELS)}")
    if not np.isfinite(velocity) or not 0 <= velocity <= 1:
        raise ValueError("velocity must be between zero and one")
    v = float(velocity)
    g = np.random.default_rng(int(seed) % (1 << 64))
    if name == "kick":
        y = _kick(v, g)
    elif name == "tom":
        y = _tom(v, g)
    elif name in ("hat", "open"):
        y = _sand(v, g, name == "open")
    elif name in ("rim", "click"):
        y = _wood(v, g, name == "rim")
    elif name in ("crash", "swell"):
        y = _plate(v, g, name == "swell")
    else:
        y = _snare(v, g, name == "clap")
    ref, cap = _LEVELS[name]
    start = y[-3840:] if name == "swell" else y[:3840]
    y *= ref / max(1e-9, np.sqrt(np.mean(start * start)))
    y = cap * np.tanh(y / cap)
    y *= min(1, v**1.15)
    y[:14] *= np.linspace(0, 1, 14)[:, None]
    end = round(SR * (0.003 if name == "swell" else 0.009))
    y[-end:] *= np.linspace(1, 0, end)[:, None]
    return np.ascontiguousarray(y, dtype="f")
