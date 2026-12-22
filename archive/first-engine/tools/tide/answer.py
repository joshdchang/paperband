"""An unfinished piano figure and the tails the high guitar takes from the voice."""

import numpy as np
from .model import (
    SR,
    N,
    at,
    hz,
    zeros,
    controls,
    modes,
    edge_env,
    filtered_noise,
    timeline,
    put,
    room,
    band,
    fx,
    bell,
    comp,
    reflections,
)
from .lines import FIGURE, notes
from .air import sweep
from .strings import string_note


def felt(p, d, rng, strength=0.7):
    length = round(SR * d)
    t = controls(length)
    # Felt hammer on two slightly mistuned strings: quick initial
    # displacement into the soundboard, followed by the out-of-phase tail.
    base = hz(p)
    k = np.arange(1, min(38, int(16000 / base)))
    stiff = 0.000195 * 2 ** ((p - 55) / 19)
    f = base * k * np.sqrt(1 + stiff * (k * k - 1))
    contact = 0.121 + rng.uniform(-0.004, 0.004)
    shape = np.sin(np.pi * contact * k) / (np.sin(np.pi * contact) * k**1.55)
    a = shape * np.exp(-f / (1360 + 780 * strength))
    a *= 1.1 + 0.34 * np.sin(f / 103 + 0.16) + 0.24 * np.cos(f / 57)
    a[0] *= 1.43
    a *= rng.uniform(0.9, 1.11, len(a))
    drag = 0.96 + 0.00127 * f + 0.00000055 * f * f
    phase = rng.uniform(-1.6, 1.6, len(k))
    tab = np.column_stack((f, a, drag, phase))
    other = tab.copy()
    other[:, 0] *= 1.00151
    other[:, 1] *= 0.59
    other[:, 2] *= 0.67
    other[:, 3] += rng.uniform(-1.6, 1.6, len(k))
    attack = tab.copy()
    attack[:, 0] *= 0.9983
    attack[:, 1] *= 1.06 * k**0.51
    attack[:, 2] = 10 + 0.0019 * f
    attack[:, 3] += rng.uniform(-2.1, 2.1, len(k))
    y = modes(
        length,
        np.vstack([tab, other, attack]),
        np.exp2((3.1 * np.exp(-t / 0.041) - 0.61) / 1200),
    )
    u = timeline(min(0.15, d))
    y[: len(u)] += 0.31 * np.exp(-u * 36) * filtered_noise(
        rng, len(u), 71, 443
    ) + 0.16 * np.exp(-u * 133) * filtered_noise(rng, len(u), 790, 5100)
    return edge_env(y, 0.0026, min(0.22, d * 0.45))


def sustain_note(p, d, rng, slide=0.0, sway=1.0):
    length = round(SR * d)
    u = controls(length)
    pitch = (
        slide * np.exp(-u / 0.047)
        + sway * 0.067 * np.sin(31.26 * u) * np.minimum(1.0, u / 0.68)
        - 0.056 * np.maximum(0, (u - d + 0.24) / 0.24)
    )
    k = np.arange(1, 18)
    a = np.array(
        [
            1.0,
            0.42,
            0.188,
            0.107,
            0.063,
            0.028,
            0.024,
            0.022,
            0.015,
            0.007,
            0.008,
            0.006,
            0.007,
            0.004,
            0.002,
            0.001,
            0.001,
        ]
    )
    table = np.column_stack(
        (k * hz(p), a, k * 0.123 + 0.32, rng.uniform(-np.pi, np.pi, len(k)))
    )
    x = modes(length, table, np.exp2(pitch / 12))
    x += 0.024 * filtered_noise(rng, len(x), 550, 3500)
    return edge_env(x, min(0.093, d * 0.41), min(0.21, d * 0.42))


