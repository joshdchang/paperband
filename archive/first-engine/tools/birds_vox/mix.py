"""C studio master and the vocal groups before the shared master compressor."""

import soxr
import numpy as np
import soundfile as sf
from scipy import ndimage
from tools.tide.model import (
    SR,
    db,
    band,
    trim,
    fx,
    bell,
    comp,
    shelf,
    room,
    put,
    limit,
    level,
)
from .track import B, blank, at, stage, sources
from .edit import LAB, env, prefix, path


def window(x, pairs):
    times, gains = zip(*pairs)
    curve = np.interp(np.arange(len(x)) / SR, times, gains)
    return x * db(curve).astype("f").reshape((-1,) + (1,) * (x.ndim - 1))


def ride(x, pairs):
    return window(x, [(at(q), g) for q, g in pairs])


def voice(k, role="double"):
    return np.load(LAB / (str(k) + "-" + role + ".npy"))


def inhale(k):
    # Keep the real inhalation clear of the little interface click on this mic.
    a, b = {24: (0.048, 0.589), 35: (0.491, 0.783)}[k]
    y, s = sf.read(path(k))
    z = soxr.resample(y[round(a * s) : round(b * s)], s, SR)
    z = trim(band(z, 490, 10200), 0.076, 0.049)
    return z * db(-37.7 - np.percentile(env(z, SR), 82))


def smear(data, stretch=1.45):
    # Two offset, overlapping windows extend the pitched end of the word.
    import pedalboard

    return (
        pedalboard.time_stretch(data, SR, stretch_factor=1 / stretch)
        .reshape(-1)
        .astype("f")
    )


