"""Two microphones on one wrist. A far pair of electric guitars play around the singer."""

import numpy as np
import soundfile as sf
import soxr
from soundings import ASSETS, SR, acoustic, edge, electric
from soundings.dsp import (
    put,
    trim,
    band,
    auto,
    render_voice,
    db,
    strongest,
    room,
    spread,
)
from soundings.engine import fx, peak, shelf, comp


def norm(x, seconds=0.23):
    return x / max(0.00001, strongest(x, seconds))


def lengthen(x, point, extra):
    # Extend inside the sustained vowel of the chord, far from pick attacks.
    # Both mics splice on the same samples, preserving the phase of the bass.
    length = int(0.099 * SR)
    j = round(point * SR)
    a = x[j : j + length]
    b = x[j - extra : j - extra + length]
    m = np.linspace(0, 1, length, dtype="f")[:, None]
    m = m * m * (3 - 2 * m)
    return np.concatenate((x[:j], a * (1 - m) + b * m, x[j - extra + length :]))


def opening(at):
    raw, r = sf.read(ASSETS / "strumming/room.flac", dtype="float32")
    x = soxr.resample(raw, r * 2 ** (-3.062 / 12), SR, quality="VHQ")
    # Keep the played upstrokes and the lead-in to the fret change. Add cycles
    # of the low D so each new change stays within a few ms of the drummer.
    start = at(0)
    pos = 0
    for beat, count in [(2.78, 4), (6.73, 4), (10.8, 8)]:
        cycles = round(SR * count / 146.83)
        x = lengthen(x, beat * 60 / 107.2 + pos, cycles)
        pos += cycles / SR
    x = band(x, 133, 15500)
    x = fx(
        x,
        peak(152, -1.68, 1.33),
        peak(340, 1.38),
        peak(670, -3.43),
        peak(1440, -4.03),
        shelf(3810, -1.6),
        shelf(6200, 2.26),
    )
    # Trace the pressure of the hand. The original recording has a very loud fret slide.
    auto(
        x,
        [
            (0, -0.56),
            (0.43, 1.32),
            (1.25, 0.31),
            (1.89, -0.67),
            (2.34, 0.4),
            (3.66, 0.12),
            (4.03, -0.23),
            (4.113, -8.96),
            (4.32, -8.76),
            (4.47, 0.67),
            (6.54, 0.98),
            (7.38, -0.42),
            (8.16, -1.47),
            (8.43, -5.2),
            (8.73, -7.12),
        ],
    )
    # Under the ringing chord the hand catches the wound strings again.
    for k in range(4):
        a = at(4 * k) - start
        taps = [
            (0, -1.8),
            (0.41, 1.07),
            (0.85, -1.9),
            (1.18, 0.15),
            (1.4, -2.4),
            (1.76, -0.04),
            (1.99, 0),
        ]
        i = round(a * SR)
        j = min(len(x), round((a + 2.24) * SR))
        auto(x[i:j], taps + [(2.24, -1.8)])
    return norm(trim(x, 0.0019, 0.31), 0.238)


