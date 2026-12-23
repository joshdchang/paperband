"""Acoustic guitar, and one electric that glides.

For a new song say body="wood" to picked and strum: the string model under a hand that phrases, with the tone the records he loves share. The defaults are the older instruments, kept
because finished songs are played on them. Recorded strings, every fret at three strengths from 24-bit originals, were built and heard against it four times and lost every time: "different
recorded sound triggered", "an electric, amplified twang". One string at a time is not a guitar.

strum    a steel-string guitar recorded one string at a time, and a wrist
picked   the string model, for fingerpicking that has to ring through itself
brushed  the string model again, softer and closer, one hand that never stops. For a Leaning score
charted  the string model under a hand learned from other guitarists, from a chart of patterns written as letters
glide    a clean electric sliding between long notes, far away

Hands are written as {chord name: [(sixteenth, shape), ...]}, shapes low string to high: "x32010". A second shape inside the bar
moves one finger, which is most of what makes a repeated pattern bearable."""
import json
from dataclasses import replace
from functools import lru_cache

import numpy as np
import soundfile as sf
from scipy.interpolate import PchipInterpolator

from .. import BANKS, ledger
from ..guitar import STANDARD, Pluck, resonance
from ..guitar.hand import Hand, Planned, force
from ..sound import SR, band, bell, both, comp, db, fx, level, put, render_voice, room, shelf, trim


@lru_cache(None)
def steel(string, layer, midi):
    """One recorded string (0 is the lowest), three strengths."""
    have = {int(p.stem.split("_")[1]): p for p in (BANKS / "acoustic").glob(f"{string}{layer}_*.ogg")}
    near = min(have, key=lambda m: abs(m - midi))
    x, sr = sf.read(have[near], dtype="float32", always_2d=True)
    x = x.mean(1)
    cents = json.loads((BANKS / "acoustic" / "cents.json").read_text())
    off = cents.get(have[near].stem, 0) if isinstance(cents, dict) else 0
    k = np.arange(0, min(len(x) - 2, 4.5 * sr), 2 ** ((midi - near - off / 100) / 12) * sr / SR)
    y = np.interp(k, np.arange(len(x)), x).astype("f")
    first = np.argmax(np.abs(y) > .08 * np.abs(y).max())
    y = y[max(0, first - 40):]
    y[:40] *= np.linspace(0, 1, 40, dtype="f")
    return y / (np.sqrt((y[:round(.25 * SR)] ** 2).mean()) + 1e-9)


def strum(score, hands, play, seed=0, capo=0, who="strum", loud=None, body="cut", **air):
    """play(bar) -> [(sixteenth, how hard 0-1, "D" full down / "d" short down / "u" up, rings?)] or None for a bar of nothing.
    "u3" and "u4" say how many strings an upstroke catches; plain "u" decides by how hard it is. "x" is the hand coming down on all of them.
    Strings ring until they are struck again or the hand comes down. loud: (from, to) in seconds, where the level is set; the whole song if left out.
    body: "cut" stops and starts each string by itself; "wood" is one whole guitar under a hand learned from other guitarists, and takes what swept() takes."""
    if body != "cut":
        return swept(score, hands, play, seed, capo, who, loud, **air)
    rng, out, ring = np.random.default_rng(seed), np.zeros(score.N, "f"), {}
    tuning = [p + capo for p in STANDARD]

    def let_go(s, t, fade):
        if s in ring:
            y, a, g = ring.pop(s)
            i, m, n = round(a * SR), round(fade * SR), min(len(y), max(80, round((t - a) * SR)))
            z = y[: n + m].copy()
            if len(z) > n:
                z[n:] *= np.linspace(1, 0, len(z) - n, dtype="f") ** 2
            z = z[: score.N - i]
            out[i: i + len(z)] += z * g

    for bar in range(score.total):
        got = play(bar)
        if not got:
            for s in list(ring):
                let_go(s, score.at(bar), .25)
            continue
        for six, f, way, rings in got:
            if way == "x":
                for s in list(ring):
                    let_go(s, score.at(bar, six / 4), .05)
                continue
            shape = [x for q, x in hands[score.bars[bar]] if q <= six][-1]
            notes = [(s, tuning[s] + int(c)) for s, c in enumerate(shape) if c != "x"]
            notes = notes if way == "D" else notes[-4:] if way == "d" else notes[::-1][: int(way[1:] or (4 if f > .5 else 3))]
            f *= rng.uniform(.93, 1.06)
            t = score.at(bar, six / 4) + rng.normal(0, .0035) - (.006 if way == "D" else 0)
            width = dict(D=.017, d=.012, u=.010)[way[0]] / max(1, len(notes) - 1) * rng.uniform(.8, 1.25)
            for j, (s, m) in enumerate(notes):
                let_go(s, t + j * width - .002, .012)
                y = steel(s, 1 if f < .45 else 2 if f < .85 else 3, m)
                if not rings:
                    n = round((.055 if s < 3 else .042) * rng.uniform(.8, 1.3) * SR)
                    y = y[: 3 * n] * np.exp(-np.arange(min(len(y), 3 * n)) / n * 1.6).astype("f")
                else:
                    ledger.note(who, t, m, score.long(bar, six / 4, 1))
                ring[s] = (y, t + j * width, f ** 1.3 * rng.uniform(.85, 1.1) * (.8 if s == 0 else 1) * (.9 if way[0] == "u" else 1))
    for s in list(ring):
        let_go(s, score.at(score.total) + 1, .5)
    y = fx(band(both(out), 105, 15000), bell(210, -2.5, .8), bell(2400, 1.5), shelf(5500, 2.5))
    a, z = (round(t * SR) for t in loud or (0, len(y) / SR))
    return fx(y * db(-20 - level(y[a:z])), comp(-20, 2.5, 10, 100))


