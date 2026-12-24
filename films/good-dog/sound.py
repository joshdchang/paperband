"""What it sounds like: every layer in its own stuff. Real recordings (kit.py, found/SOURCES.json, and Paper Band's banks), set on the frames things happen.   ../../.venv/bin/python sound.py -> out/sound.wav
No music, except a record that is on when he comes in, and it does not stay on."""
import os, re, glob, math, functools, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
HERE = os.path.dirname(os.path.abspath(__file__)); BANK = f"{HERE}/../../banks"; SR = 48000; q = np.random.default_rng(11); db = lambda x: 10 ** (x / 20)
SEGS = eval(re.search(r"for name, n in (\(\(.*?\)\)):", open(f"{HERE}/film.py").read()).group(1)); T0 = {}; END = 0
for n, k in SEGS: T0[n] = END; END += k
N = int(END / 24 * SR); NAMES = [n for n, _ in SEGS]; LEN = dict(SEGS); DRY = {n: np.zeros((N + SR * 4, 2)) for n in NAMES}; WET = {n: np.zeros((N + SR * 4, 2)) for n in NAMES}
def filt(x, lo=None, hi=None, n=2):
    if lo: x = sosfilt(butter(n, lo, "high", fs=SR, output="sos"), x, axis=0)
    if hi: x = sosfilt(butter(n, hi, "low", fs=SR, output="sos"), x, axis=0)
    return x
@functools.lru_cache(None)
def wav(p):
    x, sr = sf.read(p, always_2d=True); x = x.mean(1); return resample_poly(x, SR, sr) if sr != SR else x
COUNT = {}
def kit(n, i=None):
    """the next take of it, so the same one is never heard twice running"""
    P = sorted(glob.glob(f"{HERE}/out/kit/{n}_*.wav"), key=lambda p: int(p.rsplit("_", 1)[1][:-4])); COUNT[n] = COUNT.get(n, -1) + 1; return wav(P[(COUNT[n] if i is None else i) % len(P)])
def warp(x, r):
    """played faster or slower: a number, or a curve over its length"""
    if np.isscalar(r): t = np.arange(0, len(x) - 1, r)
    else: r = np.interp(np.linspace(0, 1, 4000), np.linspace(0, 1, len(r)), r); t = [0.]; k = 0; g = np.cumsum(np.repeat(np.interp(np.linspace(0, 1, int(len(x) / r.mean() / 64) + 1), np.linspace(0, 1, 4000), r), 64)); t = g[g < len(x) - 1]
    return np.interp(t, np.arange(len(x)), x)
