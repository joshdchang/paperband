"""One person behind one kit in one room. ensemble.drums(..., kit="live") plays this; a page written for the old kit plays as it is.

The recordings are the big kit's in banks/drums, each drum through its own microphone and the pair overhead. Three things are done to them, and all three were measured on
nine records he sent or loves (Feels Like, Wildest Dreams, Watch, War, Paper Teeth, and the four in Before the Lights Come On), never taken from them:

  hands   where every stroke lands and how hard, bar after bar, is what one real drummer did in one take (hands.json), so habits come along: the lazy third beat, the
          left hand's ghost strokes between the backbeats, the hat that leans on the beat
  drums   each stroke moves about on the skin and no recording comes back until many others have been used. A kick on a record keeps its low note for a tenth of a second and
          its beater is soft; a snare is mostly body, its wires stopped short. drummer.json holds how loud each part of the spectrum is there
  room    everything goes into the same room at once, close walls first, and what comes back is squeezed so that it breathes with the beat"""
import json
from collections import defaultdict, deque
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.signal import firwin2, minimum_phase, oaconvolve

from . import instrument
from .big_kit import NAMES, PAN, bank, group, wave
from .. import SR
from ..sound import add, db, highpass, lowpass, tilt

SMALL = dict(kick_soft="kick", snare_low="snare", hat_pedal="foot", tom="floor", rim="rim")
MIX = dict(kick=12.5, snare=9, toms=8, hats=-7, over=-9, air=-5)  # dB: with these a plain beat has the same balance, octave by octave, as the average of the nine records, within 1 dB
OLD = 9  # strokes before a recording may be used again, where there are that many


@lru_cache(None)
def table():
    return json.loads(Path(__file__).with_name("drummer.json").read_text())


@lru_cache(None)
def takes():
    return json.loads(Path(__file__).with_name("hands.json").read_text())


@lru_cache(None)
def shape(which):
    """The tone a drum has on those records and not in our recordings, as a short filter that adds no delay."""
    rows = table()[which]
    f = np.r_[0, rows["hz"], SR / 2] / (SR / 2)
    g = np.interp(f, np.array(rows["hz"]) / (SR / 2), rows["db"])
    return minimum_phase(firwin2(2047, f, 10 ** (2 * np.r_[g[1], g[1:-1], g[-2]] / 20)), "homomorphic").astype("f")


def toned(y, which):
    return oaconvolve(y, shape(which)[:, None] if y.ndim > 1 else shape(which), axes=0)[: len(y)].astype("f")


# hands


