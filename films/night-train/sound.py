"""What it sounds like in there: real carriages, rails, a bridge, a clock, birds. Everything recorded except the pop, which is made. Timed by the picture.   ../../.venv/bin/python sound.py -> out/sound.wav"""
import numpy as np, soundfile as sf
from pathlib import Path
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
SR = 48000; END = 79.5; N = int(END * SR); T = np.arange(N) / SR; R = Path(__file__).resolve().parents[2]; OUT = np.zeros((N, 2)); q = np.random.default_rng(3)
BANK = [R / "songs/everybody-waves-at-trains/found", R / "banks/field", R / "banks/trains", R / "songs/before-the-lights-come-on/found"]; db = lambda x: 10 ** (x / 20)
def load(n, a=0., b=None):
    f = next(g for d in BANK for g in d.glob(n + ".*")); x, sr = sf.read(f, always_2d=True); x = x.mean(1); x = resample_poly(x, SR, sr) if sr != SR else x; x = x[int(a * SR):int(b * SR) if b else None]; return x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * .1  # -20 dB on average
def band(x, lo=None, hi=None, n=2):
    if lo: x = sosfilt(butter(n, lo, "high", fs=SR, output="sos"), x)
    if hi: x = sosfilt(butter(n, hi, "low", fs=SR, output="sos"), x)
    return x
def loop(x, secs, x_=1.2):
    """as long as it has to be, joined to itself over x_ seconds"""
    n, k = int(secs * SR), int(x_ * SR); u = np.sqrt(np.linspace(0, 1, k)); y = x.copy()
    while len(y) < n: y = np.r_[y[:-k], y[-k:] * u[::-1] + x[:k] * u, x[k:]]
    return y[:n]
def even(x, secs=.25): e = np.sqrt(np.maximum(uniform_filter1d(x ** 2, int(secs * SR), mode='constant'), 0)); return x / np.maximum(e, .02) * .1  # a recording held at one loudness
line = lambda *p: np.interp(T, [a for a, _ in p], [db(b) if b > -90 else 0. for _, b in p])  # seconds, decibels
def lay(x, at=0., g=0., pan=0., env=None):
    i = int(at * SR); x = x[:N - i] * db(g); e = env[i:i + len(x)] if env is not None else 1.; p = np.broadcast_to(pan, T.shape)[i:i + len(x)] if np.ndim(pan) else pan; a = (np.asarray(p) + 1) * np.pi / 4; OUT[i:i + len(x), 0] += x * e * np.cos(a) * 1.414; OUT[i:i + len(x), 1] += x * e * np.sin(a) * 1.414
