"""A scored guide singer. All excitation, phones and transitions are synthesized."""

import numpy as np
from scipy import fft
import soxr
import soundfile as sf
from .score import at, SR, N, DIR
from .voice_source import FS, STEP, tract
from .voice_phonetics import STOPS, parse, articulate, targets

# Relative energy and oral-cavity resonances of each obstruction. Shapes apply
# to the turbulent component only, never to the voiced stream.
NOISE = {
    "S": (0.39, (6840, 1560, 1), (4720, 680, 0.52), (9190, 1910, 0.39)),
    "Z": (0.251, (6100, 1450, 0.85), (4550, 680, 0.54), (8650, 1670, 0.39)),
    "SH": (0.371, (2730, 522, 1), (4120, 1030, 0.81), (6880, 1610, 0.36)),
    "ZH": (0.269, (2610, 614, 1), (4090, 1160, 0.61), (6660, 1610, 0.33)),
    "F": (0.137, (5280, 2160, 0.62), (8620, 2110, 0.69), (1820, 850, 0.25)),
    "V": (0.085, (5120, 1960, 0.59), (8470, 1820, 0.4), (1760, 618, 0.44)),
    "TH": (0.101, (6480, 2480, 0.5), (8110, 2050, 0.54), (3090, 2160, 0.61)),
    "DH": (0.072, (5550, 2650, 0.37), (7220, 2590, 0.62), (1870, 850, 0.44)),
    "HH": (
        0.138,
        (765, 294, 0.54),
        (1510, 420, 0.56),
        (3110, 1040, 0.26),
        (4880, 2100, 0.12),
    ),
    "P": (
        0.31,
        (653, 370, 0.75),
        (1650, 1020, 0.63),
        (3820, 1770, 0.56),
        (7120, 2200, 0.49),
    ),
    "B": (
        0.21,
        (590, 390, 0.95),
        (1530, 940, 0.64),
        (4030, 1240, 0.47),
        (6740, 2170, 0.4),
    ),
    "K": (
        0.43,
        (1590, 348, 1),
        (2410, 472, 0.88),
        (3960, 765, 0.63),
        (6810, 1710, 0.49),
    ),
    "G": (
        0.28,
        (1520, 303, 1),
        (2300, 406, 0.74),
        (4020, 890, 0.51),
        (6670, 1520, 0.34),
    ),
    "T": (
        0.38,
        (4550, 814, 0.77),
        (7150, 1350, 1),
        (2810, 867, 0.59),
        (9030, 1810, 0.42),
    ),
    "D": (
        0.24,
        (4020, 970, 0.71),
        (6840, 1670, 0.65),
        (2300, 750, 0.58),
        (8930, 1740, 0.32),
    ),
}
NOISE["CH"] = NOISE["SH"]
NOISE["JH"] = NOISE["ZH"]


def air(rng, n, code, amount=1):
    f = fft.rfftfreq(n, 1 / FS)
    gain, bands = NOISE[code][0], NOISE[code][1:]
    shape = sum(
        a * np.exp(-0.5 * ((f - u * rng.uniform(0.954, 1.04)) / w) ** 2)
        for u, w, a in bands
    )
    shape *= f / np.maximum(700, f) * np.clip((11700 - f) / 1340, 0, 1)
    x = fft.irfft(fft.rfft(rng.standard_normal(n)) * shape, n)
    return x * (gain * amount / np.sqrt(np.mean(x * x) + 1e-12))


def turbulence(parts, syllables, y, rng):
    for p in parts:
        code = p.code
        if code not in NOISE:
            continue
        s = syllables[p.syllable]
        a, b = round(p.start * FS), round(p.end * FS)
        n = b - a
        if n < 20:
            continue
        t = np.arange(n) / FS
        u = t / (n / FS)
        v = (0.28 + 0.68 * s.strength) * 0.63
        if code in STOPS:
            aff = code in ("CH", "JH")
            lag = (
                0.61 if aff else (0.58 if code in "PTK" and p.role == "start" else 0.26)
            )
            if p.role == "coda":
                v *= 0.37 if p.joined else 0.32
            elapsed = t - (1 - lag) * n / FS
            env = np.clip(elapsed / 0.0012, 0, 1) * np.clip(
                (1.0 - u) * n / FS / 0.005, 0, 1
            )
            if aff:
                noise = air(rng, n, code, v) * env
            else:
                burst = np.exp(
                    -np.maximum(elapsed, 0) / (0.010 if code in ("K", "G") else 0.006)
                )
                noise = (
                    air(rng, n, code, v) * burst
                    + air(rng, n, "HH", v) * (0.88 if code in "PTK" else 0.24)
                ) * env
        else:
            env = np.sin(np.pi * u) ** 0.595
            if code in ("S", "SH", "F", "Z", "V"):
                env *= 0.93 + 0.17 * np.sin(11.4 * u + rng.uniform(-3, 3))
            noise = air(rng, n, code, v) * env
        y[a:b] += noise


