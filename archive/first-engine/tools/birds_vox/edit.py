"""Edit the performances without replacing the voice. Times in seconds."""

import json
from functools import lru_cache
import numpy as np
import soundfile as sf
import soxr
import parselmouth as pm
from parselmouth.praat import call
from scipy import signal, ndimage
from scipy.interpolate import PchipInterpolator
from soundings import ROOT, SR
from soundings.dsp import db, band
from tools.tide.model import fx, comp, bell, shelf

INPUT = ROOT / "takes/birds"
OUT = ROOT / "build/birds-vox"
LAB = ROOT / "lab/birds-vox"
# Edit points at the starts of you, and, birds (vowel), go, white and its release.
marks = {
    2: [0.914, 1.897, 2.61, 3.05, 3.264, 4.005],
    5: [0.769, 1.644, 2.30, 2.85, 3.098, 3.935],
    6: [0.62, 1.492, 2.15, 2.64, 2.86, 3.594],
    9: [0.814, 1.661, 2.337, 2.8, 3.044, 3.747],
    10: [0.835, 1.664, 2.302, 2.81, 3.054, 3.864],
    11: [0.756, 1.59, 2.221, 2.66, 2.85, 3.699],
    12: [0.736, 1.71, 2.39, 2.85, 3.115, 3.751],
    13: [0.727, 1.607, 2.326, 2.838, 3.088, 3.782],
    14: [0.876, 1.675, 2.335, 2.843, 3.112, 3.739],
    15: [0.757, 1.646, 2.24, 2.7, 2.933, 3.429],
    16: [0.828, 1.651, 2.30, 2.792, 3.033, 3.68],
    17: [0.87, 1.643, 2.272, 2.78, 2.99, 3.514],
    18: [0.834, 1.645, 2.335, 2.79, 3.045, 3.587],
    19: [0.504, 1.344, 2.049, 2.543, 2.75, 3.295],
    20: [0.814, 1.596, 2.275, 2.719, 2.959, 3.481],
    21: [0.922, 1.829, 2.548, 3.089, 3.286, 3.861],
    22: [0.115, 1.184, 1.942, 2.441, 2.669, 3.384],
    23: [0.273, 1.344, 2.21, 2.721, 2.974, 3.84],
    24: [0.705, 1.621, 2.378, 2.916, 3.112, 4.03],
    25: [0.805, 1.654, 2.445, 2.973, 3.188, 3.856],
    26: [0.373, 1.347, 2.082, 2.642, 2.873, 3.735],
    27: [0.866, 1.721, 2.407, 2.918, 3.165, 3.84],
    28: [0.836, 1.602, 2.309, 2.778, 2.996, 3.82],
    29: [0.742, 1.624, 2.33, 2.827, 3.080, 3.782],
    30: [0.79, 1.633, 2.372, 2.859, 3.10, 3.864],
    31: [0.699, 1.519, 2.252, 2.733, 2.957, 3.664],
    32: [0.841, 1.643, 2.362, 2.876, 3.113, 3.756],
    33: [0.801, 1.688, 2.459, 2.963, 3.184, 3.91],
    34: [0.894, 1.782, 2.58, 3.147, 3.36, 3.86],
    35: [0.779, 1.696, 2.447, 2.955, 3.149, 3.9],
}
# Zero is the start of the consonant. Keep the little descent on "and".
sync = np.array([0.0, 0.978, 1.647, 2.074, 2.293, 3.104])
marks.update(
    {
        105: [1.38, 2.185, 2.96, 3.441, 3.68, 4.51],
        106: [1.296, 2.247, 2.990, 3.553, 3.768, 4.51],
        108: [1.392, 2.19, 3.055, 3.58, 3.846, 4.88],
        109: [1.316, 2.318, 3.091, 3.599, 3.843, 4.782],
        110: [1.568, 2.695, 3.496, 4.026, 4.246, 5.036],
    }
)
prefix = 0.195


def path(k):
    return (
        INPUT
        / json.loads(
            (LAB / ("second-set.json" if k >= 100 else "first-40.json")).read_text()
        )[str(k)]
    )


def env(x, s, sec=0.017):
    return 10 * np.log10(
        np.maximum(ndimage.uniform_filter1d(x.astype("d") ** 2, round(s * sec)), 1e-13)
    )


