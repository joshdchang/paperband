"""A ring of church bells hung to swing full circle, one person to a rope, and the tower they are in.

    dry = ring([(seconds, midi, how hard 0-1), ...], n, STRIKES)     # midi is the note people hear; the deepest thing in a bell (the hum) is an octave under it
    y = above(dry) | through_the_floor(dry) | street(dry)            # stand among them, below them with the rope in your hands, or outside

STRIKES: (recording, [seconds it is struck, ...], note it says in Hz) for one free recording of a real bell, or several of the same bell.

One modelled partial by partial was heard as a keyboard and as a motor winding down, and `soundings name` gave it 6 in 100 for church bells where recordings of bells get 60 to 96. So the metal is a real
bell and what is done to it is what a founder and a tuner do:
partials   the forty strongest are followed one at a time, each with its own real beating and dying, and carried on down at the rate it was falling once the street in the recording is louder
tuning     TRUE: each of the five that matter is moved to where an English tuner puts it (hum an octave down, prime on the note, tierce a minor third, nominal an octave up)
size       a lower bell is the same bell, bigger: slower as well as lower, so it lasts longer
clank      what is left when the partials are taken out: the clapper, the first third of a second only"""
import hashlib
import inspect
import os
from functools import lru_cache

import numpy as np
from scipy.signal import find_peaks, oaconvolve

from .. import BUILD, SR, ledger
from ..sound import band, comp, filtered_noise, fx, put, room

TRUE = (.5, 1., 1.189, 1.498, 2.)


SLOW = 480  # the partials are followed this many times a second: they are only a few hertz wide