def near(y, loud=None, air=.16, squeeze=1.7):
    """A guitar in front of one microphone in a small room, (samples, 2). air: how much of the room. squeeze: the ratio of a slow compressor, which is what lets the ringing come up between strokes."""
    a, z = (round(t * SR) for t in loud or (0, len(y) / SR))
    y = both(band(y, 72, 15000))
    y = fx(y * db(-20 - level(y[a:z])), comp(-26, squeeze, 14, 160), bell(200, -1, .8))
    y = y + air * room(y, .55, .5, 5200)
    return y * db(-20 - level(y[a:z]))


def wood(plucks, grips, tuning, n, seed):
    """The string model as one channel. Its own tone has a hole, up to 13 dB less from 500 Hz than from 250 where records have next to none: "less resonant". This fills it."""
    end = n / SR
    plucks = sorted((replace(e, stop=min(max(e.stop, e.start + .15), end - .05)) for e in plucks if e.start < end - .4), key=lambda e: e.start)
    if not plucks:
        return np.zeros(n, "f")
    moves = [(t - .08, .35, old, new) for (_, old), (t, new) in zip(grips, grips[1:]) if old != new and t > .1]
    y = resonance.render(plucks, grips, moves, tuning, n, seed, round_pick=True)
    return fx(y, bell(105, -4, 1.2), bell(330, -2, 1), bell(800, 9.5, .6), bell(2300, 6, .8)).mean(1)


def swept(score, hands, play, seed, capo, who, loud, loose=.65, air=.16, squeeze=1.7):
    """strum() on the whole guitar. loose: how far this hand wanders off the beat, 1 being the six people it was learned from."""
    rng, tuning = np.random.default_rng(seed), tuple(p + capo for p in STANDARD)
    plan, how, stops, grips = [], [], [], []
    for bar in range(score.total):
        got = play(bar)
        if not got:
            stops.append(score.at(bar) + .12)
            continue
        shapes = hands[score.bars[bar]]
        grips += [(score.at(bar, q / 4) - .02, tuple(None if c == "x" else p + int(c) for p, c in zip(tuning, shape))) for q, shape in shapes]
        for six, f, way, rings in got:
            t = score.at(bar, six / 4)
            if way == "x":
                stops.append(t)
                continue
            shape = [x for q, x in shapes if q <= six][-1]
            have = [s for s, c in enumerate(shape) if c != "x"]
            have = have if way == "D" else have[-4:] if way == "d" else have[-int(way[1:] or (4 if f > .5 else 3)):]
            plan.append(Planned(t, six / 4, bar, "up" if way[0] == "u" else "down", tuple(have), "riff", len(have) < 4 or way == "D" and six == 0))
            how.append((tuple(None if c == "x" else p + int(c) for p, c in zip(tuning, shape)), f, rings, score.long(bar, six / 4, 1)))
    out = np.zeros((score.N, 2), "f")
    if not plan:
        return out
    lanes = [[] for _ in range(6)]
    for p, (notes, f, rings, beat), struck in zip(plan, how, Hand.load().perform(plan, rng)):
        off = np.mean([x.time for x in struck]) - p.time
        for x in struck:
            hit = .56 * max(f, .05) ** 1.15 * db(np.clip(x.level, -11, 4))
            lanes[x.string].append((max(0, x.time - off * (1 - loose)), notes[x.string], p.kind == "down", hit, rings, beat))
    grips.sort(key=lambda g: g[0])
    plucks = []
    for s, lane in enumerate(lanes):
        lane.sort(key=lambda r: r[0])
        for (t, m, down, hit, rings, beat), after in zip(lane, [*lane[1:], None]):
            stop = min([after[0] if after else 1e9, *(a for a in stops if a > t + .01), *(a for a, g in grips if a > t + .03 and g[s] != m), t + 9])
            letting = .012 if after and stop == after[0] else .06
            if not rings:
                stop, letting = min(stop, t + rng.uniform(.045, .075)), .03
            ledger.note(who, t, m, beat)
            plucks.append(Pluck(s, m, down, hit, t, max(stop, t + .02), letting, 0))
    n = score.N
    return near(wood(plucks, grips, tuning, n, seed), loud, air, squeeze)


