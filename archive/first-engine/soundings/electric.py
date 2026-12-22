"""A muted neck-pickup-like voice from clean electric multisamples."""

from functools import lru_cache
import json
import numpy as np
import pedalboard as pb
import soundfile as sf
import soxr
from . import ASSETS, SR
from .dsp import render_voice, put, trim, band, db, strongest

FOLDER = ASSETS / "electric"
TUNE = json.loads((FOLDER / "tuning.json").read_text())


@lru_cache(maxsize=22)
def _read(key):
    x, r = sf.read(FOLDER / (key + ".flac"), dtype="float32")
    if r != SR:
        raise ValueError("Electric bank must be 48 kHz")
    return x


def _cab(x):
    # Soft asymmetric drive feeding a dark off-axis loudspeaker and a floor return.
    v = soxr.resample(band(x, 92, 6800), SR, SR * 2)
    v = (np.tanh(v * 2.93 + 0.065) - np.tanh(np.float32(0.065))) / 2.48
    z = band(soxr.resample(v, SR * 2, SR)[: len(x)], 92, 4970, 3)
    board = pb.Pedalboard(
        [
            pb.PeakFilter(cutoff_frequency_hz=256, gain_db=2.6, q=1.3),
            pb.PeakFilter(cutoff_frequency_hz=1010, gain_db=-3.7, q=0.97),
            pb.PeakFilter(cutoff_frequency_hz=1745, gain_db=-1.45, q=1.5),
            pb.HighShelfFilter(cutoff_frequency_hz=2100, gain_db=-1.53),
            pb.Compressor(threshold_db=-19.4, ratio=2.56, attack_ms=20, release_ms=128),
        ]
    )
    z = board(np.ascontiguousarray(z.T), SR).T.copy()
    out = z.copy()
    put(out, z, 0.0029, -18.3, -0.5)
    put(out, z, 0.0045, -20.4, 0.57)
    return out


def render(song, at, frames):
    y = np.zeros((frames, 2), "f")
    ns = song["melody"]
    rng = np.random.default_rng(song["seed"] + 2201)
    for i, n in enumerate(ns):
        p = n["pitch"]
        q = n["beat"]
        v = n["velocity"]
        prev = ns[i - 1] if i else None
        nxt = ns[i + 1] if i + 1 < len(ns) else None
        gap = at(q) - at(prev["beat"] + prev["length"]) if prev else 1.0
        smooth = n["touch"] in ("slide", "slur") and gap < 0.18
        t0 = at(q) + (0.013 if not smooth else 0.002) + rng.uniform(-0.003, 0.003)
        duration = at(q + n["length"]) - at(q)
        tail = (
            0.55
            if not nxt
            else np.clip(at(nxt["beat"]) - t0 - duration + 0.056, 0.074, 0.26)
        )
        k = max(48, min(78, round(p / 3) * 3))
        key = f"{k}_{i % 2 + 1}"
        raw = _read(key)
        total = min(4.09, duration + tail)
        count = round(SR * total)
        step = 80
        t = np.arange((count + step - 1) // step + 1) * step / SR
        rate = p - k - TUNE[key] / 100
        r = rate + 0.04 * np.exp(-t / 0.061)
        if smooth:
            x = np.minimum(t / (0.115 if n["touch"] == "slide" else 0.033), 1)
            r += np.clip(prev["pitch"] - p, -4, 4) * (1 - x * x * (3 - 2 * x))
        # Rest the left hand on the note before expressive motion starts.
        if n["touch"] == "trail" and duration > 0.5:
            r += (
                0.075
                * np.sin(2 * np.pi * 4.32 * t + 1.4)
                * np.clip((t - 0.28) / 0.37, 0, 1)
            )
        gain = np.interp(
            t, [0, 0.033, 0.15, 0.42, 0.87, 2.4], [0.49, 0.71, 0.98, 1.16, 1.34, 1.53]
        )
        if n["touch"] == "soft":
            gain *= 0.86
        onset = 2437 if smooth else 0
        waveform = render_voice(
            raw, np.stack([np.exp2(r / 12), gain], axis=1), step, count, onset
        )
        # Two nearby positions sense opposing halves of a higher vibration mode.
        # Feed a broad pickup aperture into the amp, with a brighter pick transient.
        spread = round(SR / (440 * 2 ** ((p - 69) / 12)) / 4.85)
        body = waveform.copy()
        body[spread:] += waveform[:-spread] * 0.81
        body[spread * 2 :] += waveform[: -spread * 2] * 0.59
        wave = trim(body, 0.018 if smooth else 0.0011, min(total * 0.55, tail))
        phase = np.arange(len(wave)) / SR
        initial = np.exp(-phase / 0.046)
        wave = (wave * (1.0 + 0.54 * initial) + waveform * 0.43 * initial).astype("f")
        # Retain just a little short upper-mid string noise on a picked attack.
        wave += 0.16 * band(waveform, 2100, 6650) * initial

        wave *= db(-17.4 + 13.25 * (v - 0.72)) / max(0.001, strongest(wave, 0.136))
        put(y, wave, t0)
    return _cab(y)
