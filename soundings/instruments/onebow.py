"""One player and one bow: a cello, a fiddle or a viola, near you, that says words.

The recordings are single long bows of one dry instrument with no vibrato. Each is split into the string and the box it stands on (boxes.npz, banks/tools/bowed.py): the string can then be stopped anywhere, slid and shaken,
and the box stays where it is, which is what makes a slide sound like a finger and not like a tape. One bow carries several notes. Between two of them the finger comes down in about 30 ms and the sound
dips about 3 dB, as people do (measured on eleven recordings); a consonant is a deeper dip in the same bow, and a hard one on a word that matters is a new bow. No vibrato but late in a long note, and small."""
import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.fft import next_fast_len
from scipy.ndimage import gaussian_filter1d, uniform_filter1d
from scipy.signal import fftconvolve

from .. import BANKS, SR
from ..sound import band, bell, db, fx, lowpass, render_voice
from . import instrument
from .playing import FULL
from .sings import Word, sings

STEP, LAYERS = 48, 4


@lru_cache(None)
def wood(name):
    """(Hz, dB): the box a note is heard through, its hills and holes held to about 4.5 dB either side of its broad shape. As measured, one overtone stood 30 dB over its neighbour on one note and under it
    on the next: true of that cello, and heard as a honk and a saxophone when the notes are words of one line."""
    z, most = np.load(Path(__file__).with_name("boxes.npz")), HANDS[name].get("most", 4.5)
    broad = gaussian_filter1d(z[name], 12, mode="nearest")
    return z["hz"], broad + most * np.tanh((z[name] - broad) / most)


