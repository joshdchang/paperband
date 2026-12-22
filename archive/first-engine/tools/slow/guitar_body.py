"""Bare fingers on detuned steel. String tension, felt thumb and the old spruce top."""

from dataclasses import dataclass
from functools import lru_cache
import numpy as np
from scipy import signal
from soundings import SR
from soundings.dsp import band, db, put, room
from tools.tide.model import (
    modes,
    controls,
    edge_env,
    add1,
    filtered_noise,
    timeline,
    hz,
    fx,
    bell,
    shelf,
    comp,
)
from tools.shortcut.guitar_body import reposition

OPEN = (38, 45, 50, 55, 57, 62)


@dataclass(frozen=True)
class Event:
    start: float
    string: int
    pitch: int
    force: float
    stop: float
    kind: str
    x: float
    release: float
    felt: float
    grip: tuple


def wire(e, r, other):
    """A slower, slightly split set of transverse modes takes over the decay."""
    p, s, v = e.pitch, e.string, e.force
    n = round((e.stop - e.start) * SR)
    t = controls(n)
    fret = p - OPEN[s]
    f = hz(p)
    start_fret = e.kind in ("hammer", "pull")
    thumb = e.kind == "thumb"
    # A more yielding contact near the sound hole. On hammer-ons only a short
    # section of wire is displaced between the old fret and the incoming finger.
    x = min(0.436, e.x * 2 ** (fret / 12))
    if start_fret:
        x = 0.875 if e.kind == "hammer" else 0.805
    tension = [0.000082, 0.000042, 0.000033, 0.000021, 0.000024, 0.000018][s] * 2 ** (
        fret / 8.21
    )
    m = np.arange(1, int(14350 / f) + 1)
    nu = f * m * np.sqrt((1 + tension * m * m) / (1 + tension))
    nu = nu[nu < 15200]
    m = m[: len(nu)]
    a = np.sin(np.pi * m * x) / (np.sin(np.pi * x) * m)
    a *= np.sinc(m * (0.018 if thumb else 0.011 if e.kind == "finger" else 0.007)) ** 2
    corner = (1280 if thumb else 2210 if e.kind == "finger" else 3240) * (
        0.7 + 0.62 * v
    )
    a *= ((1 + (nu / corner) ** 2) / (1 + (f / corner) ** 2)) ** (-0.46)
    a *= db(
        np.interp(
            nu,
            [0, 240, 346, 529, 807, 1190, 2570, 4210, 7400, 15200],
            [0, 0, -0.81, -5.23, -4.62, -5.13, -6.2, -1.57, 0.94, -3.19],
        )
    )
    a *= r.lognormal(0, 0.18, len(m))
    # Loss of energy through the body is greatest on the low plate resonances.
    decay = 1.17 + 0.00064 * nu + 0.000000044 * nu**2
    for fc, w, g in [
        (93, 11, 0.62),
        (176, 12, 0.6),
        (207, 14, 0.57),
        (294, 21, 0.46),
        (393, 19, 0.39),
    ]:
        decay += g / (1 + ((nu - fc) / w) ** 2)
    decay *= r.uniform(0.83, 1.17, len(m)) * r.uniform(0.91, 1.11)
    decay += e.felt * (6.97 + 0.0015 * nu)
    ph = -0.82 * np.pi * m * x + r.normal(0, 0.196, len(m))
    if e.kind in ("up", "pull"):
        ph += np.pi
    if e.kind == "harmonic":
        # A touched node excludes vibrations that cannot pass through it.
        a *= np.exp(-0.461 * (m - 1))
        decay *= 0.86
    elif start_fret:
        a *= 0.781 / (1 + (nu / 2900) ** 1.76) ** 0.31
    table = np.column_stack((nu, a, decay, ph))
    second = table[: min(len(m), int(5500 / f) + 1)].copy()
    k = len(second)
    second[:, 0] *= 1 + r.choice([-1.0, 1.0]) * r.uniform(0.00036, 0.00178) * r.uniform(
        0.86, 1.28, k
    )
    second[:, 1] *= r.uniform(0.19, 0.47, k)
    second[:, 2] *= r.uniform(0.48, 0.76, k)
    second[:, 3] += r.uniform(0.7, 2.21, k)
    cents = [-1.8, 0.79, 0.62, -1.67, 1.6, -0.65][s] * (1 if not other else -1)
    cents += r.normal(0, 0.75) + min(fret * 0.31, 2.42)
    slide = (
        (-18 if e.kind == "hammer" else 19)
        if start_fret
        else v**1.53 * r.uniform(7.8, 18.3)
    )
    curve = cents + slide * np.exp(-t / (0.017 if start_fret else 0.045))
    curve += v * 2.61 * np.exp(-t / 0.154)
    curve += (
        (r.uniform(1.27, 4.75) if fret else 0.69)
        * np.sin(t * r.uniform(13.2, 22.1) + r.uniform(-2, 2))
        * np.minimum(1, t * 3.3)
    )
    y = modes(n, np.vstack((table, second)), np.exp2(curve / 1200))
    # DADGAD leaves the sixth course slack enough to brush metal on a heavy stroke.
    if s <= 3 and v > 0.45:
        k = min(n, int(0.078 * SR))
        u = np.arange(k) / SR
        sweep = np.maximum(
            0, np.sin(2 * np.pi * f * u) - 1.047 + v * 0.168 + 0.125 * y[:k] - u * 3.67
        )
        y[:k] += band(sweep, 1380, 9380) * (0.59 if s == 0 else 0.34)
    edge_env(
        y,
        0.0037
        if start_fret
        else 0.0094
        if e.kind == "harmonic"
        else 0.0016
        if thumb
        else 0.00074,
        min(e.release, 0.52 * n / SR),
    )
    return y * v**1.24 * (1.14, 1.27, 0.94, 0.88, 0.92, 1.03)[s]


