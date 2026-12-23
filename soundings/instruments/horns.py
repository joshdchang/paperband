"""A trumpet, a horn and a trombone in one small room: instruments.play("horns", notes, seconds). A chord is shared out between them; a single line is played by two.

Joining one recording a note never sounded like breath, and a horn built from its overtones was as smooth as an organ (3 out of 10, both). So each player here takes one recording (VSCO 2 Community
Edition, CC0) for as long as the breath lasts, and the lips move it: the notes of a phrase are bends of one real held note, with its grain and its wobble going on underneath. What the lips, the tongue
and the slide do was measured on CC0 recordings of a trombonist: a note is entered from 25 to 110 cents under and is there in 50 ms; the top of the sound comes after the bottom; a fall holds for a quarter
of a second and then drops three semitones while it dies."""
import numpy as np

from .. import SR
from ..recordings import index
from ..sound import add, both, db, fade, highpass, hz, lowpass, room
from . import instrument
from .hold import colour, contour, life
from .playing import STEP, bent, chords, held, smooth, wander

SEATS = dict(trombone=(34, 65, -.3), horn=(39, 74, .02), trumpet=(54, 86, .32))
SLIDE = dict(trombone=.055, horn=.03, trumpet=.018)  # seconds from one note to the next without a tongue


def tongued(u, midi, v, rng):
    """(pitch, level, noise) of a note begun with the tongue: the air is behind it and comes all at once. u: seconds since it began."""
    rise = rng.uniform(.018, .034) * (1.5 - .6 * v)
    pitch = midi - rng.uniform(.2, .9) * (1.1 - .4 * v) * np.exp(-u / rng.uniform(.012, .022)) + .03 * np.exp(-((u - .06) / .02) ** 2)
    level = (1 - np.exp(-(u / rise) ** 1.4)) * (1 + .1 * v * np.exp(-((u - .08) / .06) ** 2)) * (.88 + .12 * np.exp(-u / .15))
    return pitch, level, 1.6 * np.exp(-u / .012)


def slurred(u, midi, before, part, rng):
    """The same for a note the lips go to without stopping the air. before: the note they come from."""
    w = SLIDE[part] * rng.uniform(.8, 1.4) * (1 + .06 * abs(before - midi))
    pitch = midi + (before - midi) * (1 - np.clip(u / w, 0, 1)) ** 2 - .12 * np.exp(-((u - w) / .02) ** 2)
    return pitch, 1 - .3 * np.exp(-((u - .5 * w) / (.5 * w)) ** 2), .5 * np.exp(-((u - .5 * w) / .02) ** 2)


