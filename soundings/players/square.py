"""Many people on one side of a room, singing syllables with everything they have. Made for shape-note singing; good for any crowd that sings rather than chants.

    side(s, rows, seats("tenor", 9, pan=0))     rows as page.sings("tenor", 56) gives them; returns (near, room): the voices, and what the walls make of them

The throats are voice/people's (made-up people, one syllable at a time: nobody in it is a real singer). This is the bench: who comes in when, who runs out of breath, and what each of them does with the middle of a
note. One swells while his neighbour thins out, one goes sharp and finds his way back, one opens his mouth as another closes his. In a blind test of eight squares the ones where the held part was one steady thing were
"brass with a choir setting", however different the throats were.

The first on a bench is somebody you can follow: nearer, a little late, holding on longest. One is always early, and one is still on the note when the others have stopped. The rest run out of breath and come back. Straight notes, no vibrato, nobody blending."""
import hashlib
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import gaussian_filter1d

from .. import BUILD, SR, ledger
from ..sound import band, bell, comp, db, fx, put, room, shelf, silence
from ..voice import people as folk

CUSHION, VERSION = .5, 25  # seconds kept round a line; change the number when a line would come out differently


@dataclass
class Seat:
    who: str
    size: float
    cents: float
    late: float
    pan: float
    far: float  # 0 on the front bench, 1 at the wall
    down: int
    seed: int
    hard: float  # dB
    front: bool = False  # the one you can follow
    hangs: bool = False  # still on it when everybody else has stopped
    roam: float = 1.  # how much of his own he makes of a held note


def seats(who, n, pan=0., wide=.35, seed=1, size=1., down=(0,), loose=1., roam=2.2):
    """n people on a side. who: whose throats they may have. down: octaves they take, in turn: (0, -12) is a tenor bench with women and men on it. roam: how far each goes his own way inside a note; at 0 listeners hear one shiny sound, at 1.9 people."""
    rng = np.random.default_rng(seed)
    who = (who,) if isinstance(who, str) else tuple(who)
    spread, build = (rng.permutation(np.linspace(-1, 1, n)) if n > 1 else np.zeros(1) for _ in range(2))
    out = []
    for i in range(n):
        first = i == 0 and n > 2
        late = float(np.clip(rng.normal(.008, .03), -.045, .08)) * loose
        out.append(Seat(who[i % len(who)], size * (1 + (.0 if first else .075) * build[i]), float(rng.normal(-3, 10)) * loose, .03 if first else -.09 * loose if i == 3 else late, float(np.clip(pan + wide * spread[i], -.95, .95)),
                        0. if first else float(rng.uniform(.1, .8)), down[i % len(down)], seed * 100 + i, 2.5 if first else float(rng.uniform(-3.5, 1)), first, i == 4, roam * float(rng.uniform(.6, 1.5))))
    return out


def middle(x, vowel, long, rng, much):
    """What one person does while the note is held: his own swell, his own way off the note and back, his own mouth."""
    n = len(x)
    t = np.arange(n) / SR - vowel
    if long < .3:
        return x
    k = max(3, round(long / .3) + 2)
    at = np.linspace(.04, max(.3, long), k)
    coarse = np.arange(t[0], t[-1] + .01, .005)
    slow = lambda size: np.interp(t, coarse, gaussian_filter1d(np.interp(coarse, at, np.r_[0, rng.normal(0, size, k - 1)]), 10))
    cents = slow(17 * much)
    if rng.random() < .2 * much:  # a long way up, and he hears that he isn't there yet
        cents = cents - rng.uniform(50, 140) * np.exp(-np.maximum(t - .04, 0) / rng.uniform(.07, .2))
    x = np.interp(np.arange(n) + np.cumsum(2 ** (cents / 1200) - 1), np.arange(n), x)
    x = x * db(np.clip(slow(3.2 * much), -9, 5))
    f = rng.uniform(.85, 1.2)
    other = fx(np.repeat(x[:, None], 2, 1).astype("f"), bell(520 * f, -7, 1.), bell(1050 * f, 5, 1.2), bell(2500 * f, -6, 1.) if rng.random() < .5 else bell(2700 * f, 5, 1.2))[:, 0]
    turn = np.clip(.35 + slow(.5 * much) + rng.uniform(-.35, .35), 0, 1)
    return x * (1 - turn) + other * turn


