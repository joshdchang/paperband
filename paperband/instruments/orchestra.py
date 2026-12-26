"""An orchestra made of single recorded notes: violins, violas, cellos, basses, a flute, a clarinet, a bassoon, horns, a harp, timpani, a big drum and a cymbal (VSCO 2 Community Edition and VCSL, CC0). The grand piano is here too.

They sound clean because of four things. Bow noise and breath between the overtones was turned down when the bank was cut (banks/tools/orchestra.py). A section is several different recordings of the same chord of people at
once, never one, so that no single bow is heard. Soft recordings are used for soft notes and loud ones for loud, and a note that grows goes from one to the other. And a note that follows another without a gap does not begin again:
it is entered after its own beginning, laid over the end of the one before, the way a bow or a breath goes on.

breath: [(seconds, factor)], how hard everybody plays, drawn by hand over every note. mixer/stage.py puts them in one hall.

How a note is played goes in its fifth place: "short" (a bow bounced off the string, a tongued note), "brush" (a small stroke that stays on the string: the inside of a held note, with none of the scrape a bounced bow begins with),
"pluck", "tremble" (violins only), and "new" for a note that starts again though it touches the last."""
from functools import lru_cache, partial

import numpy as np

from .. import SR
from ..recordings import index, read
from ..sound import add, db, fade, silence
from . import instrument, piano
from .playing import FULL, RANGE, STEP, held, wander

HOME, GRAND = "../orchestra", "../orchestra/grand"  # beside band and guests: paperband banks get orchestra


@lru_cache(None)
def takes(what):
    out = [r for r in index(HOME) if r["what"] == what]
    assert out, f"the orchestra has no {what}"
    return out


def recorded(what, key, far):
    """The notes somebody really played, nearest first, not further off than `far` past the nearest."""
    keys = sorted({r["midi"] for r in takes(what)}, key=lambda m: abs(m - key))
    return [m for m in keys if abs(m - key) <= abs(keys[0] - key) + far]


def loud(hard):
    return FULL + RANGE * np.log10(np.maximum(.02, hard))