def clean(x, s, k):
    # A smooth noise estimate from the unvoiced handles leaves the breath intact.
    y = signal.sosfiltfilt(
        signal.butter(3, 103, fs=s, btype="highpass", output="sos"), x
    )
    if k < 16:
        for f in [106, 212, 318, 424, 530]:
            y = signal.filtfilt(*signal.iirnotch(f, 29, fs=s), y)
    f, t, z = signal.stft(y, s, nperseg=2048, noverlap=1792)
    raw = abs(z) ** 2
    st, end = marks[k][0], marks[k][-1]
    use = (t < st - 0.21) | (t > end + 0.115)
    if np.sum(use) < 17:
        use = (t < st - 0.12) | (t > end + 0.038)
    floor = np.quantile(raw[:, use], 0.34, axis=1, keepdims=True)
    floor = ndimage.gaussian_filter1d(floor, 1.0, axis=0)
    est = ndimage.gaussian_filter(raw, (1.25, 2.63))
    noise = 3.7 if k < 16 else 2.8
    gain = np.maximum(
        (est / (noise * floor + est + 1e-22)) ** 1.27, 0.22 if k < 16 else 0.37
    )
    y = signal.istft(
        z * ndimage.gaussian_filter(gain, (1.53, 1.48)), s, nperseg=2048, noverlap=1792
    )[1][: len(y)]
    return y


def manipulate(y, s, k, part):
    # Pitch-synchronous overlap and add. Move note centres fractionally,
    # leave the onsets and sliding transitions free.
    src = np.array(marks[k])
    a, b, c, d, e, f = src
    natural = src - a
    desired = sync.copy()
    strength = 0.82
    if part == "lead":
        strength = 0.68
    if k in [22, 23, 24] and part == "lead":
        strength = 0.78
    length = natural[-1]
    desired[-1] = 3.42 if k in (108, 109, 110) else np.clip(length, 2.91, 3.19)
    if part in ("low", "high", "third", "sixth"):
        strength = 0.91
    end = natural + (desired - natural) * strength
    xx = [0, *src, len(y) / s]
    yy = [0, *(end + a), len(y) / s + end[-1] - length]
    warp = PchipInterpolator(xx, yy)
    manipulation = call(pm.Sound(y, s), "To Manipulation", 0.005, 119, 365)
    dur = call(manipulation, "Extract duration tier")
    for t in np.linspace(0, len(y) / s, 276):
        call(dur, "Add point", t, float(np.clip(warp.derivative()(t), 0.69, 1.38)))
    call([dur, manipulation], "Replace duration tier")
    tier = call(manipulation, "Extract pitch tier")
    table = call(call(tier, "Down to TableOfReal", "Hertz"), "To Matrix").values
    time = table[:, 0]
    notes = 69 + 12 * np.log2(table[:, 1] / 440)
    target = [
        (a - 0.05, 52),
        (b - 0.095, 52),
        (b + 0.063, 50),
        (b + 0.186, 50),
        (b + 0.354, 52),
        (c - 0.245, 52),
        (c - 0.181, 55),
        (c - 0.08, 55),
        (c + 0.025, 57),
        (d - 0.088, 57),
        (d + 0.02, 55),
        (e - 0.121, 55),
        (e + 0.035, 50),
        (f, 50),
    ]
    ref = np.interp(time, *zip(*sorted(target)))
    if k in (108, 109, 110):
        ref -= 2 * np.interp(time, [f - 0.455, f - 0.27], [0, 1])
    if k in [26, 27, 28]:
        ref += 5
    err = ref - notes
    sm = ndimage.gaussian_filter1d(np.clip(err, -0.87, 0.87), 5.2)
    shift = (
        sm
        * (0.51 if part == "lead" else 0.74)
        * np.interp(abs(err), [0, 0.34, 0.96, 1.69], [1, 0.99, 0.68, 0.09])
    )
    if k == 31:
        shift += np.interp(
            time,
            [
                a,
                a + 0.12,
                a + 0.345,
                b - 0.062,
                b,
                c - 0.04,
                c + 0.02,
                d - 0.09,
                d + 0.04,
                e,
                e + 0.093,
                f,
            ],
            [
                0,
                -0.24,
                -0.105,
                -0.093,
                -0.07,
                0,
                -0.09,
                -0.067,
                -0.175,
                -0.1,
                -0.011,
                0,
            ],
        )
    if k in [26, 28]:
        shift += np.interp(
            time,
            [a, b, c, d, e - 0.073, e + 0.055, e + 0.298, f],
            [0, 0.12, 0.2, 0, 0, 0.37, 0.23, -0.04],
        )
    if part == "lead" and k == 24:
        shift += np.interp(
            time,
            [a, b + 0.04, c - 0.07, c + 0.04, d, e - 0.08, e + 0.055, f],
            [0, 0, 0.08, 0.135, 0.085, 0.21, 0.064, 0],
        )
    if part == "lead" and k == 23:
        shift += np.interp(
            time,
            [a, a + 0.26, a + 0.5, b - 0.07, b, c, d, e, f],
            [0, 0, -0.18, -0.05, 0, 0.02, 0, -0.066, -0.068],
        )
    # Diatonic backing lines are sung by separate takes, only brought up at
    # selected words. Keep their formants and consonant noise untransposed.
    if part in ("high", "low", "third", "sixth"):
        curve = {
            "high": [3, 3, 3, 3, 3, 3, 4, 4, 3, 3, 4, 4, 5, 5],
            "low": [-4, -4, -3, -3, -4, -4, -3, -3, -5, -5, -3, -3, -5, -5],
            "third": [3, 3, 3, 3, 3, 3, 4, 4, 3, 3, 4, 4, 3, 3],
            "sixth": [8, 8, 9, 9, 8, 8, 9, 9, 7, 7, 7, 7, 7, 7],
        }[part]
        shift += np.interp(time, [v[0] for v in sorted(target)], curve)
    new = call("Create PitchTier", "line", 0.0, len(y) / s)
    for u, p in zip(time, notes + shift):
        call(new, "Add point", float(u), float(440 * 2 ** ((p - 69) / 12)))
    call([new, manipulation], "Replace pitch tier")
    processed = call(manipulation, "Get resynthesis (overlap-add)").values[0]
    return processed, a, end


