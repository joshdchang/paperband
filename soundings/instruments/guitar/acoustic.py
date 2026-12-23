"""Acoustic guitar, and one electric that glides.

For a new song say body="wood" to strum: the string model under a hand that phrases, with the tone the records he loves share. One picked guitar that carries a song, alone,
under a singer or behind another guitar, is body="measured": instruments/guitar/flattop.py, six strings with fingers on them and a measured body, and "twelve" is that with twelve. The measured strings,
strummed, lost every listen to "wood", about eighteen of them. The defaults are the older instruments, kept because finished songs are played on them. Recorded strings, every fret at three strengths from 24-bit originals, were built and heard against "wood" four times and lost every time:
"different recorded sound triggered", "an electric, amplified twang". One string at a time is not a guitar.

strum    a steel-string guitar recorded one string at a time, and a wrist
picked   the string model, for fingerpicking that has to ring through itself
brushed  the string model again, softer and closer, one hand that never stops. For a Leaning score
charted  the string model under a hand learned from other guitarists, from a chart of patterns written as letters
glide    a clean electric sliding between long notes, far away

Hands are written as {chord name: [(sixteenth, shape), ...]}, shapes low string to high: "x32010". A second shape inside the bar
moves one finger, which is most of what makes a repeated pattern bearable."""
import json
from dataclasses import replace
from functools import lru_cache, partial
from typing import NamedTuple

import numpy as np
import soundfile as sf
from scipy.interpolate import PchipInterpolator

from ... import BANKS, ledger
from ..guitar import STANDARD, Pluck, fingers, flattop, resonance
from ..guitar.family import TWELVE
from ..guitar.flattop import Touch
from ..guitar.hand import Hand, Planned, force
from ... import SR
from ...measure import level
from ...sound import band, bell, both, comp, db, fx, put, render_voice, room, shelf, trim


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
    "b" is the bass string alone and "b3" the lowest three (body="wood" only); "u3" and "u4" say how many strings an upstroke catches; plain "u" decides by how hard it is. "x" is the hand coming down on all of them.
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


def near(y, loud=None, squeeze=1.9, tone=()):
    """What comes off the two microphones, as a record keeps it: the boom of a close microphone taken out, and a hand on the top, because on a record a new note lifts what is above
    1.5 kHz by only some 4 dB over what is ringing. squeeze: the ratio of a slow compressor, which lets the ringing come up between strokes. tone: more filters."""
    a, z = (round(t * SR) for t in loud or (0, len(y) / SR))
    y = fx(band(y, 70, 16000), shelf(230, 5), shelf(650, 4), shelf(1500, 5), *tone)
    y = y * db(-20 - level(y[a:z]))
    top = y - band(y, 20, 1500)
    y = y - top + fx(top, comp(level(top[a:z]) - 3, 2, 5, 200)) * db(3)
    y = fx(y, comp(-28, squeeze, 18, 220))
    return y * db(-20 - level(y[a:z]))


def close(y, loud=None, air=.16, squeeze=1.7):
    """The strummed guitar in front of its microphones in a small room, (samples, 2). air: how much of the room. squeeze: the ratio of a slow compressor, which is what lets the ringing come up between strokes."""
    a, z = (round(t * SR) for t in loud or (0, len(y) / SR))
    y = flattop.apart(band(y, 72, 15000))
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


