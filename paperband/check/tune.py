"""Is whoever has the lead in tune, and does everybody land together? paperband tune [stem ...]"""
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

from song.score import SCORE as s, TUNE
from .. import BUILD, SR, ledger

rd = lambda n: sf.read(BUILD / f"parts/{n}.wav", dtype="float32", always_2d=True)[0].mean(1)


def cents(x, t, d, want):
    y = x[int(t * SR): int((t + d) * SR)]
    F, f, f0, best = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 18)), np.fft.rfftfreq(1 << 18, 1 / SR), 440 * 2 ** ((want - 69) / 12), []
    for k in (1, 2, 3):
        i = np.flatnonzero((f > k * f0 * .955) & (f < k * f0 * 1.047))
        i = i[np.argmax(F[i])]
        best.append((F[i], 1200 * np.log2(f[i] / k / f0)))
    return max(best)[1]


def lands(x, t):
    """ms from t to where NEW high end arrives: a pick or a stick, not the last note still ringing. None if nothing does."""
    y = sosfilt(HIGH, x[max(0, int((t - .08) * SR)): int((t + .07) * SR)])
    if len(y) < .14 * SR:
        return None
    e = np.log(np.sqrt((y[: len(y) // 96 * 96].reshape(-1, 96) ** 2).mean(1)) + 1e-5)
    r = e[3:] - e[:-3]
    r[:18] = -9
    return ((np.argmax(r) + 2) * 96 / SR - .08) * 1000 if r.max() > .7 else None


HIGH = butter(2, 1200, btype="highpass", fs=SR, output="sos")
sung = [(t, p, d) for _, r in TUNE for t, p, d, *_ in r] or [(t, p, d) for who, t, p, d in ledger.read() if who == "lead"]  # nobody sings: an instrument has the lead
if sung and (BUILD / "parts/lead.wav").exists():
    v = rd("lead")
    c = [cents(v, t + .1, min(d - .14, .4), p) for t, p, d in sung if d > .34]
    if c:
        print(f"{'voice' if TUNE else 'lead'}: {len(c)} held notes, middle one {np.median(c):+.0f} cents off, nine in ten within {np.percentile(np.abs(c), 90):.0f}")
bars = [b for b in range(s.total)]
for n in sys.argv[1:] or [k for k in ("kick", "bass") if (BUILD / f"parts/{k}.wav").exists()]:
    x = rd(n)
    for what, when in (("first beat of the bar", [s.at(b) for b in bars]), ("beats 2 and 4" if s.meter(0) == 4 else "the other beats", [s.at(b, q) for b in bars for q in (range(1, 4, 2) if s.meter(b) == 4 else range(1, s.meter(b)))])):
        o = [q for t in when if (q := lands(x, t)) is not None]
        if len(o) > 3:
            print(f"{n:9s} {what}: {np.median(o):+.0f} ms, spread {np.std(o):.0f} ({len(o)} heard)" + ("  <- too wide to be feel: other notes live near these beats, or some are late. Look before fixing" if np.std(o) > 15 else ""))