def played(c, p, d, force, cents):
    key = np.clip(p, acoustic.OPEN[c], acoustic.OPEN[c] + acoustic.FRETS[c])
    tag = f"{c}{force}_{key}"
    x = acoustic._load(tag + ".ogg")
    rate = 2 ** ((p - key + (cents - acoustic._PITCH[tag] * 0.74) / 100) / 12)
    n = min(round(SR * d), int((len(x) - 4) / rate))
    if n < 32:
        return np.zeros(0, "f")
    t = np.arange((n + 95) // 96 + 1) * 96 / SR
    rates = rate * np.exp2(
        (0.039 * force * np.exp(-t / 0.051) + 0.009 * np.sin(17 * t)) / 12
    )
    y = render_voice(x, np.stack([rates, 1 + 0.27 * np.minimum(t, 1)], axis=1), 96, n)
    return trim(y, 0.0007, min(d * 0.51, 0.277))


GRIPS = {
    "D": (38, 45, 50, 57, 62, 66),
    "Dsus2": (38, 45, 50, 57, 62, 64),
    "Gmaj7": (43, 50, 54, 59, 62, 67),
    "G": (43, 47, 50, 55, 62, 67),
    "Gadd9": (43, 50, 57, 59, 62, 67),
    "Gm": (43, 50, 55, 58, 62, 67),
    "A": (45, 52, 57, 61, 64, 69),
    "Em7": (40, 47, 52, 55, 62, 64),
    "D/F#": (42, 45, 50, 57, 62, 66),
    "D/A": (45, 50, 54, 57, 62, 66),
    "Bm7": (47, 50, 54, 57, 62, 66),
    "Bm/D": (38, 47, 54, 59, 62, 66),
    "F#7/A#": (46, 49, 54, 58, 61, 64),
    "E/G#": (44, 47, 52, 56, 59, 64),
    "Bbmaj7": (46, 53, 57, 58, 62, 65),
    "Cadd9": (48, 52, 55, 62, 64, 67),
    "Asus4": (45, 52, 57, 62, 64, 69),
    "Dadd9": (38, 45, 54, 57, 62, 64),
}


def acoustic_take(s, at, n):
    out = np.zeros((n, 2), "f")
    performance = opening(at)
    put(out, performance, at(0) - 0.013, -19.04)
    # Upper string answers, alternately touching the top three and the middle pair.
    for k in range(4):
        tune = 0.015 if k % 2 else -0.018
        for offs, gg, bank, t, pn in [
            (1.46, -31.8, 1, 0.224, -0.47),
            (2.01, -24.29, 0, 0.382, 0.36),
            (3.54, -28.27, 1, 0.302, -0.4),
        ]:
            if k % 2 == 1 and offs > 3:
                continue
            a = round(SR * (4.49 * (k // 2) + 2.25 * bank))
            z = performance[a : a + round(t * SR)]
            z = trim(band(z, 219, 11200), 0.007, 0.12)
            put(out, z, at(k * 4 + offs) + tune, gg, pn)
    rng = np.random.default_rng(957)
    brushes = np.zeros_like(out)
    notes = np.zeros_like(out)
    for i, bar in enumerate(s["bars"]):
        q = i * 4
        grip = GRIPS[bar["chord"]]
        cut = bar.get("cut", 4)
        # A stroke follows through across the chords. The high return only brushes two strings.
        if i < 4:
            hits = (
                [
                    (0, [2, 3], -26.86),
                    (1.01, [3, 4], -34.1),
                    (2, [2, 3, 4], -27.2),
                    (3.46, [5, 4], -32.6),
                ]
                if i % 2 == 0
                else [
                    (0, [1, 2, 3], -28.6),
                    (0.99, [3, 4], -30.05),
                    (1.51, [5, 4], -32.51),
                    (2, [2, 3], -28.54),
                    (3.018, [4], -36.6),
                ]
            )
        elif bar["section"] == "verse":
            hits = [
                (0, [1, 2, 3, 4], -24.16),
                (1.5, [5, 4], -27.3),
                (2, [2, 3, 4], -25.81),
                (2.5, [5, 4], -29.24),
                (3.53, [4, 3], -28.9),
            ]
            if i % 2:
                hits.pop(1)
        elif bar["section"] in ("flood", "crest", "rise"):
            hits = [
                (0, [1, 2, 3, 4, 5], -24.3),
                (0.5, [5, 4], -31.2),
                (1, [2, 3, 4, 5], -25.8),
                (1.5, [5, 4, 3], -24.3),
                (2, [1, 2, 3], -26.9),
                (2.5, [5, 4], -27.2),
                (3, [2, 3, 4, 5], -24.86),
                (3.5, [5, 4], -28.7),
            ]
            if i % 2 == 0:
                hits.pop(4)
            else:
                hits.pop(1)
        else:
            hits = [(0, [1, 2, 3, 4, 5], -23.85)]
        if i in (46, 47, 48, 49):
            continue
        if i == 52:
            hits = [h for h in hits if h[0] >= 2]
        if i == 63:
            hits = [(0.01, [0, 2, 3, 4, 5], -29.8)]
        if i == 62:
            hits = [(0.01, [0, 2, 3, 4], -23.2), (1.5, [5, 4], -29.7)]
        for j, (a, strings, gain) in enumerate(hits):
            if a >= cut - 0.025:
                continue
            up = strings[0] > strings[-1]
            when = at(q + a) + rng.uniform(-0.01, 0.012) + (0.003 if up else -0.011)
            spread_t = rng.uniform(0.0091, 0.0173) * (1.29 if not j else 1)
            stop = at(q + cut) + (0.131 if cut == 4 else -0.003)
            if i == 63:
                stop += 1.47
            for k, c in enumerate(strings):
                p = grip[c]
                played_at = when + spread_t * k + rng.uniform(-0.002, 0.002)
                after = next(
                    (
                        at(q + off) + 0.091
                        for off, pluck, _ in hits[j + 1 :]
                        if c in pluck and off < cut
                    ),
                    stop + (0.29 if c > 2 and cut == 4 else 0),
                )
                span = min(
                    (stop if cut < 4 else stop + 0.31) - played_at,
                    after - played_at,
                    2.98,
                )
                if span < 0.087:
                    continue
                v = (
                    1
                    if up or i < 4 and (a or c) or k == len(strings) - 1 or gain < -28
                    else 2
                )
                x = played(c, p, span, v, rng.uniform(-5.72, 0.9))
                if len(x):
                    x = band(x, 95 + 15 * c, 11850)
                    put(
                        notes,
                        norm(x, 0.13),
                        played_at,
                        gain - 1.18 * k + rng.uniform(-1.53, 0.25),
                        (-0.42, 0.38, -0.08, 0.21, -0.32, 0.34)[c],
                    )
            brush = acoustic._load("rake" + str((j + 2 * i) % 4) + ".flac")
            brush = trim(band(brush[: int(0.176 * SR)], 1270, 13240), 0.004, 0.088)
            put(
                brushes,
                norm(brush, 0.062),
                when - 0.018,
                gain - (24 if i < 4 else 15.92) + rng.uniform(-2, 1),
                0.16 if up else -0.27,
            )
        if i >= 4 and i % 4 in (1, 3) and cut == 4:
            x = acoustic._load(f"glide{i % 3 % 2}.flac")
            put(brushes, norm(x, 0.095), at(q + 4) - 0.169, -40.31, -0.35)
    notes = fx(
        notes,
        peak(288, -0.77),
        peak(830, -2.68),
        shelf(4450, 2.19),
        comp(-17, 1.51, 29, 157),
    )
    y = out + notes + brushes
    first = band(y, 228, 7900)
    put(y, room(first, 1.24, 1.11, 6280), 0.022, -9.97)
    return spread(fx(y, peak(680, -2.16, 0.78), shelf(6800, -0.9)), 1.32)


def coil(p, rr, span, second, hard):
    if not second:
        x = edge._pluck(p, rr, span, hard, False, -1.3)
    else:
        key = min(range(48, 79, 3), key=lambda v: abs(p - v))
        tag = f"{key}_{rr}"
        source = electric._read(tag)
        n = round(SR * span)
        step = 96
        t = np.arange(1 + (n + step - 1) // step) * step / SR
        cents = (
            4.66
            + 5.8 * np.exp(-t / 0.04)
            + 1.43 * np.sin(13.3 * t + p)
            - 0.88 * electric.TUNE[tag]
        )
        speed = np.exp2((p - key + cents / 100) / 12)
        gain = np.interp(
            t,
            [0, 0.083, 0.23, 0.49, 1.23, 2.36, 3.7],
            [1, 0.82, 0.97, 1.15, 1.55, 1.84, 2.1],
        )
        x = render_voice(source, np.column_stack([speed, gain]), step, n)
        x = trim(x, 0.002, min(0.3, span * 0.31))
    return norm(x, 0.145)


def cabinet(x, i):
    # The clean signal carries the string and the top end. Only peaks in the middle
    # of the speaker range start to bend, so the chord can die back into clean air.
    z = band(x, 105 if i else 83, 10300)
    body = band(z, 148, 5360)
    hot = soxr.resample(body, SR, 2 * SR, quality="MQ")
    hot = (np.tanh(2.66 * hot + 0.091) - np.tanh(0.091)) * 0.45
    hot = soxr.resample(hot, 2 * SR, SR, quality="MQ")[: len(z)]
    z = 0.38 * z + 0.78 * hot + 0.11 * band(z, 2119, 8730)
    return band(z, 106 if i else 81, 7040 if i else 6240, 3)


def electric_take(s, at, n):
    out = np.zeros((n, 2), "f")
    rng = np.random.default_rng(8961)
    for side in [0, 1]:
        bus = np.zeros(n, "f")
        last = {}

        def touch(q, notes, g, d=3.91, up=False, hard=False, fast=False):
            lag = rng.uniform(0.005, 0.031) if side else rng.uniform(-0.038, -0.012)
            t = at(q) + lag
            gap = rng.uniform(0.008, 0.013) if fast else rng.uniform(0.017, 0.024)
            # Fret contact appears just in front of the louder changes.
            if len(notes) > 2 and not up:
                snd = edge._read("muted5_rr" + str(1 + rng.integers(3)))
                z = norm(
                    trim(band(snd[: int(0.112 * SR)], 498, 6900), 0.002, 0.051), 0.036
                )
                a = round((t - 0.056) * SR)
                bus[a : a + len(z)] += z * db(g - 10.8)
            for index, p in enumerate(reversed(notes) if up else notes):
                t += gap * rng.uniform(0.69, 1.14)
                a = round(t * SR)
                end = at(q + d) + rng.uniform(-0.035, 0.072)
                if end - t < 0.092:
                    continue
                rr = 3 - last.get(p, 2 - side)
                last[p] = rr
                x = coil(p, rr, end - t, side, hard)
                width = min(len(x), n - a)
                bus[a : a + width] += x[:width] * db(
                    g + rng.uniform(-0.98, 0.85) - index * 0.32
                )

        for i, b in enumerate(s["bars"]):
            q = i * 4
            ch = b["chord"]
            grip = GRIPS[ch]
            sec = b["section"]
            a = grip[1:5] if not side else grip[2:]
            if ch in ("F#7/A#", "Gm", "E/G#") and not side:
                a = grip[:5]
            d = b.get("cut", 4)
            if i < 4:
                if side and i == 3:
                    touch(q + 0.46, [62, 64], -34.38, 3.44)
                continue
            if i >= 62:
                continue
            if sec == "verse":
                # Long neck pickup answers. A new chord can start alone.
                if not side:
                    touch(
                        q,
                        grip[:5],
                        -26.41 if i % 4 == 0 else -29.1 if i % 2 else -27.7,
                        4.15,
                        hard=i % 4 == 0,
                    )
                elif i % 2 == 0:
                    touch(q + 0.04, grip[2:], -30.86 if i < 27 else -29.51, 3.91)
                elif i % 4 == 3:
                    touch(q + 1.44, grip[3:], -29.69, 2.24, True)
            elif sec in ("rise", "breath"):
                touch(q, a, -26.34 if i % 2 else -25.28, d + 0.06, hard=True)
                if d > 3.5:
                    touch(
                        q + 2.49 if side else q + 1.49,
                        a[-3:],
                        -30.1,
                        1.45 if side else 1.91,
                        True,
                        fast=True,
                    )
            elif sec in ("flood", "crest"):
                first = 2 if i == 52 else 0
                big = sec == "crest"
                level = (-23.91 if big else -24.89) + (-0.76 if side else 0.0)
                touch(q + first, a, level, d - first + 0.08, hard=True, fast=big)
                # One hand lets the notes ring while the other opens up into the backbeat.
                if d >= 3.9 and not first:
                    if not side:
                        touch(q + 1.49, a[1:], level - 3.43, 1.33, True, fast=True)
                        if i % 4 in (0, 2) or big:
                            touch(
                                q + 3, a[:3], level - 3.54, 1.04, hard=False, fast=True
                            )
                    else:
                        touch(
                            q + 2.48 if i % 2 else q + 1.99,
                            a[-2:],
                            level - 1.89,
                            1.5,
                            True,
                            fast=True,
                        )
                        if i % 4 == 1:
                            touch(q + 3.52, [a[-2]], level - 3.7, 0.47)
                if i in (24, 25, 26, 60, 61):
                    # The answer is a ringing inner voice in a chord, with a quieter
                    # higher string still moving after the bass changes.
                    picks = {
                        24: [66, 69, 71],
                        25: [69, 66],
                        26: [64, 68, 71],
                        60: [66, 69, 71],
                        61: [70, 67],
                    }
                    for j, p in enumerate(picks[i]):
                        if side:
                            touch(
                                q + [0.03, 1.41, 2.02][j],
                                [p],
                                -23.2 if j != 1 else -25.7,
                                [1.31, 0.55, 1.86][j],
                            )
            elif i in (48, 49):
                touch(q, a, -32.5, 4.24)
            if i in (6, 8, 10, 16, 24, 28, 32, 38, 52, 60) and not side:
                snd = edge._read("fingering1_rr" + str(1 + i % 3))
                z = norm(
                    trim(band(snd[: int(0.213 * SR)], 367, 8730), 0.007, 0.064), 0.062
                )
                a = round(SR * (at(q) - 0.197))
                bus[a : a + len(z)] += z * db(-39.4)
        z = cabinet(bus, side)
        put(out, z, 0, 0, 0.84 if side else -0.77)
    echo = band(out[:, ::-1], 330, 5230)
    put(out, echo, 60 / s["bpm"] * 0.748, -15.7)
    put(out, echo[:, ::-1], 60 / s["bpm"] * 1.51, -21.1)
    wet = room(band(out, 172, 5240), 3.74, 1.54, 5190)
    put(out, spread(wet, 1.42), 0.037, -5.78)
    return fx(
        out,
        peak(248, 0.84),
        peak(775, -2.23),
        peak(2166, 1.81),
        shelf(4350, 1.28),
        comp(-18.55, 2.12, 24, 181),
    )