def played(events, clock, seed=0, loose=.6, ghosts=.5, take=None):
    """The same strokes as somebody would play them. events: [(seconds, name, 0-1)]; clock: [(seconds, bar, sixteenth)], every sixteenth of the song (steady() makes a plain one).
    loose: 0 a machine, 1 as far from the click as that drummer was. ghosts: how much of the left hand's own is added. take: which performance in hands.json."""
    rng = np.random.default_rng(seed)
    if not events:
        return []
    grid = np.array([r[0] for r in clock])
    step = np.median(np.diff(grid))
    if take is None:  # somebody who usually plays about this fast
        far = np.array([abs(np.log2(r["bpm"] * step * 4 / 60)) for r in takes()["beats"]])
        take = int(rng.choice(np.argsort(far)[:4]))
    one = takes()["beats"][take]["bars"]
    start = int(rng.integers(len(one)))
    kind = lambda n: "kick" if n.startswith("kick") else "snare" if n in ("snare", "crack", "edge", "snare_low", "rim") else "hat" if n.startswith("hat") or n in ("ride", "bell", "foot") else "tom" if n.startswith(("tom", "floor")) else "other"
    usual = {k: np.median([v for b in one for _, d, _, v in b if d.startswith(k)] or [.6]) for k in ("kick", "snare", "hat", "tom", "other")}
    out, beats, drift, fill = [], defaultdict(set), 0., rolls(events, step, rng)
    centre = np.median([r[2] for b in one for r in b])
    for t, name, v in sorted(events):
        q = int(np.argmin(np.abs(grid - t)))
        _, at, s = clock[q]
        bar, k = one[(start + at) % len(one)], kind(name)
        beats[at].add((s, k))
        near = [r for r in bar if r[1].startswith(k) and r[0] == s] or [r for r in bar if r[0] == s] or [r for r in bar if abs(r[0] - s) == 1]
        drift = .7 * drift + rng.normal(0, 2.2)
        late = (near[0][2] - centre if near else drift) * loose
        same = next((r[3] for r in near if r[1].startswith(k)), usual[k])
        lean = np.clip(same / max(usual[k], .1), .6, 1.35) ** (.7 * loose + .1)
        strength = v * (lean if k in ("hat", "snare", "kick") else 1) * rng.uniform(.93, 1.06)
        if (t, name) in fill:
            by, late = fill[t, name]
            strength, late = v * by ** (1.3 * loose), late * 1.3 * loose
            if by > 1.15 and rng.uniform() < .3 and name != "kick":  # both sticks, one just before the other
                out.append((max(0, t + (late - rng.uniform(16, 30)) / 1000), name, float(np.clip(.35 * strength, .04, 1))))
        out.append((max(0, t + np.clip(late, -30, 26) / 1000 + rng.normal(0, .0015)), name, float(np.clip(strength, .04, 1))))
    if ghosts:
        place = {(b, s): t for t, b, s in clock}
        for bar, has in beats.items():
            if {(4, "snare"), (12, "snare")} & has and sum(k == "hat" for _, k in has) > 3:
                for s, d, ms, v in one[(start + bar) % len(one)] + ([[7, "snare", 6, .2], [9, "snare", 9, .17]] if rng.uniform() < .35 else []):
                    if d == "snare" and v < .45 and not any((s + j, "snare") in has for j in (-1, 0, 1)) and rng.uniform() < .4 + ghosts and (bar, s) in place:
                        out.append((place[bar, s] + (ms - centre) * loose / 1000, "ghost", float(np.clip(v * .75 * (.6 + ghosts), .06, .3))))
                        has.add((s, "snare"))
    return sorted(out)


def rolls(events, step, rng):
    """{(seconds, name): (how hard beside the others, ms late)} for strokes that follow each other round the kit: each run is one real fill's, with its rush and its accents."""
    got, run = {}, []
    hands = [(t, k) for t, k, _ in sorted(events) if group(SMALL.get(k, k)) in ("snare", "toms")]
    for a, b in zip(hands, hands[1:] + [(1e9, "")]):
        run.append(a)
        if b[0] - a[0] > 1.3 * step:
            if len(run) > 3:
                some = [f for f in takes()["fills"] if len(f) >= len(run)] or [f * 4 for f in takes()["fills"]]
                f = some[int(rng.integers(len(some)))]
                got |= dict(zip(run, f[len(f) - len(run):] if len(f) < 4 * len(run) else f))
            run = []
    return got


def steady(beat, bars, start=0.):
    return [(start + (16 * b + q) * beat / 4, b, q) for b in range(bars) for q in range(16)]


# drums


def struck(name, v, rng, used):
    """[(recording, how much of it)]: a stroke between the two places on the skin that were recorded, chosen from everything about that hard and not lately heard."""
    where = {"ghost": [("snare", 1.)], "snare": [("snare", .8), ("crack", .45)], "rim": [("edge", 1.)]}.get(name, [(name, 1.)])
    if name == "snare":  # how far off the middle this one was, and how much rim it caught
        rim = np.clip(rng.normal(.25 + .5 * (v - .6), .22), 0, .9)
        where = [("snare", 1 - .6 * rim), ("crack", rim)] if rng.uniform() > .15 else [("snare", .8), ("edge", .5)]
    if name == "hat":
        where = [(("hat", "hat_tight", "hat_loose")[int(rng.choice(3, p=(.6, .28, .12)))], 1.)]
    got = []
    for k, much in where:
        rows = bank()["hihat_14-cl" if k == "hat_tight" else NAMES[k]]
        low, top = rows[0][0], rows[-1][0]
        want = low + np.clip(v + rng.normal(0, .05), 0, 1) * (top - low)
        pool = sorted(rows, key=lambda r: abs(r[0] - want) + rng.uniform(0, .8))[:12]
        fresh = [r for r in pool if r[2] not in used[k]] or pool
        row = fresh[int(rng.integers(min(4, len(fresh))))]
        used[k].append(row[2])
        ref = np.median([r[3]["level"] for r in rows if r[0] >= top - 1])
        gain = 20 * np.log10(.06 / ref) + 9 * np.log2(max(.05, v)) - 10 * np.log10(row[3]["level"] / ref)
        got.append((k, row, much * db(gain)))
    return got


