"""Who sings: nobody. Instruments have her line until Josh does, and they play the words and not only the notes (Josh, 23 Dec 2026: "use the real instruments to substitute for the voice, in a really refined
great way such that it does not sound too orchestral and i can sub out later for my own voice recording").

A bow, low and dry, tells the verses. A steel has what is said to everybody. A piano with a cloth on its strings has the morning. Where the valley has the tune, bows have it and the steel answers.
What makes it speech: a word is started, not slid into, and how it starts is its first letter: a T is a stop and a new bow, an M hardly lifts. Big words are come to late, small ones hurry after. A word that ends on
a T is over; one that ends open is let go of. A long note leans in and lets go, and only shakes when it is nearly done."""
import numpy as np
import soundfile as sf

from soundings import SR, instruments, ledger
from soundings.instruments.bowed import bow_take
from soundings.instruments.guitar import pedalsteel
from soundings.sound import band, bell, comp, fx, put, render_voice, room, shelf, silence
from soundings.voice.mouth import word
from soundings.voice.throat import blur, ramp
from .score import SCORE as s, SHEET as page, TUNE

CAST = dict(v1="bow", pre="bow", c1="steel", v2="bow", c2="steel", dawn="felt", c3="steel", out="bow")
HARD, HISS = tuple("ptkbdgcq"), ("f", "s", "h", "th", "ch")
ONE_WORD = {("weath", "er"), ("pri", "cots"), ("min", "ute"), ("buck", "et"), ("catch", "es"), ("match", "es"), ("ly", "ing"), ("to", "night")}


def chosen(rows, seed=29):
    """She lingers on some words and hurries past others: a big word is come to late and takes it from the one before; the small ones after it catch up. Never the same amount twice."""
    rng, out = np.random.default_rng(seed), []
    for r in rows:
        at = [q[0] for q in r]
        for j in range(1, len(r)):
            near = min(r[j - 1][2], r[j][2])
            at[j] += min(.05, .22 * near) * (rng.uniform(.35, 1) if r[j][4] else -rng.uniform(0, .7))
        ends = at[1:] + [r[-1][0] + r[-1][2]]
        out.append([(t, p, max(.06, min(d + (q[0] - t), e - t)), *rest) for q, t, e in zip(r, at, ends) for _, p, d, *rest in [q]])
    return out


def front(w, before):
    """How a word starts: (seconds to be there, how nearly silent just before it)."""
    if (before, w) in ONE_WORD:
        return .03, .3
    return (.05, .75) if w.startswith(HISS) else (.016, .93) if w.startswith(HARD) else (.034, .5)


def lets_go(w, d, last):
    """How it ends: (how much of the note is sounding, seconds to be gone)."""
    if w.endswith(("t", "ck", "ts", "p", "k", "d", "ch", "f")):
        return (.9 if d > .4 else .82), .05
    return (.8, .35) if last else (.97, .06)


def bow(rows, low=36, dark=3300, name="vc", seed=5):
    """One player, near, a phrase to a bow. rows: her lines, [(seconds, midi, long, syllable, leaned on)]."""
    out, rng = silence(s.N), np.random.default_rng(seed)
    have = (43, 47, 50, 53, 57, 60, 64, 67)
    for j, r in enumerate(rows):
        a, z = r[0][0] - .1, r[-1][0] + r[-1][2] + .25
        n = round((z - a) * SR)
        t = np.arange(0, n + 96, 48) / SR + a
        base = min(have, key=lambda b: abs(np.mean([q[1] for q in r]) - b))
        raw, sr = bow_take(base, name)
        raw = raw if raw.ndim == 1 else raw.mean(1)
        pitch, loud, was = np.full(len(t), float(r[0][1])), np.zeros(len(t)), ""
        for i, (at, p, d, w, k) in enumerate(r):
            w = word(w)
            ledger.note("lead", at, p, d)
            up, hush = front(w, was)
            if i:
                step = p - r[i - 1][1]
                run = .075 if (was, w) in ONE_WORD else .022 if hush > .6 else .045
                pitch += step * ramp((t - at + run * .7) / run)
            part, gone = lets_go(w, d, i == len(r) - 1)
            top = (1 if k else rng.uniform(.6, .74)) * (1.06 if d > 1 else 1)
            u = np.clip((t - at) / d, 0, 1)
            lean = np.interp(u, (0, min(.5, .16 / d), .55, 1), (.86, 1, .82, .55) if d > .5 else (1, .95, .85, .8))
            mine = top * lean * ramp((t - at + up * .4) / up) * ramp((at + d * part + gone * .5 - t) / gone)
            floor = (1 - hush) * .6 if i < len(r) - 1 else 0  # the bow stays on the string between the words of a line
            loud = np.maximum(loud * (1 - (1 - (1 - hush)) * np.exp(-((t - at + .02) / .02) ** 2)), np.maximum(mine, floor * (t > at) * (t < at + d)))
            if d > .7:  # late, small, and slowing
                pitch += .13 * rng.uniform(.7, 1.2) * ramp((t - at - .45 * d) / .4) * ramp((at + d - t) / .15) * np.sin(2 * np.pi * (5.1 - .5 * u) * (t - at))
            if k and i and d > .4 and p > r[i - 1][1]:  # she reaches for the high ones
                pitch -= .35 * np.exp(-np.maximum(t - at, 0) / .04) * (t > at - .02) * (t < at + d)
            was = w
        pitch += .035 * blur(rng.normal(size=len(t)), .09) / .05
        begin = round((.2 + .05 * (j % 6)) * sr)
        rate = 2 ** ((pitch - base) / 12) * sr / SR
        src, need, f = raw[begin:], int(rate.sum() * 48) + 4800, round(.35 * sr)
        m = np.sin(np.linspace(0, np.pi / 2, f, dtype="f")) ** 2
        while len(src) < need:
            src = np.concatenate([src[:-f], src[-f:] * (1 - m) + raw[begin:begin + f] * m, raw[begin + f:]])
        y = render_voice(src.astype("f"), np.stack([rate, blur(loud, .004)], 1).astype("f"), 48, n)[:, None].repeat(2, 1)
        # pressed, a bow is brighter: the big words have an edge and the small ones none
        edge = np.interp(np.arange(n) / SR, t - a, blur(loud, .02)).astype("f")[:, None]
        y = band(y, 90, dark * .55) * (1 - .6 * edge) + band(y, 90, dark * 1.3) * .6 * edge
        put(out, y / (y[np.abs(y[:, 0]) > .05 * np.abs(y).max()].std() + 1e-9) * .05, a)
    return fx(out, bell(230, -2, .8), comp(-26, 2, 15, 160))


