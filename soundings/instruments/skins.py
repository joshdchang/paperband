"""Hand drums that can carry a song where a kit would: a big frame drum (`drum="frame"`: a bodhrán, a tar) or a box somebody sits on (`"box"`: a cajón), and what the same person's foot does, a stomp and a tambourine.

    drums = skins.carry(s, page.drums(), drum="frame", tune=[(seconds, long), ..])     # any song's own drum page, by two hands instead of two sticks; stems with the kit's names
    instruments.play("hand_drum", [(0., "low", .9), (.29, "ghost", .2), (.58, "slap", .8)], 4, drum="box")

A stroke is two things. What the hand does to the skin is a recording of a hand (banks/skins, CC0), two of them laid on each other and never the same two. What the skin then does under about 150 Hz is worked out here,
because that is what a recording can't be asked for: it starts sharp when it is hit hard (a real one of ours fell from 98 to 83 Hz, and a soft one not at all), goes up when the other hand leans on it, and is as low as the song wants.

Measured on a solo by a bodhrán player (Hinnerk Rümenapf, Wikimedia Commons; never heard here) and on CC0 single strokes: the skin has notes at 1, 1.9 and 2.75 times its lowest, and which one speaks is where it was struck and how the
other hand holds it; the pulse hardly wavers, half the gaps within 20 ms of each other at 144; loudness does, 7 dB between the middle half of the strokes. A box has 80, 117 and 133 Hz, gone in a tenth of a second, whatever is done to it."""
from functools import lru_cache
import json

import numpy as np
import soundfile as sf

from .. import BANKS, SR
from ..sound import add, bell, comp, db, fx, highpass, lowpass
from . import instrument
from .drummer import tilt, tuned, walls

HOME = BANKS / "skins"
DRUMS = dict(  # the skin's notes: (times its lowest, how loud struck in the middle, struck at the edge, seconds to die to a third)
    frame=dict(note=64., bend=.2, parts=((1, 1., .3, .15), (1.9, .10, .42, .10), (2.75, .06, .34, .07), (3.6, .02, .16, .05))),
    box=dict(note=78., bend=.05, parts=((1, 1., .35, .085), (1.47, .30, .40, .06), (1.68, .22, .34, .055), (2.6, .04, .10, .04))),
)
HOW = dict(  # how it is struck: (which recordings, how much of them in dB, where on the skin 0-1, how much of the skin rings in dB, how much shorter, how much higher)
    low=("open", 0, .05, 0, 1., 1.), tone=("open", 4, .55, -3, .75, 1.), press=("press", 1.5, .4, -3, .45, 1.13), slap=("slap", 3, .7, -4, .5, 1.04), tap=("tap", 3, .9, -13, .5, 1.), ghost=("tap", 0, .7, -11, .5, 1.),
)
STEM = dict(low="kick", tone="toms", press="toms", slap="snare", tap="toms", ghost="toms", stomp="foot", tamb="shakes")
STEMS = ("kick", "snare", "toms", "foot", "shakes")


@lru_cache(1)
def takes():
    return json.loads((HOME / "index.json").read_text())


@lru_cache(None)
def wave(file):
    y = sf.read(HOME / file, dtype="float32")[0]
    a = int(np.argmax(np.abs(y) > .1 * np.abs(y).max()))
    return y / np.sqrt((y[a: a + int(.06 * SR)] ** 2).mean() + 1e-12)


def head(drum, v, where, long, up, note, rng, lean=0.):
    """What the skin does by itself. lean: semitones the other hand presses it up while it still sounds."""
    t = np.arange(round(.9 * SR)) / SR
    f = note * up * 2 ** (rng.normal(0, 12) / 1200) * (1 + drum["bend"] * v ** 1.6 * np.exp(-t / .055)) * 2 ** (lean / 12 * np.clip((t - .03) / .16, 0, 1))
    y = np.zeros(len(t))
    for ratio, mid, edge, die in drum["parts"]:
        much = ((1 - where) * mid + where * edge) * 2 ** rng.normal(0, .3) / (1 + (ratio * note / (230 + 700 * v)) ** 2)
        y += much * np.sin(2 * np.pi * ratio * np.cumsum(f) / SR + rng.uniform(-.3, .3)) * np.exp(-t / (die * long * rng.uniform(.85, 1.15)))
    return (y * (1 - np.exp(-t / (.0035 - .002 * v)))).astype("f")


