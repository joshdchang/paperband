"""The hand that picks. What to play is the page's; how is what somebody did, in one go, for as long as it fits.

    touches, grips, marks = perform(events, grips, tuning, seed)      # events: [(seconds, string 0-5 from the lowest, midi, how hard 0-1, sixteenth of the bar, bar)]

fingers.npz holds whole accompaniments by six guitarists who picked with their fingers (GuitarSet, CC BY 4.0; numbers, no sound): for every pluck when it came against the pulse, how hard and how bright beside that string's others, how long
before it the finger was already lying on the string, and whether that was heard. A new page is laid along those takes (follow): each stroke of ours is given a stroke of theirs in a like place, and the next of ours the next of theirs, so that
what one finger does still depends on what the others just did. The path only leaves a take where another fits better and is where this one was, in time and in strength, and it doesn't come back to bars it has used.

Nothing here is drawn at random. What the numbers can't know is worked out: which finger has the string, the tune led and the rest behind it, the string stopped by the finger that comes to pluck it, the sound that makes, the left hand.

UNFINISHED, 23 Dec 2026, and not the default: picked(body="fingers") asks for it. Josh hasn't heard it, and nobody has judged this version. Two versions before it were put beside a real player: 2 or 3 out of 10 for a person, against 9 or more for the player and 5 to 7 for that player's own touches
through this guitar, so most of what is wrong was in the hand. What gave it away: the same strokes copied two bars later, big accents out of their place, and chords that rang through every change. Since then follow() pays more for coming back and puts their accents where ours are, and left_hand() chokes the old
chord before the new one as they all do. Whether that worked is not known: it was only seen to run. Left to do: measure and judge it again, put it on a song, and only then make it the default."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal

from ... import SR
from ...sound import filtered_noise
from . import STANDARD, flattop
from .flattop import Touch

THUMB, INDEX, MIDDLE, RING = range(4)


@dataclass(frozen=True)
class Tip:
    """place: from the bridge, a part of the string. slip: seconds to let go. width: of what touches it. angle: 0 straight out of the top. rest: seconds it takes to find a string that is still. weak: dB."""
    place: float
    slip: float
    width: float
    angle: float
    rest: float
    weak: float


# The thumb is flesh, over the hole and along the string; index and middle have some nail; the ring finger is the thinnest, nearest the bridge and the weakest.
TIPS = Tip(.215, .00050, .0055, .95, .022, 0), Tip(.19, .00034, .0036, .5, .015, 0), Tip(.178, .00029, .0032, .42, .014, -.3), Tip(.16, .00025, .0029, .6, .018, -1.2)
WHO, SLOT, PER, OFF, ROLL, STRING, MIDI, HARD, FRONT, LAND, TOUCH, LONG, AGAIN, AT = range(14)  # the columns of fingers.npz


@dataclass(frozen=True)
class Marks:
    """What is heard besides strings: (seconds, string, dB beside the note it comes before, how much nail), and the left hand's (seconds, string, frets it travels, how hurried) or, where it lets go, (seconds, string, 0, dB)."""
    touch: tuple
    slide: tuple
    stops: tuple = ()  # (seconds, until, strings, how fast it dies)


def shape(t, low, high, midi, beat, many):
    """What a stroke is, for looking up another like it: a row for each."""
    n = len(t)
    before, after = np.diff(t, prepend=t[0] - .6), np.diff(t, append=t[-1] + .6)
    near = np.abs(t[:, None] - t[None]) < .6
    top = np.array([midi[i] >= midi[near[i]].max() - .5 for i in range(n)])
    way = np.sign(np.diff(high, prepend=high[0]))
    again = np.array([min((t[i] - t[j] for j in range(max(0, i - 24), i) if high[j] == high[i]), default=2.) for i in range(n)])
    return np.column_stack([np.log(np.clip(before, .06, 1.2)) * 1.6, np.log(np.clip(after, .06, 1.2)) * 1.2, low * .35, high * .45, way * .6, top * 1.8, beat, np.minimum(many, 4) * .7, np.log(np.clip(again, .1, 2.)) * .7])


def standing(slot, per):
    """Where in its beat a stroke stands: 1 on it, .5 half way, 0 beside it; and a little for the first of a bar."""
    u = slot % per
    return (np.where(u == 0, 1., np.where(2 * u == per, .55, 0)) + .3 * (slot % (4 * per) == 0)) * 1.1


