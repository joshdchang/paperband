"""People: made-up men and women who sing one syllable at a time, played like an instrument. Choirs, quartets, crowds, somebody answering. For a line with real words use soundings/person.

    from soundings.voice import people
    parts = dict(tenor=[(t, 60, .8, "fa"), (t + 1, 62, .8, "sol", 1.1)], bass=[...])      (second, note, seconds, syllable, how hard: 1 is singing out, .6 is easy, .3 is to himself)
    people.sing(s.N, parts, people.SQUARE)        a hollow square: four benches, all sorts, straight and loud
    people.sing(s.N, parts, people.CORNER)        four men round a street lamp: bass, baritone, tenor, high
    people.sing(s.N, dict(all=[...]), people.crowd(12))      a crowd in unison or on a chord, each in the octave they can reach
    people.breath(s.N, [t, ..], people.SQUARE)    everybody breathing in, so that they are ready at t
    people.one("treble", 67, "ooh", 1.2)          one syllable from one of them: (sound, seconds before the vowel)

Syllables: fa sol la mi, ah oh ooh, dum doh bom, sha wah ba, hm. The second is where the vowel lands: the f of "fa" comes before the beat, as it does from people.

A Who is one person: whose throat it is (bank), how big (size), where they stand (pan, far), how late they come in, how far out of tune they sit and how much they wander. The bank has a few throats; everybody made from the
same one gets another size and other goes, and never stands beside himself."""
import json
from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d

from .. import BANKS, SR
from ..person import vocal
from ..sound import bell, comp, db, fx, shelf

HOME, GRID = BANKS / "people", vocal.GRID
ALSO = dict(fa=("la", "ah"), sol=("doh", "oh"), la=("fa", "ah"), mi=("la",), oh=("sol", "doh", "ooh"), ooh=("oh", "sol"), ah=("la", "fa"), dum=("bom", "doh"), bom=("dum", "doh"), doh=("dum", "oh"), sha=("ba", "fa"), wah=("ah", "la"), ba=("fa", "la"), hm=("ooh",))

# syllables made here, from a long vowel and a mouth that shuts and opens: which vowel, what shuts it before (d the tongue, b and m the lips, w round lips, h nothing), and how much of it is hummed at the end
MADE = dict(dum=(("ah", "la"), "d", .5), bom=(("oh", "sol"), "b", .55), doh=(("oh", "sol"), "d", 0), ba=(("ah", "la"), "b", 0), wah=(("ah", "la"), "w", 0), hm=(("ah", "la"), "h", 1.), sha=(("ah", "la"), "sh", 0))
LEAD = dict(fa=.1, sol=.11, sha=.1, dum=.05, bom=.05, ba=.04, doh=.04, mi=.04, la=.03, wah=.03, hm=.04)  # one mouth: the note before is over when the next consonant begins


@dataclass(frozen=True)
class Who:
    bank: str
    size: float = 1.0  # 1.05 is a longer throat
    pan: float = 0.0
    far: float = 0.0  # 0 is an arm's length away, 1 across the room
    late: float = 0.0  # seconds after everybody else, or before
    off: float = 0.0  # cents he sits from the note
    loose: float = 1.0  # how much he wanders
    loud: float = 0.0  # dB
    part: str = ""  # whose notes he sings


def crew(rows):
    """((part, bank, size, pan, far, loud), ..) to people: how late and how far off each one is comes from who he is, and stays so all song."""
    out = []
    for i, (part, bank, size, pan, far, loud) in enumerate(rows):
        rng = np.random.default_rng([71, i])
        out.append(Who(bank, size, pan, far, float(np.clip(rng.normal(.004, .013), -.022, .034)), float(np.clip(rng.normal(-2, 8), -17, 13)), float(rng.uniform(.8, 1.4)), loud, part))
    return tuple(out)


