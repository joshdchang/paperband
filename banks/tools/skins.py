"""Cut single strokes of hand drums out of the VCSL and VSCO 2 downloads into banks/skins. python banks/tools/skins.py FOLDER, where FOLDER holds frame/ giant/ cajon/ darbuka/ as downloaded."""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import soxr

SR, HOME = 48000, Path(__file__).parents[1] / "skins"
WHAT = [  # (drum, how it is struck, where the files are)
    ("frame", "open", "frame/HDrumL_Hit_v*"), ("frame", "press", "frame/HDrumL_HitMuted_v*"), ("frame", "tap", "frame/HDrumS_HitMuted_v*"),
    ("frame", "open", "giant/EthnicLargeHand_hit_[fp]*"), ("frame", "open", "giant/EthnicLargeHand_hit_mp_[134]*"), ("frame", "tap", "giant/EthnicLargeHand_hit_mp_2*"), ("frame", "brush", "giant/EthnicLargeHand_brush*"),
    ("frame", "tap", "darbuka/Darbuka_[345]_hit_vl*"),
    ("box", "open", "cajon/Cajon_hit[23]_*"), ("box", "slap", "cajon/Cajon_hit1_*"),
]


def note(x):
    s = np.abs(np.fft.rfft(x[: int(.4 * SR)] * np.hanning(int(.8 * SR))[int(.4 * SR):][: len(x[: int(.4 * SR)])], SR * 4))
    return 45 + int(np.argmax(s[180:1600])) / 4


if __name__ == "__main__":
    HOME.mkdir(exist_ok=True)
    rows = []
    for drum, how, where in WHAT:
        for f in sorted(Path(sys.argv[1]).glob(where + ".wav")):
            y, sr = sf.read(f, always_2d=True)
            y = soxr.resample(y.mean(1), sr, SR)
            top = np.abs(y).max()
            a = max(0, int(np.argmax(np.abs(y) > .06 * top)) - int(.003 * SR))
            y = y[a: a + int(1.6 * SR)] / top
            y[: 96] *= np.linspace(0, 1, 96)
            m = min(len(y), 9600)
            y[-m:] *= np.linspace(1, 0, m) ** 2
            name = f"{drum}_{how}_{sum(r['drum'] == drum and r['how'] == how for r in rows):02d}.flac"
            sf.write(HOME / name, y * .9, SR, subtype="PCM_16")
            rows.append(dict(file=name, drum=drum, how=how, note=round(note(y), 1), hard=round(20 * np.log10(top), 1), source=f.name))
    for k in {(r["drum"], r["how"], r["source"].split("_")[0]) for r in rows}:  # how hard, 0 to 1, among the strokes of one drum
        some = [r for r in rows if (r["drum"], r["how"], r["source"].split("_")[0]) == k]
        lo, hi = min(r["hard"] for r in some), max(r["hard"] for r in some)
        for r in some:
            r["hard"] = round((r["hard"] - lo) / (hi - lo), 2) if hi > lo else .5
    (HOME / "index.json").write_text(json.dumps(rows, indent=1) + "\n")
    print(len(rows), "strokes")
