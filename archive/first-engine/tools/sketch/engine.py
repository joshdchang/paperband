"""Half-minute song sketches: one guitar, one melody guide, a little room.

A sketch is data. Nothing here knows a particular song, so a new hook costs
a chart and a tune, and renders in a few seconds.
"""

from dataclasses import dataclass, field
import json
import re
import subprocess
import numpy as np
import soundfile as sf
import pyloudnorm
from soundings.dsp import db, trim, limit, band, put, room
from scipy.signal import oaconvolve
from tools.tide.model import fx, bell, shelf, comp, level, filtered_noise, add1
from tools.ice import maple_voice
from tools.ice.maple import Pluck
from tools.ice.felt import hammer
from tools.players.hand import Hand, Planned, force

SR = 48000
STANDARD = (40, 45, 50, 55, 59, 64)
NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

PATTERNS = {
    # b is the lowest fretted string. Digits count strings from the top.
    "pick": "b 3 2 3 1 3 2 3",
    "pick2": "b2 . 3 1 b 3 2 .",
    "sparse": "b . . 3 2 . 1 .",
    "open": "b . 3 . 21 . . .",
    "hold": "S . . . . . . .",
    "rest": ". . . . . . . .",
    "soft": "d . . u . u d .",
    "strum": "D . d u . u d u",
    "drive": "D d d u d u d u",
    "chug": "m m m m m m m m",
    "chug2": "m m m m m m d u",
    "pick6": "b 3 2 1 2 3",
    "sway6": "b . 2 31 . 2",
    "strum6": "D . u d . u",
    "hold6": "S . . . . .",
}


def midi(name):
    m = re.fullmatch(r"([A-G])([#b]?)(\d)", name)
    return 12 * (int(m[3]) + 1) + NAMES[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]]


@dataclass
class Sketch:
    slug: str
    title: str
    bpm: float
    units: int
    capo: int
    shapes: dict
    bars: list
    tune: list
    idea: str
    lead: int = 2
    guide: float = 0.0
    seed: int = 7
    words: list = field(default_factory=list)
    key: str = ""  # the major key the shapes are in, before the capo; set it and the voice sings the tune

    @property
    def bar(self):
        return self.units * 60 / self.bpm

    def at(self, bar, unit=0.0):
        return 0.35 + (self.lead + bar) * self.bar + unit * 60 / self.bpm


def fretted(sk, chord):
    open_ = [p + sk.capo for p in STANDARD]
    return tuple(None if f == "x" else p + int(f, 16) for p, f in zip(open_, sk.shapes[chord]))


def guitar(sk, n, *, coupled=False, round_pick=False):
    rng = np.random.default_rng(sk.seed)
    tuning = tuple(p + sk.capo for p in STANDARD)
    plan = [(-sk.lead + i, *b) for i, b in enumerate(sk.bars)]
    per = [[] for _ in range(6)]
    lifts = []
    previous = None
    # In six the hand counts dotted beats of three units.
    beat = 3 if sk.units % 6 == 0 else 1
    strokes, held = [], []
    for index, chord, pattern, press in plan:
        notes = fretted(sk, chord)
        offered = tuple(k for k, p in enumerate(notes) if p is not None)
        low = offered[0]
        start = sk.at(index)
        if previous is not None and previous != notes:
            lifts.append((start - 0.08, press, previous, notes))
        previous = notes
        tokens = PATTERNS.get(pattern, pattern).split()
        for i, tok in enumerate(tokens):
            if tok == ".":
                continue
            unit = i * sk.units / len(tokens)
            kind, use = "down", offered
            if tok in "uU":
                kind = "up"
            elif tok == "m":
                use = tuple(k for k in offered if k <= low + 1)
            elif tok not in "SDd":
                kind = "pluck"
                use = tuple(sorted({low if c == "b" else 6 - int(c) for c in tok} & set(offered)))
            if not use:
                continue
            strokes.append(Planned(start + unit * 60 / sk.bpm, unit / beat, index, kind, use, pattern, tok == "S"))
            held.append((notes, press, 0.34 if tok == "m" else 0.0))
    # Timing, force and missed strings come from real players: tools/players.
    for stroke, (notes, press, mute), struck in zip(strokes, held, Hand.load().perform(strokes, rng)):
        for s in struck:
            per[s.string].append((s.time, notes[s.string], stroke.kind != "up", force(s.level, press), mute, stroke.bar))
    # A string rings until the hand needs it again or the chord takes it away.
    change = {}
    for j, (index, chord, _, _) in enumerate(plan):
        notes = fretted(sk, chord)
        for k in range(6):
            end = j + 1
            while end < len(plan) and fretted(sk, plan[end][1])[k] == notes[k]:
                end += 1
            limit_ = sk.at(plan[end][0]) - 0.03 if end < len(plan) else sk.at(plan[-1][0] + 1) + 2.6
            change[index, k] = min(limit_, sk.at(index) + 6.5)
    score = []
    for k, line in enumerate(per):
        line.sort()
        for j, (onset, note, down, hit, mute, index) in enumerate(line):
            stop = change[index, k] - rng.uniform(0.0, 0.03)
            release = 0.07
            if mute:
                stop, release = min(stop, onset + 0.16), 0.03
            if j + 1 < len(line) and line[j + 1][0] < stop:
                stop, release = line[j + 1][0] + 0.009, 0.022
            if stop > onset + 0.03:
                score.append(Pluck(k, note, down, hit, onset, stop, release, mute))
    score.sort(key=lambda p: p.start)
    if coupled or round_pick:
        from .resonance import render

        grips = [(sk.at(i), fretted(sk, chord)) for i, chord, _, _ in plan]
        return render(score, grips, [] if round_pick else lifts, tuning, n, sk.seed, round_pick=round_pick)
    take = sound(score, lifts, n, tuning)
    y = np.zeros((n, 2), "f")
    put(y, take, 0, 0, -0.12)
    direct = fx(band(y, 67, 15800), bell(231, 0.14), bell(453, -1.39), bell(1764, -1.19), shelf(7610, -1.9))
    near = np.zeros_like(direct)
    for dt, lev, p in [(0.0067, -20.0, -0.68), (0.0131, -21.0, 0.7), (0.0215, -20.3, -0.44), (0.038, -23, 0.42)]:
        put(near, direct[:, ::-1], dt, lev, p)
    y = direct + band(near, 110, 9520) + 0.9 * room(direct, 1.3, 0.74, 6900)
    y *= db(-19.5 - level(y))
    return fx(y, comp(-18, 1.6, 25, 111))


