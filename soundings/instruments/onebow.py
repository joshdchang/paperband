"""One player and one bow: a cello, a fiddle or a viola, near you, that says words.

One recording a note, however well each is treated, is a row of notes: every one has its own beginning and its own swell, and Josh heard it at once in the first of these ("robotic and pulsey in the details", 23 Dec 2026).
So a line here was really played, in some other tune: runs of notes as one violinist or one cellist bowed them, bent onto ours. A run of two to eight comes from one place in one take, with the arm, the turns of the bow, the joins
and the unevenness it had. Two things are changed: how high, by a few keys, and how long each note is, in its middle only. Where two runs meet it is at a place where a bow turned. The takes are in banks/phrases (banks/tools/phrases.py).
The instrument's body is taken away before a run is moved and given back after, so that only the string moves; and a viola is the violinist's strings on a viola's body (boxes.npz)."""
from functools import lru_cache

from pathlib import Path

import numpy as np
import soundfile as sf
from numba import njit
from scipy.ndimage import gaussian_filter1d, uniform_filter1d
from scipy.signal import fftconvolve

from .. import BANKS, SR
from ..sound import db, lowpass
from . import instrument
from .playing import FULL
from .sings import Word, sings

H, RATE = .005, 200
# open: its strings. who: whose playing it is, and whose instead when a line lies too high for them. far: keys a run may be moved. dark, edge: Hz, and how many dB what is over it lies under the rest
HANDS = dict(cello=dict(open=(36, 43, 50, 57), who=("cello", "violin"), far=6, dark=500, edge=-7), viola=dict(open=(48, 55, 62, 69), who=("violin",), far=9, dark=700, edge=-7), violin=dict(open=(55, 62, 69, 76), who=("violin",), far=6, dark=1000, edge=-10))


@lru_cache(None)
def library(name):
    """rows: take, place in it, then as banks/tools/phrases.py has them: start, stop, key, first, last, hole before it, level, the loudest knock in it, and then the seconds from its end until anything else is heard."""
    z = np.load(BANKS / "phrases" / name / "notes.npz")
    takes = sorted(k[:-6] for k in z.files if k.endswith(".notes"))
    rows = np.concatenate([np.c_[np.full(len(z[f"{t}.notes"]), i), np.arange(len(z[f"{t}.notes"])), z[f"{t}.notes"]] for i, t in enumerate(takes)])
    curves = {t: z[f"{t}.curves"].astype(float) for t in takes}
    free = []
    for r in rows:  # by ear and not by the list of notes, which has no chords in it
        after = curves[takes[int(r[0])]][1][int(r[3] / H) - 8:][:140]
        up = np.flatnonzero(after > np.minimum.accumulate(after) + 5)
        free.append((up[0] if len(up) else len(after)) * H - .04)
    return takes, np.c_[rows, free], curves, z["hz"], z["box"]


