"""The exact files a person will play: too loud, holes, clicks, start and end. paperband last file ..."""
import subprocess
import sys

import numpy as np
import soundfile as sf

from song.score import SCORE as s
from .. import BUILD


def whose(t):
    """The player with the sharpest edge at that moment. Read from the stems as recorded, so a player turned right down in the mix can be named wrongly."""
    start = max(0, int((t - .004) * 48000))
    best = (0, "?")
    for p in (BUILD / "parts").glob("*.wav"):
        with sf.SoundFile(p) as f:
            # Old takes can share this folder with a longer version of the score.
            if f.frames != s.N or start >= f.frames:
                continue
            f.seek(start)
            best = max(best, (np.abs(np.diff(f.read(960, always_2d=True).mean(1), 2)).max(initial=0), p.stem))
    return best[1]


for p in sys.argv[1:]:
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ar", "48000", "-ac", "2", "-f", "f32le", "-"], capture_output=True, timeout=60).stdout, "f4").reshape(-1, 2)
    n = 4800
    r = 10 * np.log10((x[: len(x) // n * n].reshape(-1, n * 2) ** 2).mean(1) + 1e-14)
    first = int(s.lead * 10) + 2
    inside = r[first: int(s.at(s.total) * 10)]
    d = np.abs(np.diff(x.mean(1), 2))
    top = d[: len(d) // 480 * 480].reshape(-1, 480)
    edge = top.max(1) / (np.median(top, 1) + 1e-6)
    print(f"{p.split('/')[-1]}: {len(x) / 48000:.1f} s, peak {20 * np.log10(np.abs(x).max() + 1e-9):.2f} dBFS, {(np.abs(x) >= 1).sum()} samples over full scale, offset {x.mean():.5f}, ends at {r[-1]:.0f} dB")
    print(f"   quietest moment inside {inside.min():.0f} dB at {(first + inside.argmin()) / 10:.1f} s (a stop you wrote, or a hole?)")
    print("   sharpest edges at", ", ".join(f"{i / 100:.2f} s {whose(i / 100)} ({edge[i]:.0f}x)" for i in np.argsort(-edge)[:6]), "(each should be a drum, a pick or a stop)")
