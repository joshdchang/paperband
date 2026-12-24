"""What it sounds like when he goes by: wind, cloth, the sea a long way down, swallows, and his feet, which are only washing but there is a great deal of it.   ../../.venv/bin/python sound.py SECONDS FOOT@SIDE ... -> out/sound.wav"""
import sys, numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
R = Path(__file__).resolve().parents[2]; SR = 48000; END = float(sys.argv[1]); N = int(END * SR); T = np.arange(N) / SR; OUT = np.zeros((N, 2)); q = np.random.default_rng(5); db = lambda x: 10 ** (x / 20)
def load(p, a=0., b=None): x, sr = sf.read(next(R.glob(p)), always_2d=True); x = x.mean(1); x = resample_poly(x, SR, sr) if sr != SR else x; x = x[int(a * SR):int(b * SR) if b else None]; return x / (np.sqrt((x ** 2).mean()) + 1e-9) * .1
def band(x, lo=None, hi=None):
    if lo: x = sosfilt(butter(2, lo, "high", fs=SR, output="sos"), x)
    if hi: x = sosfilt(butter(2, hi, "low", fs=SR, output="sos"), x)
    return x
def loop(x, n, k=SR // 2):
    u = np.sqrt(np.linspace(0, 1, k)); y = x
    while len(y) < n: y = np.r_[y[:-k], y[-k:] * u[::-1] + x[:k] * u, x[k:]]
    return y[:n]
def lay(x, at=0., g=0., pan=0.): i = int(at * SR); x = x[:N - i] * db(g); p = np.broadcast_to(np.asarray(pan, float), T.shape)[i:i + len(x)] if np.ndim(pan) else pan; a = (np.asarray(p) + 1) * np.pi / 4; OUT[i:i + len(x), 0] += x * np.cos(a) * 1.4; OUT[i:i + len(x), 1] += x * np.sin(a) * 1.4
F = "songs/%s/found/%s.*"; go = np.interp(T, [0, END], [-.6, .6])
lay(band(loop(load(F % ("everybody-waves-at-trains", "steadywind"), 1, 14), N), 90, 2500) * (1 + .35 * np.sin(T * 1.3) + .2 * np.sin(T * 2.9 + 1)), g=-15); lay(band(loop(load(F % ("never-came-down", "578524")), N), 120, 3500), g=-19, pan=-.2); lay(band(loop(load("banks/field/1015.ogg"), N), 1200, 9500), g=-22, pan=.35)
r = load(F % ("a-town-knocks-back", "rustle")); w = load(F % ("look-no-hands", "wings2")); lay(band(loop(r, N), 250, 7000), g=-9, pan=go); lay(band(loop(r[::-1], N), 180, 3000), g=-12, pan=go * .6)
for k in range(int(END * 7)): i = int(q.integers(0, max(1, len(w) - SR // 3))); x = w[i:i + SR // 4] * np.hanning(SR // 4); lay(band(x, 200, 5000), q.uniform(0, END - .3), -9 + q.normal(0, 3), float(np.interp(q.random(), [0, 1], [-.7, .5])))
for a in sys.argv[2:]:  # a foot: a soft enormous thump, and everything he is made of catching up
    t, p = (float(v) for v in a.split("@")); n = int(.9 * SR); s = np.arange(n) / SR; f = 46 + 40 * np.exp(-s / .05); th = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s / .20) * np.minimum(1, s / .006); th += .35 * band(q.standard_normal(n), 60, 420) * np.exp(-s / .09); i = int(np.argmax(np.convolve(np.abs(r), np.ones(4800), "same"))) - 9600 + int(q.integers(-4000, 4000)); c = band(r[max(0, i):max(0, i) + n], 150, 6000); c = c * np.interp(np.arange(len(c)) / SR, [0, .02, .12, .9], [0, 1, .7, 0]); lay(th * .55, t, -3, p * .5); lay(c, t - .03 if t > .03 else t, 1, p)
fade = np.minimum(1, np.minimum(T / .25, (END - T) / .35)); OUT *= fade[:, None]; import pyloudnorm as pl; m = pl.Meter(SR); x = OUT * db(-19 - m.integrated_loudness(OUT)); x = np.tanh(x / .9) * .9; sf.write(Path(__file__).parent / "out/sound.wav", x, SR, subtype="PCM_24"); print("loudness", round(m.integrated_loudness(x), 1), "peak", round(20 * np.log10(np.abs(x).max()), 1))
