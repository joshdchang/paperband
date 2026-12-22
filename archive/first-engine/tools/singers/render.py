"""The reference hook over guitar: old rules, learned line, and the singer's own.

    python -m tools.singers.render

Writes build/singers. The singer's line is measured from a private recording
and stays on this machine; none of the recording itself plays.
"""

import subprocess
import numpy as np
import pyloudnorm
import soundfile as sf
from soundings.dsp import db, limit, trim
from tools.sketch import carry
from tools.sketch.engine import SR, air, guitar, notes
from tools.sketch.ladder import DOWNBEAT, ROOT
from tools.sketch.songs2 import reference
from .before import rules

OUT = ROOT / "build/singers"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sk = reference()
    n = round((sk.at(len(sk.bars) - sk.lead) + 1.6) * SR)
    phrases = [[]]
    for e in notes(sk):
        if e is None:
            phrases.append([])
        else:
            phrases[-1].append((e[0], e[1], e[2], True))
    phrases = [p for p in phrases if p]
    keep = (phrases[0][0][0] - 0.08, phrases[-1][-1][0] + phrases[-1][-1][2] + 0.12)
    lines = {
        "1-old-rules": rules(phrases, n),
        "2-learned": carry.written(phrases, n),
        "2b-learned-another-singer": carry.written(phrases, n, seed=2),
        "3-measured-singer": carry.measured(ROOT / "lab/isolate/feels-voice.wav", DOWNBEAT - sk.at(0), n, keep),
    }
    g = guitar(sk, n)
    g *= db(-21 - 20 * np.log10(np.sqrt(np.mean(g**2)) + 1e-9))
    for name, line in lines.items():
        y = g + carry.voice(line) + air(n, np.random.default_rng(4))
        y = trim(limit(y, -1.5, 0.004, 0.09), 0.15, 1.0)
        loud = pyloudnorm.Meter(SR).integrated_loudness(y.astype(float))
        y = limit(y * db(-17.5 - loud), -1.2, 0.004, 0.09)
        path = OUT / f"hook-{name}.wav"
        sf.write(path, y, SR, subtype="PCM_24")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-b:a", "192k", str(path.with_suffix(".mp3"))], check=True)
        on = line.effort > 0.1
        e = 20 / 0.75 * np.log10(np.maximum(line.effort[on], 0.03))
        print(name, "pitch 2-98%", np.quantile(line.pitch[on], [0.02, 0.98]).round(1), "level spread dB", (np.quantile(e, 0.9) - np.quantile(e, 0.1)).round(1), "peak effort", line.effort.max().round(2), "sounding", on.mean().round(2), "audio peak", np.abs(y).max().round(2), flush=True)


if __name__ == "__main__":
    main()
