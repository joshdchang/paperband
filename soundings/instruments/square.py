"""Many people on one side of a room, singing syllables with everything they have. Made for shape-note singing; good for any crowd that sings rather than chants.

    side(s, rows, seats("tenor", 9, pan=0))     rows as page.sings("tenor", 56) gives them; returns (near, room): the voices, and what the walls make of them

A bank is a folder of made-up people singing one syllable at a time (raw goes from the people lane, or anything written the same way: NAME-*.wav beside NAME-*.json with
{"start": s, "units": [[syllable, midi, seconds, which go, when], ..]}). Nobody in it is a real singer.

The first on a bench is somebody you can follow: nearer, a little late, holding on longest. One is always early. The rest run out of breath and come back. What makes it a square and not a choir: straight notes, no vibrato, hard fronts, everybody a little early or late in their own way, some a few cents under, and nobody blending. Each person is one
throat (size), one habit of time, one place on the bench, and never sings the same recording twice running."""
import hashlib
import json
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import soxr

from .. import BUILD, SR, VOICES, ledger
from ..person import vocal
from ..sound import band, bell, comp, db, fx, put, room, shelf, silence
from ..voice import take

PEOPLE = Path(os.environ.get("SQUARE_PEOPLE", VOICES / "people" / "raw"))  # another folder, to try other people
CUSHION, VERSION = .5, 10  # seconds kept round a line; change the number when a line would come out differently
GRID = 200  # frames a second, vocal.move's


@dataclass
class Unit:
    who: str
    syl: str
    midi: float
    y: np.ndarray
    p: np.ndarray  # midi every 5 ms, nan where there is no pitch
    on: float  # seconds into y where the vowel starts
    m: list = None

    def __hash__(self):
        return id(self)


@lru_cache(4)
def bank(folder=str(PEOPLE), whole=.95):
    out = []
    for j in sorted(Path(folder).glob("*.json")):
        w = j.with_suffix(".wav")
        if not w.exists():
            continue
        try:
            y, about = sf_read(w), json.loads(j.read_text())
        except Exception:  # still being written
            continue
        for syl, midi, long, go, at in about["units"]:
            a, z = round((at - about["start"] - .16) * SR), round((at - about["start"] + long + .14) * SR)
            x = y[max(0, a): z]
            if len(x) < .3 * SR or np.sqrt((x ** 2).mean()) < 1e-3:
                continue
            h = take.hear(soxr.resample(x / (np.abs(x).max() + 1e-9) * .7, SR, take.FS).astype("f"))
            p = np.asarray(h.pitch, "d")
            clock = np.asarray(h.clock) if hasattr(h, "clock") else np.arange(len(p)) / GRID
            q = np.arange(int(len(x) / SR * GRID)) / GRID
            k = np.clip(np.searchsorted(clock, q), 0, len(p) - 1)
            p = p[k]
            p = p - 12 * np.round((p - midi) / 12)  # the ear is an octave out now and then; what was asked for says which
            p = np.where(np.abs(p - midi) < 2.5, p, np.nan)
            live = np.isfinite(p)
            if live.mean() < .4 or abs(np.nanmedian(p) - midi) > 1.5:
                continue
            x = x / np.sqrt((x[int(.25 * SR): int(.6 * SR)] ** 2).mean() + 1e-9) * .1
            out.append(Unit(j.stem.split("-")[0], syl, float(np.nanmedian(p)), x.astype("f"), p, .16 if a >= 0 else .16 + a / SR))
    if not out:
        raise SystemExit(f"nobody has sung anything into {folder} yet")
    return out


def sf_read(p):
    import soundfile as sf
    y, sr = sf.read(p, dtype="float32", always_2d=True)
    y = y.mean(1)
    return y if sr == SR else soxr.resample(y, sr, SR)


@dataclass
class Seat:
    who: tuple
    size: float
    cents: float
    late: float
    pan: float
    far: float  # 0 on the front bench, 1 at the wall
    down: int
    seed: int
    hard: float
    mouth: tuple = ()  # ((Hz, dB), ..): what this mouth does to every vowel
    front: bool = False  # the one you can follow
    rough: float = 0.  # every second beat of the cords comes out harder, as it does when somebody pushes