@lru_cache(None)
def box(name, inside=1):
    """The box as a short sound to be heard through; inside=-1 takes the whole of the measured one away from a recording."""
    size = 16384
    hz, curve = wood(name) if inside > 0 else (lambda z: (z["hz"], z[name]))(np.load(Path(__file__).with_name("boxes.npz")))
    f = np.fft.rfftfreq(size, 1 / SR)
    g = np.interp(np.log(np.maximum(f, 1)), np.log(hz), curve) * inside * np.log(10) / 20
    c = np.fft.irfft(g)  # everything as early as it can be
    c[1: size // 2] *= 2
    c[size // 2 + 1:] = 0
    y = np.fft.irfft(np.exp(np.fft.rfft(c)))[: size // 2]
    return (y * np.hanning(size)[size // 2:]).astype("f")


@lru_cache(None)
def arm(name, much=.85):
    """What the box makes of each note, and the arm that evens most of it out: dB for midi 30 to 100, and the same for how bright it is."""
    (hz, curve), k = wood(name), np.arange(1, 41)
    f = 440 * 2 ** ((np.arange(30, 101) - 69) / 12)[:, None] * k
    ear = -3 * np.log10(1 + (180 / f) ** 2) * 3 + 3 * np.clip(np.log2(f / 1000), 0, 1.5)
    loud = 10 * np.log10((10 ** ((np.interp(np.log(f), np.log(hz), curve) + ear) / 10) / k ** 2).sum(1))
    here = slice(HANDS[name]["open"][1] - 25, HANDS[name]["open"][1] - 8)
    part = 10 ** (np.interp(np.log(f), np.log(hz), curve) / 10) / k ** 2
    shine = 10 * np.log10((part * (f > 1200)).sum(1) + 1e-9) - 10 * np.log10((part * (f <= 1200)).sum(1) + 1e-9)
    return -much * (loud - loud[here].mean()), -.55 * (shine - shine[here].mean())


@lru_cache(None)
def takes(name):
    return json.loads((BANKS / "onebow" / name / "index.json").read_text())


def same_colour(y, row, much=.85):
    """Every recorded bow brought to one string's own fall of 6 dB an octave, a little steeper when it was played softly. What one take had that its neighbour hadn't was heard as another instrument taking over."""
    f0, n = 440 * 2 ** ((row["midi"] - 69) / 12), next_fast_len(len(y))
    X = np.fft.rfft(y, n)
    f, P = np.fft.rfftfreq(n, 1 / SR), np.abs(X) ** 2
    k = np.arange(1, int(min(30, 7000 / f0)) + 1)
    total = np.r_[0, np.cumsum(P)]
    at = lambda hz: np.clip((hz * n / SR).astype(int), 0, len(P))
    loud = 10 * np.log10(total[at(f0 * k * 1.012 + 3)] - total[at(f0 * k * .988 - 3)] + 1e-12)
    want = -(6.02 + (.9, .4, -.1, -.6)[row["layer"]]) * np.log2(k)
    off = loud - want
    o = np.log2(k)
    w = np.exp(-.5 * ((o[:, None] - o[None]) / .28) ** 2)  # broad shapes only: single overtones keep their own life
    off = (w @ off) / w.sum(1)
    off = np.clip(off - np.average(off, weights=1 / k), -14, 14)
    under = 1 / (1 + (.72 * f0 / np.maximum(f, 1)) ** 16)  # the room's rumble below the note, which taking the box away had made louder than the note
    return np.fft.irfft(X * under * 10 ** (-much * np.interp(np.log(np.maximum(f, 1)), np.log(f0 * k), off) / 20), n)[: len(y)]


@lru_cache(maxsize=64)
def string(name, file):
    """A recorded bow without its box, held at one level after its first tenth of a second."""
    x = sf.read(BANKS / "onebow" / name / file, dtype="float32")[0]
    y = same_colour(fftconvolve(x, box(name, -1))[: len(x)], next(r for r in takes(name) if r["file"] == file))
    hop = 480
    e = np.sqrt(uniform_filter1d(y ** 2, 14401, mode="nearest")[::hop] + 1e-14)
    mid = np.median(e[len(e) // 5:])
    even = np.clip(mid / e, .1, 6)
    t = np.arange(len(e)) * hop / SR
    even = even ** np.interp(t, [0, .05, .16], [.55, .7, 1])  # its own way of starting is most of who it is
    return (y * np.interp(np.arange(len(y)), np.arange(len(e)) * hop, even) / mid).astype("f")


def longer(y, need, hz):
    """A recorded bow made to last: it goes back to one second in, at the place there where the string is swinging as it was. Joined anywhere else the two cancel, and the note sinks 9 dB and comes back."""
    f, w = int(.12 * SR), np.linspace(0, 1, int(.12 * SR), dtype="f")
    out, w = y, w * w * (3 - 2 * w)
    while len(out) < need:
        tail = out[-f - 4800: -4800]
        starts = SR + np.arange(int(min(12 * SR / hz, .25 * SR)))
        there = np.lib.stride_tricks.sliding_window_view(y[SR: SR + len(starts) + f - 1], f)[:, ::4]
        a = starts[int(np.argmax(there @ tail[::4] / (np.linalg.norm(there, axis=1) + 1e-9)))]
        out = np.concatenate([out[: -f - 4800], tail * (1 - w) + y[a: a + f] * w, y[a + f:]])
    return out


@dataclass
class Bow:
    """One stroke. notes: [Word]. slides: which notes are slid into."""
    notes: list
    down: bool
    slides: set = field(default_factory=set)
    last: bool = False
    ways: list = field(default_factory=list)  # what each long word does, from LIVES


def strokes(line, down, longest=2.3, many=4):
    """Which words share a bow. A shut mouth on a word that matters turns it, and so does the same note said twice; longest: seconds in one bow. many: notes in one."""
    out = []
    for i, w in enumerate(line):
        shut = 0 if w.more else 1 - w.shut
        new = i == 0 or line[i - 1].rest > .05
        if not new and not w.more:
            here = out[-1].notes
            gone = w.at - here[0].at
            new = (w.key == here[-1].key and shut > .3) or (shut > .8 and w.lean and gone > .25) or gone + w.long > longest or (len(here) >= many and shut > .5)
        if new:
            out.append(Bow([], down))
            down = not down
        out[-1].notes.append(w)
    can = [(w.long, b, j) for b in out for j, w in enumerate(b.notes) if j and w.lean and w.long > .4 and 0 < w.key - b.notes[j - 1].key <= 5 and w.shut > .3]
    if can:
        _, b, j = max(can, key=lambda c: c[0])
        b.slides.add(j)
    out[-1].last = True
    return out, down


def choose(name, key, hard, down, rng):
    """The recording nearest in pitch, then in strength, going the way the bow goes, and with little scratch: they differ by 25 dB in it, the soft ones worst (banks/tools/bowed.py measures the start and the rest)."""
    want = np.clip(hard * 3.2 - .6, 0, 2.6)
    return min(takes(name), key=lambda r: abs(r["midi"] - key) + .9 * abs(r["layer"] - want) + 1.2 * (r["down"] != down)
               + .11 * max(0, r["scratch"][0] + 14) + .13 * max(0, r["scratch"][1] + 30) + rng.uniform(0, .5))


@lru_cache(1)
def hand():
    z = np.load(Path(__file__).with_name("bowhand.npz"))
    return {k: z[k].astype("f4") for k in z.files}


def borrowed(line, rng):
    """For every word a note somebody really bowed that was as long, came from as far, went as far and stood in the same place in its line: which row of bowhand.npz. Notes really played one after another
    are taken together where they fit, so that what one note does to the next comes along."""
    h, n = hand(), len(line)
    cost = np.zeros((n, len(h["long"])))
    for i, w in enumerate(line):
        came, goes = (w.key - line[i - 1].key if i else 0), (line[i + 1].key - w.key if i + 1 < n else 0)
        cost[i] = (3.2 * np.abs(np.log(h["long"] / w.long)) + .16 * np.abs(h["steps"][:, 0] - came) + .16 * np.abs(h["steps"][:, 1] - goes) + 1.1 * ((h["place"][:, 0] == 0) != (i == 0))
                   + 1.4 * ((h["place"][:, 1] == 0) != (i + 1 == n)) + rng.uniform(0, .5, len(h["long"])))
    follows = np.r_[-1, np.where((np.diff(h["who"][:, 0]) == 0) & (np.diff(h["who"][:, 1]) == 1), np.arange(len(h["long"]) - 1), -1)]
    back, best = np.zeros(cost.shape, int), cost[0]
    for i in range(1, n):
        any_ = int(np.argmin(best))
        with_ = np.where(follows >= 0, best[follows], np.inf) - .9
        back[i] = np.where(with_ < best[any_], follows, any_)
        best = cost[i] + np.minimum(with_, best[any_])
    rows = [int(np.argmin(best))]
    for i in range(n - 1, 0, -1):
        rows.append(int(back[i][rows[-1]]))
    return rows[::-1]


def lean(w, last, rng):
    """How one note is leaned on, in dB against its own level, over its length 0-1."""
    if w.long < .34:
        return [0, .3, 1], [-.8, 0, -1.8]
    top = rng.uniform(.3, .5) if w.lean else rng.uniform(.15, .3)
    return [0, top, .75, 1], [-2.6 if w.lean else -1.2, 0, -1.6, -6.5 if last else -3.2]


# what a long word does. shake: of the vibrato. waits: seconds before it. dB: its level, how far it opens towards two thirds of the way through, and its edge
LIVES = dict(plain=dict(shake=.15, waits=.9, level=0, opens=0, edge=-1), opening=dict(shake=.75, waits=.45, level=-1, opens=3.5, edge=0), close=dict(shake=.35, waits=.7, level=-2.5, opens=0, edge=-3),
             last=dict(shake=.12, waits=.5, level=-1.5, opens=0, edge=-2.5))


def lives(rng):
    """One of the first three for each long word in turn, never the same twice running. The last word of all is let go of."""
    was = None
    while True:
        was = str(rng.choice([k for k in LIVES if k not in (was, "last")]))
        yield LIVES[was]


def draw(name, bows, seconds, rng, shake=1.0, grip=1.0, moves=1.0):
    """The strokes of one line as the string alone, (n,)."""
    high, ease_up, dull_up = HANDS[name]["high"]
    n = round(seconds * SR)
    out = np.zeros(n + SR, "f")
    t = np.arange(0, n + SR, STEP) / SR
    drift = np.interp(t, np.arange(0, t[-1] + 1, .35), rng.normal(0, 2.2, int((t[-1] + 1) / .35) + 1))
    told = [w for b in bows for w in b.notes]
    rows, h, turn = (borrowed(told, rng) if moves else []), hand(), 0
    mild = float(np.mean([w.hard for w in told]))
    for k, b in enumerate(bows):
        first, end = b.notes[0], b.notes[-1]
        stop = end.at + end.long * (.8 if end.stops else .94 if b.last or end.rest > .05 else 1.0)
        away = (.045 if end.stops else .16 if end.hums else .11) if b.last or end.rest > .05 else .028
        shut = 0 if first.more else 1 - first.shut
        a = first.at - .02 - .01 * (shut < .5)
        if b.last or end.rest > .05:  # no two words are let go alike
            away *= rng.uniform(.6, 1.9)
            stop = min(stop + rng.uniform(-.06, .05) * min(1, end.long), end.at + end.long + min(.08, end.rest))
        # the pitch the finger gives it
        p = np.full(len(t), float(first.key))
        for j, (was, w) in enumerate(zip(b.notes, b.notes[1:]), 1):
            slow, late = (rng.uniform(.10, .15), .055) if j in b.slides else (.034 if abs(w.key - was.key) < 3 else .02, .012)
            u = np.clip((t - w.at + late) / slow + .5, 0, 1)
            p += (w.key - was.key) * (u * u * (3 - 2 * u))
        for w in b.notes:
            u = t - w.at
            if w.lean and w.long > .3 and w is first:
                p -= rng.uniform(.06, .16) * np.exp(-np.clip(u, 0, None) / .05) * (u > -.1) * (u < w.long)  # found, not pressed like a key
            if w.long > .8 and shake and not moves:
                come = np.clip((u - rng.uniform(.4, .55)) / .6, 0, 1) * np.clip((w.long - u) / .2, 0, 1)
                rate = rng.uniform(4.7, 5.3)
                p += shake * rng.uniform(.07, .11) * come * (np.sin(2 * np.pi * (rate * u + .12 * np.sin(1.7 * u))) - .35)
        mine, turn, shine = rows[turn: turn + len(b.notes)], turn + len(b.notes), np.zeros(len(t))
        own = b.ways or [None] * len(b.notes)
        for w, row, way in zip(b.notes, mine, own):
            on = (t >= w.at) & (t < w.at + w.long)
            u = (t[on] - w.at) / w.long * 63
            inside = np.clip(np.minimum(u, 63 - u) / 9, 0, 1)
            much = shake * np.clip((t[on] - w.at - (way["waits"] if way else .3)) / .5, 0, 1) * (way["shake"] if way else .5) * (w.long > .5)
            p[on] += (.9 * np.clip(np.interp(u, range(64), h["slow"][row] - .7 * np.median(h["slow"][row][16:48])), -30, 30) + .75 * np.interp(u, range(64), h["shake"][row]) * much) * inside / 100
            shine[on] = 1.1 * moves * np.clip(np.interp(u, range(64), h["bright"][row]) / 10, -9, 7) * inside + (way["edge"] if way else 0)
        p += drift / 100
        # the weight of the bow
        g = np.full(len(t), -60.0)
        for j, w in enumerate(b.notes):
            on = (t >= w.at - .06) & (t <= max(w.at + w.long, stop) + .4)
            x, y = lean(w, b.last and w is end, rng)
            level = 17 * np.log10(max(w.hard, .05)) + rng.normal(0, .5)
            if moves:
                x, y = np.linspace(0, 1, 64), np.maximum(.75 * h["loud"][mine[j]] / 10, -12) * moves
                y = gaussian_filter1d(y, 1.5 if w.long <= .8 else 6, mode="nearest")  # a long word keeps the swell and not the stumbles, which are heard as the note breaking
                if own[j]:  # the end of a long word: the arm gives way before the note is over, and the edge goes first
                    over = w is end and b.last and w.rest > 3  # the last word of all
                    ease = np.clip((x - (.25 if over else rng.uniform(.4, .5))) / (.75 if over else .55), 0, 1) ** 1.3 * (11 if over else 5 if w is end and b.last else 3)
                    y = y - ease + own[j]["level"] + own[j]["opens"] * np.sin(np.pi * np.clip(x / 1.3, 0, 1)) ** 2
                    shine[on] -= .5 * np.interp((t[on] - w.at) / w.long, x, ease)
            g[on] = level + np.interp((t[on] - w.at) / w.long, x, y)
        gain = db(g)
        shine += np.clip(np.interp(p, np.arange(30, 101), arm(name)[1]), -6, 6)
        up = np.clip((p - high) / 7, 0, 1)  # high on the neck a singer opens and does not press
        gain *= db(np.interp(p, np.arange(30, 101), arm(name)[0]) - ease_up * up)
        shine -= dull_up * up
        for w in b.notes:  # and doesn't bark
            shine -= (2 + 3 * up) * np.exp(-np.maximum(t - w.at, 0) / .09) * (t > w.at - .03) if moves else 0
        w5 = np.hanning(41)
        gain = np.convolve(np.pad(gain, 20, "edge"), w5 / w5.sum(), "valid")
        for w in b.notes[1:]:
            shut = 0 if w.more else 1 - w.shut
            deep, wide = (0 if moves else 1.8) + 7.5 * shut ** 1.5, .014 + .016 * shut
            gain *= db(-deep * np.exp(-((t - w.at + .012 + .25 * w.early) / wide) ** 2))
        gain *= np.clip((t - a) / (.012 if shut > .6 or not moves else rng.uniform(.015, .055)), 0, 1) * np.where(t > stop, np.exp(-np.maximum(t - stop, 0) / away), 1)
        # which recorded bow, and another string when the line goes far
        groups = [[first]]
        for w in b.notes[1:]:
            mean = np.mean([x.key for x in groups[-1]])
            if abs(w.key - mean) > 4.5 and w is not end or abs(w.key - mean) > 6:
                groups.append([])
            groups[-1].append(w)
        hard = .5 * mild + .5 * float(np.average([w.hard for w in b.notes], weights=[w.long for w in b.notes]))
        for q, group in enumerate(groups):
            key = float(np.average([w.key for w in group], weights=[w.long for w in group]))
            r = choose(name, key, min(1, hard * grip), b.down, rng)
            y0 = string(name, r["file"])
            begin = a if q == 0 else group[0].at - .03
            until = stop + 7 * away if q == len(groups) - 1 else groups[q + 1][0].at + .05
            i = int(begin * SR) // STEP
            m = min(len(t) - i, int((until - begin) * SR) // STEP)
            if m < 4:
                continue
            rate = 2 ** ((p[i: i + m] - r["midi"]) / 12)
            env = gain[i: i + m].copy()
            tt = t[i: i + m]
            if q:
                env *= np.clip((tt - begin) / .03, 0, 1) ** .7
            if q < len(groups) - 1:
                env *= np.clip((until - tt) / .07, 0, 1)
            at = 0.0 if q == 0 else rng.uniform(.5, .9) * SR
            need = at + rate.sum() * STEP + 64
            src = longer(y0, need, 440 * 2 ** ((r["midi"] - 69) / 12))
            x = render_voice(src, np.ascontiguousarray(np.stack([rate, env], 1), "f"), STEP, (m - 1) * STEP, at)
            # the harder it leans the brighter it is
            dark = lowpass(x[:, None], 900, 1)[:, 0]
            lift = db(.25 * np.clip(20 * np.log10(env + 1e-6) - 17 * np.log10(max(hard, .05)), -24, 6) + np.clip(shine[i: i + m], -12, 8))
            x = dark + (x - dark) * np.interp(np.arange(len(x)), np.arange(m) * STEP, lift).astype("f")
            z = i * STEP
            x = x[: max(0, len(out) - z)]
            out[z: z + len(x)] += x
    return out[:n]


def listened(name, x, bows, much=.8):
    """A player hears what came out and gives the next note what it lacked: the tune through its box, every word measured, its weight and its edge brought most of the way to what was meant. What moves inside a word is left alone."""
    told = [(w, way) for b in bows for w, way in zip(b.notes, b.ways)]
    y = band(fftconvolve(x, box(name))[: len(x), None].astype("f"), 150, 7000)
    dark = lowpass(y, 1200, 2)
    got = []
    for w, _ in told:
        cut = slice(max(0, int((w.at + .03) * SR)), int((w.at + max(.08, w.long * .8)) * SR))
        whole, low = float(np.mean(y[cut] ** 2)) + 1e-12, float(np.mean(dark[cut] ** 2)) + 1e-12
        got.append((10 * np.log10(whole), 10 * np.log10(max(whole - low, 1e-12) / low)))
    got, long = np.array(got), np.array([w.long for w, _ in told])
    meant = np.array([17 * np.log10(max(w.hard, .05)) - (0 if w.lean else 3.5 if w.long < .34 else 1) + (way["level"] if way else 0) for w, way in told])
    off, edge = meant - got[:, 0], .5 * meant - got[:, 1]
    middle = lambda v: float(np.average(np.clip(v, *np.percentile(v, (20, 80))), weights=long))
    off, edge = np.clip(much * (off - middle(off)), -9, 14), np.clip(.6 * (edge - middle(edge)), -7, 7)
    t = np.arange(0, len(x) + STEP * 8, STEP * 8) / SR
    curve = lambda v: np.interp(np.arange(len(x)) / SR, t, gaussian_filter1d(v[np.clip(np.searchsorted([w.at - .015 for w, _ in told], t, "right") - 1, 0, None)], 1.2, mode="nearest"))
    soft = lowpass(x[:, None], 1200, 1)[:, 0]
    return ((soft + (x - soft) * db(curve(edge))) * db(curve(off))).astype("f")


def heard(name, x, air=.06):
    """The string through its box, to one microphone near it, and a little of a small room round it."""
    y = fftconvolve(x, box(name))[: len(x)].astype("f")
    y = fx(band(y[:, None], *HANDS[name]["sounds"]), *[bell(*b) for b in HANDS[name]["tone"]])[:, 0]
    out = np.stack([y, y], 1).astype("f")
    for c, times in enumerate(((.0071, .0113, .0197, .0291), (.0083, .0127, .0173, .0317))):  # the nearest walls
        for j, s in enumerate(times):
            k = round(s * SR)
            out[k:, c] += y[:-k] * np.float32(air * 1.6 / (1 + .5 * j) * (-1) ** j)
    return out


def level_one(name, y):
    loud = np.abs(y).max()
    return y if loud == 0 else y * np.float32(db(FULL) * HANDS[name]["gain"])


# sounds: Hz it is heard between. high: the key from which it opens and stops pressing, and how much quieter and duller it is seven keys on. longest, many: how much one bow carries. open: its strings
HANDS = dict(cello=dict(sounds=(60, 7500), longest=2.3, many=4, open=(36, 43, 50, 57), high=(60, 1.2, 2.5), gain=11.5, tone=[(210, 5, .8), (330, 2, .7), (1500, -3.5, .6), (3200, -1.5, .8)]),
             viola=dict(sounds=(115, 8500), longest=2.0, many=4, open=(48, 55, 62, 69), high=(73, 2, 3.5), gain=13.3, tone=[(330, 3, .7), (1450, -4, .7)]),
             violin=dict(sounds=(175, 10000), longest=1.6, many=3, open=(55, 62, 69, 76), high=(70, 3.5, 7), gain=7.4, tone=[(300, 3, .7), (2300, -6, .6), (4500, -3, .7)], most=3))


def play(name, notes, seconds, seed=0, shake=1.0, grip=1.0):
    """Notes that touch are one bow; a gap, or the same note again, is a new one."""
    rng, lines = np.random.default_rng([seed, 41]), []
    rows = sorted((*r, "") if len(r) == 4 else r for r in notes)
    for j, (at, key, long, hard, how) in enumerate(rows):
        near = j and at - (rows[j - 1][0] + rows[j - 1][2]) < .03 and at > rows[j - 1][0] + .02
        w = Word(at, key, long, hard, " ".join("+" + k for k in ("cut", "drone") if k in how), long > .4, "slur" in how or "slide" in how, .0, .82, 0, False, False, 0.0)
        if near:
            lines[-1][-1] = lines[-1][-1]._replace(long=at - lines[-1][-1].at)
            lines[-1].append(w)
        else:
            lines.append([w])
    return tell(name, lines, seconds, rng, shake, grip)


def graced(line, rng, much):
    """A folk hand's small notes: a quick one from above into a word that is leaned on, never the same word twice running; and into any note a part marks cut. It is brushed, not played: shorter and lighter than any note of the tune."""
    out, was = [], True
    notes = {w.key % 12 for w in line}
    for w in line:
        if w.long > .1 and "+cut" in w.word or w.lean and w.long > .28 and not was and not w.more and rng.random() < much:
            up = next((k for k in (2, 1, 3) if (w.key + k) % 12 in notes), 2)
            g = rng.uniform(.042, .058)
            out += [w._replace(key=w.key + up, long=g, lean=False, stops=False, rest=0.0, hard=w.hard * .5), w._replace(at=w.at + g, long=w.long - g, more=True, early=0.0)]
            was = True
        else:
            out.append(w)
            was = False
    return out


def drones(name, bows, much, rng):
    """The open string beside the one being played, where it agrees with every note over it: [Word]. For a whole bow now and then, as an old-time hand does (much), or under the notes a part marks drone."""
    out = []
    for b in bows:
        over = [w for w in b.notes if "+drone" in w.word]
        asked = bool(over)
        if not asked:
            over = b.notes
            if not much or b.notes[-1].at + b.notes[-1].long - b.notes[0].at < .4 or not any(w.lean for w in over) or rng.random() > much:
                continue
        held = [w for w in over if w.long > .15] or over
        good = (0, 3, 4, 5, 7, 8, 9, 10) if asked else (0, 3, 4, 7)
        fits = [k for k in HANDS[name]["open"] if all(2 < w.key - k < 15 and (w.key - k) % 12 in good for w in held)]
        if asked and not fits:  # no open string agrees: a finger laid on the next string, a fifth under the lowest of them
            fits = [k for k in [min(w.key for w in held) - 7] if k >= HANDS[name]["open"][0]]
        if fits:
            out.append(over[0]._replace(key=fits[-1], hard=max(w.hard for w in over) * .26, lean=False, long=(over[-1].at + over[-1].long - over[0].at) * .97, stops=False))
    return out


def tell(name, lines, seconds, rng, shake, grip, graces=0.0, drone=0.0, moves=1.0):
    played, beside = [], np.zeros(round(seconds * SR), "f")
    out, down, life = np.zeros(round(seconds * SR), "f"), True, lives(np.random.default_rng(int(rng.integers(1 << 30))))
    for line in lines:
        rng.random(sum(w.lean and w.long >= .4 for w in line))  # not used: it keeps every performance the one that was judged
        bows, down = strokes(graced(line, rng, graces), down, HANDS[name]["longest"], HANDS[name]["many"])
        under = drones(name, bows, drone, rng)
        for b in bows if moves else []:
            b.ways = [None if w.long <= .8 else LIVES["last"] if w.rest > 3 else next(life) for w in b.notes]
        played += bows
        a = line[0].at - .3
        z = min(seconds, line[-1].at + line[-1].long + 1.6)
        for strings, onto in ((bows, out), ([Bow([w], bows[0].down, last=True) for w in under], beside)):
            if not strings:
                continue
            moved = [Bow([w._replace(at=w.at - a) for w in b.notes], b.down, b.slides, b.last, b.ways) for b in strings]
            x = draw(name, moved, z - a, rng, shake, grip, moves)
            i = round(a * SR)
            x, i = x[max(0, -i):], max(0, i)
            x = x[: len(onto) - i]
            onto[i: i + len(x)] += x
    return level_one(name, heard(name, (listened(name, out, played) if moves and played else out) + beside))


def _known(called, name, low, high, about, **ways_of):
    @instrument(called, low, high, ways=("slur", "slide", "cut", "drone"))
    def one(notes, seconds, seed=0, shake=1.0, grip=1.0):
        return play(name, notes, seconds, seed, shake, grip)
    one.__doc__ = about + " Notes that touch share a bow. cut: a brushed note from above into it. drone: the string beside it sounds too, open where that agrees. shake: how much vibrato, late in long notes only. grip: how hard the bow is held to the string."

    @sings(called, up=0 if name == "cello" else 12, press=1, tires=ways_of.get("tires", 127))
    @sings(ways_of.get("also", called), up=0 if name == "cello" else 12, press=1, tires=ways_of.get("tires", 127))
    def telling(lines, seconds, seed=0, shake=ways_of.get("shake", 1.0), grip=1.0, graces=ways_of.get("graces", 0.0), drone=ways_of.get("drone", 0.0)):
        return tell(name, lines, seconds, np.random.default_rng([seed, 7]), shake, grip, graces, drone)


_known("solo_cello", "cello", 36, 81, "One dry cello near you.", also="cello")  # who has the tune when a song says cello; bowed.py keeps the plain one the finished songs were made with
_known("fiddle", "violin", 55, 91, "One folk fiddle in a small dry room.", shake=.4, tires=79)
_known("viola", "viola", 48, 84, "One viola near you, lower and darker than the fiddle.")