def swept(score, hands, play, seed, capo, who, loud, loose=.65, squeeze=1.7, sway=0.0, slow=.25, air=.16):
    """strum() on the whole guitar, a pick in one wrist. loose: how far this hand wanders off the beat, 1 being the six people it was learned from.
    sway: seconds it may linger before a chord changes and hurry after it, when nobody has to keep up with it; .05 is a lot. slow: how much longer than theirs it takes to cross the strings."""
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
            have = have[:int(way[1:] or 1)] if way[0] == "b" else have if way == "D" else have[-4:] if way == "d" else have[-int(way[1:] or (4 if f > .5 else 3)):]
            plan.append(Planned(t, six / 4, bar, "up" if way[0] == "u" else "down", tuple(have), "riff", len(have) < 4 or way == "D" and six == 0))
            how.append((tuple(None if c == "x" else p + int(c) for p, c in zip(tuning, shape)), f, rings, score.long(bar, six / 4, 1)))
    if not plan:
        return np.zeros((score.N, 2), "f")
    # A wrist thinks in phrases: it gathers over four bars and lets go in the last, lingers on the stroke before the hand moves and steps on after it.
    turns = [i for i in range(1, len(plan)) if how[i][0] != how[i - 1][0]]
    breath, first_bar = np.zeros(len(plan)), plan[0].bar
    for i in range(len(plan)):
        to = min((plan[k].time - plan[i].time for k in turns if k > i), default=9)
        since = min((plan[i].time - plan[k].time for k in turns if k <= i), default=9)
        breath[i] = np.exp(-to / .35) - .55 * np.exp(-((since - .45) / .3) ** 2) + .25 * (since == 0)
        q = ((plan[i].bar - first_bar) % 4 + plan[i].slot / 4) / 4
        notes_, f, *rest_ = how[i]
        how[i] = (notes_, f * (1 + .22 * (np.sin(np.pi * q ** 1.4) - .55)), *rest_)
    plan = [replace(p, time=p.time + (sway + .006) * b) for p, b in zip(plan, breath)]
    lanes = [[] for _ in range(6)]
    for p, (notes, f, rings, beat), struck in zip(plan, how, Hand.load().perform(plan, rng)):
        off = np.mean([x.time for x in struck]) - p.time
        for x in struck:
            hit = .56 * max(f, .05) ** 1.15 * db(np.clip(x.level, -11, 4))
            at = x.time - off * (1 - loose) + slow * (x.time - p.time - off)
            lanes[x.string].append((max(0, at), notes[x.string], p.kind == "down", hit, rings, beat))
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
    return close(wood(plucks, grips, tuning, score.N, seed), loud, air, squeeze)


def ringing(strokes, grips, tuning, end, seed):
    """Strokes, [(seconds, string, midi, down?, force)], as sound: a string rings until it is struck again, the finger lifts, or 2.6 seconds."""
    plucks = []
    for j, (t, s, m, down, v) in enumerate(strokes):
        lift = next((a - .018 for a, g in grips if a > t + .01 and g[s] != m), end)
        again = min((a + .009 + .27 * max(0., 1 - w / v) ** 1.5 for a, k, _, _, w in strokes[j + 1: j + 40] if k == s), default=end)
        plucks.append(Pluck(s, m, down, v, t, min(lift, again, end, t + 2.6), .075, 0))
    return resonance.render(plucks, grips, [], tuning, round(end * SR), seed, round_pick=True)


THUMB, INDEX, MIDDLE, RING = range(4)
class Tip(NamedTuple):
    """How a finger meets a string. place: from the bridge, as a part of the string. slip: seconds to let go. width: of what touches it, as a part of the string. angle: 0 straight out of the top, 1.5 along it. rest: seconds the finger is on it before."""
    place: float
    slip: float
    width: float
    angle: float
    rest: float


# The thumb is flesh first and lies along the string over the hole; the ring finger is the thinnest nail and stands nearest the bridge. Same hand, four voices.
TIPS = Tip(.215, .00046, .0055, .95, .022), Tip(.19, .00032, .0035, .5, .013), Tip(.175, .00026, .003, .42, .012), Tip(.155, .00022, .0028, .6, .011)


def arches(t, m, v, tune):
    """The tune in phrases, cut where it waits longest or turns back up from its lowest, about every two bars: (how far each stroke is up the swell of its phrase, how much the time waits there)."""
    gap, cuts = np.diff(t[tune], append=t[-1] + 2), [0]
    for i in range(1, len(tune)):
        if t[tune[i]] - t[tune[cuts[-1]]] > 2.6 and (gap[i - 1] >= np.percentile(gap, 65) or t[tune[i]] - t[tune[cuts[-1]]] > 6.5):
            cuts.append(i)
    swell, hold = np.zeros(len(t)), np.zeros(len(t))
    for a, b in zip(cuts, [*cuts[1:], len(tune)]):
        own = tune[a:b]
        peak = own[np.argmax(m[own] + 4 * v[own] / v[own].max())]
        begin, end = t[own[0]], t[tune[b]] if b < len(tune) else t[-1] + .1
        inside = (t >= begin - .01) & (t < end)
        up = np.clip((t - begin) / max(.3, t[peak] - begin), 0, 1)
        fall = np.clip((t - t[peak]) / max(.5, end - t[peak]), 0, 1)
        swell[inside] = (np.where(t <= t[peak], up ** 1.3, 1 - .95 * fall ** .8) - .45)[inside]
        # on towards the top, wait on it, give the time back while it falls, and linger at the end
        shape = np.where(t < t[peak], -.35 * np.sin(np.pi * up) ** 2, np.exp(-(t - t[peak]) / .7) + .8 * np.clip(fall - .7, 0, 1) / .3)
        hold[inside] = shape[inside]
        hold[peak] = 1
    return swell, hold


