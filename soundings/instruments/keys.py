"""Recorded instruments, one recording or more a note: basses, pianos, bars and strings. `sub_synth` is the one here that is not a recording."""
from collections import defaultdict
from dataclasses import dataclass, field
from functools import lru_cache, partial

import numpy as np

from .. import SR, ledger
from ..measure import loudness
from ..recordings import even, index, read, sustain
from ..sound import add, db, fade, highpass, lowpass, put, tilt
from . import instrument
from .playing import FULL, RANGE

REACH = 3  # semitones a recording may be moved
BLEND = 0.05  # velocity either side of a layer boundary where both layers sound


@dataclass(frozen=True)
class Voice:
    folder: str
    low: int
    high: int
    release: tuple = (0.35, 0.2)  # seconds to fall 60 dB after note-off, lowest to highest note
    undamped: int = 200  # notes from here up ring on after note-off
    edges: tuple = (0.5,)  # velocity boundaries between layers
    layers: tuple = (0, 1)
    parts: tuple = ("",)  # sounded together, each (part) or picked by register
    pan: dict = field(default_factory=dict)
    tilt: float = 7.0  # dB of brightness from bottom to top of the velocity range
    corner: float = 1200.0
    attack: float = 0.0
    sustain: bool = False
    top: float = 0.0  # low-pass Hz, 0 = none
    gain: float = 0.0
    clicks: int = 0  # the recordings under this note click: they are played from two frets up, slowed

    def __hash__(self):
        return id(self)


VOICES = {
    "bass_electric": Voice("bass_electric", 26, 72, (0.25, 0.15), edges=(0.35, 0.6, 0.82), layers=(0, 1, 2, 3), tilt=10, corner=300, clicks=30),
    "bass_upright": Voice("bass_upright", 24, 55, (0.3, 0.2), tilt=12, corner=300, layers=(0,), edges=()),
    "piano_soft": Voice("piano_soft", 24, 98, (0.5, 0.22), undamped=90, edges=(0.55,), corner=900, tilt=13),
    "piano_upright": Voice("piano_upright", 36, 98, (0.45, 0.2), undamped=90, edges=(0.55,), corner=900, tilt=9),
    "rhodes": Voice("rhodes", 27, 98, (0.4, 0.2), edges=(0.4, 0.75), layers=(0, 2, 4), corner=600),
    "vibraphone": Voice("vibraphone", 53, 90, (0.8, 0.5), edges=(0.5, 0.8), layers=(1, 2, 3), corner=1200, tilt=10),
    "marimba": Voice("marimba", 41, 98, (0.8, 0.5), undamped=0, edges=(0.6,), layers=(1, 2), corner=900),
    "glockenspiel": Voice("glockenspiel", 76, 110, (1.2, 0.8), undamped=0, edges=(0.4, 0.7), layers=(0, 1, 2), corner=3000, tilt=12),
    "strings": Voice("strings", 36, 88, (0.9, 0.6), edges=(0.55,), parts=("cello", "viola", "violin"), corner=1200, attack=0.12, sustain=True),
    "pad": Voice("strings", 36, 88, (2.2, 1.8), edges=(), layers=(0,), parts=("cello", "viola", "violin"), pan={"cello": 0.0, "viola": 0.45, "violin": -0.45}, tilt=5, corner=700, attack=0.9, sustain=True, top=1800),
}

def loud_at(voice, velocity):
    return FULL + voice.gain + RANGE * np.log10(max(0.02, min(1.0, velocity)))


@lru_cache(maxsize=None)
def _rows(folder, part, layer):
    return [r for r in index(folder) if r["part"] == part and r["layer"] == layer]


def _choices(voice, part, layer, midi):
    """Recordings to rotate through for this pitch: all takes of the nearest note, or,
    when there is a single take, the two nearest notes if both are close."""
    near = sorted((abs(r["midi"] - midi), r["midi"], r["take"], i) for i, r in enumerate(_rows(voice.folder, part, layer)) if abs(r["midi"] - midi) <= REACH)
    if not near:
        return []
    rows = _rows(voice.folder, part, layer)
    best = [rows[i] for d, m, _, i in near if m == near[0][1]]
    if len(best) == 1 and len(near) > 1 and near[1][0] <= 2:
        best.append(rows[near[1][3]])
    return best