def hand(drum, kind, v, rng, last, note):
    """What the palm or the fingers do: two recordings of about that strength, one on the other."""
    kind = dict(slap="press").get(kind, kind) if drum == "frame" else dict(tap="slap", press="open").get(kind, kind)
    rows = [r for r in takes() if r["drum"] == drum and r["how"] == kind and not ("Darbuka" in r["source"] and r["hard"] > .6)]  # a small metal drum struck hard was "a metal kang"
    near = sorted(rows, key=lambda r: abs(r["hard"] - v) + .5 * (r["file"] in last) + rng.uniform(0, .35))[:2]
    last[:] = (last + [near[0]["file"]])[-3:]
    share, y = rng.uniform(.55, .9), 0
    for r, g in zip(near, (share, 1 - share)):
        x = tuned(wave(r["file"]), rng.normal(0, 40) - (330 if "Darbuka" in r["source"] else 0))[: SR]
        x = np.pad(x, (0, SR - len(x)))
        y = y + g * x
    y = tilt(y, rng.normal(0, 1.2) + 5 * (v - .7), 900)
    return lowpass(y, 4200 if drum == "frame" else 3200 + 4500 * v ** 2, 1)  # a palm on wood is bright only when it means it: always bright was "hard and papery"


@instrument("hand_drum", struck=(*HOW, "stomp", "tamb"))
def play(events, seconds, seed=0, drum="frame", note=None, room=.4, low=0., skin=0., ring=1.):
    """{kick, snare, toms, foot, shakes, air}, the names a kit's stems have. low: struck open in the middle; tone: nearer the edge; press: with the other hand leaning on it; slap; tap: fingers; ghost: fingers that hardly mean it; stomp and tamb: the foot.
    drum: "frame" or "box". note: its lowest, in Hz. low: dB more of what the skin does by itself. skin: dB more of the hand. room: how far away the listener stands, 0 to 1. ring: how long the skin goes on; a stroke may have its own, as a fifth thing after the semitones it is pressed up."""
    from . import small_kit
    rng, n, it = np.random.default_rng(seed), round(seconds * SR), DRUMS[drum]
    out, last, f0 = {k: np.zeros((n + SR, 2), "f") for k in STEMS}, {k: [] for k in HOW}, note or it["note"]
    side = 1
    for t, name, v, *lean in sorted(events):
        if name in ("stomp", "tamb"):
            continue
        side = -side  # the hands take turns, and they are two hands
        which, own, where, loud, long, up = HOW[name]
        long *= ring * (lean[1] if len(lean) > 1 else 1)
        x = hand(drum, which, v, rng, last[name], f0)
        x = highpass(x, 1.5 * f0 if name == "low" else 1.2 * f0, 2) * db(own + skin)
        x = x * np.exp(-np.maximum(0, np.arange(len(x)) / SR - .05) / (.16 * long)).astype("f")
        y = head(it, v, np.clip(where + rng.normal(0, .08), 0, 1), long, up * (1 + .012 * side), f0, rng, lean[0] if lean else 0.) * db(loud + 8 + low)
        y = np.pad(y, (0, max(0, len(x) - len(y))))
        y[: len(x)] += x * .5
        pan = .10 * side + rng.normal(0, .03) if name != "low" else 0
        add(out[STEM[name]], (y[:, None] * np.sqrt([1 - pan, 1 + pan])).astype("f"), t, .12 * db(20 * np.log10(max(.04, v)) + .7 * side * (name != "low")))
    foot = [(t, "stomp", v) for t, k, v, *_ in events if k == "stomp"]
    if foot:
        out["foot"][:n] += one_foot(foot, n, rng)
    if jingle := [(t, "tambourine", v) for t, k, v, *_ in events if k == "tamb"]:
        got = small_kit.play(jingle, seconds, seed)["tambourine"][:n]
        out["shakes"][: len(got)] += lowpass(got, 7500, 1) * db(-2)
    out = {k: y[:n] for k, y in out.items()}
    out["air"] = walls(.35 * out["kick"] + out["snare"] + out["toms"] + .5 * out["foot"] + .5 * out["shakes"], room, seed)
    return out


