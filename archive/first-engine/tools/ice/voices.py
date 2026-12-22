"""Backing singers lean into the title and the two answering vowels."""

from dataclasses import replace
from .words import lead
from .line import Line


def bend(phrase, tag, shift, mode, amount, delay=0.0, shade=0.0):
    return replace(
        phrase,
        name=tag + phrase.name,
        mode=mode,
        start=phrase.start + delay,
        pitch=" ".join(
            f"{float(v) + shift:.4f}" if i % 2 else v
            for i, v in enumerate(phrase.pitch.split())
        ),
        breath=0.0,
        color=shade,
        attitude=amount,
    )


def supporting():
    out = []
    for phrase in lead():
        k = phrase.name
        if k in [
            "v6",
            "f6",
            "m5",
            "m6",
            "m7",
            "ja",
            "jb",
            "jc",
            "jd",
            "ka",
            "kb",
            "kc",
            "kd",
            "za",
            "zb",
            "zc",
            "zd",
            "ze",
            "m4",
            "v3",
            "f3",
        ]:
            out.append(
                bend(
                    phrase,
                    "d",
                    -0.06,
                    "low" if k[:1] in "vf" else "haze" if k[:1] == "j" else "firm",
                    0.04,
                    -0.026,
                    -0.042,
                )
            )
        if k in ("ka", "kc", "kd", "m6", "zb", "zc", "zd", "ze"):
            out.append(
                bend(
                    phrase,
                    "e",
                    0.085,
                    "head" if k[:1] == "k" else "high",
                    0.08,
                    0.025,
                    0.003,
                )
            )
        if k in ("m4", "m5", "m6", "zd", "ze"):
            out.append(bend(phrase, "u", -12, "firm", 0.07, 0.053, -0.023))
    for i in [14, 36, 58]:
        k = "h" + str(i)
        if i != 58:
            out += [
                Line(
                    k + "c",
                    "cold enough",
                    "low",
                    i * 4,
                    "k/ow/l.d ax n/ah/f - k/ow/l.d ax n/ah/f",
                    "-.09 .716 1.044 2.21 2.557 3.655 4.124 4.997",
                    "-.2 52 -.12 53.7 .22 54.18 .73 54.05 1.21 54.03 1.832 52.97 2.41 53.65 2.55 56.12 2.751 57.08 3.796 57.14 4.012 56.88 4.37 52.27 4.967 51.42",
                    -0.013,
                    0,
                    -0.01,
                ),
                Line(
                    k + "a",
                    "you",
                    "head",
                    i * 4,
                    "y/uw/",
                    "7.575 11.767",
                    "7.5 59 7.782 60.91 8.133 61.01 8.777 60.96 9.061 59.23 9.375 59.02 10.115 59.03 10.774 57.04 11.045 57.14 11.76 55.74",
                    -0.023,
                    0,
                    -0.008,
                ),
            ]
        else:
            out.append(
                Line(
                    k + "a",
                    "you",
                    "head",
                    i * 4,
                    "y/uw/",
                    "8.02 11.779",
                    "7.982 62.03 8.364 64.17 8.948 63.95 9.535 61.12 10.248 59.17 11.236 59.08 11.75 57.64",
                    0.01,
                    0,
                    0.004,
                )
            )
        if i == 14:
            out += [
                Line(
                    k + "t",
                    "through",
                    "low",
                    i * 4,
                    "th.r/uw/",
                    "23.633 26.475",
                    "23.471 49 23.731 51.73 24.061 52.15 25.37 52 26.409 49.85",
                    0.12,
                    0,
                    -0.019,
                )
            ]
        else:
            out.append(
                Line(
                    k + "t",
                    "down too",
                    "head",
                    i * 4,
                    "d/aw/n t/uw/",
                    "21.962 23.775 27.614",
                    "21.793 57.7 22.068 59.23 22.461 59.04 22.877 58.9 23.676 55.74 23.868 56.91 24.947 57.14 25.325 55.94 26.021 55.99 26.66 54.13 27.593 52.03",
                    0.062,
                    0,
                    -0.005,
                )
            )
        if i == 58:
            continue
        out.append(
            Line(
                k + "p",
                "one foot down",
                "low",
                i * 4,
                "w/ah/n f/uh/t d/aw/n",
                "16.084 16.582 17.477 19.478",
                "15.922 52.21 16.18 54.1 16.642 53.96 17.046 52.09 17.54 49.23 17.933 49.04 18.58 49.07 19.478 48.08",
                0.11,
                0,
                -0.025,
            )
        )
    out.append(
        Line(
            "loose",
            "light",
            "head",
            196,
            "l/ay/t",
            "-2.229 1.854",
            "-2.346 61.09 -1.972 61.05 -1.596 61.18 -1.336 61.08 -.95 59.13 .074 59 .443 57.15 1.218 57.09 1.85 55.72",
            -0.224,
            0,
            0.024,
        )
    )
    out.append(
        Line(
            "loose2",
            "sound",
            "head",
            200,
            "s/aw/n.d",
            "-2.416 .711",
            "-2.635 56.17 -2.11 57.11 -1.543 57.16 -1.333 57.05 -.775 56.28 .215 54.11 .71 53.42",
            -0.127,
            0,
            0.018,
        )
    )
    return out
