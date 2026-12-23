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
from dataclasses import dataclass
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


def played(events, clock, seed=0, loose=.6, ghosts=.5, take=None, own=0., push=0., flams=0.):
    """The same strokes as somebody would play them. events: [(seconds, name, 0-1)]; clock: [(seconds, bar, sixteenth)], every sixteenth of the song (steady() makes a plain one).
    loose: 0 a machine, 1 as far from the click as that drummer was. ghosts: how much of the left hand's own is added. take: which performance in hands.json.
    own: how much of the playing is nobody's but the drummer's: a small thing at the end of every fourth bar that is only a repeat, a drag into a backbeat, leaning in as eight bars go by. push: ms ahead of everybody (minus: behind).
    flams: how many of the backbeats get both sticks, a soft one just before the hard one; .4 is a drummer enjoying it. It changes the crack without changing the drum: blind, 7 and 7 against 5."""
    rng = np.random.default_rng(seed)
    if not events:
        return []
    events = liberties(events, clock, own, np.random.default_rng([seed, 5]))
    grid = np.array([r[0] for r in clock])
    step = np.median(np.diff(grid))
    if take is None:  # somebody who usually plays about this fast
        far = np.array([abs(np.log2(r["bpm"] * step * 4 / 60)) for r in takes()["beats"]])
        take = int(rng.choice(np.argsort(far)[:4]))
    one = takes()["beats"][take]["bars"]
    start = int(rng.integers(len(one)))
    kind = lambda n: "kick" if n.startswith("kick") else "snare" if n in ("snare", "crack", "edge", "snare_low", "rim") else "hat" if n.startswith("hat") or n in ("ride", "bell", "foot") else "tom" if n.startswith(("tom", "floor")) else "other"
    usual = {k: np.median([v for b in one for _, d, _, v in b if d.startswith(k)] or [.6]) for k in ("kick", "snare", "hat", "tom", "other")}
    flat = np.median([v for b in one for s, d, _, v in b if d == "snare" and s in (4, 12)] or [.6]) > .85
    out, beats, drift, arm, fill = [], defaultdict(set), 0., 0., rolls(events, step, rng)
    centre = np.median([r[2] for b in one for r in b]) + push
    mood = np.cumsum(rng.normal(0, .35, 999)) * .98 ** np.arange(999)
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
        if k == "snare" and flat:  # in his hard takes every backbeat hit the top of what his pads could tell; where they could, his backbeats differ by 15 to 23%, and the second of a bar is no copy of the first
            arm = .55 * arm + .83 * rng.normal()
            lean *= np.exp(.23 * loose * (np.clip(arm, -2.2, 1.6) + (.25 if s == 12 else -.25 if s == 4 else 0)))
        swell = db((1.6 * ((at % 8) / 7) - .8) * own + .5 * own * np.clip(mood[at % 999], -2, 2))
        strength = v * swell * (lean if k in ("hat", "snare", "kick") else 1) * rng.uniform(.93, 1.06)
        if (t, name) in fill:
            by, late = fill[t, name]
            strength, late = v * by ** (1.3 * loose), late * 1.3 * loose
            if by > 1.15 and rng.uniform() < .3 and name != "kick":  # both sticks, one just before the other
                out.append((max(0, t + (late - rng.uniform(16, 30)) / 1000), name, float(np.clip(.35 * strength, .04, 1))))
        if k == "snare" and s in (4, 12) and v > .55 and rng.uniform() < .11 * own * (1 + 2 * (at % 4 == 3)):  # a drag: the left hand falls into it
            for early in (rng.uniform(62, 80), rng.uniform(28, 40)):
                out.append((max(0, t + (late - early) / 1000), "ghost", float(rng.uniform(.1, .22))))
        out.append((max(0, t + np.clip(late, -30, 26) / 1000 + rng.normal(0, .0015)), name, float(np.clip(strength, .04, 1))))
    if ghosts:
        out += left_hand(beats, one[start:] + one[:start], clock, rng, centre, loose, ghosts)
    if flams:
        out += both_sticks(out, flams, np.random.default_rng([seed, 31]))
    return sorted(out)


