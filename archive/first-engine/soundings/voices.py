"""A close piano, bowed melody and a second electric line for the live ensemble."""

import numpy as np
from scipy import signal
from . import SR, keys, phrase, bows, edge
from .score import note
from .dsp import band, put, trim, render_voice, room, strongest, spread


# The loudness of a piano note is set by the player. Avoid matching the decay
# of a short tuck to that of a key held down for two full bars.
def piano(song, at, n):
    out = np.zeros((n, 2), "f")
    rng = np.random.default_rng(song["seed"] + 422)
    for i, (q, p, d, g) in enumerate(song["piano"]):
        p = note(p)
        key = int(np.clip(round(p / 3) * 3, 48, 78))
        t = at(q) + rng.uniform(-0.008, 0.014) + (0.009 if p < 72 else -0.004)
        velocity = np.clip((g + 29) / 12.0, 0, 1)
        duration = at(q + d) - at(q)
        length = duration + min(0.7, 0.174 + duration * 0.48)
        rate = 2 ** ((p - key) / 12)
        amount = min(1, velocity * 1.1)
        a = keys._key(key, 4)
        b = keys._key(key, 7)
        sample_count = round(min(length, 4.78 / rate) * SR)
        m = 96
        time = np.arange(1 + (sample_count + m - 1) // m) * m / SR
        # The keyboard wavers as a unit, so a chord keeps its tuning.
        wobble = (
            2.9 * np.sin(2.71 * (t + time))
            + 0.86 * np.sin(27.0 * (t + time))
            + 0.41 * np.sin(62 * time + i)
        )
        rate = rate * np.exp2(wobble / 1200.0)
        damp = 1 + 0.24 * np.minimum(time, 0.6)
        controls = np.column_stack((rate, damp))
        x = render_voice(a if g < -22.5 else b, controls, m, sample_count)
        x = trim(x, 0.0048 if g >= -22.5 else 0.009, min(0.53, 0.494 * length))
        x = band(x, 75 if p < 59 else 155, 3450 + amount * 5340, 2)
        x = x / max(0.001, strongest(x[: int(0.34 * SR)], 0.123))
        if g > -22 and key >= 60:
            # A soft octave on the lower felt reinforces the body of the tune.
            src = keys._key(max(48, key - 12), 4)
            half = render_voice(src, controls, m, sample_count)
            half = trim(band(half, 141, 2370), 0.017, min(0.43, duration * 0.56))
            put(
                out,
                half / max(0.001, strongest(half, 0.129)),
                t + 0.016,
                g - (13.16 if p >= 69 else 18.96),
                0.261 if p >= 69 else -0.17,
            )
            x = np.tanh(x * 0.572) / 0.51
        pan = float(np.clip((p - 65) * 0.012, -0.29, 0.24))
        put(out, x, t, g, pan)
        # A little sound from across the soundboard arrives after the hammer.
        put(
            out,
            band(x, 243, 4560),
            t + 0.0156 + 0.00052 * (p % 3),
            g - 17,
            -0.68 if p >= 65 else 0.63,
        )
    color = band(out, 415, 4800)
    out += 0.25 * (np.tanh(color * 7.0) / 7.0)
    out = band(out, 74, 12400)
    sends = band(out, 276, 4850)
    # One dark repeat rides the dotted eighth, a second is felt on the other side.
    put(out, band(sends, 389, 2630), 0.749 * 60 / song["bpm"], -18.34, 0.59)
    put(out, band(sends, 250, 4120), 1.488 * 60 / song["bpm"], -22.61, -0.74)
    tail = room(sends, 2.57, 1.47, 5740)
    put(out, spread(tail, 1.23), 0.034, -4.6)
    return out


def bowed(song, at, n):
    """Start in the body of a bow for connected notes, use the recorded attack for a fresh draw."""
    out = np.zeros((n, 2), "f")
    rng = np.random.default_rng(song["seed"] + 673)
    line = song["bowed"]
    for i, (q, p, d, g) in enumerate(line):
        p = note(p)
        link = i and abs(q - (line[i - 1][0] + line[i - 1][2])) < 0.23
        new = not link or i % 5 == 0
        prev = note(line[i - 1][1]) if link else p
        to = at(q)
        dur = at(q + d) - to
        attack = min(0.21 if new else 0.08, dur * 0.56)
        release = min(0.31, dur * 0.45)
        for side in (0, 1):
            group = "violins" if p > 62 else "cello"
            ab, points = bows.BANK[group]
            base = sorted(points, key=lambda k: abs(p - k))[side]
            sample = bows.take(ab, base)
            count = round(SR * (dur + 0.62 * (attack + release)))
            m = 96
            t = np.arange(1 + (count + m - 1) // m) * m / SR
            pitch = np.clip(prev - p, -1.2, 1.2) if link else -0.23
            u = np.clip(t / attack, 0, 1)
            pitch = (
                pitch * (1 - u * u * (3 - 2 * u))
                + 0.023 * np.sin(18 * t + side * 1.48 + i)
                + (0.044 if side else -0.035)
                + rng.uniform(-0.022, 0.022)
            )
            rate = np.exp2((p - base + pitch) / 12.0)
            gain = np.interp(
                t / max(0.15, dur),
                [0, 0.15, 0.5, 0.74, 1.0, 1.3],
                [0.86, 0.95, 1, 0.88, 1.04, 0.85],
            )
            begin = 0.028 if new and side == 0 else 0.57 + rng.uniform(0.0, 1.64)
            begin = max(
                0, min(int(begin * SR), len(sample) - round(sum(rate[:-1]) * m) - 7)
            )
            x = render_voice(sample, np.column_stack((rate, gain)), m, count, begin)
            x = trim(x, attack, release)
            x = band(x, 204, 4880, 2)
            put(
                out,
                x / max(0.001, strongest(x, 0.18)),
                to - 0.65 * attack + 0.021 * side,
                g - (4.6 if side else 1.7),
                0.6 if side else -0.36,
            )
    return 0.93 * out + 0.48 * room(out, 2.24, 1.47, 5020)


def harmonies(song, at, n):
    """A second guitar frets a counterline. The hands can hold one string while bending the other."""
    buf = np.zeros(n, "f")
    rng = np.random.default_rng(song["seed"] + 79)
    for i, (q, p, d, g) in enumerate(song["harmony"]):
        p = note(p)
        start = at(q) + rng.uniform(0.004, 0.024)
        end = at(q + d)
        hit = dict(pitch=p, touch="hang" if d > 1.25 else "pick", velocity=0.83)
        take = phrase._passage([(hit, start)], end, 0.13, 1 + (i % 2), rng, g + 23)
        phrase._lay(buf, take, start, 0.0)
    z = phrase._amplify(buf)
    z = 0.62 * z + 0.38 * signal.oaconvolve(z, edge._cabinet(True))[:n]
    out = np.zeros((n, 2), "f")
    put(out, z, 0, -4.91, 0.49)
    put(out, band(z, 216, 4420), 0.024, -13.84, -0.77)
    return out
