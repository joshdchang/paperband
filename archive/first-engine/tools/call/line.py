"""The timing of the lyric is the timing of the pitched guide, one event per syllable."""

import numpy as np
from soundings import ROOT, SR, keys, rhythm
from soundings.dsp import put, trim, band, room, strongest
from soundings.engine import print_mix
from soundings.export import audio, compress, ATTRIBUTION

OUT = ROOT / "build/vocal"
BPM = 106
KEYS = [("G", -7), ("B♭", -4), ("D", 0), ("F", 3)]
HOOK = [
    (
        "I wan- na hear you call me in",
        [-1.5, -1.0, -0.5, 0.0, 1.5, 2.0, 3.5, 4.0],
        [57, 57, 59, 62, 64, 66, 64, 61],
        5.94,
    ),
    (
        "Like all I did was stay out late",
        [6.5, 7.0, 7.5, 8, 9.5, 10.0, 11.5, 12.0],
        [61, 61, 59, 62, 61, 64, 62, 59],
        13.91,
    ),
]


def melody(verse, shift=0):
    lines = []
    for words, times, pitches, end in verse:
        assert len(words.split()) == len(times) == len(pitches), (
            words,
            len(times),
            len(pitches),
        )
        assert sorted(times) == times and end > times[-1]
        lines.append(
            dict(
                words=words.replace("- ", ""),
                notes=[
                    [t, p + shift, min(0.93 * (st - t), st - t - 0.04), syll]
                    for syll, t, p, st in zip(
                        words.split(), times, pitches, times[1:] + [end], strict=True
                    )
                ],
            )
        )
    return lines


def guide(notes, at, n, shift=0):
    out = np.zeros((n, 2), "f")
    for j, (q, p, d, syll) in enumerate(notes):
        p += shift
        start = at(q)
        length = at(q + d) - start
        sound = keys.piano(p, 0.73, length + min(0.225, length * 0.36))
        sound = band(sound, 93, 5650)
        level = -20.8 if d >= 0.8 else -22.45
        sound = sound / max(0.001, strongest(sound, 0.124))
        put(out, sound, start, level)
    return out + 0.25 * room(band(out, 283, 4900), 1.19, 1.1, 5270)


def click(x, times):
    for j, t in enumerate(times):
        snd = rhythm._sample("click" + str(2 if j % 4 else 1), "groove")
        snd = trim(snd[: round(0.108 * SR)], 0.0005, 0.037)
        put(x, snd / max(0.01, strongest(snd, 0.046)), t, -26 if j else -24.5)


def count(x, at, first):
    click(x, [at(first - 4 + i) for i in range(4)])


def range_check():
    OUT.mkdir(exist_ok=True, parents=True)
    hop = 12.0
    out = np.zeros((4 * round(SR * hop), 2), "f")

    def at(q):
        return 0.24 + (q + 5.5) * 60 / BPM

    for j, (_, shift) in enumerate(KEYS):
        n = round(hop * SR)
        x = guide([n for line in melody(HOOK) for n in line["notes"]], at, n, shift)
        put(x, keys.piano(57 + shift, 0.68, 0.73), at(-5.5), -24)
        count(x, at, -1.5)
        put(out, trim(x, 0.01, 0.14), j * hop)
    audio(
        OUT / "Find-your-key.wav",
        print_mix(out, -17.8),
        "Call Me In · Four keys · G, B flat, D, F",
        ATTRIBUTION,
    )
    compress(OUT / "Find-your-key.wav", OUT / "Find-your-key.mp3", 192)


def chart():
    from tools.rising_iii import make
    from soundings import score

    s = make()
    s.update(title="Call Me In", bpm=BPM)
    # The new performance opens D to Dsus2. The first bar of the bridge keeps the D over B flat.
    for i, ch in enumerate(("D", "D", "Dsus2", "Dsus2")):
        s["bars"][i].update(chord=ch, voicing=score.shape(ch), root=38)
    s["resonances"] = []
    s["bends"] = [
        b
        for b in s["bends"]
        if b["beat"] < 16
        or 24 < b["beat"] < 31
        or 184 <= b["beat"] < 204
        or b["beat"] > 240
    ]
    s["bends"].extend(
        [
            dict(
                beat=94.6,
                length=5.67,
                db=-24.31,
                pan=0.35,
                **{"from": "F#4", "to": "D5"},
            ),
            dict(
                beat=105.43,
                length=4.47,
                db=-25.41,
                pan=-0.44,
                **{"from": "B4", "to": "G4"},
            ),
            dict(
                beat=126.05,
                length=4.09,
                db=-26.74,
                pan=-0.31,
                **{"from": "F#4", "to": "B4"},
            ),
        ]
    )
    s["bends"].sort(key=lambda b: b["beat"])
    s["trails"] = []
    return score.normalize(s)