def left_hand(beats, his, clock, rng, centre, loose, much):
    """The soft strokes nobody writes down, where that drummer put them, in every bar that has a backbeat and a hat to lean on. beats: {bar: what is played on which sixteenth}. his: his bars, the one that goes with bar 0 first."""
    place, out = {(b, s): t for t, b, s in clock}, []
    for bar, has in beats.items():
        if not {(4, "snare"), (12, "snare")} & has or sum(k == "hat" for _, k in has) <= 3:
            continue
        for s, d, ms, v in his[bar % len(his)] + ([[7, "snare", 6, .2], [9, "snare", 9, .17]] if rng.uniform() < .35 else []):
            if d == "snare" and v < .45 and not any((s + j, "snare") in has for j in (-1, 0, 1)) and rng.uniform() < .4 + much and (bar, s) in place:
                out.append((place[bar, s] + (ms - centre) * loose / 1000, "ghost", float(np.clip(v * .75 * (.6 + much), .06, .3))))
                has.add((s, "snare"))
    return out


def both_sticks(strokes, much, rng):
    """A soft stroke just before some of the loud ones on the snare, never two in a row."""
    out, last = [], True
    for t, name, v in sorted(strokes):
        if name == "snare" and v > .5:
            last = not last and rng.uniform() < much
            if last:
                out.append((max(0, t - rng.uniform(.018, .034)), "snare", float(v * rng.uniform(.2, .42))))
    return out


def shaken(events, seed=0):
    """A shaker or a tambourine is an arm going to and fro: it runs a little ahead and falls back, the return is late and lighter than it means to be, and it tires and picks up."""
    rng, out, when, hard = np.random.default_rng([seed, 9]), [], 0., 0.
    for i, (t, k, v) in enumerate(sorted(events)):
        if k in ("shaker", "shaker_up", "tambourine"):
            when, hard = .8 * when + rng.normal(0, .0035), .75 * hard + rng.normal(0, .09)
            back = v < .45
            t, v = max(0, t + when + rng.normal(0, .003) + back * rng.uniform(.002, .012)), float(np.clip(v * np.exp(hard) * (rng.uniform(.6, 1.05) if back else rng.uniform(.88, 1.06)), .05, 1))
        out.append((t, k, v))
    return out


def liberties(events, clock, own, rng):
    """What a drummer does with a bar that only says the last one again: opens the hat into the next, puts the foot in early, leaves a stroke out. Only at the end of four, and never where the page has a fill."""
    if not own:
        return events
    grid, bars = np.array([r[0] for r in clock]), defaultdict(dict)
    for e in events:
        _, b, s = clock[int(np.argmin(np.abs(grid - e[0])))]
        bars[b][s, e[1]] = e
    place, gone, more = {(b, s): t for t, b, s in clock}, set(), []
    for b, has in bars.items():
        if b % 4 != 3 or b - 1 not in bars or set(has) != set(bars[b - 1]) or not {(4, "snare"), (12, "snare")} & set(has) or rng.uniform() > .35 + own:
            continue
        hats = [k for k in has if k[1].startswith("hat") and k[0] >= 14]
        do = rng.uniform()
        if do < .45 and hats:
            e = has[hats[-1]]
            gone.add(e)
            more.append((e[0], "hat_half" if rng.uniform() < .6 else "hat_open", min(1, e[2] * 1.15)))
        elif do < .75 and (b, 14) in place and not {(14, "kick"), (15, "kick")} & set(has):
            q = 15 if rng.uniform() < .4 and (b, 15) in place else 14
            more.append((place[b, q], "kick", .5))
        elif (b, 15) in place and not any(k[1] == "snare" and k[0] > 12 for k in has):
            more += [(place[b, 14 if q == 0 else 15], "snare", .26 + .1 * q) for q in ((0, 1) if rng.uniform() < .5 else (1,))]
    return sorted([e for e in events if e not in gone] + more)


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


