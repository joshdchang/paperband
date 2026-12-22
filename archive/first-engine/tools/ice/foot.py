"""The kit and bass sit around the same three accents. Quarters are 0 to 3."""

import numpy as np
from .score import DIR, bars, N, at, SR, BEAT
from .skin import hit
from soundings.dsp import band, room, put, trim
from tools.tide.model import comp, fx, filtered_noise, bell, shelf, hz, modes, controls


def pattern(b):
    i = b.index
    # entry, voicing, eighth-note anticipation.
    if i < 2 or i == 36:
        return []
    if i in (2, 3):
        return [0, 3] if i == 2 else [0, 2.5]
    if 4 <= i <= 9:
        return [0] if i in (6, 8) else []
    if i == 10:
        return [0, 2.5]
    if i == 11:
        return [0, 3]
    if i in (12, 34):
        return [0, 1.5, 3]
    if i in (13, 35):
        return [0, 2]
    if i in (21, 43, 65):
        return [0, 1, 2]
    if i in (25, 47):
        return [0, 2.5]
    if i == 26:
        return []
    if i in (27, 29, 31, 33):
        return [0, 2.5, 3.5]
    if i in (28, 30, 32):
        return [0, 1.5]
    if i in (48, 49, 50, 51, 57, 58, 72, 73):
        return []
    if 52 <= i <= 55:
        return [0, 1, 2, 3] if i >= 54 else [0, 2]
    if i == 56:
        return [0, 1, 1.5, 2, 3]
    if i == 71:
        return []
    if i == 70:
        return [0, 1.5]
    if 59 <= i <= 64:
        return [0, 2, 2.5] if i % 2 else [0, 1.5, 2, 3.5]
    if b.part in ("turn", "turn2", "out"):
        return [0, 1.52, 2, 3.49] if i % 2 == 0 else [0, 2, 2.5]
    return [0, 1.49, 3.5] if i % 2 == 0 else [0, 2.5, 3]