def fade(x, a=.004, b=.05): x = x.copy(); n = min(len(x) // 2, int(a * SR)); m = min(len(x) // 2, int(b * SR)); x[:n] *= np.linspace(0, 1, n); x[len(x) - m:] *= np.linspace(1, 0, m); return x
def put(act, f, x, g=0., pan=0., rate=1., wet=.2, lo=None, hi=None, secs=None, b=.05, late=0.):
    """a sound, on a frame of an act"""
    if isinstance(x, str): x = kit(*(lambda s: (s[0], int(s[1]) if len(s) > 1 else None))(x.split(":")))
    if not np.isscalar(rate) or rate != 1.: x = warp(x, rate)
    if secs: x = x[:int(secs * SR)]
    if lo or hi: x = filt(x, lo, hi)
    x = fade(x, .001, b) * db(g); i = int(((T0[act] + f) / 24 + late) * SR); a = (np.clip(pan, -1, 1) + 1) * math.pi / 4; x = x[:N + SR * 4 - i]; s = np.c_[x * math.cos(a), x * math.sin(a)] * 1.2; DRY[act][i:i + len(x)] += s * (1 - wet * .5); WET[act][i:i + len(x)] += s * wet
X = lambda x: (x - 5.1) / 5.2  # where something in the picture is, across
def loop(x, secs, k_=.6):
    n, k = int(secs * SR), min(int(k_ * SR), len(x) // 3); u = np.sqrt(np.linspace(0, 1, k)); y = x.copy()
    while len(y) < n: y = np.r_[y[:-k], y[-k:] * u[::-1] + x[:k] * u, x[k:]]
    return y[:n]
def bed(act, x, pts, pan=0., lo=None, hi=None, wet=0.):
    """something that goes on: pts are frames and decibels"""
    a, b = pts[0][0], pts[-1][0]; x = loop(x, (b - a) / 24 + .02); x = filt(x, lo, hi) if lo or hi else x; t = np.arange(len(x)) / SR * 24 + a; e = np.interp(t, [p[0] for p in pts], [db(p[1]) for p in pts]); put(act, a, x * e, 0, pan, wet=wet, b=.02)
noise = lambda s: q.standard_normal(int(s * SR))
def squelch(s=.28, f0=260, f1=900, wob=9.):
    """a thumb in something soft: a wet hole opening and closing"""
    n = int(s * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * np.sin(np.pi * t / s) ** 1.5 * (1 + .25 * np.sin(2 * np.pi * wob * t)); x = noise(s) * .5 + np.sin(2 * np.pi * np.cumsum(f * .5) / SR) * .35; y = np.zeros(n); a = b = 0.; g = f / SR * 2 * np.pi
    for i in range(n): a += g[i] * (x[i] - a * .24 - b); b += g[i] * a; y[i] = a
    e = np.sin(np.pi * np.clip(t / s, 0, 1) ** .6) ** 1.2 * (.65 + .35 * np.sin(2 * np.pi * (14 + 18 * t / s) * t)); y = filt(y * e, 90, 4200); return y / np.abs(y).max() * .7
def bloop(f0=170, up=2.4, s=.16): n = int(s * SR); t = np.arange(n) / SR; f = f0 * (1 + (up - 1) * (t / s) ** 1.6); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (s * .45)) * np.clip(t / .006, 0, 1); return y / np.abs(y).max() * .6
def whoosh(s, f0, f1, f2=None, sharp=1.6):
    n = int(s * SR); t = np.linspace(0, 1, n); f = np.interp(t, [0, .5, 1], [f0, f1, f2 or f0]); x = noise(s); y = np.zeros(n); a = b = 0.; g = 2 * np.sin(np.pi * f / SR)
    for i in range(n): a += g[i] * (x[i] - a * .5 - b); b += g[i] * a; y[i] = a
    y *= np.sin(np.pi * t) ** sharp; return y / np.abs(y).max() * .6
ballb, man = wav(f"{BANK}/dusk/dropball.flac"), wav(f"{BANK}/field/1162.ogg")
BB = [ballb[int(a * SR):int(a * SR) + int(.32 * SR)] for a in (.72, 1.55, 2.28, 2.95, 11.35, 12.27, 13.05, 22.0, 22.87, 23.65)]; BB = [b[max(0, np.argmax(np.abs(b) > np.abs(b).max() * .2) - 60):] / np.abs(b).max() * .7 for b in BB]
def tok(act, f, stuff, g=-6., pan=0., rate=1., wet=.25):
    """his ball, on whatever it has just hit"""
    b = BB[int(q.integers(len(BB)))]; v = q.uniform(.96, 1.05) * rate
    if stuff == "paper": put(act, f, b, g - 1, pan, 1.1 * v, wet); put(act, f, "sheet", g - 9, pan, 1.2, wet)
    if stuff == "wool": put(act, f, b, g - 5, pan, .8 * v, wet, hi=900); put(act, f, "wool", g - 2, pan, 1. * v, wet, hi=2500)
    if stuff == "china": put(act, f, b, g - 5, pan, 1.2 * v, wet); put(act, f, "clink", g - 1, pan, 1.1 * v, wet)
    if stuff == "stone": put(act, f, b, g - 1, pan, 1.05 * v, wet); [put(act, f, "chip", g - 7 - 1.5 * k, pan + q.normal(0, .15), q.uniform(1.1, 1.6), wet, late=.025 + .03 * k + q.uniform(0, .015)) for k in range(5)]
    if stuff == "rock": put(act, f, b, g - 1, pan, .82 * v, .6); put(act, f, "slab", g - 9, pan, 1.5, .6, secs=.4)
    if stuff == "clay": put(act, f, b, g - 6, pan, .7 * v, wet, hi=1200); put(act, f, squelch(.17, 240, 700), g - 3, pan, v, wet)
def dig(act, a, b, per, stuff, g=-12., pan=0., wet=.2, cup=False):
    """both paws, one after the other"""
    for k, f in enumerate(np.arange(a, b, per / 2)):
        p = pan + (.12 if k % 2 else -.12); gg = g + q.normal(0, 1)
        if stuff == "paper": put(act, f, "brush", gg - 2 * (k % 2), p, q.uniform(.8, 1.05) * (1. if k % 2 else .86), wet, secs=.095, b=.05); put(act, f, "dig", gg - 4, p, q.uniform(1.1, 1.4), wet, secs=.11, b=.06)
        if stuff == "wool": put(act, f, "cloth", gg - 2, p, q.uniform(.9, 1.3), wet, secs=.12, b=.06); put(act, f, "wool", gg - 6, p, 1.3, wet, hi=1500, secs=.15)
        if stuff == "china": put(act, f, "dish" if k % 2 else "clink", gg - 2, p, q.uniform(.95, 1.5), wet); put(act, f, "shard", gg - 6, p, q.uniform(1., 1.3), wet, secs=.3)
        if stuff == "stone": [put(act, f, "chip", gg - 3 - j, p + q.normal(0, .1), q.uniform(1., 1.8), wet, late=.022 * j) for j in range(6)]
        if stuff == "rock": put(act, f, "dig", gg, p, .75, .45, secs=.17, b=.08); put(act, f, "crumbs", gg - 11, p, .9, .4, secs=.3)
        if stuff == "clay": put(act, f, squelch(.16, 200, 620), gg, p, q.uniform(.85, 1.2), wet)
        if stuff == "pencil": put(act, f, "scrawl", gg, p, q.uniform(.9, 1.2), 0.)
        if cup and k % 2 == 0: put(act, f, "cup", gg - 5, p, q.uniform(1.5, 1.7), wet, secs=.2)
def pant(act, a, b, g=-19., pan=0., rate=1.15): x = loop(np.r_[kit("pant", 0), kit("pant", 1)], (b - a) / 24, .05); put(act, a, x, g, pan, rate, .12, b=.12)
def lick(act, a, b, g=-9., pan=0., per=12):
    for f in np.arange(a, b, per): put(act, f, "lap", g, pan, .8, .15, secs=.34, b=.1); put(act, f + 1, squelch(.20, 300, 1300), g - 7, pan, 1.2, .1)
def dive(act, f, g=-8., pan=0.): put(act, f, whoosh(.7, 300, 1500, 260), g - 3, pan, 1., .3)
def arrive(act): put(act, 0, whoosh(.75, 1300, 420, 160), -13, 0, 1., .3)  # the camera, coming down

# ---- the garden: paper
bed("garden", kit("garden"), ((0, -17), (40, -18), (228, -21)), lo=500); put("garden", 6, "tweet:0", -21, .5, 1., .3)
for f, x, s, g in ((14, 7.02, "paper", -4), (26, 5.72, "paper", -6), (38, 4.78, "paper", -8), (54, 4.1, "wool", -9), (59, 4.1, "wool", -16)): tok("garden", f, s, g, X(x))
put("garden", 26, "rustle:0", -19, .1, 1.2, secs=.3); put("garden", 38, "rustle:1", -20, 0, 1.2, secs=.3)
bed("garden", kit("rustle", 3), ((56, -40), (62, -21), (80, -15), (86, -17), (104, -26), (112, -40)), .25); pant("garden", 56, 84, -15, .4, 1.25)
for k, f in enumerate(range(56, 84, 4)): put("garden", f, "wool", -14, .7 - .14 * k, 1.3, hi=1800); put("garden", f, "crumple", -21, .7 - .14 * k, 1.3, secs=.15)
put("garden", 57, "yap:0", -11, .6, 1.12); put("garden", 84, "rip:2", -13, .1, .9)
nose = wav(f"{HERE}/../../songs/a-town-knocks-back/found/nose.wav")
for f in (88, 91, 94): put("garden", f, nose[int(.2 * SR):int(.42 * SR)], -9, -.1, 1.5, .1)
pant("garden", 97, 108, -17, 0, 1.2); put("garden", 102, "whine:0", -17, 0, 1.2); [put("garden", f, nose[int(.74 * SR):int(.98 * SR)], -10, -.1, 1.55, .1) for f in (109, 111.5)]
dig("garden", 112, 132, 5, "paper", -12, -.05); dig("garden", 132, 192, 6, "paper", -7, -.05); [put("garden", f, "rip", -12, q.uniform(-.4, .2), q.uniform(1., 1.4), secs=.3) for f in (118, 133, 146, 158, 170, 183)]
for f in np.arange(136, 192, 8): put("garden", f, "crumbs", -23, -.4, 1.4, secs=.3)
put("garden", 193, "whine:2", -14, -.05, 1.25); tok("garden", 198, "wool", -16, -.05)  # it has gone through: listen
put("garden", 204, "rip:2", -5, 0, .8); put("garden", 205, "crumple:2", -9, 0, .8); dive("garden", 206, -5); put("garden", 210, "yap:1", -15, 0, .8, .4, hi=1500)

# ---- the party: wool
g_ = lambda n: sorted(glob.glob(f"{BANK}/band/{n}*"))
def record():
    """what was playing: made to be in the room, not in the film"""
    n = int(50 / 24 * SR) + 400; y = np.zeros(n + SR * 3); add = lambda p, t, g, r=1., s=.5: (lambda x: y.__setitem__(slice(int(t * SR), int(t * SR) + len(x)), y[int(t * SR):int(t * SR) + len(x)] + x))(fade(warp(wav(p), r)[:int(s * SR)], .001, .04) * db(g)); K, H, C, E, G = (g_(v) for v in ("kick_tight/*vl4_rr1", "hat/*open_vl3_rr1", "clap/xtra_claps__clap_stack", "bass_electric/*__e2_vl3_rr", "bass_electric/*__g2_vl3_rr"))
    pk = lambda P: wav(P[0]); nk, nh, nc, ne = (20 * math.log10(.5 / np.abs(pk(P)).max()) for P in (K, H, C, E)); ng = 20 * math.log10(.5 / np.abs(wav(G[0])).max())
    for b in range(4):
        add(K[0], b * .5, nk + 2, 1., .3); add(H[0], b * .5 + .25, nh - 7, 1., .16); b % 2 and add(C[b % len(C)], b * .5, nc - 3, 1., .25)
        for k in range(2): P, m = ((E, ne), (E, ne), (G, ng), (E, ne))[b]; add(P[k % len(P)], b * .5 + k * .25, m - 1 - 2 * k, 1. if k == 0 else 2., .22)
    y = filt(np.tanh(y[:n] * 1.4), 110, 4200); w = 12 * np.sin(np.arange(n) / SR * 2 * np.pi * .55); return y + filt(noise(1)[np.arange(n) % SR] * (q.random(n) < .0009), 800, 6000) * .4
arrive("party"); R_ = record(); put("party", 0, R_, -7, .25, 1., .35, b=.002)
s = R_[-int(.30 * SR):]; put("party", 49.6, s, -5, .25, np.r_[1.6, 3.2, .3, 2.4, .2, .05], .3, b=.02); put("party", 49.6, filt(noise(.32) * np.hanning(int(.32 * SR)), 900, 6000), -20, .25, 1.)  # somebody has knocked the needle
for f, x, g in ((49, 4.3, -4), (60, 5.35, -5), (72, 6.15, -7), (84, 6.6, -9)): tok("party", f, "wool", g, X(x))
bed("party", kit("flames"), ((50, -46), (60, -40), (228, -40)), hi=300)
put("party", 54, "rip:3", -10, -.15, .8); put("party", 58, "ahem:0", -17, .45, 1.05, .25); dig("party", 100, 121, 5, "wool", -8, 0); put("party", 100, "rip:3", -9, 0, .7); put("party", 102, "wool", -2, 0, .7, .3)
put("party", 122, kit("blow", 0), -15, -.5, np.r_[1., .95, .5], .25, secs=.9)  # a party blower gives up
pant("party", 132, 150, -16, .1, 1.1); lick("party", 160, 178, -8, -.25, 9); put("party", 181, kit("blow", 1), -20, .55, np.r_[1.2, 1.25, .7], .25, secs=.4)
put("party", 192, "cloth", -10, 0, 1.2, secs=.5); put("party", 198, "cloth", -8, .1, .9, secs=.6); dig("party", 202, 226, 5, "wool", -8, .2); put("party", 206, "rip:2", -10, .2, .65); dive("party", 206, -5, .2)

# ---- the tea: china
arrive("tea"); [put("tea", f, "tick", -9 if f % 24 == 0 else -13, .1, 1. if f % 24 == 0 else .84, .45) for f in range(0, 210, 12) if not 96 <= f < 120]
put("tea", 10, "cup:0", -13, -.5, 1.7, .4, secs=.3); put("tea", 22, "clink:3", -18, .5, 1.3, .4); [put("tea", f, "clink", -23, -.4, 1.9, .3, secs=.12) for f in (16, 18, 20, 22)]
for f, x, g in ((34, 6.25, -5), (62, 4.75, -8), (76, 6.02, -7)): tok("tea", f, "china", g, X(x), wet=.4)
put("tea", 35, "shard:0", -11, .2, 1.1, .4); put("tea", 48, "cup:3", -4, -.35, 1.5, .4); tok("tea", 48, "china", -7, -.35); put("tea", 50, whoosh(.6, 900, 2600, 1300), -20, -.1); put("tea", 66, "cup:5", -5, 0, 1.55, .4, secs=.4); put("tea", 74, "cup:1", -10, .05, 1.7, .4, secs=.3); put("tea", 79, "cup:2", -14, .05, 1.8, .4, secs=.3); put("tea", 77, "shard:1", -9, .2, 1.2, .4)
put("tea", 88, "ahem:1", -16, .5, 1.12, .35); put("tea", 96, "smash:0", -4, .2, 1.1, .4); dig("tea", 98, 118, 5, "china", -9, .2, .35); put("tea", 108, "smash:1", -9, .2, 1.3, .4, secs=.9); [put("tea", f, "clink", -17, q.uniform(-.1, .5), q.uniform(1.5, 2.2), .4) for f in (119, 122, 124, 128, 131)]
pant("tea", 128, 156, -17, .1, 1.15); [put("tea", f, "clink", -16, .1, 2.3 + .1 * k, .3, secs=.15) for k, f in enumerate((130, 136, 142, 148, 154))]; put("tea", 144, "dish:1", -13, .1, 1.6, .3, secs=.3)
put("tea", 164, "whine:1", -11, .1, .9, .35); put("tea", 172, "cup:4", -4, .05, 1.35, .45); put("tea", 177, "clink:0", -18, .05, 1.5, .4)  # he has put his foot in it
dig("tea", 188, 208, 5, "china", -8, .1, .35, True); put("tea", 190, "smash:2", -4, .1, 1.05, .4, secs=1.2); dive("tea", 194, -6, .1)

# ---- the Romans: stones
def flurry(act, a, b, n, g, pan=0., spread=.4, wet=.45): [put(act, f, "chip", g + q.normal(0, 2.5), pan + q.normal(0, spread), q.uniform(1.2, 2.4), wet, secs=.09) for f in np.sort(q.uniform(a, b, n))]
arrive("romans"); put("romans", 4, "snore:0", -9, .55, .72, .4, b=.25); put("romans", 30, warp(kit("snore", 0), .78)[:int(.75 * SR)], -10, .55, 1., .4, b=.2); flurry("romans", 0, 34, 40, -25, -.45, .1)
for f in (6, 12, 18, 25, 31): put("romans", f, "ahem", -19, -.5, q.uniform(.8, 1.3), .55, secs=.26)  # a speech
for f, x, g in ((24, 6.1, -5), (36, 2.72, -4), (52, 7.98, -4), (68, 5., -6)): tok("romans", f, "stone", g, X(x), wet=.45); flurry("romans", f, f + 14, 26, -20, X(x), .25)
put("romans", 52, wav(sorted(glob.glob(f"{BANK}/usc/bell.flac"))[0])[:1] if 0 else kit("cup", 3), -8, .55, .8, .5); put("romans", 37, "cough:0", -15, -.45, 1.2, .5, secs=.3)
flurry("romans", 78, 82, 14, -14, 0, .1); put("romans", 82, "slab:1", -9, .15, 1.3, .5); dig("romans", 84, 102, 5, "stone", -7, .15, .45, True); flurry("romans", 84, 120, 80, -21, .15, .3)
pant("romans", 104, 116, -17, 0, 1.15); lick("romans", 116, 130, -8, -.2, 6); flurry("romans", 116, 132, 40, -22, -.2, .15); put("romans", 131, "twang:0", -10, -.05, 1.2, .3); put("romans", 131, "rustle:2", -15, 0, 1.4, secs=.3)
put("romans", 150, "clink:2", -17, 0, 1.3, .4); dig("romans", 160, 178, 5, "stone", -6, 0, .45, True); put("romans", 164, "slab:2", -7, 0, 1.2, .5); flurry("romans", 160, 180, 70, -18, 0, .3); dive("romans", 166, -6)

# ---- the cave: rock, a fire, and a very long echo
bed("cave", kit("flames"), ((0, -28), (14, -25), (140, -25), (156, -32)), .3, hi=2200, wet=.1); [put("cave", f, "chip", -24 + q.normal(0, 3), .3 + q.normal(0, .1), q.uniform(1.6, 3.), .5, secs=.05) for f in np.sort(q.uniform(0, 156, 34))]; arrive("cave")
for f in np.arange(0, 42, 4): put("cave", f, "hoof", -11 - .12 * f, -.6 + .02 * f, .75, .8); put("cave", f + 1.4, "hoof", -14 - .12 * f, -.6 + .02 * f, .82, .8)
for f, x, g in ((22, 4.75, -6), (30, 4.95, -3), (42, 4.8, -5)): tok("cave", f, "rock", g, X(x), wet=.9)
put("cave", 44, "slab:0", -7, 0, 1.05, .6, secs=.9, b=.4); dig("cave", 45, 57, 8, "rock", -8, 0, .7, True); put("cave", 58, "crumbs:1", -13, 0, .9, .7)
put("cave", 72, "whine:3", -18, -.1, .8, .9); put("cave", 88, "growl:1", -26, .3, 1.5, .8, secs=.6)
SK = f"{BANK}/skins/"
for f in (96, 104, 112): put("cave", f, wav(SK + f"frame_press_0{(f // 8) % 4}.flac") / .5, -9, .12, 1.25, .75, secs=.35); put("cave", f, "wool", -10, .12, 1.4, .6, hi=1400)
pant("cave", 90, 132, -17, .05, 1.); dig("cave", 134, 154, 8, "rock", -6, -.05, .7, True); put("cave", 138, "slab:3", -8, 0, .95, .6, secs=.6, b=.3); dive("cave", 140, -7)

# ---- the dinosaurs: plasticine
arrive("dinos"); bed("dinos", kit("gravel", 1), ((0, -44), (12, -34), (256, -34)), hi=500)
[put("dinos", f, bloop(q.uniform(120, 260), q.uniform(1.8, 3.)), -17 + q.normal(0, 2), q.uniform(.2, .8), 1., .35) for f in (3, 15, 27, 44, 53, 66, 81, 90, 112, 120, 176, 187, 201, 212, 236, 247)]
for f, x, s, g in ((12, 4.6, "clay", -5), (24, 2.72, "clay", -5), (32, 2.24, "clay", -6), (40, 1.74, "clay", -7), (58, 5.3, "clay", -4), (198, 8.3, "clay", -7), (208, 7.62, "clay", -6), (218, 6.42, "clay", -7)): tok("dinos", f, s, g, X(x), wet=.3)
for k, f in enumerate((24, 32, 40)): put("dinos", f, "twang", -10, X(2.72 - .5 * k), (1., 1.26, 1.5)[k], .3, secs=.3)
put("dinos", 44, whoosh(.3, 400, 1400), -14, -.7); put("dinos", 48, "boing:1", -6, -.7, .8, .3); put("dinos", 72, "wool", -5, .6, .9, .3); put("dinos", 72, "cork:1", -7, .6, .7, .3); put("dinos", 73, squelch(.24, 220, 500), -7, .6)
put("dinos", 80, "rex:4", -13, .65, .8, .4, secs=1.0); put("dinos", 98, squelch(.5, 160, 700), -3, -.05); dig("dinos", 99, 116, 5, "clay", -6, -.05, .25, True); put("dinos", 116, "cork:2", -7, 0, .6, .3)
pant("dinos", 122, 148, -14, 0, .95); put("dinos", 126, "stretch:2", -21, 0, .9, .2, secs=.8); put("dinos", 148, "growl:0", -8, .3, 1., .4, secs=1.05, b=.3); put("dinos", 160, squelch(.3, 260, 600), -16, .3)
lick("dinos", 174, 196, -8, .3, 7); put("dinos", 172, "rex:3", -12, .65, .7, .4, secs=.8); put("dinos", 190, "cork:3", -8, .65, .75, .3); put("dinos", 190, "rex:1", -10, .65, .9, .4, secs=.7, b=.2)
put("dinos", 208, "twang:3", -11, .4, .9, .3); put("dinos", 224, bloop(150, 3.2, .22), -6, .2, 1., .3); dig("dinos", 236, 254, 5, "clay", -6, .2, .25, True); put("dinos", 238, squelch(.6, 150, 560), -3, .2); dive("dinos", 240, -7, .2); put("dinos", 239, "rex:2", -9, .65, 1.15, .45)

# ---- the middle: a pencil, and nothing else
bed("middle", kit("flames"), ((0, -40), (20, -44), (300, -46), (324, -60)), hi=160)
for f in np.arange(0, 322, 2):
    busy = 0 if f in range(74, 100) or f in range(118, 134) or f in range(187, 200) or f in range(216, 262) or f >= 290 else -7; put("middle", f, "scrawl", -25 + busy + q.normal(0, 1.5), q.uniform(-.5, .5), q.uniform(.75, 1.25), 0., secs=.085, b=.03) if q.random() < (.95 if busy == 0 else .55) else None
for k in range(9):
    f = 6 + 20 * k; g = -16 - 2.6 * k
    if f < 160: put("middle", f + 5, whoosh(.55, 260, 900 - 60 * k, 260, 2.2), g, .3 * (-1) ** k * math.exp(-k / 4), 1., 0.)  # through the middle, and back, and through
put("middle", 74, "slab:1", -12, .25, 1.5, 0., secs=.35); dig("middle", 75, 89, 7, "pencil", -9, .25); put("middle", 90, "cup:2", -14, .2, 1.6, 0., secs=.2); pant("middle", 98, 116, -20, .25, 1.1)
put("middle", 118, "slab:2", -13, -.25, 1.6, 0., secs=.35); dig("middle", 119, 131, 7, "pencil", -9, -.25); put("middle", 132, "yap:0", -40, 0)
for f, r in ((144, 1.), (156, 1.12)): put("middle", f, "whine:0", -17, .22, 1.1 * r, 0.); put("middle", f + 1.5, "whine:0", -18, -.22, 1.02 * r, 0.)
pant("middle", 168, 178, -19, .25, 1.15)
for k, f in enumerate((180, 182.4, 184.6)): put("middle", f, nose[int((2.3 + .5 * k) * SR):int((2.52 + .5 * k) * SR)], -10 + 2 * k, .2, 1.3 + .12 * k, 0.)
sn = noise(.42); t_ = np.arange(len(sn)) / SR; sn = filt(sn * np.clip(t_ / .004, 0, 1) * np.exp(-t_ / .085), 900, 7500) * 1. + filt(sn * np.exp(-t_ / .05), 250, 900) * 1.3; put("middle", 187, sn / np.abs(sn).max() * .7, -3, .12, 1., 0.); put("middle", 187, "yap:1", -9, .15, 1.45, 0., secs=.16); put("middle", 188, "crumple:0", -18, -.2, 1.6, 0.)
put("middle", 200, "ahem:0", -40, 0); put("middle", 214, "wool", -12, .1, 1.3, 0., hi=1800); put("middle", 215, "wool", -13, -.1, 1.4, 0., hi=1800)
for k, f in enumerate((217, 229, 241)): put("middle", f, "stretch", -13, (.2, -.2, .2)[k], np.r_[.9 + .15 * k, 1.35 + .2 * k], 0., secs=.46, b=.1); put("middle", f + 1, "growl:1", -23, (-.2, .2, -.2)[k], 2., 0., secs=.4)
note = man[int(7.07 * SR):int(7.36 * SR)]; note = note / np.abs(note).max() * .6; wh = np.r_[fade(warp(note, np.r_[.60, .86]), .012, .03), np.zeros(int(.05 * SR)), fade(warp(note, np.r_[.70, 1.02, .98]), .012, .06)]
put("middle", 246, filt(wh, 500, 3500), -17, 0, 1., .9)  # from a very long way up
put("middle", 258, "twang:1", -10, -.1, 1.3, 0.); put("middle", 266, "cork:0", -10, .15, 1.2, 0.); lick("middle", 276, 286, -9, 0, 6); put("middle", 292, whoosh(.9, 200, 1300, 1800), -15, .15, 1., 0.); put("middle", 292, "scrawl:1", -10, .2, .6, 0.); put("middle", 303, "pup:0", -14, -.15, 1.35, 0.)

# ---- up, past everybody
z = np.linspace(0, 1, 200); put("up", -6, whoosh(3.6, 160, 1500, 500, .7), -4, 0, 1., .15); put("up", -4, "swish:7", -8, 0, 1.4, .15, secs=1.5); put("up", 30, "swish:3", -9, 0, 1.2, .15)
for f, L in ((20, (("rex:2", -9, 1.3), ("twang:2", -9, 1.))), (30, (("slab:0", -8, 1.4), ("hoof", -10, .8))), (38, (("chip", -6, 1.), ("chip", -7, 1.3), ("chip", -8, 1.6), ("cough:0", -13, 1.1))), (46, (("smash:1", -7, 1.3), ("cup:3", -9, 1.5))), (54, (("wool", -6, .8), ("blow:2", -14, 1.2)))):
    for k, (n, g, r) in enumerate(L): put("up", f + k * 1.2, n, g, (-.4, .4, -.2, .3)[k], r, .2, secs=.45)
put("up", 58, "yap:0", -15, 0, .9, .4, hi=2500); dig("up", 60, 86, 4, "paper", -9, 0)

# ---- everybody
bed("finale", kit("garden")[int(6 * SR):], ((0, -20), (40, -18), (250, -19), (262, -24), (285, -24)), lo=500)
put("finale", 13, "rip:2", -4, -.1, .85); put("finale", 18, "crumple:3", -8, -.1, .8); put("finale", 18, "twang:3", -11, -.1, .7); put("finale", 24, "wool", -7, -.1, 1., hi=2500); put("finale", 25, "cup:3", -11, -.25, 1.5, .2); [put("finale", f, "crumbs", -18, q.uniform(-.5, .3), 1.4, secs=.4) for f in (22, 27, 33)]; put("finale", 34, "clink:1", -18, -.25, 1.4)
for f in (62, 72, 82): put("finale", f, wav(f"{HERE}/../../songs/a-town-knocks-back/found/pat{(1, 2, 3)[(f - 62) // 10]}.wav") * 1., -8, -.1, .95, .1); put("finale", f, "crumple", -20, -.1, 1.3, secs=.14); put("finale", f + 1, "clink", -26, -.25, 2.)
put("finale", 48, whoosh(.5, 300, 900), -19, .1); put("finale", 90, whoosh(.4, 900, 300), -20, .1); put("finale", 52, "tweet:4", -24, .5, 1., .2)
POP = dict(pal=(96, -.45, (("scrawl:1", -6, 1.), ("scrawl:4", -8, 1.2), ("yap:1", -11, 1.3))), lady=(108, -.7, (("wool", -4, .8), ("blow:0", -13, 1.1))), gent=(114, .2, (("cup:5", -5, 1.5), ("clink", -8, 1.2))), soldier=(120, .45, tuple(("chip", -5 - k, 1. + .2 * k) for k in range(6))), rex=(126, .75, (("rex:4", -7, 1.), ("cork:4", -8, .6))), hunter=(132, .3, (("slab:0", -5, 1.3), ("hoof", -9, .7))))
for f, p, L in POP.values(): put("finale", f, "cork", -5, p, q.uniform(.8, 1.1), .15); put("finale", f, "rustle", -17, p, 1.3, .1, secs=.25); [put("finale", f + 1 + .8 * k, n, g, p, r, .2, secs=.6, b=.15) for k, (n, g, r) in enumerate(L)]
put("finale", 142, "whine:1", -15, -.1, 1.05, .1); put("finale", 150, "ahem:1", -17, .25, 1.12, .1); put("finale", 164, "wool", -14, 0, 1.5, .1, hi=2000); put("finale", 169, "cork:2", -4, -.05, .8, .1); put("finale", 169, squelch(.16, 300, 900), -10, -.05); pant("finale", 172, 186, -16, -.1, 1.25); put("finale", 180, whoosh(.45, 500, 2100, 700), -9, .2)
for f, x, s, g in ((192, 8.1, "clay", -2), (204, 7.4, "stone", -3), (216, 6.1, "china", -2), (234, 1.9, "wool", -1), (246, 3.5, "paper", -8)): tok("finale", f, s, g, X(x), wet=.15)
put("finale", 193, "rex:3", -12, .7, 1.2, .1, secs=.4); put("finale", 204, "cup:3", -9, .45, .85, .2); put("finale", 217, "dish:0", -9, .2, 1.4, .2); put("finale", 235, "blow:1", -15, -.7, 1.3, .1, secs=.3)
put("finale", 254, "wool", -17, -.3, .8, .6, hi=700); put("finale", 262, "wool", -23, -.3, .75, .8, hi=600)  # it is still going
put("finale", 266, "clink", -27, -.25, 1.9); put("finale", 274, "crumple:3", -13, -.1, .9, .1); put("finale", 275, "rip:3", -10, -.1, .9, .1); put("finale", 276, whoosh(.42, 1500, 700, 200), -7, -.1, 1., .1); put("finale", 277, "cup:4", -12, -.2, 1.5, .1)
put("dark", 5, "wool", -6, 0, .6, .6, hi=600); put("dark", 5, "slab:3", -21, 0, .8, .6, hi=900, secs=.5); put("dark", 7, "clink:3", -15, 0, 1.2, .6)
for k, f in enumerate((13, 20, 25, 28.5, 31)): put("dark", f, BB[k], -11 - 3 * k, .1 + .1 * k, .95, .8, hi=2600)

# ---- the rooms, and the cuts between them
def tail(x, secs, lo, hi, pre=.012, k=1):
    n = int(secs * SR); r = np.random.default_rng(k); h = np.stack([filt(r.standard_normal(n) * np.exp(-6.9 * np.arange(n) / n), lo, hi) for _ in (0, 1)], 1); h /= np.sqrt((h ** 2).sum(0)); h = np.r_[np.zeros((int(pre * SR), 2)), h]; return np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1)
ROOM = dict(garden=(.35, 300, 3500, .25), party=(.32, 150, 1800, .4), tea=(.9, 250, 7000, .45), romans=(1.2, 200, 4500, .42), cave=(2.2, 160, 2600, .36), dinos=(.7, 150, 2500, .4), middle=(2.8, 300, 2600, .8), up=(1., 200, 3000, .4), finale=(.4, 300, 3500, .3), dark=(1.8, 90, 1600, .5)); out = np.zeros((N + SR * 4, 2))
for k, n in enumerate(NAMES):
    x = DRY[n] + tail(WET[n], *ROOM[n][:3], k=k + 1) * ROOM[n][3]; a, b = T0[n] / 24, (T0[n] + LEN[n]) / 24; t = np.arange(len(x)) / SR; late = .05 if n != "middle" else .5; e = np.interp(t, [a - .3, a, b + .02, b + .02 + late], [1, 1, 1, 0]) if n != "dark" else np.ones(len(t)); out += x * e[:, None]  # a cut is a cut: what was ringing up there stays up there
out = out[:N]; out = filt(out, 28)
import subprocess
k = 10 ** (-1.2 / 20); L_ = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
def limit(x, ceil, rel=.09):
    """nothing over the top, and nobody hears it being held down"""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    h = 48; p = np.abs(x).max(1); n = len(p) // h + 1; p = np.r_[p, np.zeros(n * h - len(p))].reshape(n, h).max(1); g = np.minimum(1, ceil / (maximum_filter1d(p, 9) + 1e-9)); r = math.exp(-1 / (rel * SR / h)); s = 1.; y = g.copy()
    for i in range(n): s = min(g[i], 1 - (1 - s) * r); y[i] = s
    y = np.interp(np.arange(len(x)), np.arange(n) * h + h / 2, uniform_filter1d(y, 5))
    return x * y[:, None]
out *= db(float(os.environ.get("GAIN", 3.))); out = limit(out, k); sf.write(f"{HERE}/out/sound.wav", out, SR, subtype="PCM_24")
print(round(N / SR, 2), "s; loudest", round(20 * math.log10(np.abs(out).max()), 1), "dB"); print("; ".join(f"{n} {L_(out[int(T0[n] / 24 * SR):int((T0[n] + LEN[n]) / 24 * SR)]):.1f}" for n in NAMES))
