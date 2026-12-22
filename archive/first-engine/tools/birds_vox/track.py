"""A fresh performance in C for the recorded voices. Every instrumental part
is synthesized at the new pitch, independent of the practice track."""

import numpy as np
from scipy import signal
from tools.tide.model import (
    SR,
    zeros,
    db,
    put,
    trim,
    timeline,
    filtered_noise,
    fx,
    comp,
    bell,
    shelf,
    reflections,
    edge_env,
    room,
    band,
    level,
    add1,
    dbnorm,
    hz,
)
from tools.tide.strings import wood, OPEN, string_note
from tools.tide.air import sweep, cluster
from tools.tide.answer import felt
from tools.tide.pulse import membrane
from tools.flight.wire import finger, render_string
from tools.flight.ensemble import bow
from .edit import LAB

B = 60 / 106


def at(q):
    return 0.386 + B * q


N = round(at(38.3) * SR)


def blank():
    return zeros(N)


def stage(x, g):
    return x * db(g - level(x))


# Am7 / C over G / F6/9 / Gsus4, tuned at concert pitch.
forms = [
    [None, 45, 52, 55, 60, 64],
    [43, 48, 52, 55, 60, 64],
    [41, 48, 53, 57, 60, 67],
    [43, 47, 50, 55, 62, 67],
    [None, 45, 52, 55, 60, 64],
    [43, 48, 52, 55, 60, 64],
    [41, 48, 53, 57, 60, 67],
    [43, 47, 50, 55, 62, 67],
    [None, 48, 52, 55, 62, 64],
]


def guitar(second=False):
    r = np.random.default_rng(681 + int(second))
    notes = [[] for _ in range(6)]
    dust = np.zeros(N, "f")
    for j, shape in enumerate(forms):
        q = 4 * j
        first = 0 if shape[0] else 1
        if j > 0 and not second:
            finger(
                dust,
                at(q) - 0.037,
                0.089 if j != 3 else 0.152,
                r,
                0.175 if j != 3 else 0.33,
            )

        def pluck(t, k, v, d=4, p=None, off=0, up=False, brush=False):
            pit = shape[k] if p is None else p
            if pit is None:
                return
            when = at(q + t) + r.normal(0.021 if second else 0, 0.0041) + off
            end = min(when + d * B, at(q + 4) - r.uniform(0.021, 0.076))
            if j == 8:
                end = when + d * B
            if pit in [55, 64] and j in [0, 1, 4] and d > 3.8:
                end += 0.45
            point = (
                r.uniform(0.125, 0.176)
                if brush
                else r.uniform(0.158, 0.204)
                if k > 1
                else r.uniform(0.208, 0.245)
            )
            if second:
                if k < 2:
                    return
                if k in (2, 3):
                    pit += 12
                point -= 0.024
            notes[k].append(
                (
                    when,
                    pit,
                    v * r.uniform(0.948, 1.05),
                    point,
                    up,
                    end,
                    [],
                    0.75 if k < 2 else 1,
                )
            )

        def roll(t, a, b, v, spread=0.062, d=3.0):
            for k in range(a, b + (1 if b > a else -1), 1 if b > a else -1):
                f = (k - a) / (b - a)
                pluck(
                    t,
                    k,
                    v * (0.9 + 0.206 * np.sin(np.pi * f) - 0.17 * f),
                    d,
                    off=spread * f,
                    up=a > b,
                    brush=True,
                )

        if second and j < 3:
            continue
        if j in (0, 1, 2, 3, 8) and not second:
            if j == 0:
                pluck(0.01, 1, 0.88)
                roll(0.43, 2, 4, 0.62, 0.069)
                pluck(1.42, 5, 0.67, 1.76, p=67)
                pluck(2.05, 5, 0.49, 1.86)
                pluck(2.57, 4, 0.66, 1.87, 62)
                pluck(3.62, 2, 0.33, 0.29)
            if j == 1:
                pluck(0.025, 0, 0.65, 2.95)
                roll(0.51, 2, 4, 0.41, 0.061, 1.13)
                pluck(1.74, 1, 0.37, 1.02)
            if j == 2:
                pluck(0.057, 0, 0.61, 3.36)
                pluck(1.71, 1, 0.73, 2)
                pluck(2.22, 3, 0.75, 1.7)
                pluck(2.27, 4, 0.83, 1.77, 62)
                pluck(3.49, 5, 0.47, 0.54)
            if j == 3:
                pluck(0.01, 0, 0.83)
                roll(0.51, 2, 4, 0.72, 0.061)
                pluck(1.52, 5, 0.77, 0.94)
                pluck(2.04, 5, 0.62, 1.29, 64)
                pluck(2.55, 4, 0.73, 1.61)
                roll(3.53, 4, 2, 0.39, 0.046, 0.44)
            if j == 8:
                pluck(0, 1, 0.847, 5.87)
                roll(0.48, 2, 4, 0.643, 0.084, 5.05)
                pluck(1.46, 5, 0.48, 4.53)
            continue
        if second and j == 3:
            roll(2.51, 2, 4, 0.42, 0.053, 0.61)
            roll(3.48, 5, 3, 0.46, 0.029, 0.4)
            continue
        if j == 8:
            continue
        hit = 0.81 if j in [4, 6] else 0.65
        pluck(0, first, hit)
        roll(0.038, 2, 4, hit * 0.93, 0.037)
        if j != 5:
            roll(0.77, 5, 4, 0.36, 0.025, 0.31)
        roll(1.02, 2, 5, hit * 0.77, 0.057, 0.9)
        if j != 6:
            roll(1.53, 5, 3, 0.5, 0.026, 0.74)
        if j == 5:
            continue
        pluck(2.01, first, 0.69, 1.74)
        if j == 6:
            pluck(2.38, 4, 0.71, 1.53, p=62)
            pluck(2.431, 5, 0.62, 0.98, p=69)
            pluck(3.28, 5, 0.6, 0.7, p=67)
        else:
            roll(2.48, 5, 2, 0.52, 0.034, 0.67)
            roll(3, 2, 5, 0.61, 0.037, 0.8)
            if j == 4:
                roll(3.49, 5, 3, 0.39, 0.025, 0.45)
    return cabinet(notes, dust, r, second)


