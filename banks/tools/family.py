"""Fit a relative of the guitar to single notes of a real one: prints the `colour` for soundings/instruments/guitar/family.py, and how long its overtones last beside the real ones.

    python banks/tools/family.py banjo FOLDER        FOLDER holds banjo_A3_very-long_forte_normal.wav and so on, 48 kHz

The notes are the Philharmonia's sound samples (banks/README.md says where), measured here and kept nowhere. The box is the struck guitar of body.npz made smaller, so its detail is a guitar's
and only its balance is this instrument's. Loss is not fitted by itself: read the two rows and move `loss` and `drain` by hand, because a finger, a room and a string all take from it."""
import re
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

from soundings.instruments.guitar import flattop
from soundings.instruments.guitar.family import KINDS, TUNED
from soundings.sound import SR

NAMES = {n: k for k, n in enumerate("C Cs D Ds E F Fs G Gs A As B".split())}
EDGE = np.geomspace(100, 14000, 24)
MIDDLE = np.sqrt(EDGE[1:] * EDGE[:-1])


def overtones(y, midi):
    """[(Hz, dB, 1/s it dies at)] of one note, or None if it is too short to tell."""
    y = y[int(np.argmax((e := np.convolve(y ** 2, np.ones(240) / 240, "same")) > .05 * e.max())):]
    if len(y) < SR * .5:
        return None
    f, t, z = signal.stft(y[: int(1.6 * SR)], SR, nperseg=2048, noverlap=2048 - 240, nfft=8192, boundary=None)
    size, f0 = 20 * np.log10(np.abs(z) + 1e-9), 440 * 2 ** ((midi - 69) / 12)
    fine, hz = np.abs(np.fft.rfft(y[: SR // 2] * np.hanning(SR // 2), 1 << 18)), np.arange((1 << 17) + 1) * SR / (1 << 18)
    near = (hz > f0 * .96) & (hz < f0 * 1.04)
    f0, rows = hz[near][fine[near].argmax()], []
    for k in range(1, 40):
        c = f0 * k * np.sqrt(1 + 6e-5 * k * k)
        if c > 13000:
            break
        q = size[np.abs(f - c) < max(f0 * .25, 30)].max(0)
        gone = np.flatnonzero(q < q[:6].max() - 20)
        rows.append((c, q[:6].max(), min(np.log(10) / max(t[gone[0]] if len(gone) else 9, .005), 400)))
    return np.array(rows)


def profile(notes):
    """Level and loss in 23 bands, the middle of all the notes, each against its own whole."""
    rows = np.concatenate([n - [0, 10 * np.log10((10 ** (n[:, 1] / 10)).sum()), 0] for n in notes])
    here = [rows[(rows[:, 0] > a * .9) & (rows[:, 0] < b * 1.1)] for a, b in zip(EDGE, EDGE[1:])]
    return np.array([np.median(h[:, 1:], 0) if len(h) > 2 else (np.nan, np.nan) for h in here]).T


def main(name, folder):
    tuning, kind = TUNED[name], replace(KINDS[name], colour=())
    long = tuning[:4]  # not the banjo's short one
    real = {}
    for f in sorted(Path(folder).glob(f"{name}_*_normal.wav")):
        note, octave = re.match(r".*?_([A-G]s?)(\d)_", f.name).groups()
        midi, y = 12 * (int(octave) + 1) + NAMES[note], sf.read(f)[0]
        if midi >= long[0] and midi - max(t for t in long if t <= midi) <= 14 and (got := overtones(y, midi)) is not None:
            real.setdefault(midi, []).append(got)
    want, loss = profile([n for notes in real.values() for n in notes])
    tone = np.zeros(len(MIDDLE))
    for step in range(3):
        ours = []
        for m in sorted(real)[::3]:
            s = max(i for i, t in enumerate(long) if t <= m)
            touch = flattop.Touch(s, .1, 2., .15, .0003 if name == "banjo" else .00006, .0015)
            ours.append(overtones(flattop.play([touch], [(0, tuple(m if i == s else None for i in range(len(tuning))))], tuning, int(1.9 * SR), m, hand=0, space=.3, kind=kind).mean(1), m))
        got, lost = profile([n for n in ours if n is not None])
        print(f"pass {step + 1}: {np.sqrt(np.nanmean((want - got) ** 2)):.1f} dB away")
        tone = np.clip(tone + .9 * np.convolve(np.pad(np.nan_to_num(want - got), 1, "edge"), [.25, .5, .25], "valid"), -30, 30)
        kind = replace(kind, colour=tuple((int(h), round(float(v), 1)) for h, v in zip(MIDDLE, tone)))
    print("colour =", kind.colour, "\n\nHz   ", *(f"{h:6.0f}" for h in MIDDLE), "\nreal ", *(f"{v:6.1f}" for v in loss), "\nours ", *(f"{v:6.1f}" for v in lost), " lost a second")


if __name__ == "__main__":
    main(*sys.argv[1:3])