def seats(who, n, pan=0., wide=.35, seed=1, size=1., down=(0,), loose=1.):
    """n people on a side. who: whose recordings they may use. down: octaves they take, in turn: (0, -12) is a tenor bench with women and men on it."""
    rng = np.random.default_rng(seed)
    who = (who,) if isinstance(who, str) else tuple(who)
    spread = rng.permutation(np.linspace(-1, 1, n)) if n > 1 else np.zeros(1)
    build = rng.permutation(np.linspace(-1, 1, n)) if n > 1 else np.zeros(1)
    out = []
    for i in range(n):
        first = i == 0 and n > 2
        mouth = tuple((float(f * rng.uniform(.75, 1.3)), float(rng.uniform(-8, 8))) for f in (480, 1100, 2600))
        late = float(np.clip(rng.normal(.008, .034), -.05, .085)) * loose
        out.append(Seat((who[i % len(who)],), size * (1 + (.05 if first else .14) * build[i]), rng.normal(-3, 13) * loose, .035 if first else -.1 if i == 3 else late, float(np.clip(pan + wide * spread[i], -.95, .95)), 0. if first else float(rng.uniform(.15, 1)), down[i % len(down)], seed * 100 + i, 1.75 if first else float(rng.uniform(.55, 1.1)), mouth, first, float(rng.uniform(.18, .5)) if i % 3 == 1 else 0.))
    return out


def sung(u, target, long, rng, scoop=0., size=1., cents=0., rough=0.):
    """One syllable from the bank on another note, for another length. The front is left as it was; only the vowel is stretched."""
    fr = u.on + .13
    end = len(u.y) / SR - .16
    tail = .14
    keep = max(.02, long - .13 - .05)
    n = round((u.on + long + tail) * GRID)
    t = np.arange(n) / GRID
    have = end - fr
    if keep <= have:
        when = np.where(t < fr + keep, t, end + (t - fr - keep))
        blend = np.clip((t - fr - keep + .03) / .06, 0, 1)  # not a jump
        when = np.where(t < fr + keep, t, t * (1 - blend) + when * blend) if keep > .05 else when
    else:
        when = np.where(t < fr, t, np.where(t < fr + keep, fr + (t - fr) * have / keep, end + (t - fr - keep)))
    when = np.minimum(when, len(u.y) / SR - .005)
    p = np.interp(when * GRID, np.arange(len(u.p)), np.where(np.isfinite(u.p), u.p, u.midi))
    drift = np.interp(t, np.linspace(0, t[-1] + .01, max(3, round(t[-1] / .11))), rng.normal(0, .13, max(3, round(t[-1] / .11))))
    want = target + cents / 100 + drift - scoop * np.exp(-np.maximum(t - u.on + .02, 0) / .045)
    if u.m is None:
        u.m = vocal.marks(u.y.astype("d"), u.p)
    y = vocal.move(u.y, u.p, want - p, when, size, u.m)
    e = np.ones(len(y), "f")
    s = np.arange(len(y)) / SR
    if rough:
        f = 440 * 2 ** ((np.interp(s, t, want) - 69) / 12)
        push = rough * np.interp(s, [0, u.on + .05, u.on + .15, u.on + .6 * long, u.on + long], [0, .2, 1, rng.uniform(.3, 1), rng.uniform(.2, 1.2)])
        y = (y * (1 + push * np.sin(np.pi * np.cumsum(f) / SR + rng.uniform(0, 6)))).astype("f")
    stop = u.on + long
    front = .1 if u.syl in ("sol", "sha") else .8  # thirty people's s is a spray
    swell = rng.uniform(.7, 1.15, 3)  # nobody leans on a note in the same place as his neighbour
    e *= np.interp(s, [0, .01, u.on - .02, u.on + .02, u.on + .35 * long, stop - .03, stop + tail * .7, stop + tail], [0, front, front, *swell, .12, 0]).astype("f")
    return y * e


NEAR = dict(la=("fa", "aa", "ah"), fa=("la", "aa", "ah"), ah=("aa", "la", "fa"), sol=("ow", "oh", "doh"), oh=("ow", "sol"), ooh=("uw", "oh", "ow"), mi=("iy",))  # who hasn't sung the syllable sings what is closest to it


def choose(units, who, syl, midi, last, rng):
    mine = [u for u in units if u.who in who] or units
    say = syl.lower()
    same = next((got for w in (say, *NEAR.get(say, ())) if (got := [u for u in mine if u.syl == w])), None) or [u for u in units if u.syl == say] or mine
    if say in ("la", "fa") and rng.random() < .3:  # not everybody's mouth is on the same letter
        same = same + [u for u in mine if u.syl in ("aa", "fa", "la")]
    pool = sorted(same, key=lambda u: abs(u.midi - midi) + rng.uniform(0, 1.8))[:4]
    pool = [u for u in pool if u is not last] or pool
    return pool[0]


