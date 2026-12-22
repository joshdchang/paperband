"""Is our long-term spectrum unusual, or just a different guitar and microphone?

Compares the median spectrum of single notes (1 s from onset, 8 kHz band) for
each NSynth instrument, GuitarSet, and our engine, against GuitarSet.

    .venv-ears/bin/python -m tools.ears.spectra
"""

import json
import numpy as np
from . import ROOT, LAB
from . import clips as C
from .collect import isolated_gs_notes, band16, NOTE
from .diag import ltas, BANDS

KEEP = np.sqrt(BANDS[:-1] * BANDS[1:]) < 7000


def main():
    meta = json.loads((ROOT / "assets/nsynth/guitar_acoustic/nsynth-test/examples.json").read_text())
    groups = {}
    for p in sorted((ROOT / "assets/nsynth/guitar_acoustic/nsynth-test/audio").glob("*.wav")):
        if 40 <= meta[p.stem]["pitch"] <= 84:
            groups.setdefault("nsynth_" + p.stem.split("_")[2].split("-")[0], []).append(ltas(band16(C.load(p))))
    for p in sorted((ROOT / "build/ears/nsynth-ours").glob("*.wav")):
        groups.setdefault("ours_single", []).append(ltas(band16(C.load(p))))
    cache = {}
    for stem, player, t, m in isolated_gs_notes():
        for name, get in (("guitarset", C.gs_real), ("ours_matched", C.gs_render)):
            if (name, stem) not in cache:
                cache[(name, stem)] = get(stem)
            x = cache[(name, stem)]
            a = int((t - 0.02) * C.SR)
            groups.setdefault(name, []).append(ltas(band16(x[a : a + int(NOTE * C.SR)])))
    med = {k: np.median(v, 0)[KEEP] for k, v in groups.items()}
    ref = med["guitarset"] - med["guitarset"].mean()
    cen = np.sqrt(BANDS[:-1] * BANDS[1:])[KEEP]
    print("band Hz      " + " ".join(f"{c:5.0f}" for c in cen))
    out = {}
    for k, v in med.items():
        d = (v - v.mean()) - ref
        out[k] = dict(n=len(groups[k]), rms_db=float(np.sqrt(np.mean(d**2))), diff=d.tolist())
        print(f"{k:12s} " + " ".join(f"{x:+5.1f}" for x in d) + f"   rms {out[k]['rms_db']:.1f} dB  n={len(groups[k])}")
    (LAB / "spectra.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
