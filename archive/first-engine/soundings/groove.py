"""An arranged rhythm section. Bass and drums follow the same score clock.

All attacks come from the prepared bank. A rhythmic cell carries the bass
attack, how long it rings and the kick accent together. Versions are selected
at phrase boundaries, and syncopation has a defined resolution in each bar.
"""

from functools import lru_cache

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

from . import ASSETS, SR
from .dsp import put, render_voice

_BANK = ASSETS / "groove"
_UPPER = butter(2, 128, btype="highpass", fs=SR, output="sos").astype("f")
_KEYS = (26, 28, 29, 31, 33, 35, 36, 38, 40, 42, 43, 45, 47)

# beat, proportion of space to next attack, accent relative to downbeat (dB)
# Bass attacks marked None are independent of the kick. The beat onsets
# keep their frame through a change of harmony, rather than following
# the duration of the individual pluck.
_FOLK = (
    ((0, 0.93, 0), (2, 0.84, -2.0)),
    ((0, 0.91, 0), (2, 0.81, -1.3), (3.5, 0.86, -4.5)),
    ((0, 0.88, 0), (1.5, 0.73, -3.1), (2.5, 0.92, -1.6)),
    ((0, 0.91, 0), (2, 0.87, -1.4), (3, 0.68, None)),
)
_POP = (
    ((0, 0.84, 0), (1.5, 0.75, -1.7), (2.75, 0.89, None)),
    ((0, 0.91, 0), (1.5, 0.86, -2), (3, 0.68, None), (3.5, 0.72, -4.4)),
    ((0, 0.78, 0), (1.5, 0.81, -1.7), (2.5, 0.84, None)),
    ((0, 0.89, 0), (1.5, 0.72, -1.9), (3, 0.7, None)),
)
_PULSE = (
    ((0, 0.97, 0), (2, 0.92, -2.8)),
    ((0, 0.92, 0), (2.5, 0.75, -2.8)),
    ((0, 0.86, 0), (1.5, 0.94, -2.1)),
)
_FOLK_PHASES = ((0, 1, 0, 3), (0, 2, 0, 1))
_POP_PHASES = ((0, 2, 0, 1), (0, 1, 0, 3))


@lru_cache(maxsize=128)
def _read(name):
    x, sr = sf.read(_BANK / (name + ".flac"), dtype="float32")
    if sr != SR:
        raise ValueError(f"Invalid sample rate on {name}")
    x.flags.writeable = False
    return x


def _cell(state, pop, phase, variation, entering):
    """Write the rhythm at the bar level. Break and end have a single release."""
    if state == "break":
        return ((0, 0.19, -1.6),)
    if state == "end":
        return ((0, 1.0, -3.4),)
    if state == "bass":
        return (
            ((0, 0.95, None),) if phase % 2 == 0 else ((0, 0.92, None), (3, 0.81, None))
        )
    if state == "pulse":
        return _PULSE[2 if pop else phase % 2]
    rhythm, variants = (_POP, _POP_PHASES) if pop else (_FOLK, _FOLK_PHASES)
    # Give the singer a clear first line before the first pickup.
    if entering:
        return rhythm[0]
    shape = variants[variation][phase]
    if state == "pocket" and phase == 1 and not pop:
        shape = 3 if variation else 0
    return rhythm[shape]


def _walk(bar, following):
    """Approach from an actual chord tone. Never assume the bass is the root."""
    target = following["root"]
    start = bar["root"]
    if start == target:
        return start
    notes = {n % 12 for n in bar["voicing"] if n >= 0}
    possible = [
        n for n in range(28, 44) if n % 12 in notes and 1 <= abs(n - target) <= 4
    ]
    if not possible:
        return start
    return min(
        possible,
        key=lambda n: 1.6 * abs(n - target) + abs(n - start) * 0.54 + 2 * (n == start),
    )