def vocals():
    center = blank()
    doubles = blank()
    harmony = blank()
    reverse = blank()
    room_tracks = blank()
    for j, lead in enumerate([31, 35]):
        pos = at(4.12 + j * 16) - prefix
        a = voice(lead, "lead")
        a = window(
            a,
            [
                (0, -0.15),
                (0.69, -0.52),
                (0.98, 0.57),
                (1.31, 0.74),
                (1.88, 0.13),
                (2.03, -0.21),
                (2.19, -0.22),
                (2.32, 0.33),
                (2.49, 1.42),
                (2.86, 2.33),
                (3.43, 2.65),
            ],
        )
        a = a + 0.157 * np.tanh(3.1 * a)
        breath = inhale([24, 35][j])
        put(
            center,
            breath,
            pos + prefix - len(breath) / SR - 0.057,
            0.72 if not j else 0.06,
        )
        put(center, a, pos, -0.03 if j == 0 else 1.72)
        for k, offset, pan in (
            [(29, 0.009, -0.674), (32, -0.006, 0.71)]
            if j == 0
            else [(30, -0.012, -0.835), (22, 0.014, 0.84)]
        ):
            x = voice(k)
            x = window(
                x,
                [
                    (0, -8),
                    (0.29, -4),
                    (0.58, 0.32),
                    (0.92, 1),
                    (1.29, -4),
                    (1.66, -2.2),
                    (1.83, 1.4),
                    (2.04, -0.23),
                    (2.14, -11),
                    (2.26, -8),
                    (2.45, 1.36),
                    (2.69, 2.16),
                    (3.41, 1.9),
                ],
            )
            put(doubles, x, pos + offset, -21.45 if j == 0 else -13.47, pan)
        if j:
            z = window(
                voice(33),
                [
                    (0, -25),
                    (0.51, -7),
                    (0.94, -9),
                    (1.3, -15),
                    (1.9, -1),
                    (2.06, -3),
                    (2.202, -16),
                    (2.32, -6),
                    (2.55, 0),
                    (3.4, 0.2),
                ],
            )
            put(doubles, z, pos - 0.017, -15.88, 0.09)
        # Different performances on both sides. The takes sung up a fourth
        # join only on the vowel. Delay the highest part by a few more ms.
        for k, off, pan in [(26, 0.014, -0.71), (28, 0.039, 0.71)]:
            y = window(
                voice(k),
                [
                    (0, -90),
                    (2.32, -63),
                    (2.45, -27),
                    (2.57, -4),
                    (2.66, 0.09),
                    (2.85, 0.76),
                    (3.3, 1.4),
                ],
            )
            put(harmony, y, pos + off, -15.4 if j == 0 else -8.32, pan)
        if j:
            x = window(
                voice(24, "low"),
                [
                    (0, -26),
                    (0.75, -14),
                    (1.44, -22),
                    (1.83, 0),
                    (2.055, -1),
                    (2.19, -15),
                    (2.44, -8),
                    (2.54, 0.28),
                    (3.37, 1.58),
                ],
            )
            put(harmony, x, pos + 0.026, -15.2, -0.1)
            z = window(
                voice(32, "third"),
                [
                    (0, -55),
                    (0.42, -27),
                    (0.77, -9),
                    (1.26, -36),
                    (1.7, -27),
                    (1.91, 0),
                    (2.04, -2),
                    (2.19, -29),
                    (2.44, -21),
                    (2.67, 0.45),
                    (3.25, -1),
                ],
            )
            put(harmony, z, pos + 0.007, -16.6, 0.31)
        # The natural fourth becomes a soft trailing chord, once per line.
        for k, pan, pad in [(10, -0.61, 0.0), (23, 0.66, 0.078)]:
            v = voice(k)[round(SR * 2.606) : round(SR * 3.062)]
            tail = trim(smear(v, 2.15), 0.234, 0.362)
            put(harmony, tail, pos + 2.857 + pad, -18.9 if not j else -14.8, pan)
        # Derive a reverse lead-in from the held vowel in another take.
        for k, pan in [(10, -0.59), (23, 0.65)]:
            y = voice(k)[round(SR * 2.572) : round(SR * 3.184)]
            clipped = trim(y, 0.095, 0.084)
            wet = blank()[: round(SR * 2.44)].copy()
            put(wet, clipped, 0.072, -3.1, pan)
            tail = room(band(wet, 242, 6030), 2.46, 1.32, 5130)
            u = trim((tail + 0.23 * wet)[::-1].copy(), 0.15, 0.16)
            put(reverse, u, pos + 2.589 - 2.44, -17.5 if not j else -14.7)
    center = fx(
        center,
        bell(181, -1.27),
        bell(406, -1.23),
        bell(1780, 1.8),
        shelf(4700, 1.47),
        comp(-19, 2.06, 11, 106),
    )
    doubles = fx(doubles, bell(302, -2.45), shelf(5100, -1.56))
    harmony = fx(harmony, bell(428, -1.8), comp(-25, 2.1, 14, 156))
    dry = center + doubles + harmony
    short = band(dry, 172, 7600)
    put(room_tracks, room(short, 0.97, 1.08, 6170), 0.019, -10.46, -0.07)
    send = band(center + 0.76 * doubles + 1.37 * harmony, 275, 6400)
    delayed = blank()
    for t, g, pan in [
        (0.087, -22, -0.56),
        (0.137, -25, 0.74),
        (B * 0.75, -22, 0.63),
        (B * 1.5, -25.1, -0.61),
    ]:
        put(delayed, send, t, g, pan)
    plate = room(send + delayed, 2.94, 1.31, 6710)
    duck = ndimage.uniform_filter1d(
        np.clip((-env(center.mean(axis=1), SR, 0.1) - 20) / 21, 0, 1), round(SR * 0.163)
    )
    wet = plate * db(-11.9 + duck[:, None] * 6.69) + delayed
    room_tracks += wet + reverse + room(harmony, 3.24, 1.45, 5180) * 0.53
    return {
        "Lead": center,
        "Doubles": doubles,
        "Harmony": harmony,
        "Vocal space": room_tracks,
    }