def song():
    out = []

    def section(label, q, rows):
        a = melody(rows)
        for line in a:
            for n in line["notes"]:
                n[0] = round(n[0] + q, 3)
        out.append(dict(label=label, lines=a))

    def chorus(label, q):
        section(
            label,
            q,
            HOOK
            + [
                (
                    "I let the screen go blue a- gain",
                    [14.5, 15, 15.5, 16, 17.5, 18.0, 19.5, 20],
                    [57, 57, 59, 62, 64, 66, 64, 61],
                    21.87,
                ),
                (
                    "That’s where you say my name",
                    [22.99, 24, 25, 26.0, 27.5, 28],
                    [59, 64, 62, 59, 57, 62],
                    30.72,
                ),
            ],
        )

    section(
        "Verse 1",
        16,
        [
            (
                "You wrote Ju- ly in ball- point",
                [-0.48, 0.0, 1.44, 1.98, 3.53, 4.0, 5.43],
                [57, 59, 59, 62, 59, 57, 57],
                6.59,
            ),
            (
                "on a strip of mask- ing tape",
                [7.0, 7.48, 8.0, 9.45, 10.0, 10.5, 12.0],
                [57, 59, 62, 59, 57, 55, 57],
                14.12,
            ),
            (
                "Your thumb’s a- cross the sun- set",
                [15.53, 16.0, 17.47, 18.0, 19.45, 20.0, 21.47],
                [57, 59, 59, 62, 59, 57, 57],
                22.44,
            ),
            (
                "I’m eight and out of frame",
                [23.48, 24.0, 25.42, 26.0, 27.46, 28.0],
                [59, 64, 62, 59, 57, 55],
                30.19,
            ),
        ],
    )
    section(
        "Lift",
        48,
        [
            (
                "When the pic- ture goes to snow",
                [-0.92, -0.45, 0, 0.57, 2.0, 3.53, 4.0],
                [55, 57, 59, 59, 64, 62, 62],
                6.88,
            ),
            ("I turn it up", [8.51, 9.0, 10.51, 12], [59, 62, 59, 58], 13.46),
        ],
    )
    chorus("Chorus", 64)
    section(
        "Verse 2",
        112,
        [
            (
                "There’s a pho- to on the list- ing",
                [-0.97, -0.49, 0, 0.55, 2.0, 3.48, 4.0, 5.46],
                [57, 57, 59, 59, 62, 59, 57, 57],
                6.69,
            ),
            (
                "of the hall- way all in white",
                [7.0, 7.51, 8.0, 9.42, 10.0, 10.57, 12.0],
                [57, 59, 62, 59, 57, 55, 57],
                14.1,
            ),
            (
                "I was fine un- til I no- ticed",
                [15.01, 15.5, 16.0, 17.47, 18.0, 19.49, 20.0, 21.45],
                [57, 57, 59, 59, 62, 59, 57, 57],
                22.56,
            ),
            (
                "they’d paint- ed out my height",
                [23.49, 24.0, 25.51, 26.0, 27.5, 28.0],
                [59, 64, 62, 59, 57, 55],
                30.87,
            ),
        ],
    )
    section(
        "Lift 2",
        144,
        [("So I turn it up", [0.04, 0.54, 1.0, 2.49, 4.0], [57, 59, 62, 59, 58], 5.66)],
    )
    chorus("Chorus 2", 152)
    section(
        "Bridge",
        184,
        [
            (
                "I’m old- er now than you are on that tape",
                [-0.46, 0, 0.74, 1.53, 3.41, 4.0, 5.51, 6.41, 6.99, 8.0],
                [57, 62, 60, 57, 57, 60, 59, 57, 55, 57],
                10.82,
            ),
            (
                "Six min- utes of the wa- ter",
                [11.5, 12.0, 12.55, 13.5, 14.0, 14.5, 15.49],
                [57, 62, 62, 59, 57, 57, 59],
                16.14,
            ),
            (
                "not a se- cond of your face",
                [16.53, 17.02, 17.51, 18.0, 18.52, 19.16, 20],
                [59, 59, 62, 62, 59, 62, 64],
                21.7,
            ),
        ],
    )
    chorus("Last chorus", 208)
    section("End", 240, [("Call me in", [6.0, 7.51, 8.0], [59, 57, 62], 11.76)])
    return out


def flat(lines):
    return [n for sec in lines for line in sec["lines"] for n in line["notes"]]


if __name__ == "__main__":
    range_check()