def struck(name, v, rng, used, rim=.25):
    """[(recording, how much of it)]: a stroke between the two places on the skin that were recorded, chosen from everything about that hard and not lately heard. rim: how far off the middle the left stick is landing just now."""
    where = {"ghost": [("snare", 1.)], "snare": [("snare", .8), ("crack", .45)], "rim": [("edge", 1.)]}.get(name, [(name, 1.)])
    if name == "snare":  # how far off the middle this one was, and how much rim it caught
        rim = np.clip(rim + .5 * (v - .6), 0, 1)
        where = [("snare", 1 - .5 * rim), ("crack", rim)]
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


def skin(v, rng, note, cloth=0.):
    """The snare's own two notes. Ours were recorded with a cloth on the skin; on those records it is let ring for about a tenth of a second."""
    t = np.arange(round(.4 * SR)) / SR
    f = note * 2 ** (rng.normal(0, 22) / 1200) * (1 + (.05 + .1 * v) * np.exp(-t / .02))
    y = sum(g * rng.uniform(.75, 1.2) * np.sin(2 * np.pi * np.cumsum(f * r) / SR + rng.uniform(-.4, .4)) * np.exp(-t / (d * (1 - .75 * cloth) * rng.uniform(.8, 1.2))) for r, g, d in ((1, 1., .07), (1.6, .35, .035), (2.14, .2, .03)))
    return (y * (1 - np.exp(-t / .0015))).astype("f")


def closed(y, long):
    """A hat that is shut again after long seconds, if it is still sounding."""
    if long * SR >= len(y):
        return y
    y = y[:round((long + .012) * SR)].copy()
    y[-600:] *= np.linspace(1, 0, min(600, len(y)), dtype="f").reshape(-1, *[1] * (y.ndim - 1))
    return y


@dataclass(frozen=True)
class Snare:
    """How one stroke on the snare differs from the next: dB of its body and of its wires, and how long the wires go on."""
    body: float
    snap: float
    wires: float

    @classmethod
    def of(cls, v, one):
        return cls(1.5 * one[0] + 7 * min(0, v - .75), 2.6 * one[1] + 11 * (v - .75), np.exp(.4 * one[2] + 1.6 * np.clip(v - .75, -.4, .25)))

    def under(self, y, u, v, cloth, ghost):
        """The microphone under it: the wires, stopped."""
        return y * db(self.snap) * np.exp(-u / ((.07 + .06 * v) * self.wires * (1 - .5 * cloth))) * (.9 if ghost else .62)

    def over(self, y, u, cloth):
        """The microphone over it: the drum."""
        low = lowpass(y, 420, 1)
        return (low * db(self.body) + (y - low) * db(-.4 * self.body)).astype("f") * np.exp(-np.maximum(0, u - .05 + .035 * cloth) / (.17 * self.wires ** .5 * (1 - .75 * cloth)))


