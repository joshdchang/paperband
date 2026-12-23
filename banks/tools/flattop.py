"""Cuts the steel-string guitar in banks/flattop from the 24-bit originals of Meta Steel Guitar (CC0).

    python banks/tools/flattop.py FOLDER_OF_WAVS [FOLDER_OF_SHINYGUITAR_ACOUSTIC]

Every string at every fret and three strengths: STRING STRENGTH _ MIDI .flac, string 0 the lowest. index.json holds, for each, how many cents it is off and
its loudness as it was played, in dB. finger*.flac: a string let go, five takes each at four pitches, from Karoryfer Shinyguitar (CC0)."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
import soxr

SR, OUT = 48000, Path(__file__).parents[1] / "flattop"
STRINGS = "LowE A D G B HighE".split()
STEP = dict(C=0, Cs=1, D=2, Ds=3, E=4, F=5, Fs=6, G=7, Gs=8, A=9, As=10, B=11)


def cents(x, midi):
    """How sharp it is a little after the pick, from its first five overtones."""
    y = x[round(.12 * SR): round(1.3 * SR)]
    y = y * np.hanning(len(y))
    n = 2 ** 19
    s, f = np.abs(np.fft.rfft(y, n)), 440 * 2 ** ((midi - 69) / 12)
    got = []
    for h in range(1, 6):
        a, b = (round(f * h * 2 ** (c / 1200) * n / SR) for c in (-70, 70))
        k = a + s[a:b].argmax()
        got.append((1200 * np.log2(k * SR / n / (f * h)), s[k]))
    c, w = np.array(got).T
    near = np.abs(c - c[w.argmax()]) < 8
    return float((c[near] * w[near]).sum() / w[near].sum())


def cut(path):
    _, string, layer, note, _ = path.stem.split("_")
    midi = STEP[note[:-1]] + 12 * (int(note[-1]) + 1)
    x, sr = sf.read(path, dtype="float32", always_2d=True)
    x = x.mean(1)
    if sr != SR:
        x = soxr.resample(x, sr, SR)
    first = int(np.argmax(np.abs(x) > .06 * np.abs(x).max()))
    x = x[max(0, first - 240):][: 12 * SR].copy()
    loud = 20 * np.log10(np.sqrt((x[240: 240 + SR // 4] ** 2).mean()) + 1e-9)
    e = np.sqrt(np.convolve(x ** 2, np.ones(4800) / 4800, "same"))
    end = min(len(x), int(np.flatnonzero(e > e.max() * .0015)[-1]) + 4800)
    x = x[:end]
    x[:120] *= np.linspace(0, 1, 120, dtype="f")
    fade = min(len(x) // 3, SR)
    x[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade, dtype="f")) ** 2
    name = f"{STRINGS.index(string[6:])}{int(layer[4:])}_{midi}"
    sf.write(OUT / f"{name}.flac", x * .9 / np.abs(x).max(), SR, subtype="PCM_24")
    return name, dict(cents=round(cents(x, midi), 1), loud=round(float(loud), 1))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(4) as crew:
        rows = dict(crew.map(cut, sorted(Path(sys.argv[1]).rglob("*.wav")), chunksize=8))
    (OUT / "index.json").write_text(json.dumps(rows, indent=0, sort_keys=True) + "\n")
    for j, note in enumerate(("e2", "a2", "gb3", "c4") if len(sys.argv) > 2 else ()):
        for take in range(1, 6):
            x, sr = sf.read(Path(sys.argv[2]) / f"{note}_release_rr{take}_1.wav", dtype="float32", always_2d=True)
            sf.write(OUT / f"finger{j}_{take}.flac", soxr.resample(x.mean(1), sr, SR), SR, subtype="PCM_24")
    print(len(rows), "notes, cents from", min(r["cents"] for r in rows.values()), "to", max(r["cents"] for r in rows.values()))