def groove():
    y = np.zeros((N, 2), "f")
    bass_drums = np.zeros_like(y)
    rng = np.random.default_rng(69178)

    def drum(q, t, v, early=0.0, pan=0.0):
        if v <= 0.035:
            return
        samples = hit(t, min(1, v), int(rng.integers(200000)))
        gain = {
            "clap": -2.24,
            "rim": -2.67,
            "click": -3.6,
            "snare": 1.59,
            "hat": -1.26,
            "open": -2.39,
        }.get(t, 0.0)
        put(bass_drums if t == "kick" else y, samples, at(q) + early, gain, pan)

    for b in bars:
        i = b.index
        q = i * 4
        roll = b.part in ("turn", "turn2", "out")
        chorus = b.part in ("hook", "hook2", "final")
        weight = (
            0.69
            if i in (2, 3)
            else 0.44
            if i < 9
            else 0.59
            if i < 12
            else 0.72
            if i in (12, 13, 34, 35)
            else 0.71
            if i in range(26, 34)
            else 0.74
            if i in (52, 53)
            else 0.89
            if i < 22
            else 1
            if roll or i >= 58
            else 0.94
        )
        for k, a in enumerate(pattern(b)):
            drum(
                q + a,
                "kick",
                weight
                * (0.98 if k == 0 else 0.77 if a > 3.1 else 0.85 if a % 1 else 0.894),
                rng.uniform(-0.001, 0.001),
            )
        arm = 0.013 + rng.normal(0, 0.0025)
        if i in (36, 58, 71):
            continue
        if i == 70:
            drum(q + 1, "snare", 0.69, arm)
            continue
        if 59 <= i <= 64 or 66 <= i < 70:
            for j in [1, 3]:
                if j >= b.stop:
                    continue
                drum(q + j, "snare", 0.68 if j == 1 else 0.81, arm)
                drum(q + j, "clap", 0.51, arm + 0.009, -0.13)
                drum(q + j, "rim", 0.29, arm - 0.008, 0.3)
        if ((chorus or roll) and i < 59) or i == 65:
            drum(q + 2, "snare", 0.745 if i < 22 else 0.87, arm)
            drum(q + 2, "clap", 0.42 if i < 22 else 0.61, arm + 0.012, -0.21)
            if i in (17, 19, 37, 41, 61, 63):
                drum(q + 3.72, "rim", 0.31, arm, -0.3)
        if i in (3, 12, 13, 34, 35) or i in range(27, 34):
            drum(q + 2, "rim", 0.7, arm)
            drum(q + 2, "clap", 0.28 if i < 4 else 0.41, arm - 0.01, 0.22)
        if i in (7, 9, 10, 11):
            drum(q + 2, "click", 0.31, arm, 0.4)
        if i in range(52, 57):
            drum(q + 2, "tom", 0.34 + (i - 52) * 0.118, 0.013, 0.25)
            if i >= 54:
                drum(q + 1, "clap", 0.59, arm, -0.3)
                drum(q + 3, "clap", 0.69, arm, 0.14)
        if i in (13, 35, 21, 43, 65):
            drum(q + 1.53, "tom", 0.44, arm, -0.25)
        if (
            roll
            or chorus
            or 8 <= i <= 13
            or 27 <= i <= 35
            or 51 <= i <= 56
            or i in (2, 3)
        ):
            amount = (
                0.36
                if i <= 10
                else 0.49
                if i < 14 or i in (27, 28, 29)
                else 0.56
                if i < 22
                else 0.78
                if roll
                else 0.64
                if i < 50
                else 0.59
                if i <= 54
                else 0.788
            )
            for k in range(8):
                a = k / 2
                if a >= b.stop or (i in (35, 13, 65, 43, 21) and a >= 2):
                    continue
                if k % 2 == 1 or roll or i > 57:
                    v = amount * [0.57, 1, 0.5, 0.74, 0.43, 0.91, 0.64, 1.02][k]
                    t = (
                        "open"
                        if (i in (15, 19, 37, 39, 41, 59, 61, 63, 31, 33, 3) and k == 7)
                        else "hat"
                    )
                    drum(
                        q + a,
                        t,
                        v,
                        rng.uniform(-0.003, 0.005) + (0.008 if k % 2 else 0),
                        -0.24 if k % 2 else 0.17,
                    )
                elif k in (0, 2, 6) and i > 8:
                    drum(q + a, "click", amount * 0.87, arm * 0.43, 0.27)
        if i in (2, 22, 44, 59, 66):
            drum(
                q,
                "crash",
                0.32 if i in (2, 22, 44) else 0.56,
                -0.007,
                -0.07,
            )
        if i in (2, 59):
            drum(
                q - 2,
                "swell",
                0.38 if i == 2 else 0.22,
                -0.034,
                0.15,
            )
    for b in (16, 38, 60):
        drum(4 * b + 3.75, "click", 0.478, 0.009, -0.27)
    for a, v in [
        (188.02, 0.81),
        (189.511, 0.6),
        (190.73, 0.5),
        (222.53, 0.41),
        (223.01, 0.72),
        (223.51, 0.56),
        (225.5, 0.52),
        (226, 0.76),
        (226.73, 0.66),
        (227, 0.67),
        (228, 0.75),
    ]:
        drum(a, "tom", v, 0.01, 0.19 if v > 0.5 else -0.3)
    for q, v in [
        (70, 0.37),
        (150, 0.38),
        (186, 0.46),
        (198, 0.23),
        (202, 0.27),
        (239, 0.6),
        (253.5, 0.55),
    ]:
        drum(q, "click", v, -0.003, -0.38)
    drum(87.49, "tom", 0.48, -0.003, -0.29)
    for a in [98, 186, 237.5, 243.5, 250, 255.5, 263, 274]:
        drum(a, "open", 0.5, -0.013, 0.2)
    r = room(band(y, 265, 11000), 0.892, 0.934, 6800)
    x = fx(y + 0.57 * r, bell(820, 0.93), shelf(7900, -0.4), comp(-17, 2.12, 29, 87))
    return {"traps": x, "kick": bass_drums}