def _parts(voice, midi):
    if voice.folder != "strings":
        return voice.parts
    if voice.pan:  # the pad layers every section that has the note
        return tuple(p for p in voice.parts if _choices(voice, p, voice.layers[0], midi))
    return ("cello",) if midi < 56 else ("viola",) if midi < 67 else ("violin",)


def _correction(voice, row, midi):
    """dB that brings this recording to the instrument's common level curve: flat, but
    easing off by 3 dB an octave above C5 (short high notes otherwise stick out)."""
    ease = -3.0 * max(0.0, (midi - 72) / 12)
    return FULL + ease - row["level"]


def _layer(voice, part, layer, midi, length, turn):
    rows = _choices(voice, part, layer, midi)
    if not rows:
        return None
    row = rows[turn % len(rows)]
    speed = 2 ** ((midi - row["midi"] - row["cents"] / 100) / 12)
    y, lead = read(voice.folder, row, speed, min(length, 16.0) if voice.sustain else length, pre=0.03 if voice.sustain else 0.004)
    y = y * np.float32(db(_correction(voice, row, midi)))
    return y, lead


def _align(a, b, midi):
    """Shift b by up to half a period so two layers of one note add instead of cancel."""
    half = int(SR / (440 * 2 ** ((midi - 69) / 12)) / 2) + 1
    i, n = int(0.04 * SR), int(0.2 * SR)
    p, q = lowpass(a[: i + n + half], 1200).mean(axis=1), lowpass(b[: i + n + 2 * half], 1200).mean(axis=1)
    if len(p) < i + n or len(q) < i + n + half:
        return b
    scores = [float(np.dot(p[i : i + n], q[i + s : i + s + n])) for s in range(-half, half + 1)]
    s = int(np.argmax(scores)) - half
    if s <= 0:
        return np.concatenate([np.zeros((-s, 2), "f"), b]) if s else b
    b = b[s:].copy()  # the cut starts inside the fade-in, so fade again
    b[:96] *= np.linspace(0, 1, 96, dtype="f")[:, None]
    return b


def struck(name, part, midi, length, velocity, turn):
    """(One part of an instrument as recorded, seconds before it speaks), from the layer that was played about this hard, or two of them near a border."""
    voice, mix = VOICES[name], None
    for k, edge in enumerate(voice.edges):
        if abs(velocity - edge) < BLEND:
            w = (velocity - edge + BLEND) / (2 * BLEND)
            mix = [(k, 1 - w), (k + 1, w)]
    heard = []
    for z, w in mix or [(int(np.searchsorted(voice.edges, velocity, side="right")), 1.0)]:
        got = _layer(voice, part, voice.layers[z], midi, length, turn)
        if got is None:  # this layer has no recording close enough: use its neighbour
            got = next((g for l in voice.layers if (g := _layer(voice, part, l, midi, length, turn))), None)
        if got is None:
            raise ValueError(f"{name}: no recording within {REACH} semitones of {midi}")
        heard.append((got, w))
    (y, lead), w = heard[0]
    if len(heard) == 2:
        y2 = _align(y, heard[1][0][0], midi)
        n = min(len(y), len(y2))
        y = y[:n] * np.float32(w) + y2[:n] * np.float32(heard[1][1])
    return y, lead


def let_go(y, at, fall):
    """In place: from sample `at` on it dies away, 60 dB in `fall` seconds. Dampers and stopped bows take a few ms to act, so the corner is round."""
    if at < len(y):
        env = db(-60 * (np.arange(len(y) - at, dtype="f") / SR) / fall).astype("f")
        n = min(len(env), int(0.02 * SR))
        env[:n] = 1 + (env[:n] - 1) * np.sin(np.linspace(0, np.pi / 2, n, dtype="f")) ** 2
        y[at:] *= env[:, None]


