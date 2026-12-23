"""A finished vocal out of a handful of takes: the lead and everybody who stands behind it, all him.

    from soundings.person.desk import Vocal
    v = Vocal(N, beat)                                               the song's length in samples, seconds in a beat
    v.section(lines, lead, layers, full=1, throws=("ON",), hold=.4)  once for every section he sings in
    v.save(folder)                                                   lead.wav: the whole vocal in stereo, ready for a song's mix. v.stems has every layer alone

lead: the takes of the lines as written (takes.Heard, best first): they are comped, tuned and ridden. layers: {place: takes}, each one another take, never the lead again:
    left, right     the same notes, sung again: wide, a little quieter, and without his s's and t's, which only the lead says
    up, up2         harmony(lines, chords), sung twice and spread. top, top2: a second one over it, for the last choruses
    low             an octave down. whisper: the same words whispered
    high            octave(lines, 12): the tune an octave up in a light voice (folk)
kind: "pop" is the big one, wide, bright, plate and echoes. "folk" is a man at ease in a room with a few soft voices round him: near the middle, warm, breath left in, nothing that sounds like a studio.
full: 0 is a verse, dry and close, nobody else there; 1 is a chorus with everything open. In between, the layers and the plate come in by degrees.

What each step is for, and what was measured on the records he loves, is in person.md under "Takes and finish"."""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.signal import butter, firwin2, oaconvolve, sosfiltfilt

from .. import SR
from ..sound import band, bell, comp, db, fx, shelf
from . import Line, change
from .takes import Heard, Take, alike, comp as join, dB, loud, meant, pitch, plain

import pedalboard as pb

GRID = 200  # every curve here has a point each 5 ms
PLACES = dict(left=(-.9, -7.5, .25), right=(.9, -7.5, .25), up=(-.62, -8, .5), up2=(.62, -8, .5), top=(-.35, -13, .85), top2=(.35, -13, .85), low=(0, -13, .5), whisper=(.12, -17, .4))  # where he stands, how far under the lead at full, and how full it has to be before he is there

LOOSE = .3  # how much of his own timing a layer keeps
FOLK = dict(left=(-.3, -7.5, .25), right=(.3, -7.5, .25), up=(-.5, -7, .5), up2=(.5, -7, .5), top=(-.6, -11, .85), top2=(.6, -11, .85), high=(.14, -13.5, .5), low=(0, -14, .5), whisper=(-.1, -18, .4))
PLACES["high"] = (.1, -15, .7)
# how each kind is finished, first for a verse and then for a chorus; dB unless it says otherwise
KINDS = dict(
    pop=dict(places=PLACES, thin=(60, 105), chest=(-1.5, -3.5), box=(0, -1.5), ring=0, edge=(1, 2.5), top=(1, 2.5), warm=(.35, .75), under=(-9, -6), squeeze=2., near=(-22, -21), plate=(-25, -16), slap=(-30, -24), breath=-21., lips=-15, gap=.05, air=-3., lift=1.5, loose=LOOSE, tune=.75, ride=.65, front=0),
    folk=dict(places=FOLK, thin=(55, 65), chest=(.5, -1.5), box=(-.5, -1.5), ring=0, edge=(-.5, -.5), top=(-1, -1.5), warm=(.3, .4), under=(-20, -18), squeeze=1.35, near=(-20, -17), plate=(-40, -36), slap=None, breath=-19., lips=-9, gap=.3, air=None, lift=4., loose=.6, tune=.3, ride=.15, front=.8))
# ring: dB around 1100 Hz, where a man who sings out has most of his voice and one who hums has least. tune: how much of every note is put right. ride: how much of every word is brought to one level. A man who can't do either of those perfectly is what "raw" is: with both at pop's settings the first man for this song was "too singery, like music theatery instead of raw folksy"
LATE = dict(high=.012, left=.011, right=.017, up=.014, up2=.021, top=.018, top2=.024, low=.008, whisper=.004)  # seconds each one comes after him. Exactly together they stop being people: a listener heard "a hollow, chorused sound"
SIZE = dict(high=.97, left=1.035, right=.965, up=.94, up2=1.05, top=.95, top2=1.06, low=1.04)  # each of them is built a little differently, or five of him are heard as one of him through an effect


# moving a voice without changing whose it is