def room(x, secs, hi=3000, wet=.5): n = int(secs * SR); h = band(q.standard_normal(n) * np.exp(-6.9 * np.arange(n) / n), 80, hi); h /= np.sqrt((h ** 2).sum()); return np.r_[x, np.zeros(n)] * (1 - wet) + np.r_[fftconvolve(x, h), 0][:len(x) + n] * wet
def fades(x, a, b): n, m = int(a * SR), int(b * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x


# the carriage: two recordings of being inside one, a different one at each ear, dull, under everything but the kitchen and the morning
bed = line((0, -90), (.6, -9), (7, -7), (33, -7), (35.5, -20), (36.6, -34), (39.8, -34), (41.5, -12), (42, -7), (58.5, -8), (66, -13), (71, -26), (73.4, -90)); lay(band(loop(load("pullman", 4, 90), END), 45, 1700), pan=-.55, g=-3, env=bed); lay(band(loop(load("interior", 1, 22), END), 45, 1900), pan=.55, g=-5, env=bed)
# rail joints: two wheels, then two more, on every cut
src = load("clicking"); e = np.convolve(np.abs(band(src, 300, 5000)), np.ones(480) / 480, "same"); hits = []
for i in np.argsort(-e):
    if all(abs(i - j) > .11 * SR for j in hits) and .1 * SR < i < len(src) - .2 * SR: hits.append(int(i))
    if len(hits) == 8: break
hits = [fades(src[i - int(.022 * SR):i + int(.10 * SR)], .008, .06) for i in hits]; hits = [h / np.abs(h).max() * .30 for h in hits]
def joint(t, g, lo=90, hi=2600, wet=0., secs=.5, pan=0.):
    for k, a in enumerate((0., .17, .52, .69)): h = band(hits[int(q.integers(8))], lo, hi); h = room(h, secs, 2200, wet) if wet else h; lay(h, t + a, g - (0, 2, 5, 7)[k] + q.normal(0, .8), pan + .2 * (k > 1))
for n in range(1, 22): joint(n * 1.5, -13 + (3 if 25.4 < n * 1.5 < 33 else 0) - (2 if 16 < n * 1.5 < 25 else 0), wet=.5 if 25.4 < n * 1.5 < 33 else .12, secs=1.1 if 25.4 < n * 1.5 < 33 else .4)
for t, g in ((33., -13), (34.75, -17), (40.4, -19), (41.35, -15)): joint(t, g, wet=.15)
for n in range(28, 33): joint(n * 1.5, -15, 120, 2000, .6, 1.6)
for n in range(33, 39): joint(n * 1.5, -14, wet=.12)
for n in range(39, 48): joint(n * 1.5, -14 - 1.9 * (n - 39), hi=2400 - 200 * (n - 39), wet=.15)
# the lights
for t, g in ((1.0, -8), (1.25, -12), (1.42, -9)): x = load("toggle"); i = np.argmax(np.abs(x)); lay(fades(x[max(0, i - 200):i + 5000], .001, .05) / np.abs(x).max() * .3, t, g, -.3)
# the wires sing, and something a long way off calls in the woods
lay(band(loop(load("tonewind", 5, 40), 6), 180, 2400), 12.2, 0, .3, line((12.4, -90), (13.6, -13), (15.6, -13), (17.2, -90)))
lay(room(band(load("846266"), 120, 1500), 3.2, 1400, .75), 18.1, -23, .55)
# the bridge: hollow, and a girder goes past every 1.4 seconds
lay(band(loop(load("railsin", 1, 30), 9), 70, 420), 25.2, 0, 0., line((25.2, -90), (25.6, -12), (32.4, -12), (33.6, -90)))
w = load("steadywind", 1, 15)
for k in range(6): n = int(.75 * SR); u = np.linspace(-1, 1, n); x = band(w[k * SR:k * SR + n], 150, 1500) * np.exp(-(u / .30) ** 2); lay(x, 25.5 + 1.4 * k - .375, -3, np.interp(T, [25.5 + 1.4 * k - .35, 25.5 + 1.4 * k + .35], [.8, -.8]))
# a signal, brakes, and then you can hear his clock
lay(fades(band(load("brake", .3, 4.4), 500, 3800), .8, 1.6), 33.4, -24, .15, line((33.4, -90), (34.2, 0), (36.2, -6), (37.2, -90)))
c = load("1567"); lay(room(band(loop(c, 9), 120, 5000), .7, 3500, .35), 34.5, -7, .1, line((34.9, -90), (36.4, -7), (39.9, -7), (41.2, -90)))
# the tunnel
lay(room(even(band(loop(load("subway", 2, 11), 8.4), 40, 1100)), 1.8, 1000, .6), 41.7, 0, 0., line((41.7, -90), (42.03, -4), (43, -8), (48.6, -8), (49.05, -19), (49.35, -17), (49.5, -6), (50.0, -90)))
lay(even(band(loop(load("railsin", 1, 30), 8.2), 100, 1300)), 41.9, 0, -.2, line((41.9, -90), (42.05, -13), (48.6, -14), (49.05, -24), (49.5, -16), (49.8, -90)))
def pop(big=1.):
    n = int(.16 * SR); t = np.arange(n) / SR; f = 330 + 900 * (1 - np.exp(-t / .012)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .016) + .8 * band(q.standard_normal(n), 700, 5200) * np.exp(-t / .0035) + .5 * np.sin(2 * np.pi * 150 * t) * np.exp(-t / .03) * big; return x / np.abs(x).max()
lay(room(pop(.5), .35, 4000, .12), 45 + 4.15, -11, .1)
# the other train: it comes up on the right, keeps us company, goes ahead
b = band(loop(load("bigpass", 1, 28), 10), 80, 2600); lay(b, 49.35, 0, np.interp(T, [49.4, 52, 55.8, 58.6], [.9, .35, .2, -.7]), line((49.35, -90), (49.55, -3), (51.2, -6), (52.4, -17), (55.6, -17), (57.2, -7), (58.3, -9), (59.4, -90)))
r = load("rollby", 26, 36); lay(band(loop(r, 4.), 150, 3200), 49.4, 0, .6, line((49.4, -90), (49.55, -8), (51.0, -12), (52.6, -90)))
# morning: the rails go quiet as she does, and there were birds all the time
lay(band(loop(load("1015"), 20), 900, 9000), 59, 0, .25, line((59.5, -90), (64, -26), (70, -17), (73.5, -15), (77.58, -14), (77.6, -90))); lay(band(loop(load("prairie", 5, 60), 20), 100, 900), 59, 0, -.2, line((62, -90), (70, -24), (74, -20), (77.58, -20), (77.6, -90)))
lay(room(pop(1.), .5, 5000, .15), 73.5 + 4.10, -7, 0.)

OUT[int(77.6 * SR) + int(.45 * SR):] *= np.exp(-np.arange(N - int(77.6 * SR) - int(.45 * SR)) / (.12 * SR))[:, None]; import pyloudnorm as pl; m = pl.Meter(SR); g = -18. - m.integrated_loudness(OUT); x = OUT * db(g); x = np.tanh(x / .89) * .89 if np.abs(x).max() > .7 else x; sf.write(Path(__file__).parent / "out/sound.wav", x, SR, subtype="PCM_24"); print("loudness", round(m.integrated_loudness(x), 1), "peak", round(20 * np.log10(np.abs(x).max()), 1))
for a in np.arange(0, END, 1.5): s = x[int(a * SR):int((a + 1.5) * SR)]; print(f"{a:5.1f} {20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9):6.1f}", end="  " if (a / 1.5) % 6 != 5 else "\n")