def one_foot(events, n, rng):
    """One boot on a board."""
    from .crowd import _one
    from ..recordings import index
    rows, out, last = [r for r in index("people") if r["who"] in ("heavyboots", "walkboots")], np.zeros((n, 2), "f"), None
    t = np.arange(round(.4 * SR)) / SR
    for when, _, v in events:
        row = rows[int(rng.integers(len(rows)))]
        row = rows[(rows.index(row) + 1) % len(rows)] if row is last else row
        last = row
        y, lead = _one(row["file"], 2 ** (rng.normal(-3, .6) / 12))
        board = np.sin(2 * np.pi * np.cumsum(58 * (1 + .5 * np.exp(-t / .012))) / SR) * np.exp(-t / .07) * (1 - np.exp(-t / .004))
        y = lowpass(y, 500 + 500 * v, 2) * np.exp(-np.maximum(0, np.arange(len(y)) / SR - lead - .06) / .05).astype("f")  # the sole's scrape afterwards was "somebody bumped something"
        add(out, np.repeat(y[:, None], 2, 1), when - lead, .035 * db(20 * np.log10(max(.05, v))))
        add(out, np.repeat(board.astype("f")[:, None], 2, 1), when, .10 * db(20 * np.log10(max(.05, v))))
    return out


# the player

PULSE = (0, .0, .52, .24, .3, .0, .58, .30, .42, .0, .50, .26, .3, .16, .60, .36)  # how hard the hands go by themselves on each sixteenth, where the page asks for nothing: the off-beat eighths lead