def playbass(p, v, bts, r, slide=0, src=0):
    n = round(bts * SR * BEAT)
    t = np.arange(n) / SR
    f = hz(p)
    j = controls(n)
    pitch = (
        p
        + 0.152 * v * np.exp(-j / 0.056)
        + 0.021 * np.sin(j * 20.71 + r.uniform(-1, 1))
    )
    if src:
        pitch += src * np.exp(-np.maximum(j - 0.005, 0) / 0.041)
    if slide:
        pitch += (
            slide
            * (1 - np.cos(np.pi * np.clip((j - (bts * BEAT - 0.172)) / 0.16, 0, 1)))
            * 0.5
        )
    h = np.arange(1, 23)
    vec = np.sin(0.228 * np.pi * h) * np.exp(-h * 0.137) / h**0.91
    vec *= r.uniform(0.83, 1.17, len(h))
    vec[0] *= 1.06
    vec[1] *= 1.22
    z = np.column_stack(
        (
            h * f * np.sqrt(1 + 0.000166 * (h * h - 1)),
            vec,
            0.73 + 0.193 * h + 0.0047 * h * h,
            -0.85 * h + r.normal(0, 0.21, len(h)),
        )
    )
    x = modes(n, z, np.exp2((pitch - p) / 12.0))
    # Small resonant click where the round string comes back against the fret.
    cl = filtered_noise(r, n, 268, 3740)
    x += cl * 0.046 * np.exp(-t / 0.024)
    x += 0.089 * np.sin(np.cumsum(2 * np.pi * hz(np.interp(t, j, pitch)) / SR))
    return trim(np.tanh(1.46 * x * v) * v, 0.007, 0.077 if bts > 1 else 0.043)


def bass():
    z = np.zeros((N, 2), "f")
    r = np.random.default_rng(6745)
    notes = []
    for b in bars:
        i = b.index
        q = i * 4
        if i in (0, 1, 4, 5, 6, 7, 26, 27, 36, 48, 49, 57, 58, 73):
            continue
        p = b.bass

        def add(off, d, vel, note=p, gl=0, src=0):
            notes.append((q + off, note, d, vel, gl, src))

        if i == 72:
            add(0, 5.25, 0.7)
        elif i == 71:
            continue
        elif i == 70:
            add(0, 1.8, 0.9)
        elif i in (2, 3):
            add(b.push, 2.43, 0.65, src=-2 if i == 2 else 0)
            if i == 2:
                add(2.94, 0.46, 0.53, p + 7)
        elif i in (8, 9, 10, 11, 28, 29, 30, 31, 32, 33):
            add(b.push, 2.65, 0.51 if i < 12 else 0.68, src=-0.8)
            if i % 2:
                add(3, 0.781, 0.61, p)
            elif i > 8:
                add(2.965, 0.482, 0.48, p + 7)
        elif b.part.startswith("lift") or i in (21, 43, 65):
            add(0, 1.44, 0.812)
            add(1.485, 0.49, 0.61, p + 12)
            add(2, 0.417 if b.stop < 3 else 1.85, 0.76)
        elif i in range(50, 57):
            add(0, 3.94 if i % 2 or i == 56 else 3.42, 0.39 + (0.077 * (i - 50)))
        elif b.part.startswith("turn") or b.part == "out":
            add(b.push, 1.46 - b.push, 0.92, src=2 if i == 22 else 0)
            if b.stop > 3.12:
                add(1.523, 0.416, 0.56, p + 12)
                add(2, 0.937, 0.82)
                if i % 2 == 1:
                    add(3.01, 0.409, 0.731, p + 7)
                    add(3.5, 0.49, 0.68, p + 12, -5)
                else:
                    add(3, 0.425, 0.586, p + 7)
            else:
                add(1.51, 1.49, 0.725, p, 2)
        else:
            add(b.push, 1.53 - b.push, 0.903, src=-1.5 if i in (14, 36) else 0)
            add(1.535, 1.09, 0.68, p + 12 if i % 2 else p)
            if not i % 2:
                add(2.985, 0.485, 0.65, p + 7)
            else:
                add(2.636, 0.607, 0.715, p)
                add(3.515, 0.486, 0.72, p + 7, -3 if i in (17, 39, 61) else 0)
    for q, p, d, v, sl, src in notes:
        x = playbass(p, v, d, r, sl, src)
        put(z, x, at(q) + 0.009, -11.48)
    for b in bars:
        for k in pattern(b):
            i = round(at(b.index * 4 + k) * SR)
            j = round(0.235 * SR)
            z[i : i + j] *= np.interp(
                np.arange(j) / SR, [0, 0.014, 0.075, 0.226], [1, 0.56, 0.63, 1.0]
            )[:, None]
    return fx(
        band(z, 34, 2360), bell(458, -1.04), bell(184, 1.5), comp(-19, 2.45, 41, 96)
    )


if __name__ == "__main__":
    for name, x in dict(groove(), bass=bass()).items():
        np.save(DIR / (name + ".npy"), x)
        print(name, x.std(), abs(x).max())
