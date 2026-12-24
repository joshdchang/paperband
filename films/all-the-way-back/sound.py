"""The beach, and nothing else: the sea, which comes in when the drawn water does and is small and close by when we are small; wind; crickets in the night; swallows at both ends of the day; and a tail on wet sand, faintly at the
beginning, when nobody can know what it is, and plainly at the end.   ../../.venv/bin/python sound.py  -> out/sound.wav"""
import numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import butter, sosfilt, resample_poly
R = Path(__file__).resolve().parents[2]; SR = 48000; END = 120.; N = int(END * SR); T = np.arange(N) / SR; OUT = np.zeros((N, 2)); q = np.random.default_rng(3); db = lambda x: 10 ** (np.asarray(x) / 20)
def load(p, a=0., b=None): x, sr = sf.read(next(R.glob(p)), always_2d=True); x = x.mean(1); x = resample_poly(x, SR, sr) if sr != SR else x; x = x[int(a * SR):int(b * SR) if b else None]; return x / (np.sqrt((x ** 2).mean()) + 1e-9) * .1
def band(x, lo=None, hi=None):
    if lo: x = sosfilt(butter(2, lo, "high", fs=SR, output="sos"), x)
    if hi: x = sosfilt(butter(2, hi, "low", fs=SR, output="sos"), x)
    return x
def loop(x, n, k=SR):
    k = min(k, len(x) // 3); u = np.sqrt(np.linspace(0, 1, k)); y = x
    while len(y) < n: y = np.r_[y[:-k], y[-k:] * u[::-1] + x[:k] * u, x[k:]]
    return y[:n]
def lay(x, g=0., pan=0., at=0.): i = int(at * SR); x = x[:N - i]; g = db(g[i:i + len(x)] if np.ndim(g) else g); a = ((pan[i:i + len(x)] if np.ndim(pan) else pan) + 1) * np.pi / 4; OUT[i:i + len(x), 0] += x * g * np.cos(a); OUT[i:i + len(x), 1] += x * g * np.sin(a)
key = lambda *p: np.interp(T, [a for a, _ in p], [b for _, b in p])
small = key((0, 0), (16, 0), (52, 1), (61, 1), (94, 0), (120, 0)); swell = .5 - .5 * np.sin(.55 * T); wash = .5 - .5 * np.sin(.55 * T - .5)  # the water in draw.py is nearest when sin(.55 t) is lowest, and hisses as it goes back
sea = load("songs/never-came-down/found/578524.*"); a, b = loop(sea, N), loop(np.roll(sea, len(sea) // 2), N)
lay(band(a, 60, 1400), -7 - 8 * small + 7 * swell, -.35); lay(band(b, 60, 1400), -7 - 8 * small + 7 * swell, .35)
hiss = loop(resample_poly(sea, 2, 3), N); lay(band(hiss, 1400, 7000), -19 + 9 * wash - 4 * small, .15 * np.sin(T * .2)); lap = loop(resample_poly(sea, 3, 5), N); lay(band(lap, 500, 5000), -40 + 24 * small + 7 * wash, -.2)
lay(band(loop(load("songs/everybody-waves-at-trains/found/steadywind.*", 1, 14), N), 110, 1600), -21 + 2.5 * np.sin(T * .37) + 2 * np.sin(T * .9 + 1) - 5 * small)
night = key((0, -80), (30, -60), (42, -31), (52, -27), (62, -27), (74, -34), (86, -70), (120, -80)); lay(band(loop(load("banks/field/1020.*"), N), 1500, 9000), night, -.6); lay(band(loop(load("banks/field/0425.*"), N), 1200, 8000), night - 4, .55)
birds = band(loop(load("banks/field/1015.*"), N), 1200, 9000); lay(birds, key((0, -34), (14, -40), (26, -80), (80, -80), (94, -36), (106, -31), (120, -32)), key((0, .5), (62, -.5), (120, .3)))
def thump(g, pan, at):
    n = int(.32 * SR); s = np.arange(n) / SR; x = np.sin(2 * np.pi * np.cumsum(62 + 45 * np.exp(-s / .02)) / SR) * np.exp(-s / .055) * .30 + band(q.standard_normal(n), 220, 1500) * np.exp(-s / .028) * .20 + band(q.standard_normal(n), 1500, 6000) * np.exp(-np.maximum(s - .012, 0) / .05) * (s > .012) * .03; lay(x * np.minimum(1, s / .002), g + q.normal(0, 1.2), pan, at)
for k in range(400):  # each time the tail comes down
    t = (np.pi / 2 + np.pi * k) / 9.
    if t > END - .5: break
    if t < 6.5: thump(float(np.interp(t, [0, 1, 4, 6.5], [-30, -24, -25, -40])), -.85, t)
    if t > 97: thump(float(np.interp(t, [97, 103, 109, 120], [-34, -21, -17, -14])) - (1.5 if k % 2 else 0), float(np.interp(t, [97, 106], [.7, -.25])), t)
OUT *= (np.minimum(1, T / 1.2) * np.minimum(1, (END - T) / 2.5))[:, None]; import pyloudnorm as pl; m = pl.Meter(SR); x = OUT * db(-22 - m.integrated_loudness(OUT)); x = np.tanh(x / .9) * .9; sf.write(Path(__file__).parent / "out/sound.wav", x, SR, subtype="PCM_24")
lev = [round(20 * np.log10(np.sqrt((x[int(i * SR):int((i + 6) * SR)] ** 2).mean()) + 1e-9), 1) for i in range(0, 108, 6)]; print("loudness", round(m.integrated_loudness(x), 1), "peak", round(float(np.abs(x).max()), 2), "every 6 s:", lev)
