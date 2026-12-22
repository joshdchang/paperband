"""Stay Till the Static. Six eighths to a bar, shapes before a first-fret capo."""

import json
from dataclasses import replace

import numpy as np
import soundfile as sf

from soundings import ROOT, SR
from . import carry, phrase, engine
from .songs import C
from .songs3 import SKETCHES

OUT = ROOT / "build/static"
OLD = next(s for s in SKETCHES if s.slug == "static-sung")
SHAPES = dict(
    C,
    F2="1x3213",
    C9="x32033",
    Am7="x02010",
    G6="320000",
    Dm7="xx0211",
    F6="1x3231",
    Gsus="3x0013",
    Cs="x33010",
    Fwide="133211",
)
# The first pass holds the register down. On the second pass the bass
# comes down the neck while the top strings keep reaching higher.
BARS = [
    ("Fmaj7", "b . 3 . 2 .", 0.44),
    ("C/E", "32 . . 3 . 2", 0.40),
    ("Am7", "b . 3 21 . .", 0.47),
    ("G6", "b . 2 31 . 2", 0.43),
    ("Fmaj7", "b . 32 . 1 .", 0.48),
    ("C/E", "32 . 1 . . .", 0.39),
    ("Dm7", "b 3 . 21 . .", 0.55),
    ("Am7", "b . 3 2 . 3", 0.53),
    ("Gsus", "D . . 32 . u", 0.56),
    ("G", "b . . . . .", 0.38),
    ("Fwide", "S . . d . u", 0.73),
    ("Fmaj7", "D . u d . u", 0.72),
    ("C/E", "D . 3 d . u", 0.77),
    ("C9", "D . u 32 . .", 0.64),
    ("Fwide", "D . u d . u", 0.83),
    ("F6", "D . u d u .", 0.84),
    ("E7", "S . . 32 . .", 0.68),
    ("Am7", "b . 2 . 3 .", 0.47),
    ("Fmaj7", "b . 3 2 . 1", 0.46),
    ("C/E", "b 3 . 21 . 3", 0.45),
    ("Dm7", "32 . . 1 2 .", 0.47),
    ("Gsus", "S . . . . .", 0.45),
    ("Fwide", "S . . . . .", 0.52),
    ("Fmaj7", "b . . d . u", 0.58),
    ("C/E", "S . u d . u", 0.84),
    ("C9", "D . u D . u", 0.79),
    ("Dm7", "S . u d . u", 0.88),
    ("Fwide", "D . u d u .", 0.92),
    ("E7", "D . u S . .", 0.79),
    ("Am", "b . . . . .", 0.52),
    ("Fmaj7", "b . 3 . 2 .", 0.41),
    ("C", "S . . . . .", 0.40),
]
VERSE = [
    "@2 -1:G3:At -0.5:A3:a 0:C4:quar- 0.8:B3:ter 1.3:A3:to 2.5:E4:six, 4.2:-",
    "@3 -1:E4:they're 0:D4:read- 1:B3:ing 1.5:A3:the 2.5:B3:names 4.6:-",
    "@4 -1:G3:of -0.5:A3:the 0:C4:schools 1.5:A3:that 2:C4:are 2.7:D4:closed 4.5:-",
    "@5 -1:D4:for -0.5:C4:the 0:G3:snow. 3.4:-",
    "@6 -0.5:A3:You 0:D4:turn 1.4:C4:it 2:A3:up 3.8:-",
    "@7 -1:G3:for -0.5:A3:the 0:C4:one 1.5:B3:we 2.5:A3:went 3.5:G3:to. 5:-",
    "@8 -0.5:G3:You 0:D4:slow 2.5:E4:down 4.4:-",
    "@9 -1:D4:where -0.5:C4:the 0:B3:sig- 0.8:A3:nal 1.5:G3:goes. 4:-",
]
TURN = [
    "@18 -0.5:A3:They 0:C4:call 1:A3:it 1.5:G3:by 2:A3:the 2.6:E4:new 4:D4:name 6:C4:now. 9:-",
    "@20 -1:G3:You -0.5:A3:say 0:C4:the 1:D4:old 2.5:A3:one 4:-",
    "@21 -1.5:A3:a -1:C4:beat 0:D4:be- 1:G4:hind. 4.45:-",
]