# the bank
@lru_cache(None)
def index():
    path = HOME / "index.json"
    if not path.is_file():
        raise FileNotFoundError(f"{path} is missing; run: soundings banks get people")
    return json.loads(path.read_text())


def nearest(p, note):
    """A high, clean voice is sometimes read as half or a third of itself. He was asked for this note, so it is whichever comes nearest to it."""
    could = p[:, None] + 12 * np.log2([.5, 1, 2, 3, 4])
    return np.where(np.isfinite(p), np.take_along_axis(could, np.abs(np.nan_to_num(could) - note).argmin(1)[:, None], 1)[:, 0], np.nan)


@lru_cache(512)
def _unit(bank, file, note):
    y = sf.read(HOME / bank / file, dtype="float32")[0]
    p = nearest(vocal.pitch(y), note)
    return y, p, vocal.marks(y, p)


def _pick(bank, note, ways, seconds, go):
    """The unit to sing it from: that syllable or the next best, near that note, long enough; go chooses between those that are as good, so that repeats differ."""
    rows = index()[bank]["units"]
    for w in (*ways, None):
        if some := [r for r in rows if w is None or r["says"] == w]:
            break
    if seconds < .5:  # a short note can come from any of them
        some = [r for r in rows if r["says"] in ways] or some
    cost = lambda r: abs(r["true"] - note) + 2 * max(0, .45 * seconds - (r["ends"] - r["vowel"]))
    some = sorted(some, key=cost)
    return (near := [r for r in some if cost(r) < cost(some[0]) + 2.6][:3])[go % len(near)]


# one syllable
def _slow(rng, n, wide):
    """A wander that never repeats: slow for a body, and a quicker little one for a throat. Cents."""
    x = gaussian_filter1d(rng.standard_normal(n + 400), 60)[200:-200] * 14.6 + gaussian_filter1d(rng.standard_normal(n + 400), 9)[200:-200] * 2.6
    return wide * x


def _shape(x, points):
    """x with its spectrum bent, and nothing moved in time, so that two shapes of the same voice can be faded into each other. points: (Hz, dB), .."""
    n = len(x) + 4096
    f = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(np.fft.rfft(x, n) * db(np.interp(np.log2(np.maximum(f, 20)), np.log2([p[0] for p in points]), [p[1] for p in points])), n)[:len(x)]


SHUT = ((60, 0), (180, 0), (320, -9), (600, -24), (1500, -40), (8000, -60))  # a voice behind closed lips or a tongue
HUM = ((60, 2), (260, 3), (420, -5), (800, -17), (1100, -15), (2300, -22), (3500, -32), (9000, -50))  # through the nose
ROUND = ((60, 0), (300, 2), (650, -4), (1000, -16), (2500, -28), (8000, -40))  # w


def _mouth(x, says, vowel, seconds, rng):
    """A long vowel made into dum, bom, doh, ba, wah, hm or sha. vowel: the second where the mouth opens; before it the voice is already going."""
    _, shut, hum = MADE[says]
    hum = float(np.clip(hum + rng.normal(0, .09), .2, .8)) if 0 < hum < 1 else hum  # no two of them open or close alike
    slow, bite = rng.uniform(.7, 1.7), rng.normal(0, 3)
    t = np.arange(len(x)) / SR - vowel
    if shut in "db":
        opens = np.clip((t + .004) / ((.034 if shut == "d" else .026) * slow), 0, 1) ** .8
        out = _shape(x, SHUT) * db(-7) * (1 - opens) + x * opens
        n = int(.022 * SR)
        k = int((vowel - .006) * SR)
        burst = vocal.band(np.stack([rng.standard_normal(n)] * 2, 1).astype("f"), *((2600, 6500) if shut == "d" else (350, 1500)))[:, 0]
        burst = burst / burst.std() * np.exp(-np.arange(n) / SR / (.0045 if shut == "d" else .006)) * db((-33 if shut == "d" else -31) + bite)
        k = max(0, k)
        out[k: k + n] += burst[: max(0, len(out) - k)]
    elif shut == "w":
        opens = np.clip((t + .05) / .13, 0, 1)
        opens = opens * opens * (3 - 2 * opens)
        out = _shape(x, ROUND) * (1 - opens) + x * opens
    elif shut == "sh":
        air = vocal.band(np.stack([rng.standard_normal(len(x))] * 2, 1).astype("f"), 2100, 7500)[:, 0]
        out = x * np.clip((t + .01) / .03, 0, 1) + air / air.std() * db(-39) * np.interp(t, [-.13, -.07, -.02, .015], [0, 1, 1, 0])
    else:
        out = x.copy()
    if hum:
        long = max(.08, seconds)
        closes = np.clip((t - long * (1 - hum)) / (.04 * slow + .01) + .5 if hum < 1 else np.ones(len(t)), 0, 1)
        closes = closes * closes * (3 - 2 * closes)
        out = out * (1 - closes) + _shape(x, HUM) * closes
    return out


