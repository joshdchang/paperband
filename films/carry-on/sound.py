"""The room it happens in, made here from nothing: belts, knocks, ducks, cloth, shoes, and his alarm clock, which stops and starts again. Not music.   python sound.py -> out/sound.wav
Before they touch it is as narrow as the picture is grey, a small loudspeaker in one place; when the colour comes the sound opens out with it."""
import numpy as np, story as s
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d as gf
SR = 48000; N = int(s.END / 24 * SR); t = np.arange(N) / SR; f = t * 24; g = np.random.default_rng(4); F = np.arange(0, s.END, .5)
bp = lambda x, lo, hi, o=2: sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
lp = lambda x, hi, o=2: sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x)
nz = lambda n: g.standard_normal(int(n)); curve = lambda fn: np.interp(f, F, np.array([float(fn(q)) for q in F]))
D, W, C = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2))  # belts and knocks; what they wear; the clock
def put(L, at, y, gain=1., pan=0.):
    """at in pictures; pan -1 left to 1 right"""
    i = int(at / 24 * SR); n = min(len(y), N - i)
    if n > 0 and i >= 0: L[i:i + n, 0] += y[:n] * gain * np.cos((pan + 1) * np.pi / 4) * 1.2; L[i:i + n, 1] += y[:n] * gain * np.sin((pan + 1) * np.pi / 4) * 1.2
# ---- how fast each belt goes
speed = lambda fn: lp(np.clip(np.interp(f, F, np.abs(np.gradient(np.array([fn(q) for q in F]), F))) / .055, 0, 1.3), 6)
v1 = np.maximum(speed(lambda q: s.where("him", min(q, 440))[0]), speed(lambda q: s.where("beach", q)[0])); v2 = .8 * speed(lambda q: s.where("her", min(q, 440))[0]) * (f > s.HER[0] - 2) * (f < 440); v3 = .7 * speed(lambda q: s.where("child", min(q, s.PART[1] + 20))[1]) * (f > s.PART[0]) * (f < s.PART[1] + 20); far = curve(lambda q: s.where("last", q)[1] if q > s.GO[0] else 0); v4 = np.clip(np.interp(f, [s.GO[0], s.GO[0] + 60, s.END], [0, 1, 1]), 0, 1)
def belt(v, base, rate, seed):
    ph = 2 * np.pi * np.cumsum(base + base * .8 * np.clip(v, 0, 1)) / SR; m = (np.sin(ph) + .5 * np.sin(2 * ph + .4) + .32 * np.sin(3.01 * ph) + .16 * np.sin(5.02 * ph)) * .28; rub = bp(nz(N), 180, 1500) * .55 + bp(nz(N), 60, 180) * .9; k = np.zeros(N); p = np.cumsum(v) / SR * rate
    for i in np.nonzero(np.diff(np.floor(p)) > 0)[0]: n = min(900, N - i); k[i:i + n] += g.uniform(.5, 1) * np.exp(-np.arange(n) / 160.) * nz(n)
    return (m + rub * (.75 + .25 * np.sin(ph / 3))) * np.clip(v, 0, 1) ** .8 * .21 + bp(k, 300, 2400) * .15
for v, b, r, pan in ((np.maximum(v1, v2), 38, 9., 0.), (v3, 47, 10., .45)): y = belt(v, b, r, 0); D[:, 0] += y * (1 - .5 * pan); D[:, 1] += y * (1 + .3 * pan)
y = belt(v4, 34, 7., 1); near = 1 / (1 + far / 3.5); y = lp(y, 900) * (1 - near) * .6 + y * near; D += (y * near ** .8 * .8)[:, None]
# ---- knocks: weight first, then everything in it
def knock(low=62., wood=1.):
    n = int(.9 * SR); x = np.arange(n) / SR; y = np.sin(2 * np.pi * (low * x + 9 * (1 - np.exp(-x * 26)) / 26 * 2)) * np.exp(-x * 13) * .9 + bp(nz(n), 120, 700) * np.exp(-x * 30) * 1.5 * wood
    for _ in range(9): j = int(g.uniform(.01, .30) * SR); m = n - j; f0 = g.choice([1870., 2630., 3420., 4710., 5230.]) * g.uniform(.94, 1.06); y[j:] += g.uniform(.02, .07) * np.sin(2 * np.pi * f0 * np.arange(m) / SR) * np.exp(-np.arange(m) / SR * g.uniform(18, 55))
    return y
for a, b in s.FIRST + s.THEN:
    if a > 0: put(D, a + 1, knock(), .16)
    put(D, b, knock(g.uniform(56, 70)), .30)