def line(notes, rng, clock=at, tract_scale=1.0):
    origin = clock(notes[0].q) - 0.63
    syllables = parse(notes, origin, rng, clock)
    segments = articulate(syllables, rng)
    n = round((segments[-1].end + 0.22) / STEP) + 1
    ctrl = targets(segments, syllables, rng, n)
    ctrl[4][:] *= tract_scale
    y = tract(rng, *ctrl)
    turbulence(segments, syllables, y, rng)
    # The consonant-free onset carries a short turbulence burst. A pressure
    # release and a little residual air tie the last closure to the next rest.
    first = segments[0].start
    tail = segments[-1].end
    if segments[0].role == "core":
        a, b = round((first - 0.058) * FS), round((first + 0.075) * FS)
        y[a:b] += air(rng, b - a, "HH", 0.337) * np.hanning(b - a)
    a, b = round((tail - 0.05) * FS), round((tail + 0.133) * FS)
    y[a:b] += air(rng, b - a, "HH", 0.117) * np.hanning(b - a)
    x = soxr.resample(y, FS, SR, quality="HQ")
    return origin, x


def phrases(notes):
    groups = []
    for note in notes:
        if (
            not groups
            or groups[-1][-1].phrase != note.phrase
            or at(note.q) - at(groups[-1][-1].end) > 0.48
        ):
            groups.append([])
        groups[-1].append(note)
    return groups


def singer(notes, seed=417, frames=N, tract_scale=1.0):
    x = np.zeros(frames, dtype="f")
    rng = np.random.default_rng(seed)
    last = -1
    for group in phrases(notes):
        gap = at(group[0].q) - last
        onset = at(group[0].q)
        last = at(group[-1].end)
        if gap > 0.49 and (gap > 0.88 or rng.random() < 0.39):
            length = min(rng.uniform(0.223, 0.371), gap * 0.57)
            offset = onset - length - rng.uniform(0.133, 0.183)
            if offset >= 0:
                n = round(length * FS)
                v = np.linspace(0, 1, n)
                inhale = (
                    air(rng, n, "HH", rng.uniform(0.081, 0.158))
                    * np.sin(np.pi * v ** rng.uniform(1.2, 1.85)) ** 1.3
                )
                inhale += (
                    air(rng, n, "F", rng.uniform(0.012, 0.035))
                    * np.sin(np.pi * v**0.88) ** 1.16
                )
                inhale = soxr.resample(inhale, FS, SR)
                i = round(SR * offset)
                u = min(frames - i, len(inhale))
                if u > 0:
                    x[i : i + u] += inhale[:u]
        a, line_audio = line(group, rng, tract_scale=tract_scale)
        i = round(SR * a)
        left = max(-i, 0)
        u = min(frames - i, len(line_audio))
        if u > left:
            x[i + left : i + u] += line_audio[left:u]
    return (0.42 * np.tanh(x * 0.175)).astype("f")


def render(notes):
    """Return a centered stereo lead on the shared sample clock.

    The notes provide one ARPAbet syllable per vowel onset. Set phones to
    "~" on subsequent notes to hold that vowel across a melisma.
    """
    y = singer(notes)
    return {"lead": np.column_stack((y, y))}


def audition(score):
    subset = [n for n in score if 61.6 <= n.q < 70.5]
    stop = round(SR * at(70.94))
    y = singer(subset, frames=stop)[round(SR * at(61.3)) :]
    dest = DIR / "voice-preview.wav"
    print(dest, "peak", abs(y).max(), "rms", np.sqrt(np.mean(y * y)))
    sf.write(dest, 0.83 * y / abs(y).max(), SR, "PCM_24")


if __name__ == "__main__":
    import argparse
    from .song import notes

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--preview", action="store_true", help="Render a single hook test"
    )
    parser.add_argument(
        "--phrased",
        action="store_true",
        help="Read the alternate phrasing from the arrangement",
    )
    args = parser.parse_args()
    if args.phrased:
        from .phrasing import lines

        score = [note for group in lines() for note in group]
    else:
        score = notes()
    DIR.mkdir(exist_ok=True, parents=True)
    if args.preview:
        audition(score)
    else:
        for name, x in render(score).items():
            assert x.shape == (N, 2) and np.isfinite(x).all() and np.max(abs(x)) < 1.0
            dest = DIR / (
                f"voice-phrased-{name}.npy" if args.phrased else f"voice-{name}.npy"
            )
            np.save(dest, x)
            print(dest, round(np.max(abs(x)), 3), "peak")
