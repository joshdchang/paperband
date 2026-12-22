"""An accent-led rhythm section. Host clock is in quarter notes, bar cuts are local.

The bass player, kick and low toms read the same conductor accents. The two
hands answer the foot. Phrases determine movement, articulation and intensity,
and the room mic opens at the climax. There is no independent timing jitter.
"""

from functools import lru_cache
from dataclasses import dataclass

import numpy as np
from scipy import signal
import soundfile as sf

from . import ASSETS, SR
from .dsp import db, put, band, trim, render_voice, strongest

_REGISTER = (26, 28, 29, 31, 33, 35, 36, 38, 40, 42, 43, 45, 47)
_RR = (0, 2, 1, 2, 0, 1, 2, 1)
_PRESS = (0.0, -0.56, -0.21, -0.64)
_BACKBEAT = (0.012, 0.016, 0.014, 0.011)
_SILENT = {"shore", "ebb", "rest"}
_FINGER_DELAY = 0.004
# Match the polarity detector to the region shared by kick and bass.
_CROSSOVER = signal.butter(2, [33, 113], fs=SR, btype="bandpass", output="sos").astype(
    "f"
)


@lru_cache(maxsize=96)
def _sample(name, bank="rhythm"):
    x, sr = sf.read(ASSETS / bank / (name + ".flac"), dtype="float32")
    if sr != SR:
        raise ValueError("The percussion and bass banks require 48 kHz takes")
    x.setflags(write=False)
    return x


@lru_cache(maxsize=48)
def _bass_tone(p, hand, power):
    """Keep the natural harmonics under drive. The dry low path holds pitch."""
    x = _sample(f"{hand}_{p}", "groove")
    # Sustain the low component even for open strings with a prominent octave.
    freq = 440 * 2 ** ((p - 69) / 12.0)
    lo = signal.sosfiltfilt(
        signal.butter(2, freq * 1.41, fs=SR, btype="lowpass", output="sos"), x
    ).astype("f")
    subgain = min(1.84, strongest(x, 0.265) / max(0.0001, strongest(lo, 0.265)))
    foundation = (0.66 * x + 0.48 * subgain * lo).astype("f")
    # The distorted return is high-passed to avoid a second low-frequency attack.
    # It follows the actual finger pressure, including the passing fret buzz.
    grit = band(np.tanh(14 * x + 0.093) - np.tanh(0.093), 169, 1810, 2)
    stem = foundation + (0.0, 0.052, 0.082, 0.135)[power] * grit
    if power < 2:
        stem = band(stem, 24.0, (710, 1070)[power], 2)
    stem = trim(stem, 0.001, 0.119)
    stem = stem * (db(-16.68) / max(strongest(stem, 0.269), 0.01))
    stem = np.tanh(stem * 2.61) / 2.61
    return stem.astype("f")


