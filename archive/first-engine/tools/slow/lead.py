"""Perform the syllable score. One larynx, connected notes and three distinct parts."""

from dataclasses import replace
import sys
import itertools
import numpy as np
from scipy.ndimage import gaussian_filter1d as smooth
from scipy.signal import sosfilt, butter
import soxr
import soundfile as sf
from tools.shortcut import neural as nn
from tools.shortcut import neural_voice as bank
from .score import at, N, SR, DIR, bars
from .song import book

DT = bank.DT
HIGH = {7, 8, 9, 10, 19, 20, 21, 22, 31, 32, 33}
THREADS = {
    3: [50, 53, 53, 52, 53, 57, 53],
    4: [50, 50, 53, 50, 48, 52, 48],
    6: [50, 50, 50, 50, 48, 50, 45],
    7: [62],
    8: [57],
    9: [60],
    10: [53],
    15: [50, 53, 53, 52, 53, 57, 53],
    16: [50, 50, 53, 50, 48, 52, 48],
    17: [53, 53, 57, 53, 57, 55, 53],
    18: [50, 50, 50, 50, 53, 57, 53],
    19: [62],
    20: [57],
    21: [60],
    22: [53],
    24: [48, 50, 52, 52, 52, 53, 53],
    25: [50, 52, 53, 53, 53, 57, 58],
    27: [53, 53, 53, 53, 57, 57, 57],
    28: [50, 50, 53, 52, 52, 55, 52],
    29: [53, 53, 57, 53, 53, 52, 50],
    30: [50, 50, 50, 50, 48, 50, 45],
    31: [62],
    32: [57],
    33: [60],
}


def pitch(line, notes, rng, i, kind):
    grid = np.repeat(line.midi, line.frames).astype(float)
    pred = nn.pitch_curve(line, rng, 14)
    t = np.arange(len(grid)) * DT
    base = smooth(grid, 0.039 / DT)
    onset = np.cumsum(line.frames)[:-1] * DT
    release = line.vowel_end * DT
    z = base + 0.84 * (pred - base)
    if i in HIGH:
        step = (i - 7) % 4
        if step == 0:
            ps = [-2.45, 0, -0.24, -3, -5, -3, -3, -5, -5.35]
        if step == 1:
            ps = [1.6, 2, 1.8, 0, 0, -3, -3, -3, -3.9]
        if step == 2:
            ps = [-2, 0, -0.2, -2, -4, -2, -2, -4, -4.6]
        if step == 3:
            ps = [2, 3, 3, 2, 0, 0.1, 0, -4, -4.4]
        if kind == "wing":
            ps = np.array(ps) * 0.45
        z += smooth(
            np.interp(
                (t - onset[0]) / (release - onset[0]),
                [-0.01, 0.076, 0.226, 0.263, 0.338, 0.45, 0.6, 0.78, 1.0],
                ps,
            ),
            0.027 / DT,
        )
        z += 0.17 * np.sin(t * 30.4 + 0.7 * np.sin(t * 8.7))
    else:
        for j, (x, n) in enumerate(zip(onset, notes)):
            width = line.frames[j + 1] * DT
            u = t - x
            if width > 0.275:
                z -= rng.uniform(0.47, 1.14) * np.exp(-0.5 * ((u + 0.016) / 0.055) ** 2)
                z += rng.uniform(0.08, 0.28) * np.exp(-0.5 * ((u - 0.10) / 0.075) ** 2)
            if (
                n.word
                in [
                    "house",
                    "now",
                    "down",
                    "time",
                    "sky",
                    "out",
                    "rain",
                    "match",
                    "more",
                    "hide",
                    "don't",
                ]
                and j == len(notes) - 1
            ):
                frac = np.clip(u / max(0.24, release - x), 0, 1)
                shift = {
                    3: -4,
                    4: -2,
                    5: -3,
                    6: 0,
                    15: -4,
                    16: -2,
                    17: -4,
                    18: -4,
                    27: -3,
                    28: -3,
                    29: -3,
                    30: 0,
                    25: -2,
                }.get(i, 0)
                if kind == "wing":
                    shift = 0
                z += (
                    shift
                    * 0.5
                    * (1 - np.cos(np.pi * np.clip((frac - 0.43) * 4.2, 0, 1)))
                )
                z += (0.13 * np.sin(t * 29 + 2 * np.sin(t * 6))) * frac
        z -= 1.02 * np.exp(-0.5 * ((t - onset[0] + 0.042) / 0.054) ** 2)
    z += smooth(rng.normal(0, 0.136, len(t)), 1.8)
    z -= np.clip((t - release + 0.138) / 0.17, 0, 1) ** 1.52 * rng.uniform(1.05, 1.78)
    return smooth(z, 0.009 / DT)


