"""A mono lead played on a multi-sampled nylon-string guitar.

The left hand is planned across each line before any notes are sounded. The
selected string determines the original recording, whether two notes can ring
together and how to join them. No synthetic oscillator or doubled pluck.
"""

from __future__ import annotations

from functools import lru_cache
import json

import numpy as np
from scipy import signal
from scipy.ndimage import uniform_filter1d
import soundfile as sf
import soxr

from . import ASSETS, SR
from .dsp import render_voice, db as _db, put

BANK = ASSETS / "front"
TUNING = (40, 45, 50, 55, 59, 64)
MODES = ("natural", "wood", "finger", "pick", "plain")


@lru_cache(maxsize=1)
def _bank():
    return {
        tuple(map(int, k.split("_"))): v
        for k, v in json.loads((BANK / "bank.json").read_text()).items()
    }


@lru_cache(maxsize=96)
def _read(name):
    with sf.SoundFile(BANK / name) as f:
        x = f.read(frames=5 * f.samplerate, dtype="float32")
        if f.samplerate != SR:
            x = soxr.resample(x, f.samplerate, SR)
    return x


def _path(notes, at, ring=False):
    """Minimise fret travel and string crossings over the line.

    A transition can use the same string, skip to an adjacent one, or take
    advantage of the hand being free during a breath. Sustained notes favour
    positions with a long decay. Open strings do not force a position change.
    """
    bank = _bank()
    path = {}
    backtrack = []
    for i, note in enumerate(notes):
        p = int(note["pitch"])
        gap = (
            at(note["beat"]) - at(notes[i - 1]["beat"] + notes[i - 1]["length"])
            if i
            else 0
        )
        linked = note.get("touch") in ("slur", "slide") and gap < 0.145
        new = {}
        for s in range(1, 6):
            if (s, p, 1) not in bank:
                continue
            f = p - TUNING[s]
            cost = 0.058 * abs(f - 5) + 0.11 * max(f - 10, 0)
            decay = bank[s, p, 1]["decay_db"]
            cost += max(-decay - 10, 0) * min(0.12, 0.09 * note["length"])
            if ring:
                # Prefer lower hand positions, letting the open strings carry over.
                cost = cost + 0.027 * abs(f - 3) - (0.57 if f == 0 else 0.0)
                if s == 5 and p == 71:
                    cost += 1.15
            if not path:
                new[s] = (cost, None)
                continue
            options = []
            for prev, (value, _) in path.items():
                last = notes[i - 1]["pitch"]
                old = last - TUNING[prev]
                travel = abs(f - old) if old and f else 0
                if linked:
                    move = 2.7 * (prev != s) + 0.072 * travel
                else:
                    move = 0.17 * abs(prev - s) + 0.31 * max(travel - 3, 0)
                    if last == p and prev == s:
                        move += 0.69 if ring else 0.26
                    if abs(p - last) >= 3 and s == prev and gap < 0.04:
                        move += 0.48
                    if ring and prev == s and abs(p - last) >= 2 and gap < 0.19:
                        move += 0.75
                options.append(
                    (value + cost + move * (0.23 if gap > 0.24 else 1.0), prev)
                )
            new[s] = min(options)
        if not new:
            raise ValueError(f"No nylon guitar recording for MIDI {p}. Use 49 to 80.")
        backtrack.append(new)
        path = new
    if not path:
        return ()
    s = min(path, key=path.get)
    result = []
    for layer in reversed(backtrack):
        result.append(s)
        _, s = layer[s]
    return tuple(reversed(result))


def _layer(note, string, previous, energy, mode):
    p = int(note["pitch"])
    if mode == "plain":
        return 2
    if mode == "wood" and _bank()[string, p, 1]["decay_db"] < -12.0:
        return 2
    if mode in ("finger", "wood"):
        return 1
    stress = note["velocity"] + 0.17 * (energy - 0.65)
    touch = note.get("touch", "pick")
    if mode == "pick":
        return 3 if touch == "accent" and stress > 0.89 else 2
    if touch in ("slur", "trail", "soft", "slide"):
        return 1
    if previous == (string, p, 1) or _bank()[string, p, 1]["decay_db"] < -14:
        return 2
    return 2 if stress > 0.88 or (touch == "accent" and stress > 0.83) else 1