def hook(bar):
    return [f"@{int(line.split()[0][1:]) + bar} {line.split(' ', 1)[1]}" for line in OLD.tune]


SONG = replace(
    OLD,
    slug="stay-till-the-static",
    title="Stay Till the Static",
    lead=0,
    shapes=SHAPES,
    bars=BARS,
    tune=VERSE + hook(10) + TURN + hook(22),
    idea="They've changed the name of our school.",
    seed=37,
)
at = SONG.at
N = round((at(32) + 2.55) * SR)


def lines(sk=SONG):
    groups, group = [], []
    for e in engine.notes(sk):
        if e is None:
            if group:
                groups.append(group)
            group = []
        else:
            group.append(e[:4])
    return groups


def phrasing():
    groups = lines()
    push = [
        0.79,
        0.75,
        0.77,
        0.75,
        0.77,
        0.75,
        0.85,
        0.74,
        0.91,
        0.92,
        0.95,
        0.97,
        1.0,
        0.89,
        0.77,
        0.76,
        0.87,
        0.85,
        0.9,
        1.0,
        1.02,
        1.06,
        0.95,
    ]
    assert len(groups) == len(push)
    line = phrase.written(groups, N, 17, push=push)
    points = [
        (0, 0),
        (6, 0),
        (8, 0.24),
        (9.65, 0),
        (10.25, 0.16),
        (12, 0.57),
        (13.8, 0.54),
        (15.4, 0.98),
        (16.25, 0.83),
        (17.2, 0.08),
        (18, 0),
        (20.5, 0),
        (21.5, 0.3),
        (21.97, 0),
        (22.7, 0),
        (23.7, 0.36),
        (24.25, 0.84),
        (26, 1),
        (28.5, 1),
        (29, 0.06),
        (29.5, 0),
    ]
    times, gains = zip(*points)
    join = np.interp(np.arange(N) / SR, [at(b) for b in times], gains)
    return line, join


def lead():
    line, join = phrasing()
    return carry.duet(line, 61, join, colour=1.0)


def rhythm(second=False, *, round_pick=False):
    if not second:
        return engine.guitar(SONG, N, coupled=True, round_pick=round_pick)
    take = []
    for i, (c, pattern, v) in enumerate(BARS):
        p = {
            10: "b . . 21 . .",
            11: "32 . 1 . 2 .",
            12: "b . . 321 . .",
            13: "3 . 2 1 . .",
            14: "S . . d . .",
            15: "32 . u D . u",
            16: "b . . 321 . .",
            23: " . . . 2 1 .",
            24: "S . . d u .",
            25: "b . 2 31 . u",
            26: "S . u d . u",
            27: "D . u S . u",
            28: "S . . d . .",
        }.get(i, ".")
        take.append((c, p, v * 0.88))
    return engine.guitar(replace(SONG, seed=112, bars=take), N, coupled=True, round_pick=round_pick)


def save(name, x):
    OUT.mkdir(exist_ok=True, parents=True)
    assert x.shape == (N, 2) and np.isfinite(x).all()
    sf.write(OUT / (name + ".wav"), x, SR, subtype="FLOAT")
    print(name, x.shape, np.max(abs(x)), flush=True)


if __name__ == "__main__":
    import sys

    for name in sys.argv[1:] or ["lead", "acoustic", "double"]:
        save(name, {"lead": lead, "acoustic": rhythm, "double": lambda: rhythm(True)}[name]())
    (OUT / "lyrics.json").write_text(json.dumps(lines()))
