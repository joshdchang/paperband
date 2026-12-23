"""The room it happens in, made here from nothing: the belt's motor, the cases knocking, the buzz of the machine, and his alarm clock, which stops.   python sound.py -> out/sound.wav"""
import numpy as np, film
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; N = int(film.END / 24 * SR); t = np.arange(N) / SR; g = np.random.default_rng(4); f = t * 24
bp = lambda x, lo, hi, o=2: sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
lp = lambda x, hi, o=2: sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x)
# how fast the belt goes: his way in, her way in, and every run
F = np.arange(0, film.END, .25); him = np.array([film.where("him", q) for q in F]); her = np.array([film.where("her", q) for q in F]); on = lambda x: np.abs(np.gradient(x, F))
v = np.interp(f, F, np.maximum(on(him), np.where(F < 110, .8 * on(her) * (F > 62), 0))); v = lp(v, 6); v = np.clip(v / .045, 0, 1.3)
ph = 2 * np.pi * np.cumsum(38 + 30 * np.clip(v, 0, 1)) / SR; motor = (np.sin(ph) + .5 * np.sin(2 * ph + .4) + .32 * np.sin(3.01 * ph) + .16 * np.sin(5.02 * ph)) * .30; rub = bp(g.standard_normal(N), 180, 1500) * .55 + bp(g.standard_normal(N), 60, 180) * .9; click = np.zeros(N); pos = np.cumsum(v) / SR * 9.; k = np.nonzero(np.diff(np.floor(pos)) > 0)[0]
for i in k: n = min(900, N - i); click[i:i + n] += g.uniform(.5, 1) * np.exp(-np.arange(n) / 160.) * g.standard_normal(n)
L = (motor + rub * (.75 + .25 * np.sin(ph / 3))) * np.clip(v, 0, 1) ** .8 * .34 + bp(click, 300, 2400) * .22
def hit(at, big, low=62., wood=1.):
    """A full case against another: weight first, then everything in it"""
    i = int(at / 24 * SR); n = min(int(.9 * SR), N - i); x = np.arange(n) / SR; y = np.sin(2 * np.pi * (low * x + 9 * (1 - np.exp(-x * 26)) / 26 * 2)) * np.exp(-x * 13) * .9 + bp(g.standard_normal(n), 120, 700) * np.exp(-x * 30) * 1.5 * wood
    for _ in range(9): j = int(g.uniform(.01, .30) * SR); m = n - j; f0 = g.choice([1870., 2630., 3420., 4710., 5230.]) * g.uniform(.94, 1.06); y[j:] += g.uniform(.02, .07) * np.sin(2 * np.pi * f0 * np.arange(m) / SR) * np.exp(-np.arange(m) / SR * g.uniform(18, 55))
    L[i:i + n] += y * big * .5
for at, big in ((44, .55), (106, 1.), (237, .35), (298, .6), (385, .3), (426, .65), (537, .3), (580, .5), (717, .3)): hit(at, big)
# the sleeve: cloth over cloth
i, j = int(film.REACH / 24 * SR), int((film.REACH + 58) / 24 * SR); x = np.linspace(0, 1, j - i); L[i:j] += bp(g.standard_normal(j - i), 1400, 5200) * np.sin(np.pi * x) ** 2 * (.55 + .45 * lp(g.standard_normal(j - i), 14) * 40).clip(0, 1.4) * .050
# the clock, one tick to six frames, near when a case is under us and gone when it is not. It stops at frame 640
near = np.zeros(N)
for n in ("him", "trunk", "small", "half"): near = np.maximum(near, np.interp(f, F, np.exp(-(np.array([film.where(n, q) for q in F]) / .62) ** 2)))
C = np.zeros(N)
for b in range(film.END // 6):
    if b * 6 > 640: break
    i = int(b * 6 / 24 * SR); n = min(2400, N - i); x = np.arange(n) / SR; f0 = 3150. if b % 2 else 2720.; C[i:i + n] += (np.sin(2 * np.pi * f0 * x) * np.exp(-x * 190) + .6 * np.sin(2 * np.pi * f0 * 1.83 * x) * np.exp(-x * 320) + .5 * g.standard_normal(n) * np.exp(-x * 900)) * (1. if b % 2 else .8)
L += C * near * .17
hum = (np.sin(2 * np.pi * 60 * t) * .5 + np.sin(2 * np.pi * 120 * t + .3) * .35 + np.sin(2 * np.pi * 180 * t) * .1) * .0035 + bp(g.standard_normal(N), 90, 420) * .004; L += hum
# the hall
n = int(1.5 * SR); x = np.arange(n) / SR; R = [lp(g.standard_normal(n), 3600) * np.exp(-x * 4.6) * (1 - np.exp(-x * 90)) for _ in range(2)]; S = np.stack([L + .055 * fftconvolve(L, r)[:N] for r in R], 1); S *= np.clip(np.minimum(t / .25, (t[-1] - t) / .9), 0, 1)[:, None]; S = np.tanh(S * 1.1); S *= .70 / np.abs(S).max(); wavfile.write("out/sound.wav", SR, (S * 32767).astype(np.int16))
rms = lambda a, b: 20 * np.log10(np.sqrt((S[int(a / 24 * SR):int(b / 24 * SR)] ** 2).mean()) + 1e-9); print({k: round(float(rms(*k)), 1) for k in ((10, 40), (108, 126), (130, 185), (190, 230), (250, 290), (600, 638), (650, 710), (770, 790))}, "peak", np.abs(S).max().round(2))