def _note(key, n, cents, slide, slur, plain):
    """Preserve the recorded attack and steady state, correct tuning once."""
    # F#3 decays rapidly in both positions. For a sustained note, use the
    # recording one fret below it on the same string.
    if key[1] == 54 and n > 0.27 * SR and not plain:
        key = (key[0], 53, key[2])
        cents += 100.0
    info = _bank()[key]
    x = _read(info["file"])
    onset = info["attack_sample"]
    start = max(0, onset - 540)
    offset = onset - start
    if slur:
        # A hammer or pull uses the still-moving string, bypassing the plectrum.
        start = onset + 1720
        offset = 0
    needed = n + offset
    # Control-rate gestures, then a single cubic sample read for each output frame.
    step = 64
    t = np.arange(1 + (needed + step - 1) // step) * (step / SR)
    controls = np.ones((len(t), 2), "f")
    pitch = cents - info["offset_cents"]
    if slide:
        # Briefly hold the old pitch, then land on the new fret.
        unit = np.minimum(1.0, t / (0.057 + 0.011 * abs(slide)))
        curve = unit**2 * (3.0 - 2.0 * unit)
        pitch += slide * 100.0 * (1.0 - curve)
    controls[:, 0] = 2.0 ** (pitch / 1200.0)
    gain = -17.2 - info["onset_rms_db"]
    if not plain:
        # Let the instrument stay alive after the transient. Notes on fast-decaying
        # positions receive a little extra sustain towards the end of the gesture.
        loss = min(6.25, max(0.0, -info["decay_db"] - 4.0) * 0.48)
        gain += np.interp(
            t,
            [0.0, 0.051, 0.224, 0.42, 1.04],
            [-1.45, -0.37, 1.67 + loss * 0.54, 2.41 + loss, 2.91 + loss],
        )
    controls[:, 1] = _db(gain)
    y = render_voice(x, controls, step, needed, start=start)
    if not plain:
        # Use the measured attack-to-body spectral balance to tame hard edges.
        if info["brightness_db"] > -22:
            amount = np.clip((info["brightness_db"] + 22.0) * 0.054, 0, 0.72)
            bright = signal.sosfilt(
                signal.butter(2, 3400, fs=SR, output="sos").astype("f"), y
            )
            y += (bright - y) * amount
    return y, offset


def _ramp(y, attack, release):
    a, r = min(len(y), attack), min(len(y), release)
    y[:a] *= np.sin(np.linspace(0.0, np.pi * 0.5, a)) ** 2
    y[-r:] *= np.cos(np.linspace(0.0, np.pi * 0.5, r)) ** 2


@lru_cache(maxsize=15)
def _finger_noise(string, take):
    # Isolate a few tens of milliseconds of nail and string scrape.
    raw = _read(f"mute_string{6 - string}_rr{take}_1.wav")[:4100]
    y = signal.sosfilt(
        signal.butter(3, [2650, 12000], btype="bandpass", fs=SR, output="sos").astype(
            "f"
        ),
        raw,
    )
    _ramp(y, 40, 2340)
    return y / (0.000001 + np.std(y[:2000]))


def _release(out, key, pos, v, index, shift):
    s, p, _ = key
    pitch, name = min(
        [(54, "gb3"), (57, "a3"), (60, "c4"), (66, "gb4"), (69, "a4"), (72, "c5")],
        key=lambda pair: abs(pair[0] - p),
    )
    if shift >= 5:
        file = f"mute_string{6 - s}_rr{index % 3 + 1}_1.wav"
        rate = 1
    else:
        file = f"{name}_release_rr{index % 3 + 1}_1.wav"
        rate = 2.0 ** ((p - pitch) / 12.0)
    x = _read(file)
    y = soxr.resample(x, SR * rate, SR) if rate != 1 else x.copy()
    y *= _db(-43.1 + 5.0 * v) / max(0.001, np.max(np.abs(y)))
    _ramp(y, 96, 740)
    put(out, y, pos / SR, pan=0.11)


@lru_cache(maxsize=1)
def _room():
    """A soft wood reflection and two walls followed by a short diffuse tail."""
    r = np.random.default_rng(110)
    t = np.arange(int(SR * 0.72)) / SR
    ir = np.zeros((len(t), 2), dtype="f")
    for i, offsets in enumerate(
        ((0.0055, 0.013, 0.0184, 0.031), (0.0073, 0.0109, 0.0192, 0.0339))
    ):
        for time, gain in zip(offsets, (0.06, -0.091, 0.052, 0.048)):
            ir[int(SR * time), i] = gain
        late = r.normal(size=len(t)) * np.exp(-t * 7.65) * (1.0 - np.exp(-t * 66))
        late = signal.sosfilt(
            signal.butter(2, [168, 5120], fs=SR, btype="bandpass", output="sos"), late
        )
        ir[:, i] += 0.244 * late / np.linalg.norm(late)
    return ir


@lru_cache(maxsize=1)
def _coupled():
    """Body modes and open strings driven by the *recorded* performance.

    Normalize the transfer, rather than each tail. A near-unison should excite the
    body more strongly than a neighbouring pitch. Each string includes winding
    stiffness, and a small loss that increases with partial number.
    """
    t = np.arange(round(SR * 1.08)) / SR
    string_response = np.zeros_like(t)
    for j, p in enumerate(TUNING):
        f0 = 440.0 * 2.0 ** ((p - 69) / 12.0)
        for k in range(1, 9):
            f = f0 * k * (1 + 0.00009 * (1 + 0.12 * j) * k * k) ** 0.5
            decay = 0.224 / (1 + 0.082 * k)
            string_response += (
                np.exp(-t / decay) * np.cos(2 * np.pi * t * f) / (k**0.45)
            )
    string_response *= 1.0 - np.exp(-t / 0.009)
    # Limit a near-unison to one third of the direct level.
    string_response *= 0.34 / np.max(np.abs(np.fft.rfft(string_response, 2**17)))
    response = np.column_stack([string_response] * 2)
    for ch in range(2):
        for f, lifetime, amt in [
            (104, 0.054, 0.41),
            (198, 0.043, 0.36),
            (285, 0.052, 0.29),
            (385, 0.038, 0.19),
            (531, 0.028, 0.13),
            (805, 0.022, 0.125),
        ]:
            f = f * (1.0 + (ch - 0.5) * 0.016)
            response[:, ch] += (
                amt
                * np.exp(-t / lifetime)
                * np.cos(2 * np.pi * t * f)
                / (lifetime * SR)
            )
    room = _room()
    response[: len(room)] += room * 1.3
    # A second microphone hears the bridge ahead of the neck. Preserve the
    # direct signal in mono while broadening the early wood reflection.
    for i, d, g in (
        (0, 0.0028, 0.145),
        (1, 0.0039, 0.13),
        (0, 0.0147, -0.095),
        (1, 0.0161, -0.064),
    ):
        response[int(SR * d), i] += g
    return response.astype("f")


def render(song, at, frames, *, mode="natural"):
    """Return stereo 48 kHz audio. Modes choose touch and/or a dry baseline."""
    if mode not in MODES:
        raise ValueError(f"Unknown front mode {mode!r}. Choose from {MODES}.")
    out = np.zeros((frames, 2), dtype="f")
    notes = sorted(
        (n for n in song["melody"] if n["length"] > 0 and n["velocity"] > 0),
        key=lambda n: n["beat"],
    )
    if not notes or not frames:
        return out
    rng = np.random.default_rng(int(song.get("seed", 0)) + 2409)
    plain = mode == "plain"
    wood = mode == "wood"
    positions = _path(notes, at, wood)
    bars = song.get("bars") or [{}]
    starts = []
    # Group small timing deviations by breath. Never drag the clock itself.
    for i, note in enumerate(notes):
        onset = at(note["beat"])
        if i == 0 or onset - starts[i - 1] > 0.87:
            drift = rng.uniform(-0.007, 0.009)
        touch = note.get("touch", "pick")
        if not plain:
            onset += drift + rng.uniform(-0.003, 0.003)
            onset += {
                "slur": -0.006,
                "accent": 0.003,
                "trail": 0.009,
                "slide": -0.043,
            }.get(touch, 0)
        starts.append(max(starts[-1] + 0.005, onset) if starts else onset)
    # A note may span several later attacks, but never the next strike on its string.
    deadlines = [float("inf")] * len(notes)
    future = {}
    for i in range(len(notes) - 1, -1, -1):
        s = positions[i]
        if s in future:
            deadlines[i] = future[s]
        future[s] = starts[i]

    previous = None
    for i, (note, s, onset) in enumerate(zip(notes, positions, starts)):
        p, q = int(note["pitch"]), note["beat"]
        vel = min(1.0, note["velocity"])
        touch = note.get("touch", "pick")
        energy = bars[max(0, min(len(bars) - 1, int(q // 4)))].get("energy", 0.6)
        key = (s, p, _layer(note, s, previous, energy, mode))
        following = notes[i + 1] if i + 1 < len(notes) else None
        length = max(0.018, at(q + note["length"]) - at(q))
        same = following and s == positions[i + 1]
        release = 0.054 if plain else 0.173
        if following:
            wait = starts[i + 1] - onset
            if not plain and not same and abs(following["pitch"] - p) >= 3:
                release = 0.245
            if same:
                if not plain and (
                    length > 0.65 * wait or following.get("touch") in ("slur", "slide")
                ):
                    length = max(length, wait - 0.063)
                length = min(length, max(0.012, wait - 0.032))
                release = min(release, max(0.015, wait - length + 0.005))
            elif not plain:
                length = min(length + 0.06, wait + 0.084)
        elif not plain:
            release = 0.62
        if wood:
            if not following:
                release = 1.12
            elif same:
                # For a hammer, the outgoing note is displaced by the new fret.
                # Join their edges over the 10 ms of fret contact.
                if wait - length < 0.19:
                    length = max(0.01, wait - 0.023)
                    release = 0.035
            else:
                step = abs(p - following["pitch"]) % 12
                open_string = TUNING[s] == p
                # Unfretted notes and wider consonances can ring into a melody.
                friendly = step in (0, 3, 4, 5, 7, 8, 9)
                carry = (
                    0.38 if open_string and friendly else 0.19 if friendly else 0.074
                )
                if wait - length < 0.2:
                    length = wait + carry
                release = (
                    0.53 if open_string and friendly else 0.325 if friendly else 0.154
                )
        end = min(4.6, length + release, max(0.012, deadlines[i] - onset + 0.012))
        if end < length + release:
            release = min(release, max(0.024, end - length))
        if onset > frames / SR + 0.02 or onset + end < 0:
            previous = key
            continue
        damp = min(end * 0.68, release)
        linked = (
            i > 0
            and not plain
            and previous is not None
            and previous[1] != p
            and onset - at(notes[i - 1]["beat"] + notes[i - 1]["length"]) < 0.17
        )
        slur = linked and touch in ("slur", "slide")
        slide = np.clip(previous[1] - p, -4, 4) if slur and touch == "slide" else 0
        pitch_delta = 0.0 if plain else rng.uniform(-1.35, 1.45)
        y, lag = _note(key, max(17, int(SR * end)), pitch_delta, slide, slur, plain)
        _ramp(y, 680 if slur else 38, int(SR * damp))
        gain = -2.4 if plain else (vel - 0.84) * 11.1 - 1.55 + rng.uniform(-0.45, 0.45)
        if not plain:
            gain += {"slur": 0.66, "accent": 0.42, "trail": -0.91, "soft": -0.59}.get(
                touch, 0
            )
            if wood:
                gain += 0.38 if slur else -1.31
                if key[2] == 2 and not slur:
                    gain -= 1.32
            if mode == "natural" and key[2] == 2:
                gain -= 1.3
        y *= _db(gain)
        put(out, y, onset - lag / SR, pan=(s - 3) * 0.035)
        if wood and not slur:
            level = -54.2 + vel * 9.2 - (5.0 if key[2] == 2 else 0.0)
            tap = _finger_noise(s, 1 + (i + 2 * s) % 3)
            put(out, tap, onset - 0.008, level, (s - 3) * 0.17)
        if not plain and following and end > 0.11 and not slur:
            shift = abs(p - TUNING[s] - (following["pitch"] - TUNING[positions[i + 1]]))
            if shift >= 4 or starts[i + 1] - onset - length > 0.095:
                _release(
                    out, key, round(SR * (onset + end - 0.69 * damp)), vel, i, shift
                )
        previous = key
    if not plain:
        mono = out.mean(axis=1)
        ir = _room() if not wood else _coupled()
        for i in (0, 1):
            out[:, i] += signal.oaconvolve(mono, ir[:, i])[:frames]
        if wood:
            # Air of the pluck at the near mic. The high band carries almost
            # none of the body, so it can stand forward without thinning it.
            near = signal.sosfilt(
                signal.butter(2, 3840, fs=SR, btype="highpass", output="sos").astype(
                    "f"
                ),
                out,
                axis=0,
            )
            out += 0.72 * near
            side = (out[:, 0] - out[:, 1]) * 0.215
            out[:, 0] += side
            out[:, 1] -= side
        # Couple the two channels to keep loud attacks from shifting left or right.
        high = signal.sosfilt(
            signal.butter(2, 86, btype="highpass", fs=SR, output="sos").astype("f"),
            out,
            axis=0,
        )
        power = uniform_filter1d(np.mean(high**2, axis=1), int(0.074 * SR))
        env = np.maximum(1.0, power / 0.011) ** (-0.19)
        out = 0.84 * np.tanh(1.52 * high * env[:, None])
    return out.astype("f", copy=False)