def marks(y, p):
    """One mark for every opening of his throat where there is a pitch, one every 5 ms where there is not. [(sample, period, voiced)]"""
    x = sosfiltfilt(butter(2, [60, 900], fs=SR, btype="bandpass", output="sos"), y)
    out, t, last = [], 0, None
    while t < len(y):
        k = min(int(t / SR * GRID), len(p) - 1)
        if not np.isfinite(p[k]):
            out.append((t, 240, False))
            t, last = t + 240, None
            continue
        T = SR / (440 * 2 ** ((p[k] - 69) / 12))
        if last is None:
            a = t + int(np.argmax(x[t: t + int(T) + 1]))
        else:  # the place that looks most like the last opening
            w = int(T * .5)
            old = x[max(0, last - w): last + w]
            c = [i for i in range(int(last + T * .85), int(last + T * 1.15) + 1, 2) if i + w < len(x)]
            if len(old) < 2 * w or not c:
                a = int(last + T)
            else:
                m = np.lib.stride_tricks.sliding_window_view(x[c[0] - w: c[-1] + w], 2 * w)[::2][: len(c)]
                a = c[int(np.argmax(m @ old / (np.linalg.norm(m, axis=1) + 1e-9)))]
        if a >= len(y):
            break
        out.append((a, int(T), True))
        last, t = a, a + max(int(T * .6), 1)
    return out


def move(y, p, semis=None, when=None, size=1.0, m=None):
    """The same mouth on other notes and at other times: whole periods are laid down closer or further apart. semis: how far to move the pitch, every 5 ms of the result.
    when: for every 5 ms of the result, which second of y is heard there. size: how big a man he is: 1.05 is a longer throat and a darker voice on the same notes.
    m: marks(y, p), if they are kept."""
    n = len(y) if when is None else int(len(when) * SR / GRID)
    m = marks(y, p) if m is None else m
    at = np.array([a for a, *_ in m])
    out, sure = np.zeros(n + 4096), np.zeros(n + 4096)
    pad, t, singing = 4096, 0., False
    x = np.pad(y.astype("d"), pad)
    while t < n:
        k = t / SR * GRID
        src = t if when is None else np.interp(k, np.arange(len(when)), when) * SR
        i = int(np.clip(np.searchsorted(at, src), 1, len(at) - 1)) if len(at) > 1 else 0
        i -= i > 0 and abs(at[i - 1] - src) <= abs(at[i] - src)
        a, T, v = m[i]
        if v and not singing:  # a note begins where it really begins, not on our own grid
            t = max(t - 200, t + (a - src))
        singing = v
        if i + 1 < len(m) and at[i + 1] - a < 1.6 * T:
            T = int(at[i + 1] - a)
        step = T * 2 ** (-(np.interp(k, np.arange(len(semis)), semis) if semis is not None else 0) / 12) if v else T
        near = lambda j: abs(at[j] - a) if 0 <= j < len(m) and abs(at[j] - a) < 1.6 * m[i][1] + 1 else m[i][1]
        r, q = int(min(near(i - 1), 2000)), int(min(near(i + 1), 2000))  # from the opening before to the one after, so pieces left alone add up to exactly what was there
        w = np.concatenate([.5 - .5 * np.cos(np.pi * np.arange(r) / r), .5 + .5 * np.cos(np.pi * np.arange(q + 1) / q)])
        g = x[a + pad - r: a + pad + q + 1] * w
        if size != 1 and v:
            q, r_ = int(q * size), int(r * size)
            g = np.interp(np.arange(-r_, q + 1) / size, np.arange(-r, len(g) - r), g)
            w = np.interp(np.arange(-r_, q + 1) / size, np.arange(-r, len(w) - r), w)
            r = r_
        o = int(round(t))
        lo = max(0, r - o)
        hi = min(len(w), len(out) - o + r)
        out[o - r + lo: o - r + hi] += g[lo:hi]
        sure[o - r + lo: o - r + hi] += w[lo:hi]
        t += max(step, 24)
    return (out / np.maximum(sure, .35))[:n].astype("f")


def tune(y, at, lines, strength=.75, p=None):
    """How far to move him, every 5 ms: each note's middle goes to where it was meant, most of the way; what he does on the way there and the shake in it stay his."""
    p = pitch(y) if p is None else p
    c = np.arange(len(p)) / GRID + at
    want, sure = np.zeros(len(p)), np.zeros(len(p))
    for l in lines:
        for n in l.notes:
            k = np.flatnonzero((c > n.start + .03) & (c < n.end) & np.isfinite(p))
            if len(k) < 8:
                continue
            d = np.array([meant(n, t) for t in c[k]]) - p[k]
            k, d = k[np.abs(d) < 2.2], d[np.abs(d) < 2.2]
            if len(k) < 8:
                continue
            want[k] = np.median(d) * .7 + .3 * gaussian_filter1d(d, 24, mode="nearest")
            sure[k] = 1
            wrong = np.clip((abs(np.median(d)) - .35) / .35, 0, 1)  # a third of a semitone is a person; a whole one is the wrong note, and leaving it isn't raw
            want[k] *= 1 + (.95 / max(strength, .05) - 1) * wrong if strength < .95 else 1
    g = lambda v: gaussian_filter1d(v, 7)
    return strength * np.where(g(sure) > .02, g(want * sure) / np.maximum(g(sure), .02), 0) * np.clip(g(sure) * 1.4, 0, 1)