def sound(score, lifts, n, tuning=None):
    """One hand on the strings. As maple_voice.render_hand, except that pick and
    finger noise fall away with a light touch as the string's own sound does."""
    rng, pick, motion = (np.random.default_rng(s) for s in (10963, 30429, 2900))
    top = np.zeros(n, "f")
    rub = np.zeros(n, "f")
    previous = -1
    for e in score:
        touch = min(1.0, e.force / 0.6)
        if not e.legato and e.start - previous > 0.1:
            hiss = maple_voice.brush(e, motion)
            add1(rub, e.start - len(hiss) / SR * 0.51, hiss, 0.0042 * touch**0.5)
        previous = e.start
        add1(top, e.start, maple_voice.voice(e, 0, rng, tuning))
        add1(rub, e.start - 0.007, maple_voice.contact(e, pick), (1.29 + 1.17 * min(1.0, e.force) ** 2) * touch**0.3)
    for change in lifts:
        maple_voice.shift(rub, change, pick)
    return oaconvolve(top + 0.41 * rub, maple_voice.plate(0))[:n] + 0.61 * rub


def notes(sk):
    """Each phrase is '@bar' then 'unit:NOTE:syllable' tokens. 'unit:-' ends a note."""
    out = []
    for phrase in sk.tune:
        bar = None
        line = []
        for tok in phrase.split():
            if tok.startswith("@"):
                bar = int(tok[1:])
                continue
            unit, pitch, *text = tok.split(":")
            line.append((sk.at(bar, float(unit)), pitch, text[0] if text else ""))
        for (t, pitch, text), following in zip(line, line[1:] + [None]):
            if pitch == "-":
                continue
            end = following[0] if following else t + 60 / sk.bpm * 2
            out.append((t, midi(pitch) + sk.capo, end - t, text, False))
        out.append(None)
    return out


def guide(sk, n):
    rng = np.random.default_rng(sk.seed + 50)
    y = np.zeros((n, 2), "f")
    seq = [e for e in notes(sk) if e]
    top = max(p for _, p, _, _, _ in seq)
    bottom = min(p for _, p, _, _, _ in seq)
    for t, p, d, _, _ in seq:
        height = (p - bottom) / max(1, top - bottom)
        v = min(0.97, 0.56 + 0.2 * height + 0.12 * min(1, d / 0.8) + rng.normal(0, 0.025))
        x = hammer(p, min(3.2, d * 0.98 + 0.25), v, rng)
        put(y, x, t + rng.normal(0.004, 0.005), 0, 0.1)
    y = fx(band(y, 90, 9500), bell(1375, -1.9), bell(490, -1.4), shelf(3660, -2.2), comp(-15, 1.9, 21, 163))
    dry = y / max(1e-6, np.std(y[abs(y).max(1) > 1e-4])) * db(-21.5)
    return dry + 0.8 * room(band(dry, 188, 5550), 2.4, 1.05, 4900)