def ringing(strokes, grips, tuning, end, seed):
    """Strokes, [(seconds, string, midi, down?, force)], as sound: a string rings until it is struck again, the finger lifts, or 2.6 seconds."""
    plucks = []
    for j, (t, s, m, down, v) in enumerate(strokes):
        lift = next((a - .018 for a, g in grips if a > t + .01 and g[s] != m), end)
        again = min((a + .009 + .27 * max(0., 1 - w / v) ** 1.5 for a, k, _, _, w in strokes[j + 1: j + 40] if k == s), default=end)
        plucks.append(Pluck(s, m, down, v, t, min(lift, again, end, t + 2.6), .075, 0))
    return resonance.render(plucks, grips, [], tuning, round(end * SR), seed, round_pick=True)


def phrased(strokes, rng, life=1.0, sway=0.0, hears=()):
    """Somebody means it. The top note of what is ringing is the tune: it is leaned on, and what is under it steps back. Strength swells and falls over some four seconds, never twice
    alike, the time leans with it (forward as it grows, a little late as it falls), and now and then a note is nearly missed. Never more than about 25 ms from the beat.
    sway: for a guitar with nobody to keep up with, the most seconds it may run ahead or hold back on top of that. .08 is a lot.
    hears: whoever this guitar is playing under, [(seconds, seconds long, how hard 0-1)]: it eases off while they sing out and steps up into the holes they leave."""
    if not strokes or not life:
        return strokes
    strokes = sorted(strokes, key=lambda r: r[0])
    clock = np.arange(0, strokes[-1][0] + 8, .1)
    turns = np.cumsum(rng.uniform(3.2, 5.2, len(clock)))
    swell = np.sin(2 * np.pi * np.interp(clock, np.r_[0, turns], np.arange(len(turns) + 1)) - .9)
    push = np.gradient(swell, .1)
    drift = np.convolve(rng.normal(0, 1, len(clock) + 14), np.hanning(15) / np.sqrt((np.hanning(15) ** 2).sum()), "valid")[: len(clock)]
    out = []
    for i, (t, s, m, down, v) in enumerate(strokes):
        around = [r[2] for r in strokes[max(0, i - 5): i + 6] if abs(r[0] - t) < .5]
        role = 1.2 if m >= max(around) else 1.05 if m <= min(around) else .76
        g = role * (1 + .13 * np.interp(t, clock, swell)) * np.exp(rng.normal(0, .09)) * (.6 if rng.random() < .04 else 1)
        if hears:
            g *= 1.12 - .42 * max((v2 * min(1, (t - a + .15) / .3, (a + b - t + .1) / .4) for a, b, v2 in hears if a - .15 < t < a + b + .1), default=0)
        late = .0055 * np.interp(t, clock, drift) - .007 * np.interp(t, clock, push) + (.006 if role > 1.1 else 0) + rng.normal(0, .0025)
        out.append((max(0, t + life * float(np.clip(late, -.022, .026)) - sway * float(np.interp(t, clock, np.clip(push / 2, -1, 1)))), s, m, down, v * (1 + life * (g - 1))))
    return out


