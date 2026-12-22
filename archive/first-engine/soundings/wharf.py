"""The harbor as part of the arrangement. Isolate a B from the tuned horn pair,
then use its actual partials and motion as a quiet double of the three-note line.
"""

from functools import lru_cache
import numpy as np
from . import SR, space, acoustic
from .dsp import trim, put, auto, band, room, strongest, render_voice, db, spread


@lru_cache(maxsize=1)
def partials():
    source = space.sample("calls")
    x = source[round(1.72 * SR) : round(7.3 * SR)].mean(1)
    y = np.zeros_like(x)
    # The fourth B partial nearly coincides with the fifth of the other horn.
    # Leave this one out so the lower voice of the original duet stays behind.
    for k, weight in [(1, 0.61), (2, 0.27), (3, 0.15), (5, 0.073), (6, 0.025)]:
        center = 246.92 * k
        part = band(x, center * 0.964, center * 1.033, 3)
        y += part * (weight / max(strongest(part, 0.229), 0.00005))
    y += 0.055 * band(x, 235, 4490) / max(0.0001, strongest(x, 0.227))
    return trim(y, 0.08, 0.134)


def calls(y, at, song):
    layers = song.get("resonances", [])
    if not layers:
        return
    voice = partials()
    for j, (q, vol) in enumerate(layers):
        vol += song["mix"].get("distance", 0)
        for m, p in enumerate([71, 70, 69]):
            beat = q + 4 * m
            if beat >= 4 * len(song["bars"]):
                break
            bar = song["bars"][round(beat // 4)]
            length = min(bar.get("cut", 4), 3.81 if m < 2 else 2.68)
            if length < 0.29:
                continue
            t = at(beat) - (0.146 if m else 0.074)
            d = at(beat + length) - t
            n = round(SR * d)
            block = 96
            position = np.minimum(
                1, np.arange(1 + (n + block - 1) // block) * block / n
            )
            wet = np.zeros((n + 1800, 2), "f")
            for side in (0, 1):
                degree = np.interp(
                    position,
                    [0, 0.11, 0.26, 0.43, 0.74, 0.93, 1],
                    [
                        -0.83 if m == 0 else 0.49,
                        -0.15,
                        0.03,
                        0.018,
                        -0.04,
                        -0.12,
                        -0.28,
                    ],
                )
                degree += (0.055 if side else -0.069) + 0.029 * np.sin(
                    13.2 * position + j
                )
                speed = 2 ** ((p - 59 + degree) / 12)
                pressure = np.interp(
                    position,
                    [0, 0.18, 0.42, 0.56, 0.81, 1],
                    [0, 0.72, 1, 0.82, 0.94, 0.21],
                )
                z = render_voice(
                    voice,
                    np.column_stack((speed, pressure)),
                    block,
                    n,
                    SR * (0.12 + 0.56 * side + 0.067 * (j % 3)),
                )
                z = trim(z, min(0.183, 0.34 * d), min(0.426, 0.43 * d))
                put(wet, z, 0.026 * side, 0, 0.92 if side else -0.92)
            z = np.pad(wet, ((0, round(0.96 * SR)), (0, 0)))
            z = 0.68 * z + 0.82 * room(z, 2.3, 1.33, 3590)
            put(
                y,
                z / max(strongest(z, 0.291), 0.0001),
                t,
                vol + (0.16 if m == 1 else -1.07 if m == 2 else 0),
            )


def reply(x, at, song):
    """A short, fingerpicked answer in the gap at the end of a line."""
    from . import hands

    for i, (q, vol) in enumerate(song.get("answers", [])):
        vol += song["mix"].get("guitar", 0)
        roll = [
            (0.0, 3, 62, 1.34, 1, -1.0),
            (0.395, 5, 66, 1.21, 2, -2.1),
            (0.91, 4, 69, 1.79, 1, 0.0),
            (1.88, 5, 66, 1.12, 1, -3.5),
        ]
        if song["bars"][int(q // 4)]["chord"].startswith("Gm"):
            roll[1] = (0.387, 5, 67, 1.15, 2, -1.37)
            roll[2] = (0.94, 4, 70, 1.39, 1, 0.0)
        if song["bars"][int(q // 4)]["chord"] == "Gmaj7":
            roll = [
                (0.02, 3, 62, 1.79, 1, -0.76),
                (0.41, 5, 67, 1.24, 1, -2.0),
                (0.92, 4, 71, 1.84, 2, 0.0),
                (2.02, 5, 69, 1.62, 1, -1.16),
            ]
        for j, (pos, string, p, duration, force, g) in enumerate(roll):
            start = at(q + pos) + (0.006, -0.004, 0.009, 0.013)[j] * (
                -1 if i % 3 == 2 else 1
            )
            n = round((at(q + pos + duration) - start) * SR)
            stroke = hands._Stroke(start, start + n / SR, p, force, 0)
            y = hands._voice(string, stroke, n, 1.93 - i % 3)
            if not len(y):
                continue
            y = band(y, 247, 8640)
            put(
                x,
                y / max(0.001, strongest(y, 0.16)),
                start,
                vol + g,
                -0.46 + 0.06 * (i % 3),
            )


def prepare(song, at, x):
    # The recorded swell has its own decay. Let it cross the first downbeat
    # unaltered for an open entrance, with only the acoustic player's own pick.
    if (
        song["intro"] == "harbor"
        and song["bars"][0]["energy"] > 0
        and song.get("harbor_join", "cut") == "cut"
    ):
        first = at(0)
        gain = song["mix"].get("guitar", 0)
        # Let the last crest of the opening swell break off before the wood.
        auto(
            x["distance"],
            [
                (first - 1.56, -1.72),
                (first - 0.31, 0.95),
                (first - 0.144, 1.76),
                (first - 0.062, -31),
                (first - 0.022, -62),
                (first + 0.45, -55),
                (first + 1.1, 0),
            ],
        )
        # A short near-mic rake and the body of a wound open D.
        scrape = acoustic._load("rake2.flac")[: round(0.177 * SR)]
        scrape = band(trim(scrape, 0.0007, 0.083), 750, 12500)
        put(
            x["guitar"],
            scrape / max(0.001, strongest(scrape, 0.044)),
            first - 0.013,
            gain - 32.24,
            -0.37,
        )
        string = acoustic._load("03_40.ogg")
        n = round(1.24 * SR)
        low = render_voice(
            string, [[0.895, 1], [0.891, 0.69], [0.89, 0.42]], (n + 1) // 2, n
        )
        low = band(trim(low, 0.0008, 0.42), 72, 4220)
        put(
            x["guitar"],
            low / max(0.001, strongest(low, 0.145)),
            first - 0.009,
            gain - 22.6,
            0.24,
        )
    calls(x["distance"], at, song)
    reply(x["guitar"], at, song)


def bind(song, at, x):
    """Make space for the foot as a group. It opens back up before the offbeat."""
    from . import rhythm, pulse

    depth = []
    for i, bar in enumerate(rhythm._bars(song["bars"])):
        b = song["bars"][i]
        if b["section"] not in ("flood", "crest", "verse", "rise") or not b["energy"]:
            continue
        hot = b["section"] in ("flood", "crest")
        v = 2.83 if hot else 1.16
        for j, q in enumerate(pulse.pattern(bar)):
            if (
                b["section"] == "verse"
                and i > 0
                and song["bars"][i - 1]["section"] != "verse"
                and j
            ):
                continue
            t = at(4 * i + q)
            depth.append((t, v if not j else v * 0.66))
    if not depth:
        return
    env = np.zeros(len(x["lead"]), "f")
    for t, amount in depth:
        start = max(0, round((t - 0.026) * SR))
        n = min(len(env) - start, round(0.259 * SR))
        ramp = np.interp(
            np.arange(n) / SR,
            [0, 0.029, 0.067, 0.132, 0.207, 0.259],
            [0, amount, 0.91 * amount, 0.57 * amount, 0.15 * amount, 0],
        )
        env[start : start + n] = np.maximum(env[start : start + n], ramp)
    for k, f in [
        ("guitar", 0.92),
        ("edge", 0.69),
        ("distance", 0.73),
        ("horizon", 1.23),
        ("strings", 1.0),
        ("shore", 0.31),
    ]:
        x[k] *= db(-env * f)[:, None]


def afterimage(song, at, lead, horizon):
    """Catch a played syllable, then send just the resonant part through a
    longer acoustic path. In the quiet bridge we hear the decay fall in pitch."""
    for j, (q, beats, level) in enumerate(song.get("trails", [])):
        a = round(at(q) * SR)
        b = round(at(q + beats) * SR)
        src = lead[a:b].mean(1)
        if len(src) < 250 or strongest(src) < 0.002:
            continue
        src = band(src, 331, 3400, 2)
        src = trim(src, 0.121, 0.163)
        n = len(src)
        z = np.zeros((n + int(2.3 * SR), 2), "f")
        for side in (0, 1):
            initial = (-0.103, 0.121)[side]
            fin = -0.46 if j % 3 == 0 else -0.17
            curve = np.array([initial, initial * 0.41, 0.008, fin * 0.25, fin])
            rates = np.exp2(curve / 12.0)
            pressure = np.array([0.29, 0.71, 0.85, 0.96, 0.56])
            y = render_voice(src, np.column_stack((rates, pressure)), (n + 3) // 4, n)
            put(z, trim(y, 0.03, 0.14), side * 0.099, pan=(0.85 if side else -0.85))
        tail = room(z, 3.87, 1.28, 3690)
        tail = spread(tail + 0.18 * z, 1.34)
        tail = trim(tail, 0.169, 0.74)
        put(
            horizon,
            tail / max(0.00024, strongest(tail, 0.278)),
            at(q + 0.45),
            level + song["mix"].get("horizon", 0),
        )
