"""Reharmonise the field recordings and let an unstruck piano ring in sympathy.

The high part alternates the isolated B of the harbor duet with a sustained
guitar harmonic. A low bowed string carries D across the moving bass. The dry
piano attack is only audible at the end of the bridge.
"""

from functools import lru_cache
import numpy as np
from . import space, wharf, bows, keys, SR
from .score import note
from .dsp import band, room, trim, render_voice, put, strongest, spread


def _shape(source, origin, points, duration, voice, motion, phase, skew=0):
    n = round(SR * duration)
    m = 96
    t = np.arange((n + m - 1) // m + 1) * m / SR
    along = np.minimum(t / duration, 1.0)
    p = np.interp(along, *zip(*points))
    # One breath, two different tape transports. Their longest drift is shared.
    p += motion * (
        0.049 * np.sin(3.37 * t + phase)
        + 0.021 * np.sin(6.19 * t + 0.2 * voice)
        + 0.019 * np.sin(26.7 * t + 0.59 * phase)
        + 0.008 * np.cos(48 * t)
        + skew
    )
    rate = np.exp2((p - origin) / 12)
    gain = np.interp(
        along,
        [0, 0.085, 0.23, 0.37, 0.63, 0.76, 0.93, 1],
        [0.0, 0.4, 0.88, 1.0, 0.68, 0.9, 0.38, 0],
    )
    start = max(
        0,
        min(
            round(SR * (0.061 + voice * 0.145)),
            len(source) - round(rate[:-1].sum() * m) - 2,
        ),
    )
    return trim(
        render_voice(source, np.column_stack((rate, gain)), m, n, start), 0.042, 0.083
    )


@lru_cache(maxsize=10)
def _resonance(p):
    # The soundboard rings after the hammer has already left the strings.
    raw = keys.piano(p, 0.52, 4.4, True)
    octave = 440 * 2 ** ((p - 69) / 12)
    z = band(raw, octave * 0.78, octave * 4.62, 2)
    z = trim(z, 0.061, 0.59)
    return z / max(strongest(z, 0.225), 1.0e-6)


def _undertone(out, q, p, d, vol, at, index):
    group = "vc"
    source = min(bows.BANK["cello"][1], key=lambda n: abs(n - p))
    start = at(q) - 0.23
    duration = at(q + d) - start + 0.39
    for j in range(2):
        # The slow lower side is always present. Let the quieter desk enter late.
        x = bows.take(group, source)
        rise = [(0, p - 0.13), (0.15, p - 0.01), (0.8, p + 0.025), (1.0, p - 0.08)]
        y = _shape(x, source, rise, duration, j, 0.77, index * 0.7, (-0.05, 0.048)[j])
        y = band(y, 78, 1060, 3)
        put(
            out,
            y / max(strongest(y, 0.41), 0.00025),
            start + j * 0.088,
            vol - 4.13,
            (-0.57, 0.57)[j],
        )


def _foghorn(out, q, pitch, other, d, vol, at, index):
    # One phrase sung by two *non-vocal* recordings. Resolve the line while
    # the water and the upper partials of the guitar ring out behind it.
    start = at(q) - 0.19
    dur = at(q + d) - start + 0.27
    for side in range(2):
        a = pitch if not side else pitch - 12
        b = other if not side else other - 12
        slide = [
            (0, a - 0.79),
            (0.14, a - 0.036),
            (0.33, a + 0.067),
            (0.4, a + 0.02),
            (0.48, 0.57 * a + 0.43 * b),
            (0.558, b - 0.12),
            (0.644, b + 0.01),
            (0.88, b),
            (1, b - 0.27),
        ]
        if side == 0:
            x = wharf.partials()
            base = 59
            # Tape-lengthen around the second call before the upper transposition.
            if dur * 2 ** ((max(a, b) - base) / 12) > len(x) / SR - 0.44:
                extended = x.copy()
                fade = np.linspace(0.0, 1.0, 8820, dtype="f")
                seg = x[round(1.51 * SR) : round(4.87 * SR)]
                for _ in range(4):
                    extended = np.concatenate(
                        (
                            extended[: -len(fade)],
                            extended[-len(fade) :] * (1 - fade)
                            + seg[: len(fade)] * fade,
                            seg[len(fade) :],
                        )
                    )
                x = extended
        else:
            k = int(np.clip(round((a + b) / 6) * 3, 60, 78))
            key = f"{k}_{1 + index % 2}"
            x = space.sample("swell_" + key)
            base = 69 + 12 * np.log2(space.TUNING[key] / 440)
        z = _shape(
            x, base, slide, dur, side, 1.18, index * 0.9, 0.051 if side else -0.034
        )
        y = band(z, 227, 3190, 3)
        pan = (0.58 if index % 2 else -0.51) * (1 if side == 0 else -1)
        put(
            out,
            y / max(strongest(y, 0.297), 1.0e-5),
            start + side * 0.092,
            vol - 2.5 - side * 2.4,
            pan,
        )


def _glass(piano, q, p, d, vol, at, j):
    # Reverse a pitch-specific decay rather than framing the landing with noise.
    target = at(q)
    dur = min(4.2, at(q + d) - target)
    n = round(SR * dur)
    chime = _resonance(p)[:n]
    if len(chime) < 100:
        return
    dry = trim(chime, min(0.43, dur * 0.29), min(1.0, dur * 0.33))
    place = 0.61 if j % 2 else -0.53
    put(piano, dry / max(0.001, strongest(dry, 0.169)), target - 0.13, vol, place)
    reverse = trim(chime[: min(n, round(0.98 * SR))][::-1], 0.34, 0.031)
    put(
        piano,
        reverse / max(0.001, strongest(reverse, 0.14)),
        target - len(reverse) / SR,
        vol - 2.3,
        -place,
    )


def _memory(choir, q, d, level, semitones, at):
    # The *same* horn attack and swell as the introduction, filtered through
    # the rear of the room. Its contour survives after changing the key.
    source = space.sample("memory")
    start = at(q)
    duration = at(q + d) - start
    n = round(duration * SR)
    rate = 2 ** (semitones / 12)
    seek = max(0, round((7.4 - rate * duration) * SR))
    t = np.linspace(0, 1, 23)
    motion = rate * np.exp2((0.08 * np.sin(t * 13.3) + 0.036 * np.sin(t * 29.4)) / 12)
    levelcurve = np.interp(
        t, [0, 0.12, 0.38, 0.71, 0.91, 1.0], [0, 0.69, 1.0, 0.83, 0.47, 0.0]
    )
    paths = np.column_stack((motion, levelcurve))
    cloud = np.stack(
        [render_voice(ch, paths, (n + 21) // 22, n, seek) for ch in source.T], axis=1
    )
    cloud = trim(band(cloud, 149, 3260), 0.28, 0.56)
    put(choir, cloud / max(0.0001, strongest(cloud, 0.28)), start, level)


def render(song, at, frames):
    body = np.zeros((frames, 2), "f")
    choir = np.zeros_like(body)
    piano = np.zeros_like(body)
    for j, (q, p, d, g) in enumerate(song.get("pedals", [])):
        _undertone(body, q, note(p), d, g, at, j)
    for j, (q, p, b, d, g) in enumerate(song.get("echoes", [])):
        _foghorn(choir, q, note(p), note(b), d, g, at, j)
    for j, (q, p, d, g) in enumerate(song.get("glass", [])):
        _glass(piano, q, note(p), d, g, at, j)
    for q, d, level, semitones in song.get("memories", []):
        _memory(choir, q, d, level, semitones, at)
    send = band(choir + 1.14 * piano + 0.36 * body, 231, 4490, 2)
    tower = spread(room(send, 4.7, 1.54, 4210), 1.53)
    body += 0.6 * choir + 0.72 * piano
    put(body, tower, 0.076, -2.81)
    return body