put(D, s.HER[1], knock(58), .52, .15); put(D, s.PART[0], knock(74), .14, .5); put(D, s.GO[0] + 2, knock(52), .2)
# the cello answers when it is knocked: its open strings
x = np.arange(int(4.2 * SR)) / SR
for at, k in ((s.FIRST[0][1], 1.), (s.FIRST[1][0] + 1, .45)): put(D, at + 1, sum(a * sum(np.sin(2 * np.pi * h * n * x * (1 + 2e-4 * n * n) + n) / n ** 1.5 for n in range(1, 8)) * np.exp(-x * d) for h, a, d in ((65.4, 1., 1.3), (98., .9, 1.5), (146.8, .7, 1.8), (220., .5, 2.2))) * (1 - np.exp(-x * 60)), .050 * k)
# sixty ducks, a few of them with something to say
for i in range(9):
    n = int(g.uniform(.05, .13) * SR); u = np.arange(n) / n; f0 = g.uniform(900, 1700); ph = 2 * np.pi * np.cumsum(f0 * (1 + .55 * np.sin(np.pi * u) - .25 * u)) / SR; y = (np.sin(ph) + .6 * np.sin(2 * ph) + .35 * np.sin(3 * ph)) * np.sin(np.pi * u) ** .7 * (1 + .25 * nz(n)); put(D, s.FIRST[1][1] + 1 + abs(g.normal(0, 7)), y, g.uniform(.012, .045), g.uniform(-.4, .4))
# ---- cloth
def rustle(n, a=1400, b=5200): x = np.linspace(0, 1, int(n)); return bp(nz(n), a, b) * np.sin(np.pi * x) ** 2 * (.55 + .45 * lp(nz(n), 14) * 40).clip(0, 1.4)
put(W, s.REACH, rustle(58 / 24 * SR), .075); put(W, s.DROP + 6, rustle(34 / 24 * SR, 900, 3400), .055, -.05); put(W, s.LAST, rustle(58 / 24 * SR), .075)
# ---- what they do when they dance: every shoe that comes down, and the skirt
h, w = np.load("out/worn/01_his.npz"), np.load("out/worn/01_hers.npz"); Sk = w["dress"][:, -256 * 30:]; sk = gf(np.linalg.norm(np.gradient(Sk, axis=0), axis=2).mean(1), 1.5); mid = gf((h["P"][:, 0] + w["P"][:, 0]) / 2, 16, axis=0)
def at_k(q):
    n = s.shot(q)
    if n == "rise": u = q - s.RISE - 44; return s.DANCE[n][0] + (0 if u < 0 else u * u / 48 if u < 24 else u - 12)
    if n == "away": u = q - s.WAKE - 8; return s.DANCE[n][0] + s.DANCE[n][1] * (0 if u < 0 else u * u / 96 if u < 48 else u - 24)
    return s.moment(n, q, dict(round=s.ROUND, close=s.CLOSE, above=s.ABOVE, home=s.HOME)[n]) if n != "belt" else np.nan
def there(q): n = s.shot(q); return s.ease(44, 78, q - s.RISE) if n == "rise" else 1 - s.ease(16, 48, q - s.HOME) if n == "home" else s.ease(6, 44, q - s.WAKE) / (1 + s.where("last", q)[1] / 3.) if n == "away" else 0. if n == "belt" else 1.
Q = np.arange(s.END); K = np.array([at_k(q) for q in Q]); A = np.array([there(q) for q in Q]); rate = np.r_[0, np.diff(K)]; rate = np.where((rate < 0) | (rate > 1.2) | np.isnan(rate), 0, rate); swish = np.where(np.isnan(K), 0, np.interp(np.nan_to_num(K), np.arange(len(sk)), sk)) * rate; swish = np.interp(f, Q, gf(swish * A, 1.)); swish = (swish / .030).clip(0, 1.6) ** 1.5; air = bp(nz(N), 700, 2600) * .8 + bp(nz(N), 2600, 7000) * .5; pan = np.interp(f, Q, np.where(np.isnan(K), 0, np.interp(np.nan_to_num(K), np.arange(len(mid)), gf(w["P"][:, 0, 0] - mid[:, 0], 6)))); W[:, 0] += air * swish * .017 * (1 - .5 * pan.clip(-1, 1)); W[:, 1] += air * swish * .017 * (1 + .5 * pan.clip(-1, 1))
steps = 0
for d, who in ((h, "his"), (w, "hers")):
    J = [str(q) for q in d["names"]]
    for side in ("LeftToeBase", "RightToeBase"):
        P = gf(d["P"][:, J.index(side)].astype(float), 1., axis=0); v = np.linalg.norm(np.gradient(P, axis=0), axis=1) * 24; slow = v < .32; down = np.nonzero(slow[1:] & ~slow[:-1])[0] + 1
        down = [k for i, k in enumerate(down) if v[max(0, k - 14):k].max() > .75 and (i == 0 or k - down[i - 1] > 5)]
        for k in down:
            for i in np.nonzero((K[:-1] <= k) & (K[1:] > k) & (K[1:] - K[:-1] < 1.3))[0]:
                hard = min(1.4, v[max(0, k - 12):k].max() / 1.6) * A[i]; x = np.arange(int(.22 * SR)) / SR; steps += hard > .05
                y = (np.sin(2 * np.pi * (96 * x + 2.2 * (1 - np.exp(-x * 60)))) * np.exp(-x * 30) * .9 + bp(nz(len(x)), 500, 2200) * np.exp(-x * 85) * 1.3) if who == "his" else (np.sin(2 * np.pi * 240 * x) * np.exp(-x * 60) * .35 + bp(nz(len(x)), 1700, 5200) * np.exp(-x * 150) * 1.6 + .25 * np.sin(2 * np.pi * 2350 * x) * np.exp(-x * 170)); put(W, i, y, .15 * hard, float(np.clip((P[k, 0] - mid[k, 0]) * .8, -.8, .8)))
