"""Three short passages that ask a lot of the guitars, to hear a change to one of them on: soundings guitars [FOLDER] [picked|strummed|slid ...]

picked      one guitar alone, fingers, with hammered notes inside the chords
strummed    a verse of plain strumming, two takes, one each side
slid        a steel guitar singing over two picked acoustics, a soft bass and a kick and snare

The notes are ours and belong to no song. One file each, with nothing done to it but the level."""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

from ..players import ensemble as p
from ..score import Score
from ..sound import SR, bell, comp, db, fx, level, room, shelf, silence

CAPO = 2  # shapes in D, sounding in E
SHAPE = {"E": [(0, "xx0230"), (6, "xx0232"), (12, "xx0230")], "C#m": [(0, "x24430"), (6, "x24432")], "A": [(0, "320003"), (10, "300003"), (12, "320003")], "Am": [(0, "310003")],
         "E/G#": [(0, "200232")], "Bsus": [(0, "x02230"), (8, "x02220")], "B": [(0, "x02220"), (10, "x02223")], "F#m": [(0, "022000"), (6, "022030")]}
LOW = {"E": "4", "C#m": "5", "A": "6", "Am": "6", "E/G#": "6", "Bsus": "5", "B": "5", "F#m": "6"}
CHORDS = {k: (40, [52, 56, 59]) for k in SHAPE}
ROOT = {"E": 28, "C#m": 37, "A": 33, "Am": 33, "E/G#": 32, "Bsus": 35, "B": 35, "F#m": 30}


def fingers(s, seed=4, light=1.0, **k):
    rng = np.random.default_rng(seed + 50)
    walk = np.convolve(rng.normal(0, 1, s.total * 16 + 40), np.hanning(24) / 3.4, "valid")

    def hand(bar):
        low = LOW[s.bars[bar]]
        up = {"6": "4", "5": "4", "4": "3"}[low]
        row = [(0, 36, low), (2, 23, "3"), (3, 25, "2"), (4, 28, up), (6, 30, "1"), (7, 21, "3"), (8, 33, low), (10, 27, "2"), (11, 21, "3"), (12, 28, up), (14, 26, "1"), (15, 20, "2")]
        if bar % 2:
            row = [(0, 36, low + "1"), (2, 22, "3"), (4, 28, up), (5, 23, "2"), (6, 27, "1"), (8, 32, low), (9, 20, "3"), (10, 26, "2"), (12, 28, up), (13, 21, "3"), (14, 25, "21")]
        return [(q, light * v * (1 + .1 * walk[bar * 16 + q]), path, 2.5 * walk[bar * 16 + q]) for q, v, path in row]
    return p.pick(s, SHAPE, hand, CAPO, seed, "fingers", **k)


def picked(**k):
    s = Score(76, [("verse", 8)], ["E", "C#m", "A", "Am", "E/G#", "F#m", "Bsus", "E"], CHORDS, lead=.3, tail=2.5)
    return fingers(s, **k)


def strummed(**k):
    s = Score(98, [("verse", 8)], ["E", "E", "C#m", "A", "E", "F#m", "A", "Bsus"], CHORDS, lead=.3, tail=2.5)

    def hand(bar):
        a = [(0, .74, "D", 1), (4, .5, "d", 1), (6, .36, "u", 1), (8, .62, "d", 1), (10, .3, "u3", 1), (12, .56, "d", 1), (14, .4, "u", 1)]
        b = [(0, .7, "D", 1), (4, .48, "d", 1), (6, .4, "u", 1), (7, .24, "d", 0), (10, .52, "u", 1), (12, .6, "d", 1), (14, .42, "u", 1), (15, .3, "d", 1)]
        return b if bar % 2 else a
    return p.strum(s, SHAPE, hand, CAPO, **k)