def says(syl, seat, rng):
    """Everybody has his own mouth for "la": wide, plain or nearly "law". A bench that all says the same vowel is a keyboard."""
    syl = syl.strip(".,!?").lower()
    his = np.random.default_rng([seat.seed, 5]).random()
    if syl == "la":
        return "fa" if his < .2 else "ah" if rng.random() < .15 else "la"
    return "oh" if syl == "sol" and his > .75 else syl


def _line(job):
    """One bench, one line: (near, far), starting CUSHION before its first note. Kept under what it is made of, so only lines that changed are sung again."""
    row, bench, again, path = job
    if path.exists():
        return np.load(path)
    t0 = row[0][0]
    n = round((row[-1][0] + row[-1][2] - t0 + 2 * CUSHION) * SR)
    out = np.zeros((2, n, 2), "f")
    for seat in bench:
        rng = np.random.default_rng([seat.seed, again, len(row), round(row[0][1])])
        slip = rng.normal(0, .006)
        for j, (t, p, d, syl, lean) in enumerate(row):
            long, wait, odd = d * rng.uniform(.6, 1.12), 0., rng.random()
            if seat.front:
                long = d + min(.2, .2 * d)
            elif seat.hangs and lean:
                long = d + rng.uniform(.12, .32)
            elif d > .6 and odd < .28:  # out of breath
                long = d * rng.uniform(.45, .7)
            elif d > .6 and odd < .4:  # was still breathing, and comes in after the others
                wait = d * rng.uniform(.15, .35)
                long -= wait
            hard = (1. if lean else .86) * rng.uniform(.9, 1.08)
            who = folk.Who(seat.who)
            size = seat.size * rng.uniform(.98, 1.02)
            y, on = folk.one(seat.who, folk.reach(who, p + seat.down), says(syl, seat, rng), max(.12, long), hard, size, seat.cents, .7, j + seat.seed + again, seat.seed * 7 + again)
            y = y * np.interp(np.arange(len(y)) / SR, [on - .02, on + .01], [.45 if syl.lower().startswith("s") else .8, 1])  # twenty people's s is a spray
            y = middle(y, on, long, rng, seat.roam)
            when = t - t0 + CUSHION + seat.late + slip + rng.normal(0, .01) - on + .006 * seat.far + wait
            put(out[0], y, when, seat.hard - 6 * seat.far, seat.pan)
            put(out[1], y, when, seat.hard, seat.pan * .6)
    path.parent.mkdir(parents=True, exist_ok=True)
    new = path.with_name(f"{path.stem}.{os.getpid()}.npy")
    np.save(new, out)
    new.replace(path)
    return out


def side(s, rows, bench, name=None, vol=-20, bright=3., rt=1., dark=5200, crew=3, walls=-7.):
    """(near, walls). walls: how loud the room is against the people, dB."""
    seen, jobs = {}, []
    have = [(k, len(v["units"])) for k, v in sorted(folk.index().items()) if k in {q.who for q in bench}]
    for row in rows:
        rel = [(round(t - row[0][0], 4), p, round(d, 4), w, k) for t, p, d, w, k in row]
        again = seen[repr(rel)] = seen.get(repr(rel), -1) + 1
        key = hashlib.sha256(repr((VERSION, rel, bench, again, have)).encode()).hexdigest()[:24]
        jobs.append((row, bench, again, BUILD / f"square/{key}.npy"))
        if name:
            for t, p, d, *_ in row:
                for note in {folk.reach(folk.Who(q.who), p + q.down) for q in bench}:
                    ledger.note(name, t, note, d)
    if sum(not j[-1].exists() for j in jobs) > 2 and crew > 1:
        with ProcessPoolExecutor(crew) as pool:
            got = list(pool.map(_line, jobs))
    else:
        got = [_line(j) for j in jobs]
    near, far = silence(s.N), silence(s.N)
    for (row, *_), y in zip(jobs, got):
        put(near, y[0], row[0][0] - CUSHION)
        put(far, y[1], row[0][0] - CUSHION)
    near = fx(band(near, 80, 14000), bell(2900, bright, .75), comp(-22, 2, 8, 120))
    wet = band(room(far, rt, .62, dark)[: s.N] + .5 * room(far, .28, .3, 7500)[: s.N], 140, 9000)
    singing = np.abs(near).max(1) > 1e-3
    k, w = (db(v) / (np.sqrt((y[singing] ** 2).mean()) + 1e-9) for v, y in ((vol, near), (vol + walls, wet)))
    return near * np.float32(k), wet * np.float32(w)