# ---- the clock: a tick every six pictures, near when a case is under us, softer while they dance
near = np.zeros(len(F))
for n in ("him", "beach", "house", "small", "school", "pair", "old", "alone", "last"): near = np.maximum(near, np.array([np.exp(-(s.where(n, q)[0] / .62) ** 2) / (1 + s.where(n, q)[1] / 3.) if (s.seen(n, q) or (n == "last" and q >= s.WAKE)) else 0 for q in F]))
near = np.maximum(gf(near, 4), np.array([.38 * (s.RISE <= q < s.YEARS) for q in F])); near = gf(near, 6)
for b in range(s.END // 6):
    q = b * 6
    if s.STOP < q < s.AGAIN: continue
    x = np.arange(2400) / SR; f0 = 3150. if b % 2 else 2720.; put(C, q, (np.sin(2 * np.pi * f0 * x) * np.exp(-x * 190) + .6 * np.sin(2 * np.pi * f0 * 1.83 * x) * np.exp(-x * 320) + .5 * nz(2400) * np.exp(-x * 900)) * (1. if b % 2 else .8), .17 * float(np.interp(q, F, near)) * (.65 if s.RISE <= q < s.YEARS else 1.))
# ---- the hall, and how open it all is
hum = (np.sin(2 * np.pi * 60 * t) * .5 + np.sin(2 * np.pi * 120 * t + .3) * .35 + np.sin(2 * np.pi * 180 * t) * .1) * .0035 + bp(nz(N), 90, 420) * .004; calm = 1 - .6 * np.interp(f, [s.RISE, s.RISE + 60, s.HOME + 20, s.YEARS], [0, 1, 1, 0]); L = D + W + C + (hum * calm)[:, None]
def hall(sec, bright): n = int(sec * SR); x = np.arange(n) / SR; return np.stack([lp(nz(n), bright) * np.exp(-x * 6.9 / sec) * (1 - np.exp(-x * 90)) for _ in (0, 1)], 1)
wet = lambda L, R: np.stack([fftconvolve(L[:, i], R[:, i])[:N] for i in (0, 1)], 1)
S = L + W * .6 + .030 * wet(L, hall(1.5, 3600)) + .016 * wet(1.6 * W + C, hall(2.6, 5200))
def openness(q): c = s.colour(q); return 1. if c is None else float(np.clip(c[2] / .95, 0, 1))
o = lp(curve(openness), 4).clip(0, 1)[:, None]; m = S.mean(1); narrow = bp(m, 170, 2600, 2)[:, None] * 2.4; S = S * o + narrow * (1 - o)
S *= np.clip(np.minimum(t / .25, (t[-1] - t) / 1.6), 0, 1)[:, None]; S = np.tanh(S * 1.1); S *= .70 / np.abs(S).max(); wavfile.write("out/sound.wav", SR, (S * 32767).astype(np.int16))
rms = lambda a, b: round(float(20 * np.log10(np.sqrt((S[int(a / 24 * SR):int(b / 24 * SR)] ** 2).mean()) + 1e-9)), 1); part = lambda L: round(float(20 * np.log10(np.sqrt((L[int(640 / 24 * SR):int(1000 / 24 * SR)] ** 2).mean()) + 1e-9)), 1); print("while they dance: belts", part(D), "clothes and shoes", part(W), "clock", part(C), "| skirt alone", part((air * swish * .017)[:, None]))
print("steps", steps, "peak", np.abs(S).max().round(2), {n: rms(a, b) for n, a, b in (("cello", 42, 100), ("ducks", 142, 180), ("she arrives", 280, 300), ("sleeve", 308, 360), ("rise", 520, 640), ("round", 640, 820), ("close", 820, 910), ("above", 910, 1010), ("years", 1104, 1300), ("old", 1462, 1530), ("clock stopped", 1645, 1695), ("sleeve again", 1790, 1840), ("away", 1960, 2100), ("end", 2220, 2290))})