def plucked(strokes, grips, tuning, end, seed, begin=0.0, air=.16, squeeze=1.7, life=1.0, sway=0.0, hears=()):
    """The same strokes, phrased. A string rings until it is struck again or its finger moves. When a finger comes down on a string that is still ringing, or leaves it, and
    nobody plucks it there, that is a hammer-on or a pull-off: write it as a second shape inside the bar. air, squeeze: near(). life, sway, hears: phrased()."""
    plucks, rng = [], np.random.default_rng(seed + 5)
    strokes = phrased(strokes, rng, life, sway, [(a - begin, b, v) for a, b, v in hears])
    for s in range(6):
        lane = sorted((t, m, down, v, False) for t, k, m, down, v in strokes if k == s)
        own = [(t, g[s]) for t, g in grips]
        for (_, a), (t, b) in zip(own, own[1:]):
            before = [r for r in lane if r[0] < t - .04]
            if a and b and a != b and abs(b - a) <= 3 and before and t - before[-1][0] < .75 and not any(abs(r[0] - t) < .09 for r in lane):
                lane = sorted([*lane, (t + rng.normal(0, .004), b, True, before[-1][3] * (.85 if b > a else .7), True)])
        for (t, m, down, v, soft), after in zip(lane, [*lane[1:], None]):
            moved = min((a - .015 for a, g in own if a > t + .03 and g != m), default=end)
            again = after[0] if after else end
            stop = min(moved, again, end)
            if after and after[4] and after[0] - moved < .05:
                stop = again
            plucks.append(Pluck(s, m, down, v, t, max(stop, t + .03), .006 if after and after[4] and stop == again else .014 if stop == again else .07, 0, soft))
    n = round(end * SR)
    return near(wood(plucks, grips, tuning, n, seed), None, air, squeeze)


def fretted(grips, tune, tuning):
    """The same hands with a tune on top: [(seconds, midi, seconds long)] are held down on the thinnest string that has the note, over whatever chord is there. Returns the hands and [(seconds, string)]."""
    out, own, chord, where = [], {}, None, []
    for t, kind, x in sorted([(a, 0, g) for a, g in grips] + [(a - .012, 1, (a, m, d)) for a, m, d in tune], key=lambda r: r[:2]):
        if kind:
            a, m, d = x
            k = next(k for k in reversed(range(6)) if tuning[k] <= m)
            own[k] = (m, a + d)
            where.append((a, k))
        else:
            chord, own = x, {k: v for k, v in own.items() if v[1] > t + .05}
        out.append((t, tuple(own[k][0] if k in own else chord[k] for k in range(6))))
    return out, where


def picked(score, hands, play, first=0, last=None, seed=0, capo=0, who="picked", misses=False, tune=(), body="model", **air):
    """One continuous performance. tune: [(bar, beat, midi, beats, strength 14-46)], a melody the same hand plays on the top strings while the rest goes on. play(bar) -> [(sixteenth, strength 14-46, strings "65" with 1 the highest, ms late)] or None.
    misses: a stroke that finds only damped strings still moves the hand, which changes every small unevenness after it. Honey in the Wires and
    Gold in the Throat were played that way.
    body: "model" is the string model as Static has it. "wood" is the same strings phrased, with the hole in their tone filled, and takes what plucked() takes."""
    last = last or score.total
    tuning, rng = tuple(p + capo for p in STANDARD), np.random.default_rng(seed)
    begin = max(0, score.at(first) - .4)
    strokes = []
    grips = [(score.at(bar, six / 4) - begin, tuple(None if k == "x" else p + int(k) for p, k in zip(tuning, shape))) for bar in range(first, last) for six, shape in hands[score.bars[bar]]]
    if tune:
        grips, where = fretted(grips, [(score.at(b, q) - begin, m, score.long(b, q, d)) for b, q, m, d, _ in tune], tuning)
        for (t, k), (b, q, m, d, v) in zip(where, tune):
            ledger.note(who, begin + t, m, score.long(b, q, d))
            strokes.append((t + rng.normal(0, .004), k, m, q % 1 == 0, v * .01 * rng.uniform(.92, 1.1)))
    for bar in range(first, last):
        for six, v, path, late in play(bar) or ():
            t = score.at(bar, six / 4) - begin
            hand = next(g for a, g in reversed(grips) if a <= t + .02)
            line = [6 - int(k) for k in path if hand[6 - int(k)] is not None]
            if not line:
                misses and rng.normal(0, .003)
                continue
            down = line[-1] > line[0] if len(line) > 1 else six % 2 == 0
            go = t + late / 1000 + rng.normal(0, .003)
            for j, s in enumerate(line):
                ledger.note(who, begin + go, hand[s], score.long(bar, six / 4, 1))
                strokes.append((go, s, hand[s], down, v * .01 * (1 if j == 0 else .86) * (1.2 if s == 5 else .9 if s in (3, 4) else 1) * rng.uniform(.9, 1.12)))
                go += (.0055 if down else .0042) * rng.uniform(.7, 1.4)
    out = np.zeros((score.N, 2), "f")
    if not strokes:
        return out
    strokes.sort(key=lambda r: r[0])
    if body != "model":
        y = plucked(strokes, grips, tuning, score.at(last) - begin + 4, seed, begin=begin, **air)
        put(out, trim(y, .01, 1.2), begin)
        return out
    y = ringing(strokes, grips, tuning, score.at(last) - begin + 2.5, seed)
    y = fx(band(y, 90, 14000), bell(245, -1), bell(968, -3.5, 1.4), bell(1720, 1.6, 1.7), shelf(3500, 2.5))
    y = fx(y * db(-20 - level(y)), comp(-21, 2, 18, 110))
    put(out, trim(y, .01, .6), begin)
    return out