def cabinet(notes, dust, r, second):
    force = zeros(N)
    air = zeros(N)
    for s, events in enumerate(notes):
        y, n = render_string(sorted(events), s, N, 824 + s + 44 * second)
        # On the two wound bass strings the thumb occludes the nail.
        if s < 2:
            y = band(y, 52, 3020)
        elif s == 2:
            y = band(y, 61, 7310)
        put(force, y, 0, [4.05, 3.92, -1.69, -2.4, -1.4, -0.2][s], (s - 2.5) * 0.089)
        put(air, n, 0.00024, [-9, -9, -1.6, -1, -1.7, -1.3][s], (2.5 - s) * 0.096)
        for t, _, v, _, _, _, _, _ in events:
            # Short low thump of hand loading the top, with no separate percussion track.
            u = timeline(0.077)
            z = filtered_noise(r, len(u), 112, 640)
            add1(dust, t - 0.007, edge_env(z * np.exp(-u * 79), 0.007, 0.014), v * 0.17)
    put(air, dust, 0, -2.1, 0.27)
    g = wood(force + air * 0.73) + air * 0.57
    # Residual bridge vibration excites the open courses.
    t = timeline(0.74)
    ir = np.zeros_like(t)
    for p in OPEN:
        for j in (1, 2, 3, 4, 5, 7):
            f = 440 * 2 ** ((p - 69) / 12) * j
            ir += (
                np.exp(-(7 + 1.72 * j) * t)
                * np.sin(2 * np.pi * t * f)
                * 0.000183
                / j**0.54
            )
    g += signal.oaconvolve(force, ir[:, None], axes=0)[:N]
    g = fx(
        g * 0.24,
        bell(107, 4.25, 1.75),
        bell(193, -4.67),
        bell(268, -3.38),
        bell(528, -0.43),
        bell(927, -0.35),
        bell(1641, -2.38),
        shelf(2230, -0.39),
        bell(4350, 4.52),
        shelf(7500, -3.78),
        comp(-24, 2.91, 18, 128),
    )
    g = band(g, 65, 14300)
    ambience = band(g, 165, 6790)
    early = reflections(g, 1.12)
    close = g + 1.29 * early
    # Side reflections from the soundboard and the wall behind the player's shoulder.
    m = band(g.mean(axis=1), 155, 8680)
    side = np.zeros(N, "f")
    for delay, gain in [
        (0.0023, 0.29),
        (0.0067, -0.21),
        (0.0119, 0.21),
        (0.0216, -0.14),
        (0.0291, 0.118),
    ]:
        add1(side, delay, m, gain)
    close[:, 0] += 0.58 * side
    close[:, 1] -= 0.58 * side
    # Keep the direct attack close to the centre. Reflections extend beyond it.
    wet = 0.7 * room(ambience, 1.67, 1.24, 5200) + 0.41 * room(
        ambience, 3.7, 1.58, 4800
    )
    wet += 0.33 * early
    sig = close + wet
    return sig