def tuned(y, cents):
    if abs(cents) < .5:
        return y
    at = np.arange(0, len(y) - 1, 2 ** (cents / 1200))
    i = at.astype(int)
    w = (at - i).astype("f").reshape(-1, *[1] * (y.ndim - 1))
    return y[i] * (1 - w) + y[i + 1] * w


def shell(v, rng, note, long):
    """The low note of a big drum after the beater has gone: it starts sharp, because the skin is stretched, and settles."""
    t = np.arange(round(.75 * SR)) / SR
    f = note * 2 ** (rng.normal(0, 14) / 1200) * (1 + (.55 + .5 * v) * np.exp(-t / .013) + .1 * v * np.exp(-t / .07))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR + rng.normal(0, .15)) + .16 * np.sin(2 * np.pi * np.cumsum(f * 1.59) / SR) * np.exp(-t / .05)
    fall = long * rng.uniform(.88, 1.12) * (.8 + .35 * v)
    return (y * (1 - np.exp(-t / .004)) * np.exp(-(t / fall) ** 1.35)).astype("f")


def skin(v, rng, note):
    """The snare's own two notes. Ours were recorded with a cloth on the skin; on those records it is let ring for about a tenth of a second."""
    t = np.arange(round(.4 * SR)) / SR
    f = note * 2 ** (rng.normal(0, 22) / 1200) * (1 + (.05 + .1 * v) * np.exp(-t / .02))
    y = sum(g * rng.uniform(.75, 1.2) * np.sin(2 * np.pi * np.cumsum(f * r) / SR + rng.uniform(-.4, .4)) * np.exp(-t / (d * rng.uniform(.8, 1.2))) for r, g, d in ((1, 1., .07), (1.6, .35, .035), (2.14, .2, .03)))
    return (y * (1 - np.exp(-t / .0015))).astype("f")


