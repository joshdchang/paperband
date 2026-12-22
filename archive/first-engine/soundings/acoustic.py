"""Playable steel-string rhythm guitar.

All timing comes from the conductor, including pickups and releases. One
fretting hand chooses string lifetimes. A quieter second pass plays
partial voicings on the opposite side when the arrangement opens up.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import json

import numpy as np
import pedalboard as pb
import soundfile as sf
import soxr
from scipy import signal

from . import ASSETS as BANK, SR

ASSETS = BANK / "acoustic"
OPEN = (40, 45, 50, 55, 59, 64)
FRETS = (4, 5, 5, 5, 7, 10)
_PITCH = json.loads((ASSETS / "cents.json").read_text())
_CHORDS = tuple(json.loads((ASSETS / "strokes.json").read_text()).values())


def _n(seconds):
    return round(float(seconds) * SR)


def _amp(db):
    return 10.0 ** (db * 0.05)


def _filter(x, frequency, kind="highpass", order=2):
    sos = signal.butter(order, frequency, kind, fs=SR, output="sos")
    return signal.sosfilt(sos.astype("f"), x, axis=0)


@lru_cache(maxsize=192)
def _load(name):
    path = ASSETS / name
    stop = 5.0 if path.suffix == ".ogg" else 4.4
    with sf.SoundFile(path) as src:
        if src.samplerate != SR or src.channels != 1:
            raise ValueError(f"Expected a 48 kHz mono take: {path}")
        x = src.read(_n(stop), dtype="float32")
    if path.suffix == ".ogg":
        onset = np.argmax(abs(x[:6000]) > np.max(abs(x[:12000])) * 0.049)
        x = x[max(0, onset - _n(0.0023)) :]
        x = _filter(x, 59)
        span = _n(0.15)
    elif name.startswith("chord"):
        x = _filter(x, 137)
        span = _n(0.2)
    else:
        span = _n(0.087)
    clip = x[:span]
    level = np.sqrt(np.mean(clip * clip, dtype=np.float64))
    if not level > 1e-7:
        raise ValueError(f"Missing attack on {path}")
    # Retain some natural imbalance in the instrument's dynamic layers.
    relief = (level / 0.045) ** 0.16 if path.suffix == ".ogg" else 1.0
    return x * np.float32(0.10 * relief / level)


@lru_cache(maxsize=256)
def _response(count):
    return np.sin(np.linspace(0, np.pi * 0.5, count, dtype="f")) ** 2


def _touch(bus, start, name, speed, length, gain, pan, release=0.08, attack=0.001):
    """Mix a finite single-string sustain, without modifying cached notes."""
    if start >= len(bus) or length < 30 or start + length < 0:
        return
    length = min(length, len(bus) - start)
    x = _load(name)
    if abs(speed - 1) > 0.00005:
        # Trim before resampling. A 100 ms upstroke never needs a 5 s conversion.
        x = soxr.resample(x[: int(length * speed) + 150], SR * speed, SR, quality="MQ")
    _paint(bus, start, x[:length], gain, pan, attack, release)


# Quarter-note position, wrist movement, stroke weight. Upper strings ring
# across bass strokes. Upstrokes are the return of the same wrist trajectory.
_PATTERNS = {
    "flow": (
        (
            (0, "low", 0.96),
            (0.5, "tip", 0.31),
            (1, "brush", 1.0),
            (1.5, "up", 0.60),
            (2, "fifth", 0.47),
            (2.5, "up", 0.72),
            (3, "brush", 0.91),
            (3.5, "tip", 0.45),
        ),
        (
            (0, "root", 0.87),
            (1, "brush", 0.98),
            (1.5, "up", 0.52),
            (2, "fifth", 0.56),
            (2.5, "lift", 0.66),
            (3, "brush", 0.85),
        ),
        (
            (0, "low", 0.94),
            (0.5, "tip", 0.41),
            (1, "brush", 0.95),
            (1.5, "up", 0.65),
            (2.5, "up", 0.71),
            (3, "brush", 1.0),
            (3.5, "lift", 0.52),
        ),
        (
            (0, "low", 0.84),
            (1, "brush", 1.0),
            (1.5, "up", 0.52),
            (2, "fifth", 0.56),
            (2.5, "lift", 0.68),
            (3, "brush", 0.86),
            (3.5, "ghost", 0.61),
        ),
    ),
    "drive": (
        (
            (0, "wide", 1.0),
            (0.5, "up", 0.56),
            (1, "brush", 0.87),
            (1.5, "lift", 0.71),
            (2, "low", 0.74),
            (2.5, "up", 0.81),
            (3, "wide", 0.96),
            (3.5, "up", 0.51),
        ),
        (
            (0, "low", 1.0),
            (0.5, "up", 0.53),
            (1, "wide", 0.92),
            (1.5, "up", 0.65),
            (2, "fifth", 0.68),
            (2.5, "lift", 0.91),
            (3, "brush", 1.0),
            (3.5, "tip", 0.39),
        ),
        (
            (0, "wide", 0.95),
            (1, "brush", 1.0),
            (1.5, "up", 0.76),
            (2, "low", 0.66),
            (2.5, "up", 0.87),
            (3, "wide", 0.95),
            (3.5, "up", 0.62),
        ),
        (
            (0, "wide", 1.0),
            (0.5, "up", 0.49),
            (1, "brush", 0.84),
            (1.5, "lift", 0.76),
            (2, "low", 0.72),
            (2.5, "up", 0.76),
            (3, "brush", 0.93),
            (3.5, "ghost", 0.55),
        ),
    ),
    "hush": (
        (
            (0, "root", 0.95),
            (0.5, "middle", 0.49),
            (1, "pinch", 0.74),
            (1.5, "middle", 0.47),
            (2, "fifth", 0.74),
            (2.5, "tip", 0.58),
            (3, "pinch", 0.66),
            (3.5, "middle", 0.43),
        ),
        (
            (0, "root", 0.97),
            (0.5, "middle", 0.45),
            (1, "soft", 0.73),
            (1.5, "tip", 0.61),
            (2, "fifth", 0.81),
            (2.5, "middle", 0.52),
            (3, "pinch", 0.73),
        ),
    ),
    "stop": (((0, "wide", 1.0),),),
    "ring": (((0, "fan", 1.0),),),
    "rest": ((),),
}


@dataclass(frozen=True)
class Stroke:
    bar: int
    beat: float
    kind: str
    strings: tuple
    force: float


def _strings(allowed, kind, index):
    """Up and down strokes actually travel in opposite string order."""
    shape = tuple(allowed)
    n = len(shape)
    if n < 2:
        return shape
    middle = n // 2
    if kind == "middle":
        return (shape[middle],)
    if kind == "low":
        return shape[: min(3, n)]
    if kind == "root":
        return shape[:1]
    if kind == "fifth":
        return shape[1:3]
    if kind == "brush":
        return shape[-(4 if n > 4 and index % 3 != 1 else 3) :]
    if kind == "up":
        return shape[-(3 if index % 3 != 2 else 2) :][::-1]
    if kind == "lift":
        return shape[-4:-1][::-1]
    if kind == "tip":
        return shape[-1:] if index % 2 else shape[-2:][::-1]
    if kind == "soft":
        return shape[-3:]
    if kind == "pinch":
        return (shape[0], shape[-1 if n == 2 or index % 3 else -2])
    if kind == "ghost":
        return ()
    return shape


def _sequence(bars):
    for i, bar in enumerate(bars):
        pattern = bar["pattern"]
        options = _PATTERNS[pattern]
        allowed = tuple(k for k, note in enumerate(bar["voicing"]) if note >= 0)
        if not allowed or bar["energy"] <= 0:
            continue
        for j, (q, kind, force) in enumerate(options[i % len(options)]):
            yield Stroke(i, i * 4 + q, kind, _strings(allowed, kind, i + j), force)


def _chord(shape, bias):
    """Choose the nearest intact chord if the supplied grip permits it.

    No triad superimposed on a suspended or two-note chord, including
    open-string drones. The recorded chord is a quiet resonant countertake.
    """
    pcs = {p % 12 for p in shape if p >= 0}
    best = []
    for index, take in enumerate(_CHORDS):
        third = 3 if take["quality"] == "min" else 4
        for delta in range(-3, 4):
            root = (take["root"] + delta) % 12
            if {root, (root + third) % 12, (root + 7) % 12} <= pcs:
                best.append((abs(delta) + 0.16 * ((index + bias) % 2), index, delta))
    return min(best)[1:] if best else None


def _sustain(bus, lanes, plain):
    for events in lanes:
        for k, (start, name, ratio, gain, pan, release, attack) in enumerate(events):
            if not name:
                continue
            end = events[k + 1][0] if k + 1 < len(events) else len(bus)
            # Contact mutes the old vibration, then the next string rings.
            length = end - start + _n(0.009 if plain else 0.006)
            if k + 1 < len(events) and not events[k + 1][1]:
                release = events[k + 1][5]
            _touch(bus, start, name, ratio, length, gain, pan, release, attack)


def _player(bus, bars, at, rng, side, mode):
    plain = mode == "plain"
    lanes = [[] for _ in OPEN]
    previous = [-1] * 6
    for i, bar in enumerate(bars):
        shape = bar["voicing"]
        kind = bar["pattern"]
        if kind == "rest" or bar["energy"] <= 0:
            shape = [-1] * 6
        changed = [
            s for s, p in enumerate(shape) if previous[s] >= 0 and p != previous[s]
        ]
        if changed:
            lift = 0.0 if plain else 0.029 + 0.007 * len(changed)
            for s in changed:
                release = 0.027 if plain else rng.uniform(0.032, 0.065)
                t = at(4 * i) - lift + (0 if plain else rng.uniform(-0.011, 0.013))
                lanes[s].append((_n(t), None, 0, 0, 0, release, 0))
        if kind == "stop":
            for lane in lanes:
                lane.append((_n(at(i * 4 + 1.39)), None, 0, 0, 0, 0.073, 0))
        previous = shape

    # These six offsets stay with their strings for the whole performance.
    tuning = (1.0 if side else -1.0) * np.array(
        [2.1, 2.7, 2.4, 3.3, 2.2, 3.1]
    ) + rng.uniform(-1.2, 1.2, 6)
    for step, stroke in enumerate(_sequence(bars)):
        bar = bars[stroke.bar]
        q, kind, force = stroke.beat, stroke.kind, stroke.force
        e = float(bar["energy"])
        shape = bar["voicing"]
        strings = stroke.strings
        if side:
            if kind in ("root", "fifth", "tip", "middle", "soft", "ghost", "pinch"):
                continue
            if bar["pattern"] == "flow" and kind in ("up", "lift") and step % 3 != 1:
                continue
            if kind in ("brush", "wide", "low") and len(strings) > 2:
                strings = strings[1:] if (step + stroke.bar) % 2 else strings[:-1]
        if not strings:
            continue
        up = kind in ("up", "lift", "tip")
        delay = 0.011 if up else 0.004 if kind == "brush" else -0.004
        if side:
            delay += 0.013 + 0.004 * np.sin(q * 1.3)
        duration = 0.0138 + 0.0054 * (1 - force) - 0.0033 * e
        if kind == "fan":
            duration = 0.023
        if kind == "pinch":
            duration = 0.002
        if kind == "soft":
            duration = 0.017
        if plain:
            delay = duration = 0.0
        else:
            duration *= rng.uniform(0.86, 1.17)
            delay += rng.uniform(-0.004, 0.004)
            if kind in ("wide", "brush"):
                delay -= (len(strings) - 1) * duration * 0.29
        force *= 1.0 if plain else rng.uniform(0.944, 1.063)
        weight = -7.08 * (1 - e) + (0 if plain else 17 * np.log10(force))
        if not plain and bar["pattern"] in ("flow", "drive"):
            # A four-bar inhale and exhale. Let the moving right hand
            # emphasize a different offbeat in each measure.
            accents = (
                (0.1, -1.4, -0.61, 0.31, 0.15, 0.86, 0.16, -0.1),
                (-0.4, 0.53, -1.10, 0.11, 0.1, 0.23, -0.96, -0.74),
                (0.26, 0.13, -1.36, -0.7, -0.38, 0.54, 0.95, -0.43),
                (-0.66, 0.36, 0.23, -0.47, 0.3, 1.1, -1.01, -0.48),
            )
            weight += accents[stroke.bar % 4][round(q * 2) % 8]
        if bar["pattern"] == "hush":
            weight += 1.38
        t = at(q) + delay
        for j, s in enumerate(strings):
            note = int(shape[s])
            if j:
                t += duration * (0.91 + 0.07 * j + rng.uniform(-0.13, 0.13))
            if not plain:
                v = 0.46 * e + 0.55 * force + rng.uniform(-0.115, 0.115) - j * 0.037
                if side:
                    v -= 0.065
                vel = 3 if v > 0.89 else 2 if v > 0.56 else 1
            else:
                vel = 2
            key = min(max(note, OPEN[s]), OPEN[s] + FRETS[s])
            tag = f"{s}{vel}_{key}"
            cents = (
                0 if plain else tuning[s] + rng.uniform(-1.9, 1.8) - 0.47 * _PITCH[tag]
            )
            ratio = 2 ** ((note - key + cents * 0.01) / 12)
            level = weight + (-0.55, -1.0, -0.56, -0.8, -1.83, -2.38)[s]
            if not plain:
                if mode == "natural" and bar["pattern"] in ("flow", "drive"):
                    level += (-1.27, -1.08, -2.58, -2.93, -3.77, -5.68)[s]
                    if side:
                        level -= 1.32
                    if kind in ("fifth", "tip"):
                        level -= 1.84
                if kind == "pinch" and s >= 4:
                    level -= 4.46
                if bar["pattern"] == "hush" and s >= 3:
                    level -= 2.12
                level += rng.uniform(-1.03, 1.03) - j * 0.47
                if up:
                    level -= 1.16
                if vel == 3:
                    level -= 1.0
            pan = 0.0 if plain else (0.84 if side else -0.825) + 0.036 * (s - 2.5)
            if bar["pattern"] == "hush":
                pan *= 0.39
            if side:
                level += -7.77 + 4.4 * e
            lanes[s].append((_n(t), tag + ".ogg", ratio, level, pan, 0.025, 0.0011))
    for lane in lanes:
        lane.sort(key=lambda hit: hit[0])
    _sustain(bus, lanes, plain)


def _brush(bus, bars, at, rng):
    prev = None
    for i, bar in enumerate(bars):
        q = i * 4
        e = float(bar["energy"])
        if bar["pattern"] == "rest" or e <= 0 or max(bar["voicing"]) < 0:
            prev = None
            continue
        shape = bar["voicing"]
        level = -8 * (1 - e)
        if prev and prev != shape:
            motion = sum(abs(p - v) for p, v in zip(prev, shape) if p >= 0 and v >= 0)
            if motion >= 5 and rng.uniform() < 0.43:
                _touch(
                    bus,
                    _n(at(q) - 0.153),
                    f"grip{rng.integers(1, 3)}.flac",
                    rng.uniform(0.84, 1.32),
                    _n(0.185),
                    level - 27.64,
                    rng.uniform(-0.51, 0.51),
                    0.051,
                    0.035,
                )
            if motion > 6 and rng.uniform() < 0.54:
                _touch(
                    bus,
                    _n(at(q) - 0.192),
                    f"glide{rng.integers(0, 2)}.flac",
                    rng.uniform(0.92, 1.31),
                    _n(0.188),
                    level - 19.1,
                    rng.uniform(-0.41, 0.51),
                    0.067,
                    0.025,
                )
        take = _chord(shape, i)
        if take and bar["pattern"] in ("ring", "stop", "drive"):
            idx, delta = take
            duration = at(q + 1.88) - at(q)
            if bar["pattern"] == "ring":
                duration = 4.31 if i + 1 == len(bars) else min(4.31, at(q + 4) - at(q))
            if bar["pattern"] == "stop":
                duration = at(q + 1.36) - at(q)
            speed = 2 ** ((delta - 0.026 + rng.uniform(-0.018, 0.025)) / 12)
            _touch(
                bus,
                _n(at(q) - 0.024),
                f"chord{idx}.flac",
                speed,
                _n(duration),
                level - 4.06,
                0.47,
                min(duration * 0.44, 0.33),
                0.001,
            )
        prev = shape
        if bar["pattern"] == "stop":
            _touch(
                bus,
                _n(at(q + 1.357)),
                "mute_strings1_rr2.flac",
                0.91,
                _n(0.193),
                level - 20.2,
                0.072,
                0.11,
                0.001,
            )
    for k, stroke in enumerate(_sequence(bars)):
        bar = bars[stroke.bar]
        q, kind = stroke.beat, stroke.kind
        if kind in {"root", "tip", "middle", "pinch", "fifth", "soft"}:
            continue
        level = -8 * (1.0 - bar["energy"]) + 17 * np.log10(stroke.force)
        if kind == "ghost":
            _touch(
                bus,
                _n(at(q) - 0.009),
                f"mute_strings1_rr{1 + k % 4}.flac",
                rng.uniform(0.93, 1.1),
                _n(0.151),
                level - 20.14,
                0.03,
                0.087,
                0.002,
            )
            continue
        speed = rng.uniform(0.955, 1.23)
        if kind in ("up", "lift"):
            speed += 0.14
        idx = int(rng.integers(0, 4))
        timing = _CHORDS[idx]["center"] / speed
        _touch(
            bus,
            _n(at(q) + 0.019 - timing),
            f"rake{idx}.flac",
            speed,
            _n(0.176),
            level - 21.4,
            rng.uniform(-0.21, 0.29),
            0.05,
            0.0005,
        )


# A live two-bar steel-string strum. The first three channels are soft
# harmonic masks for the three strings' pitch classes. The fourth carries
# the broadband sweep and the player's hand. No pitch-shift on the hand.
@lru_cache(maxsize=1)
def _hands():
    parts, fs = sf.read(ASSETS / "swing.flac", dtype="float32")
    palm, r = sf.read(ASSETS / "palm.flac", dtype="float32")
    if fs != SR or r != SR or parts.shape[1] != 4:
        raise ValueError("Expected a four-channel strum and a mono muted take")
    return np.ascontiguousarray(parts.T), palm


@lru_cache(maxsize=96)
def _voice(pcs):
    # Prefer parallel shifts, minimize fret travel and preserve the order
    # of notes. Pick from the actual sounding pitches, including suspensions.
    from itertools import combinations

    candidates = [n for n in range(47, 68) if n % 12 in pcs]
    options = []
    for a, b, c in combinations(candidates, 3):
        if len({a % 12, b % 12, c % 12}) < min(3, len(pcs)):
            continue
        # Capture includes another F an octave up. Avoid crossing that note.
        if c - a > 12:
            continue
        u, v, w = a - 53, b - 57, c - 60
        cost = u * u + v * v + w * w + 1.25 * (abs(u - v) + abs(v - w))
        if min(b - a, c - b) < 2 or max(b - a, c - b) > 6:
            cost += 1_000
        options.append((cost, (u, v, w)))
    return min(options)[1] if options else None


def _lengthen(x, target):
    """Move only the tail of a strum, using a phase-aligned overlap.

    Unlike global time scaling the initial pick-to-string contact keeps its
    native speed. The alignment search avoids double attacks in the sustain.
    """
    if target <= len(x):
        return x[:target]
    a = min(_n(0.075), len(x) // 4)
    if a < 64:
        return np.pad(x, (0, target - len(x)))
    # Use the ringing middle of the stroke to hold the tail, never a new hit.
    low = max(_n(0.04), len(x) // 4)
    ends = x[-a:]
    source = x[low : len(x) - a // 2]
    if len(source) <= a:
        return np.pad(x, (0, target - len(x)))
    # A 6 kHz alignment search followed by sample-accurate refinement.
    slow = source[::8]
    corr = signal.correlate(slow, ends[::8], mode="valid")
    at = low + 8 * int(np.argmax(corr))
    left = max(0, at - 13)
    probe = x[left : min(len(x), at + a + 14)]
    i = left + int(np.argmax(np.correlate(probe, ends, "valid")))
    step = len(x) - i - a
    if step <= 0:
        return np.pad(x, (0, target - len(x)))
    out = np.empty(target, "f")
    out[: len(x)] = x
    n = len(x)
    fade = _response(a)
    splice = x[i : i + a] * fade
    while n < target:
        out[n - a : n] *= 1.0 - fade
        out[n - a : n] += splice
        move = min(step, target - n)
        out[n : n + move] = x[i + a : i + a + move]
        n += move
    return out


@lru_cache(maxsize=192)
def _swing(index, segment, shift):
    x = _hands()[0][index]
    starts = [0, 0.648, 1.115, 1.825, 2.518, 2.964, 3.442]
    clip = x[_n(starts[segment]) : _n(starts[segment + 1])]
    return (
        soxr.resample(clip, SR * 2 ** (shift / 12.0), SR, quality="HQ")
        if shift
        else clip
    )


def _paint(bus, start, vec, db, pan, attack=0.0017, release=0.041):
    n = min(len(bus) - start, len(vec))
    lo = max(0, -start)
    if lo >= n:
        return
    z = vec[:n] * np.float32(_amp(db))
    a = min(_n(attack), n // 3)
    b = min(_n(release), int(n * 0.45))
    if a:
        z[:a] *= _response(a)
    if b:
        z[-b:] *= _response(b)[::-1]
    bus[start + lo : start + n, 0] += z[lo:] * np.float32((1.0 - pan) ** 0.5)
    bus[start + lo : start + n, 1] += z[lo:] * np.float32((1.0 + pan) ** 0.5)


def _gestures(bus, bars, at, rng):
    """Play the take between three fixed gesture anchors, never as a loop."""
    _, palm = _hands()
    for i, b in enumerate(bars):
        if b["pattern"] not in ("flow", "drive") or b["energy"] <= 0:
            continue
        q = i * 4
        e = b["energy"]
        pcs = tuple(sorted({n % 12 for n in b["voicing"] if n >= 0}))
        if not pcs:
            continue
        shifts = _voice(pcs)
        is_drive = b["pattern"] == "drive"
        g = -7.66 * (1.0 - e)
        if shifts is not None:
            # Two distinct down/up/up phrases in the recorded source.
            for j, (start, stop) in enumerate(((0, 1.5), (1.5, 2.5), (2.5, 4))):
                k = 3 * (i % 2) + j
                # Position each actual pick relative to the wrist, including
                # its recorded lead-in, rather than quantizing the sample starts.
                leadin = (0.012, 0.032, 0.026, 0.04, 0.024, 0.028)[k]
                t = at(q + start) - leadin + rng.uniform(-0.006, 0.006)
                length = at(q + stop) - t + (0.027 if j != 2 else -0.026)
                y = np.zeros(_n(length), "f")
                for lane, shift in enumerate(shifts):
                    z = _swing(lane, k, shift)
                    y += _lengthen(z, len(y))
                z = _swing(3, k, 0)
                y[: min(len(z), len(y))] += z[: len(y)] * 0.88
                _paint(
                    bus,
                    _n(t),
                    y,
                    g + 0.27 + (0.83 if is_drive else 0) + rng.uniform(-0.77, 0.73),
                    0.84,
                    0.0032 if k else 0.0002,
                    0.082,
                )
        # A real muted pass shadows the right hand. Turned down until its
        # musical content almost disappears, it supplies the sound of wood.
        for j in range(8):
            k = i % 4 * 8 + j
            v = palm[k * 9600 : (k + 1) * 9600]
            if np.max(abs(v)) < 0.007:
                continue
            if not is_drive and j not in (0, 2, 3, 5, 6, 7):
                continue
            y = soxr.resample(v, SR * rng.uniform(0.847, 1.06), SR, quality="MQ")
            _paint(
                bus,
                _n(at(q + j * 0.5) - 0.013 + rng.uniform(-0.009, 0.009)),
                y,
                g + (-7.8 if is_drive else -11),
                -0.48,
                0.003,
                0.056,
            )


def render(song, at, frames, *, mode="natural"):
    """Return 48 kHz stereo samples. Modes plain, strings, natural."""
    if mode not in ("plain", "strings", "natural"):
        raise ValueError(f"Unknown acoustic performance mode {mode!r}")
    bars = song["bars"]
    bus = np.zeros((frames, 2), "f")
    if frames == 0:
        return bus
    rng = np.random.SeedSequence([int(song["seed"]), 2717]).spawn(3)
    _player(bus, bars, at, np.random.default_rng(rng[0]), False, mode)
    if mode != "plain":
        _player(bus, bars, at, np.random.default_rng(rng[1]), True, mode)
    if mode == "natural":
        _brush(bus, bars, at, np.random.default_rng(rng[2]))
        _gestures(bus, bars, at, np.random.default_rng(rng[0].spawn(1)[0]))
    bus = _filter(bus, 95)
    chain = pb.Pedalboard(
        [
            pb.PeakFilter(cutoff_frequency_hz=248, gain_db=2.53, q=1.76),
            pb.PeakFilter(cutoff_frequency_hz=512, gain_db=-2.71, q=1.24),
            pb.PeakFilter(cutoff_frequency_hz=931, gain_db=-5.62, q=1.45),
            pb.PeakFilter(cutoff_frequency_hz=2267, gain_db=-1.98, q=0.75),
            pb.HighShelfFilter(cutoff_frequency_hz=7000, gain_db=-3.84, q=0.71),
            pb.Compressor(threshold_db=-18.0, ratio=1.84, attack_ms=24, release_ms=134),
        ]
    )
    bus = chain(np.ascontiguousarray(bus.T), SR).T.copy()
    bus *= 1.16
    return bus
