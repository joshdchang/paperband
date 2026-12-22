"""The singer standing in front of a band, the way a record has her: the hum he likes for a body, a mouth that says where each word starts, and what a studio does to a
lead vocal. close.py is the same person sitting next to you with nobody else playing; use that when she is nearly alone, and this when there is a band.

Measured on four records he sent: a lead has as much between 500 and 1000 Hz as under it and is 5 to 9 dB down at 1-2 kHz, 10 to 15 at 2-8; hers was 12, 20 and 30 down, so guitars
filled the hole. They start 1.3 to 1.9 notes a second clearly (hers .3 to 1), move 8 to 14 dB inside a line (hers 4), and in a chorus stand 4 to 8 dB wide (hers 25)."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace

import numpy as np
from scipy.signal import butter, sosfilt

from .. import SR, ledger
from ..sound import band, bell, comp, db, fx, level, put, room, shelf, trim
from . import hum, singer
from .close import span
from .mouth import VOWEL
from .throat import RATE, blur


ROUND = dict(er=[(540, 1290, 2450)])  # singers drop the r: held, it bunches everything at 1.4 to 2 kHz, and WORD and HEARD came out as a trombone


@dataclass(frozen=True)
class Way:
    """How she sings one section."""
    bright: float = .46  # 0 is a hum behind a hand, 1 is somebody singing out
    open: float = .96  # how far the mouth opens
    dark: float = 1.1  # how much of the edge goes when she is quiet or low. Under .6 two listeners heard brass and an accordion
    hum: float = 1.6  # how much of the hum is under it: 2.5 is close and dark, .5 is all voice, which a listener took for a bowed string
    speak: float = .35  # how much of each word's first sound is there: made by the shape of the mouth and the breath stopping
    breath: float = -14  # dB more or less of the hiss in s and t. At 0 it was heard as stuck on
    air: float = .1  # breath where a note starts and stops. At .5, under the lift a band needs, it was the scratchiest thing in the song
    grain: float = .35  # how much every overtone flickers by itself: 1 is a bow on a string, 0 an organ
    presence: float = .5  # 0 to 1, how much is lifted at 1-5 kHz so she is heard through guitars
    late: float = 0.0  # seconds behind the beat
    twice: float = -60  # the same line sung again on each side, dB under her; -60 is nobody
    glitter: float = -60  # dB of a top made from her own voice; at -5 it is brass
    wet: float = -17  # the long room she is in, dB under her


def hiss(b, n, seed):
    """The breath in s and t and f. Quiet, soft at both ends, never under a vowel."""
    rng, out = np.random.default_rng(seed), np.zeros(n, "f")
    for at, long, lo, hi, g in b.hiss:
        i, m = round(at * SR), round((long + .012) * SR)
        if i < 0 or i + m > n:
            continue
        z = sosfilt(butter(2, [lo * rng.uniform(.93, 1.07), hi], fs=SR, btype="bandpass", output="sos"), rng.normal(size=m + 960))[960:]
        up = min(.35 * long, .02)
        out[i: i + m] += (trim(z / z.std(), up, .014) * db(g + rng.normal(0, 1))).astype("f")
    return out


def top(y, amount):
    """The glitter over a voice. Made from her own 2-5 kHz, so it opens and shuts with her and there is no noise in it."""
    x = band(y, 1900, 5200)
    e = np.abs(x).max() + 1e-9
    return y + db(amount) * band(np.tanh(3.2 * x / e) * e * .5 + .35 * np.abs(x), 5200, 15000)


def one(b, seed, way, size=1.0):
    """One pass by one person, near the microphone, about .1 rms while she sings."""
    y = singer.sing(b, seed, size=size, bright=way.bright, open_=way.open, dark=way.dark, fat=.3, air=1.2 * way.air, grain=way.grain)
    h = hum.close(b, seed=seed, low=.2, wide=.55, clear=.2, edge=.06, air=.8 * way.air, grain=way.grain)[: len(y)]
    y = y[: len(h)]
    lips = np.interp(np.arange(len(y)) / SR, np.arange(len(b.lips)) / RATE, blur(b.lips, .03)).astype("f")[:, None]
    y = np.stack([y, y], 1) / (y.std() + 1e-9) * (1 - .7 * lips) + way.hum * (1 - .25 * lips) * h / (h.std() + 1e-9)
    y = y / (np.sqrt((y[np.abs(y) > .05 * np.abs(y).max()] ** 2).mean()) + 1e-9) * .1
    return y + .1 * db(way.breath) * hiss(b, len(y), seed + 3)[:, None] if way.breath > -40 and b.hiss else y


def studio(y, way):
    """What is done to a lead vocal: the mud out, held gently, presence."""
    p = way.presence
    y = fx(band(y, 85, 17000, 2), bell(300, -1 - 2 * p, .8), bell(820, -1.5 + 4 * p, .7), bell(1700, 5 * p, .7), bell(3000, 1.5 + 5 * p, .7), shelf(7000, 4 * p), comp(-20, 2, 12, 120))
    return top(y, way.glitter) if way.glitter > -40 else y


def _wander(n, seed):
    z = blur(np.random.default_rng(seed).normal(size=n), .22)
    return z / z.std()


def _section(job):
    rows, seed, way, vary, reach, hard, who, shift, size = job
    VOWEL.update(ROUND)  # only in here: this runs in a process of its own
    a, z = span(rows)
    a = max(0, a)
    b = singer.performance(rows, a, z - a, seed, way.late + shift, 1.0 if who == 0 else 1.6, vary=vary, reach=reach, speak=way.speak * (1 if who == 0 else .55), gentle=.6, fall=.3)
    t, h = np.arange(len(b.force)) / RATE + a, np.ones(len(b.force))
    for r, v in zip(rows, hard):
        h[(t >= r[0][0] - .12) & (t < r[-1][0] + r[-1][2] + .15)] = v
    h = blur(h, .05)
    b = replace(b, force=b.force * h, hiss=[(at, d, lo, hi, g + (20 * np.log10(max(.2, h[min(len(h) - 1, int(at * RATE))])))) for at, d, lo, hi, g in b.hiss] if who == 0 else [])
    # a high note takes more out of her than a low one: she pushes, and the sound gets harder, not only higher
    home = np.median([p for r in rows for _, p, d, *_ in r])
    b = replace(b, force=np.clip(b.force * (1 + .035 * np.clip(b.pitch - home, -4, 9)), 0, 1.3))
    if who:
        # never a fixed distance from her: three voices a few cents apart are an accordion
        b = replace(b, pitch=b.pitch + .09 * _wander(len(b.pitch), 61 + who))
    return a, one(b, 341 + 97 * who, way, size)


def lead(s, tune, how, seed=841, vary=.6, reach=.03, touch=None, vol=-20, who="lead"):
    """how: {section: Way}. touch: {(section, line): how hard she sings it}, 1 if left out. The marks in singer.py say what she does with single notes.
    One person in the middle and, where the section says so, herself again on each side."""
    out, jobs, where = np.zeros((s.N, 2), "f"), [], []
    for name, way in how.items():
        rows = [r for k, r in tune if k == name]
        if not rows:
            continue
        for r in rows:
            for t, p, d, *_ in r:
                ledger.note(who, t, p, d)
        hard = [(touch or {}).get((name, j), 1) for j in range(len(rows))]
        for w, (shift, size) in enumerate(((0, .97), (.011, 1.03), (.019, .94))):
            if w == 0 or way.twice > -50:
                jobs.append((rows, seed + 31 * w, way, vary, reach, hard, w, shift, size)), where.append((way, w))
    with ProcessPoolExecutor(4) as crew:
        for (way, w), (a, y) in zip(where, crew.map(_section, jobs)):
            y = studio(y, way)
            if w == 0:
                g = db(vol - level(y))
                put(out, y * g, a)
                wet = band(y * g, 260, 8500)
                pre = np.zeros((round(.034 * SR), 2), "f")
                put(out, room(np.concatenate([pre, wet]), 1.9, 1.1, 7000), a, way.wet + 6)
            else:
                y = fx(y, bell(260, -4, .7), shelf(5000, -2))
                put(out, y * db(vol - level(y)), a, way.twice, (-.85, .85)[w - 1])
    return out
