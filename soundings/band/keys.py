"""Recorded pitched instruments, one call for all of them.

    from soundings.band import keys
    audio = keys.play("piano_soft", [(0.0, 60, 1.5, 0.5), (0.0, 64, 1.5, 0.4)], seconds=4)

Notes are (start s, midi pitch, duration s, velocity 0-1). Returns (n, 2) float32 at
48 kHz. `sub_synth` is the one instrument here that is not a recording.
"""

from collections import defaultdict
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np

from .bank import SR, add, db, highpass, index, loudness, lowpass, read, tail, tilt

REACH = 3  # semitones a recording may be moved
FULL = -20.0  # dB RMS of one note at velocity 1, over its first 0.4 s
RANGE = 28.0  # dB per decade of velocity: 0.5 -> -8 dB, 0.25 -> -17 dB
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

    def __hash__(self):
        return id(self)


VOICES = {
    "bass_electric": Voice("bass_electric", 26, 72, (0.25, 0.15), edges=(0.35, 0.6, 0.82), layers=(0, 1, 2, 3), tilt=10, corner=300),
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
ALIASES = {"piano": "piano_soft", "bass": "bass_electric", "upright_bass": "bass_upright", "electric_piano": "rhodes", "vibes": "vibraphone", "sub": "sub_synth"}
GUESTS = ("harmonium", "accordion", "piano_felt", "tape_flutes", "tape_strings", "harmonica", "horns", "synth")  # guests.py plays these; horns.py and harp.py the winds; synth.py the synthesiser
INSTRUMENTS = sorted(VOICES) + ["sub_synth", *GUESTS]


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


def _even(y):
    """Take out 80% of a held note's slow swells after its first second, so that
    chords stay balanced and a loop does not repeat a swell."""
    hop = int(0.05 * SR)
    p = np.array([np.mean(y[i : i + hop] ** 2) for i in range(0, len(y) - hop + 1, hop)])
    if len(p) < 40:
        return y
    k = np.hanning(23)[1:-1]
    e = 10 * np.log10(np.convolve(p, k, "same") / np.convolve(np.ones(len(p)), k, "same") + 1e-12)
    ref = np.median(e[20 : max(40, int(0.75 * len(e)))])
    t = (np.arange(len(e)) + 0.5) * 0.05
    g = np.clip(-0.8 * (e - ref), -8, 8) * np.clip((t - 0.4) / 0.8, 0, 1)
    dying = np.nonzero(e < ref - 9)[0]  # leave the recorded ending alone
    dying = dying[dying > len(e) // 2]
    if len(dying):
        g[dying[0] :] = g[dying[0] - 1]
    return y * db(np.interp(np.arange(len(y)) / SR, t, g)).astype("f")[:, None]


def _sustain(y, need):
    """Extend a held note by returning to an earlier point with a long crossfade."""
    if len(y) >= need:
        return y[:need]
    hop = int(0.1 * SR)
    m = y.mean(axis=1)
    e = np.array([np.sqrt(np.mean(m[i : i + hop] ** 2)) for i in range(0, len(m) - hop, hop)])
    body = np.median(e[10 : max(11, len(e) // 2)])
    good = np.nonzero(e > body * 0.5)[0]
    end = int(good[-1]) * hop - int(0.4 * SR)
    fade = int(0.6 * SR)
    seg = m[end - fade : end]
    best = (-9.0, 0)
    for s in range(int(1.2 * SR), max(int(1.2 * SR) + 1, end - 3 * fade), 331):
        z = m[s - fade : s] if s >= fade else None
        if z is None:
            continue
        r = float(np.dot(seg, z) / (np.linalg.norm(seg) * np.linalg.norm(z) + 1e-9))
        lv = abs(20 * np.log10((np.linalg.norm(z) + 1e-9) / (np.linalg.norm(seg) + 1e-9)))
        if r - 0.05 * lv > best[0]:
            best = (r - 0.05 * lv, s, r)
    _, start, rho = best
    t = np.linspace(0, np.pi / 2, fade, dtype="f")
    a, b = np.cos(t), np.sin(t)
    norm = 1 / np.sqrt(np.maximum(0.2, 1 + 2 * rho * a * b))
    join = (y[end - fade : end] * (a * norm)[:, None] + y[start - fade : start] * (b * norm)[:, None]).astype("f")
    loop = np.concatenate([y[start : end - fade], join])
    out = [y[: end - fade], join]
    have = end
    while have < need:
        out.append(loop)
        have += len(loop)
    return np.concatenate(out)[:need]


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


def note(name, midi, duration, velocity, turn=0):
    """(audio, seconds before the beat it should start)."""
    voice = VOICES[name]
    if not voice.low <= midi <= voice.high:
        raise ValueError(f"{name} covers midi {voice.low}-{voice.high}, not {midi}")
    f0 = 440 * 2 ** ((midi - 69) / 12)
    place = (midi - voice.low) / (voice.high - voice.low)
    fall = voice.release[0] + (voice.release[1] - voice.release[0]) * place
    damped = midi < voice.undamped
    length = duration + fall * 1.2 + 0.05 if damped else 9.0
    zone = int(np.searchsorted(voice.edges, velocity, side="right"))
    mix = [(zone, 1.0)]
    for k, edge in enumerate(voice.edges):
        if abs(velocity - edge) < BLEND:
            w = (velocity - edge + BLEND) / (2 * BLEND)
            mix = [(k, 1 - w), (k + 1, w)]
    total = None
    parts = _parts(voice, midi)
    lead = 0.0
    for part in parts:
        heard = []
        for z, w in mix:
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
        if voice.pan:
            p = voice.pan[part]
            y = y * (np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)], "f") * np.sqrt(2))
        if voice.sustain:
            y = _sustain(_even(y), int(length * SR))
        if total is None:
            total = y.copy()
        else:
            n = min(len(total), len(y))
            total = total[:n] + y[:n]
    # Room rumble and handling noise below the note.
    total = highpass(total, max(24.0, min(0.6 * f0, 180.0)))
    total = tilt(total, voice.tilt * (velocity - 0.5), max(1.5 * f0, min(voice.corner, 4 * f0)))
    if voice.top:
        total = lowpass(total, max(voice.top * (0.6 + velocity), 1.6 * f0))
    # Exact level: measured where the note speaks, not assumed.
    at = (1.0, 1.5) if voice.sustain else (lead, 0.4)
    if voice.sustain and len(total) < 2.2 * SR:
        at = (min(0.5, 0.4 * len(total) / SR), 0.5 * len(total) / SR)
    ease = -3.0 * max(0.0, (midi - 72) / 12)
    fix = loud_at(voice, velocity) + ease - loudness(total, *at)
    total *= np.float32(db(np.clip(fix, -40, 40)))
    if voice.attack:
        n = min(len(total), int(voice.attack * SR))
        total[:n] *= (np.sin(np.linspace(0, np.pi / 2, n, dtype="f")) ** 2)[:, None]
    if damped:
        off = int((lead + duration) * SR)
        if off < len(total):
            t = np.arange(len(total) - off, dtype="f") / SR
            env = db(-60 * t / fall).astype("f")
            # Dampers and stopped bows take a few ms to act: round the corner off.
            n = min(len(env), int(0.02 * SR))
            env[:n] = 1 + (env[:n] - 1) * np.sin(np.linspace(0, np.pi / 2, n, dtype="f")) ** 2
            total[off:] *= env[:, None]
    return tail(total, 0.03), lead


def sub(notes, seconds):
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
    return tail(out)


def play(instrument, notes, seconds, seed=0, **how):
    """(n, 2) float32 at 48 kHz. Same seed, same audio. how: what only some instruments have, bellows= pedal= patch= knob=; see guests.py and synth.py."""
    instrument = ALIASES.get(instrument, instrument)
    if instrument in GUESTS:
        from . import guests, harp, horns, synth
        own = dict(harmonica=harp, horns=horns, synth=synth).get(instrument)
        if own:
            return own.play(notes, seconds, seed, **how)
        return guests.play(instrument, notes, seconds, seed, **how)
    if instrument == "sub_synth":
        return sub(notes, seconds)
    if instrument not in VOICES:
        raise KeyError(f"no instrument called {instrument!r}; choose from {INSTRUMENTS}")
    rng = np.random.default_rng(seed)
    turns = defaultdict(lambda: int(rng.integers(4)))
    out = np.zeros((int(round(seconds * SR)), 2), "f")
    for when, midi, duration, velocity in sorted(notes):
        turns[midi] += 1
        y, lead = note(instrument, midi, duration, float(np.clip(velocity, 0.02, 1)), turns[midi])
        add(out, y, when - lead)
    return tail(out)
