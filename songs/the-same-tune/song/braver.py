"""The blended singer again, with more edge and more in mind: one person plays all of it. The same bend, the same breath and one amplifier for the three of them, so that they are one thing; and no two words alike."""
import numpy as np

from soundings import SR, instruments, ledger
from soundings.instruments.guitar import pedalsteel
from soundings.instruments.playing import STEP, bent
from soundings.instruments.sings import words
from soundings.measure import level
from soundings.sound import band, bell, comp, db, filtered_noise, fx, shelf, silence

QUIET = dict(edge=.35, hard=.5, start=.95, hold=.75, body=.62, grit=0.0, size=0.0, under=0, air=-20)
OPEN = dict(edge=.8, hard=.85, start=.8, hold=.95, body=.5, grit=.34, size=.16, under=-12, air=-23)


def closed(w):
    """How far the breath shuts before this word, 0 to 1: nearly all the way for a t, hardly for a vowel. (Word.shut says how open it stays.)"""
    return 0.0 if w.more else 1 - w.shut


def said(rows, way, rng):
    """[[(at, key, long, how hard 0-1, Word, is it the word the line is for)]]: held back, then said."""
    out = []
    for line in words(rows, 1.0):
        top = max(range(len(line)), key=lambda i: (line[i].lean, line[i].long * (1 + .06 * (line[i].key - 50))))
        got = []
        for i, w in enumerate(line):
            big, last = i == top, i == len(line) - 1
            weight = 1.0 if big else .8 if w.lean else .5 if w.long > .2 else .42
            weight *= (1 - .035 * abs(i - top)) * rng.uniform(.88, 1.1)
            late = rng.uniform(.024, .042) if big and i else rng.uniform(.006, .02) if w.lean else rng.uniform(-.016, .002)  # she waits for the one that matters, and hurries to it
            long = w.long
            if w.stops and not big:
                long *= .74
            elif i + 1 < len(line) and closed(line[i + 1]) < .45:
                long += .03  # one goes on into the next
            elif not w.lean and w.long < .5:
                long *= rng.uniform(.84, .97)
            if last:
                long = max(.34, w.long * rng.uniform(.8, .9))
            got.append((w.at + late, w.key, long, float(np.clip(way["hard"] * weight, .12, 1)), w, big))
        out.append(got)
    return out