def section():
    y = blank()
    r = np.random.default_rng(6781)
    for q, end, pitches, intensity in [
        (-1.1, 4.5, [45, 52, 59, 64], -1.8),
        (2.5, 7.8, [43, 48, 55, 64], -6),
        (7.1, 12.9, [41, 53, 60, 64], -2.2),
        (11.33, 16.6, [43, 55, 59, 62], -3),
        (15.25, 20.8, [45, 52, 60, 64], 0.1),
        (19.25, 23.5, [43, 55, 60, 64], -3.3),
        (23.54, 28.67, [41, 53, 60, 67], -0.9),
        (27.44, 32.7, [43, 55, 59, 62], -2.1),
        (31, 36.3, [48, 52, 55, 64], -3.2),
    ]:
        put(y, cluster(pitches, B * (end - q), r, True, 2), at(q), intensity)
    return band(y + 0.68 * room(y, 2.4, 1.24, 6170), 126, 7570)


def air():
    tail = blank()
    r = np.random.default_rng(881)
    for q, d, g in [
        (-1.27, 2.41, -1),
        (8.95, 2.42, -3),
        (12.83, 2.59, -2),
        (16.53, 2.71, -4.2),
        (25, 2.86, -0.6),
        (28.03, 2.77, -1.7),
        (31.47, 2.81, -0.8),
    ]:
        for k in [-1, 1]:
            p = 69 + k * 0.055 if q in [8.95, 25] else 67 + 0.05 * k
            end = 2 if p > 68 else 3
            z = sweep(
                [
                    p - 2.06,
                    p - 0.23,
                    p,
                    p + 0.06,
                    p - end + 0.08,
                    p - end,
                    p - end - 0.17,
                ],
                [0, 0.43, 0.61, 0.98, 1.23, 1.38, d],
                d,
                r,
            )
            put(tail, z, at(q) + k * 0.037, g, 0.59 * k)
    return tail * 0.8 + 1.42 * room(tail, 3.38, 1.64, 4320)


def bows():
    y = blank()
    r = np.random.default_rng(4309)
    for q, d, notes, g in [
        (7.95, 1.28, [50, 57, 60, 65], -2),
        (13.84, 1.35, [50, 55, 59, 62], -4),
        (15.94, 1.89, [45, 55, 60, 64], -4),
        (19.82, 1.57, [43, 55, 60, 64], -6),
        (23.97, 2.08, [41, 53, 57, 60, 67], 0),
        (27.82, 2.1, [43, 55, 59, 62], -2),
        (31.82, 2.4, [48, 55, 60, 64], -4.3),
    ]:
        for k, p in enumerate(notes):
            for side in [-1, 1]:
                z = bow(
                    p + r.normal(0, 0.044), d + r.uniform(-0.113, 0.08), r, previous=p
                )
                put(
                    y,
                    z,
                    at(q) + r.uniform(0.005, 0.115),
                    g - k * 1.1,
                    0.2 * side if not k else side * r.uniform(0.36, 0.75),
                )
    y = fx(band(y, 136, 5900), shelf(962, -5.7), bell(2470, -4.2))
    return y + room(y, 2.1, 1.32, 5000) * 0.83