@lru_cache(None)
def rise(file, onset):
    """Seconds a held note takes to be half there."""
    row = next(r for r in index(HOME) if r["file"] == file)
    y, lead = read(HOME, row, 1.0, 2.0, .01)
    e = np.sqrt(np.convolve((y.mean(1) ** 2), np.ones(960) / 960, "same")[::240])
    body = np.median(e[len(e) // 2:])
    return float(max(0., np.argmax(e > .5 * body) * 240 / SR - lead))


@lru_cache(None)
def struck(file, onset):
    """Seconds a short note takes from its first sound to where it is heard to begin. A plucked low string beats, and is often loudest a tenth of a second after the finger has left it: only its first blow counts."""
    row = next(r for r in index(HOME) if r["file"] == file)
    y, lead = read(HOME, row, 1.0, .5, .004)
    e = np.convolve(np.abs(y.mean(1)), np.ones(96) / 96, "same")
    if row["what"].endswith("_pluck"):
        e = e[: round((lead + .03) * SR)]
    return float(np.argmax(e > .5 * e.max()) / SR - lead)


def later(row, seconds):
    return row | dict(onset=row["onset"] + int(seconds * row["sr"]))


def width(y, much):
    m = y.mean(1, keepdims=True)
    return m + np.float32(much) * (y - m)


def curve(breath, seconds):
    """breath as a function of seconds."""
    if not breath:
        return lambda t: np.ones(np.shape(t))
    a = np.array(sorted(breath), float)
    return lambda t: np.interp(t, a[:, 0], a[:, 1])


def joined(notes):
    """For each held note, whether it goes on from another, and whether another goes on from it."""
    before, after = [False] * len(notes), [False] * len(notes)
    for i, a in enumerate(notes):
        if a.how and set(a.how.split()) & {"short", "pluck", "brush", "new"}:
            continue
        ends = [j for j, b in enumerate(notes) if j != i and b.at < a.at - .03 and abs(b.at + b.long - a.at) < .07 and not set(b.how.split()) & {"short", "pluck", "brush"} and abs(b.key - a.key) <= 14 and not after[j]]
        if ends:
            j = min(ends, key=lambda j: abs(notes[j].key - a.key))
            before[i] = after[j] = True
    return before, after


def bowed(what, notes, seconds, seed=0, breath=None, people=3, lap=.09, wide=.7, grow=.05, apart=.009, edge=1.0):
    """A section. people: how many different recordings are laid over each other for one note. lap: seconds one note takes to become the next. grow: seconds a new note is faded in over.
    apart: seconds they differ by in when they change to it; with .009 they change as one, .03 is a section of people. edge: how long a "brush" takes to speak and to be let go; 2 is a bow that is already moving when it meets the string."""
    rng, out, much = np.random.default_rng(seed), silence(round(seconds * SR)), curve(breath, seconds)
    notes = sorted(notes)
    before, after = joined(notes)
    turn = 0
    for i, note in enumerate(notes):
        how = set(note.how.split())
        if how & {"short", "pluck"}:
            kind = what + ("_short" if "short" in how else "_pluck")
            keys, h = recorded(kind, note.key, 3), note.hard * float(much(note.at))
            for p in range(max(1, people - 1)):
                turn += 1
                same = [r for r in takes(kind) if r["midi"] == keys[(turn + p) % min(2, len(keys))]]
                layers = sorted({r["layer"] for r in same})
                pick = layers[min(len(layers) - 1, max(0, int(h * len(layers) + rng.uniform(-.12, .12))))]
                same = [r for r in same if r["layer"] == pick]
                row = same[turn // 2 % len(same)]
                y, lead = read(HOME, row, 2 ** ((note.key - row["midi"] - row["cents"] / 100 + rng.normal(0, .02)) / 12), min(2.2, row["long"] + .1), .004)
                stop = max(note.long, .16 if "short" in how else .5)
                n = round((lead + stop + .14) * SR)
                y = fade(width(y[:n].copy(), wide), 0, .13)
                add(out, y, note.at - lead - struck(row["file"], row["onset"]) + rng.normal(0, .004) + .003 * p, db(loud(h) - row["level"] - 10 * np.log10(max(1, people - 1)) + rng.normal(0, .8)))
            continue
        kind = what + "_tremble" if "tremble" in how else what
        keys = recorded(kind, note.key, 4)
        if "brush" in how:
            h = note.hard * float(much(note.at))
            for p in range(people):
                turn += 1
                here = [r for r in takes(kind) if r["midi"] == keys[turn % min(2, len(keys))]]
                row = (min if h < .75 else max)(here, key=lambda r: r["layer"])
                y, lead = read(HOME, later(row, rng.uniform(.4, max(.5, min(5, row["long"] - 1.5)))), 2 ** ((note.key - row["midi"] - row["cents"] / 100 + rng.normal(0, .03)) / 12), note.long + .3, .004)
                on, off = edge * rng.uniform(.014, .03), edge * rng.uniform(.06, .1)
                y = width(y[: round((lead + note.long + off) * SR)].copy(), wide)
                y *= np.exp(-np.maximum(0, np.arange(len(y)) / SR - lead - on) / max(.1, 1.3 * note.long)).astype("f")[:, None]  # the bow leaves some of its weight behind at once
                add(out, fade(y, on + lead, off), note.at - lead - on / 2 + rng.normal(0, .006), db(loud(h) - row["level"] - 10 * np.log10(people) + rng.normal(0, .9)))
            continue
        for p in range(people):
            here = [r for r in takes(kind) if r["midi"] == keys[p % len(keys)]]
            soft, hard = min(here, key=lambda r: r["layer"]), max(here, key=lambda r: r["layer"])
            skip = rng.uniform(.3, .55) + .35 * (p // len(keys)) if before[i] else .35 * (p // len(keys))
            early = lap / 2 if before[i] else min(.16, .75 * rise(soft["file"], soft["onset"]))
            start = note.at - early + rng.normal(0, apart)
            long = note.at + note.long - start + (lap / 2 if after[i] else .16)
            m = int(long * SR / STEP) + 3
            h = note.hard * much(start + np.arange(m) * STEP / SR)
            mix = np.clip((h - .42) / .5, 0, 1)  # the loud recording comes in under the soft one
            key = note.key + rng.normal(0, .025)
            if note.long > .8:  # nobody's bow is even, and no two of them are uneven together
                h = h * db(1.3 * wander(rng, m, .5) + 1.2 * np.sin(np.pi * np.clip(np.arange(m) / m, 0, 1)) - .8)
            y = 0
            for row, share in ((soft, np.cos(mix * np.pi / 2)), (hard, np.sin(mix * np.pi / 2))):
                if share.max() > .02:
                    z, lead = held(HOME, later(row, skip) if skip else row, key, long, .012)
                    y = y + z * np.interp(np.arange(len(z)), np.arange(m) * STEP, share * db(loud(h) - FULL)).astype("f")[:, None]
            y = fade(width(y, wide), lap if before[i] else grow, lap if after[i] else min(.22, .5 * long))
            add(out, y, start - lead, db(-10 * np.log10(people) - 1.5 * (p > 0)))
    return out


def blown(what, notes, seconds, seed=0, breath=None, lap=.022, wide=.5, tongue=1.0):
    """One player. Quick notes under one breath are laid over each other within lap seconds; the plain recordings are used for them and the ones with a vibrato, if there are any, for what lasts."""
    rng, out, much = np.random.default_rng(seed), silence(round(seconds * SR)), curve(breath, seconds)
    notes = sorted(notes)
    before, after = joined(notes)
    have = {r["what"] for r in index(HOME)}
    for i, note in enumerate(notes):
        h0 = note.hard * float(much(note.at + .4 * note.long))
        if "short" in note.how.split():
            kind = what + "_short"
            key = recorded(kind, note.key, 0)[0]
            same = [r for r in takes(kind) if r["midi"] == key]
            layers = sorted({r["layer"] for r in same})
            same = [r for r in same if r["layer"] == layers[min(len(layers) - 1, int(h0 * len(layers)))]]
            row = same[i % len(same)]
            y, lead = read(HOME, row, 2 ** ((note.key - row["midi"] - row["cents"] / 100) / 12), 1.0, .004)
            add(out, fade(width(y.copy(), wide), 0, .05), note.at - lead - struck(row["file"], row["onset"]) + rng.normal(0, .004), db(loud(h0) - row["level"]))
            continue
        kind = what + "_plain" if what + "_plain" in have and note.long < .5 else what
        key = recorded(kind, note.key, 0)[0]
        same = sorted((r for r in takes(kind) if r["midi"] == key), key=lambda r: r["layer"])
        row = same[min(len(same) - 1, int(h0 * len(same)))]
        skip = (rng.uniform(.02, .05) if note.long < .3 else rng.uniform(.12, .3)) if before[i] else 0  # a quick note still opens a little, though the breath under it goes on
        gap = min(lap, .3 * note.long)
        early = gap / 2 if before[i] else min(.05, .6 * rise(row["file"], row["onset"]))
        start = note.at - early
        long = note.at + note.long - start + (gap / 2 if after[i] else .09)
        m = int(long * SR / STEP) + 3
        h = note.hard * much(start + np.arange(m) * STEP / SR)
        if note.long > .8:  # a long note is leaned into and let go
            h = h * np.interp(np.arange(m) / m, [0, rng.uniform(.4, .6), 1], [.72, 1.12, .8]) * db(.7 * wander(rng, m, .4))
        rungs, z = np.interp(np.clip(h, .1, .999) * len(same), np.arange(len(same)) + .5, np.arange(len(same))), 0
        if note.long < .8:
            rungs = np.full(m, float(same.index(row)))
        for j, r in enumerate(same):  # a louder note is another colour, not the same one turned up
            share = np.cos(np.clip(np.abs(rungs - j), 0, 1) * np.pi / 2)
            if share.max() > .02:
                y, lead = held(HOME, later(r, skip) if skip else r, note.key, long, .008)
                z = z + y * np.interp(np.arange(len(y)), np.arange(m) * STEP, share * db(loud(h) - FULL)).astype("f")[:, None]
        add(out, fade(width(z, wide), gap if before[i] else .012 * tongue, gap if after[i] else min(.12, .5 * long)), start - lead)
    return out


for _name, _low, _high in (("violins", 55, 96), ("violas", 48, 88), ("cellos", 36, 79), ("basses", 24, 60)):
    instrument(_name, _low, _high, ways=("short", "pluck", "brush", *(["tremble"] if _name == "violins" else []), "new"))(partial(bowed, _name))  # only the violins were recorded trembling
instrument("one_violin", 55, 98, ways=("new",))(partial(bowed, "violin", people=2, wide=.4))
for _name, _what, _low, _high in (("wood_flute", "flute", 60, 98), ("wood_clarinet", "clarinet", 50, 90), ("wood_bassoon", "bassoon", 34, 75)):
    instrument(_name, _low, _high, ways=("short", "new"))(partial(blown, _what))


@instrument("far_horns", 33, 79, ways=("short", "new"))
def horns(notes, seconds, seed=0, breath=None, lap=.05):
    """Horns, round and far away: two recordings a note, the soft ones as long as possible."""
    return .7 * (blown("horns", notes, seconds, seed, breath, lap) + blown("horns", [n._replace(at=n.at + .012, key=n.key + .06) for n in notes], seconds, seed + 1, breath, lap))


@instrument("concert_harp", 24, 103)
def harp(notes, seconds, seed=0, ring=2.5):
    """A concert harp. ring: seconds a string goes on for once its time is over."""
    rng, out = np.random.default_rng(seed), silence(round(seconds * SR))
    for at, key, long, hard in notes:
        near = recorded("harp", key, 0)[0]
        row = min((r for r in takes("harp") if r["midi"] == near), key=lambda r: abs(r["layer"] - (3 if hard > .62 else 2)))
        y, lead = read(HOME, row, 2 ** ((key - row["midi"] - row["cents"] / 100) / 12), min(8, long + ring), .004)
        add(out, fade(width(y.copy(), .7), 0, min(ring, 1.5)), at - lead + rng.normal(0, .003), db(loud(hard) - row["level"] - 2.5 * max(0, (key - 72) / 12)))
    return out


@instrument("timpani", 36, 62)
def timpani(notes, seconds, seed=0, ring=2.6):
    """Kettledrums with soft sticks."""
    rng, out = np.random.default_rng(seed), silence(round(seconds * SR))
    for i, (at, key, long, hard) in enumerate(notes):
        near = min(takes("timpani"), key=lambda r: abs(r["midi"] + r["cents"] / 100 - key))["midi"]
        same = [r for r in takes("timpani") if r["midi"] == near and r["layer"] == (3 if hard > .55 else 2)] or [r for r in takes("timpani") if r["midi"] == near]
        row = same[i % len(same)]
        y, lead = read(HOME, row, 2 ** ((key - row["midi"] - row["cents"] / 100) / 12), 5, .004)
        add(out, fade(y[: round((max(long, .3) + ring) * SR)].copy(), 0, min(ring, 1.8)), at - lead + rng.normal(0, .003), db(loud(hard) - row["level"]))
    return out


@instrument("big_drum", struck=("drum", "touch"))
def big_drum(notes, seconds, seed=0):
    """The orchestra's bass drum: a drum, or a touch of it."""
    out = silence(round(seconds * SR))
    for at, what, hard in notes:
        row = next(r for r in takes("bass_drum") if ("hit_pp1" if what == "touch" else "hit_mp1" if hard < .5 else "hit_mf1" if hard < .8 else "hit_f.") in r["source"])
        y, lead = read(HOME, row, 1, 5, .004)
        add(out, fade(y.copy(), 0, 1.2), at - lead, db(loud(hard) - row["level"]))
    return out


@instrument("cymbal", 0, 127)
def cymbal(notes, seconds, seed=0):
    """A suspended cymbal, rolled with soft sticks: a note is a swell that is at its height where the note ends. The key does nothing."""
    out = silence(round(seconds * SR))
    for at, _, long, hard in notes:
        row = min((r for r in takes("cymbal") if "cresc" in r["source"]), key=lambda r: abs(float(r["source"].split("_")[-1][:-5]) - long))
        y, lead = read(HOME, row, 1, 12, .01)
        top = int(np.argmax(np.convolve((y.mean(1) ** 2), np.ones(4800) / 4800, "same"))) / SR
        y = y.copy()
        start = at + long - top
        cut = max(0, round((at - start) * SR))
        y = fade(y[cut:], min(.6 * long, 1.5), 1.5)
        add(out, y, start + cut / SR, db(loud(hard) - 6) / (np.sqrt((y[: round(long * SR)][-9600:] ** 2).mean()) + 1e-9))
    return out


@instrument("grand", 22, 104)
def grand(notes, seconds, seed=0, pedal=None, bright=0.0, near=0.05):
    """A Steinway B, close, recorded string by string. pedal: [(down, up), ..] in seconds; without it the foot follows the left hand."""
    return piano.play(notes, seconds, seed, pedal, bright, near, GRAND)