def _line(job):
    """One bench, one line: (near, far), starting CUSHION before its first note. Kept under what it is made of, so only lines that changed are sung again."""
    row, people, scoop, again, about, path = job
    if path.exists():
        return np.load(path)
    units, t0 = bank(*about), row[0][0]
    n = round((row[-1][0] + row[-1][2] - t0 + 2 * CUSHION) * SR)
    out = np.zeros((2, n, 2), "f")
    for seat in people:
        rng, last = np.random.default_rng([seat.seed, again, len(row), round(row[0][1])]), None
        slip = rng.normal(0, .006)
        for t, p, d, syl, lean in row:
            p = p + seat.down
            u = last = choose(units, seat.who, syl.strip(".,!?"), p, last, rng)
            long, wait, odd = d * rng.uniform(.62, 1.12), 0., rng.random()
            if seat.front:
                long = d + min(.3, .3 * d)
            elif d > .6 and odd < .28:  # out of breath
                long = d * rng.uniform(.4, .65)
            elif d > .6 and odd < .4:  # was still breathing, and comes in on the same vowel after the others
                wait = d * rng.uniform(.15, .35)
                long -= wait
            y = sung(u, p, long, rng, scoop * rng.uniform(.6, 1.6) * rng.choice([1, 1, -.6]) if rng.random() < .45 else .08, seat.size * rng.uniform(.96, 1.04), seat.cents, seat.rough)
            if seat.mouth:
                y = fx(np.repeat(y[:, None], 2, 1).astype("f"), *(bell(f, g, 1.1) for f, g in seat.mouth))[:, 0]
            when = t - t0 + CUSHION + seat.late + slip + rng.normal(0, .011) - u.on + .006 * seat.far + wait
            g = 20 * np.log10(seat.hard * rng.uniform(.88, 1.1)) + (0 if lean else -2.5)
            put(out[0], y, when, g - 4 * seat.far, seat.pan)
            put(out[1], y, when, g - 1, seat.pan * .6)
    path.parent.mkdir(parents=True, exist_ok=True)
    new = path.with_name(f"{path.stem}.{os.getpid()}.npy")
    np.save(new, out)
    new.replace(path)
    return out


def side(s, rows, people, about=(), name=None, vol=-20, bright=10., rt=.95, dark=6200, scoop=.5, crew=3, walls=-7.):
    """(near, walls). walls: how loud the room is against the people, dB. about: what to hand bank()."""
    folder = Path(about[0]) if about else PEOPLE
    whose = {w for q in people for w in q.who}
    known, seen, jobs = [(p.name, p.stat().st_size) for p in sorted(folder.glob("*.wav")) if p.name.split("-")[0] in whose], {}, []
    for row in rows:
        rel = [(round(t - row[0][0], 4), p, round(d, 4), w, k) for t, p, d, w, k in row]
        k = repr(rel)
        again = seen[k] = seen.get(k, -1) + 1
        key = hashlib.sha256(repr((VERSION, rel, people, scoop, again, known)).encode()).hexdigest()[:24]
        jobs.append((row, people, scoop, again, about, BUILD / f"square/{key}.npy"))
        if name:
            for t, p, d, *_ in row:
                for down in {q.down for q in people}:
                    ledger.note(name, t, p + down, d)
    if sum(not j[-1].exists() for j in jobs) > 2:
        with ProcessPoolExecutor(crew) as pool:
            got = list(pool.map(_line, jobs))
    else:
        got = [_line(j) for j in jobs]
    near, far = silence(s.N), silence(s.N)
    for (row, *_), y in zip(jobs, got):
        put(near, y[0], row[0][0] - CUSHION)
        put(far, y[1], row[0][0] - CUSHION)
    near = fx(band(near, 90, 13000), bell(420, -2, .8), bell(2900, bright, .75), shelf(7500, 1), comp(-22, 2.5, 4, 80))
    wet = room(far, rt, .62, dark)[: s.N] + .5 * room(far, .28, .3, 7500)[: s.N]
    wet = band(wet, 140, 9000)
    singing = np.abs(near).max(1) > 1e-3
    k, w = (db(v) / (np.sqrt((y[singing] ** 2).mean()) + 1e-9) for v, y in ((vol, near), (vol + walls, wet)))
    return near * np.float32(k), wet * np.float32(w)
