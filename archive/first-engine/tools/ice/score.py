"""One clock and one harmony score for the band. Numbers in the chart are zero based."""

from pathlib import Path
from dataclasses import dataclass

SR = 48000
BPM = 126
BEAT = 60 / BPM
START = 0.165
ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "build/ice"
DIR.mkdir(exist_ok=True, parents=True)
LAB = ROOT / "lab/ice"
LAB.mkdir(exist_ok=True, parents=True)


def at(q):
    return START + BEAT * q


# G shapes with a capo on two. Keep the high E on the first change.
SHAPES = {
    "A": "320033",
    "A/C#": "x20033",
    "Aadd9": "320203",
    "A/E": "xx0003",
    "E/G#": "200232",
    "E": "xx0232",
    "E7": "xx0212",
    "Es": "xx0233",
    "D": "x32033",
    "D9": "x32030",
    "Dmaj7": "x32000",
    "Dm": "x31013",
    "F#m": "022000",
    "F#m7": "022033",
    "Bm7": "x02010",
    "C#m": "x24432",
}
# MIDI pitch of open sixth through first at capo two.
OPEN = (42, 47, 52, 57, 61, 66)
BASS = {
    "A": 33,
    "A/C#": 37,
    "Aadd9": 33,
    "A/E": 28,
    "E/G#": 32,
    "E": 28,
    "E7": 28,
    "Es": 28,
    "D": 38,
    "D9": 38,
    "Dmaj7": 38,
    "Dm": 38,
    "F#m": 30,
    "F#m7": 30,
    "Bm7": 35,
    "C#m": 37,
}


@dataclass(frozen=True)
class Bar:
    index: int
    part: str
    chord: str
    strum: float
    notes: tuple
    bass: int
    # +0.0 on the downbeat. -0.5 means change on the AND of four before it.
    push: float
    # Right hand damps any ringing strings on this beat (or after this bar).
    stop: float


_chart = []


def add(part, chords, values, push=(), stops=None):
    assert len(chords.split()) == len(values)
    for i, (c, g) in enumerate(zip(chords.split(), values)):
        notes = tuple(p + int(j) if j != "x" else None for p, j in zip(OPEN, SHAPES[c]))
        _chart.append(
            Bar(
                len(_chart),
                part,
                c,
                g,
                notes,
                BASS[c],
                -0.5 if i in push else 0.0,
                (stops or {}).get(i, 4.0),
            )
        )


add("pickup", "D9 E", [0, 0])
add("intro", "A E/G#", [0.82, 0.74], (1,))
add(
    "verse",
    "A E/G# D9 D A E/G# F#m7 D9",
    [0.57, 0.51, 0.57, 0.49, 0.63, 0.52, 0.67, 0.68],
    (1, 5),
)
add("lift", "Bm7 Es", [0.75, 0.86], stops={1: 2.43})
add(
    "hook",
    "D A E F#m7 D A/C# Es E",
    [0.96, 0.83, 0.92, 0.89, 0.95, 0.87, 0.82, 0.72],
    (1, 3, 5),
    {7: 2.48},
)
add("turn", "D A E F#m7", [0.97, 0.87, 0.95, 0.88], (1, 3), {3: 3.08})
add(
    "verse2",
    "A E/G# D9 D A C#m F#m7 D9",
    [0.43, 0.46, 0.58, 0.58, 0.66, 0.71, 0.77, 0.77],
    (1, 5),
)
add("lift2", "Bm7 Es", [0.8, 0.94], stops={1: 2.43})
add(
    "hook2",
    "D A E F#m7 D A/C# Es E",
    [0.99, 0.91, 0.96, 0.87, 1, 0.88, 0.84, 0.8],
    (1, 3, 5),
    {7: 2.48},
)
add("turn2", "D A E F#m7", [1, 0.92, 0.99, 0.85], (1, 3), {3: 2.97})
add(
    "bridge",
    "Bm7 D F#m E Bm7 D A E/G#",
    [0, 0, 0.26, 0.34, 0.44, 0.55, 0.71, 0.83],
    (3, 7),
)
add("break", "D9 Dm", [0.86, 0.49], stops={1: 1.72})
add(
    "final",
    "D A E F#m7 D A/C# Es E",
    [0, 0.74, 0.94, 0.92, 1, 0.96, 0.92, 0.79],
    (1, 3, 5),
    {7: 2.48},
)
add("out", "D A E F#m7 D Dm", [1, 0.93, 1, 0.91, 0.99, 0.61], (1, 3), {5: 3.04})
add("coda", "A A", [0.59, 0])
bars = tuple(_chart)
N = round(SR * (at(4 * len(bars)) + 1.4))
if __name__ == "__main__":
    print(N / SR, "s")
    for b in bars:
        if b.index == 0 or b.part != bars[b.index - 1].part:
            print(b.index, b.part, round(at(b.index * 4), 2))