def ears(y):
    """What a stretch of sound is like, for finding the same place in another take: how loud it is in twelve bands."""
    f = np.fft.rfftfreq(1024, 1 / SR)
    h = SR // GRID
    x = np.lib.stride_tricks.sliding_window_view(np.pad(y, 512), 1024)[::h] * np.hanning(1024)
    P = np.abs(np.fft.rfft(x)) ** 2
    e = np.geomspace(100, 11000, 13)
    v = np.stack([P[:, (f >= a) & (f < b)].mean(1) if ((f >= a) & (f < b)).any() else np.zeros(len(P)) for a, b in zip(e, e[1:])], 1)
    v = 10 * np.log10(v + v.max() * 1e-6)
    v = v - v.max()
    return np.concatenate([v / 12, np.gradient(v, axis=0) / 2.5], 1)


def lined_up(y, like, reach=.14):
    """For every 5 ms of `like`, which second of y has the same thing in it. Both start at the same time."""
    a, b = ears(like), ears(y)
    n, w = len(a), int(reach * GRID)
    b = b[:n] if len(b) >= n else np.pad(b, ((0, n - len(b)), (0, 0)), "edge")
    D = np.full((n, 2 * w + 1), 1e9)
    for j in range(2 * w + 1):
        s = np.arange(n) + j - w
        ok = (s >= 0) & (s < n)
        D[ok, j] = np.abs(a[ok] - b[s[ok]]).mean(1)
    D += .002 * np.abs(np.arange(2 * w + 1) - w)
    C, back = D[0].copy(), np.zeros((n, 2 * w + 1), "i1")
    for i in range(1, n):  # it may hurry or wait, but not both at once
        c = np.stack([np.r_[1e9, C[:-1]] + .05, C, np.r_[C[1:], 1e9] + .05])
        q = c.argmin(0)
        back[i] = q - 1
        C = c[q, np.arange(2 * w + 1)] + D[i]
    j, path = int(C.argmin()), np.zeros(n)
    for i in range(n - 1, -1, -1):
        path[i] = j - w
        j += back[i, j]
    return np.maximum.accumulate((np.arange(n) + gaussian_filter1d(median_filter(path, 9), 4)) / GRID)


# the notes other people would sing

def harmony(lines, chords, side=1, top=72, low=45, key=None):
    """The lines a second voice sings against these. chords: a function, song seconds -> the pitch classes of the chord there. side: 1 over him, -1 under.
    It keeps to the chord, three to nine semitones away, and moves as little as it can. The words, the times and the bends are the lead's."""
    notes = [n for l in lines for n in l.notes]
    key = set(key or set().union(*[chords(n.start + .05) for n in notes]))
    rows = []
    for n in notes:
        c = chords(n.start + min(.12, (n.end - n.start) / 2))
        long = min(2, .5 + 2 * (n.end - n.start))
        near = {3: 0, 4: 0, 5: .3, 6: 1.5, 7: .5, 8: .6, 9: .9}
        opts = [(n.pitch + side * d, near[d] + long * (0 if (n.pitch + side * d) % 12 in c else .9 if (n.pitch + side * d) % 12 in key else 9) + .6 * max(0, n.pitch + side * d - top) + .6 * max(0, low - n.pitch - side * d)) for d in near]
        rows.append(opts)
    best, back = [v for _, v in rows[0]], []
    for a, b in zip(rows, rows[1:]):
        c = [[best[i] + .22 * abs(q - p) for i, (p, _) in enumerate(a)] for q, _ in b]
        back.append([int(np.argmin(r)) for r in c])
        best = [min(r) + v for r, (_, v) in zip(c, b)]
    i, picks = int(np.argmin(best)), []
    for r, b in zip(rows[::-1], [*back[::-1], None]):
        picks.append(r[i][0])
        i = b[i] if b else 0
    it = iter(picks[::-1])
    from dataclasses import replace
    return [change(l, [replace(n, pitch=next(it)) for n in l.notes]) for l in lines]