def sing(sk, n):
    """The tune in the chosen sound: hums over the electric swell, phrased by the rules and the words.

    The song's own dynamics drive it: each phrase is pushed as hard as its bar is
    played, and the second hum and the harmony arrive as the guitar opens up.
    """
    from . import carry, phrase

    phrases, cur, push = [], [], []
    for e in notes(sk):
        if e is None:
            if cur:
                phrases.append(cur)
            cur = []
        else:
            cur.append((e[0], e[1], e[2], e[3]))
    levels = np.array([lv for _, _, lv in sk.bars])
    where = lambda t: levels[int(np.clip((t - 0.35) / sk.bar, 0, len(levels) - 1))]
    push = [0.62 + 0.5 * where(ph[0][0] + 0.3) for ph in phrases]
    line = phrase.written(phrases, n, sk.seed, push=push)
    per = np.repeat(levels, round(sk.bar * SR))
    per = np.concatenate([np.full(round(0.35 * SR), per[0]), per, np.full(n, per[-1])])[:n]
    lo, hi = np.quantile(levels[levels > 0.35], 0.35), levels.max()
    join = carry.smooth(np.clip((per - lo) / max(0.05, 0.75 * (hi - lo)), 0, 1), 0.9) ** 1.5
    tonic = 60 + NAMES[sk.key[0]] + {"#": 1, "b": -1}.get(sk.key[1:], 0) + sk.capo
    return carry.duet(line, tonic, join, colour=1.0)


def air(n, rng):
    """The room before anyone plays. Uneven, quiet, never silent."""
    t = np.arange(n) / SR
    x = np.column_stack([filtered_noise(rng, n, 70, 900) * 0.6 + filtered_noise(rng, n, 900, 7000) * 0.16 for _ in range(2)])
    sway = 1 + 0.25 * np.sin(t * 0.37 + 1) + 0.15 * np.sin(t * 1.3)
    return (x * sway[:, None] * db(-63)).astype("f")


def render(sk, out):
    seq = [e for e in notes(sk) if e]
    end = max(sk.at(len(sk.bars) - sk.lead) + 2.8, seq[-1][0] + seq[-1][2] + 2.0)
    n = round(end * SR)
    g = guitar(sk, n)
    if sk.key:
        m = sing(sk, n)
        # The voice sits a little over the guitar, measured where each is sounding.
        rms = lambda x: np.sqrt(np.mean(x[np.abs(x).max(1) > db(-45)] ** 2))
        m = m * (rms(g) / rms(m)) * db(2.5)
        y = g + m + air(n, np.random.default_rng(sk.seed + 9))
    else:
        m = guide(sk, n)
        y = g + m * db(-1.0 + sk.guide) + air(n, np.random.default_rng(sk.seed + 9))
    # Stop a breath after the last string has faded into the room.
    env = np.abs(g + m).max(1)
    n = min(n, int(np.flatnonzero(env > db(-52))[-1] + 1.3 * SR))
    end = n / SR
    y = trim(limit(y[:n], -1.5, 0.004, 0.09), 0.25, 1.4)
    loud = pyloudnorm.Meter(SR).integrated_loudness(y.astype(float))
    y = limit(y * db(-17.5 - loud), -1.2, 0.004, 0.09)
    out.mkdir(parents=True, exist_ok=True)
    wav = out / (sk.slug + ".wav")
    sf.write(wav, y, SR, subtype="PCM_24")
    for part, sig in (("guitar", g), ("guide", m)):
        sf.write(out / f"{sk.slug}-{part}.wav", sig, SR, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-b:a", "192k", str(out / (sk.slug + ".mp3"))], check=True)
    lines = []
    cur = []
    for e in notes(sk):
        if e is None:
            if cur:
                lines.append(cur)
            cur = []
        elif e[3]:
            cur.append([round(e[0], 3), e[3]])
    chords = []
    for i, (c, _, _) in enumerate(sk.bars):
        if not chords or chords[-1][1] != c:
            chords.append([round(sk.at(i - sk.lead), 3), c])
    meta = dict(slug=sk.slug, title=sk.title, idea=sk.idea, bpm=sk.bpm, capo=sk.capo, seconds=round(end, 2), lines=lines, chords=chords)
    (out / (sk.slug + ".json")).write_text(json.dumps(meta))
    return meta
