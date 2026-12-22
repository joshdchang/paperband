"""A set of steel strings, their bridge and the wooden box.

Every gesture starts with a fret, a displacement and a time of release. The
fast transverse plane, the slower one and the contact noise are radiated
through different paths. The renderer needs no instrument library.
"""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy import signal

from soundings import SR
from soundings.dsp import db, band, put, room
from tools.tide.model import (
    add1,
    bell,
    controls,
    edge_env,
    filtered_noise,
    fx,
    hz,
    modes,
    shelf,
    timeline,
)

# Low to high. Each instrument gets its own stable intonation.
OPEN = (40, 45, 50, 55, 59, 64)
OFFSETS = (
    (-1.2, 0.62, -1.55, 1.65, -2.39, 0.33),
    (1.36, -1.64, 0.13, -1.1, 1.43, 1.85),
)


@dataclass
class Pluck:
    start: float
    string: int
    pitch: int
    force: float
    stop: float
    kind: str
    location: float
    release: float = 0.042
    mute: float = 0.0
    grip: tuple = ()
    lift: float = 0.0


def note(e, rng, secondary):
    s, p, v = e.string, e.pitch, e.force
    n = round(SR * (e.stop - e.start))
    t = controls(n)
    fret = p - OPEN[s]
    f = hz(p)
    bare = e.kind in ("thumb", "finger")
    up = e.kind in ("up", "finger", "pull")
    slur = e.kind in ("hammer", "pull")
    # A pluck with a fixed distance from the saddle moves closer to the
    # middle of the speaking length high on the neck.
    x = np.clip(e.location * 2 ** (fret / 12), 0.064, 0.47)
    stiff = (0.000062, 0.000043, 0.000033, 0.000027, 0.000018, 0.000013)[s] * 2 ** (
        fret / 7.9
    )
    m = np.arange(1, int(14100 / f) + 1, dtype="d")
    freq = f * m * np.sqrt((1 + stiff * m * m) / (1 + stiff))
    freq = freq[freq < 16900]
    m = m[: len(freq)]
    if slur:
        x = 0.892 if e.kind == "hammer" else 0.835
    # Spatial Fourier series of the two straight portions of displaced wire,
    # differentiated at the bridge. A yielding contact damps the upper edge.
    a = np.sin(np.pi * x * m) / (m * np.sin(np.pi * x))
    a *= np.sinc(m * (0.01 if bare else 0.004) * 2 ** (fret / 12)) ** 2
    roll = (1880 if bare else 4790) * (0.65 + 0.83 * v)
    a *= ((1 + (freq / roll) ** 2) / (1 + (f / roll) ** 2)) ** (-0.58)
    a *= ((1 + (freq / 303.0) ** 2) / (1 + (f / 303.0) ** 2)) ** (-0.22)
    # The shallow body and the pick-driven treble radiate more effectively
    # than the large plate at grazing incidence. High partials keep a halo
    # after the darker part of the brush has disappeared.
    a *= db(
        np.interp(
            freq,
            [0, 335, 553, 785, 1200, 1890, 2390, 3400, 4200, 6600, 9230, 16000],
            [0, 0, -5.3, -5.2, -1.4, -1.9, -3.37, 1.59, 7.92, 12.7, 12.67, 7.24],
        )
    )
    a *= rng.lognormal(0, 0.145, len(a))
    # Longitudinal ringing is strongest on the first excursion. Inharmonicity
    # and the two slightly split transverse families give a living sustain.
    phase = -np.pi * m * x * rng.uniform(0.69, 0.89) + rng.normal(0, 0.163, len(a))
    if up:
        phase += np.pi
    # Imperfect isolation at the saddle drains more energy into body modes.
    loss = 1.19 + 0.00047 * freq + 0.000000035 * freq**2
    for fc, bw, g in [
        (98, 7, 0.37),
        (185, 14, 0.82),
        (214, 16, 0.71),
        (276, 22, 0.46),
        (412, 27, 0.42),
    ]:
        loss += g / (1 + ((freq - fc) / bw) ** 2)
    loss *= rng.uniform(0.87, 1.13, len(m)) * rng.uniform(0.87, 1.14)
    loss += e.mute * (8.9 + 0.0016 * freq)
    table = np.column_stack((freq, a, loss, phase))
    # The slow plane starts out almost in quadrature. As the vibration
    # decays it takes over, moving the apparent source across the body.
    w = min(len(m), int(6380 / f) + 1)
    other = table[:w].copy()
    other[:, 0] *= 1 + rng.choice([-1.0, 1.0]) * rng.uniform(
        0.00053, 0.00205
    ) * rng.uniform(0.83, 1.18, w)
    other[:, 1] *= rng.uniform(0.17, 0.39, w)
    other[:, 2] *= rng.uniform(0.57, 0.81, w)
    other[:, 3] += rng.uniform(0.61, 1.96, w)
    cents = OFFSETS[secondary][s] + rng.normal(0, 0.97) + min(fret * 0.27, 2.1)
    curve = cents + v**1.7 * rng.uniform(8.0, 21.0) * np.exp(-t / 0.047)
    curve += rng.uniform(0.7, 2.4) * v * np.exp(-t / 0.29)
    curve += rng.uniform(0.36, 1.44) * np.sin(
        t * rng.uniform(11.0, 21.0) + rng.normal()
    )
    if slur:
        curve += (-11 if e.kind == "hammer" else 17) * np.exp(-t / 0.018)
    z = modes(n, np.vstack((table, other)), np.exp2(curve / 1200))
    # Near the fret clearance, occasional short collisions decay out of the
    # signal as the amplitude drops below the fret crown.
    contact = rng.uniform(0.34, 0.68)
    if v > 0.54 and s < 5:
        k = min(n, round(0.083 * SR))
        u = np.arange(k) / SR
        hit = np.maximum(
            0,
            np.sin(2 * np.pi * f * u + 0.4) + 0.15 * z[:k] + v * 0.21 - 1.14 - u * 3.4,
        )
        z[:k] += band(hit, 1110, 11120) * contact
    edge_env(z, 0.00057 if bare else 0.00026, e.release)
    z *= v**1.27 * (1.05, 1.07, 1.1, 1.0, 0.93, 0.75)[s]
    return z