def drifting(strokes, t, m, top, tune, lead, sway, rng):
    """Seconds each stroke is away from where it was meant. Five real players alone (CC0) were 12 to 15 % off from one gap to the next, and did not make it up on the next note: nobody aims at a grid. So a gap is
    stretched or cut for its own reasons, a jump across the strings, a leap in the tune, what follows a leaned note, and the time that builds up is only gathered in slowly."""
    free, drift, owed = min(1., .6 + 4 * sway), np.zeros(len(t)), 0.
    for i in range(1, len(t)):
        gap = t[i] - t[i - 1]
        if gap > .05:
            far = abs(strokes[i][1] - strokes[i - 1][1]) / 5
            leap = min(1, abs(m[i] - m[tune[tune < i][-1]]) / 9) if top[i] and (tune < i).any() else 0
            owed = owed * np.exp(-gap / .9) + min(gap, .45) * free * (.05 * (far - .4) + .09 * leap + .04 * (lead[i - 1] > 1.2) + rng.normal(0, .085))
        drift[i] = owed  # what is pinched together stays together
    return drift


def phrased(strokes, rng, life=1.0, sway=0.0, hears=()):
    """Somebody means it. Every departure has a reason in the music, and strokes come back as (seconds, string, midi, down?, force 0-1, how much it leads -1..1).

    The tune is what stands above everything near it. It is leaned on, more the higher it goes, and the note a phrase climbs to comes a little late and is waited for. What is under
    it steps far back just after a tune note and comes up again towards the next one. The thumb leans where the bar does. The time leans too: on towards the top, then back.
    sway: seconds the top note of a phrase may be held back, for a guitar with nobody to keep up with. .06 is a lot.
    hears: whoever this guitar is playing under, [(seconds, seconds long, how hard 0-1)]: it eases off while they sing out and steps up into the holes they leave."""
    strokes = sorted(strokes, key=lambda r: r[0])
    if not strokes or not life:
        return [(*r, 0.) for r in strokes]
    t, m = np.array([r[0] for r in strokes]), np.array([r[2] for r in strokes], float)
    v = np.array([r[4] for r in strokes])
    near_ = np.abs(t[:, None] - t[None]) < .55
    top = np.array([m[i] >= m[near_[i]].max() - .5 and v[i] >= np.median(v[near_[i]]) for i in range(len(t))])
    low = np.array([m[i] <= m[near_[i]].min() + .5 and strokes[i][1] < 3 for i in range(len(t))]) & ~top
    tune = np.flatnonzero(top)
    lead, late = np.where(top, 1., np.where(low, .35, -.6)), np.zeros(len(t))
    if len(tune):
        swell, hold = arches(t, m, v, tune)
        height = np.zeros(len(t))
        height[tune] = np.clip((m[tune] - np.median(m[tune])) / 6, -1, 1)
        # Under the tune: out of the way after it has spoken, back up before it speaks again.
        since = np.array([(x - t[tune][t[tune] <= x + 1e-6].max()) if (t[tune] <= x + 1e-6).any() else 1. for x in t])
        room_ = np.clip(since / 1.1, 0, 1)
        g = np.where(top, .8 + .12 * height + .5 * swell, np.where(low, .84, .46 + .44 * room_) * (1 + .4 * swell))
        lead = lead + np.where(top, .3 * height, 0) + .4 * swell
        late += sway * hold + np.where(top, .006 + .008 * np.maximum(0, height), 0) + np.where(low, -.004, 0) - .006 * swell * (~top)
    else:
        g = np.where(low, 1.05, .9) * (1 + .12 * np.sin(2 * np.pi * t / 5.1 - 1))
    # A finger that has just played is not ready again: the second is lighter and a touch late.
    for s in range(6):
        own = [i for i in range(len(t)) if strokes[i][1] == s]
        for a, b in zip(own, own[1:]):
            soon = np.clip(1 - (t[b] - t[a]) / .45, 0, 1) if not top[b] else 0
            g[b] *= 1 - .35 * soon
            late[b] += .007 * soon
    for i in tune:  # a pinch that matters is opened from the thumb up, and the tune arrives last
        under = [k for k in range(len(t)) if k != i and abs(t[k] - t[i]) < .02]
        if under and lead[i] > .9:
            late[i] += .009 + .008 * max(0, height[i]) + .12 * sway
    if hears:
        g *= [1.2 - .55 * max((w * min(1, (x - a + .15) / .3, (a + b - x + .1) / .4) for a, b, w in hears if a - .15 < x < a + b + .1), default=0) for x in t]
    # Between two notes of the tune the fingers do not walk: on the way up they start late and run into it, on the way down they tumble out and leave a hole.
    for a, b in zip(tune, tune[1:]):
        if t[b] - t[a] > .5 and sway:
            for k in range(a + 1, b):
                u = np.clip((t[k] - t[a]) / (t[b] - t[a]), 0, 1)
                late[k] += (t[b] - t[a]) * (u - u ** (1 + min(.35, 2 * sway) * (1 if m[b] > m[a] else -.8)))
    drift = drifting(strokes, t, m, top, tune, lead, sway, rng)
    return sorted((max(0., r[0] + life * (late[i] + drift[i]) + rng.normal(0, .0015)), *r[1:4], v[i] * (1 + life * (g[i] * np.exp(rng.normal(0, .1)) - 1)), float(lead[i])) for i, r in enumerate(strokes))