@instrument("live_kit", struck=(*NAMES, "ghost", "rim", *(k for k in SMALL if k not in ("tom", "rim"))))
def play(events, seconds, seed=0, note=54, long=.16, room=.5, tone=178):
    """{kick, snare, toms, hats, over, air} of (n, 2). note: the kick's, in Hz. long: seconds until its low note has let go. tone: the snare's note. room: how far away the listener stands, 0 to 1."""
    rng, n = np.random.default_rng(seed), round(seconds * SR)
    out = {k: np.zeros((n + SR, 2), "f") for k in ("kick", "snare", "toms", "hats", "over")}
    used = defaultdict(lambda: deque(maxlen=OLD))
    events = sorted((t, SMALL.get(k, k), v) for t, k, v in events)
    hats = [t for t, k, _ in events if group(k) == "hat"]
    for t, name, v in events:
        kind = "snare" if name in ("ghost", "rim") else group(name)
        cents = rng.normal(0, dict(kick=9, snare=16, toms=8).get(kind, 5)) + (25 * (v - .6) if kind in ("snare", "toms") else 0)
        bright = rng.normal(0, 2.2 if kind == "snare" else 1.4)  # the same stick, a different part of its tip
        stop = next((h for h in hats if h > t + .01), None) if kind == "hat" else None
        for k, (_, _, key, info), gain in struck(name, v, rng, used):
            for mic in info["mics"]:
                y = tilt(tuned(wave(key, mic), cents), bright, 1200)
                if stop and (stop - t) * SR < len(y):
                    m = round((stop - t + .012) * SR)
                    y = y[:m].copy()
                    y[-600:] *= np.linspace(1, 0, min(600, len(y)), dtype="f").reshape(-1, *[1] * (y.ndim - 1))
                y = y if y.ndim > 1 and mic == "oh" else np.repeat(y.mean(1)[:, None] if y.ndim > 1 else y[:, None], 2, 1)
                u = (np.arange(len(y), dtype="f") / SR)[:, None]
                if mic == "oh":
                    if kind == "snare":
                        y = y * np.exp(-np.maximum(0, u - .03) / .07)
                    add(out["over"], y, t, gain * (.5 if kind == "kick" else 1))
                elif kind == "snare":
                    if mic == "btm":  # the wires, stopped
                        y = y * np.exp(-u / (.045 + .05 * v)) * (.62 if name != "ghost" else .9)
                    else:
                        y = y * np.exp(-np.maximum(0, u - .05) / .11)
                    add(out["snare"], y, t, gain)
                elif mic == "sn":  # the snare drum answering the foot and the toms
                    add(out["snare"], highpass(y, 300), t, gain * .5)
                else:
                    pan = PAN.get(k, 0) * .8
                    add(out[dict(kick="kick", toms="toms").get(kind, "hats")], y * np.sqrt([1 - pan, 1 + pan]).astype("f"), t, gain)
        if kind == "kick":
            y = shell(v, rng, note, long)
            add(out["kick"], np.repeat(y[:, None], 2, 1), t, .075 * db(9 * np.log2(max(.05, v))))
        if kind == "snare" and name != "rim":
            add(out["snare"], np.repeat(skin(v, rng, tone)[:, None], 2, 1), t, .13 * db(9 * np.log2(max(.05, v)) + rng.normal(0, 2.5)))
    out = {k: y[:n] for k, y in out.items()}
    out["kick"], out["snare"] = toned(out["kick"], "kick"), toned(out["snare"], "snare")
    out["over"] = highpass(out["over"], 180)
    out["air"] = walls(sum(out[k] * g for k, g in dict(kick=.25, snare=.8, toms=.7, hats=.25, over=.9).items()), room, seed)
    for k, g in MIX.items():
        out[k] = out[k] * np.float32(db(g))
    for k in ("kick", "snare", "toms"):  # hit hard into tape: the tops of the loudest strokes lean over, the quiet ones are untouched
        out[k] = np.float32(.55) * np.tanh(out[k] / .55)
    return out


@lru_cache(8)
def _walls(room, seed):
    """A wooden room of about six by five metres: a dozen first reflections, then a tail that loses its top first."""
    rng = np.random.default_rng(1000 + seed % 7)
    long = .22 + .5 * room
    n = round((long * 1.6) * SR)
    t = np.arange(n) / SR
    y = np.stack([rng.normal(size=n) for _ in (0, 1)], 1) * (np.exp(-6.9 * t / long) * np.clip((t - .012) / .03, 0, 1))[:, None]
    dark = lowpass(y.astype("f"), 2600, 1)
    y = dark + (y - dark) * (np.exp(-t / (.25 * long)))[:, None]
    y *= .9 / np.sqrt((y ** 2).sum(0))
    for j in range(12):
        at = rng.uniform(.004, .034)
        y[round(at * SR)] += rng.choice([-1, 1]) * .34 * np.exp(-at / .03) * np.sqrt([1 - (p := rng.uniform(-.8, .8)), 1 + p])
    return lowpass(highpass(y.astype("f"), 120), 8500, 1)


def walls(dry, room, seed=0):
    ir = _walls(round(float(room), 2), seed)
    y = np.stack([oaconvolve(dry[:, c], ir[:, c])[: len(dry)] for c in (0, 1)], 1).astype("f")
    # the squeeze: a room microphone through an old compressor lets the tail rise between strokes
    hop = 48
    e = np.sqrt((y[: len(y) // hop * hop] ** 2).mean(1).reshape(-1, hop).mean(1) + 1e-12)
    held, up, down, k = np.empty(len(e)), np.exp(-hop / SR / .004), np.exp(-hop / SR / .13), 0.
    for i, x in enumerate(e.tolist()):
        k = x + (k - x) * (up if x > k else down)
        held[i] = k
    ref = np.percentile(held, 90) * .35 + 1e-9
    g = (np.maximum(held, ref) / ref) ** -.7
    return y * np.interp(np.arange(len(y)), np.arange(len(g)) * hop, g).astype("f")[:, None] * 1.6
