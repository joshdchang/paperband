"""Our own break: one person plays two bars on the live kit, it is taken down to one slightly dirty recording, played back faster than it was played, and cut up.

    chop(s, page, "brk", source(PATTERN, bpm=138))

On the page a character is a place in the two bars that were played: 0-9 then a-v, a sixteenth each. It starts the recording there and '-' lets it run on, so whatever the drummer did next comes
along: "0---------------|g---------------" is the two bars as played, "0---4-0-4---a-c-" is somebody with a sampler. '.' is a hand on it. A bar of 32 characters rolls.
Three rows may sit under it: "brk!" how hard, 1 to 9 (softer is darker too); "brkt" how it is tuned, 5 as it is and a tone a step from there; "brkr" with an r where a piece plays backwards.

What makes it a break and not a drum machine is in the source: one room, ghost strokes, and the tail of every stroke still under the next one."""
from dataclasses import dataclass

import numpy as np
import soxr

from .. import SR
from ..band import drummer
from ..sound import band, bell, comp, db, fx, put, shelf, silence

PLACES = "0123456789abcdefghijklmnopqrstuv"
HOW = dict(kick=6.5, snare=6, toms=4.5, over=-3.5, hats=-10, air=5)  # dB, before the squeeze


@dataclass(frozen=True)
class Source:
    y: np.ndarray  # (n, 2), already at the speed it will be heard
    at: tuple  # seconds where each sixteenth starts, a hair before its stroke
    hits: tuple  # what was asked for: (place, drum, how hard)


def source(pattern, bpm=138, to=170, seed=11, loose=.5, ghosts=.6, note=58, tone=196, room=.62, dirt=1.0, low=70, ring=(), **drum):
    """pattern: {drum: "9.....7.|...": 1 to 9, two bars of sixteenths}. bpm: how fast it was played; to: how fast it is wanted, and everything goes up in pitch by that much. ring: Hz, as heard, of anything
    that whistles on every stroke (a half-open hat has one note, and round a loop it becomes a squeak). drum: anything else drummer.play takes, such as cloth=0 for a snare that rings."""
    step = 60 / bpm / 4
    lead = .1
    hits = [(lead + i * step, k, int(c) / 9) for k, row in pattern.items() for i, c in enumerate(row.replace("|", "")) if c not in ". "]
    clock = drummer.steady(60 / bpm, 3, lead)
    # it goes round twice and the second time is kept, so the first stroke has a room already ringing round it
    long = 32 * step
    twice = hits + [(t + long, k, v) for t, k, v in hits]
    clock = drummer.steady(60 / bpm, 5, lead)
    got = drummer.played(twice, clock, seed, loose, ghosts)
    parts = drummer.play(got, lead + 2 * long + 1, seed, note=note, tone=tone, room=room, long=.13, **drum)
    y = sum(parts[k] * np.float32(db(g)) for k, g in HOW.items())
    y = y.mean(1, keepdims=True) * .72 + y * .28  # one pair of microphones, not far apart
    y = fx(y, comp(-26, 3, 6, 90))
    y = y / np.abs(y).max()
    crushed = fx(y, comp(-38, 12, 1.5, 70), bell(240, 2), bell(3200, 3, .6))
    y = y + crushed / np.abs(crushed).max() * .5 * dirt
    y = np.tanh(y * (1 + .5 * dirt)).astype("f")
    grain = soxr.resample(soxr.resample(y, SR, 27000, "MQ"), 27000, SR, "LQ")[: len(y)]  # the top of an old sampler
    y = np.round(grain * 2048 / max(1e-6, np.abs(grain).max())).astype("f") / 2048
    speed = to / bpm
    y = soxr.resample(y, SR * speed, SR).astype("f")
    y = fx(band(y, low, 13500), bell(420, -3.5, .8), shelf(7000, -2), *(bell(f, -22, 14) for f in ring))
    strokes = np.array(sorted(t for t, *_ in got))
    at = []
    for i in range(33):
        g = lead + long + i * step
        near = strokes[np.abs(strokes - g) < .34 * step]
        at.append((min(near) if len(near) else g) / speed - .0025)
    a = round(at[0] * SR)
    y = y[a:] * np.float32(.32 / np.sqrt((y[a: a + SR] ** 2).mean()) * .35)
    return Source(y, tuple(t - at[0] for t in at), tuple((i, k, int(c) / 9) for k, row in pattern.items() for i, c in enumerate(row.replace("|", "")) if c not in ". "))


def chop(s, page, name, src, tail=.012):
    out = silence(s.N)
    n32 = src.at[-1]
    rows = {k: {} for k in "tr"}
    for k in rows:
        for e in page.events(name + k):
            rows[k][e.bar, round(e.beat * 8)] = e.what
    for e in page.events(name):
        i = PLACES.index(e.what)
        t, z = s.at(e.bar, e.beat), s.at(e.bar, e.beat) + e.beats * s.U
        want = round((z - t + .003) * SR)
        tune = rows["t"].get((e.bar, round(e.beat * 8)))
        r = 2 ** ((int(tune) - 5) * 2 / 12) if tune else 1.
        a = round(src.at[i] * SR)
        take = src.y[a: a + int(want * r) + 8]
        if len(take) < int(want * r) + 8:  # round again
            take = np.concatenate([take, src.y[: int(want * r) + 8 - len(take)]])
        if r != 1:
            k = np.arange(want) * r
            take = np.stack([np.interp(k, np.arange(len(take)), c) for c in take.T], 1).astype("f")
        y = take[:want].copy()
        if (e.bar, round(e.beat * 8)) in rows["r"]:
            y = y[::-1].copy()
        v = 1 if e.hard is None else e.hard
        if v < .99:
            y = fx(y, shelf(3500, -9 * (1 - v)))
        m = min(len(y) // 3, round(tail * SR))
        y[-m:] *= np.linspace(1, 0, m, dtype="f")[:, None]
        y[:40] *= np.linspace(0, 1, min(40, len(y)), dtype="f")[:, None]
        put(out, y, t - .0025, 20 * np.log10(max(v, .05)) * .9)
    return out[: s.N]


def heard(s, page, name, src, drums=("kick", "snare"), least=.6):
    """[(seconds, drum, how hard)]: the big strokes that are left after the cutting, for a clean drum to stand under them."""
    out = []
    for e in page.events(name):
        i = PLACES.index(e.what)
        for at, drum, v in src.hits:
            t = src.at[at] - src.at[i]
            if at >= i and drum in drums and v >= least and t < e.beats * s.U - .02:
                out.append((s.at(e.bar, e.beat) + t, drum, v * (e.hard or 1)))
    return sorted(out)


def pieces(src):
    """What is at each place, for writing: (character, seconds long, dB, how bright)."""
    for i, (a, z) in enumerate(zip(src.at, src.at[1:])):
        y = src.y[round(a * SR): round(z * SR)].mean(1)
        f = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2
        yield PLACES[i], z - a, 10 * np.log10((y ** 2).mean() + 1e-12), float((f * np.fft.rfftfreq(len(y), 1 / SR)).sum() / f.sum())