def _pluck(p, duration, hand, power, short):
    recorded = min(_REGISTER, key=lambda k: abs(k - p))
    x = _bass_tone(recorded, hand, power)
    frames = round(SR * duration)
    if frames < 2:
        return np.zeros(0, "f")
    step = 120
    t = np.arange((frames + step - 1) // step + 1) * step / SR
    # The kick takes the first cycles of bass. Its release uncovers the string.
    gain = 1.0 - (0.52 if power else 0.39) * np.exp(-((t / 0.072) ** 2))
    gain *= 1.0 + (0.115 if power else 0.196) * np.clip((t - 0.071) / 0.32, 0, 1)
    tail = min(0.078 if short else 0.119, duration * 0.38)
    gain *= np.sin(np.clip((duration - t) / tail, 0.0, 1.0) * np.pi / 2) ** 2
    rates = np.full_like(t, 2 ** ((p - recorded) / 12.0))
    return render_voice(x, np.stack([rates, gain], axis=1), step, frames)


@dataclass(frozen=True)
class _Bar:
    section: str
    phase: int
    span: int
    energy: float
    beats: tuple[float, ...]
    cut: float
    index: int
    root: int
    kit: dict | None = None

    @property
    def silent(self):
        return self.section in _SILENT or self.energy <= 0 or self.cut <= 0

    @property
    def first(self):
        return self.phase == 0

    @property
    def last(self):
        return self.phase == self.span - 1

    @property
    def start(self):
        return self.index * 4

    @property
    def loudness(self):
        return (self.energy - 0.86) * 7.0 + _PRESS[self.phase % 4] * 0.46


def _bars(score):
    """Find each phrase boundary once. A cut is a hard limit on the entire kit."""
    i = 0
    while i < len(score):
        section = score[i]["section"]
        j = i + 1
        while j < len(score) and score[j]["section"] == section:
            j += 1
        for k in range(i, j):
            b = score[k]
            cut = float(b.get("cut", 4.0))
            beats = tuple(float(v) for v in b.get("accents", (0, 1.5, 3)))
            if not 0.0 <= cut <= 4.0 or any(not 0.0 <= v < 4.0 for v in beats):
                raise ValueError("Accents and cuts must fall inside one 4/4 bar")
            if any(z - a < 0.16 for a, z in zip(beats, beats[1:])):
                raise ValueError(
                    "Bass and kick accents must be in ascending order and separated"
                )
            yield _Bar(
                section,
                k - i,
                j - i,
                b["energy"],
                tuple(q for q in beats if q < cut),
                cut,
                k,
                b["root"],
                b.get("kit"),
            )
        i = j


def _lock(kick, bass):
    """Avoid low-frequency cancellation without delaying an attack.

    Each note is a new isolated take. Choose its polarity before mixing,
    reading the first 120 ms as they will coincide after the finger delay.
    The threshold ignores small changes around the zero crossing.
    """
    offset = round(SR * _FINGER_DELAY)
    n = min(len(kick) - offset, len(bass), round(SR * 0.12))
    if n < 96:
        return bass
    k = kick[offset : offset + n].mean(1)
    x = signal.sosfilt(_CROSSOVER, k)
    y = signal.sosfilt(_CROSSOVER, bass[:n])
    if np.dot(x, y) < -0.17 * np.sqrt(np.dot(x, x) * np.dot(y, y)):
        return -bass
    return bass


def accents(bar):
    """Expose the actual paired bass and kick onsets to the score exporter."""
    if bar.silent:
        return ()
    sparse = bar.section == "breath" or (bar.section == "verse" and bar.phase < 2)
    return bar.beats[:1] if sparse else bar.beats


def _feet(bar, drums, bass, at):
    stage = bar.section
    early = stage == "verse"
    rise = stage == "rise"
    held = stage == "breath"
    big = stage == "crest"
    energy = bar.loudness
    power = 0 if early else 1 if rise or held else 3 if big else 2
    soft = early or (rise and bar.phase < 2)
    # Leave space below the initial acoustic pattern, then let the bass learn
    # the full accent figure across the verse.
    strokes = accents(bar)
    for pos, q in enumerate(strokes):
        full = not pos
        step = _RR[(bar.index * 3 + pos) % 8]
        gain = 0 if full else (-1.67 if pos == 1 else -2.9)
        if not full and q >= 3.43:
            gain -= 1.45
        stroke = at(bar.start + q)
        body = energy + gain
        foot = ("step" if soft else "kick") + str(step)
        level = -3.3 if soft else -1.35 if rise else -0.8 if held else 0.0
        kick = _sample(foot)
        put(drums, kick, stroke, body + level)
        stop = strokes[pos + 1] if pos + 1 < len(strokes) else bar.cut
        d = at(bar.start + stop) - stroke
        # Paired release before the next attack. Dampen short notes so the
        # next kick remains articulate.
        short = d < 0.42
        hand = "pluck" if soft or held or not full and pos % 2 else "dig"
        if short:
            hand = "damp"
        if held:
            d = min(d, 0.61)
        elif early and (bar.phase < 2 or full):
            d *= 0.91
        else:
            d *= 0.89 if short else 0.984
        note = _pluck(bar.root, max(0.0, d - 0.009), hand, power, short)
        strength = energy + 0.57 * gain
        strength += -2.85 if early else -1.1 if rise else -1.7 if held else 0.0
        if bar.root > 37:
            strength -= 0.35 * (bar.root - 37)
        put(bass, _lock(kick, note), stroke + _FINGER_DELAY, strength)


def _hands(bar, drums, at):
    q0 = bar.start
    big = bar.section == "crest"
    energy = bar.loudness
    phase = bar.phase

    def strike(name, q, gain, offset=0.0, pan=0.0, bank="rhythm"):
        if q >= bar.cut:
            return
        onset = at(q0 + q) + offset
        if onset >= at(q0 + bar.cut):
            return
        put(drums, _sample(name, bank), onset, energy + gain, pan)

    if bar.section == "verse":
        if phase >= 2:
            strike(
                "wood" + str((phase - 2) % 3),
                2,
                -8.2 + min(phase - 2, 3) * 0.92,
                0.012,
                0.13,
            )
        return
    if bar.section == "breath":
        strike("tide2", 0, -3.87, 0.004)
        return
    if bar.section == "rise":
        # Let the room reach across the last two bars. A closed stick and
        # muted tom trace the accent already stated by the acoustic player.
        strike("wood" + str(phase % 3), 2, -5.51, 0.014, 0.07)
        for k, q in enumerate(bar.beats):
            if phase == 0 and k == 1:
                continue
            strike(
                "tide" + str((phase + k) % 3),
                q,
                -6.3 + min(phase, 3) * 1.49 - k * 0.92,
                0.005 + 0.003 * (k % 2),
                0.105 if k % 2 else -0.11,
            )
        return

    if bar.first:
        strike("spray", 0, 0.24 if big else -2.6, 0.002)
        strike("tide1", 0, -4.75, 0.008, -0.05)
    impact = _BACKBEAT[phase % 4]
    take = (0, 3, 1, 2, 3, 0, 2, 1)[phase % 8]
    strike(("crack" if big else "snare") + str(take), 2, 0.48 if big else -0.1, impact)
    if big:
        # Extra lift comes from the duration of the right hand, not extra
        # syncopations. The half-time pulse remains unbroken.
        for j in (0, 1, 2, 3):
            if bar.first and j == 0:
                continue
            if bar.cut < 4 and j > 1:
                continue
            if j % 2:
                strike(
                    "air" + str(1 + (j // 2 + phase) % 2),
                    j,
                    -5.11 if j == 1 else -6.08,
                    -0.004,
                    -0.37,
                    "groove",
                )
            else:
                strike(
                    "hat" + str(4 + (j + phase) % 3), j, -2.34, 0.004, -0.29, "groove"
                )
        strike("tamb" + str(1 + phase % 3), 2, -4.3, impact + 0.012, 0.36, "groove")
        if not bar.last:
            for k, q in enumerate(bar.beats):
                if k == 0 or q == 2:
                    continue
                strike(
                    "tide" + str((phase + k) % 3),
                    q,
                    -8.49,
                    0.008,
                    0.14 if k % 2 else -0.18,
                )
    else:
        for j in (1, 3):
            strike(
                "hat" + str(4 + (j + phase) % 3),
                j,
                -2.2 if j == 1 else -3.31,
                -0.002,
                -0.32,
                "groove",
            )
        if phase >= 4:
            strike(
                "tamb" + str(1 + phase % 3), 2, -6.44, impact + 0.016, 0.34, "groove"
            )
            if not bar.last:
                strike("air" + str(1 + phase % 2), 3.5, -6.4, -0.006, -0.26, "groove")


def render(song, at, frames):
    """Render bass and drums in 48 kHz stereo float buffers.

    `at` maps quarter notes to seconds. Score bars supply section, root,
    energy, local accents, and optional local cut. The default groove is
    the half-time flood. Shore, ebb and rest are silent.
    """
    drums = np.zeros((frames, 2), "f")
    bass = np.zeros_like(drums)
    bars = list(_bars(song["bars"]))
    for i, bar in enumerate(bars):
        if bar.silent:
            continue
        _feet(bar, drums, bass, at)
        _hands(bar, drums, at)
        if bar.cut < 4 or (i + 1 < len(bars) and bars[i + 1].silent):
            # Keep the natural end of the room until the written release.
            end = min(frames, max(0, round(at(bar.start + bar.cut) * SR)))
            for stem, d in ((drums, 0.094), (bass, 0.042)):
                n = min(end, round(SR * d))
                if n:
                    stem[end - n : end] *= (
                        np.cos(np.linspace(0, np.pi * 0.5, n, dtype="f"))[:, None] ** 2
                    )
                stem[end : min(frames, end + 4 * SR)] = 0.0
    return {"bass": bass, "drums": drums}