def low():
    y = blank()
    r = np.random.default_rng(542)
    for j, p in enumerate([33, 31, 29, 31, 33, 31, 29, 31, 36]):
        if j == 0:
            continue
        # Give low F a little definition by exciting the next two partials.
        if j == 1:
            hits = [(0.06, 0.46, 2.65)]
        if j == 2:
            hits = [(0.043, 0.74, 3.12)]
        if j == 3:
            hits = [(0, 0.76, 2.36), (2.58, 0.61, 1.19)]
        if j == 4:
            hits = [(0, 1, 1.39), (1.51, 0.62, 0.85), (2.5, 0.82, 1.4)]
        if j == 5:
            hits = [(0, 0.85, 1.42), (1.55, 0.64, 0.68)]
        if j == 6:
            hits = [(0.01, 1, 2.35), (2.51, 0.82, 1.34)]
        if j == 7:
            hits = [(0, 1, 1.31), (1.49, 0.66, 0.91), (2.53, 0.79, 1.12)]
        if j == 8:
            hits = [(0, 0.68, 3.92)]
        for q, v, d in hits:
            t = timeline(d * B)
            f = hz(p)
            w = 2 * np.pi * t * f
            a = string_note(p, 0, d * B, v, 0.245, r, stop=0.08, bass=True)
            z = edge_env(
                (
                    0.69 * np.sin(w)
                    + 0.27 * np.sin(2 * w + 0.24)
                    + 0.135 * np.sin(3 * w + 0.12)
                )
                * np.exp(-0.41 * t)
                * v,
                0.03,
                0.10,
            )
            put(
                y,
                np.tanh(z + 0.48 * band(a, 34, 1740)),
                at(4 * j + q) + 0.015,
                -1.8 if j < 4 else 0,
            )
    return fx(y * 0.24, bell(149, 1.66), comp(-17, 2, 22, 147))


def kit():
    r = np.random.default_rng(732)
    y = blank()
    clap = blank()
    for j in [4, 5, 6, 7]:
        q = 4 * j
        for k in [[0, 1.49, 2.51], [0, 1.49], [0, 2.49, 3.51], [0, 1.48, 2.51]][j - 4]:
            put(y, membrane(r, "kick"), at(q + k), 0 if k == 0 else -3.23)
        for k in [1, 3]:
            if j == 5 and k == 3:
                continue
            t = at(q + k) + r.normal(0.021, 0.003)
            put(clap, membrane(r, "wood"), t - 0.007, -8, 0.13)
            put(clap, membrane(r, "skin"), t, -6.03 if j != 5 else -8.23, -0.06)
            for side in [-1, 1]:
                put(
                    clap,
                    membrane(r, "skin"),
                    t + 0.012 + 0.006 * side,
                    -12.91,
                    0.75 * side,
                )
        for k in [0.53, 1.52] if j == 5 else [0.52, 1.51, 2.03, 2.52, 3.51]:
            put(
                clap,
                membrane(r, "wire"),
                at(q + k),
                -18.33 + r.normal(0, 1.2),
                0.32 if k < 2 else -0.29,
            )
    for q in [13, 15]:
        put(clap, membrane(r, "wood"), at(q) + 0.023, -12, -0.21)
        put(clap, membrane(r, "skin"), at(q) + 0.03, -18, 0.36)
    y += clap + 0.57 * room(clap, 1.1, 1.25, 6310)
    return fx(
        y * 0.21,
        bell(105, 1.16),
        bell(319, -2.7),
        bell(2100, -2.63),
        shelf(5630, -3.17),
        comp(-18, 2.01, 19, 138),
    )


def pull():
    r = np.random.default_rng(648)
    y = blank()
    for q, p, v in [
        (0, 52, -1),
        (7.98, 50, -2),
        (15.995, 57, 0.2),
        (24, 50, -1),
        (32, 52, -3),
    ]:
        a = felt(p + 12, 1.23, r, 0.91)
        z = trim(band(a, 399, 6100)[::-1].copy(), 0.12, 0.035)
        put(y, dbnorm(z, -23), at(q) - 1.20, v, 0.31)
    for k in [1, -1]:
        t = timeline(N / SR)
        s = filtered_noise(r, N, 159, 2910)
        z = (
            0.78
            + 0.52 * np.sin(2 * np.pi * t * 0.231 + k * 0.24)
            + 0.11 * np.sin(2 * np.pi * t * 0.53)
        ) * s
        put(y, dbnorm(z, -42), 0, -1, k * 0.8)
    return y + 0.63 * room(y, 2.26, 1.21, 5100)


sources = {
    "acoustic": guitar,
    "bright": lambda: guitar(True),
    "air": air,
    "orchestra": bows,
    "swell": section,
    "bass": low,
    "beat": kit,
    "turn": pull,
}
if __name__ == "__main__":
    for name, fn in sources.items():
        x = fn()
        assert len(x) == N and np.isfinite(x).all()
        np.save(LAB / (name + ".npy"), x)
        print(name, round(float(level(x)), 3), flush=True)
