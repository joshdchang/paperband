"""Restrained piano and two sustaining voices derived from the actual chords."""

from functools import lru_cache
import numpy as np
import soundfile as sf
from . import SR, ASSETS
from .dsp import put, render_voice, band, strongest, trim, room
from .space import sample, TUNING


@lru_cache(maxsize=24)
def _key(n, v):
    f = ASSETS / "keys" / f"{n}_{v}.flac"
    y, sr = sf.read(f, dtype="float32")
    if sr != SR:
        raise ValueError("Mismatched piano sample rate")
    return y / max(0.01, strongest(y))


def piano(p, vel, length, soften=False):
    k = min(78, max(48, round(p / 3) * 3))
    src = _key(k, 7 if vel >= 0.68 and not soften else 4)
    n = min(round(length * SR), round(4.9 * SR))
    r = 2 ** ((p - k) / 12.0)
    y = render_voice(src, [[r, 1.0], [r, 1.0]], n, n)
    return trim(y, 0.009 if soften else 0.0009, min(length * 0.55, 0.34))


def play(song, at, frames):
    x = np.zeros((frames, 2), "f")
    for i, n in enumerate(song["melody"]):
        q, p, v = n["beat"], n["pitch"], n["velocity"]
        hold = min(n["length"] + 0.32, 4 - q % 4 + 0.18)
        if n["length"] > hold:
            hold = n["length"]
        length = at(q + hold) - at(q) + 0.16
        y = piano(p, v, length)
        put(
            x,
            y,
            at(q) + 0.002 + 0.004 * (i % 3),
            -18.2 + (v - 0.72) * 15.0,
            min(0.44, (p - 64) / 37),
        )
    return band(x, 94, 7900)


def _pairs(voicing):
    tones = {p % 12 for p in voicing if p >= 0}
    low = [p for p in range(49, 62) if p % 12 in tones]
    high = [p for p in range(59, 73) if p % 12 in tones]
    return [
        (a, b) for a in low for b in high if b - a in (3, 4, 5, 7, 8, 9, 10, 12, 15, 16)
    ]


def render(song, at, frames):
    """Two passing voices take the shortest path between chords. Hold common tones."""
    bed = np.zeros((frames, 2), dtype="f")
    pop = song["feel"] == "pop"
    prev = (54, 64)
    for i, b in enumerate(song["bars"]):
        q = 4 * i
        layer = b.get(
            "bed",
            {
                "pulse": "keys" if pop else "off",
                "pocket": "keys",
                "lift": "horizon",
            }.get(b["groove"], "off"),
        )
        if layer == "off":
            continue
        if layer not in ("keys", "horizon", "bow"):
            raise ValueError(f"Unknown bed {layer!r}")
        chord = b["voicing"]
        options = _pairs(chord)
        if not options:
            continue
        pair = min(
            options,
            key=lambda ab: (
                abs(ab[0] - prev[0])
                + abs(ab[1] - prev[1])
                + 0.43 * abs(ab[1] - ab[0] - 9)
                + 0.41 * abs(ab[1] - 64)
            ),
        )
        prev = pair
        v = (b["energy"] - 0.7) * 5.1
        if layer != "bow":
            for j, p in enumerate(pair):
                duration = at(q + 3.72) - at(q)
                x = piano(p, 0.4, duration, True)
                put(
                    bed,
                    x,
                    at(q) + 0.045 + 0.026 * j,
                    v - 29.8 - 0.96 * j,
                    [-0.39, 0.56][j],
                )
        if layer not in ("horizon", "bow"):
            continue
        for j, p in enumerate(pair):
            k = max(60, min(78, round(p / 3) * 3))
            tag = f"{k}_{(i + j) % 2 + 1}"
            src = sample("swell_" + tag)
            duration = at(q + 4.55) - at(q)
            n = round(SR * duration)
            base = 440 * 2 ** ((p - 69) / 12.0) / TUNING[tag]
            curve = np.array(
                [
                    [base * x, y]
                    for x, y in [
                        (1.0, 0.02),
                        (1.001, 0.58),
                        (0.999, 1.0),
                        (1.002, 0.83),
                        (0.998, 0.89),
                        (1.0, 0.77),
                        (1.0, 0.1),
                    ]
                ]
            )
            y = render_voice(src, curve, (n + 5) // 6, n)
            put(
                bed,
                trim(y, 0.16, 0.42) / max(strongest(y), 0.01),
                at(q) - 0.103 + j * 0.021,
                -31.8 + v,
                [0.63, -0.71][j],
            )
    x = band(bed, 150, 3890)
    return x + 0.51 * room(x, 2.6, 1.36, 4780)
