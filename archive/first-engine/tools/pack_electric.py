"""Prepare the two unamplified takes per fret from a local Shinyguitar checkout."""

import sys
from pathlib import Path
import soundfile as sf
import numpy as np
from soundings import SR, ASSETS
from soundings.dsp import trim
import soxr
import json

folder = Path(sys.argv[1])
meta = {}
for p in range(48, 79, 3):
    n = ["c", "eb", "gb", "a"][p % 12 // 3] + str(p // 12 - 1)
    for take in [1, 2]:
        key = f"{p}_{take}"
        file = folder / f"{n}_vl3_rr{take}_2.wav"
        if not file.exists():
            file = folder / f"eg{n}_{take}.wav"
        x, r = sf.read(file, dtype="float32")
        x = soxr.resample(x, r, SR) if r != SR else x
        onset = np.argmax(abs(x) > 0.067 * abs(x).max())
        x = trim(x[max(0, onset - 96) :][: SR * 5], 0.0005, 0.19)
        nominal = 440 * 2 ** ((p - 69) / 12)
        y = x[1920:25920]
        spec = abs(np.fft.rfft(y * np.hanning(len(y)), n=8 * SR))
        low = round(nominal * 0.962 * 8)
        f = (np.argmax(spec[low : round(nominal * 1.038 * 8)]) + low) / 8
        meta[key] = round(1200 * np.log2(f / nominal), 3)
        sf.write(ASSETS / "electric" / f"{key}.flac", x, SR, "PCM_24")
(ASSETS / "electric" / "tuning.json").write_text(json.dumps(meta, indent=2) + "\n")