def contact(e, r, bridge, fingers):
    """The nail follows the pad of the finger. The bridge also feels a small load."""
    v = e.force
    d = r.uniform(0.006, 0.014)
    t = timeline(0.059 + d) - d
    thumb = e.kind == "thumb"
    legato = e.kind in ("pull", "hammer")
    tip = filtered_noise(r, len(t), 3760, 12600)
    pad = filtered_noise(r, len(t), 396, 3860)
    rasp = filtered_noise(r, len(t), 165, 1590)
    pressure = np.maximum(0, 1 + t / d)
    tip *= np.where(t < 0, pressure**2, np.exp(-t / 0.0061))
    pad *= np.where(t < 0, pressure, np.exp(-t / 0.0047))
    rasp *= np.exp(-abs(t + 0.004) / 0.0081)
    snap = (0.042 if thumb else 0.087) * tip + 0.082 * pad + 0.103 * rasp
    snap *= (
        v * r.uniform(0.71, 1.29) * (0.41 if legato or e.kind == "harmonic" else 1.0)
    )
    force = np.exp(-((t / 0.00112) ** 2)) - 0.42 * np.exp(
        -(((t + 0.0034) / 0.00216) ** 2)
    )
    drive = snap * 0.65 + force * v * (0.66 if thumb or legato else 0.34)
    add1(bridge, e.start - d, drive)
    add1(fingers, e.start - d, snap)
    # Pressure returns to the course before it is fretted again.
    if e.release < 0.058:
        add1(bridge, e.stop - 0.011, -drive, 0.114)


def nail(e, noise, wood, r):
    """The side of the nail catches, slips and rolls off each course."""
    if e.kind in ("hammer", "pull", "harmonic"):
        return
    sweeping = e.kind in ("up", "down")
    duration = r.uniform(0.009, 0.017) * (1.09 if sweeping else 0.84)
    t = timeline(duration + 0.054) - duration
    lift = np.clip((t + duration) / duration, 0, 1)
    texture = filtered_noise(r, len(t), 1120, 4870)
    fine = filtered_noise(r, len(t), 5000, 11310)
    # As the curved nail slips, the speed changes from one winding to the next.
    velocity = (844 + 1560 * lift) * (1 + r.normal(0, 0.11, len(t)))
    ridges = np.sin(np.cumsum(2 * np.pi * velocity / SR)) * np.exp(
        -abs(t + 0.002) / 0.0056
    )
    release = np.where(t < 0, lift**1.39, np.exp(-t / (0.0088 if sweeping else 0.0058)))
    grain = (0.13 * texture + 0.081 * fine) * release
    if e.string <= 3:
        grain += 0.059 * ridges
    grain *= (
        r.uniform(0.68, 1.21)
        * (0.98 if sweeping else 0.49 if e.kind == "finger" else 0.28)
        * e.force**0.81
    )
    add1(noise, e.start - duration, grain)
    add1(wood, e.start - duration, grain, 0.44)
    # On a forceful brush the winding chatters against the edge briefly after the attack.
    if sweeping and e.string < 4:
        u = timeline(0.077)
        buzz = filtered_noise(r, len(u), 1840, 8290)
        buzz *= np.exp(-u / 0.018) * (
            0.37 + 0.63 * np.maximum(0, np.sin(2 * np.pi * hz(e.pitch) * u))
        )
        add1(wood, e.start + 0.003, buzz, 0.12 * e.force)
        add1(noise, e.start + 0.002, buzz, 0.056 * e.force)