def followed(strokes, grips):
    """The left hand moves when the right one needs it, not when the page says: after the last note that wants the old shape and before the first that wants the new."""
    out = list(grips[:1])
    for t, new in grips[1:]:
        old = out[-1][1]
        if new == old:
            continue
        near_ = [r for r in strokes if abs(r[0] - t) < .16 and old[r[1]] != new[r[1]]]
        last = max((r[0] + .03 for r in near_ if r[2] == old[r[1]]), default=t)
        first = min((r[0] - .012 for r in near_ if r[2] == new[r[1]]), default=9e9)
        out.append((max(out[-1][0] + .001, min(max(t, last), first)), new))
    return out


def fingered(strokes, rng, uneven=1.0, whose=(THUMB, THUMB, THUMB, INDEX, MIDDLE, RING)):
    """Strokes as fingers on strings. whose: the finger each string belongs to, thumb on the low three; force, colour and place always move together, as they do in one hand.

    uneven: how unlike each other two notes are. Beside a real player (9 of 10 for a person, ours 4) the fingers were what was missing: that player's notes differ by 4.7 dB from one to
    the next, and in brightness by 20 dB from the dull to the pinched. Some are caught by the nail and choke, some only brushed, and a finger put down early for its next note
    ends the last one short."""
    arm = rng.uniform(0, 6)
    last, out, mood = {}, [], np.zeros(4)
    for i, (t, s, m, down, v, lead) in enumerate(strokes):
        tip = whose[s]
        place, slip, width, angle, rest = TIPS[tip]
        since = t - last.get(s, t - 2)
        last[s] = t
        tune = lead > .6
        mood[tip] = .55 * mood[tip] + rng.normal(0, .3 if tune else .42) * uneven  # how this finger happens to be standing, which it keeps for a note or two
        force = 5.2 * v ** .9 * np.exp((.3 if tune else .34) * mood[tip])
        force = 3.2 * np.tanh(force / 3.2)  # a string only goes so far
        # A finger in a hurry, or coming from far, is the one that goes wrong.
        rushed = (np.clip(1 - since / .5, 0, 1) + (abs(s - strokes[i - 1][1]) / 5 if i else 0)) * (not tune) * uneven
        caught, brushed_ = rng.random() < .05 + .22 * rushed, rng.random() < .07 + .1 * rushed
        deep = np.clip(force / 2, .25, 2)
        # The tune is pushed into the top with the flesh. Where the phrase leans hardest it gets fuller, never sharp: with force and nail together one note in ten leapt out.
        nail = min(.62, .1 + .6 * (lead - 1) + .3 * mood[tip]) if tune else .35 + .3 * lead + .2 * (deep - 1) + .55 * mood[tip]
        early = rng.uniform(.04, .15) if not tune and rng.random() < .4 * uneven else 0.
        if caught and not tune and uneven:
            nail, force, early = 1.2, force * .6, max(early, .05)
        elif brushed_ and not tune and uneven:
            nail, force = -.2, force * .75
        nail = np.clip(nail, -.2, 1.2)
        place = place + .025 * tune + .022 * np.sin(2 * np.pi * t / 11 + arm) - .045 * (nail - .4) + rng.normal(0, .005)
        out.append(Touch(s, t, force, float(np.clip(place, .08, .32)), float(slip * 1.9 * .28 ** nail * deep ** -.3), width * (1.5 - .8 * nail), angle - .35 * (deep - 1) + rng.normal(0, .08), float(min(max(rest * (1.3 - .4 * nail), early), .35 * since)), 1., .1 + .14 * max(0, nail) * (s < 3)))
    return out


