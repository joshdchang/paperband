"""An instrument that has the tune plays her words, not only her notes.

    sung_by("cello", s, TUNE, HOW)                                 in a song's voice.py (voice/lead.py), like anybody else who has the lead
    sung_by({"v1": "piano_felt", "c1": "pedal_steel"}, s, TUNE, HOW)    one hands the tune to another

HOW says for each section how hard it is played, 0 to 1, or dict(hard=.6, late=.01, ..) with that instrument's own settings. A row made for the hum will do: only how late it is counts.

Every instrument can do it: without anything more it plays the notes, and leans where she does. One that sings has a function in its own file with this over it, and is given her lines whole:

    @sings("cello", up=0)
    def telling(lines, seconds, seed=0, ..):
        for line in lines:          # one breath, or one bow, or one thought
            for w in line:          # a Word

up: semitones over the page where it is at home. What a Word knows is below; what a cello does about an m or a t is the cello's business."""
from dataclasses import dataclass
from typing import Callable, NamedTuple

import numpy as np

from .. import ledger
from ..measure import level
from ..sound import comp, db, fx, put, silence, trim
from ..voice import mouth
from . import find, play

VOL = -22.0  # dB each section is brought to, whoever plays it: the hum's level, so that one can take another's place in a mix
KNOWN = {}


class Word(NamedTuple):
    at: float
    key: float
    long: float  # until the next word, or until she stops
    hard: float  # 0-1: how hard the section is, less for the little words
    word: str
    lean: bool  # the page has it in capitals: this is what the line is about
    more: bool  # not a new word: the same vowel going on to another note
    early: float  # seconds the consonant comes before the vowel, which is what is on the beat
    shut: float  # how OPEN the breath stays before it, whatever its name says: .82 for a vowel, .62 for an l, .06 for a t; 0 when it is `more`. 1 - shut is how far it closes
    lips: float  # how much it hums on its way in: an m, an n
    hums: bool  # it ends through the nose, and may ring on
    stops: bool  # it ends on a p, a t, an s: cut, not faded
    rest: float  # seconds of nothing before the next word; long after the last one
    climbs: bool = False  # the page has it as ^WORD: it is come up into from well below, as a man does with the high word of a line


@dataclass(frozen=True)
class Singer:
    call: Callable  # call([[Word]], seconds, seed, **settings)
    up: int = 0
    tires: float = 127  # over this key it tires the ear: a section that would go past it is played where it is written, if the instrument goes that low
    press: float = 2.0  # how much its loud and quiet are pressed together; 1 for one that evens its own words, whose long notes must be let fall


def sings(name, up=0, press=2.0, tires=127):
    def known(call):
        KNOWN[name] = Singer(call, up, tires, press)
        return call
    return known


def _just_plays(name):
    one = find(name)

    def call(lines, seconds, seed=0, **settings):
        return play(name, [(w.at, w.key, w.long, w.hard) for line in lines for w in line], seconds, seed, **settings)
    middle = (max(one.low, 36) + min(one.high, 90)) / 2
    return Singer(call, 12 if middle > 64 else 0)


def words(rows, hard=.6, late=0.0, up=0, touch=lambda line: 1.0):
    """Her lines, as a page has them, with what each word asks of whoever says it."""
    out = []
    for j, row in enumerate(rows):
        line = []
        for i, (at, key, long, w, lean) in enumerate(row):
            more = mouth.word(w) in ("~", "")
            early, shut, lips = (0, 0.0, 0) if more else mouth.start(w)
            after = row[i + 1][0] if i + 1 < len(row) else rows[j + 1][0][0] if j + 1 < len(rows) else at + long + 9
            line.append(Word(at + late, key + up, long, float(np.clip(hard * (1.25 if lean else .8) * touch(j), .05, 1)), mouth.word(w), bool(lean), more, abs(early) / 1000, float(shut), float(lips),
                             mouth.hums(w), mouth.shuts(w), max(0.0, after - at - long), w.lstrip().startswith("^")))
        out.append(line)
    return out


def lead(s, tune, how, who, up=None, touch=None, seed=0, **settings):
    """up: semitones over the page, if not where it is at home; a section can have its own, dict(hard=.8, up=0). touch: {(section, line): how hard}, 1 if left out."""
    find(who)  # its file is where it says how it sings
    one = KNOWN.get(who) or _just_plays(who)
    out = silence(s.N)
    for name, way in how.items():
        rows = [r for k, r in tune if k == name]
        if not rows:
            continue
        way = dict(late=way[-1]) if isinstance(way, tuple) else dict(way) if isinstance(way, dict) else dict(hard=way)
        keys = [r[1] for row in rows for r in row]
        over = one.up and max(keys) + one.up > one.tires and min(keys) >= find(who).low
        rise = way.pop("up", up if up is not None else 0 if over else one.up)
        lines = words(rows, way.pop("hard", .6), way.pop("late", 0.0), rise, lambda j: (touch or {}).get((name, j), 1))
        for line in lines:
            for w in line:
                ledger.note("lead", w.at, w.key, w.long)
        a = max(0.0, lines[0][0].at - .5)
        z = min(s.N / 48000, lines[-1][-1].at + lines[-1][-1].long + 3)
        lines = [[w._replace(at=w.at - a) for w in line] for line in lines]
        with ledger.quietly():
            y = one.call(lines, z - a, seed, **settings | way)
        y = fx(np.asarray(y, "f"), comp(-24, one.press, 10, 120)) if one.press > 1 else np.asarray(y, "f")
        put(out, trim(y * db(VOL - level(y)), .02, .5).astype("f"), a)
    return out