def band_mix():
    target = {
        "acoustic": -21.85,
        "bright": -29.47,
        "bass": -20.7,
        "beat": -18.04,
        "orchestra": -23.08,
        "air": -28.43,
        "swell": -27.09,
        "turn": -32.46,
    }
    parts = {k: stage(np.load(LAB / (k + ".npy")), target[k]) for k in sources}
    parts["acoustic"] = ride(
        parts["acoustic"],
        [
            (0, 0.23),
            (3, 0.71),
            (4, -1.01),
            (7, -1.65),
            (9, 0.14),
            (10, 1.57),
            (14, 0.59),
            (16, 0.71),
            (20, -1.9),
            (23.16, -2.61),
            (24.16, 0.12),
            (25.8, 0.73),
            (27.3, 0.89),
            (30, 0.33),
            (32, -0.19),
        ],
    )
    parts["acoustic"] = fx(parts["acoustic"], bell(210, -1.5), shelf(5300, 0.74))
    parts["bright"] = band(parts["bright"], 295, 13450)
    parts["air"] = ride(
        parts["air"],
        [
            (0, 0.37),
            (7, -1.6),
            (9, 0.03),
            (11, 1.81),
            (15, -0.21),
            (20, -1.63),
            (25, 0.01),
            (26, 1.31),
            (31, -0.96),
        ],
    )
    parts["swell"] = ride(
        parts["swell"],
        [
            (0, -0.7),
            (4, -2.61),
            (6, -4.3),
            (8, -0.2),
            (12, 0.41),
            (16, 1.45),
            (20, -1.21),
            (23.38, -4),
            (24, 0.21),
            (27, 1.1),
            (32, 0),
        ],
    )
    parts["bass"] = ride(
        parts["bass"],
        [
            (0, -3),
            (7, -3),
            (8, -2),
            (14, -1),
            (16, 0),
            (20, -0.2),
            (24.1, 0.3),
            (31, 0),
        ],
    )
    for k in ["turn", "beat", "bass", "acoustic", "bright"]:
        parts[k] = ride(
            parts[k],
            [
                (3.71, 0),
                (4.05, -0.51),
                (7.69, -0.48),
                (7.995, -1.37),
                (9.01, -0.24),
                (12, 0),
                (18, 0),
                (19.8, -0.71),
                (22.24, -0.39),
                (23.76, -2.16),
                (24.11, 0.16),
                (25.72, 0.52),
                (28, 0.27),
                (31, 0),
            ],
        )
    parts["beat"] = ride(
        fx(parts["beat"], bell(2210, -1.3), shelf(4940, -1.28)),
        [
            (16, -0.17),
            (19.52, -0.02),
            (20.11, -1.28),
            (21.08, -1.96),
            (21.78, -1.19),
            (23.19, -0.82),
            (24, 0.13),
            (26.4, 0.32),
            (29.6, -0.31),
            (31.56, -1.15),
        ],
    )
    parts["orchestra"] = ride(
        parts["orchestra"],
        [
            (6, -1.3),
            (8.52, -3.13),
            (10, -1.04),
            (13, 0.12),
            (18, -0.18),
            (23.02, -2.26),
            (24.6, -3.72),
            (26.68, -0.32),
            (28, 0.31),
            (32, -0.02),
        ],
    )
    parts["bass"] = fx(parts["bass"], bell(172, -1.84), bell(85, 0.61))
    return parts


def master(x, target=-14.5):
    x = band(x, 27, 17700)
    x *= db(target - level(x))
    x = fx(x, bell(283, -0.35), shelf(7780, 0.43), comp(-16, 1.48, 28, 153))
    x = np.tanh(x * 0.94) / 0.94
    x *= db(target - level(x))
    return trim(limit(x, -1.72, 0.008, 0.085), 0.095, 1.12)


def build():
    v = vocals()
    band = band_mix()
    for i, z in v.items():
        print(i, round(float(level(z)), 2), round(float(abs(z).max()), 2))
    bv = sum(v.values())
    m = sum(band.values())
    print(
        "Comparison",
        [
            (
                round(
                    float(
                        level(
                            x[round(SR * at(4 + 16 * j)) : round(SR * at(10 + 16 * j))]
                        )
                    ),
                    2,
                )
            )
            for j in range(2)
            for x in [m, bv]
        ],
    )
    intimate = (
        band["acoustic"]
        + band["bright"] * 0.57
        + band["swell"] * 0.41
        + band["air"] * 0.32
        + band["bass"] * 0.26
        + band["turn"] * 0.41
        + v["Lead"] * 0.91
        + v["Harmony"] * 0.67
        + v["Doubles"] * 0.51
        + v["Vocal space"] * 0.81
    )
    for name, x in [
        ("White", m + bv),
        ("Voices", bv),
        ("Instrumental", m),
        ("Close", intimate),
    ]:
        y = master(x, -14.68 if name == "White" else -16.46)
        sf.write(LAB / (name + ".wav"), y, SR, "PCM_24")
    return band, v


if __name__ == "__main__":
    build()