def lead(n=N):
    # Guide performed at the singer's register. The hammer defines onsets.
    # A quieter sustained voice extends only the vowels with time to ring.
    rng = np.random.default_rng(7182)
    center = zeros(n)
    ring = zeros(n)
    last = 0
    for q, p, d, w in notes():
        s = at(q)
        duration = at(q + d) - s
        if s > n / SR:
            break
        accent = np.interp(d, [0.21, 0.48, 0.96, 1.88], [-2.72, -1.35, 0.38, 1.14])
        volume = accent + rng.uniform(-0.39, 0.33)
        if w in ("the", "a", "as", "and", "on", "I", "for"):
            volume -= 1.48
        if w in ("sea.", "breathe", "birds", "white", "room", "inch"):
            volume += 0.67
        y = felt(p, duration * 1.03 + 0.127, rng)
        put(center, y, s, volume)
        v = sustain_note(
            p, duration + 0.061, rng, -0.41 if s - last > 0.24 else -0.11, 0.86
        )
        put(ring, v, s, volume + (-8.92 if d > 0.74 else -13.12))
        last = s + duration
    lead = center + 0.87 * ring
    lead = fx(
        lead * 0.128,
        bell(169, -2.1),
        bell(285, -1.21),
        bell(1860, 1.4),
        comp(-20, 1.73, 22, 140),
    )
    return (
        lead
        + 0.257 * room(band(lead, 204, 6300), 1.65, 1.1, 5100)
        + 0.36 * reflections(lead)
    )


def windows(n=N):
    # An incomplete cadence through the wall. In the bridge the singer gets to
    # the last syllable where the rehearsing pianist had gone quiet.
    rng = np.random.default_rng(722)
    keys = zeros(n)
    for q, g in [
        (124.94, 1.51),
        (158, -8),
        (179.0, -9.4),
        (196.04, -5.23),
        (200.04, -5.75),
        (249.35, -1.0),
    ]:
        if at(q) > n / SR:
            continue
        for j, (a, p) in enumerate(FIGURE):
            if q in (158, 179.0) and j > 1:
                continue
            duration = [0.45, 0.5, 0.78, 0.59, 1.41][j]
            put(
                keys,
                felt(p + 12, duration, rng) * 0.66,
                at(q + a) + 0.013 * j,
                g + [-1.4, -1.76, 0.38, -2.26, -1.23][j],
                -0.29,
            )
    for q, ch, g, d in [
        (31.44, [57, 62], -11, 1.7),
        (46.67, [53, 57, 65], -8.64, 1.33),
        (52.1, [50, 57], -8.92, 1.62),
        (56.04, [46, 53, 62], -9, 1.95),
        (96, [50, 57, 62], -7.41, 1.79),
        (104, [47, 55, 62], -6.3, 1.38),
        (120, [53, 57], -9, 1.57),
        (132.5, [48, 55, 64], -6.3, 1.75),
        (183.99, [49, 56, 60, 65], -3.2, 2.6),
        (187.97, [51, 58, 65, 67], -3.03, 2.56),
        (192.02, [53, 57, 60, 65], -3.94, 2.4),
        (196.0, [45, 53, 60], -4.73, 2.48),
        (200.0, [46, 53, 62], -3.78, 2.06),
        (204, [48, 55, 65], -4.76, 0.72),
        (247.98, [53, 60, 65], -4.13, 4.1),
    ]:
        if at(q) >= n / SR:
            continue
        for j, p in enumerate(ch):
            put(
                keys,
                felt(p, d, rng) * 0.73,
                at(q) + 0.019 * j,
                g - 0.83 * j,
                0.09 - 0.1 * j,
            )
    x = band(keys, 110, 3360)
    return 0.73 * x + 0.55 * room(x, 2.31, 1.42, 4250) + 0.71 * reflections(x)


