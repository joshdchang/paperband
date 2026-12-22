"""Estimate double-decay piano modes from isolated keys for offline calibration.

Salamander Grand Piano V3 by Alexander Holm, retuned by Markus Fiedler.
CC BY 3.0. Credits and changes in assets/keys/README.md. Only amplitudes,
detuning and loss rates survive here. No audio, phases or time series.
"""

from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import fft
from tools.tide.model import hz
from .score import ROOT, LAB, SR

MODEL = Path(__file__).with_name("hammers.npz")
KEYS = np.arange(48, 79, 3)
PARTIALS = 22
TEST = {54, 63, 72}
TIMES = np.array([0.044, 0.088, 0.15, 0.24, 0.39, 0.61, 0.94])
RATES = np.array([0.53, 1.1, 1.9, 2.8, 4.4, 6.3, 9.3, 13, 19, 28, 42])
# Compare all pairs of decay times against each partial, fitting both amplitudes.
PAIRS = np.array([(a, b) for a in RATES[:6] for b in RATES[3:] if b > a * 2.3])
GRID = np.exp(-TIMES[:, None, None] * PAIRS)
INVERSE = np.linalg.pinv(GRID.transpose(1, 0, 2))


def observe(x, p):
    f = hz(p)
    k = np.arange(1, PARTIALS + 1)
    win = np.hanning(3936)
    slices = np.stack([x[round(t * SR) - 1968 : round(t * SR) + 1968] for t in TIMES])
    peaks = abs(fft.rfft(slices * win, n=SR, axis=1)) * 2 / win.sum()
    # Estimate stiffness from the locations of the partials with a clear peak.
    guess = f * k * np.sqrt(1 + 0.00022 * 2 ** ((p - 60) / 12) * (k * k - 1))
    pos = np.rint(guess).astype(int)
    offsets = np.arange(-32, 33)
    islands = peaks[1, pos[:, None] + offsets]
    pks = pos + offsets[np.argmax(islands, axis=1)]
    valid = (k > 1) & (k < 10) & (islands.max(1) > peaks[1].max() * 0.028)
    vals = ((pks / f / k) ** 2 - 1) / np.maximum(1, k * k - 1)
    coeff = np.median(vals[valid]) if valid.any() else 0.00042
    coeff = np.clip(coeff, 0.00003, 0.00165)
    loc = np.rint(f * k * np.sqrt(1 + coeff * (k * k - 1))).astype(int)
    levels = peaks[:, loc[:, None] + np.arange(-20, 21)].max(2)
    return np.maximum(levels, 1e-7), coeff


def estimate(data, stiffness):
    amp = np.maximum(0, INVERSE @ data)
    recon = GRID.transpose(1, 0, 2) @ amp
    err = np.sum((recon - data) ** 2, axis=1)
    best = np.argmin(err, axis=0)
    weights = amp[best, :, np.arange(PARTIALS)]
    weights = np.minimum(weights, data[0, :, None] * 3.5)
    return np.column_stack([weights, PAIRS[best], np.full(PARTIALS, stiffness)])


def curve(modes):
    return np.sum(
        modes[None, :, :2] * np.exp(-TIMES[:, None, None] * modes[None, :, 2:4]), axis=2
    )


def predict(bank, p, v):
    keys = np.array(sorted(bank))
    j = np.interp(p, keys, np.arange(len(keys)))
    left = keys[int(j)]
    right = keys[int(np.ceil(j))]
    # Interpolate modal energy to avoid beating from crossfading two recordings.
    s = j % 1
    table = (1 - s) * bank[left] + s * bank[right]
    w = np.clip((v - 0.47) / 0.45, 0, 1)
    return table[0] * (1 - w) + table[1] * w


def calibration():
    bank = {}
    observations = {}
    for p in KEYS:
        out = []
        for i, phrase in enumerate((4, 7)):
            x, s = sf.read(ROOT / f"assets/keys/{p}_{phrase}.flac")
            assert s == SR
            data, coeff = observe(x, p)
            observations[p, i] = data
            out.append(estimate(data, coeff))
        bank[p] = np.stack(out)
    blind = {k: v for k, v in bank.items() if k not in TEST}
    check = []

    def shape(y):
        return np.maximum(-45, 20 * np.log10(y[:5, :10] / np.linalg.norm(y[0, :10])))

    for p in sorted(TEST):
        for i, v in enumerate([0.47, 0.92]):
            target = shape(observations[p, i])

            def diff(model):
                return round(float(np.mean(abs(target - shape(model)))), 3)

            guess = predict(blind, p, v)
            static = np.median(
                [
                    shape(t)
                    for (k, j), t in observations.items()
                    if k in blind and j == i
                ],
                axis=0,
            )
            check.append(
                (
                    int(p),
                    v,
                    round(float(np.abs(static - target).mean()), 3),
                    diff(curve(guess)),
                )
            )
    log = (
        "Pitch,Force,FixedProfileMAE_dB,InterpolatedMAE_dB\n"
        + "\n".join(",".join(str(v) for v in row) for row in check)
        + "\n"
    )
    print(log)
    (LAB / "hammers.csv").write_text(log)
    np.savez(MODEL, keys=KEYS, bank=np.round(np.stack(list(bank.values())), 8))


if __name__ == "__main__":
    calibration()