def carry(s, play_, seed=5, drum="frame", busy=.35, foot=.6, jingle=0., tune=None, loose=.6, answer=.7, **how):
    """A page's drums by somebody with two hands and a foot. Its kick is the open drum, its snare the slap, and between them the hands go on by themselves: how much is busy, 0 to 1. Every strophe has its own small figure, kept for eight bars, not a new one each bar.
    foot, jingle: a stomp with the beat, a tambourine on the backbeat, as loud as 0 to 1. tune: [(seconds, seconds long)] of whoever has the tune: where it stops to breathe the hands say something back, as often as answer. The rest goes to play()."""
    from ..ensemble import KIT, asked, sat, secs
    asks, small = asked(s, play_, seed)
    rng = np.random.default_rng([seed, 77])
    said, bars = sat(s, asks, seed, loose=loose, ghosts=0), {}
    for t, k, v in asks:
        b = max(i for i in range(s.total) if s.at(i) <= t + .06)
        bars.setdefault(b, []).append((round((t - s.at(b)) / (s.at(b, 1) - s.at(b)) * 4), k, v))
    firsts = [s.at(b) for b in range(s.total)]
    waver = rng.lognormal(0, .13, s.total + 1)

    def leans(t):  # the weaker hand has the first of a bar's two slaps, and every fourth bar holds back
        b = max(i for i in range(s.total) if s.at(i) <= t + .06)
        return waver[b] * (.66 if t < s.at(b, s.meter(b) / 2) else .95) * (.8 if b % 4 == 2 else 1)

    ev = [(t, "low", v, 0., 1.5 if min(abs(t - a) for a in firsts) < .05 else 1.) if k == "kick" else (t, "slap", v * leans(t)) for t, k, v in said if k in ("kick", "snare", "crack")]
    figure, drift, hards = {}, 0., {b: max(v for *_, v in has) for b, has in bars.items()}
    for b in bars:  # into something bigger: two fingers, the second firmer, and then a first beat with everything in it
        if b and hards[b] > 1.15 * hards.get(b - 1, 0):
            e = (s.at(b) - s.at(b - 1, s.meter(b - 1) - 1)) / 4
            ev = [x if abs(x[0] - s.at(b)) > .05 or x[1] != "low" else (x[0], "low", 1., 0., 1.9) for x in ev if not s.at(b) - 2.4 * e < x[0] < s.at(b) - .5 * e]
            ev += [(s.at(b) - 2 * e, "tone", .4 * hards[b]), (s.at(b) - e + .008, "tone", .62 * hards[b])]
    top = max(hards.values(), default=1)
    for b, has in sorted(bars.items()):
        hard = max(v for *_, v in has)
        if len(has) < 2:
            continue
        taken, step = {q for q, *_ in has}, (s.at(b, 1) - s.at(b)) / 4
        eight = figure.setdefault(b // 8, rng.uniform(size=16))
        for q in range(round(4 * s.meter(b))):
            v = PULSE[q % 16]
            if q in taken or not v or (q % 2 and (eight[q % 16] > busy or q + 1 in taken and eight[q % 16] > .5 * busy)):
                continue
            drift = .8 * drift + rng.normal(0, .0025)
            late = (.006 + .012 * loose) * (q % 2) + drift + rng.normal(0, .003)
            kind = "ghost" if q % 2 else "low" if q == 10 and hard > .75 * top and b % 2 else "tone" if q in (2, 6, 10, 14) and hard > .6 else "tap"
            ev.append((s.at(b, q / 4) + late, kind, float(np.clip(v * hard * rng.lognormal(0, .16), .05, .8))))
        if foot:
            ev += [(s.at(b, q) + rng.normal(0, .004), "stomp", foot * hard * (1 if q == 0 else .8)) for q in (0, 2)]
        if jingle and any(k in ("snare", "crack") for _, k, _ in has):
            ev += [(s.at(b, q) + rng.normal(.004, .004), "tamb", jingle * hard * (.9 if q == 1 else 1)) for q in (1, 3)]
    ev += answers(ev, tune or [], step_of(s), rng, answer)
    got = play(sorted(ev), secs(s), seed, drum, **how)
    got = {k: y[: s.N] for k, y in got.items()}
    got["kick"] = fx(got["kick"], comp(-16, 2.5, 12, 90))
    got["snare"] = fx(got["snare"], bell(210, 2.5, .9))
    quiet = np.zeros((s.N, 2), "f")
    return {k: (got[k] * db(-KIT[k])).astype("f") if k in got else quiet for k in KIT}


def step_of(s):
    return lambda t: (lambda b: (s.at(b, 1) - s.at(b)) / 4)(max(i for i in range(s.total) if s.at(i) <= t + .01))


def answers(ev, tune, step, rng, much):
    """Where the tune breathes for more than a beat, three or four strokes that climb as the other hand leans on the skin, and land on whatever comes next."""
    out, playing = [], sorted(tune)
    if not ev:
        return out
    for (a, long), (b, _) in zip(playing, playing[1:]):
        e, gap = step(a), b - a - long
        busy = [t for t, k, *_ in ev if a + long < t < b and k in ("low", "slap", "tone", "tap")]
        if gap < 3.5 * e or len(busy) < 2 or rng.uniform() > much:
            continue
        for i in range(k := int(rng.integers(3, 5))):
            at = b - (k - i) * e
            if min(abs(at - t) for t, *_ in ev) > .4 * e:
                out.append((at + rng.normal(0, .004), "press" if i else "tone", float(.34 + .09 * i), 1.2 * i))
    return out