def one(bank, note, says="ah", seconds=.8, hard=1.0, size=1.0, off=0.0, loose=1.0, go=0, seed=0, stop=False):
    """(sound at -20 dB while it is sung out, seconds from its start to its vowel). stop: the mouth shuts at the end instead of the breath letting go."""
    made = says in MADE and not (says == "sha" and any(r["says"] == "sha" for r in index()[bank]["units"]))
    r = _pick(bank, note, MADE[says][0] if made else (says, *ALSO.get(says, ())), seconds + .1 * made, go)
    y, p, m = _unit(bank, r["file"], r["note"])
    rng = np.random.default_rng([seed, go, int(note * 8)])
    vowel, ends = r["vowel"] + (.09 if made else 0), r["ends"]  # past the l
    if made:  # from somewhere else in what he held, and a throat a little more or less open than last time
        vowel += rng.uniform(0, .8) * max(0, min(ends - vowel - seconds - .12, .6))
        size = size * rng.uniform(.975, 1.03)
    shuts = says == "sol"  # what comes after the vowel is part of the word
    tail = .16 if shuts else .1
    a, z = vowel + .09, max(vowel + .16, ends - tail)  # the part that can be made longer
    want = max(.09, seconds - (tail if shuts else 0))
    n = int(want * GRID)
    t = np.arange(n) / GRID
    if vowel + want <= z:
        middle = vowel + t
    else:  # on to the end of what he held, then back and forth in it, never turning twice at one place
        middle, at, way = np.empty(n), vowel, 1
        hi, lo = z, a + .3 * (z - a)
        for i in range(n):
            middle[i] = at
            at += way / GRID
            if way > 0 and at > hi or way < 0 and at < lo:
                way, hi, lo = -way, z - rng.uniform(0, .3) * (z - a), a + rng.uniform(.05, .5) * (z - a)
    before = np.arange(0, vowel, 1 / GRID) if not made else vowel + np.abs(np.arange(-(.13 if MADE[says][1] in ("w", "sh") else .055), 0, 1 / GRID))  # the voice starts before the mouth opens
    after = np.arange(z if shuts else middle[-1], ends + .02 if shuts else min(middle[-1] + .12, ends), 1 / GRID)
    when = np.concatenate([before, middle, after])
    there = np.interp(when * GRID, np.arange(len(p)), np.where(np.isfinite(p), p, r["true"]))
    own = np.clip(there - r["true"], -.6, .6)
    vowel = len(before) / GRID
    k = np.arange(len(when)) / GRID - vowel
    goal = note + (off + _slow(rng, len(when), 6 * loose)) / 100
    goal = goal - .45 * loose * rng.uniform(.3, 1) * np.exp(-np.maximum(k + .02, 0) / .045)  # nobody starts on the middle of a note
    goal = goal - .25 * rng.uniform(.2, 1) * np.clip((k - seconds + .06) / .12, 0, 1)
    x = vocal.move(y, p, goal + .5 * own - there, when, size, m)
    if made:
        x = _mouth(x, says, vowel, seconds, rng)
    # how hard: louder is brighter, and the consonants don't grow with it
    breath = np.interp(np.arange(len(x)) / SR - vowel, [-.05, 0, .05, .12, max(.2, seconds * .55), max(.25, seconds)], [0, 0, .6, 1.2, 0, -2.2])
    if seconds > .5:
        breath = breath + np.interp(np.arange(len(x)), np.arange(len(when)) * SR / GRID, _slow(rng, len(when), .08 * loose))
    x = x * db(breath)
    fade = int(SR * (.045 if stop or shuts or made and MADE[says][2] else .07 + .05 * rng.random()))
    end = min(len(x), int((vowel + seconds + (.03 if stop else .08)) * SR)) if not shuts else len(x)
    x = x[:end].copy()
    fade = min(fade, len(x) // 3)
    x[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade)) ** 2
    x[:96] *= np.linspace(0, 1, 96)
    full = np.clip(hard, .2, 1.4)
    x = fx(np.stack([x, x], 1).astype("f"), bell(700, 4 * (full - .8), .8), bell(1700, 9 * (full - .75), .7), shelf(4200, 8 * (full - .85)))[:, 0]
    return (x * db(18 * np.log2(full) * .9)).astype("f"), vowel


