"""Acoustic guitar, two ways, and one electric that glides.

strum    a steel-string guitar recorded one string at a time, and a wrist
picked   the string model, for fingerpicking that has to ring through itself
glide    a clean electric sliding between long notes, far away

Hands are written as {chord name: [(sixteenth, shape), ...]}, shapes low string to high: "x32010". A second shape inside the bar
moves one finger, which is most of what makes a repeated pattern bearable."""
import json
from functools import lru_cache

import numpy as np
import soundfile as sf
from scipy.interpolate import PchipInterpolator

from .. import BANKS, ledger
from ..guitar import STANDARD, Pluck, resonance
from ..sound import SR, band, bell, both, comp, db, fx, level, put, render_voice, shelf, trim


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


def strum(score, hands, play, seed=0, capo=0, who="strum", loud=None):
    """play(bar) -> [(sixteenth, how hard 0-1, "D" full down / "d" short down / "u" up, rings?)] or None for a bar of nothing.
    "u3" and "u4" say how many strings an upstroke catches; plain "u" decides by how hard it is. "x" is the hand coming down on all of them.
    Strings ring until they are struck again or the hand comes down. loud: (from, to) in seconds, where the level is set; the whole song if left out."""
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


def picked(score, hands, play, first=0, last=None, seed=0, capo=0, who="picked", misses=False):
    """One continuous performance. play(bar) -> [(sixteenth, strength 14-46, strings "65" with 1 the highest, ms late)] or None.
    misses: a stroke that finds only damped strings still moves the hand, which changes every small unevenness after it. Honey in the Wires and
    Gold in the Throat were played that way."""
    last = last or score.total
    tuning, rng = tuple(p + capo for p in STANDARD), np.random.default_rng(seed)
    begin = max(0, score.at(first) - .4)
    grips, strokes = [], []
    for bar in range(first, last):
        for six, shape in hands[score.bars[bar]]:
            grips.append((score.at(bar, six / 4) - begin, tuple(None if k == "x" else p + int(k) for p, k in zip(tuning, shape))))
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
    end, plucks = score.at(last) - begin + 2.5, []
    for j, (t, s, m, down, v) in enumerate(strokes):
        lift = next((a - .018 for a, g in grips if a > t + .01 and g[s] != m), end)
        again = min((a + .009 + .27 * max(0., 1 - w / v) ** 1.5 for a, k, _, _, w in strokes[j + 1: j + 40] if k == s), default=end)
        plucks.append(Pluck(s, m, down, v, t, min(lift, again, end, t + 2.6), .075, 0))
    y = resonance.render(plucks, grips, [], tuning, round(end * SR), seed, round_pick=True)
    y = fx(band(y, 90, 14000), bell(245, -1), bell(968, -3.5, 1.4), bell(1720, 1.6, 1.7), shelf(3500, 2.5))
    y = fx(y * db(-20 - level(y)), comp(-21, 2, 18, 110))
    put(out, trim(y, .01, .6), begin)
    return out


def glide(score, lines, who="glide"):
    """lines: [(bar, beat, [(beats in, midi), ...], pan -1..1, dB)]. Best in twos and threes, long, and high above everybody."""
    cents = json.loads((BANKS / "electric" / "tuning.json").read_text())
    bank = sorted({int(k.split("_")[0]) for k in cents})
    out = np.zeros((score.N, 2), "f")
    for j, (bar, beat, line, pan, v) in enumerate(lines):
        u, p = zip(*line)
        for a, b, m in zip(u, [*u[1:], u[-1] + .5], p):
            ledger.note(who, score.at(bar, beat + a), m, score.long(bar, beat + a, b - a))
        U = score.long(bar, beat, 1)
        span = u[-1] * U + .9
        n = round(span * SR)
        t = np.arange(0, n + 96, 48) / SR
        pitch = PchipInterpolator([*u, u[-1] + 4], [*p, p[-1]])(t / U) + .1 * np.sin(2 * np.pi * 4.6 * t + j) * np.clip((t - .9) / .9, 0, 1)
        base = min(bank, key=lambda b: abs(b - max(p)))
        key = f"{base}_{1 + j % 2}"
        raw, _ = sf.read(BANKS / "electric" / f"{key}.flac", dtype="float32")
        rate = 2 ** ((pitch - base - cents[key] / 100) / 12)
        raw = np.pad(raw, (0, max(0, int(rate.sum() * 48) + 4800 - len(raw))))
        env = np.sin(.5 * np.pi * np.clip(t / .4, 0, 1)) ** 1.6 * np.sin(.5 * np.pi * np.clip((span - t) / .8, 0, 1)) ** 2
        y = render_voice(raw, np.stack([rate, np.ones(len(t))], 1).astype("f"), 48, n)
        y = fx(band(both(y), 200, 5200), comp(-46, 6, 6, 260))
        y = np.tanh(y / (np.abs(y).max() + 1e-9) * 1.5) * np.interp(np.arange(n) / SR, t, env)[:, None].astype("f")
        put(out, y.mean(1), score.at(bar, beat), v - 28 - 20 * np.log10(y.std() + 1e-9), pan)
    out = fx(out, bell(420, -1.5), bell(1500, 1.5), shelf(3200, -2)).astype("f")
    late = np.zeros_like(out)
    put(late, out[:, ::-1], .75 * score.U, -9)
    put(late, out, 1.5 * score.U, -15)
    return out + band(late, 250, 3200)
