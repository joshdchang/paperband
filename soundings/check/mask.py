"""Who is standing in front of the singer? Each stem's level between 500 Hz and 4 kHz against the voice, dB, while she sings. soundings mask chorus chorus3"""
import sys

import numpy as np
from scipy.signal import butter, sosfilt

from song.mix import DESK as d
from song.score import SCORE as s

d.build()
sos = butter(2, [500, 4000], fs=48000, btype="bandpass", output="sos")
for name in sys.argv[1:]:
    a, z = (round(t * 48000) for t in s.edges(name))
    lead = (sosfilt(sos, d.x["lead"][a:z], axis=0) ** 2).mean(1)
    on = np.convolve(lead, np.ones(4800) / 4800, "same") > np.percentile(lead, 95) * .02
    v = 10 * np.log10(lead[on].mean())
    got = {k: 10 * np.log10((sosfilt(sos, x[a:z], axis=0) ** 2).mean(1)[on].mean() + 1e-12) - v for k, x in d.x.items() if k != "lead"}
    print(name, " ".join(f"{k} {g:+.0f}" for k, g in sorted(got.items(), key=lambda q: -q[1]) if g > -30))