def afterring(e, bridge):
    """Unstruck D and A strings bloom when a closely matched partial drives them."""
    if e.felt > 0.22 or e.force < 0.25:
        return
    n = round(min(2.36, e.stop - e.start + 0.43) * SR)
    modal = []
    f = hz(e.pitch)
    for s, p in enumerate(e.grip):
        if p is None or s == e.string:
            continue
        k = hz(p) * 2 ** ((s - 3) * 0.00072)
        for h in (1, 2, 3, 4, 6, 8):
            m = max(1, round(h * k / f))
            delta = abs(h * k - m * f)
            if delta > 3 + 0.0035 * h * k:
                continue
            g = e.force * (0.118 if OPEN[s] == p else 0.046)
            g *= np.sin(np.pi * m * e.x) / (
                (h * m) ** 0.457 * (1 + (delta / (1.55 + 0.00168 * h * k)) ** 2)
            )
            modal.extend(
                [
                    (h * k, g, 0.92 + 0.00064 * h * k, 0.21 * s),
                    (h * k, -g, 11 + 0.00064 * h * k, 0.21 * s),
                ]
            )
    if modal:
        add1(bridge, e.start, edge_env(modes(n, modal), 0.009, 0.147))


@lru_cache(4)
def top(ear, other):
    r = np.random.default_rng(65371 + other)
    resonances = [
        (95, 7, 1.08),
        (139, 15, 0.53),
        (176, 13, 0.78),
        (205, 16, 1.01),
        (231, 14, 1.15),
        (262, 15, 0.93),
        (297, 16, 0.91),
        (341, 22, 0.64),
        (387, 17, 0.56),
        (464, 25, 0.49),
        (555, 24, 0.33),
        (686, 21, 0.47),
        (792, 28, 0.43),
        (921, 37, 0.35),
        (1060, 23, 0.44),
    ]
    for f in np.geomspace(1151, 13000, 82):
        resonances.append(
            (f * r.uniform(0.982, 1.018), r.uniform(22, 61), r.uniform(0.158, 0.58))
        )
    hit = np.zeros(round(0.21 * SR))
    hit[0] = 1
    ir = hit * 0.295
    for i, (f, q, g) in enumerate(resonances):
        f *= 1.083 if other else 1
        g *= 1 + ear * r.uniform(-0.31, 0.31)
        a, b = signal.iirpeak(f, q, fs=SR)
        j = 0 if i < 7 else round(r.uniform(0.00007, 0.00069) * SR * (1 + 0.13 * ear))
        if i > 6:
            g *= r.choice([-1, 1])
        ir[j:] += g * signal.lfilter(a, b, hit[: len(hit) - j])
    return edge_env(ir.astype("f"), 0, 0.031)


def play(events, moves, n, other):
    r = np.random.default_rng(4277 if other else 6772)
    drive = np.zeros(n, "f")
    bridge = np.zeros(n, "f")
    fingers = np.zeros(n, "f")
    pick = np.random.default_rng(8873 + other)
    for e in sorted(events, key=lambda x: x.start):
        if e.start >= n / SR:
            break
        if e.stop - e.start < 0.02:
            continue
        add1(drive, e.start, wire(e, r, other))
        contact(e, r, bridge, fingers)
        nail(e, fingers, bridge, pick)
        afterring(e, bridge)
    # Changes of grip are gestures across several strings. A soft creak in
    # the box follows the hand, at a different speed from the winding noise.
    m = np.random.default_rng(8991 + other)
    for t, d, g in moves:
        reposition(fingers, t, d, m, g * 0.96)
        u = timeline(0.126)
        creak = filtered_noise(m, len(u), 180, 1980) * np.sin(np.pi * u / 0.126) ** 2
        add1(bridge, t - 0.09, creak, 0.017 * g)
    body = drive + bridge
    direct = np.empty((n, 2), "f")
    for side in range(2):
        direct[:, side] = signal.oaconvolve(body, top(2 * side - 1, other))[:n]
    put(direct, fingers, 0.00022, 0.31, 0.19)
    put(direct, drive, 0.00029, -17.6, -0.28)
    direct = fx(
        band(direct, 58 if not other else 145, 13500),
        bell(118, 4.12, 1.02),
        bell(218, -2.21, 1.05),
        bell(411, -2.75),
        bell(1261, -0.24),
        bell(2321, -2.24),
        shelf(2490, 1.54),
        shelf(6840, -3.18),
    )
    near = np.zeros_like(direct)
    for d, g, pan in [
        (0.0052, -13.61, 0.88),
        (0.0088, -15.82, -0.81),
        (0.0158, -16.39, -0.59),
        (0.02261, -18.85, 0.71),
    ]:
        put(near, direct, d, g, pan)
    # A low reflection from the far wall is audible after a soft finger attack.
    for d, g, pan in [
        (0.0193, -15.9, -0.82),
        (0.0347, -16.8, 0.96),
        (0.0549, -20.5, -0.73),
        (0.0671, -21.3, 0.67),
    ]:
        put(near, direct, d, g, pan)
    wet = room(band(direct, 130, 9200), 1.73 if not other else 2.68, 1.21, 5390)
    y = direct + band(near, 121, 7650) + (0.68 if not other else 1.16) * wet
    return fx(y, comp(-6.2, 1.31, 22.16, 103))
