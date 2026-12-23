"""Nonsense syllables sung by nobody, made from nothing in no time: da, dum, doo, loo, shoo, goo, sha, ooh, ahh. For a doo-wop bass, or a few people behind a singer, when the engine in soundings/person is busy or too expensive.

    part(s, "bass", rows)       rows: [[(seconds, midi, seconds long, "dum", how hard 0-1)]], one list a breath     -> mono, dry   (the same call as stairwell.part)
    one("bass", [(0, 41, .4, "dum", 1)], seed)      one breath: (sound, seconds before the first vowel)

A buzz at the throat goes through five resonances, and what makes a syllable is where those come from. d: the tongue is up, there is almost nothing but the throat, a tick at 3 to 5 kHz, and the second resonance falls from 1.8 kHz.
sh: a tenth of a second of breath first. l: a held, dull vowel that lets go. m: the lips shut, the top goes, and the nose carries on. The breath in the voice is let out once in every turn of the buzz, as it is in a throat; steady hiss
behind a voice is heard as a machine. No two are alike: each cycle is a little early or late, a little loud or soft."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, sosfilt

from .. import SR, ledger
from ..sound import trim
from .stairwell import put1

K = 500  # shapes a second
VOWEL = dict(ah=(730, 1120, 2520, 3400, 4200), uh=(620, 1130, 2450, 3350, 4150), oo=(330, 820, 2300, 3300, 4100), oh=(480, 860, 2400, 3300, 4100), aw=(590, 880, 2480, 3350, 4150))
WIDE = (70, 85, 130, 190, 260)
SAY = {"da": ("d", "ah", ""), "dum": ("d", "uh", "m"), "doo": ("d", "oo", ""), "goo": ("g", "oo", ""), "loo": ("l", "oo", ""), "shoo": ("sh", "oo", ""), "sha": ("sh", "ah", ""), "ooh": ("", "oo", ""), "ahh": ("", "ah", ""), "oh": ("", "oh", ""), "bom": ("b", "aw", "m"), "wah": ("w", "ah", ""), "mmm": ("m", "uh", "m")}
# where the resonances start from, how long before the vowel, how loud the voice is meanwhile; the noise: Hz, Hz, seconds, how loud
START = dict(d=((230, 1750, 2650, 3500, 4300), .042, .16, (2900, 6200, .011, .5)), g=((230, 1500, 2050, 3300, 4200), .05, .12, (1300, 2600, .018, .5)), b=((230, 750, 2200, 3300, 4100), .045, .16, (300, 1400, .009, .35)), l=((340, 1050, 2750, 3400, 4200), .075, .42, None),
             sh=((300, 1650, 2450, 3400, 4300), .125, 0, (2100, 6800, .1, .32)), w=((290, 620, 2150, 3300, 4100), .07, .4, None), m=((250, 1050, 2200, 3300, 4100), .07, .5, None))
# how long the throat is, how pressed the voice is, breath in it, how far he shakes on a long note
WHO = dict(bass=(1.0, .62, .5, .1), low=(1.02, .5, .6, .14), mid=(1.09, .5, .7, .16), top=(1.17, .34, 1.0, .2))


def ramp(x):
    return .5 - .5 * np.cos(np.pi * np.clip(x, 0, 1))


def one(who, breath, seed=1):
    """The breath, and how many seconds before its first vowel it begins."""
    long, press, airy, shake = WHO[who]
    rng = np.random.default_rng([seed, 5])
    first = SAY.get(breath[0][3], ("", "oo", ""))[0]
    pre = (START[first][1] if first else 0) + .03
    t0, z = breath[0][0], breath[-1][0] + breath[-1][2]
    n = round((z - t0 + pre + .16) * K)
    t = np.arange(n) / K - pre
    wander = lambda sec: (lambda v: v / (v.std() + 1e-9))(gaussian_filter1d(rng.normal(size=n + 200), sec * K)[100:100 + n])
    pitch, amp, nose = np.full(n, float(breath[0][1])), np.zeros(n), np.zeros(n)
    form, hiss = np.repeat(np.array(VOWEL["oo"], "d")[None], n, 0), []
    said = "ooh"
    for j, (a, p, d, w, v) in enumerate(breath):
        u = t - (a - t0)
        tied = w == "~"
        said = said if tied else w.lower()
        on, vowel, off = SAY[said]
        last = j == len(breath) - 1
        if j:
            pitch += (p - breath[j - 1][1]) * ramp((u + .035) / (.09 if tied else .06))
        if not tied:
            deep = rng.uniform(.5, 1.7) if d < .6 else rng.uniform(.2, .8)  # he comes up into it, more on a thrown one
            pitch -= deep * np.exp(-np.maximum(u + .02, 0) / rng.uniform(.028, .05)) * (u > -.3)
            here = np.array(VOWEL[vowel], "d") * (1 + rng.normal(0, .02, 5))
            if on:
                place, before, voiced, noise = START[on]
                g = ramp((u + before + .02) / .025)[:, None]
                form = form * (1 - g) + np.array(place, "d") * g
                hold = rng.uniform(.9, 1.1)
                amp = amp * (1 - ramp((u + before * hold + .035) / .035))
                if voiced:
                    amp += voiced * v * ramp((u + before * hold) / .02) * (1 - ramp((u + .004) / (.014 if on in ("d", "g", "b") else .06)))
                if on == "m":
                    nose = np.maximum(nose, ramp((u + before) / .02) * (1 - ramp(u / .03)))
                if noise:
                    lo, hi, sec, loud = noise
                    hiss.append((a - t0 + pre - (sec if on == "sh" else 0) - .004, lo, hi, sec, loud * (.6 + .5 * v) * rng.uniform(.75, 1.25), on == "sh"))
                quick = np.array([.028, .06, .06, .06, .06]) * rng.uniform(.85, 1.25)
                g = ramp((u[:, None] + .004) / quick)
            else:
                g = np.repeat(ramp((u + .03) / .06)[:, None], 5, 1)
            form = form * (1 - g) + here * g
            come = .014 if on in ("d", "g", "b") else .06 if on else .11
            rise = ramp((u + .004) / come)
            amp = np.where(u > -.004, amp * (1 - rise) + v * rise, amp) if on else amp * (1 - rise) + v * rise
            if on in ("d", "g", "b") and d < .7:  # thrown: hardest at once and then easing
                amp *= np.where(u > 0, .7 + .3 * np.exp(-np.maximum(u, 0) / .13), 1)
        else:
            g = ramp((u + .03) / .08)
            amp = amp * (1 - g) + v * g
        if d > .5:  # a held one opens and then thinks about closing, and shakes late
            swell = ramp((u - .1) / (d * .4)) * ramp((d - u) / (d * .5))
            amp *= 1 + .16 * swell * rng.uniform(.4, 1.5)
            form[:, 0] *= 1 + .1 * swell
            pitch += shake * rng.uniform(.4, 1.3) * ramp((u - .45) / .5) * ramp((d - u) / .2) * np.sin(2 * np.pi * rng.uniform(4.6, 5.5) * u + rng.uniform(0, 6))
        if off == "m":
            shut = ramp((u - d * rng.uniform(.4, .5)) / .055)
            nose = np.maximum(nose * (u <= 0), shut)
        if last:
            amp *= 1 - ramp((u - d + (.03 if off else .02)) / (.075 if off else .12))
            pitch -= rng.uniform(.1, .9) * ramp((u - d + .1) / .2)
    pitch += .05 * wander(.09) + .025 * wander(.02)
    amp *= 1 + .05 * wander(.05)
    form = form * long * (1 + .008 * np.stack([wander(.07) for _ in range(5)], 1))
    # the buzz, one turn at a time
    N = round(n / K * SR)
    at = np.arange(N) / SR * K
    up = lambda x: np.interp(at, np.arange(n), x)
    f0 = 440 * np.exp2((pitch - 69) / 12)
    uneven = gaussian_filter1d(rng.normal(size=N // 240 + 9), .7)
    f = up(f0) * (1 + .007 * np.interp(np.arange(N) / 240, np.arange(len(uneven)), uneven))
    phase = np.cumsum(f, dtype="d") / SR + rng.uniform()
    turn = phase % 1
    level = up(amp)
    y = np.zeros(N)
    nz = up(nose)
    hard = press * np.clip(.55 + .6 * amp, 0, 1.2)
    for k in range(1, 160):
        q = k * f0
        if q.min() > 9500:
            break
        h = np.ones(n, complex)
        for i in range(5):  # five resonances one after another
            F, B = form[:, i], WIDE[i] * (1 + .5 * nose)
            h *= F ** 2 / (F ** 2 - q ** 2 + 1j * q * B)
        nasal = 250. ** 2 / (250. ** 2 - q ** 2 + 1j * q * 90) * (1 + .55 * 1050. ** 2 / (1050. ** 2 - q ** 2 + 1j * q * 190)) * (1 - .85 * np.exp(-((q - 720) / 230) ** 2)) * 2.1
        # the throat: softer the voice, the less there is on top. then the lips, which favour the top again
        src = 1.6 * (q / (f0 * (1 + hard))) / (1 + (q / (f0 * (1 + hard))) ** 2) / np.sqrt(1 + (q / (1500 + 2600 * hard)) ** 2)
        g = src * ((1 - nose) * h + nose * nasal)
        g *= np.clip((9500 - q) / 1500, 0, 1)
        y += up(np.abs(g)) * np.cos(2 * np.pi * k * phase + np.interp(at, np.arange(n), np.unwrap(np.angle(g))) + .35 * np.sin(k * 2.4) * min(1, k / 12))
    y *= level
    y /= np.sqrt((y ** 2).mean() / (level ** 2).mean() + 1e-12)
    # breath, let out while the throat is open
    air = sosfilt(butter(2, [1400, 7500], fs=SR, btype="bandpass", output="sos"), rng.normal(size=N)) * (.25 + .75 * np.clip(np.sin(2 * np.pi * turn), 0, 1)) * level * (1 - .9 * nz)
    y += .035 * airy * air / (air.std() + 1e-9) * np.sqrt((level ** 2).mean())
    for a, lo, hi, sec, loud, smooth in hiss:
        m = round((sec + .02) * SR)
        i = max(0, round(a * SR))
        x = sosfilt(butter(2, [lo * long, hi], fs=SR, btype="bandpass", output="sos"), rng.normal(size=m))
        e = np.arange(m) / SR
        x *= ramp(e / (.055 if smooth else .0008)) * (ramp((sec + .015 - e) / .035) if smooth else np.exp(-e / (sec * .5)))
        x *= loud * .8 * max(b[4] for b in breath) / (np.sqrt((x ** 2).mean() / (1 if smooth else .3)) + 1e-9) * .5
        m = min(m, N - i)
        y[i: i + m] += x[:m]
    return trim((.12 * y).astype("f"), .004, .02), pre


def part(s, who, rows, seed=1, takes=6, loose=.006, name=None, **_):
    """Mono, on the song's clock. A breath that comes back is sung `takes` ways, and never the same way twice running."""
    rng, made, last, out = np.random.default_rng(seed), {}, {}, np.zeros(s.N, "f")
    for r in rows:
        t0 = r[0][0]
        key = tuple((round(t - t0, 2), p, round(d, 2), w) for t, p, d, w, _ in r)
        i = int(rng.choice([q for q in range(takes) if q != last.get(key)]))
        last[key] = i
        if (key, i) not in made:
            made[key, i] = one(who, [(t, p, d, w, v) for t, p, d, w, v in r], int(rng.integers(2 ** 31)))
        y, pre = made[key, i]
        put1(out, y.copy(), t0 - pre + rng.normal(0, loose))
        for t, p, d, *_ in r:
            ledger.note(name or who, t, p, d)
    return out