def chords_of(sheet, table):
    """harmony() wants to know what the band is on: chords_of(SHEET, CHORDS) from a song's own score.py."""
    from bisect import bisect_right
    s = sheet.score
    bars = [s.at(b) for b in range(s.total)]
    kept = [{p % 12 for p in table[sheet.cells["chords", b]][1]} for b in range(s.total)]
    return lambda t: kept[max(0, bisect_right(bars, t + 1e-3) - 1)]


def octave(lines, by=-12):
    from dataclasses import replace
    return [change(l, [replace(n, pitch=n.pitch + by) for n in l.notes]) for l in lines]


# the finish

def power(y, a, b, smooth=.012):
    x = sosfiltfilt(butter(3, [a, min(b, SR / 2 * .98)], fs=SR, btype="bandpass", output="sos"), y)
    return gaussian_filter1d(np.sqrt((x[: len(x) // 240 * 240].reshape(-1, 240) ** 2).mean(1)), smooth * GRID)


def grow(g, n):
    return np.interp(np.arange(n), np.arange(len(g)) * 240 + 120, g).astype("f")


def held(y):
    e = loud(y, 50)
    return float(10 * np.log10((10 ** (e[e > e.max() - 20] / 10)).mean()))


def soften(y, amount=.7, over=-9.):
    """The s's: only while there is one, and only what is over 4.5 kHz."""
    s, v = power(y, 5000, 11000, .004), power(y, 150, 3000, .05)
    level = np.percentile(v, 90)
    much = np.maximum(0, dB(s) - dB(np.maximum(v, level * .5)) - over)
    cut = gaussian_filter1d(-amount * much, .6)
    top = sosfiltfilt(butter(2, 4500, fs=SR, btype="highpass", output="sos"), y).astype("f")
    return y + top * (grow(db(np.maximum(cut, -14)), len(y)) - 1)


# where a voice's loudness is on four records he sent for this (Forrest Nolan, West 22nd, Quarters, Elias Hix), third-octave-wide bands under the whole, dB: the middle of the four. They are within 1 dB of each other from 2 to 4 kHz. It is how men are recorded and mixed in these songs and says nothing about whose throat it is
RECORDS = {100: -42, 160: -20, 250: -9, 400: -6.5, 630: -6.5, 1000: -8.5, 1600: -10.2, 2500: -14.5, 4000: -15, 6300: -17, 10000: -19, 14000: -25}


SUNG = 58.  # the middle note of the men on them


def forward(y, note, much=.75, most=22.):
    """A soft voice in a booth keeps nearly everything under 500 Hz, and over a band that is a man humming behind a door: 23 dB less from 2 to 4 kHz than any of those records. This brings him to where they stand, on his vowels;
    what the mouth does between them is left as it was, or every s would come up with him.
    note: the middle of what he sings. Under 700 Hz a voice is its first few harmonics, and those go where the note goes, so that end of the records is moved to his notes before anything is compared; from 1600 Hz up it is the mouth, and stays."""
    f = np.array(list(RECORDS), float)
    low = np.interp(np.log(f), np.log([700, 1600]), [1, 0]) * (note - SUNG) / 12
    f = f * 2 ** low
    n, y = 4096, y.astype("f")
    k = max(1, len(y) // 1024 - 3)
    F = np.abs(np.fft.rfft(np.stack([y[j * 1024: j * 1024 + n] for j in range(k)]) * np.hanning(n), axis=1)) ** 2
    q = np.fft.rfftfreq(n, 1 / SR)
    voice, lips = F[:, (q > 120) & (q < 3000)].sum(1), F[:, (q > 4000) & (q < 12000)].sum(1)
    F = F[(voice > np.percentile(voice, 95) * .02) & (voice > 4 * lips)].mean(0)
    whole = F[(q > 80) & (q < 16000)].sum()
    has = np.array([10 * np.log10(F[(q >= c / 1.25) & (q < c * 1.25)].sum() / whole + 1e-12) for c in f])
    want = np.clip(much * (np.array(list(RECORDS.values())) - has), -most, most)
    want = np.where(f < 200 * 2 ** ((note - SUNG) / 12), np.minimum(want, 0), want)  # nothing under his own note is his
    grid = np.linspace(0, SR / 2, 1025)
    g = gaussian_filter1d(np.interp(np.log(np.maximum(grid, 40)), np.log(f), want), 3)
    out = oaconvolve(y, firwin2(2049, grid / (SR / 2), db(g)), "same").astype("f")
    s, v = power(y, 4500, 11500, .004), power(y, 120, 3000, .012)
    vowel = np.clip((dB(v) - dB(s) - 4) / 8, 0, 1)
    vowel = grow(gaussian_filter1d(vowel, 1.5), len(y))
    lips = y * db(float(np.interp(6300, f, want)) * .45)
    return out * vowel + lips * (1 - vowel)


def ride(y, at, said, strength=.65, breath=-21.):
    """A hand on the fader, before anything automatic: every syllable goes most of the way to where the line is, a breath sits where it is heard and not noticed."""
    e, c = power(y, 80, 6000, .02), np.arange(len(y) // 240) / GRID + at
    whole = held(y)
    t, g, mine = [], [], {}
    for j in {s.line for s in said}:  # a line that steps back behind the guitar is brought up as a line, before its words are looked at
        k = np.zeros(len(c), bool)
        for s in said:
            if s.line == j:
                k |= (c > s.start - .02) & (c < max(s.end, s.start + .06))
        mine[j] = .8 * (whole - dB(np.sqrt((e[k] ** 2).mean()))) if k.any() else 0
    for s, n in zip(said, [*said[1:], None]):
        a, z = s.start - .02, min(max(s.end, s.note.end), n.start - .02 if n else 1e9)
        k = (c >= a) & (c <= max(z, a + .05))
        if not k.any():
            continue
        h = dB(np.sqrt((e[k] ** 2).mean()))
        want = whole + (.8 if s.note.lean else -1.2) + 8 * (min(s.note.hard, 1.4) - 1) * .5
        t += [a + .03, max(z - .04, a + .04)]
        g += [float(np.clip(mine[s.line] + (want - h - mine[s.line]) * strength, -9, 9))] * 2
    curve = np.interp(c, t, g)
    sung = np.zeros(len(c), bool)
    for s in said:
        sung |= (c > s.start - .09) & (c < max(s.end, s.note.end) + .12)
    e_ = dB(gaussian_filter1d(e, 8))
    curve = np.where(sung, curve, np.clip(whole + breath - e_, -14, 3) * (e_ > whole - 45))
    return y * grow(db(gaussian_filter1d(curve, 5)), len(y))


def weigh(y, at, said, much=.7):
    """Which words he means. Every hand on the fader brings his words closer together, and after four of them "the" was 1 dB under "stay": a listener heard "equal weight on each syllable". On the four records a little word is
    4 to 8 dB under the one it leads to. So this comes last, and puts each word where its note says (hard), counted from the rest of its line. Notes that say nothing (all of them 1) are left as he sang them."""
    if all(abs(s.note.hard - said[0].note.hard) < .01 for s in said):
        return y
    e, c = power(y, 80, 6000, .02), np.arange(len(y) // 240) / GRID + at
    t, g = [], []
    for j in sorted({s.line for s in said}):
        some = [s for s in said if s.line == j]
        has = np.array([dB(np.percentile(e[k], 80)) if (k := (c > s.start) & (c < max(s.end, s.start + .06))).any() else np.nan for s in some])
        want = np.array([24 * np.log10(max(s.note.hard, .1)) for s in some])
        off = (want - np.nanmedian(want)) - (has - np.nanmedian(has))
        for s, x in zip(some, np.nan_to_num(off)):
            t += [s.start, max(s.end - .04, s.start + .03)]
            g += [float(np.clip(much * x, -6, 4))] * 2
    k = np.argsort(t, kind="stable")
    return y * grow(db(gaussian_filter1d(np.interp(c, np.array(t)[k], np.array(g)[k]), 5)), len(y))


def warm(y, drive=1.0):
    """A little of a hot tape: loud vowels grow a second and a third harmonic, quiet ones hardly do."""
    k = db(held(y)) * 5
    lo = band(np.stack([y, y], 1), 90, 5000)[:, 0]
    x = lo / k * (.7 + drive)
    return y + (np.tanh(x + .12) - np.tanh(.12) - x * (1 - np.tanh(.12) ** 2)) * k * .55 * drive


def air(y, much=-3.):
    """What the model leaves out over 12 kHz, made from what he does under it, so it comes and goes with him. Noise added there would be hiss."""
    hi = lambda x, f: sosfiltfilt(butter(6, f, fs=SR, btype="highpass", output="sos"), x)
    src = sosfiltfilt(butter(4, [6000, 11500], fs=SR, btype="bandpass", output="sos"), y)
    env = grow(power(src, 5000, 11600, .003) + 1e-7, len(y))
    new = hi(src * np.abs(src) / env, 11700)
    new *= (src.std() + 1e-9) / (new.std() + 1e-9) * db(much - 8)
    return y + new.astype("f")


def plate(seconds, seed, dark=6500, first=.0):
    """A room that is only smooth: noise that dies away, the top of it sooner than the bottom. Two different ones, for the two ears."""
    rng, n = np.random.default_rng(seed), int(seconds * 1.3 * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    for lo, hi, k in ((180, 500, .8), (500, 1500, 1.), (1500, 4000, .85), (4000, dark, .55)):
        x = sosfiltfilt(butter(2, [lo, hi], fs=SR, btype="bandpass", output="sos"), rng.standard_normal((n, 2)), axis=0)
        out += x * (10 ** (-3 * t / (seconds * k)))[:, None]
    out *= np.minimum(1, t / .006 + .15)[:, None]
    out = np.concatenate([np.zeros((int(first * SR), 2)), out])
    return (out / np.sqrt((out ** 2).sum(0))).astype("f")


def through(x, ir):
    x = x if x.ndim > 1 else np.stack([x, x], 1)
    return np.stack([oaconvolve(x[:, i], ir[:, i]) for i in (0, 1)], 1).astype("f")


def stand(y, pan):
    return y[:, None] * np.sqrt(np.array([1 - pan, 1 + pan], "f"))


class Vocal:
    def __init__(self, N, beat, strength=None, close=1.0, say=print, kind="pop"):
        """beat: seconds. strength: how far the lead is tuned, if not as far as the kind says; the layers always more. close: how much of the low, near part of the voice is left in a verse."""
        self.stems, self.notes, self.used, self.how = {}, [], {}, KINDS[kind]
        self.N, self.beat, self.strength, self.close, self.say = N, beat, self.how["tune"] if strength is None else strength, close, say
        self.rooms = dict(near=plate(.28, 3, 8000, .004) if kind == "pop" else plate(.5, 5, 4800, .007), plate=plate(1.9, 7, 6500, .045), far=plate(3.0, 11, 4200, .02))

    def put(self, name, y, at, end=None):
        out = self.stems.setdefault(name, np.zeros((self.N, 2), "f"))
        k = int(at * SR)
        y = y if y.ndim > 1 else np.stack([y, y], 1)
        y = y[max(0, -k):]
        k = max(0, k)
        y = y[: self.N - k]
        out[k: k + len(y)] += y

    def layer(self, name, takes, lines, lead, at, sung):
        """Somebody else who is also him: tuned closely, his words on top of the lead's words, his consonants left to the lead."""
        have, _ = join(takes)
        y = alike(have.y, lead) if name in ("left", "right") else have.y
        k = int(round((at - have.start) * SR))
        y = y[k:] if k >= 0 else np.pad(y, (-k, 0))
        y = np.pad(y, (0, max(0, len(lead) - len(y))))[: len(lead)]
        p = pitch(y)
        if np.isfinite(p).any():
            when = lined_up(y, lead)
            own = np.arange(len(when)) / GRID
            y = move(y, p, when=when + self.how["loose"] * np.clip(own - when, -.09, .09) - LATE.get(name, 0))
            p = pitch(y)
            y = move(y, p, tune(y, at, lines, .9, p), size=SIZE.get(name, 1))
        y = np.pad(y, (0, max(0, len(lead) - len(y))))[: len(lead)]
        s, v = power(y, 4000, 11500, .004), power(y, 100, 2500, .015)
        if name != "whisper":  # where there is more hiss than voice
            much = np.clip((dB(s) - dB(v) + 6) / 10, 0, 1)
            y = y * grow(db(self.how["lips"] * gaussian_filter1d(much, 1.5)), len(y))
        y = y * grow(np.where(gaussian_filter1d(sung.astype(float), 6) > .05, 1, self.how["gap"]), len(y))
        x = np.stack([y, y], 1).astype("f")
        low = dict(left=170, right=170, low=70, whisper=600, high=300).get(name, 220)
        x = fx(x, pb.HighpassFilter(low), pb.HighpassFilter(low), bell(350, -2.5, .8), comp(held(y) - 4, 3, 4, 90), bell(2800, -2, .7), shelf(7000, -2 if name != "whisper" else -6))
        y = x[:, 0]
        return y * db(-22 - held(y))

    def section(self, lines, lead, layers=None, full=1.0, order=(), want=None, throws=(), hold=0., lift=None):
        """throws: words whose last time in the section is thrown away down the hall. hold: seconds of nothing behind him just before this section, so that it lands.
        lift: dB the others are under where they stand when it begins, and over it when it ends."""
        lift = self.how["lift"] if lift is None else lift
        one, cuts = join(lead, order, want, self.used)
        at, y = one.start, one.y
        said = [h for h in lead if h.take.name == cuts[0][1]][0].said if len(cuts) == 1 else self.who(lead, cuts)
        self.notes.append(f"{lines[0].section}: {', '.join(f'{n} from {t:.1f}s' for _, n, t in cuts)}; layers {' '.join(layers or {}) or 'none'}")
        self.say(self.notes[-1])
        p = pitch(y)
        y = move(y, p, tune(y, at, lines, self.strength, p))
        raw = y
        how = {name: v[0] + (v[1] - v[0]) * full if isinstance(v, tuple) else v for name, v in self.how.items()}
        y = forward(y, float(np.nanmedian(p)), how["front"]) if how["front"] and np.isfinite(p).any() else y
        y = y * db(-22 - held(y))
        y = ride(y, at, said, how["ride"], how["breath"])
        y = soften(y)
        x = np.stack([y, y], 1)
        x = fx(x, pb.HighpassFilter(how["thin"]), pb.HighpassFilter(how["thin"]), bell(210, how["chest"] / max(self.close, .3), .8), bell(420, how["box"], .9), *([bell(1100, how["ring"], .6)] if how["ring"] else []))
        x = fx(x, comp(-24, how["squeeze"], 18, 140))  # three gentle hands instead of one hard one
        y = warm(x[:, 0], how["warm"])
        x = np.stack([y, y], 1).astype("f")
        hard = fx(x, comp(-38, 6, 2, 70))
        x = x + hard * db(how["under"])  # what is quiet comes up, what is loud stays
        x = fx(x, bell(3000, how["edge"], .7), shelf(8000, how["top"]), comp(-20, 1.4 if how["slap"] is None else 1.6, 30, 200))
        y = soften(x[:, 0], .75, -11)
        y = y if how["air"] is None else air(y, how["air"])
        y = weigh(y, at, said) if self.how["front"] else y
        y = y * db(-22 - held(y))
        self.put("dry", y, at)
        c = np.arange(len(y) // 240) / GRID + at
        sung = np.zeros(len(c), bool)
        for s in said:
            sung |= (c > s.start - .06) & (c < max(s.end, s.note.end) + .15)
        back = np.zeros((len(y), 2), "f")
        for name, takes in (layers or {}).items():
            pan, under, needs = self.how["places"][name]
            if full < needs or not takes:
                continue
            q = self.layer(name, takes, takes.lines if hasattr(takes, "lines") else self.lines_of(takes, lines), raw, at, sung)
            g = under + 10 * (full - 1)
            q = q * grow(db(np.interp(c, [said[0].start, said[-1].end], [-lift, lift])), len(q))
            self.put(name, stand(q, pan) * db(g), at)
            back += stand(q, pan) * db(g)
        # where he is standing
        self.put("near", through(np.stack([y, y], 1) + (back if how["slap"] is None else 0), self.rooms["near"]) * db(how["near"]), at)
        send = np.stack([y, y], 1) + back * 1.3
        send = band(send * grow(db(-8 * (power(y, 5000, 11000, .01) > power(y, 200, 3000, .01))), len(y))[:, None], 260, 7000)
        wet = through(send, self.rooms["plate"]) * db(how["plate"])
        self.put("plate", wet, at)
        if how["slap"] is not None:
            slap = np.zeros((len(y) + SR, 2), "f")
            for ear, ms in ((0, 105), (1, 128)):
                k = int(ms * SR / 1000)
                slap[k: k + len(y), ear] += band(np.stack([y, y], 1), 300, 4200)[:, 0]
            self.put("slap", slap * db(how["slap"]), at)
        for w in throws:
            hit = [s for s in said if plain(s.note.word) == plain(w)]
            if hit:
                self.throw(y, at, hit[-1])
        if hold:
            self.hold(at + 0, min(s.start for s in said), hold)
        return self

    def lines_of(self, takes, lines):
        """The notes these takes were asked for."""
        byline = {}
        for s in takes[0].said:
            byline.setdefault(s.line, []).append(s.note)
        return [Line(lines[0].section, j, tuple(notes)) for j, notes in byline.items()]  # they may breathe in other places than the lead

    def who(self, lead, cuts):
        by, out = {h.take.name: h for h in lead}, []
        n = len(lead[0].said)
        for (a, name, _), z in zip(cuts, [*[c[0] for c in cuts[1:]], n]):
            out += by[name].said[a:z]
        return out

    def throw(self, y, at, s):
        """One word goes off down the hall: every beat and a half, darker each time, from the other side."""
        a, z = int((s.start - at) * SR), int((max(s.end, s.note.end) + .08 - at) * SR)
        w = y[max(0, a): z].copy()
        f = min(len(w) // 3, int(.06 * SR))
        w[:f] *= np.linspace(0, 1, f)
        w[-f:] *= np.linspace(1, 0, f)
        out = np.zeros((len(w) + int(self.beat * SR * 8), 2), "f")
        for i in range(1, 5):
            q = band(np.stack([w, w], 1), 350, 3400 * .8 ** i)[:, 0]
            k = int(1.5 * i * self.beat * SR)
            e = out[k: k + len(q)]
            e += stand(q, .75 * (-1) ** i)[: len(e)] * db(-12.5 - 4 * i)
        self.put("throw", out + through(out, self.rooms["far"])[: len(out)] * db(-4), s.start)

    def hold(self, _, first, seconds):
        """Everything of his that is still ringing stops, and there is only the breath he takes."""
        c = np.arange(self.N) / SR
        g = np.interp(c, [first - seconds - .06, first - seconds, first - .03, first - .01], [1, .06, .06, 1]).astype("f")
        for k in ("plate", "slap", "throw", "near"):
            if k in self.stems:
                self.stems[k] *= g[:, None]

    def total(self, leave=()):
        x = sum(v for k, v in self.stems.items() if k not in leave)
        return fx(x, comp(-19, 1.5, 25, 160))  # one hand on all of him, so the stack breathes as one person

    def save(self, folder, name="lead"):
        p = Path(folder) / f"{name}.wav"
        p.unlink(missing_ok=True)  # it may be a link to another version's
        sf.write(p, self.total(), SR, subtype="FLOAT")
        return p


def over(y, music, a, z, clear=5.):
    """A piece of the song with him in it, for a listener: `clear` dB over the band from 500 Hz to 4 kHz while he sings, which is where the records have it (3 to 6 in a chorus, 8 to 12 in a verse)."""
    i, j = int(a * SR), int(z * SR)
    v, b = y[i:j], music[i:j]
    mid = lambda x: power(x.mean(1), 500, 4000, .03)
    e, f = mid(v), mid(b)
    on = e > np.percentile(e, 95) * .1
    g = clear - 10 * np.log10((e[on] ** 2).mean() / ((f[on] ** 2).mean() + 1e-12))
    x = b * .7 + v * db(g) * .7
    return x / max(1, np.abs(x).max() / .95), g


def lend(h, lines, other):
    """A take moved to notes nobody has sung yet, with his mouth left as it is. Good for hearing an arrangement and for a quiet layer; a take really sung there is better."""
    p, c = pitch(h.take.y), None
    c = np.arange(len(p)) / GRID + h.take.start
    s = np.zeros(len(p))
    said = []
    for q, a, b in zip(h.said, *[[n for l in x for n in l.notes if n.word != "~"] for x in (lines, other)]):
        s[(c > min(q.start, a.start) - .06) & (c < max(q.end, a.end) + .3)] = b.pitch - a.pitch
        said.append(type(q)(b, q.line, q.start, q.end, q.clear, q.off))
    return Heard(Take(f"{h.take.name}-lent", move(h.take.y, p, s), h.take.start), said, h.text)


def produce(song, plan, folder, borrow=True, name="lead", kind="pop"):
    """The whole vocal of a song from files. song: its song.score module. plan: {section: dict(start=, lead=[paths, best first], left=[..], right=[..], up=[..] ..., full=, down=, throws=, hold=, order=)}.
    start: the song's second at the files' first sample. down: semitones under the page these takes were sung (0 for a chorus sung out, 12 for the quiet verse).
    borrow: where nobody has sung a harmony, the doubles are lent to it, moved to its notes. Returns the Vocal; lead.wav is in folder."""
    from . import as_written
    from .takes import hear_all
    v = Vocal(song.SCORE.N, song.SCORE.U, kind=kind)
    chords = chords_of(song.SHEET, song.CHORDS)
    for section, how in plan.items():
        how = dict(how)
        start, down = how.pop("start"), how.pop("down", 0)
        lines = [l for l in as_written(song.TUNE, down) if l.section == section]
        above = harmony(lines, chords, 1, 74 - down, 45 - down)
        asked = dict(left=lines, right=lines, up=above, up2=above, top=harmony(above, chords, 1, 77 - down, 45 - down), low=octave(lines), high=octave(lines, 12), whisper=lines)
        asked["top2"] = asked["top"]
        lead = hear_all(how.pop("lead"), start, lines)
        layers = {k: hear_all(how.pop(k), start, asked[k]) for k in PLACES if how.get(k)}
        if borrow and "left" in layers and "right" in layers:
            for k, src in (("up", "right"), ("up2", "left")):
                layers.setdefault(k, [lend(layers[src][0], lines, above)])
        for h in [*lead, *[q for t in layers.values() for q in t]]:
            for _, t, w in h.wrong:
                print(f"  {h.take.name} {t:.2f}s: {w}")
        v.section(lines, lead, layers, **how)
    v.save(folder, name)
    return v