def touch(e, rng, air, bridge):
    # The finger and the pick are heard separately through the air and the
    # soundboard. Begin the scrape before the string snaps free.
    s, v = e.string, e.force
    thumb = e.kind == "thumb"
    finger = e.kind == "finger"
    slur = e.kind in ("hammer", "pull")
    up = e.kind in ("up", "pull")
    d = rng.uniform(0.005, 0.012) * (1.35 if thumb else 1.05 if finger else 0.69)
    t = timeline(d + 0.064) - d
    env = np.where(t < 0, np.clip(1 + t / d, 0, None) ** 1.4, np.exp(-t / 0.0061))
    swish = filtered_noise(rng, len(t), 720, 3690)
    tip = filtered_noise(rng, len(t), 3370, 11970)
    grain = filtered_noise(rng, len(t), 150, 1030)
    lift = rng.uniform(0.66, 1.39)
    # Periodic corrugations on wound strings move under the nail.
    ribs = (
        np.sin(
            2
            * np.pi
            * t
            * (rng.uniform(911, 1650) + 0.5 * t * rng.uniform(1.1e4, 4.6e4))
        )
        if s < 4
        else 0
    )
    y = (
        0.113 * swish + (0.053 if thumb else 0.132) * tip + 0.13 * grain + 0.033 * ribs
    ) * env
    y *= v * lift * (0.3 if slur else 0.67 if thumb else 0.81 if finger else 1)
    add1(air, e.start - d, y)
    # Mechanical impulses drive the box even for a damped note.
    flip = 1 if up else -1
    load = np.exp(-((t / rng.uniform(0.00057, 0.00116)) ** 2))
    load -= 0.45 * np.exp(-(((t + 0.0027) / 0.00171) ** 2))
    pressure = v * (0.73 if thumb or slur else 0.42 if s < 3 else 0.25)
    z = load * flip * pressure + 0.54 * y
    add1(bridge, e.start - d, z)
    if e.release < 0.036 and e.stop - e.start > 0.073:
        add1(bridge, e.stop - 0.008, -z, 0.135)


def resonance(e, bridge):
    """A strike can start a second string if one of its modes is close.

    A pair of decaying exponentials represents slow energy exchange, so
    this response starts at zero. Damp these modes as the hand changes grip.
    """
    if not e.grip or e.mute > 0.24 or e.force < 0.36:
        return
    n = round(SR * min(1.89, e.lift - e.start))
    if n < SR // 10:
        return
    src = hz(e.pitch)
    pos = e.location * 2 ** ((e.pitch - OPEN[e.string]) / 12)
    dest = []
    for i, p in enumerate(e.grip):
        if p is None or i == e.string:
            continue
        f = hz(p + OFFSETS[0][i] * 0.01)
        for h in (1, 2, 3, 4, 5, 6, 8):
            target = f * h
            k = max(1, round(target / src))
            tuning = abs(target - k * src)
            if tuning > 2.7 + target * 0.0033:
                continue
            width = 1.36 + 0.00257 * target
            gain = 0.076 * e.force * np.sin(k * pos * np.pi) / (k**0.65 * h**0.39)
            gain /= 1 + (tuning / width) ** 2
            gain *= 1 if p == OPEN[i] else 0.77
            phase = 0.31 * i
            dest.append((target, gain, 1.06 + 0.00079 * target, phase))
            dest.append((target, -gain, 9.43 + 0.00079 * target, phase))
    if dest:
        add1(bridge, e.start, edge_env(modes(n, dest), 0.006, 0.084))