# a room of them
def _room(kind, seed=5):
    """The first walls, for each ear. square: a wooden church with its windows shut, short and warm. corner: brick on two sides and the sky."""
    long, first, dark = dict(square=(1.0, .011, 5200), corner=(.45, .007, 4200), crowd=(.7, .015, 5600)).get(kind, (1.0, .011, 5200))
    return vocal.plate(long, seed, dark, first)


def reach(who, note):
    """The octave of this note that he can sing."""
    have = [r["true"] for r in index()[who.bank]["units"]]
    lo, hi = min(have) - 5, max(have) + 3
    while note < lo:
        note += 12
    while note > hi:
        note -= 12
    return note


def sing(N, parts, who, room="square", wet=-13., seed=1, dry=False):
    """parts: {part: [(second, note, seconds, syllable, how hard), ..]}. Everybody sings the notes of his own part, or all of them take turns on the notes of "all" that are struck together. Stereo, N samples, about -20 dB."""
    near, sent = np.zeros((N, 2), "f"), np.zeros(N, "f")
    for i, w in enumerate(who):
        rows = [(*r, 1.)[:5] for r in sorted(parts.get(w.part, ()))]
        if chord := parts.get("all"):
            at = {}
            for r in sorted(chord):
                at.setdefault(round(r[0], 3), []).append((*r, 1.)[:5])
            rows += [v[(i + i // len(v)) % len(v)] for v in at.values()]
        rng = np.random.default_rng([seed, i])
        for j, (t, note, long, says, hard) in enumerate(rows):
            note = reach(w, note)
            nxt = rows[j + 1][0] - LEAD.get(rows[j + 1][3], 0) if j + 1 < len(rows) else 1e9
            here = t + w.late * (1 if says not in ("dum", "bom", "doh") else .6) + w.loose * .009 * rng.normal()
            long = min(max(.1, long * (1 + .05 * w.loose * rng.normal())), max(.1, nxt - here - .02))
            x, vowel = one(w.bank, note, says, long, hard * (1 + .06 * rng.normal()), w.size, w.off, w.loose, j + i, seed * 100 + i, stop=nxt - t - long < .06)
            k = int((here - vowel) * SR)
            x = x[max(0, -k):]
            k = max(0, k)
            x = x[: max(0, N - k)] * db(w.loud)
            if w.far:  # further away: the top goes, and the room is as loud as he is
                x = fx(np.stack([x, x], 1), shelf(5000, -7 * w.far))[:, 0]
            g = db(-7 * w.far)
            ear = int(.0005 * SR * abs(w.pan))
            left, right = np.sqrt((1 - .8 * w.pan) / 2), np.sqrt((1 + .8 * w.pan) / 2)
            for side, gain, wait in ((0, left, ear * (w.pan > 0)), (1, right, ear * (w.pan < 0))):
                q = k + wait
                v = x[: max(0, N - q)]
                near[q: q + len(v), side] += v * gain * g
            sent[k: k + len(x)] += x
    if dry:
        return near
    wall = vocal.through(sent, _room(room))[:N] * db(wet)
    return fx(near + wall, comp(-14, 1.5, 15, 160))


def breath(N, at, who, seconds=.55, hard=.5, seed=3):
    """Everybody taking air, done by each second in `at`. Made of moving air through each throat, and nobody at quite the same moment."""
    out = np.zeros((N, 2), "f")
    for i, w in enumerate(who):
        big = w.size * (1.08 if index()[w.bank]["about"].endswith("man") and "woman" not in index()[w.bank]["about"] else .93)
        for j, t in enumerate(at):
            rng = np.random.default_rng([seed, i, j])
            long = seconds * rng.uniform(.7, 1.15)
            n = int(long * SR)
            u = np.linspace(0, 1, n)
            x = np.zeros(n)
            for f, q, g in ((620, 2.5, .7), (1500, 3, 1.), (2700, 3.5, .8), (4300, 2, .5)):
                lo, hi = f / big * (1 - .5 / q), f / big * (1 + .5 / q)
                x += g * vocal.band(np.stack([rng.standard_normal(n)] * 2, 1).astype("f"), lo, hi)[:, 0]
            x *= (np.minimum(1, u / .55) ** 1.6) * np.minimum(1, (1 - u) / .12) ** 1.2
            k = int((t - long - .05 - .07 * rng.random()) * SR)
            if k < 0 or k + n > N:
                continue
            x = x / x.std() * db(-53 + 16 * hard - 7 * w.far + 2 * rng.normal())
            out[k: k + n] += (x[:, None] * np.sqrt(np.array([1 - .8 * w.pan, 1 + .8 * w.pan]) / 2)).astype("f")
    return out


# who there is
def crowd(n=12, seed=2, banks=None):
    """n people in no order, some near and some not."""
    rng, have = np.random.default_rng(seed), banks or [k for k, v in index().items() if len(v["units"]) > 12]
    pans = rng.permutation(np.linspace(-1, 1, n))
    return tuple(replace(w, part="all") for w in crew([("all", have[i % len(have)], float(rng.uniform(.92, 1.08)), float(pans[i]), float(rng.uniform(.05, .8)), float(rng.normal(0, 1.5))) for i in range(n)]))


SQUARE = crew((  # tenors in front of you, trebles to the left, altos across, basses to the right, as if you stood in the middle
    ("tenor", "tenor", 1.0, -.1, .1, 1), ("tenor", "tenor", 1.07, .15, .35, 0), ("tenor", "treble", 1.06, .02, .3, -1), ("tenor", "uncle", .93, -.3, .55, -1),
    ("bass", "deep", .97, .75, .25, 1), ("bass", "uncle", 1.04, .95, .4, 1), ("bass", "deep", 1.06, .6, .5, 0),
    ("treble", "treble", 1.0, -.75, .25, 0), ("treble", "treble", .94, -.95, .5, -1), ("treble", "tenor", .97, -.6, .4, -1),
    ("alto", "treble", 1.09, .35, .6, 0), ("alto", "treble", 1.03, -.35, .7, -1)))
CORNER = crew((("bass", "deep", 1.0, .35, 0, 1.5), ("baritone", "uncle", 1.0, .12, .05, -1.5), ("tenor", "tenor", 1.0, -.15, .05, -1), ("high", "tenor", .93, -.4, .05, 0)))