def brushed(score, hands, play, first, last, seed, capo=0, tone=(-1.9, .6, 0, -5.0, 1.6), who="brushed"):
    """play(bar) -> (pattern, push) or None. A pattern is [(sixteenth, strength 14-74, strings crossed with 1 the highest, ms late)].
    tone: dB at 117, 245, 520 and 968 Hz, and above 3500."""
    tuning, rng = tuple(p + capo for p in STANDARD), np.random.default_rng(seed)
    begin = max(0, score.at(first) - .4)
    grips, strokes = [], []
    for bar in range(first, last):
        for beat, name, n in score.inside(bar):
            for six, shape in hands[name]:
                if six / 4 < n:
                    grips.append((score.at(bar, beat + six / 4) - begin, tuple(None if k == "x" else p + int(k) for p, k in zip(tuning, shape))))
        got = play(bar)
        if not got:
            continue
        pattern, push = got
        for six, v, path, late in pattern:
            t = score.at(bar, six / 4, True) - begin
            hand = next(g for a, g in reversed(grips) if a <= t + .02)
            line = [6 - int(k) for k in path if hand[6 - int(k)] is not None]
            if not line:
                continue
            down = line[-1] > line[0] if len(line) > 1 else six % 2 == 0
            go = t + late / 1000 + rng.normal(0, .003)
            width = (.0062 if down else .0046) * rng.uniform(.85, 1.3)
            for j, s in enumerate(line):
                force = v * push * .01 * (1 if j == 0 else .84) * (1.3 if s == 5 else .84 if s in (3, 4) else 1) * rng.uniform(.9, 1.12) * min(1, (v * push / 30) ** .6)
                ledger.note(who, begin + go, hand[s], score.U)
                strokes.append((go, s, hand[s], down, force))
                go += width * rng.uniform(.6, 1.4)
    y = ringing(strokes, grips, tuning, score.at(last) - begin + 2.5, seed)
    low, chest, box, nose, top = tone
    y = fx(band(y, 78, 14000), *(bell(f, g, *q) for f, g, *q in ((117, low), (245, chest), (520, box), (968, nose, 1.4), (1720, 1.4, 1.7)) if g), shelf(3500, top))
    y = fx(y * db(-20 - level(y)), comp(-21, 2, 18, 110))
    out = np.zeros((score.N, 2), "f")
    put(out, trim(y, .01, .6), begin)
    return out