def plucked(strokes, grips, tuning, end, seed, begin=0.0, squeeze=1.5, life=1.0, sway=0.0, hears=(), uneven=1.0, tone=(), **air):
    """The same strokes, phrased, by four fingers on a guitar that keeps ringing. When a finger comes down on a string that is still ringing, or leaves it, and
    nobody plucks it there, that is a hammer-on or a pull-off: write it as a second shape inside the bar. life, sway, hears: phrased(). uneven: fingered(). The rest goes to flattop.play."""
    rng = np.random.default_rng(seed + 5)
    strokes = phrased(strokes, rng, life, sway, [(a - begin, b, v) for a, b, v in hears])
    grips = followed(strokes, grips)
    touches, hammered = slurred(fingered(strokes, rng, uneven * life), grips, tuning)
    return near(flattop.play(touches, grips, tuning, round(end * SR), seed, hammered=hammered, **air), None, squeeze, (bell(740, 5, 1), shelf(1500, 2.5), *tone))


def by_hand(events, grips, tuning, end, seed, begin=0.0, squeeze=1.15, sway=0.0, hears=(), life=1.0, tone=(bell(740, 5, 1), shelf(1500, 2.5)), **air):
    """The page through fingers.py: a hand that is one person's, on the strings of flattop.py, as a record keeps it but hardly squeezed. A real player's own touches stood out 5 dB a note through these strings and 2.3 after near()."""
    touches, grips, marks = fingers.perform(events, grips, tuning, seed, [(a - begin, b, v) for a, b, v in hears], life, sway)
    touches, slurs = slurred(touches, grips, tuning)
    y = fingers.heard(round(end * SR), touches, grips, marks, tuning, seed, hammered=slurs, **air)
    y = fx(band(y, 70, 16000), shelf(230, 5), shelf(650, 4), shelf(1500, 5), *tone)
    y = fx(y * db(-20 - level(y)), comp(-28, squeeze, 18, 220))
    return y * db(-20 - level(y))


def slurred(touches, grips, tuning):
    """Where the left hand changes a string that is ringing and nobody plucks: (touches with it, [(seconds, string)])."""
    touches, hammered = list(touches), []
    for s in range(6):
        own = [(t, g[s]) for t, g in grips]
        for (_, a), (t, b) in zip(own, own[1:]):
            before = [e for e in touches if e.string == s and e.start < t - .04 and e.force]
            if a and b and a != b and abs(b - a) <= 3 and before and t - before[-1].start < .75 and not any(e.string == s and abs(e.start - t) < .09 for e in touches):
                hammered.append((t, s))
                fret = 2 ** (-(max(a, b) - tuning[s]) / 12)
                touches.append(Touch(s, t + .003, before[-1].force * (.5 if b > a else .4), fret * .955, .0011 if b > a else .0007, .008, .15 if b > a else 1.2, .0025, 0., 0.))
    return touches, hammered