@lru_cache(1)
def takes():
    """[(rows, first row of each stroke, what each stroke is, who played)], one for each take."""
    with np.load(Path(__file__).with_name("fingers.npz")) as f:
        names, take, rows = f["names"], f["take"], f["rows"]
    out = []
    for k, name in enumerate(names):
        r = rows[take == k]
        first = np.unique(r[:, WHO], return_index=True)[1]
        cut = [r[a:b] for a, b in zip(first, [*first[1:], len(r)])]
        what = shape(np.array([c[0, AT] for c in cut]), np.array([c[:, STRING].min() for c in cut]), np.array([c[:, STRING].max() for c in cut]), np.array([c[:, MIDI].max() for c in cut]), standing(r[first, SLOT], r[first, PER]), np.array([len(c) for c in cut]))
        out.append((cut, what, str(name).split("_")[0]))
    return out


@lru_cache(1)
def moves():
    """[(who, seconds there were for it, {string: (how far through that it was let go or -1, dB of the sound)})], one for each change of chord."""
    with np.load(Path(__file__).with_name("fingers.npz")) as f:
        names, m = f["names"], f["moves"]
    out = []
    for k in np.unique(m[:, 0]):
        for c in np.unique(m[m[:, 0] == k, 1]):
            r = m[(m[:, 0] == k) & (m[:, 1] == c)]
            if (r[:, 4] >= 0).any():
                out.append((str(names[int(k)]).split("_")[0], float(r[0, 2]), {int(q[3]): (float(q[4]), float(q[5])) for q in r}))
    return out


def person(seed):
    people = sorted({p for *_, p in takes()})
    return people[seed % len(people)]