@instrument("live_kit", struck=(*NAMES, "ghost", "rim", *(k for k in SMALL if k not in ("tom", "rim"))))
def play(events, seconds, seed=0, note=54, long=.16, room=.5, tone=178, cloth=.6, beater=0., weight=0.):
    """{kick, snare, toms, hats, over, air} of (n, 2). note: the kick's, in Hz. long: seconds until its low note has let go. tone: the snare's note. room: how far away the listener stands, 0 to 1.
    cloth: how far the snare is damped, 0 to 1. At 1 it dies as fast as a real one measured alone, whose note is 16 dB down after a thirtieth of a second; at 0 the hollow note comes and goes from stroke to stroke, and a listener called it switching between hits. beater: dB more of the beater's knock, for a foot that has to be heard through a loud bass.
    weight: dB more of the snare's body, 130 to 1100 Hz, for a drum in a full band. On three records of four it stands 12 to 22 dB over everybody else down there at the stroke; ours stood 4 over, and all that was left of it was "short, papery"."""
    rng, n = np.random.default_rng(seed), round(seconds * SR)
    out = {k: np.zeros((n + SR, 2), "f") for k in ("kick", "snare", "toms", "hats", "over")}
    used, left = defaultdict(lambda: deque(maxlen=OLD)), np.zeros(4)
    events = sorted((t, SMALL.get(k, k), v) for t, k, v in events)
    hats = [t for t, k, _ in events if group(k) == "hat"]
    for t, name, v in events:
        kind = "snare" if name in ("ghost", "rim") else group(name)
        cents = rng.normal(0, dict(kick=9, snare=9, toms=10).get(kind, 5)) + (16 * left[0] if kind == "snare" else 0) + (25 * (v - .6) if kind in ("snare", "toms") else 0)
        bright = rng.normal(0, 1.4)  # the same stick, a different part of its tip
        stop = next((h for h in hats if h > t + .01), None) if kind == "hat" else None
        if kind == "snare":  # the left hand never lands twice in one place, but where it lands wanders: one stroke is like the last and unlike the tenth
            left = np.clip(.86 * left + .8 * rng.normal(size=4), -2.6, 2.6)
        one = left + .35 * rng.normal(size=4)
        drum = Snare.of(v, one)
        for k, (_, _, key, info), gain in struck(name, v, rng, used, .28 + .1 * one[3]):
            gain = np.float32(gain)
            for mic in info["mics"]:
                y = tilt(tuned(wave(key, mic), cents), bright, 1200)
                if name == "snare" and k == "crack":  # only the rim's own crack: the drum itself is in the other recording
                    y = highpass(y, 700, 1)
                if stop:
                    y = closed(y, stop - t)
                y = y if y.ndim > 1 and mic == "oh" else np.repeat(y.mean(1)[:, None] if y.ndim > 1 else y[:, None], 2, 1)
                u = (np.arange(len(y), dtype="f") / SR)[:, None]
                if mic == "oh":
                    if kind == "snare":
                        y = y * np.exp(-np.maximum(0, u - .03) / (.07 - .035 * cloth))
                    add(out["over"], y, t, gain * (.5 if kind == "kick" else 1))
                elif kind == "snare":
                    add(out["snare"], drum.under(y, u, v, cloth, name == "ghost") if mic == "btm" else drum.over(y, u, cloth), t, gain)
                elif mic == "sn":  # the snare drum answering the foot and the toms
                    add(out["snare"], highpass(y, 300), t, gain * .5)
                else:
                    pan = PAN.get(k, 0) * .8
                    add(out[dict(kick="kick", toms="toms").get(kind, "hats")], y * np.sqrt([1 - pan, 1 + pan]).astype("f"), t, gain)
        if kind == "kick":
            y = shell(v, rng, note, long)
            add(out["kick"], np.repeat(y[:, None], 2, 1), t, .075 * db(9 * np.log2(max(.05, v))))
        if kind == "snare" and name != "rim":
            add(out["snare"], np.repeat(skin(v, rng, tone, cloth)[:, None], 2, 1), t, (.13 - .05 * cloth) * db(9 * np.log2(max(.05, v)) + drum.body + 6 * min(0, v - .75) + rng.normal(0, 1.5)))
    out = {k: y[:n] for k, y in out.items()}
    out["kick"], out["snare"] = toned(out["kick"], "kick"), toned(out["snare"], "snare")
    if beater:
        out["kick"] = out["kick"] + highpass(out["kick"], 1500, 1) * np.float32(db(beater) - 1)
    if weight:
        out["snare"] = out["snare"] + highpass(lowpass(out["snare"], 1100, 1), 130, 1) * np.float32(db(weight) - 1)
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
