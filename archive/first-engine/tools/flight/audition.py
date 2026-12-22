"""Controlled chorus audition. Change the guide, then the writing, then leave space."""

from itertools import chain
import numpy as np
import soundfile as sf
from tools.tide.answer import felt
from tools.tide.model import (
    at,
    SR,
    put,
    trim,
    db,
    zeros,
    level,
    room,
    band,
    fx,
    comp,
    bell,
    limit,
)
from tools.tide.render import audio, tap
from .score import vocals
from . import OUT, DEST

START = at(64) - 1.11
N = 10 * SR
OLD = [
    (q - 64, p, d) for line in vocals()[2]["lines"][:4] for q, p, d, w in line["notes"]
]
STRESS = [
    0.77,
    1,
    0.55,
    0.83,
    0.59,
    1.15,
    0.71,
    1.12,
    0.95,
    0.62,
    1.04,
    0.66,
    0.90,
    0.64,
    0.94,
    0.55,
    1.06,
    0.77,
    1,
]


def line(on, pitches, end, gate=0.9):
    assert len(on) == len(pitches)
    return [(a, p, (b - a) * gate) for a, b, p in zip(on, on[1:] + [end], pitches)]


# You move / and all the birds go white / all at once / I never see the first one turn
PROPOSAL = list(
    chain(
        line([-1.31, -0.99], [57, 57], -0.02, 0.89),
        line([0.48, 0.78, 1.22, 1.51, 2.23, 2.51], [57, 57, 57, 62, 60, 55], 4.21),
        line([5.51, 6.23, 6.50], [57, 57, 52], 7.58),
        line(
            [7.84, 8.05, 8.31, 8.69, 9.22, 9.52, 10.24, 10.53],
            [53, 57, 57, 60, 60, 62, 60, 55],
            12.52,
        ),
    )
)


def stem(i):
    studio = OUT / "studio"
    with sf.SoundFile(next(studio.glob(f"{i:02} *.flac"))) as f:
        f.seek(round(SR * START))
        return f.read(N, dtype="float32") / float((studio / "gain.txt").read_text())


def pluck(notes, shift=0):
    x = zeros(N)
    assert len(notes) == len(STRESS)
    for j, ((q, p, d), v) in enumerate(zip(notes, STRESS)):
        rng = np.random.default_rng(38391 + j)
        start = at(q + 64) - START
        length = at(q + d + 64) - START - start
        z = felt(p + shift, length + 0.084, rng, strength=0.52 * v)
        y = felt(p + shift + 12, length * 0.66 + 0.062, rng, strength=0.42 * v)
        put(x, z, start, 20 * np.log10(v))
        put(x, y, start + 0.004, 20 * np.log10(v) - 16.3, 0.065)
    x = band(x, 123, 7830)
    x *= db(-15 - level(x))
    x = fx(x, bell(780, 1.2), comp(-22, 2.1, 17, 145))
    x += room(x, 0.94, 1.19, 4570) * 0.18
    return x


def build():
    backing = sum(stem(i) for i in range(1, 17))
    guide = [stem(18), pluck(OLD), pluck(PROPOSAL)]
    # Match the three excerpts by adjusting only the lead instrument.
    parts = [
        backing + x * db(gain - level(x))
        for x, gain in zip(guide, (-13.53, -12.75, -11.93))
    ] + [backing]
    common = min(
        db(-15.45 - level(parts[0])), db(-1.85) / max(abs(x).max() for x in parts)
    )
    takes = [trim(x * common, 0.043, 0.51) for x in parts]
    print("Levels", [round(float(level(x)), 2) for x in takes])
    audio(DEST, "Chorus-Experiment", np.concatenate(takes), 256)
    # No speaker bleed in the answer gap. Vocal line pitched down 3 semitones for this test.
    cue = pluck(PROPOSAL, -3)
    answer = zeros(SR * 20)
    put(answer, cue, 0, -17 - level(cue))
    beat = 60 / 106
    for j in range(4):
        put(answer, tap(), 10.55 - (4 - j) * beat)
    audio(DEST, "Try-It-Lower", limit(answer, -2), 192)


if __name__ == "__main__":
    build()