def follow(what, bars, seed, want=0.):
    """For each of our strokes, (take, stroke) of theirs. Whoever is chosen first by seed is kept to: one person plays. want: dB each of ours is meant to stand out, so that what they leaned on falls where ours leans."""
    want = np.broadcast_to(want, len(what))
    lib = takes()
    row = np.concatenate([w for _, w, _ in lib])
    take = np.concatenate([np.full(len(w), k) for k, (_, w, _) in enumerate(lib)])
    nth = np.concatenate([np.arange(len(w)) for _, w, _ in lib])
    off = np.concatenate([[c[0, OFF] for c in cut] for cut, _, _ in lib])
    hard = np.concatenate([[c[:, HARD].max() for c in cut] for cut, _, _ in lib])
    me = person(seed)
    other = np.concatenate([np.full(len(w), .5 * (p != me)) for _, w, p in lib])
    m = len(row)
    one = np.where(np.r_[False, take[1:] == take[:-1]], np.arange(m) - 1, -1)  # the stroke before it in the same take
    was_off, was_hard = np.where(one >= 0, off[one], 0), np.where(one >= 0, hard[one], 0)
    used, path, last = np.zeros(m), [], None
    starts = [i for i in range(len(what)) if i == 0 or bars[i] // 4 != bars[i - 1] // 4]
    for a, b in zip(starts, [*starts[1:], len(what)]):  # four bars at a time, each knowing what has been used
        cost, back = None, np.zeros((b - a, m), int)
        for i in range(a, b):
            fit = np.abs(row - what[i]).sum(1) + .22 * np.abs(hard - want[i]) + other + used
            if i == a and last is None:
                cost = fit
                continue
            if i == a:
                cost = np.full(m, 1e9)
                cost[last] = 0
            # on to the next stroke of the same take, or past one, or somewhere else that is about where this one was
            cheap = np.argsort(cost)[:60]
            leap = cost[cheap][None] + 4.5 + np.abs(was_off[:, None] - off[cheap][None]) / .02 + np.abs(was_hard[:, None] - hard[cheap][None]) / 5
            where, best = cheap[leap.argmin(1)], leap.min(1)
            for d, c in ((1, 0.), (2, 1.6)):
                src = np.arange(m) - d
                ok = (src >= 0) & (take[src] == take)
                here = np.where(ok, cost[src] + c, 1e9)
                where, best = np.where(here < best, src, where), np.minimum(here, best)
            back[i - a], cost = where, best + fit
        k, own = int(cost.argmin()), []
        for i in range(b - 1, a - 1, -1):
            own.append(k)
            k = back[i - a, k]
        own = own[::-1]
        used *= .85  # what was done long ago may be done again; what was just done is a copy
        for k in own:
            used[max(0, k - 2): k + 3] += 5
        path, last = path + own, own[-1]
    return [(int(take[k]), int(nth[k])) for k in path]


def led(t, midi, hard):
    """The tune is what stands above everything near it. (is it the tune, dB to give each, how much the time waits there -1 to 1): it rises to the top of its phrase and falls away; what is under it steps back as it speaks and comes up again towards the next."""
    from .acoustic import arches
    near = np.abs(t[:, None] - t[None]) < .55
    top = np.array([midi[i] >= midi[near[i]].max() - .5 for i in range(len(t))])
    own, give = np.flatnonzero(top), np.zeros(len(t))
    if len(own) < 3:
        return top, give, np.zeros(len(t))
    swell, hold = arches(t, midi, hard, own)
    since = np.array([min((x - y for y in t[own] if y <= x + 1e-6), default=1.) for x in t])
    high = np.clip((midi - np.median(midi[own])) / 7, -1, 1)
    return top, np.where(top, .8 + 1.3 * swell + .7 * high, -.9 + 1.1 * np.clip(since / .9, 0, 1) + .7 * swell), hold


def perform(events, grips, tuning=STANDARD, seed=0, hears=(), life=1., sway=0., whose=(THUMB, THUMB, THUMB, INDEX, MIDDLE, RING), even=.5):
    """sway: seconds the top of a phrase may be waited for, by a guitar with nobody to keep up with. hears: whoever this hand plays under, [(seconds, seconds long, how hard 0-1)]: it is softer while they sing and steps up into the holes. life: how much of what somebody did is done, 1 is all of it. even: how much of the page's own loud and soft is
    taken back towards the middle, because the hand has its own."""
    events = sorted(events, key=lambda e: (e[0], e[1]))
    t = np.array([e[0] for e in events])
    who = np.cumsum(np.r_[True, np.diff(t) > .02]) - 1
    groups = [np.flatnonzero(who == k) for k in range(who[-1] + 1)]
    pick = lambda f, col: np.array([f(events[i][col] for i in g) for g in groups], float)
    at, bars = np.array([t[g].min() for g in groups]), [events[g[0]][5] for g in groups]
    what = shape(at, pick(min, 1), pick(max, 1), pick(max, 2), standing(np.array([events[g[0]][4] for g in groups]), 4), np.array([len(g) for g in groups]))
    top, give, hold = led(at, pick(max, 2), pick(max, 3))
    path, lib = follow(what, bars, seed, give), takes()
    page = 20 * np.log10(np.maximum([e[3] for e in events], .02))
    page = np.median(page) + (1 - even) * (page - np.median(page))
    out, touch, last, quiet = [], [], {}, []
    for k, (g, (a, b)) in enumerate(zip(groups, path)):
        theirs = lib[a][0][b]
        order = np.argsort(theirs[:, STRING])
        for j, i in enumerate(g):
            _, s, m, _, _, _ = events[i]
            q = theirs[order[round(j / max(1, len(g) - 1) * (len(order) - 1)) if len(g) > 1 else -1 if top[k] else 0]]
            # Theirs all land within a chord as they landed: thumb first, usually, and the tune last.
            # A thumb goes over its strings one after another, and what the fingers add to it comes a little behind; if theirs was one string there, at the pace of a slow thumb.
            roll = q[ROLL] if len(order) > 1 else .011 * j
            start = at[k] + life * (q[OFF] + (roll if len(g) > 1 else 0)) + sway * hold[k]
            tune = bool(top[k] and i == g[-1])
            db = page[i] + life * (q[HARD] + (.6 * give[k] if i == g[-1] or not top[k] else -1.5)) + TIPS[whose[s]].weak
            if hears:
                db += 20 * np.log10(1.15 - .45 * max((w * min(1, (start - x + .15) / .3, (x + long - start + .1) / .4) for x, long, w in hears if x - .15 < start < x + long + .1), default=0))
            was = last.get(s)
            since = start - was[0] if was else 9.
            tip = TIPS[whose[s]]
            force = 4.6 * 10 ** (db / 20)
            force = force if force < 3.5 else 3.5 + 2.5 * np.tanh((force - 3.5) / 2.5)  # a string only goes so far
            nail = float(np.clip((.22 if tune else .4) + life * q[FRONT] / 11, -.25, 1.15))
            # The finger that comes to pluck a string stops it first. How long before is theirs; a string that has all but died is met only just before.
            rest = min(q[LAND], .6 * since) if q[LAND] > 0 and since < 3 else tip.rest * (1.25 - .4 * nail)
            rest = float(min(max(rest, .006), .45 * since))
            if q[TOUCH] > -60 and since < 3:
                touch.append((start - rest, s, float(20 * np.log10(force) + q[TOUCH]), nail))
            out.append(Touch(s, float(max(.001, start)), float(force), float(np.clip(tip.place + .02 * tune - .045 * (nail - .4), .08, .32)), float(tip.slip * 1.8 * .28 ** nail * np.clip(force / 2, .3, 2) ** -.25), tip.width * (1.4 - .7 * nail), tip.angle - .3 * (force / 2 - 1), rest, 1., .1 + .14 * max(0, nail) * (s < 3)))
            last[s] = (start, force)
            if q[LAND] <= 0 and q[LONG] < q[AGAIN] - .15 and q[LONG] > .12:
                quiet.append((start + float(q[LONG]), s))
    stops = []
    for when, s in quiet:  # a hand laid on a string it has no more use for, or a left finger let up: it is silent until it is wanted again
        after = min((e.start - e.rest for e in out if e.string == s and e.start > when - .1), default=when + 9)
        if after > when + .06:
            stops.append((float(when), float(after), (s,), 55.))
    grips, slide, let, off = left_hand(out, grips, tuning, person(seed))
    return sorted(out + off, key=lambda e: e.start), grips, Marks(tuple(touch), tuple(slide), tuple(stops + let))


def left_hand(touches, grips, tuning, who):
    """It moves when the right one needs it: after the last note that wants the old shape and before the first that wants the new. For a new chord it all goes at once, and lets go well before it lands: what was sounding is choked by the fingers as they leave,
    with a small sound, and there is nearly nothing until the new chord speaks. All six guitarists do that at every change; when, which strings and how loud are theirs, from a change they had as long for. One finger moving is a tune, and nothing is let go."""
    out, slide, let, off, used = list(grips[:1]), [], [], [], {}
    lib, starts = moves(), np.array(sorted(e.start for e in touches))
    for t, new in grips[1:]:
        old = out[-1][1]
        if new == old:
            continue
        moved = [s for s in range(6) if old[s] != new[s] and old[s] is not None]
        last = max((e.start + .03 for e in touches if t - .3 < e.start < t + .12 and old[e.string] is not None and old[e.string] != new[e.string] and e.start < t - .005), default=t - .12)
        first = min((e.start - .012 for e in touches if t - .06 < e.start < t + .4 and new[e.string] is not None and old[e.string] != new[e.string]), default=t + .05)
        go = max(out[-1][0] + .001, min(max(last, first - .03), first))
        if len(moved) > 1:
            come = starts[starts > t - .06].min(initial=t + .05)
            left = starts[starts < come - .03].max(initial=come - .5)
            k = min(range(len(lib)), key=lambda k: abs(np.log(lib[k][1] / max(.05, come - left))) + .5 * (lib[k][0] != who) + .7 * used.get(k, 0))
            used[k] = used.get(k, 0) + 1
            theirs = lib[k][2]
            went = [p for p, _ in theirs.values() if p >= 0]
            usual, whole = float(np.median(went)), len(went) / len(theirs)
            for s in range(6):
                own = [e for e in touches if e.string == s and e.force and e.start < come - .02]
                part, loud = theirs.get(s, (usual, -22.))
                if part < 0 and s in moved and old[s] > tuning[s]:
                    part = usual  # a finger that has to be somewhere else can't have stayed
                if not own or part < 0 or s not in theirs and s not in moved and whole < .7:
                    continue
                when = max(left + part * (come - left), own[-1].start + .06)
                until = min((e.start - e.rest for e in touches if e.string == s and e.start > when), default=when + 9)
                if when > come - .015 or until < when + .03:
                    continue
                loud = min(max(loud, -40.), -6.)
                let.append((float(when), float(until), (s,), 55.))
                if old[s] is not None and old[s] > tuning[s]:  # it leaves the string by plucking it a little
                    off.append(Touch(s, float(when - .012), own[-1].force * 10 ** ((loud + 4) / 20), .955 * 2 ** (-(old[s] - tuning[s]) / 12), .0004, .006, 1., .002, 0., 0.))
                slide.append((float(when), s, 0, float(20 * np.log10(own[-1].force) + loud)))
        far = [(abs(b - a), s) for s, (a, b) in enumerate(zip(old[:3], new[:3])) if a and b and a > tuning[s] and b > tuning[s] and 1 < abs(b - a) < 9]
        haste = np.clip(.16 / max(.03, first - last), 0, 1)
        if far and haste > .25:
            d, s = max(far)
            slide.append((go, s, d, float(haste)))
        out.append((go, new))
    return out, slide, let, off


def noises(n, touches, marks, seed=0):
    """The hand, as force on the bridge in newtons: a finger landing on a string that is still moving, and skin along a winding. (n,)"""
    rng = np.random.default_rng(seed + 31)  # what a noise is made of, not when or how loud
    y = np.zeros(n + SR, "f")
    for t, s, db, nail in marks.touch:
        i, m = round(t * SR), round(.03 * SR)
        if not 0 <= i < n:
            continue
        u = np.arange(m) / SR
        hard = np.clip(nail, 0, 1)
        tick = filtered_noise(rng, m, 900 + 900 * hard, 3800 + 4500 * hard) * np.exp(-u / (.0035 if s > 2 else .006)) * np.minimum(1, u / .0004)
        thud = filtered_noise(rng, m, 90, 700) * np.exp(-u / .006) * np.minimum(1, u / .001)
        y[i: i + m] += ((tick + .5 * thud) * 10 ** (db / 20)).astype("f")
    for t, s, far, haste in marks.slide:
        if not far:  # fingers leaving a string
            m, i = round(.05 * SR), round((t - .004) * SR)
            if 0 <= i < n:
                u = np.arange(m) / SR
                y[i: i + m] += (filtered_noise(rng, m, 1300, 7000 if s < 3 else 5200) * np.exp(-u / (.011 if s < 3 else .006)) * np.minimum(1, u / .003) * 10 ** (haste / 20)).astype("f")
            continue
        long = .05 + .012 * far
        m = round(long * SR)
        u = np.linspace(0, 1, m)
        pace = np.sin(np.pi * u) ** .8
        wire = np.sin(2 * np.pi * np.cumsum((450 + 260 * far * pace) * (1 + .2 * rng.standard_normal(m))) / SR)
        i = round((t - .6 * long) * SR)
        if 0 <= i < n:
            y[i: i + m] += ((.6 * filtered_noise(rng, m, 900, 4200) + .4 * wire) * np.sin(np.pi * u) ** 2 * .05 * far ** .5 * haste).astype("f")
    return y[:n]


def heard(n, touches, grips, marks, tuning, seed=0, hand=1., tone=(), **air):
    """The strings (flattop) and the hand over the same body in the same room: (n, 2)."""
    tuned = tuple(m + c / 100 for m, c in zip(tuning, EAR))
    grips = [(t, tuple(None if m is None else e if m == o else e + (m - o) + (PRESS[s] + .4 * (m - o)) / 100 for s, (m, o, e) in enumerate(zip(g, tuning, tuned)))) for t, g in grips]
    kind, where, space, even, near = air.get("kind", flattop.STEEL), air.get("where", "booth"), air.get("space", .9), air.get("even", 0.), air.get("near", 1.)
    y = flattop.play(touches, grips, tuned, n, seed, hand=0, stops=marks.stops, **air)
    box = (flattop.evened(kind, where, space, even) if even else flattop.body(kind))[0][1]
    x = noises(n, touches, marks, seed) * hand * CLICK
    z = np.stack([signal.oaconvolve(x, box[e])[:n] for e in (0, 1)], 1)
    mid, side = z.mean(1, keepdims=True), (z[:, :1] - z[:, 1:]) / 2
    z = mid + near * side * np.array([[1, -1]])
    if space:
        r = flattop.walls(**flattop.ROOMS[where])
        z = z + space * np.stack([signal.oaconvolve(z[:, e], r[:, e])[:n] for e in (0, 1)], 1)
    return (y + z).astype("f")


EAR = (4, 8, 7, 0, 9, 3)  # cents: a guitar tuned by ear, as the ones in GuitarSet are. Every string of ours dead on the piano was a thing no guitar does
PRESS = (5, 4, 3, 1, 3, 1)  # cents sharper as soon as a finger holds it down, more on the thick strings
CLICK = .31  # what a string at one newton puts on the bridge just after it is let go: the touches were measured against that