def blown(part, line, m, rng, fall):
    """What the lips, the tongue and the slide do: (pitch, air, noise) every STEP samples, m of them, and the breaths, [(from, to, the note in the middle of it, its hardest)]."""
    t, spans = np.arange(m) * STEP / SR, []
    pitch, air, noise = np.full(m, np.nan), np.zeros(m), np.zeros(m)
    late, sharp = rng.normal(.004, .015), rng.normal(0, 5)
    begins = [i for i in range(len(line)) if not i or line[i][0] - line[i - 1][0] - line[i - 1][2] >= .09] + [len(line)]
    for a, z in zip(begins, begins[1:]):
        start, end = line[a][0], line[z - 1][0] + line[z - 1][2]
        course = contour("blown", end - start, rng)  # what somebody did with a breath that long; nobody does the same as anybody else
        top, low, eased = start + (end - start) * rng.uniform(.3, .75), rng.uniform(.58, .92), rng.uniform(.45, .8)
        arc = lambda u: np.interp(u, [start, top, end], [low, 1.08, eased]) * 10 ** (.5 * course(.06 + .88 * (u - start) / (end - start)) / 30) if end - start > .6 else np.interp(u, [start, end], [1, .85])
        for i in range(a, z):
            when, midi, long, v = line[i]
            when += late + rng.normal(0, .013)
            last = i + 1 == z
            stop = (line[i + 1][0] + late if not last else when + long * (rng.uniform(.84, 1.05) if long > .5 else rng.uniform(.7, 1)))
            on = (t >= when) & (t < stop)
            u = t[on] - when
            slur = i > a and abs(line[i - 1][1] - midi) in range(1, 8) and rng.uniform() < .72
            p, level, puff = slurred(u, midi, line[i - 1][1], part, rng) if slur else tongued(u, midi, v, rng)
            noise[on] += puff
            if last or long > .9:
                hold = np.clip((u - .35) / .6, 0, 1)
                rate = rng.uniform(4.6, 5.5)
                shake = np.sin(2 * np.pi * np.cumsum(rate * (1 + .07 * wander(rng, len(u), .5))) * STEP / SR) * hold * rng.uniform(.4, 1)
                p, level = p + (.12 if part == "trumpet" else .06) * shake, level * (1 + .05 * shake)
            here = v * level * arc(t[on]) * (1 - .16 * np.clip(u / max(.3, stop - when), 0, 1))
            pitch[on], air[on] = p, here
            if not last:  # the tongue closing before the next one
                if abs(line[i + 1][1] - midi) not in range(1, 8):
                    b = (t >= stop - .022) & on
                    air[b] *= np.clip((stop - t[b]) / .022, .15, 1)
                continue
            drop = long < .7 and v > .7 and rng.uniform() < fall
            off = (t >= stop) & (t < stop + .5)
            q = t[off] - stop
            if len(q) and on.any():
                pitch[off] = p[-1] - (3.2 * np.clip(q / .32, 0, 1) ** 1.6 if drop else .25 * np.clip(q / .08, 0, 1))
                air[off] = here[-1] * (np.exp(-(q / .19) ** 2) if drop else np.exp(-q / rng.uniform(.018, .035)))
        spans.append((start + late - .03, end + .5, np.average([r[1] for r in line[a:z]], weights=[r[2] for r in line[a:z]]), max(r[3] for r in line[a:z])))
    good = np.flatnonzero(~np.isnan(pitch))
    pitch = np.interp(np.arange(m), good, pitch[good])
    pitch = pitch + (sharp + 4 * wander(rng, m, .9) + 2.5 * wander(rng, m, .05)) / 100
    air = np.maximum(0, air * (1 + .05 * wander(rng, m, .3) + .025 * wander(rng, m, .03)))
    return pitch, air, noise, spans


def behind(air):
    """The top of the sound comes after the bottom, and goes before it."""
    out, k = np.empty(len(air)), 0.
    for i, x in enumerate(air):
        k += (x - k) * (1 - np.exp(-STEP / SR / (.022 if x > k else .008)))
        out[i] = k
    return out


def player(part, line, seconds, rng, fall=.3):
    """One person's line, [(start, midi, long, 0-1)], as (n,)."""
    m = int(seconds * SR / STEP) + 2
    out = np.zeros(int(seconds * SR) + SR, "f")
    pitch, air, noise, spans = blown(part, line, m, rng, fall)
    slow = behind(air)
    rough = 1 + .1 * wander(rng, m, .012) * np.clip(1.6 * slow - .4, 0, 1)  # lips under pressure
    level = np.maximum(air, 1e-4) ** 1.5 * rough
    for start, end, middle, top in spans:  # one recording a breath
        rows = [r for r in index("horns") if r["part"] == part]
        want = np.clip(2.4 * top - .3, 0, 2)
        row = min(rows, key=lambda r: abs(r["midi"] - middle) / 3 + abs(r["layer"] - want) + rng.uniform(0, .5))
        long = min(end, seconds) - start
        if long < .05:
            continue
        y, lead = held("horns", row, middle, long)
        y = both(y.mean(1))
        k = len(y) // STEP + 3
        at = np.clip(np.round((np.arange(k) * STEP / SR - lead + start) * SR / STEP).astype(int), 0, m - 1)
        bright = smooth(np.clip(.12 + 1.05 * slow[at], 0, 1.25), len(y))[:, 0]
        loud, sway, parts = life(part, middle, k, rng, 1.5)
        y = colour(y, hz(middle), parts, lead=lead)[:, 0]
        dark = lowpass(y, 1000, 1)
        y = both(dark + (y - dark) * bright)
        add(out, fade(bent(y, 100 * (pitch[at] - middle) + sway, level[at] * db(loud)), 0, .01)[:, 0], start - lead)
    n = int(seconds * SR)
    puff = lowpass(highpass(rng.normal(0, 1, n).astype("f"), 700), 5200, 1)
    return out[:n] + (puff * np.interp(np.arange(n) / STEP, np.arange(m), (noise * .7 + air) * air * db(-45))).astype("f")