def sing(i, row, previous, kind, steps):
    seed = {"lead": 514, "twin": 8036, "wing": 4555}[kind] + i * 41
    rng = np.random.default_rng(seed)
    bank.ort.set_seed(seed)
    if kind == "wing":
        row = [replace(n, pitch=p) for n, p in zip(row, THREADS[i])]
    line = nn.schedule(row, previous, rng, clock=at, chart=bars)
    contour = pitch(line, row, rng, i, kind)
    quiet = i in (0, 1, 2, 11, 12, 13, 14, 23, 26, 34)
    emphasis = 0.12 if i in (25, 27, 28, 29) else -0.12 if quiet else 0.0
    strength = np.clip(
        0.67 * line.drive + emphasis - 0.085 - (0.14 if kind != "lead" else 0), 0, 0.93
    )
    high = i in HIGH
    if high:
        strength *= 0.32
    f0 = (440.0 * np.exp2((contour - 69.0) / 12.0)).astype("f")[None]
    ambient = np.fromfile(bank.ACOUSTIC / "tiger_mystic.emb", "<f4")
    standard = bank._mix(bank.ACOUSTIC, strength)
    ratio = (0.46 if high else 0.27 if quiet else 0.15) + (
        0.12 if kind != "lead" else 0.0
    )
    prof = standard * (1 - ratio) + ambient[None, None, :] * ratio
    gender = 0.0 if kind == "lead" else 0.015
    (mel,) = bank._graph(bank.ACOUSTIC, "acoustic").run(
        None,
        dict(
            tokens=bank._tokens(bank.ACOUSTIC, line.phones),
            durations=np.array([line.ph_frames], np.int64),
            f0=f0,
            gender=np.full_like(f0, gender),
            velocity=np.full_like(f0, 1.0),
            spk_embed=prof.astype("f"),
            steps=np.array(steps, np.int64),
            depth=np.array(0.56, np.float32),
        ),
    )
    (wav,) = bank._graph(bank.VOCODER, "tgm_hifigan").run(None, {"mel": mel, "f0": f0})
    t = np.arange(len(contour)) * DT
    gains = 0.86 + 0.41 * (line.drive - 0.54)
    if high:
        gains = np.full_like(gains, 0.72)
    for j, (a, b) in enumerate(itertools.pairwise(np.r_[0, np.cumsum(line.ph_frames)])):
        what = line.phones[j]
        if what == "AP":
            gains[a:b] *= 0.47 if kind == "lead" else 0.001
        if what == "SP":
            gains[a:b] *= 0.08
        if what in nn.VOWELS and b - a > 28:
            gains[a:b] *= np.interp(
                np.arange(b - a) / (b - a),
                [0.04, 0.24, 0.48, 0.75, 1],
                [0.98, 1, 0.85, 0.69, 0.37],
            )
    gains *= np.interp(
        line.vowel_end * DT - t, [-0.10, 0.0, 0.112, 0.285], [0.67, 0.72, 0.89, 1]
    )
    a = wav[0] * np.interp(
        np.arange(wav.shape[1]) / bank.HOP, np.arange(len(t)), smooth(gains, 0.022 / DT)
    )
    a = sosfilt(butter(2, 77, fs=bank.RATE, btype="highpass", output="sos"), a)
    a[:1200] *= np.linspace(0, 1, 1200)
    a[-1200:] *= np.linspace(1, 0, 1200)
    return line.origin, soxr.resample(a, bank.RATE, SR)


def render(kind):
    rows, _ = book()
    out = np.zeros(N, "f")
    for i, row in enumerate(rows):
        if (kind == "wing" and i not in THREADS) or (
            kind == "twin" and i in (0, 2, 11, 12, 14, 23, 26, 34)
        ):
            continue
        pos, x = sing(
            i,
            row,
            at(rows[i - 1][-1].end) if i else 0,
            kind,
            20 if kind == "lead" else 11,
        )
        j = round(pos * SR)
        out[j : j + len(x)] += x
        if i in (6, 10):
            sf.write(
                DIR / f"take-{kind}-early.wav",
                out[: round(SR * at((16 if i == 6 else 20) * 4))],
                SR,
            )
        print(i, round(x.std(), 3), flush=True)
    assert np.isfinite(out).all()
    np.save(DIR / f"take-{kind}.npy", out)
    sf.write(DIR / f"take-{kind}.wav", out / max(abs(out)) * 0.82, SR, "PCM_24")


if __name__ == "__main__":
    render(sys.argv[1])