def rung(strokes, grips, tuning, end, seed, begin=0.0, air=.16, squeeze=1.5, life=1.0, sway=0.0, hears=(), uneven=1.0):
    """plucked() on the strings strum() uses, which ring into each other more. It is the fuller and the less distinct of the two: behind somebody it wins, alone it loses."""
    plucks, rng = [], np.random.default_rng(seed + 5)
    strokes = phrased(strokes, rng, life, sway, [(a - begin, b, v) for a, b, v in hears])
    grips = followed(strokes, grips)
    # The strings bring loud and soft together, to the power .68, for the strums they were made for. A picking hand that means it is let through.
    middle, mood, touched = np.median([r[4] for r in strokes]), np.zeros(6), []
    for t, s, m, down, v, lead in strokes:
        mood[s] = .55 * mood[s] + rng.normal(0, .3) * uneven * life
        touched.append((t, s, m, down, min(.9, middle * (v / middle) ** 1.8 * np.exp((.3 if lead > .6 else .6) * mood[s]))))
    for s in range(6):
        lane = sorted((t, m, down, v, False) for t, k, m, down, v in touched if k == s)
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
    return close(wood(plucks, grips, tuning, round(end * SR), seed), None, air, squeeze)


def fretted(grips, tune, tuning):
    """The same hands with a tune on top: [(seconds, midi, seconds long)] are held down on the thinnest string that has the note, over whatever chord is there. Returns the hands and [(seconds, string)]."""
    out, own, chord, where = [], {}, grips[0][1], []  # a tune may begin a hair before the first chord does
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
    body: "model" is the string model as Static has it. "wood" is the same strings phrased, with the hole in their tone filled, and takes what
    rung() takes: older than "measured", which beat it everywhere. "measured" is flattop.py, the picked guitar for every new song, and takes what plucked() takes; "twelve" is the same with twelve strings."""
    last = last or score.total
    tuning, rng = tuple(p + capo for p in STANDARD), np.random.default_rng(seed)
    begin = max(0, score.at(first) - .4)
    strokes, events = [], []  # events: the same with nothing added, for a hand that has its own reasons
    grips = [(score.at(bar, six / 4) - begin, tuple(None if k == "x" else p + int(k) for p, k in zip(tuning, shape))) for bar in range(first, last) for six, shape in hands[score.bars[bar]]]
    if tune:
        grips, where = fretted(grips, [(score.at(b, q) - begin, m, score.long(b, q, d)) for b, q, m, d, _ in tune], tuning)
        for (t, k), (b, q, m, d, v) in zip(where, tune):
            ledger.note(who, begin + t, m, score.long(b, q, d))
            strokes.append((t + rng.normal(0, .004), k, m, q % 1 == 0, v * .01 * rng.uniform(.92, 1.1)))
            events.append((t, k, m, v * .01, round(q * 4), b))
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
            events += [(t, s, hand[s], v * .01, six, bar) for s in line]
            for j, s in enumerate(line):
                ledger.note(who, begin + go, hand[s], score.long(bar, six / 4, 1))
                strokes.append((go, s, hand[s], down, v * .01 * (1 if j == 0 else .86) * (1.2 if s == 5 else .9 if s in (3, 4) else 1) * rng.uniform(.9, 1.12)))
                go += (.0055 if down else .0042) * rng.uniform(.7, 1.4)
    out = np.zeros((score.N, 2), "f")
    if not strokes:
        return out
    if body == "fingers":
        put(out, trim(by_hand(events, grips, tuning, score.at(last) - begin + 4, seed, begin=begin, **air), .01, 1.2), begin)
        return out
    strokes.sort(key=lambda r: r[0])
    if body != "model":
        how = dict(wood=rung, measured=plucked, twelve=partial(plucked, kind=TWELVE, tone=(shelf(230, -3), shelf(1900, 5))))[body]
        y = how(strokes, grips, tuning, score.at(last) - begin + 4, seed, begin=begin, **air)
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
