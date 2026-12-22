"""Convert sustained VSCO section recordings in a local source directory."""

from pathlib import Path
import sys
import numpy as np
import soundfile as sf
import soxr
from soundings import ASSETS, SR
from soundings.dsp import trim

src = Path(sys.argv[1])
for n, k in [
    ("vcG1", 43),
    ("vcB1", 47),
    ("vcD2", 50),
    ("vcF2", 53),
    ("vcA2", 57),
    ("vcC3", 60),
    ("vcE3", 64),
    ("vcG3", 67),
    ("vnD3", 62),
    ("vnF#3", 66),
    ("vnA3", 69),
    ("vnC4", 72),
    ("vnE4", 76),
    ("vnG4", 79),
]:
    raw, s = sf.read(src / (n + ".wav"), dtype="float32", always_2d=True)
    z = soxr.resample(raw.mean(1), s, SR)
    z = z[max(0, np.argmax(abs(z) > abs(z).max() * 0.012) - 384) :][: int(7.32 * SR)]
    z = trim(z, 0.003, 0.23) / np.max(abs(z)) * 0.78
    sf.write(ASSETS / "bows" / f"{n[:2]}{k}.flac", z, SR, "PCM_24")