def three(lines, apart, rng):
    """Three people and not one: somebody always leads and it isn't always the trumpet, somebody runs out of air first, and they don't lean on the same note. apart: 0 as written, 1.6 three people. Blind, on the same eight bars: 0 got 5 and 5, .8 got 7, 1.6 got 8, and nobody heard it as late."""
    starts = sorted({r[0] for line in lines.values() for r in line})
    phrase, k = {}, 0
    for a, b in zip([-9.] + starts, starts):
        k += b - a > 1.1
        phrase[b] = k
    who = list(lines)
    order = {k: rng.permutation(len(who)) for k in set(phrase.values())}
    short = {k: int(rng.integers(len(who))) for k in order}
    out = {}
    for j, part in enumerate(who):
        line, lean, got = lines[part], 0., []
        for i, (t, m, d, v) in enumerate(line):
            k, lean = phrase[t], .6 * lean + rng.normal(0, .08)
            last = i + 1 == len(line) or phrase[line[i + 1][0]] != k
            late = (-.022, .006, .034)[min(2, order[k][j])] * apart * (1 if d > .3 else .5) + rng.normal(0, .007) * apart
            end = d * (1 - apart * (rng.uniform(.1, .28) if last and short[k] == j else rng.uniform(-.03, .1)) * (last or rng.uniform() < .3))
            got.append((max(0., t + late), m, max(.09, end), float(np.clip(v * np.exp(lean * apart), .05, 1))))
        for i, (t, m, d, _) in enumerate(line[:-1]):  # notes that touched still touch: the slide from one to the next is the best thing a horn does
            if line[i + 1][0] - (t + d) < .09:
                got[i] = (got[i][0], m, got[i + 1][0] - got[i][0] + min(.02, t + d - line[i + 1][0]), got[i][3])
        out[part] = got
    return out


@instrument("horns", 34, 86)
def play(notes, seconds, seed=0, fall=.3, apart=0.):
    rng, out = np.random.default_rng(seed), np.zeros((int(seconds * SR), 2), "f")
    lines = {k: [] for k in SEATS}
    for _, _, _, chord in chords(notes):
        chord = sorted(chord, key=lambda r: r[1])
        free = list(SEATS)
        for j, one in enumerate(chord):
            able = [k for k in free if SEATS[k][0] <= one[1] <= SEATS[k][1]]
            if not able:
                able = [k for k in SEATS if SEATS[k][0] <= one[1] <= SEATS[k][1]]
                if not able:
                    raise ValueError(f"horns cover midi 34-86, not {one[1]}")
            who = able[:1] if j + 1 < len(chord) else able[-1:]
            if len(chord) == 1:
                who = able[-2:]
            for k in who:
                lines[k].append(one)
                free = [f for f in free if f != k]
    if apart:
        lines = three({k: v for k, v in lines.items() if v}, apart, np.random.default_rng([seed, 77]))
    for part, line in lines.items():
        if line:
            line = [(a[0], a[1], min(a[2], b[0] - a[0]), a[3]) for a, b in zip(line, line[1:] + [(1e9,)])]
            y, pan = player(part, line, seconds, rng, fall), SEATS[part][2]
            out += y[:, None] * np.sqrt([1 - pan, 1 + pan]).astype("f") * np.float32(dict(trombone=.9, horn=.8, trumpet=.8)[part])
    return fade(out + .3 * room(out, .8, .6, 4200), 0, .02)
