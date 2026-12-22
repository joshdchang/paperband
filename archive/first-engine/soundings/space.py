"""Familiar sounds from Last Ferry, plus a bendable electric string and phrase swells."""

from functools import lru_cache
import json
import math
import numpy as np
import soundfile as sf
from scipy.interpolate import PchipInterpolator
from . import SR, ASSETS
from .score import note
from .dsp import band, db, put, render_voice, room, strongest, trim

BANK = ASSETS / "space"
TUNING = json.loads((BANK / "tuning.json").read_text())


@lru_cache(maxsize=24)
def sample(name):
    x, sr = sf.read(BANK / (name + ".flac"), dtype="float32")
    if sr != SR:
        raise ValueError("Soundings space bank needs 48 kHz files")
    x.setflags(write=False)
    return x


def bend(start, end, duration, take=0):
    """Like working a volume pedal before letting the bar drift into pitch."""
    d = end - start
    u = np.array(
        [0, 0.07, 0.13, 0.22, 0.32, 0.382, 0.456, 0.53, 0.61, 0.715, 0.82, 0.931, 1]
    )
    if d >= 0:
        knots = [
            start - 1.63,
            start - 0.42,
            start - 0.05,
            start + 0.11,
            start + 0.21,
            start + 0.12,
            start + 0.31 * d,
            start + 0.60 * d,
            end - 0.31,
            end + 0.045,
            end - 0.04,
            end - 0.18,
            end - 0.67,
        ]
        amp = [0, 0.09, 0.52, 0.91, 0.79, 0.52, 0.37, 0.68, 0.88, 0.73, 0.46, 0.102, 0]
    else:
        knots = [
            start - 2.31,
            start - 1.13,
            start - 0.22,
            start + 0.04,
            start + 0.06,
            start - 0.27,
            start + 0.34 * d,
            start + 0.75 * d,
            end + 0.08,
            end - 0.07,
            end + 0.05,
            end - 0.4,
            end - 1.26,
        ]
        amp = [0, 0.12, 0.54, 0.87, 0.96, 0.72, 0.35, 0.58, 0.79, 0.48, 0.22, 0.11, 0]
    size = round(SR * duration)
    step = 48
    t = np.arange(1 + math.ceil(size / step)) * step / SR
    frac = np.minimum(t / duration, 1.0)
    p = PchipInterpolator(u, knots)(frac)
    env = PchipInterpolator(u, amp)(frac)
    p += np.sin(
        2 * np.pi * 4.27 * t + take * 1.91 + 1.23 * np.sin(5.1 * t)
    ) * np.interp(
        frac,
        [0, 0.18, 0.28, 0.51, 0.74, 0.87, 1],
        [0, 0.02, 0.086, 0.029, 0.11, 0.06, 0.023],
    )
    p += 0.018 * np.sin(17.85 * t + take)
    env *= 1.0 + 0.048 * np.sin(7.7 * t + take) + 0.039 * np.sin(t * 19.1 - take * 0.8)
    # Select an upper source for longer, slower bends to preserve the full release.
    center = max(
        60,
        min(
            78, round((np.median(p) + max(0.0, 12.0 * np.log2(duration / 5.4))) / 3) * 3
        ),
    )
    key = f"{center}_{take % 2 + 1}"
    source = sample("swell_" + key)
    speed = 440.0 * np.exp2((p - 69.0) / 12.0) / TUNING[key]
    if speed[:-1].sum() * step > len(source) - 128:
        # Crossfade between sustained cycles if a slow passage outlasts the source.
        extra = round(2.5 * SR)
        cycles = np.rint(extra * TUNING[key] / SR)
        count = round(cycles * SR / TUNING[key])
        length = round(0.13 * SR)
        q = round(1.04 * SR)
        a = np.linspace(0, 1, length, dtype="f")
        while len(source) < speed[:-1].sum() * step + 128:
            blend = (1.0 - a) * source[q + count : q + count + length] + a * source[
                q : q + length
            ]
            source = np.concatenate((source[: q + count], blend, source[q + length :]))
    return trim(
        render_voice(source, np.stack([speed, env], axis=1), step, size), 0.004, 0.052
    )


def render(song, at, frames):
    out = np.zeros((frames, 2), dtype="f")
    wet = np.zeros_like(out)
    if song["intro"] == "harbor":
        put(out, sample("memory"), at(0) - 8.36, song.get("intro_gain", 0.0))
        # Leave the shore almost completely before revisiting it at the very end.
        put(out, sample("water"), frames / SR - 11.85, -5.0)
    for item in song.get("return_calls", []):
        beat, gain = item
        put(
            out,
            trim(sample("calls")[round(SR * 3.03) : round(SR * 6.59)], 0.33, 0.49),
            at(beat),
            gain,
        )
    for j, b in enumerate(song["bends"]):
        q = b["beat"]
        length = at(q + b.get("length", 4)) - at(q)
        a = bend(note(b["from"]), note(b["to"]), length, j)
        vol = b.get("db", -24)
        t = at(q)
        dry = np.zeros((len(a) + int(1.13 * SR), 2), "f")
        put(dry, a, 0, 0, b.get("pan", -0.17 if j % 2 == 0 else 0.22))
        for v, delay, pan in [
            (-9.55, 0.097, 0.81),
            (-12.0, 0.219, -0.86),
            (-16.7, 0.524, 0.67),
            (-20.0, 0.823, -0.71),
        ]:
            put(dry, a, delay, v, pan)
        norm = vol - 20 * np.log10(max(strongest(dry, 0.37), 1.0e-6))
        put(out, dry, t, norm)
        put(wet, dry, t, norm)
    if song["bends"]:
        halo = room(band(wet, 270, 3333), 3.92, 1.52, 4560)
        put(out, halo, 0.051, -3.1)
    return out


def anticipate(song, at, guitar, lead):
    """Reverse the decay of the actual upcoming voicing, not a stock noise riser."""
    out = np.zeros_like(guitar)
    for i, q in enumerate(song["swells"]):
        stop = round(at(q) * SR)
        d = min(round((at(q) - at(q - 2.25)) * SR), stop, len(out) - stop)
        if d < 0.1 * SR:
            continue
        body = band(guitar[stop : stop + d] + lead[stop : stop + d] * 0.63, 310, 5560)
        if strongest(body) < 1e-5:
            continue
        pull = room(body, 1.7, 0.98, 4890)
        pull = trim(pull[::-1].copy(), d * 0.76 / SR, 0.064)
        scale = db(song.get("swell_db", -30)) / max(strongest(pull), 0.0001)
        out[stop - d : stop] += pull * scale
    return out