def reposition(air, when, distance, rng, force):
    # A single change of position is one gesture across multiple courses.
    d = min(0.21, 0.042 + 0.023 * distance) * rng.uniform(0.85, 1.14)
    t = timeline(d)
    x = t / d
    motion = (4 * x * (1 - x)).clip(0, 1)
    drag = filtered_noise(rng, len(t), 440, 4520)
    fiber = filtered_noise(rng, len(t), 2640, 8880)
    speed = rng.uniform(574, 1071) + motion**1.35 * rng.uniform(811, 1970)
    speed *= 1 + 0.035 * np.cos(162 * t) + rng.normal(0, 0.068, len(t))
    phase = np.cumsum(speed * 2 * np.pi / SR)
    ribs = np.sin(phase) + 0.3 * np.sin(phase * 2 - 0.2)
    slip = rng.uniform(0.49, 1.12, 11)
    pressure = 0.85 + 0.11 * np.cos(215 * t) + 0.06 * np.cos(149 * t)
    pressure *= np.interp(x, np.linspace(0, 1, len(slip)), slip)
    noise = (0.037 * drag + 0.025 * fiber + 0.053 * ribs) * pressure * motion**1.9
    add1(air, when - d, noise, force)


@lru_cache(maxsize=4)
def box(secondary, ear):
    # Both microphones share a port resonance, a main top mode, a back
    # plate and a set of cross-grain resonances. The midrange lobes hit
    # the two capsules with different delays and strengths.
    rng = np.random.default_rng(42277 + secondary)
    rows = [
        (99, 8, 1.2),
        (172, 12, 0.82),
        (198, 14, 1.13),
        (225, 16, 1.24),
        (262, 15, 0.94),
        (291, 15, 0.61),
        (326, 17, 0.44),
        (394, 17, 0.47),
        (452, 21, 0.36),
        (531, 27, 0.43),
        (618, 21, 0.39),
        (718, 24, 0.5),
        (851, 23, 0.39),
        (969, 40, 0.45),
        (1141, 28, 0.38),
    ]
    for i in range(69):
        rows.append(
            (
                1207 * 1.035**i * rng.uniform(0.98, 1.02),
                rng.uniform(22, 54),
                rng.uniform(0.12, 0.52),
            )
        )
    # Constant delay in the port region. The above-bridge lobes have
    # their own group delays and different polarities at each position.
    impulse = np.zeros(round(0.195 * SR))
    impulse[0] = 1
    ir = impulse * 0.35
    for j, (f, q, g) in enumerate(rows):
        f *= 1.104 if secondary else 1.0
        gain = g * (1 + ear * rng.uniform(-0.41, 0.41))
        z = signal.lfilter(*signal.iirpeak(f, q, fs=SR), impulse)
        delay = (
            0 if j < 7 else round(SR * rng.uniform(0.00004, 0.00056) * (1 + 0.12 * ear))
        )
        if j >= 7:
            gain *= rng.choice([-1.0, 1.0])
        ir[delay:] += z[: len(z) - delay] * gain
    # Strings behind the nut respond briefly to hard changes of direction.
    u = np.arange(len(impulse)) / SR
    for f in [961, 1274, 1628, 2346, 3193, 4341]:
        ir += 0.0004 * np.exp(-u * 34) * np.sin(2 * np.pi * f * u)
    return edge_env(ir.astype("f"), 0, 0.034)


def instrument(events, moves, n, secondary=False):
    force = np.zeros(n, "f")
    air = np.zeros(n, "f")
    bridge = np.zeros(n, "f")
    rng = np.random.default_rng(6335 + int(secondary))
    for e in sorted(events, key=lambda x: x.start):
        if e.start >= n / SR:
            break
        if e.stop - e.start < 0.015:
            continue
        z = note(e, rng, secondary)
        add1(force, e.start, z)
        touch(e, rng, air, bridge)
        if not secondary:
            resonance(e, bridge)
    for t, d, v in moves:
        if t <= n / SR:
            reposition(air, t, d, rng, v)
    # The close bridge mic and the twelve-fret mic see one instrument.
    direct = np.empty((n, 2), "f")
    drive = force + bridge
    for i in [0, 1]:
        direct[:, i] = signal.oaconvolve(drive, box(secondary, i * 2 - 1))[:n]
    put(direct, air, 0.00028, -2.92, 0.31)
    put(direct, force, 0.00037, -16.6, -0.31)
    direct = band(direct, 77 if not secondary else 129, 14700)
    direct = fx(
        direct,
        bell(218, -0.97),
        bell(390, -4.15, 1.65),
        bell(1100, 3.43, 0.89),
        shelf(1480, 3.86),
        shelf(6880, -6.45),
    )
    # Short reflections in a furnished room plus a small amount of air.
    early = np.zeros_like(direct)
    for delay, level, pan in [
        (0.0068, -15.1, -0.83),
        (0.0095, -16.3, 0.72),
        (0.0149, -17.61, 0.51),
        (0.022, -20.1, -0.84),
        (0.036, -19.2, 0.62),
    ]:
        put(early, direct, delay, level, pan)
    ambience = room(direct, 1.48, 1.17, 6830)
    out = direct + band(early, 150, 9500) + 0.77 * ambience
    centre = out.mean(axis=1)
    wide = np.zeros_like(out)
    put(wide, centre, 0.011, -9.11, -1.0)
    put(wide, centre, 0.019, -10.3, 1.0)
    out += wide
    middle = out.mean(axis=1)
    out = 0.871 * out + 0.129 * middle[:, None]
    return out
