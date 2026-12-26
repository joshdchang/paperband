"""A bass guitar somebody is holding. ensemble.bass(..., player="fingers" | "pick" | "palm") plays this.

Nine records' basses were measured (Feels Like, Wildest Dreams, Watch, War, Paper Teeth, and the four in Before the Lights Come On). What they share, and one recording a note cannot do:
  one line        a note is hardly ever silent before the next: the finger that will pluck lands on the string first and stops it for about a hundredth of a second
  slides          one note in ten is reached along the string, not plucked (on Watch, half of them)
  no two alike    each overtone comes out 4 to 6 dB different from one note to the next, though the loudness moves by 2: it is where along the string the finger was
  pitch           starts a little sharp, settles, and wanders by about 10 cents
  small noises    muted strokes between the notes, the fingers on the winding, a string let go
  round           nearly everything is under 250 Hz: an octave at 500 is 30 dB down
The sound is always a recording (Pastabass with the fingers, Growlybass with a pick, both CC0). A string built from its overtones was tried first: bent and stopped the same way it was taken for
"an almost pure humming". So the hands work on the recordings instead: they bend them, stop them, mute them and move along them."""
from collections import deque
from functools import lru_cache

import numpy as np

from .. import SR
from ..recordings import index, read
from ..sound import add, db, highpass, lowpass
from . import instrument
from .playing import STEP, bent, wander

OPEN = (28, 33, 38, 43)
GRAIN = -10  # dB: with this the top of the note stands to the bottom as it does on a CC0 recording of a bassist playing alone
TOUCH = ("fingers", "pick", "palm")

# the hands


def hands(notes, rng, kick=(), slides=.12, ghosts=.3, lock=.7, reach=0.):
    """[dict(t, hard, dead, path [(seconds in, midi, seconds the move takes)], end, on (string))]. notes: [(seconds, midi, seconds long, 0-1)], one at a time.
    reach: how often the hand sets off for the next note while this one still sounds, and that one is plucked as it gets there (a slow song: nearly every change of chord)."""
    notes, kick, out, place = sorted(notes), np.array(kick if len(kick) else [-9.]), [], 3.
    gaps = [b[0] - a[0] for a, b in zip(notes, notes[1:])]
    pulse, dig = np.median(gaps) if gaps else .3, 0.
    for i, (t, midi, long, hard) in enumerate(notes):
        dig = .6 * dig + rng.normal(0, .075)  # how deep the fingers are in the strings wanders
        near = kick[np.argmin(np.abs(kick - t))]
        when = t + rng.normal(0, .005)
        if abs(near - t) < .045:  # listening to the foot: just behind it
            when = (1 - lock) * when + lock * (near + rng.normal(.006, .003))
        then = notes[i + 1][0] if i + 1 < len(notes) else t + long
        end = then if then - t - long < .06 + .06 * long else t + long * rng.uniform(.93, 1.05)
        # the string whose fret is nearest to where the hand already is
        frets = [(abs(midi - o - place) + (3 if midi - o > 12 else 0) - (1.5 if midi == o else 0), j) for j, o in enumerate(OPEN) if midi >= o] or [(0, 0)]
        on = min(frets)[1]
        fret = midi - OPEN[on]
        if fret:
            place += .6 * (fret - place)
        last = out[-1] if out else None
        step = midi - notes[i - 1][1] if i else 0
        along = last and not last["dead"] and 1 <= abs(step) <= 5 and when - last["t"] > .11 and last["end"] > t - .03 and hard < .95
        if along and rng.uniform() < slides * (1.8 if abs(step) <= 2 else 1) and midi - OPEN[last["on"]] >= 1:
            move = rng.uniform(.035, .06) + .012 * abs(step)
            last["path"].append((when - last["t"] - move * .6, midi, move))
            last["end"], place = end, midi - OPEN[last["on"]]
            continue
        path = [(0., midi, 0.)]
        if fret > 3 and rng.uniform() < slides * .7 and (not last or when - last["end"] > .1 or abs(step) > 4):  # slid up into from below
            path = [(0., midi - int(rng.choice([1, 2, 2, 3])), 0.), (rng.uniform(.01, .03), midi, rng.uniform(.05, .09))]
        room = when - (notes[i - 1][0] if i else -9)
        if ghosts and room > 1.6 * pulse / 2 and room > .24 and rng.uniform() < ghosts * (.8 if hard > .7 else .4):
            out.append(dict(t=when - max(.085, pulse / 2 * (1 if pulse / 2 < .2 else .5)) + rng.normal(0, .006), hard=rng.uniform(.25, .5), dead=True, path=[(0., OPEN[on] + rng.uniform(2, 7), 0.)], end=when, on=on))
            if last:
                last["end"] = min(last["end"], out[-1]["t"])
        out.append(dict(t=when, hard=float(np.clip(hard * rng.uniform(.9, 1.08) * np.exp(dig), .05, 1)), dead=False, path=path, end=end, on=on))
    for a, b in zip(out, out[1:]):  # joined on the page is not always joined: a finger lets go early now and then
        if not a["dead"] and a["end"] >= b["t"] - .03 and b["t"] - a["t"] < .8 and rng.uniform() < .4:
            a["end"] -= rng.uniform(.03, .22) * (b["t"] - a["t"])
    for a, b in zip(out, out[1:]) if reach else ():
        far, long = b["path"][0][1] - a["path"][-1][1], b["t"] - a["t"]
        if not a["dead"] and not b["dead"] and far and abs(far) <= 9 and a["end"] >= b["t"] - .05 and long > .4 and rng.uniform() < reach:
            move = min(.4 * long, rng.uniform(.1, .17) + .012 * abs(far))
            a["path"].append((long - move * rng.uniform(.95, 1.05), b["path"][0][1], move))
            a["end"] = b["t"]
    return out