def answer(n=N):
    rng = np.random.default_rng(196)
    x = zeros(n)
    # A note carried by the singer can keep travelling after they run out of air.
    for q, ps, d, g in [
        (25.97, [74, 74, 71.28, 70, 69.86], 5.86, -0.71),
        (52.45, [67, 67, 68.95, 69, 68.86], 4.8, -1.04),
        (75.84, [62, 62, 64.91, 65, 65], 3.36, -6),
        (101.2, [69, 69, 71.93, 72, 71.86], 3.38, -1),
        (133.5, [64, 64, 67, 67, 66.92], 4.44, -2),
        (140.92, [62, 62, 64.88, 65, 65.11], 3.51, -2.04),
        (178.3, [67, 67, 65.13, 65, 65.1], 3.12, -3.04),
        (231.98, [65, 65, 66.94, 67, 67], 4.7, -4.2),
        (247.96, [65, 65, 68.92, 69, 68.81], 6.82, -3.2),
    ]:
        if at(q) >= n / SR:
            continue
        length = at(q + d) - at(q)
        z = sweep(
            ps, [0, 0.27 * length, 0.44 * length, 0.6 * length, length], length, rng
        )
        put(x, z, at(q), g, -0.28)
    # Response to the refrain. The hand leaves the high string ringing.
    for q, p, d, g in [
        (12.48, 65, 0.89, -7.6),
        (13.41, 67, 0.53, -8.1),
        (14.0, 69, 1.5, -7.3),
        (22.14, 65, 1.52, -6.3),
        (29.14, 65, 2.51, -7.04),
        (94.9, 62, 0.6, -4.21),
        (95.55, 65, 1.91, -2.84),
        (97.51, 69, 0.92, -3.28),
        (98.53, 67, 0.50, -5.1),
        (99, 65, 2.36, -4.06),
        (102.87, 62, 2.17, -4.66),
        (106.0, 67, 1.62, -4.73),
        (108.0, 68, 1.77, -5.61),
        (128.9, 65, 0.78, -8),
        (129.6, 62, 1.0, -7),
        (238.54, 62, 0.93, -5.7),
        (239.51, 65, 2.24, -3.56),
        (241.51, 69, 0.98, -3.88),
        (242.58, 67, 0.49, -4.8),
        (243.0, 65, 2.94, -4.28),
    ]:
        if at(q) >= n / SR:
            continue
        z = string_note(
            p, 4 if p < 65 else 5, at(q + d) - at(q), 0.65, 0.18, rng, True, stop=0.19
        )
        put(x, z * 0.185, at(q), g, 0.36)
    z = band(x, 207, 5880)
    put(z, z[:, ::-1].copy(), 0.422, -12.04)
    return 0.74 * z + 0.92 * room(z, 3.75, 1.6, 4620)


def headroom(n=N):
    # A high, open pair, with a soft attack under the crash. The answer
    # follows chord changes only. No extra rhythm on the vocal pickups.
    rng = np.random.default_rng(5129)
    x = zeros(n)
    chord_pairs = [
        (69, 72),
        (67, 73),
        (65, 69),
        (65, 74),
        (65, 72),
        (64, 67),
        (65, 70),
        (65, 70),
    ]
    for q in [64, 152, 208]:
        for i, ps in enumerate(chord_pairs):
            start = q + 4 * i + (2 if i == 0 and q != 152 else 0)
            d = at(q + 4 * (i + 1)) - at(start)
            if i == 7:
                d -= 0.75
            if i == 7 and q == 152:
                ps = (65, 73)
            for j, p in enumerate(ps):
                for ch in [-1, 1]:
                    pluck = string_note(
                        p,
                        5,
                        d,
                        rng.uniform(0.62, 0.83),
                        0.169 + j * 0.041,
                        rng,
                        False,
                        stop=0.18,
                        extra=ch * 3.55,
                    )
                    xtra = sustain_note(p, d, rng, -0.23, 1.13)
                    sound = pluck + 0.65 * xtra
                    sound = edge_env(sound, rng.uniform(0.018, 0.085), 0.186)
                    put(
                        x,
                        sound,
                        at(start) + rng.uniform(0.006, 0.062) + j * 0.026,
                        -3.55 if i else 0,
                        ch * 0.99,
                    )
    y = band(x, 276, 8680)
    return 0.78 * y + 0.82 * room(y, 3.47, 1.47, 7100)


def highlights(n=N):
    # The octave is a timbral overtone of the guide, yielding space between
    # syllables. A handful of vowel tails are allowed to live on past the words.
    rng = np.random.default_rng(226)
    out = zeros(n)
    held = {
        "sea.",
        "breathe",
        "glass.",
        "white",
        "move",
        "once.",
        "out.",
        "turn.",
        "opens.",
        "stairs",
        "play.",
        "breath",
        "room",
        "half",
        "while",
    }
    for q, p, d, w in notes():
        s = at(q)
        end = at(q + d)
        if s > n / SR:
            break
        length = end - s
        carry = w in held
        ext = min(0.33, 0.13 * length) if carry else 0.03
        if w in ("sea.", "breathe", "turn.") and q < 56:
            ext += 0.27
        u = sustain_note(p + 12, length + ext, rng, -0.31 if carry else -0.16, 1.19)
        gain = -25.2 if carry else -31.93
        if q < 61:
            gain -= 1.21
        if 183 < q < 206:
            gain += 1.55
        if d < 0.42:
            gain -= 1.23
        if w in ("sea.", "breathe", "glass.", "white"):
            gain += 0.63
        a = felt(p + 12, length + 0.107, rng)
        put(out, a, s + 0.007, gain + 1.45, 0.18)
        put(out, u, s + 0.021, gain, -0.21)
    z = band(out, 221, 4540)
    return z + 0.47 * room(z, 2.42, 1.1, 5420)