def _bass_note(note, duration, kind, has_kick, final):
    key = min(_KEYS, key=lambda k: abs(note - k))
    x = _read(f"{kind}_{key}")
    frames = round(SR * duration)
    step = 120
    t = (np.arange((frames + step - 1) // step + 1) * step) / SR
    # Duck only the attack occupying the same air as the first kick cycle.
    # The natural two-finger articulation and ringing string carry the rest.
    hollow = kind in ("round", "soft")
    dip = (0.38 if hollow else 0.26) if has_kick else 0.0
    gain = 1 - dip * np.exp(-((t / 0.049) ** 2))
    if hollow:
        gain *= 1 + 0.46 * np.clip((t - 0.035) / 0.18, 0, 1)
    release = min(1.1 if final else 0.102, duration * (0.45 if final else 0.34))
    gain *= np.sin(np.clip((duration - t) / release, 0, 1) * np.pi / 2) ** 2
    rates = np.full_like(gain, 2 ** ((note - key) / 12))
    main = render_voice(x, np.column_stack((rates, gain)), step, frames)
    if hollow and duration > 0.22:
        # A little of the real fingered string carries the pitch on a phone.
        # High-pass it so its fundamental cannot phase against the hollowbody.
        upper = render_voice(
            _read(f"pluck_{key}"), np.column_stack((rates, gain)), step, frames
        )
        main += 0.335 * sosfilt(_UPPER, upper)
    return main


def _stop(sample, when, guard):
    """Use a short release if a held mic tail could leak into a rest."""
    if guard is None or when + len(sample) / SR <= guard:
        return sample
    n = max(0, round(guard * SR) - round(when * SR))
    x = sample[:n].copy()
    tail = min(n, round(0.094 * SR))
    if tail:
        a = np.linspace(1.0, 0.0, tail, dtype="f")
        x[-tail:] *= a.reshape((-1,) + (1,) * (x.ndim - 1))
    return x


def _kit(drums, at, start, j, state, pop, gain, entering, last, guard):
    """One close kit, played back with the microphone balances printed in."""
    big = state == "lift"
    phase = j % 4

    def hit(name, q, v, move, pan=0.0):
        when = max(at(start), at(start + q) + 0.001 * move)
        x = _stop(_read(name), when, guard)
        put(drums, x, when, gain + v, pan)

    if big and entering:
        hit("brass1", 0, -3.4 if pop else -2.1, -3, -0.32)
    if state == "pulse":
        if phase % 2:
            hit("click2", 3, -12.2, 11, 0.16)
        return
    for k, q in enumerate((1, 3)):
        rr = (j * 2 + k) % 3 + 1
        off = (11, 16, 13, 10)[(phase * 2 + k) % 4] * (0.63 if pop else 1.0)
        strength = (-1.33, -0.42, -0.87, -0.25)[(2 * phase + k) % 4]
        if pop and not big:
            hit(f"mute{rr}", q, strength + 1.25, off, 0.03)
            hit(f"click{rr}", q, strength - 2.97, off + 7.5, -0.13)
        else:
            body = (
                "full" + str((2 * j + k + j // 2) % 4 + 1)
                if big
                else "tight" + str((j + k) % 2 + 1)
            )
            hit(body, q, strength, off, 0.045)
            hit(f"rim{rr}", q, strength - (8.3 if big else 10.7), off + 6, -0.11)
        if big and k and phase in (0, 2):
            hit(f"tamb{rr}", q, -5.45, off - 2, 0.44)
    # A continuous hand motion broken intentionally where a fill or breath falls.
    for k in range(8):
        q = k * 0.5
        if (k == 0 and big and entering) or (k == 7 and last):
            continue
        if not big and k % 2 == 0 and (pop or k == 0):
            continue
        if pop:
            name = ("up" if k % 2 else "down") + str((j + k // 2) % 3 + 1)
            hit(
                name,
                q,
                (-7.35 if k % 2 else -10.1) - (2.94 if not big else 0),
                (-17, -9, -13, -12)[k % 4],
                -0.28,
            )
        else:
            level = (0.0, -3.4, -2.0, -4.5, 0.53, -3.7, -1.56, -4.19)[k]
            number = (j + k // 2) % 3 + (4 if big and k % 2 == 0 else 1)
            hit(
                f"hat{number}",
                q,
                level - (0.86 if big else 1.86),
                (1, 9, 0, 7)[k % 4],
                -0.26,
            )
    if last and big:
        hit("ghost2", 2.5, -9, 11, 0.08)
        hit("tom2", 3.5, -6.8, 0, 0.24)
    elif last:
        hit("drum1", 3.5, -7.6, 0, 0.19)
    elif phase == 3 and big:
        hit("air2", 3.5, -5.75, 2, -0.29)
    elif phase == 1:
        hit("ghost1", 2.75 if pop else 1.75, -12.63, 8, 0.04)


def render(song, at, frames):
    """Return 48 kHz stereo float32 stems. `at` maps absolute beats to seconds."""
    bass = np.zeros((frames, 2), dtype=np.float32)
    drums = np.zeros_like(bass)
    bars = song["bars"]
    pop = song.get("feel") == "pop"
    seed = int(song.get("seed", 0))
    phase = 0
    for i, bar in enumerate(bars):
        state = bar["groove"]
        if state == "none":
            continue
        previous = bars[i - 1] if i else None
        nxt = bars[i + 1] if i + 1 < len(bars) else None
        entering = not previous or previous["groove"] != state
        if entering or previous["section"] != bar["section"]:
            phase = 0
        lead_out = nxt and nxt["groove"] != state
        j = phase + (seed % 3) * 4
        variation = (seed + phase // 4) % 2
        q0 = i * 4
        active = state in ("pocket", "lift", "pulse")
        final = state == "end"
        lift = state == "lift"
        energy = bar["energy"]
        style_gain = {
            "none": 0,
            "bass": -2.1,
            "pulse": -1.72,
            "pocket": -0.7,
            "lift": 0.6,
            "break": -0.38,
            "end": -1.6,
        }[state]
        level = (energy - 0.65) * 5.5 + style_gain
        pattern = _cell(state, pop, phase % 4, variation, entering)
        guard = None
        # A crash tail can span more than one bar at the upper tempo limit.
        for ahead in range(1, min(4, len(bars) - i)):
            if bars[i + ahead]["groove"] in ("none", "bass", "break", "end"):
                guard = at(q0 + 4 * ahead)
                break
        if active:
            _kit(drums, at, q0, j, state, pop, level, entering, lead_out, guard)
        for index, (q, ring, accent) in enumerate(pattern):
            next_q = pattern[index + 1][0] if index + 1 < len(pattern) else 4.0
            length = (at(q0 + next_q) - at(q0 + q)) * ring
            voice = (j * 2 + index) % 3
            time = at(q0 + q)
            if accent is not None:
                soft = state in ("end", "pulse")
                sample = ("pop" if pop else "felt") + str(
                    4 + voice % 2 if soft else 1 + voice
                )
                kick_db = level + accent + (-3.19 if state == "pulse" else 0.57)
                kick_at = time if not q else time - 0.002
                put(drums, _stop(_read(sample), kick_at, guard), kick_at, kick_db)
            pitch = bar["root"]
            pickup = q >= 2.75 and nxt and nxt["groove"] not in ("none", "break")
            if pickup:
                pitch = _walk(bar, nxt)
            # Hand-damped notes have their own sampled attack and release. Leave long
            # notes to the fingered instrument even in pop where the short bass dies.
            if length < 0.356 and not pop:
                timbre = "damp"
            elif pop and not final and state != "bass":
                timbre = "soft" if index and voice != 1 else "round"
            else:
                timbre = (
                    "dig"
                    if (lift and voice != 2) or (energy > 0.53 and not index and j % 2)
                    else "pluck"
                )
            y = _bass_note(pitch, length, timbre, accent is not None, final)
            vol = level + (0 if not index else -1.8 if q <= 2 else -3.18)
            vol += 1.5 if timbre in ("round", "soft") else 0
            vol -= max(0, (pitch - 38) * 0.18)
            when = time + (0.002 if pop else 0.005)
            if final and nxt:
                y = _stop(y, when, at(q0 + 4))
            put(bass, y, when, vol)
        phase += 1
    return {"bass": bass, "drums": drums}