def polish(y, s, part):
    # Ease the disproportionately strong first harmonic. Bring dry consonants
    # forward before de-essing so only the bright peaks drive the detector.
    y = soxr.resample(y, s, SR, quality="VHQ").astype("f")
    y *= db(-19 - np.percentile(env(y, SR, 0.04), 82))
    y = band(y, 98, 15800)
    side = part != "lead"
    eq = fx(
        np.column_stack([y, y]),
        bell(173, -4.6, 0.96),
        bell(292, -1.47),
        bell(615, -1.06),
        shelf(947, 4.14),
        bell(2680, 4.5, 1.06),
        shelf(5320, 4.1),
        bell(9370, 1.11),
    )[:, 0]
    high = band(eq, 4720, 15650)
    hiss = env(high, SR, 0.011)
    tone = env(eq, SR, 0.027)
    amount = np.clip(np.maximum(hiss + 32, (hiss - tone + 7) * 0.81), 0, 10.1)
    full = eq * db(-amount * 0.67) - 0.08 * high
    if side:
        full *= db(-amount * 0.54)
    loud = env(full, SR, 0.077)
    trim_db = np.interp(
        loud, [-90, -50, -44, -34, -25, -16, -10], [-9, -2, 2, 3.38, 1, -2.39, -5.56]
    )
    full *= db(ndimage.uniform_filter1d(trim_db, 2789))
    z = fx(
        np.column_stack([full, full]).astype("f"),
        comp(-24, 2.73, 14.5, 97),
        comp(-21, 2.21, 2.9, 62),
    )[:, 0]
    if side:
        z = band(z, 140, 6930)
    return np.tanh(z * 1.62).astype("f")


@lru_cache(None)
def performance(k, part="lead"):
    x, s = sf.read(path(k))
    raw = clean(x, s, k)
    y, offset, times = manipulate(raw, s, k, part)
    z = polish(y, s, part)
    t = times[-1] + 0.062
    first = round((offset - prefix) * SR)
    y = np.zeros(round((prefix + 3.66) * SR), "f")
    n = min(len(z) - first, len(y))
    y[max(-first, 0) : n] = z[max(first, 0) : first + n]
    u = np.arange(len(y)) / SR - prefix
    y *= np.interp(
        u,
        [-prefix, -0.115, -0.034, 0.032, t - 0.16, t - 0.069, t + 0.018, t + 0.1],
        [0, 0.068, 0.81, 1, 1, 0.68, 0.02, 0],
    )
    y *= db(-18.95 - np.percentile(env(y, SR), 76))
    return y


def guide(ks):
    clips = []
    for k in ks:
        y = performance(k)
        print(k, round(float(abs(y).max()), 3), flush=True)
        clips.append(y)
    sf.write(LAB / "screen.wav", np.concatenate(clips), SR)


if __name__ == "__main__":
    guide([10, 11, 16, 20, 22, 23, 24, 25])
