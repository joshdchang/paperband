"""Estimate five string registers from a guitar passage and infer a sixth.

Outputs only pooled decay constants, departure from harmonic tuning and relative
levels. The played chord, rhythm, waveform and phase never enter the instrument.
"""

import numpy as np
import soundfile as sf
from scipy import fft
from soundings import ROOT
from pathlib import Path

LAB = Path(__file__).parent
REGISTER = np.array([43, 48, 53, 57, 60, 64])
# The six courses include a virtual heavier wound string.
DISP = np.array([0.000109, 0.000072, 0.000041, 0.000032, 0.000024, 0.000018])


def measure():
    from tools.benchmarks.paper_band_score import FIRST, BPM, hz

    with sf.SoundFile(ROOT / "lab/bench/paper.mp3") as f:
        sr = f.samplerate
        data = f.read(int(16.45 * sr), dtype="float32")

    def inspect(a, seconds):
        width = round(sr * seconds)
        size = fft.next_fast_len(sr)
        i = round(a * sr) - width // 2
        w = np.hanning(width)
        spectrum = fft.rfft(w[:, None] * data[i : i + width], n=size, axis=0)
        return np.sqrt(np.mean(abs(spectrum) ** 2, axis=1)) * 2 / w.sum()

    strokes = [2, 6, 10, 14, 18, 26, 30]
    strikes = FIRST + np.array(strokes) * 30 / BPM
    # Compare ringing strings, after the contact and before the next upstroke.
    early = np.median([inspect(t + 0.099, 0.116) for t in strikes], axis=0)
    late = np.median([inspect(t + 0.192, 0.102) for t in strikes], axis=0)
    # When a unison belongs to more than one course, split the power between
    # them. The shortest sounding course contributes the most to the shared mode.
    m = np.arange(1, 85)
    base = hz(REGISTER[:])[:, None]
    frequencies = m * base * np.sqrt(1 + (m * m - 1) * DISP[:, None])
    energy = np.zeros_like(frequencies)
    decay = np.zeros_like(energy)
    tuning = energy.copy()
    for j, row in enumerate(frequencies):
        if j == 0:
            continue
        for k, f in enumerate(row):
            if f > 13400:
                continue
            radius = round(min(49, 8 + f * 0.006))
            i = round(f) - radius
            w = np.arange(i, i + 2 * radius + 1)
            p = w[np.argmax(early[w] * np.exp(-0.47 * ((w - f) / radius) ** 2))]
            closeness = np.exp(-0.5 * ((frequencies[1:] - p) / (radius * 0.82)) ** 2)
            weight = (np.arange(1, 6)[:, None] ** 0.72) * closeness
            share = weight[j - 1, k] / max(weight.sum(), 0.001)
            energy[j, k] = early[p] * share**0.5
            decay[j, k] = np.log(early[p] / max(late[p], 1e-6)) / 0.093
            tuning[j, k] = 1200 * np.log2(p / f)
    energy[0] = energy[1]
    decay[0] = decay[1]
    tuning[0] = tuning[1]
    levels = 20 * np.log10(np.maximum(1e-8, energy))
    # Suppress rare outliers from chance beating and intervening string attacks.
    electrical = 1.57 + frequencies * 0.00063
    decay = np.clip(0.55 * electrical + 0.45 * np.clip(decay, 0, 13), 1.3, 15.0)
    LAB.mkdir(parents=True, exist_ok=True)
    np.savez(
        LAB / "maple.npz",
        level=np.round(levels * 4).astype("i2"),
        decay=np.round(20 * decay).astype("i2"),
        tuning=np.rint(tuning).astype("i2"),
    )
    print(np.round(levels[:, :10]).astype(int))
    print(np.round(decay[:, :10], 1))


if __name__ == "__main__":
    measure()
