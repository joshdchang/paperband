"""Selective punches with earlier consonants and a more hurried bridge."""

import numpy as np
from dataclasses import replace
import soundfile as sf
from .song import book
from .score import at, SR, DIR


CHANGES = {
    11: (
        [0.26, 0.61, 0.98, 1.71, 2.31, 2.71, 3.04, 3.7, 5.09],
        {3: "B R AH", 4: "DH ER"},
    ),
    12: ([0.24, 0.58, 0.96, 1.46, 2.33, 2.72, 3.38, 3.95, 5.19], {}),
    14: ([0.41, 0.79, 1.42, 2.32, 3.16, 4.49], {3: "IH T"}),
    23: ([0.71, 1.06, 1.44, 2.33, 2.78, 3.05, 3.57, 4.91], {}),
    24: ([-0.57, -0.27, 0.10, 0.97, 1.45, 1.76, 2.31, 4.08], {}),
    25: ([-1.78, -1.43, -1.04, 0.09, 0.62, 0.97, 1.43, 4.63], {}),
}


def revise():
    rows, words = book()
    for i, (points, diction) in CHANGES.items():
        b = {11: 20, 12: 22, 14: 26, 23: 40, 24: 42, 25: 44}[i] * 4
        rows[i] = [
            replace(
                n,
                q=b + a,
                end=b + e,
                phones=diction.get(j, n.phones),
                v=(
                    0.98
                    if j in [2, 3] and i == 11
                    else 0.89
                    if j == 2 and i == 14
                    else n.v
                ),
            )
            for j, (n, a, e) in enumerate(zip(rows[i], points, points[1:]))
        ]
    return rows, words


def punch():
    from .lead import sing

    rows, _ = revise()
    result = np.load(DIR / "take-lead.npy")
    word = np.load(DIR / "sycamore.npy")
    result[: len(word)] = word
    for i in CHANGES:
        row = rows[i]
        pos, x = sing(i, row, at(rows[i - 1][-1].end), "lead", 25)
        j = round(pos * SR)
        s = round(SR * (at(row[0].q) - 0.66))
        e = round(SR * (at(row[-1].end) + 0.40))
        result[s:e] = 0
        result[j : j + len(x)] = x
        print(i, len(x), flush=True)
    np.save(DIR / "alt-voice.npy", result)
    sf.write(DIR / "alt-voice.wav", result / max(abs(result)) * 0.88, SR)


if __name__ == "__main__":
    punch()
