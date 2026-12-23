"""The words, sung by somebody who doesn't exist, on the hum's own line: its pitch, its timing and how hard it leans, one long go from a verse into its chorus.

    y = worded.lead(s, TUNE, HOW, who="tenor", ...)      everything close.lead takes, and who. The hum is the other choice: close.lead with the same
    y = worded.others(s, page.sings("two"), "treble")    somebody beside the lead, straight from the page

who: a singer from banks/people/examples (tenor, boy, deep, uncle, rough are men; treble, girl, alto, high, aunt, gran are women), or "him" (person/who.py). down: semitones under the page; left out, a man is an octave down and a woman where it is written.
seeds: {"v2": 2} sings the go that has v2 in it another time. Nothing is sung twice: takes are kept (person/engine.py). The first time takes a few minutes for every ten seconds.

Blind on Put Your Ear On It, a man this way was 6.5 and 7 of 10 for a person and liked best both times; the hum was 0 and 1. What was named was the seam: sung in two goes, he was somebody else after the pause. So a go ends where the song rests, not where a section does."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import numpy as np

from .. import BANKS, SR, ledger
from ..person import Example, Line, Note, Singer, engine, vocal
from ..measure import level
from ..sound import bell, comp, db, fx
from . import close, singer
from .throat import RATE

MEN = ("tenor", "boy", "deep", "uncle", "rough", "him")
LONG = 43.0  # seconds in one go. Longer and the engine cuts it at a breath
REST = 6.0  # a rest longer than this ends a go
VOL = -23.4  # as loud as close.lead hands a song its lead
FADE = .02
MARKS = "*^!<_=/\\"


def person(who):
    if who == "him":
        from ..person.who import him
        return him()
    at = BANKS / "people/examples"
    return Singer(who, dict(a=Example(at / f"{who}.wav", at / f"{who}.json")))


def goes(tune, begins=(), longest=LONG):
    """The sections, in the order of the song, put together into what is sung at one go: a verse and its chorus belong to one person. begins: sections that start a new go wherever they fall."""
    out = []
    for name in dict.fromkeys(k for k, _ in tune):
        a, z = close.span([r for k, r in tune if k == name])
        if out and name not in begins and z - out[-1][1] < longest and a + .9 - out[-1][2] < REST:
            out[-1][0].append(name)
            out[-1][2] = z
        else:
            out.append([[name], a, z])
    return [names for names, *_ in out]


def rooms(tune, end):
    """[(section, from, to)]: every moment belongs to one section, and they change over in the FADE before the first consonant of the next."""
    spans = sorted((min(r[0][0] for r in rows) - .25, max(r[-1][0] + r[-1][2] for r in rows) + .6, k) for k in dict.fromkeys(k for k, _ in tune) for rows in [[r for q, r in tune if q == k]])
    return [(k, max(0, a), min(z, end, b[0] + FADE)) for (a, z, k), b in zip(spans, [*spans[1:], (np.inf,)])]


def line(b, begin, late, section, index, row, moved, hard=1.0):
    """(what the hum does with one line, as the model wants it; [(from, to, dB)] of each note)"""
    t, notes, loud = np.arange(len(b.pitch)) / RATE + begin, [], []
    for j, ((_, p, _, w, k, *_), (a, _, d, *_)) in enumerate(zip(row, moved)):
        a, p = a + late, round(p)  # a note between two keys is in the bend
        nxt = moved[j + 1][0] + late if j + 1 < len(moved) else np.inf
        end = nxt if nxt - a - d < .03 else a + d
        g = np.arange(-.1, end - a + .03, .02)
        bend = np.clip(np.interp(a + g, t, b.pitch) - p, -14, 14)  # the way in from the note before is part of it, however far that is
        f = b.force[(t >= a + .02) & (t < max(a + .06, end - .03))]
        loud.append((a, end, 20 * np.log10((np.sqrt((f ** 2).mean()) if len(f) else 0) + 1e-3) + 20 * np.log10(hard)))
        notes.append(Note(float(a), float(end), p, w.strip(MARKS), k, 1., tuple((round(float(x), 3), round(float(y), 3)) for x, y in zip(g, bend))))
    return Line(section, index, tuple(notes)), loud


def follow(y, begin, loud, much=.6):
    """Each word as loud beside the others as it is in the hum, most of the way."""
    h = SR // 200
    e = 10 * np.log10(np.convolve(y.astype("d") ** 2, np.ones(1920) / 1920, "same").clip(0)[::h] + 1e-9)
    c = np.arange(len(e)) / 200 + begin
    mine = np.array([np.percentile(e[(c >= a) & (c < max(z, a + .06))], 70) for a, z, _ in loud])
    theirs = np.array([v for *_, v in loud])
    g = np.clip(much * ((theirs - theirs.mean()) - (mine - mine.mean())), -7, 6)
    k, w = np.interp(c, [(a + z) / 2 for a, z, _ in loud], g), np.hanning(21)
    k = np.convolve(np.pad(k, 10, mode="edge"), w / w.sum(), "valid")
    return y * 10 ** (np.interp(np.arange(len(y)) / h, np.arange(len(k)), k) / 20).astype("f")


def finished(y, note, vol=VOL):
    """The balance of a record, words left as uneven as they are, one gentle squeeze."""
    y = vocal.forward(y, note, .7)
    y = fx(np.stack([y, y], 1), bell(7200, -2.5, 1.2), comp(-24, 2.2, 6, 100))
    y = (y * db(vol - level(y))).astype("f")
    k = min(len(y) // 3, round(FADE * SR))
    y[:k] *= np.linspace(0, 1, k, dtype="f")[:, None]
    y[-k:] *= np.linspace(1, 0, k, dtype="f")[:, None]
    return y


def _sung(s, groups, who, seeds, steps, longest=LONG, **how):
    """[[Line, ..], ..] sung, each group in long goes, onto one empty song."""
    out = np.zeros(s.N, "f")
    with ThreadPoolExecutor(engine.SLOTS) as pool:
        for got in pool.map(lambda q: engine.takes(q[0], who, (q[1],), steps, longest=longest + 2, rest=REST, **how), zip(groups, seeds)):
            for (one,) in got:
                at = max(0, int(one.start * SR))
                y = one.y[max(0, -int(one.start * SR)):][: s.N - at]
                out[at: at + len(y)] += y
    return out


def lead(s, tune, how, seed=841, vary=.4, reach=.075, touch=None, gestures=None, who="tenor", down=None, seeds=None, steps=16, sounds=None, begins=(), longest=LONG):
    """close.lead's own arguments, and who is singing. gestures: a Gestures, or its class, and then every section begins with a new one: a section that changes doesn't change the ones after it, and those needn't be sung again.
    sounds: {"unpack": "AH1 N P AE1 K"}, a word said the way you want it. A small word that matters needs a quarter of a second as well: give it some of the note before.
    begins: ("unpack",), a new go starts there, so that what comes after it is one person to the end. longest: seconds in one go, 45 at the very most."""
    down, seeds, touch = (12 if who in MEN else 0) if down is None else down, seeds or {}, touch or {}
    lines, loud = {}, {}
    for name, (bright, wide, low, chest, late) in how.items():
        rows = [r for k, r in tune if k == name]
        if not rows:  # a section she has a way for and nothing to sing in
            continue
        a, z = close.span(rows)
        a = max(0, a)
        for r in rows:
            for t, p, d, *_ in r:
                ledger.note("lead", t, p - down, d)
        moves = gestures() if isinstance(gestures, type) else gestures
        b = (moves.perform if moves else singer.performance)(rows, a, z - a, seed, late, mouth=1.0, clean=1.0, vary=vary, reach=reach)
        moved = moves.moved if moves else rows
        got = [line(b, a, late, name, j, r, m, touch.get((name, j), 1)) for j, (r, m) in enumerate(zip(rows, moved))]
        lines[name] = [replace(q, notes=tuple(replace(n, pitch=n.pitch - down) for n in q.notes)) for q, _ in got]
        loud[name] = [v for _, row in got for v in row]
    groups = goes([(k, r) for k, r in tune if k in how], begins, longest)
    y = _sung(s, [[q for k in g for q in lines[k]] for g in groups], person(who), [next((seeds[k] for k in g if k in seeds), 1) for g in groups], steps, longest, sounds=sounds)
    out, note = np.zeros((s.N, 2), "f"), float(np.median([p for k, r in tune for _, p, *_ in r])) - down
    for name, a, z in rooms([(k, r) for k, r in tune if k in how], s.N / SR):
        i, j = int(a * SR), int(z * SR)
        out[i:j] += finished(follow(y[i:j], i / SR, loud[name]), note)
    return out


def others(s, rows, who, down=None, pan=0.0, vol=VOL, seed=1, steps=16):
    """Lines from the page for somebody else, who bends them by themselves. rows: as page.sings gives them."""
    out = np.zeros((s.N, 2), "f")
    if not rows:
        return out
    down = (12 if who in MEN else 0) if down is None else down
    lines = [Line("others", j, tuple(Note(float(t), float(t + d), round(p) - down, w.strip(MARKS), k) for t, p, d, w, k, *_ in r)) for j, r in enumerate(rows)]
    for q in lines:
        for n in q.notes:
            ledger.note(who, n.start, n.pitch, n.end - n.start)
    y, parts = _sung(s, [lines], person(who), [seed], steps), []
    for q in lines:
        if parts and q.start - parts[-1][1] < 2.5:
            parts[-1][1] = q.end
        else:
            parts.append([q.start, q.end])
    side = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)], "f") * 2 ** .5
    for a, z in parts:
        i, j = max(0, int((a - .3) * SR)), min(s.N, int((z + .4) * SR))
        out[i:j] += finished(y[i:j], float(np.median([n.pitch for q in lines for n in q.notes])), vol) * side
    return out
