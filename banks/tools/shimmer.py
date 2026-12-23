"""Cut plucked strings and thumb-piano tongues into banks/shimmer. python banks/tools/shimmer.py FOLDER, where FOLDER holds zither/ strumstick/ kalimba/ as downloaded. The pitch is measured near what the name says."""
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import soxr

SR, HOME = 48000, Path(__file__).parents[1] / "shimmer"
STEP = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)
WHAT = [("zither", "zither/*_mel_*", 0, 5.), ("strumstick", "strumstick/*vl[23]*", 12, 5.), ("kalimba", "kalimba/*", 12, 3.)]  # (what, files, octaves the names are out, seconds kept)


def named(f):
    w, sign, o = re.search(r"_([A-Ga-g])([#b]?)(\d)_", f.name).groups()
    return STEP[w.lower()] + dict([("#", 1), ("b", -1)]).get(sign, 0) + 12 * int(o) + 12


def true(x, midi):
    """The nearest strong note to what is written, within 80 cents."""
    y = x[int(.06 * SR): int(1.2 * SR)]
    s = np.abs(np.fft.rfft(y * np.hanning(len(y)), SR * 8))
    f = 440 * 2 ** ((midi - 69) / 12)
    lo, hi = int(f * 8 * 2 ** (-80 / 1200)), int(f * 8 * 2 ** (80 / 1200))
    k = lo + int(np.argmax(s[lo:hi]))
    return 69 + 12 * np.log2(k / 8 / 440), 20 * np.log10(s[lo:hi].max() / s.max())


if __name__ == "__main__":
    HOME.mkdir(exist_ok=True)
    rows = []
    for what, where, up, long in WHAT:
        for f in sorted(Path(sys.argv[1]).glob(where)):
            y, sr = sf.read(f, always_2d=True)
            y = soxr.resample(y.mean(1), sr, SR)
            top = np.abs(y).max()
            a = max(0, int(np.argmax(np.abs(y) > .05 * top)) - int(.002 * SR))
            y = y[a: a + int(long * SR)] / top
            midi, clear = true(y, named(f) + up)
            if clear < -25:
                print("no such note in it:", f.name, round(clear))
                continue
            y[: 64] *= np.linspace(0, 1, 64)
            m = min(len(y), SR // 2)
            y[-m:] *= np.linspace(1, 0, m) ** 1.5
            name = f"{what}_{sum(r['what'] == what for r in rows):02d}.flac"
            sf.write(HOME / name, y * .9, SR, subtype="PCM_16")
            rows.append(dict(file=name, what=what, midi=round(midi, 3), source=f.name))
    (HOME / "index.json").write_text(json.dumps(rows, indent=1) + "\n")
    for w, *_ in WHAT:
        m = sorted(r["midi"] for r in rows if r["what"] == w)
        print(w, len(m), m[0], m[-1], "cents off", np.round(np.percentile([100 * (x - round(x)) for x in m], [5, 50, 95])))