# the string


@lru_cache(400)
def fingered(row, speed, seconds):
    r = index("bass_electric")[row]
    y, pre = read("bass_electric", r, speed, seconds)
    return y.mean(1) * np.float32(db(-20 - r["level"])), pre


def picked(midi, v, take, seconds):
    from .guitar.electric import note
    y = note("bass", midi, "ff" if v > .8 else "f" if v > .42 else "p", take, seconds)
    return y * .7, 0.


@lru_cache(None)
def cracked():
    """The recordings with a crack in them. In nine of the hardest low ones the wave ran out of numbers and came round again from the other side: a jump twice as high as the note, on the pluck. 1:01 of The Ground Lets Go was one."""
    bad = set()
    for j, r in enumerate(index("bass_electric")):
        if r["layer"] >= 3:
            y = fingered(j, 1.0, 1.0)[0]
            if np.abs(np.diff(y, 2)).max() > np.abs(y).max():
                bad.add(j)
    return bad


def voice(n, rng, touch, after, used, lets=.03):
    """One pluck and everything the left hand does until it stops: (audio, seconds before the pluck). after: whether another pluck follows at once."""
    stop, hard, midi = max(.03, n["end"] - n["t"] - (rng.uniform(.006, .016) if after else 0)), n["hard"], n["path"][0][1]
    size = min(stop, 9) + .25
    if touch == "pick" and not n["dead"]:
        y, pre = picked(midi, hard, int(rng.integers(99)), size)
    else:
        rows = index("bass_electric")
        want = np.clip(1 + 1.5 * hard + rng.normal(0, .3), .6, 2.6) - (.8 if n["dead"] else 0)
        near = sorted({r["midi"] for r in rows if r["midi"] >= 31}, key=lambda m: abs(m - midi) + .1 * (m > midi))
        close = [j for j in sorted((j for j, r in enumerate(rows) if r["midi"] in near[:2]), key=lambda j: abs(rows[j]["midi"] - midi) / 4 + abs(rows[j]["layer"] - want) + rng.uniform(0, .4)) if j not in cracked()][:9]
        pool = [j for j in close if j not in used] or close
        used.append(pool[0])
        r = rows[pool[0]]
        y, pre = fingered(pool[0], 2 ** ((midi - r["midi"] - r["cents"] / 100) / 12), size)
        if touch == "fingers":  # those strings are flat-wound and hum like a voice; the grain of a round-wound one, over the note
            grain, _ = picked(midi, hard * .8, int(rng.integers(99)), size)
            at = round(pre * SR)
            m = min(len(grain), len(y) - at)
            y = lowpass(y, 1500, 1)
            y[at: at + m] += lowpass(highpass(grain[:m], 260), 3200, 1) * np.minimum(1, np.arange(m) / (.006 * SR)).astype("f") * np.float32(db(GRAIN + rng.normal(0, 2.5)))
    y = y[: round((size + pre) * SR)]
    t = np.arange(len(y) // STEP + 3) * STEP / SR - pre
    # the pitch
    cents = rng.normal(0, 3) + 8 * hard * np.exp(-np.maximum(t, 0) / .05) + 2.5 * wander(rng, len(t), .3)
    if stop > .8 and rng.uniform() < .45:
        cents += 7 * rng.uniform(.6, 1.3) * np.sin(2 * np.pi * rng.uniform(4.6, 5.6) * t) * np.clip((t - .3) / .4, 0, 1)
    way, dull = np.zeros(len(t)), np.zeros(len(t))
    for at, to, move in n["path"][1:]:
        x = np.clip((t - at) / move, 0, 1)
        here = np.interp(at, t, way)
        line = here + (to - midi - here) * x
        frets = np.round(line) + .5 * np.tanh(4 * (line - np.round(line))) / np.tanh(2)  # over every fret between
        way = np.where(t >= at, np.where(x < 1, .4 * line + .6 * frets, to - midi), way)
        dull += .5 * np.exp(-((t - at - .5 * move) / move) ** 2)
    # the level
    fall = .004 if after else lets * rng.uniform(.7, 1.5)
    gain = np.exp(-np.maximum(0, t - stop) / fall) * db(20 * np.log10(max(.08, hard)) + rng.normal(0, 1.1))
    if n["dead"]:
        gain = gain * np.exp(-np.maximum(t, 0) / rng.uniform(.012, .024)) * db(-1)
    if touch == "palm":
        gain = gain * np.exp(-np.maximum(t, 0) / rng.uniform(.16, .24))
        y = lowpass(y, 900 + 900 * hard, 1)
    out = bent(np.stack([y, y], 1), cents + 100 * way, gain * (1 - .3 * dull))[:, 0]
    # where along the string the finger was: a gentle hollow that is never in the same place
    spot = 440 * 2 ** ((midi - 69) / 12) / rng.uniform(.14, .27)
    late = max(1, round(SR / spot))
    out[late:] = out[late:] - rng.uniform(.05, .32) * out[:-late]
    return out, pre


@instrument("bass_played", 26, 72)
def play(notes, seconds, seed=0, touch="fingers", kick=(), slides=.12, ghosts=.3, lock=.7, reach=0., lets=.03):
    """The string as the pickup hears it, (n,). kick: the seconds the foot comes down (ensemble.feet). slides, ghosts: how much this player does of each. lock: how closely the foot is followed.
    reach: hands(). lets: seconds a note takes to go when no other follows it; .3 is a hand that opens instead of stopping the string."""
    rng, n = np.random.default_rng(seed), round(seconds * SR)
    out, used = np.zeros(n + SR, "f"), deque(maxlen=12)
    line = hands(notes, rng, kick, slides, ghosts, lock, reach)
    for i, one in enumerate(line):
        after = i + 1 < len(line) and line[i + 1]["t"] - one["end"] < .03
        if after:
            one["end"] = line[i + 1]["t"]
        if one["end"] <= one["t"]:
            continue
        y, pre = voice(one, rng, touch, after, used, lets)
        add(out, y, one["t"] - pre)
        for at, to, move in one["path"][1:]:  # the finger on the winding
            m = round((move + .03) * SR)
            add(out, (lowpass(highpass(rng.normal(0, 1, m).astype("f"), 900), 3000) * np.hanning(m)).astype("f") * db(-58 + 4 * one["hard"]), one["t"] + at)
    return out[:n]
