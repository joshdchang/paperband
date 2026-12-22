"""Cold Enough from its delivered stems, with the band made to wait.

Same notes, same sounds. Only who is allowed to play, and when, changes.
"""

from pathlib import Path
import subprocess
import numpy as np
import soundfile as sf
import pyloudnorm
from soundings.dsp import db, limit, trim
from .engine import air

ROOT = Path(__file__).resolve().parents[2]
TRACKS = ROOT / "lab/listen/Tracks"
BAR = 4 * 60 / 126
OFF = -80.0
# Gain in dB from each bar on. Bars: verse 4, hook 14, turn 22, verse two 26, hook two 36.
PLAN = {
    "Low": [(0, OFF), (14, 0), (22, -2), (26, -3), (36, 0)],
    "Kick": [(0, OFF), (14, -5), (22, -3), (26, -6), (36, 0)],
    "Kit": [(0, OFF), (22, -14), (26, OFF), (34, -12), (36, 0)],
    "Room": [(0, -9), (14, -5), (26, -7), (36, 0)],
    "Amp": [(0, -9), (14, -4), (26, -7), (36, 0)],
    "Ensemble": [(0, OFF), (14, -3), (26, OFF), (30, -8), (36, 0)],
    "Spring": [(0, -6), (14, 0), (26, -5), (36, 0)],
    "Acoustic": [(0, 1.5), (14, 0.5), (26, 1.5), (36, 0)],
}


def curve(points, n, sr):
    g = np.full(n, points[0][1], "f")
    for bar, value in points:
        g[max(0, round((0.165 + bar * BAR - 0.05) * sr)) :] = value
    # A fader move takes a third of a second.
    k = round(0.33 * sr)
    lin = np.convolve(10 ** (g / 20), np.ones(k, "f") / k, mode="same")
    return lin[:, None]


def main():
    total = None
    for f in sorted(TRACKS.glob("*.flac")):
        name = f.stem[3:]
        if name == "Piano":
            continue
        x, sr = sf.read(f, dtype="float32")
        if name in PLAN:
            x = x * curve(PLAN[name], len(x), sr)
        total = x if total is None else total + x
    total += air(len(total), np.random.default_rng(3)) * db(6)
    y = trim(limit(total, -1.5, 0.004, 0.09), 0.02, 0.5)
    loud = pyloudnorm.Meter(sr).integrated_loudness(y.astype(float))
    y = limit(y * db(-15.0 - loud), -1.0, 0.004, 0.09)
    out = ROOT / "build/held/cold-enough-held-back.wav"
    sf.write(out, y, sr, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-b:a", "224k", str(out.with_suffix(".mp3"))], check=True)
    print(len(y) / sr, loud)


if __name__ == "__main__":
    main()