def glide(score, lines, who="glide", after=.9, shake=(.1, 4.6), swell=(.4, .8), low=200, top=-2):
    """lines: [(bar, beat, [(beats in, midi), ...], pan -1..1, dB)]. Best in twos and threes, long, and high above everybody.
    after: seconds the last note goes on. shake: semitones, times a second. swell: seconds in and out. low, top: where its sound starts, and dB off the top."""
    cents = json.loads((BANKS / "electric" / "tuning.json").read_text())
    bank = sorted({int(k.split("_")[0]) for k in cents})
    out = np.zeros((score.N, 2), "f")
    for j, (bar, beat, line, pan, v) in enumerate(lines):
        u, p = zip(*line)
        for a, b, m in zip(u, [*u[1:], u[-1] + .5], p):
            ledger.note(who, score.at(bar, beat + a), m, score.long(bar, beat + a, b - a))
        U = score.long(bar, beat, 1)
        span = u[-1] * U + after
        n = round(span * SR)
        t = np.arange(0, n + 96, 48) / SR
        pitch = PchipInterpolator([*u, u[-1] + 4], [*p, p[-1]])(t / U) + shake[0] * np.sin(2 * np.pi * shake[1] * t + j) * np.clip((t - .9) / .9, 0, 1)
        base = min(bank, key=lambda b: abs(b - max(p)))
        key = f"{base}_{1 + j % 2}"
        raw, _ = sf.read(BANKS / "electric" / f"{key}.flac", dtype="float32")
        rate = 2 ** ((pitch - base - cents[key] / 100) / 12)
        raw = np.pad(raw, (0, max(0, int(rate.sum() * 48) + 4800 - len(raw))))
        env = np.sin(.5 * np.pi * np.clip(t / swell[0], 0, 1)) ** 1.6 * np.sin(.5 * np.pi * np.clip((span - t) / swell[1], 0, 1)) ** 2
        y = render_voice(raw, np.stack([rate, np.ones(len(t))], 1).astype("f"), 48, n)
        y = fx(band(both(y), low, 5200), comp(-46, 6, 6, 260))
        y = np.tanh(y / (np.abs(y).max() + 1e-9) * 1.5) * np.interp(np.arange(n) / SR, t, env)[:, None].astype("f")
        put(out, y.mean(1), score.at(bar, beat), v - 28 - 20 * np.log10(y.std() + 1e-9), pan)
    out = fx(out, bell(420, -1.5), bell(1500, 1.5), shelf(3200, top)).astype("f")
    late = np.zeros_like(out)
    put(late, out[:, ::-1], .75 * score.U, -9)
    put(late, out, 1.5 * score.U, -15)
    return out + band(late, 250, 3200)


def charted(score, shapes, bars, seed, capo=0, who="charted"):
    """bars: [(chord, pattern, how hard 0-1)], one for each bar. A pattern is letters for equal steps of a bar: D S d down strokes (S all six strings, held),
    u up, b the lowest string of the shape, a number the strings from the top, . nothing. The hand decides when each string really sounds."""
    rng = np.random.default_rng(seed)
    tuning = tuple(p + capo for p in STANDARD)
    held = [tuple(None if f == "x" else p + int(f, 16) for p, f in zip(tuning, shapes[c])) for c, _, _ in bars]
    at = [score.at(i) for i in range(len(bars) + 1)]
    lifts = [(at[i] - .08, bars[i][2], held[i - 1], held[i]) for i in range(1, len(bars)) if held[i] != held[i - 1]]
    planned, how = [], []
    for i, (_, pattern, press) in enumerate(bars):
        offered = tuple(k for k, p in enumerate(held[i]) if p is not None)
        steps = pattern.split()
        for j, tok in enumerate(steps):
            if tok == ".":
                continue
            beat, kind, use = j * 4 / len(steps), "down", offered
            if tok in "uU":
                kind = "up"
            elif tok not in "SDd":
                kind, use = "pluck", tuple(sorted({offered[0] if c == "b" else 6 - int(c) for c in tok} & set(offered)))
            if use:
                planned.append(Planned(at[i] + beat * 60 / score.bpm, beat, i, kind, use, pattern, tok == "S"))
                how.append((held[i], press))
    per = [[] for _ in range(6)]
    for stroke, (notes, press), struck in zip(planned, how, Hand.load().perform(planned, rng)):
        for x in struck:
            per[x.string].append((x.time, notes[x.string], stroke.kind != "up", force(x.level, press), 0.0, stroke.bar))
    plucks = []
    for k, line in enumerate(per):
        line.sort()
        for j, (t, note, down, hit, mute, i) in enumerate(line):
            end = i + 1
            while end < len(bars) and held[end][k] == held[i][k]:
                end += 1
            stop = min(at[end] - .03 if end < len(bars) else at[-1] + 2.6, at[i] + 6.5) - rng.uniform(0.0, .03)
            release = .07
            if j + 1 < len(line) and line[j + 1][0] < stop:
                stop, release = line[j + 1][0] + .009, .022
            if stop > t + .03:
                ledger.note(who, t, note, score.U)
                plucks.append(Pluck(k, note, down, hit, t, stop, release, mute))
    return resonance.render(sorted(plucks, key=lambda p: p.start), list(zip(at, held)), lifts, tuning, score.N, seed)