def body_of(lines, n, way, rng):
    """One throat for all of them: cents and loudness, a point every STEP samples."""
    t = np.arange(n // STEP + 4) * STEP / SR
    slow = lambda every, wide: np.interp(t, (a := np.arange(0, t[-1] + every, every)), rng.normal(0, wide, len(a)))
    cents, loud = slow(.7, 4) + slow(.17, 1.6), np.zeros(len(t))
    for line in lines:
        for i, (at, key, long, hard, w, big) in enumerate(line):
            last, on = i == len(line) - 1, (t >= at - .01) & (t < at + long + .3)
            u = t[on] - at
            soft = closed(w) < .45 and not w.more
            if (big or (w.lean and rng.random() < .45)) and long > .28:  # up into it from under, never twice as far
                deep, quick = (rng.uniform(70, 125), rng.uniform(.05, .085)) if soft else (rng.uniform(18, 40), .03)
                cents[on] -= deep * np.exp(-np.clip(u, 0, None) / quick) * (u < long)
            elif rng.random() < .35:
                cents[on] += rng.uniform(-14, 9) * np.exp(-np.clip(u, 0, None) / .06) * (u < long)
            if long > .75:  # the shake comes late and only there
                come = np.clip((u - rng.uniform(.42, .6)) / .5, 0, 1) * np.clip((long - u) / .15, 0, 1)
                cents[on] += rng.uniform(9, 15) * come * np.sin(2 * np.pi * (rng.uniform(4.6, 5.2) * u + .25 * u * u / max(long, 1)))
            if last:
                cents[on] -= rng.uniform(16, 34) * np.clip((u - long * .72) / (long * .3 + .05), 0, 1) ** 2
            x = np.clip(u / long, 0, 1.4)
            way_up = .55 if long > .5 else .2  # a long one opens
            e = hard * np.interp(x, [0, .04, .14, way_up, 1], [.86, 1, .9, 1 if long > .5 else .92, .42 if last else .72])
            gone = .2 if last or w.hums else .035 if w.stops else .06
            e = np.where(u > long, e * np.exp(-(u - long) / (gone / 2.5)), e) * np.clip((u + .01) / .012, 0, 1)
            loud[on] = np.maximum(loud[on], e)
        turned = max((i for i, x in enumerate(line) if x[2] > .8 and x[5]), default=None)
        if turned is not None and rng.random() < .5:  # a folk singer's turn: the note above, for a moment, in the middle of the long word
            at, key, long, *_ = line[turned]
            u = t - at - long * rng.uniform(.3, .42)
            cents += 200 * np.exp(-(np.clip(np.abs(u - .045) - .022, 0, None) / .014) ** 2)
        for (a, was, long, *_), (b, key, _, _, w, big) in zip(line, line[1:]):  # off the old note early, and still arriving when the new word has begun: the wider and softer the join, the more of it
            far, open_ = key - was, closed(w) < .45
            if not far or b - a - long > .12 or not open_ and rng.random() < .6:
                continue
            much = (1.0 if w.more else .75 if w.lean else .5) * (1 if open_ else .45) * rng.uniform(.6, 1.15) * min(1, 4.5 / abs(far))
            lean, come = rng.uniform(.035, .06), rng.uniform(.035, .07)
            before = np.exp(np.clip(t - b, None, 0) / lean) * (t < b)
            after = np.exp(-np.clip(t - b, 0, None) / come) * (t >= b)
            cents += 100 * far * much * (.42 * before - .55 * after)
        for (a, _, long, *_), (b, *_, w, _) in zip(line, line[1:]):  # the mouth shuts for a moment before a t
            loud *= 1 - (.08 + .75 * closed(w)) * (not w.more) * np.exp(-((t - b + .014) / (.01 + .014 * closed(w))) ** 2)
    k = np.hanning(5)
    return cents, np.convolve(loud, k / k.sum(), "same"), t


def heard(y, lines, n):
    on = np.zeros(n, bool)
    for line in lines:
        for at, _, long, *_ in line:
            on[round(at * SR): round((at + long) * SR)] = True
    return y[:n] / (np.sqrt((y[:n][on] ** 2).mean()) + 1e-9)


def amplifier(y, edge):
    """One little valve amplifier with all of them in it: clean when they are quiet, and it answers when they lean."""
    y = y / (np.sqrt((y ** 2).mean()) + 1e-9) * .16
    hot = band(y, 160, 4200) * (1 + 7 * edge)
    bite = np.tanh(hot + .18 * edge) - np.tanh(.18 * edge)
    bite = band(bite.astype("f"), 180, 5200)
    return y + bite * np.float32(.16 * edge / (.35 + edge) * 1.6)


def grain(y, lines, loud, rng, much):
    """Air and rasp made out of the note, not laid over it ("the key is texture that doesn't sound like noise"). Its own overtones, wakened a little, and then never quite steady: each one trembles, at random, as
    hair on a string or breath past a throat makes it do, but never faster than a fifth of the note's own pitch. So all of it sits on the overtones and goes where they go; between them there is nothing, which is where hiss would be.
    More of it, against the note, when she is soft and as a line gives out, and a rougher moment as a big word begins."""
    n = len(y)
    t = np.arange(n) / SR
    x = y.mean(1)[:n]
    ride = np.interp(t, np.arange(len(loud)) * STEP / SR, loud)
    top = ride.max() + 1e-9
    power = np.add.reduceat(x.astype("d") ** 2, np.arange(0, n, 480)) / 480
    even = x / (np.sqrt(np.interp(t, np.arange(len(power)) * 480 / SR, np.convolve(power, np.ones(5) / 5, "same"))) + .02)
    wake = band(np.tanh(1.7 * even + .35).astype("f"), 900, 7000)  # its own overtones, the even ones too
    shiver = lambda lo, hi: filtered_noise(rng, n, lo, hi).reshape(-1)[:n]
    out = np.zeros(n)
    key = np.median([k for line in lines for _, k, *_ in line])
    fifth = 440 * 2 ** ((key - 69) / 12) / 5
    for lo, hi, amount in ((900, 1700, .8), (1700, 3000, 1.0), (3000, 7000, .8)):  # each part of it shakes by itself
        out += amount * band(wake, lo, hi) * (shiver(6, 22) + 1.2 * shiver(18, fifth))
    out = out * (ride / top) ** .75 * (1.3 - .6 * ride / top)
    for line in lines:
        at, _, long, *_ = line[-1]
        out *= 1 + .9 * np.clip((t - at - long * .4) / (long * .5), 0, 1) * (t < at + long)
        for at, _, long, hard, w, big in line:
            if big or w.lean and hard > .6:
                u = t - at
                out *= 1 + (1.1 if big else .5) * np.clip((u + .01) / .02, 0, 1) * np.exp(-np.clip(u, 0, None) / .11)
    return (out / (np.sqrt((out ** 2).mean()) + 1e-9))[:, None].astype("f") * np.sqrt((y ** 2).mean()) * np.float32(db(much))


def one(rows, n, way, seed):
    rng = np.random.default_rng(seed)
    lines = said(rows, way, rng)
    cents, loud, t = body_of(lines, n, way, rng)
    notes = [x for line in lines for x in line]
    long = n / SR
    for at, key, d, *_ in notes:
        ledger.note("lead", at, key, d)
    with ledger.quietly():
        pick = instruments.play("clean_guitar", [(at, key, min(d, 1.6), min(1, .25 + .8 * v), "flesh" if v < .6 else "") for at, key, d, v, w, _ in notes if not w.more], long, seed=seed, drive=6 + 9 * way["edge"], space=.12)
        # the steel: nearly every word touched again, and where the vowel goes on, the bar goes with it
        row = []
        for line in lines:
            for at, key, d, v, w, big in line:
                if w.more and row:
                    row[-1][1].append((at - row[-1][0] - .05, key))
                    row[-1][2] = at + d - row[-1][0]
                else:
                    row.append([at, [(0, key)], d, min(1, .35 + .6 * v)])
        steel = pedalsteel.play(n, [row], seed, rock=.05, slow=.2, hide=.86, bright=1.0 + .25 * way["edge"], drive=.3 + .5 * way["edge"], scoop=0, treble=1.5, cone=3600 + 900 * way["edge"], wet=.12, far=.05, loose=.8, hold=8)
        low = instruments.play("cello", [(at + .02, key + way["under"], d + .06, .5) for at, key, d, v, *_ in notes], long, seed=3, lift=.4)
        more = instruments.play("driven_guitar", [(at, key, d, .4 + .5 * v, "flesh") for at, key, d, v, *_ in notes], long, seed=seed + 1, drive=15) if way["grit"] else 0
        glow = instruments.play("synth", [(at, key, d, .7) for at, key, d, *_ in notes], long, seed=2, patch="warm", voices=1, wide=.5, glide=.05, shake=(6, 5, 0), cutoff=1100) if way["size"] else 0
    same = lambda y: heard(np.asarray(y, "f"), lines, n)
    mono = lambda y: y.mean(1, keepdims=True)
    ride = np.interp(np.arange(n), np.arange(len(loud)) * STEP, loud).astype("f")[:, None]
    hold = way["hold"] * same(fx(steel[:n], bell(900, -3, .8), bell(260, 1.5, .7)) * ride) + way["body"] * same(fx(low[:n], bell(240, -2, .8), bell(520, 1.5, .7), shelf(1900, -3)) * ride)
    if way["grit"]:
        hold = hold + way["grit"] * same(band(np.asarray(more[:n], "f"), 260, 4800) * ride)
    if way["size"]:
        hold = hold + way["size"] * same(glow[:n] * ride)
    y = mono(hold) + way["start"] * mono(same(fx(pick[:n], shelf(2200, 3), bell(300, -2)) * (.35 + .65 * ride / (ride.max() + 1e-9))))
    y = bent(np.repeat(y.astype("f"), 2, 1), cents, np.ones(len(cents)))
    y = np.concatenate([y, np.zeros((max(0, n - len(y)), 2), "f")])[:n]
    y = amplifier(y + grain(y, lines, loud, rng, way["air"]), way["edge"])
    # and nothing at all while nobody plays: no amplifier waiting, no pickup
    t = np.arange(n) / SR
    there = np.zeros(n)
    for line in lines:
        there[(t > line[0][0] - .06) & (t < line[-1][0] + line[-1][2] + .5)] = 1
    k = np.hanning(2401)
    return y * np.convolve(there, k / k.sum(), "same")[:, None].astype("f"), lines


def lead(s, tune, seed=11):
    """She is in the middle; where it opens there is a second go at the same line each side of her, far back, not quite the same."""
    out = silence(s.N)
    for name, way in dict(verse=QUIET, lift=OPEN, end=QUIET | dict(hard=.42, edge=.25, body=.7)).items():
        rows = [r for k, r in tune if k == name]
        a = max(0, round((rows[0][0][0] - .6) * SR))
        z = min(s.N, round((rows[-1][-1][0] + rows[-1][-1][2] + 2.5) * SR))
        here = [[(t - a / SR, *rest) for t, *rest in r] for r in rows]
        y, _ = one(here, z - a, way, seed)
        if way["under"]:
            with ledger.quietly():
                l, r = (band(one(here, z - a, way | dict(edge=1.0, start=.5), seed + k)[0], 330, 6000) for k in (20, 40))
            both = np.stack([l[:, 0], r[:, 0]], 1)
            y = y + both * np.float32(db(level(y) - level(both) - 10))
        y = fx(y, comp(-22, 1.8, 18, 160))
        out[a:z] += y * np.float32(db(-22 - level(y)))
    return out


def answers(s, tune, seed=5):
    """Somebody who was listening. As a line lets go of a long word, a note over it on another string; and once in each half of the verse, the last thing she said, said back, higher."""
    rng, notes, held = np.random.default_rng(seed), [], []
    for name, line in tune:
        at, key, long, w, lean = line[-1]
        bar = max(b for b in range(s.total) if s.at(b, 0) <= at + .02)
        above = min((m + 12 * o for m in s.chord(bar)[1] for o in (-1, 0, 1) if 3 <= m + 12 * o - key <= 9), default=None)
        if name == "lift" and long > .7 and above:
            held.append((at + long * .3, above, long * .9, .5))
        if name == "end" and long > 1 and above:
            held.append((at + long * .22, above, long * .75, .4))
    said_back = [line for name, line in tune if name == "verse"]
    for j in (1, 3):
        line = said_back[min(j, len(said_back) - 1)]
        start = line[-1][0] + line[-1][2] + .1
        for q, (at, key, long, *_) in enumerate(line[-3:]):
            notes.append((start + at - line[-3][0] + rng.uniform(-.01, .012), key + 12, long * 1.6, (.42, .34, .5)[q], "flesh"))
    long = s.N / SR
    a = instruments.play("clean_guitar", notes, long, seed=seed, drive=7, space=.5, who="answer")
    b = pedalsteel.play(s.N, [[[at, [(0, key - 2), (.12, key)], d, v] for at, key, d, v in held]], seed, who="answer", rock=.1, hide=.97, grow=.25, bright=.8, drive=.4, wet=.5, far=.3)
    return a[: s.N] * np.float32(db(-31 - level(a))), b[: s.N] * np.float32(db(-30 - level(b)))