def steel(rows, seed=6):
    """Picked at the front of every word, right on its note, and pulled inside one. The high one of a line is reached for."""
    lane = []
    for r in rows:
        was, tops = "", max((q[1] for q in r))
        reached = False
        for i, (at, p, d, w, k) in enumerate(r):
            w = word(w)
            part, _ = lets_go(w, d, i == len(r) - 1)
            hard = .85 if k else .55
            if (was, w) in ONE_WORD and lane and lane[-1][0] + 1.6 > at and abs(p - lane[-1][1][-1][1]) <= 4:
                lane[-1][1].append((at - lane[-1][0], p))
                lane[-1][2] = at + d * part - lane[-1][0]
            else:
                path = [(0, p)]
                if p == tops and d > .9 and i and not reached:
                    path, reached = [(0, p - 2), (.09, p)], True
                lane.append([at, path, d * part + (.25 if i == len(r) - 1 else 0), hard])
            was = w
    return pedalsteel.play(s.N, [[tuple(q) for q in lane]], seed, who="lead", rock=.13, slow=.2, hide=.45, bright=.95, drive=.25, scoop=1.0, treble=1, cone=3400, wet=.3, far=.15, loose=.6)


def struck(rows, name="piano_felt", by=0, soft=1.0, seed=6, **how):
    out = []
    for r in rows:
        for i, (at, p, d, w, k) in enumerate(r):
            part, _ = lets_go(word(w), d, i == len(r) - 1)
            out.append((at, p + by, d * part + .1, (.68 if k else .42) * soft))
    return instruments.play(name, out, s.N / SR, seed=seed, who="lead", **how)[: s.N]


def even(y, rows, to=.05):
    """As loud as whoever had it before, and silent where nobody has it."""
    hold = np.zeros(s.N + SR, "f")
    for r in rows:
        hold[max(0, round((r[0][0] - .06) * SR)): round((r[-1][0] + r[-1][2] + .45) * SR)] = 1
    k = np.hanning(2401)
    hold = np.convolve(hold, k / k.sum(), "same")[: s.N, None]
    on = y[(hold[:, 0] > .5) & (np.abs(y).max(1) > .04 * np.abs(y).max())]
    return (y * hold * to / (np.sqrt((on ** 2).mean()) + 1e-9)).astype("f")


def long(rows, least=.9):
    """The held words only, each a line by itself."""
    return [[q] for r in rows for q in r if q[2] >= least]


def one(y):
    """One person, in one place."""
    return .8 * y.mean(1, keepdims=True) + .2 * y


def has(who, rows):
    if not rows:
        return silence(s.N)
    low = lambda rr, by: [[(at, p + by, d, w, k) for at, p, d, w, k in r] for r in rr]
    if who == "bow":
        return even(one(bow(rows)), rows)
    if who == "bow+felt":  # something struck starts the word, the bow holds the vowel
        return even(one(even(bow(rows), rows) + .5 * even(struck(rows, close=.3), rows)), rows)
    if who == "felt":
        return even(one(even(struck(rows, close=.35), rows) + .3 * even(struck(rows, by=12, soft=.7, seed=8, close=.35), rows)), rows)
    if who == "felt+bow":
        return even(one(even(struck(rows, close=.35), rows) + .4 * even(bow(long(rows, .7)), long(rows, .7))), rows)
    if who == "steel":  # a bow comes up under the long ones only, and takes them further than a picked string can go
        held = long(rows)
        return even(one(even(steel(rows), rows) + (.4 * even(bow(low(held, -12), seed=9), held) if held else 0)), rows)
    if who == "steel alone":
        return even(one(steel(rows)), rows)
    raise ValueError(who)


def lead():
    out = silence(s.N)
    lines = chosen([r for _, r in TUNE])
    for section, who in CAST.items():
        out += has(who, [r for (k, _), r in zip(TUNE, lines) if k == section])
    return out


def valley():
    """Everybody in the rows has the tune, and she answers. Small, a piano; lit, the bows of two people."""
    rows = chosen(page.sings("crowd"), 31)
    small = [r for r in rows if s.edges("c2")[0] <= r[0][0] < s.edges("c2")[1]]
    lit = [r for r in rows if r[0][0] >= s.edges("c3")[0]]
    out = has("felt", small) if small else silence(s.N)
    if lit:
        a, b = bow(lit, seed=12), bow([[(at + .014, p, d, w, k) for at, p, d, w, k in r] for r in lit], seed=21, dark=4200)
        out += even(a * np.sqrt([1.3, .7]).astype("f") + b * np.sqrt([.7, 1.3]).astype("f"), lit)
    return out


PLAYERS = dict(lead=lead, valley=valley)