@lru_cache(None)
def wood(name, inside):
    """An instrument's body, its broad shape and what is under 4.5 dB of its hills, as a short sound; -1 takes it away."""
    if (BANKS / "phrases" / name).exists():
        *_, hz, box = library(name)
    else:
        z = np.load(Path(__file__).with_name("boxes.npz"))
        hz, box = z["hz"], z[name]
    broad, size = gaussian_filter1d(box, 12, mode="nearest"), 16384
    curve = broad + 4.5 * np.tanh((box - broad) / 4.5)
    f = np.fft.rfftfreq(size, 1 / SR)
    c = np.fft.irfft(np.interp(np.log(np.maximum(f, 1)), np.log(hz), np.maximum(curve, curve.max() - 26)) * inside * np.log(10) / 20)
    c[1: size // 2] *= 2
    c[size // 2 + 1:] = 0
    return (np.fft.irfft(np.exp(np.fft.rfft(c)))[: size // 2] * np.hanning(size)[size // 2:]).astype("f")


@lru_cache(maxsize=24)
def take(name, stem):
    x = sf.read(BANKS / "phrases" / name / f"{stem}.flac", dtype="float32")[0]
    e = np.mean(x[: len(x) // 960 * 960].reshape(-1, 960) ** 2, 1)
    return (fftconvolve(x, wood(name, -1))[: len(x)] * .1 / np.sqrt(np.percentile(e, 95))).astype("f")  # each take as loud as the next, as its curves are


def matched(line, rng, name, far=6, used=()):
    """Which real note every word is: [row of the library]. Runs really played one after another are worth a good deal; leaving one is cheap only where the bow turns in both."""
    takes, R, *_ = library(name)
    n, m = len(line), len(R)
    long, key, first, last, hole = R[:, 3] - R[:, 2], R[:, 4], R[:, 5] > 0, R[:, 6] > 0, R[:, 7]
    follows = np.r_[False, (R[1:, 0] == R[:-1, 0]) & ~last[:-1]]
    plain = np.array([dict(deadpan=.1, exaggerated=.35).get(t.split("_")[-2] if "_" in t else "", 0) for t in takes])[R[:, 0].astype(int)] + .4 * np.maximum(0, R[:, 9] - 11)  # nor any note with a knock in it
    plain = plain + .5 * ((plain == .1) & (long > .8))  # a long note played with nothing in it on purpose is the first thing called a machine
    plain = plain + .08 * np.maximum(0, hole - 5) * ~first  # a note that all but stops the one before it is one more beginning
    favour = rng.uniform(0, .25, m)
    for j in used:  # nobody plays a thing the same way twice
        favour[max(0, j - 1): j + 2] += 2.5
    cost, shift = np.zeros((n, m)), np.zeros((n, m))
    for i, w in enumerate(line):
        o = np.log(w.long / long)
        shift[i] = w.key - key
        starts, ends = i == 0, i == n - 1
        cost[i] = (1.0 * np.abs(o) + 2.5 * np.maximum(0, np.abs(o) - .55) + .08 * np.abs(shift[i]) + 50 * (np.abs(shift[i]) > far) + plain + favour
                   + .15 * hole * ("+sl" in w.word) + (1.6 * ~first if starts else 1.2 * first) + (1.4 * ~last + 1.5 * (R[:, 10] < .2) if ends else 2.5 * last))
    back, best = np.zeros((n, m), int), cost[0]
    for i in range(1, n):
        w = line[i]
        turns = (1 - w.shut) * (not w.more) + (w.key == line[i - 1].key)
        cut = 3.6 - .8 * min(1, turns) + .9 * np.exp(-np.maximum(hole, 0) / 3)  # a run is left where the new note begins with a turn of the bow
        any_ = int(np.argmin(best))
        on = np.full(m, np.inf)
        j = np.flatnonzero(follows)
        d = np.abs(shift[i][j] - shift[i - 1][j - 1])
        on[j] = best[j - 1] + .2 * d ** 1.25 + .05 * np.maximum(0, np.abs(R[j, 8] - R[j - 1, 8] - 8 * (line[i].hard - line[i - 1].hard)) - 2) ** 1.2 + (.5 * (hole[j] < 3) if w.key == line[i - 1].key else 0)
        back[i] = np.where(on < best[any_] + cut, np.arange(m) - 1, any_)
        best = cost[i] + np.minimum(on, best[any_] + cut)
    rows = [int(np.argmin(best))]
    for i in range(n - 1, 0, -1):
        rows.append(int(back[i][rows[-1]]))
    return rows[::-1]


@njit(cache=True)
def lay(x, place, rate, n, period, size=1536):
    """x read at rate (speed for every sample), kept near place (where in x every sample should be) by stepping whole swings of the string when it has strayed. Between steps it is the recording, untouched."""
    hop, out = size // 2, np.zeros(n + size)
    win = .5 - .5 * np.cos(2 * np.pi * (np.arange(size) + .5) / size)
    at, steps = place[0], 0
    for o in range(0, n, hop):
        want, p = place[o], period[o]
        slack = max(.011 * 48000, 1.1 * p)
        if o and abs(at - want) > slack:
            top, went = -1e9, at
            a0, look = int(at), 1100
            c0 = 1e-9
            if 0 <= a0 < len(x) - look:
                for i in range(0, look, 3):
                    c0 += x[a0 + i] ** 2
                for s in range(int(want - .8 * p), int(want + .8 * p) + 1):
                    if s < 0 or s + look >= len(x):
                        continue
                    dot, e = 0., 1e-9
                    for i in range(0, look, 3):
                        dot += x[a0 + i] * x[s + i]
                        e += x[s + i] ** 2
                    v = dot / np.sqrt(e * c0)
                    if v > top:
                        top, went = v, s + (at - a0)
                steps += 1
                at = went
        pos, here = at, at
        for i in range(size):
            if i == hop:
                here = pos
            k = int(pos)
            if 1 <= k < len(x) - 2 and o + i < n + size:
                f = pos - k
                a, b, c, d = x[k - 1], x[k], x[k + 1], x[k + 2]
                out[o + i] += win[i] * (b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a))))
            pos += rate[min(o + i, n - 1)]
        at = here
    return out[:n], steps


def runs(line, rows):
    """[(first word, one past the last)] that come from one place."""
    cuts = [0] + [i for i in range(1, len(rows)) if rows[i] != rows[i - 1] + 1] + [len(rows)]
    return list(zip(cuts, cuts[1:]))


def bend(name, body, line, a, b, rows, shake, loud, cuts):
    """One run of words as one stretch of a take: (sample it begins at, sound). cuts: {word: keys above it that a finger brushes on the way in}."""
    takes, R, curves, *_ = library(name)
    r = R[rows[a: b]]
    stem = takes[int(r[0, 0])]
    x, (m, e) = take(name, stem), curves[stem]
    words = line[a: b]
    ends, enters = b == len(line), a == 0
    # where every word begins, in ours and in theirs
    ours, theirs = [w.at for w in words], list(r[:, 2])
    lead = .05 if enters else .02  # one bow hands over to the next in a fiftieth of a second: longer, and two notes are heard at once
    tail = min(.5, max(.12, (r[-1, 3] - r[-1, 2]) * .25)) if r[-1, 6] else .05
    free = r[-1, 10] - .06  # quiet there is before the note that came next in theirs, not a moment of which is let in
    tail = (min(tail, free) if free > .05 else .05) if ends else .015
    over = r[-1, 3] - (0 if free > .05 else min(.13 if ends else .05, .4 * (r[-1, 3] - r[-1, 2])))  # the finger is on its way to theirs a little before it is heard to be there
    end = words[-1].at + words[-1].long + (min(.12, .4 * words[-1].rest) if ends else 0)  # and there it rings a little into the rest
    ours, theirs = ours + [end], theirs + [over]
    T, S = [ours[0] - lead], [theirs[0] - lead]
    for i, w in enumerate(words):
        lo, ls = ours[i + 1] - ours[i], theirs[i + 1] - theirs[i]
        edge = min(.1, .32 * lo, .32 * ls)
        T += [ours[i] + edge, ours[i + 1] - edge]
        S += [theirs[i] + edge, theirs[i + 1] - edge]
    T, S = [*T, end + tail], [*S, over + tail]
    t = np.arange(round(T[0] * RATE), round(T[-1] * RATE) + 1) / RATE
    s = np.interp(t, T, S)
    # how far every moment is moved: the run's own bends and slides are in the recording already, and stay
    keys = np.array([w.key for w in words], float)
    near = np.round(r[:, 4])
    sat = [np.median(m[int((q + .3 * (z - q)) / H): int((q + .75 * (z - q)) / H) + 1]) for q, z in r[:, 2:4]]  # where their finger was once it had arrived
    shift = keys - (near + np.clip(sat - near, -.6, .6))
    p = np.full(len(t), shift[0])
    for i in range(1, len(words)):
        u = np.clip((t - ours[i]) / .05 + .5, 0, 1)
        p += (shift[i] - shift[i - 1]) * u * u * (3 - 2 * u)
    at = np.clip(s / H, 0, len(m) - 1)
    fast = gaussian_filter1d(m, 2) - uniform_filter1d(m, 37)
    p -= (1 - shake) * np.clip(np.interp(at, np.arange(len(m)), fast), -.4, .4)
    for i in range(max(a, 1), b):  # a finger that slides, or goes over inside the bow
        over = .15 if "+slide" in line[i].word else .045 if "+slur" in line[i].word else 0
        if over and line[i - 1].rest <= .12:
            u = np.clip((t - line[i].at) / min(over, .5 * line[i].long), 0, 1)
            p += (line[i - 1].key - line[i].key) * (1 - u * u * (3 - 2 * u)) * (t >= line[i].at)
    for i, up in cuts.items():
        if a <= i < b:
            p += up * np.clip(1.6 - np.abs(t - line[i].at - .025) / .02, 0, 1)
    p = gaussian_filter1d(p, 1.2, mode="nearest")
    key = np.interp(t, ours[:-1], near) if len(words) > 1 else np.full(len(t), near[0])
    n = (len(t) - 1) * SR // RATE
    fine = np.arange(n) / SR + t[0]
    y, _ = lay(x.astype(float), np.interp(fine, t, s) * SR, 2 ** (np.interp(fine, t, p) / 12), n, SR / (440 * 2 ** ((np.interp(fine, t, key) - 69) / 12)))
    y = fftconvolve(y, wood(body, 1))[: n]
    # one weight for the whole run, and only a leaning towards the words that matter
    ev = np.interp(at, np.arange(len(e)), e)
    got = np.array([np.percentile(ev[(t >= o) & (t < z)], 70) if ((t >= o) & (t < z)).any() else -10 for o, z in zip(ours, ours[1:])])
    want, w = np.array(loud[a: b]), np.array([v.long for v in words])
    base = np.average(want - got, weights=w)
    off = want - got - base  # what a line does by itself is let be; a whole forte or echo out of the other tune isn't
    more = np.sign(off) * (.4 * np.minimum(np.abs(off), 3) + .85 * np.clip(np.abs(off) - 3, 0, 9))
    g = np.full(len(t), base + more[0])
    for i in range(1, len(words)):
        g += (more[i] - more[i - 1]) * np.clip((t - ours[i]) / .16 + .5, 0, 1)
    g = db(gaussian_filter1d(g, 8, mode="nearest"))
    g *= np.clip((t - t[0]) / (.045 if enters else .035), 0, 1) ** .6
    g *= np.clip((t[-1] - t) / (max(tail, min(.35, .45 * words[-1].long)) if ends else .035), 0, 1) ** (1.5 if ends else .6)
    return round(t[0] * SR), (y * np.interp(fine, t, g)).astype("f")


def spoken(line):
    """A line in the pieces nothing sounds between."""
    out = [[]]
    for w in line:
        out[-1].append(w)
        if w.rest > .12:
            out.append([])
    return [p for p in out if p]


def cuts(line, rng, much):
    """{word: keys} A folk hand's small notes: a finger brushed from above on the way into a word that is leaned on, never two running, and into any note a part marks cut."""
    out, notes = {}, {w.key % 12 for w in line}
    for i, w in enumerate(line):
        if w.long > .1 and "+cut" in w.word or w.lean and w.long > .28 and i - 1 not in out and not w.more and rng.random() < much:
            out[i] = next((k for k in (2, 1, 3) if (w.key + k) % 12 in notes), 2)
    return out


def drones(name, line, much, rng):
    """The open string beside the one being played, where it agrees with every note over it: [Word]. Under the notes a part marks drone, and for a bow now and then, as an old-time hand does (much)."""
    bows = []
    for w in line:
        marked = "+drone" in w.word
        if not bows or marked != bows[-1][0] or not marked and w.at + w.long - bows[-1][1][0].at > 1.6:
            bows.append((marked, []))
        bows[-1][1].append(w)
    out = []
    for marked, over in bows:
        long = over[-1].at + over[-1].long - over[0].at
        if not marked and (not much or long < .4 or not any(w.lean for w in over) or rng.random() > much):
            continue
        held = [w for w in over if w.long > .15] or over
        good = (0, 3, 4, 5, 7, 8, 9, 10) if marked else (0, 3, 4, 7)
        fits = [k for k in HANDS[name]["open"] if all(2 < w.key - k < 15 and (w.key - k) % 12 in good for w in held)]
        if marked and not fits:  # no open string agrees: a finger laid on the next string, a fifth under the lowest of them
            fits = [k for k in [min(w.key for w in held) - 7] if k >= HANDS[name]["open"][0]]
        if fits:
            out.append(over[0]._replace(key=fits[-1], hard=max(w.hard for w in over) * .26, lean=False, long=long * .97, rest=9.0, word=""))
    return out


def whose(name, line):
    """Whose playing a line is made of: the first whose own notes come near enough to it."""
    who, far = HANDS[name]["who"], HANDS[name]["far"]
    miss = [sum(w.long for w in line if (np.abs(library(k)[1][:, 4] - w.key) < far - 2).sum() < 12) for k in who]
    return who[int(np.argmin(miss))]


def one_arm(name, x, line, loud, edge, keeps=.3):
    """What the player did with loudness and with colour, brought most of the way to one steady arm drawn through the whole line. Their bow was playing concert music, and its swells, heard in our tune, are the pulse Josh named.
    The lines he likes move 1.5 dB from one note to the next and 4 to 8 inside a long one, and are dark. keeps: how much of the player's own unevenness is left; edge: dB, how bright."""
    hop, n, fine = SR // RATE, len(x) // (SR // RATE), np.arange(len(x)) / SR
    size = lambda y: 10 * np.log10(gaussian_filter1d(np.mean(y[: n * hop].reshape(n, hop) ** 2, 1), 4) + 1e-9)
    t = np.arange(n) / RATE
    a, z = line[0].at + .07, line[-1].at + max(.1, line[-1].long - min(.45, .5 * line[-1].long))  # how a line is let go of is the player's own
    inside, on = np.clip(t, a, z), (t >= a) & (t <= z)
    steady = lambda off, most: db(np.interp(fine, t, gaussian_filter1d(np.interp(inside, t, np.clip(off, -most, most)), 3, mode="nearest")))
    # its colour
    f0 = 440 * 2 ** ((np.average([w.key for w in line], weights=[w.long for w in line]) - 69) / 12)
    split = max(HANDS[name]["dark"], 2.4 * f0)  # never between a note and its own first overtones: that is a flute, or a man with a cold
    low = lowpass(x[:, None], split, 2)[:, 0]
    hair = x - lowpass(x[:, None], 3500, 1)[:, 0]  # the bow itself, which stays when the rest is made dark: without it a string is "hollow", "rubbery"
    shine = size(x - low) - size(low)
    tone = np.median(shine[on]) if on.any() else 0
    x = low + (x - low + .6 * hair) * steady((1 - keeps) * gaussian_filter1d(tone - shine, 6) + HANDS[name]["edge"] - tone + edge, 16)
    # its weight
    e, at, want = size(x), [], []
    for w, v in zip(line, loud):  # it leans a little into a long word and is on its way out of it before the next
        at += [w.at + .4 * w.long] if w.long < .6 else [w.at + .25, w.at + .75 * w.long]
        want += [v] if w.long < .6 else [v + .4, v - 1.2]
    aim = gaussian_filter1d(np.interp(t, at, want), 40, mode="nearest") - 20  # an arm is too heavy to weigh every syllable
    each = [np.median((aim - e)[(t >= w.at + .15 * w.long) & (t <= w.at + .85 * w.long)]) if w.long > .03 else 0 for w in line]  # a whole note too loud or too soft is put right; what moves inside one keeps some of itself
    whole = gaussian_filter1d(np.asarray(each)[np.clip(np.searchsorted([w.at for w in line], t, "right") - 1, 0, None)], 9, mode="nearest")
    rest = np.minimum(aim - e - whole, np.where(t > line[-1].at + .3 * line[-1].long, 2, 9))  # a string that has stopped is not lifted: there is only the room in it
    return (x * steady(whole + np.where(rest < 0, 1 - .5 * keeps, 1 - keeps) * rest, 24)).astype("f")


def tell(name, lines, seconds, rng, shake=.2, grip=1.0, graces=0.0, drone=0.0, say=None):
    """say: a list to be told in, for every run, when, its words, whose take, where in it, and how far each note was moved and stretched."""
    out, used = np.zeros((round(seconds * SR), 1), "f"), {}

    def lay_in(line, flicks):
        who = whose(name, line)
        was = used.setdefault(who, [])
        rows = matched(line, rng, who, HANDS[name]["far"], was)
        was += rows
        loud = [17 * np.log10(max(w.hard, .05)) for w in line]
        soft = float(np.average(loud, weights=[w.long for w in line]))
        loud = [soft + .8 * (v - soft) for v in loud]
        mine = np.zeros_like(out)
        for a, b in runs(line, rows):
            i, y = bend(who, name, line, a, b, rows, shake, loud, flicks)
            y, i = y[max(0, -i):], max(0, i)
            y = y[: max(0, len(out) - i)]
            mine[i: i + len(y), 0] += y
            if say is not None:
                takes, R, *_ = library(who)
                say.append((round(line[a].at, 1), [w.word for w in line[a: b]], takes[int(R[rows[a], 0])], round(float(R[rows[a], 2]), 1), [(int(w.key - round(R[j, 4])), round(float(w.long / (R[j, 3] - R[j, 2])), 2)) for w, j in zip(line[a: b], rows[a: b])]))
        out[:, 0] += one_arm(name, mine[:, 0], line, loud, .35 * soft + 1.5 + 6 * (grip - 1))

    for line in (p for whole in lines for p in spoken(whole)):
        lay_in(line, cuts(line, rng, graces))
        for w in drones(name, line, drone, rng):
            lay_in([w], {})
    return near(out[:, 0])


def near(y, air=.06):
    """To one microphone near it, and a little of a small room round it."""
    out = np.stack([y, y], 1)
    for c, times in enumerate(((.0071, .0113, .0197, .0291), (.0083, .0127, .0173, .0317))):  # the nearest walls
        for j, s in enumerate(times):
            k = round(s * SR)
            out[k:, c] += y[:-k] * np.float32(air * 1.6 / (1 + .5 * j) * (-1) ** j)
    return out * np.float32(db(FULL + 20))


def play(name, notes, seconds, seed=0, shake=.2, grip=1.0):
    """Notes with less than a breath between them are one line."""
    rng, lines = np.random.default_rng([seed, 41]), []
    rows = sorted((*r, "") if len(r) == 4 else r for r in notes)
    for j, (at, key, long, hard, how) in enumerate(rows):
        gap = rows[j + 1][0] - at - long if j + 1 < len(rows) else 9.0
        w = Word(at, key, long if gap > .12 else long + gap, hard, " ".join("+" + k for k in ("cut", "drone", "slur", "slide") if k in how), long > .4, "slur" in how or "slide" in how, .0, .82, 0, False, False, max(0.0, gap))
        if lines and lines[-1][-1].rest <= .12:
            lines[-1].append(w)
        else:
            lines.append([w])
    return tell(name, lines, seconds, rng, shake, grip)


def _known(called, name, low, high, about, also=None, tires=127):
    @instrument(called, low, high, ways=("slur", "slide", "cut", "drone"))
    def one(notes, seconds, seed=0, shake=.2, grip=1.0):
        return play(name, notes, seconds, seed, shake, grip)
    one.__doc__ = about + " Phrases somebody bowed, bent onto yours. cut: a finger brushed from above on the way in. drone: the string beside it sounds too, open where that agrees. shake: how much of the player's own vibrato is left. grip: how hard the bow is held to the string."

    @sings(called, up=0 if name == "cello" else 12, press=1, tires=tires)
    @sings(also or called, up=0 if name == "cello" else 12, press=1, tires=tires)
    def telling(lines, seconds, seed=0, shake=.2, grip=1.0, graces=0.0, drone=0.0):
        return tell(name, lines, seconds, np.random.default_rng([seed, 7, len(lines), round(10 * seconds)]), shake, grip, graces, drone)


_known("solo_cello", "cello", 36, 81, "One dry cello near you.", also="cello")  # who has the tune when a song says cello; bowed.py keeps the plain one the finished songs were made with
_known("fiddle", "violin", 55, 91, "One folk fiddle in a small dry room.", tires=79)
_known("viola", "viola", 48, 84, "One viola near you, lower and darker than the fiddle.")