# (bar, beat, [(beats in, midi) ..], where it is let go, how hard) for the steel, and the second voice under some of it
TUNE = [(0, 1.4, [(0, 68), (.15, 68), (1.3, 71)], 2.6, .75), (1, 0, [(0, 71), (.5, 71), (1.7, 68)], 1.9, .8), (1, 1.9, [(0, 68), (1.2, 64)], 2.1, .6),
        (2, 0.1, [(0, 64), (.2, 64), (1.4, 69)], 1.7, .85), (2, 1.8, [(0, 69), (.3, 69), (1.5, 73)], 2.2, .95), (3, 0, [(0, 73), (.9, 72)], 1.7, .8), (3, 1.7, [(0, 72), (.6, 72), (1.9, 69)], 2.2, .7),
        (4, 0, [(0, 69), (.1, 69), (1.1, 71)], 1.4, .7), (4, 1.4, [(0, 71), (.7, 71), (2.0, 76)], 2.6, 1.), (5, 0, [(0, 76), (1.1, 76), (2.2, 73)], 2.4, .9), (5, 2.4, [(0, 73), (.1, 73), (1.4, 69)], 1.6, .7),
        (6, 0.1, [(0, 69), (1.0, 71)], 1.8, .8), (6, 1.9, [(0, 71), (.2, 71), (1.3, 66), (2.3, 68)], 2.6, .85), (7, .6, [(0, 68), (.7, 68), (2.0, 64)], 4.0, .7)]
UNDER = [(4, 1.4, [(0, 68), (2.0, 68)], 2.6, .6), (5, 0, [(0, 73), (1.1, 73), (2.2, 69)], 2.4, .6), (6, 1.9, [(0, 66), (1.3, 66), (2.3, 63)], 2.6, .5), (7, .6, [(0, 64), (.7, 64), (2.0, 59)], 4.0, .5)]


def slid(old=False, **k):
    s = Score(76, [("solo", 8)], ["E", "C#m", "A", "Am", "E/G#", "C#m", "Bsus", "E"], CHORDS, lead=.3, tail=3.5)
    if old:
        lead = p.glide(s, [(b, q, line, .15, 0) for b, q, line, _, _ in TUNE + UNDER])
        a, b = fingers(s, 4), fingers(s, 41)
    else:
        lead = p.steel(s, TUNE, UNDER)
        a, b = fingers(s, 4, body="flattop", **k), fingers(s, 41, body="flattop", **k)
    band_ = p.side(a, -.75) + p.side(b, .75)
    low = p.bass(s, lambda bar: [(0, ROOT[s.bars[bar]], 2.4, .7), (2.5, ROOT[s.bars[bar]], 1.4, .55)], sub=.5, smooth=True)

    def beat(bar, H, X):
        for q, v in ((0, .6), (2.5, .42)):
            X(q, "kick_soft", v)
        X(1, "rim", .3), X(3, "snare", .34)
        for q in range(0, 8):
            X(q / 2, "shaker", .22 if q % 2 else .3)
    d = p.drums(s, beat)
    kit = d["foot"] + .7 * d["clap"] + .25 * d["shakes"]
    even = lambda y, to: y * db(to - level(y)) if np.abs(y).max() > 1e-6 else y
    return even(lead, -19) + even(band_, -21.5) + even(low, -23) + even(kit, -24)


def main(argv):
    made = dict(picked=picked, strummed=strummed, slid=slid)
    names = [a for a in argv if a in made] or list(made)
    out = Path(next((a for a in argv if a not in made and a != "old"), "."))
    out.mkdir(parents=True, exist_ok=True)
    for k in names:
        if "old" in argv:
            y = made[k](**(dict(old=True) if k == "slid" else {}))
        else:
            y = made[k](**({} if k == "slid" else dict(body="flattop")))
        y = y * db(-17 - level(y))
        y = y * min(1, .95 / np.abs(y).max())
        sf.write(out / f"{k}.wav", y, SR, subtype="PCM_16")
        print(out / f"{k}.wav", f"{len(y) / SR:.1f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