@lru_cache(None)
def _strikes(who):
    """[(clank, [(times the note, complex envelope), ...]), ...] for every blow in the recordings."""
    from ..world.field import whole

    out = []
    for name, when, note in who:
        x = whole(name).mean(1)
        for a, b in zip(when, (*when[1:], len(x) / SR + .03)):
            y = x[max(0, round((a - .012) * SR)):][: int((b - a - .03) * 20) * SR // 20].astype(float)
            n = len(y)
            sec, m = n / SR, n * SLOW // SR
            spec, hz = np.fft.rfft(y), np.fft.rfftfreq(n, 1 / SR)
            spec *= 1 / (1 + (note * .4 / np.maximum(hz, 1)) ** 8)
            t = np.arange(m) / SLOW
            i, j = round(.12 * SR), min(n, round(1.6 * SR))
            A, fr = np.abs(np.fft.rfft(y[i:j] * np.hanning(j - i), 1 << 18)), np.fft.rfftfreq(1 << 18, 1 / SR)
            A[(fr < note * .4) | (fr > 14000)] = 0
            p, _ = find_peaks(A, distance=int(16 / fr[1]))
            keep, parts = np.ones(len(spec)), []
            for f in fr[p[np.argsort(-A[p])][:40]]:
                c, half = round(f * sec), round(35 * sec)
                ks = np.arange(-half, half + 1)
                w = np.exp(-.5 * (ks / sec / 7) ** 2)
                small = np.zeros(m, complex)
                small[ks % m] = spec[c + ks] * w * keep[c + ks]
                keep[c + ks] *= 1 - w
                env = 2 * np.fft.ifft(small) * m / n
                db = 20 * np.log10(np.abs(env) + 1e-9)
                quiet = np.median(db[int(.8 * m): int(.97 * m)])  # what the street puts in that band, or the bell if it is still louder
                loud = db[int(.1 * SLOW): int(.3 * SLOW)].mean()
                k = np.arange(int(.2 * SLOW), int(.9 * m))
                under = np.flatnonzero(db[k] < max(quiet + 5, loud - 30))
                cut = k[under[0]] if len(under) else k[-1]
                cut = max(cut, int(.45 * SLOW))
                fall = float(np.clip(-np.polyfit(t[k[0]: cut], db[k[0]: cut], 1)[0], 4, 90))
                full = np.zeros(7 * SLOW, complex)
                full[:cut] = env[:cut]
                o = int(.12 * SLOW)
                last = env[cut - o: cut]
                tail = np.abs(last).mean() * np.exp(1j * np.angle(last.sum())) * 10 ** (-fall * (np.arange(len(full) - cut + o) / SLOW - .06) / 20)
                ramp = np.linspace(0, 1, o)
                full[cut - o: cut] = last * (1 - ramp) + tail[:o] * ramp
                full[cut:] = tail[o:]
                parts.append((c / sec / note, full))
            rest = np.fft.irfft(spec * keep, n)[: round(.45 * SR)]
            rest *= np.clip((.45 - np.arange(len(rest)) / SR) / .3, 0, 1) ** 1.5
            top = np.abs(y[: SR // 2]).max()
            out.append((rest / top, [(r, e / top) for r, e in parts]))
    return out


@lru_cache(None)
def strike(who, midi, i, seconds=9., clank=.6):
    """cast(), kept in this song's build folder: a bell is made once."""
    made = hashlib.sha1(repr((who, midi, i, seconds, clank, inspect.getsource(cast), inspect.getsource(_strikes))).encode()).hexdigest()[:16]
    kept = BUILD / "bells" / f"{midi}-{i}-{made}.npy"
    if not kept.exists():
        kept.parent.mkdir(parents=True, exist_ok=True)
        part = kept.with_name(f"{kept.stem}-{os.getpid()}.tmp.npy")
        np.save(part, cast(who, midi, i, seconds, clank))
        part.replace(kept)
    return np.load(kept)


def cast(who, midi, i, seconds, clank):
    """One blow: (n,). i: which of the recorded blows. clank: how much of the iron is in it; all of it, close by, makes people flinch."""
    iron, parts = _strikes(who)[i % len(_strikes(who))]
    casting = np.random.default_rng(1000 + round(midi))  # no two bells come out of the ground the same
    f0 = 440 * 2 ** ((midi - 69) / 12)
    slow = who[0][2] / f0  # how much bigger
    n = round(min(seconds, 7 * slow) * SR)
    t = np.arange(n) / SR
    out, used = np.zeros(n), set()
    for r, env in parts:
        k = int(np.argmin([abs(np.log2(r / a)) for a in TRUE]))
        if abs(np.log2(r / TRUE[k])) < .14 and k not in used:  # the strongest near each
            used.add(k)
            r = TRUE[k] * 2 ** (casting.normal(0, 3 if k in (1, 4) else 9) / 1200)
        else:
            r *= 2 ** (casting.normal(0, 7) / 1200)
        g = 10 ** (casting.normal(0, 1.3) / 20)
        if f0 * r > 17000:
            continue
        there = np.flatnonzero(np.abs(env) > 2e-4)
        m = min(n, round((there[-1] + 1) / SLOW * slow * SR)) if len(there) else 0
        at, xs = t[:m] * SLOW / slow, np.arange(len(env))
        a = 2 * np.pi * f0 * r * t[:m]
        out[:m] += g * (np.interp(at, xs, env.real) * np.cos(a) - np.interp(at, xs, env.imag) * np.sin(a))
    m = min(n, round(len(iron) * slow))
    out[:m] += clank * np.interp(t[:m] * SR / slow, np.arange(len(iron)), iron)
    m = min(n, round(seconds * .3 * SR))
    out[n - m:] *= np.linspace(1, 0, m) ** 1.5
    return (out * .25).astype("f")


def ring(blows, n, who, seed=0, name="bells", spread=.55, uneven=.007, seconds=9.):
    """Every bell stands in its own place in the frame. uneven: seconds a good band is off, blow by blow. seconds: how long one is let ring; 14 for the last of all."""
    rng, out = np.random.default_rng(seed), np.zeros((n, 2), "f")
    notes, blow = sorted({m for _, m, _ in blows}), {}
    for t, m, hard in sorted(blows):
        blow[m] = blow.get(m, round(m)) + 1
        ledger.note(name, t, m, 1.2)
        where = spread * (((notes.index(m) * 5) % 7) / 3 - 1) if len(notes) > 1 else 0
        put(out, strike(who, m, blow[m] % sum(len(w) for _, w, _ in who), seconds), t - .012 + rng.normal(0, uneven), rng.normal(0, .5) + 16 * (hard - 1), float(np.clip(where, -.9, .9)))
    return out


def stone(seconds, dark, seed=4, first=.011):
    """A small room of stone: hard close walls, then a tail that is thick at once."""
    rng, n = np.random.default_rng(seed), round(seconds * 1.4 * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    for lo, hi, long in ((110, 250, seconds * .8), (250, 1000, seconds), (1000, 3500, seconds * dark), (3500, 11000, seconds * dark * .45)):
        out += np.stack([filtered_noise(rng, n, lo, hi) for _ in (0, 1)], 1) * np.exp(-6.9 * t / long)[:, None] * (1 if hi < 3000 else .6)
    out *= np.clip((t - .004) / .02, 0, 1)[:, None] * .02
    for j in range(16):
        out[round((first * (1 + j * .55 + rng.uniform(-.2, .2))) * SR), j % 2] += .5 * .86 ** j * rng.choice((-1, 1))
    return (out / np.sqrt((out ** 2).sum(0))).astype("f")


def _in(y, h):
    return np.stack([oaconvolve(y[:, e], h[:, e])[: len(y)] for e in (0, 1)], 1).astype("f")


def above(y, wet=.5):
    """In the bell chamber, where nobody stands while they ring."""
    y = y + wet * _in(y, stone(3.4, .62))
    return fx(np.tanh(1.5 * y) / 1.5, comp(-18, 1.6, 25, 260))


def through_the_floor(y, wet=.8):
    """In the ringing room underneath: two floors of oak in between. The hum and the knock come through."""
    y = band(y, 40, 900, 1) + .12 * band(y, 900, 3500)
    return y + wet * _in(y, stone(1.6, .5, 6, .006))


def street(y, wet=1.1):
    """Outside, over the roofs: louvres take the top, the air takes more, and the houses give it back."""
    y = band(y, 110, 2300, 1)
    back = np.zeros_like(y)
    for late, g, p in ((.11, -7, -.7), (.19, -9, .8), (.34, -13, -.4), (.52, -17, .6)):
        put(back, band(y, 200, 1600), late, g, p)
    y = .7 * y + back
    return y + wet * room(y, 3.2, 1.2, 2600)