def note(name, midi, duration, velocity, turn=0):
    """(audio, seconds before the beat it should start)."""
    voice = VOICES[name]
    f0 = 440 * 2 ** ((midi - 69) / 12)
    fall = voice.release[0] + (voice.release[1] - voice.release[0]) * ((midi - voice.low) / (voice.high - voice.low))
    damped = midi < voice.undamped
    length = duration + fall * 1.2 + 0.05 if damped else 9.0
    total, lead = None, 0.0
    for part in _parts(voice, midi):
        y, lead = struck(name, part, midi, length, velocity, turn)
        if voice.pan:
            p = voice.pan[part]
            y = y * (np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)], "f") * np.sqrt(2))
        if voice.sustain:
            y = sustain(even(y), int(length * SR))
        n = len(y) if total is None else min(len(total), len(y))
        total = y.copy() if total is None else total[:n] + y[:n]
    total = highpass(total, max(24.0, min(0.6 * f0, 180.0)))  # the room's rumble and hands on the instrument
    total = tilt(total, voice.tilt * (velocity - 0.5), max(1.5 * f0, min(voice.corner, 4 * f0)))
    if voice.top:
        total = lowpass(total, max(voice.top * (0.6 + velocity), 1.6 * f0))
    # as loud as it was asked for, measured where the note speaks
    at = (lead, 0.4) if not voice.sustain else (1.0, 1.5) if len(total) >= 2.2 * SR else (min(0.5, 0.4 * len(total) / SR), 0.5 * len(total) / SR)
    fix = loud_at(voice, velocity) - 3.0 * max(0.0, (midi - 72) / 12) - loudness(total, *at)
    total *= np.float32(db(np.clip(fix, -40, 40)))
    if voice.attack:
        n = min(len(total), int(voice.attack * SR))
        total[:n] *= (np.sin(np.linspace(0, np.pi / 2, n, dtype="f")) ** 2)[:, None]
    if damped:
        let_go(total, int((lead + duration) * SR), fall)
    return fade(total, 0, 0.03), lead


@instrument("sub_synth")
def sub(notes, seconds, seed=0):
    """A synthesized sub: a sine with soft saturation, folded into 30-60 Hz. Not a recording."""
    out = np.zeros((int(round(seconds * SR)), 2), "f")
    for when, midi, duration, velocity in notes:
        f = 440 * 2 ** ((midi - 69) / 12)
        while f >= 60:
            f /= 2
        while f < 30:
            f *= 2
        n = int((duration + 0.12) * SR)
        t = np.arange(n) / SR
        env = np.minimum(1, t / 0.012) ** 2 * np.where(t < duration, 1, np.cos(np.clip((t - duration) / 0.12, 0, 1) * np.pi / 2) ** 2)
        y = np.tanh(1.2 * np.sin(2 * np.pi * f * t)) / np.tanh(1.2) * env
        y = y / np.sqrt(0.5) * db(FULL + RANGE * np.log10(max(0.02, velocity)))
        add(out, np.repeat(y[:, None], 2, axis=1).astype("f"), when)
    return fade(out, 0, .02)


def recorded(name, notes, seconds, seed=0):
    """Every note from the nearest recording as loud, in turn where there are several, two layers together near a border."""
    rng = np.random.default_rng(seed)
    turns = defaultdict(lambda: int(rng.integers(4)))
    out = np.zeros((int(round(seconds * SR)), 2), "f")
    for when, midi, duration, velocity in sorted(notes):
        ledger.note(name, when, midi, duration)
        turns[midi] += 1
        y, lead = note(name, midi, duration, float(np.clip(velocity, 0.02, 1)), turns[midi])
        add(out, y, when - lead)
    return fade(out, 0, .02)


def play(name, notes, seconds, seed=0):
    """The notes as recorded; those whose recordings click, once from two frets up, slowed."""
    clicks = VOICES[name].clicks
    out = recorded(name, [n for n in notes if n[1] >= clicks], seconds, seed)
    slow = 2 ** (-2 / 12)
    for i, (when, midi, duration, velocity) in enumerate(n for n in notes if n[1] < clicks):
        y = recorded(name, [(.02, midi + 2, duration * slow, velocity)], duration * slow + .4, seed + i)
        k = np.arange(0, len(y) - 1, slow)
        put(out, np.stack([np.interp(k, np.arange(len(y)), c) for c in y.T], 1).astype("f"), when - .02 / slow)
    return out


for name, voice in VOICES.items():
    instrument(name, voice.low, voice.high)(partial(play, name))
