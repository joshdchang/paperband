"""Put the performances back on the complete Take II clock, from the water to the coda."""

from pathlib import Path
import sys
import subprocess
import numpy as np
import soundfile as sf
from tools.tide.model import (
    SR,
    N,
    at,
    db,
    trim,
    room,
    fx,
    bell,
    comp,
    put,
    finish,
    zeros,
    level,
    band,
)
from tools.flight import OUT
from . import answer, mix, track
from .edit import prefix

STUDIO = OUT / "studio"
CHORUSES = (64, 152, 208)


def fade(x, points):
    a, b = zip(*points)
    i = max(0, round(a[0] * SR))
    j = min(len(x), round(a[-1] * SR))
    x[i:j] *= db(np.interp(np.arange(i, j) / SR, a, b)).astype("f")[:, None]


def arrange():
    # The rhythm section keeps its original continuous performance. Delay
    # the passing A7/C# until beat three so the recorded D can ring.
    music = zeros()
    for f in sorted(STUDIO.glob("*.flac")):
        part = f.stem.split(" ", 1)[1]
        x, sr = sf.read(f, dtype="float32")
        assert x.shape == music.shape and sr == SR
        guide = part in ("melody", "harmony")
        if guide:
            # Retain the instrumental melody on lines that haven't been sung.
            fade(
                x,
                [
                    (0, 0),
                    (at(13), 0),
                    (at(16), -1.7),
                    (at(41), -1.52),
                    (at(59), -0.81),
                    (at(70), -1.36),
                    (at(88), -1.42),
                    (at(109), -0.88),
                    (at(128), -1.54),
                    (at(153), -1.05),
                    (at(183), -1.22),
                    (at(204), -0.49),
                    (at(227), -1.06),
                    (at(244), -0.96),
                    (at(255), 0),
                ],
            )
        for i, q in enumerate(CHORUSES):
            if guide:
                fade(
                    x,
                    [
                        (at(q - 2.35), 0),
                        (at(q - 1.62), -92),
                        (at(q + 5.89), -92),
                        (at(q + 6.14), 0),
                    ],
                )
                fade(
                    x,
                    [
                        (at(q + 13.91), 0),
                        (at(q + 14.38), -92),
                        (at(q + 16.36), -92),
                        (at(q + 16.63), 0),
                    ],
                )
            elif part not in (
                "drums",
                "toms",
                "tide",
                "room",
                "swell",
                "glide",
                "answer",
            ):
                a = round(at(q + 4) * SR)
                b = round(at(q + 8) * SR)
                start, end = -round(0.088 * SR), round((at(q + 6) - at(q + 4)) * SR)
                k = np.arange(start, end)
                v = np.interp(
                    k / SR,
                    [-0.088, -0.016, (end / SR) - 0.155, end / SR - 0.02],
                    [0, 1, 1, 0],
                ).astype("f")[:, None]
                x[a + start : a + end] *= 1 - v
                x[a + start : a + end] += x[b + start : b + end] * v * 0.97
            if not guide and part not in ("drums", "bass", "toms", "tide"):
                fade(
                    x,
                    [
                        (at(q - 2.25), 0),
                        (at(q - 1.26), -2),
                        (at(q + 0.75), -1.42),
                        (at(q + 1.95), -2.65),
                        (at(q + 2.71), -1.38),
                        (at(q + 3.46), -1.9),
                        (at(q + 4.37), -1.46),
                        (at(q + 5.88), 0),
                        (at(q + 13.75), 0),
                        (at(q + 14.35), -2.02),
                        (at(q + 15.86), -1.37),
                        (at(q + 16.57), 0),
                    ],
                )
        music += x
    return music


def tag(k, side):
    # The second "You move" belongs to the next, still instrumental, line.
    y = zeros(round(3.9 * SR))
    for key, pan, gain in [(k, 0, 2.7), (side, -0.42, -13.6)]:
        x = mix.voice(key, "double")
        end = {26: 1.155, 28: 1.082}[key]
        cut = trim(x[: round(end * SR)].copy(), 0.012, 0.076)
        put(y, cut, 0.08 + (0.018 if pan else 0), gain, pan)
    y = fx(y, bell(349, -1.3), bell(1991, 1.49), comp(-22, 1.87, 14, 120))
    wet = room(band(y, 230, 6500), 1.94, 1.31, 4900)
    put(y, wet, 0.047, -6, 0.11)
    return y


def singers():
    v = zeros()
    a = answer.singing()
    big = mix.vocals()
    for i, q in enumerate(CHORUSES):
        tracks = a if i < 2 else big
        centre = track.at([4.083, 11.968, 20.12][i])
        top = tracks["Lead"] + [1.07, 1.11, 0.97][i] * tracks["Doubles"]
        top += tracks["Harmony"] * [1.09, 1.18, 0.95][i]
        top += tracks["Room" if i < 2 else "Vocal space"] * [1.14, 1.06, 0.94][i]
        if i == 2:
            # Let the upper performance rise toward the end of the final line.
            upper = mix.window(
                mix.voice(28),
                [
                    (0, -13),
                    (0.48, -4),
                    (0.94, -9),
                    (1.5, -14),
                    (1.78, -6),
                    (2.1, -3),
                    (2.42, -15),
                    (2.57, -80),
                ],
            )
            put(top, upper, centre - prefix + 0.007, -9.2, 0.17)
        start = centre - (1.19 if not i else 0.68)
        stop = centre + (4.1 if not i else 5.56)
        dry = trim(top[round(start * SR) : round(stop * SR)].copy(), 0.052, 0.56)
        # Match the accent on birds with the downbeat of the first and last drops.
        cue = at(q + 2) - [1.65, 1.67, 1.675][i]
        fade(
            dry,
            [
                (0, -2.43),
                (centre - start + 0.38, -2.1 if i != 1 else -0.24),
                (centre - start + 1.34, -0.9),
                (centre - start + 1.73, 0.13),
                (centre - start + 2.57, 0.39),
                (centre - start + 3.34, 0),
            ],
        )
        target = [-21.31, -21.08, -20.72][i]
        g = target - level(
            dry[
                round(SR * (centre - start - 0.45)) : round(SR * (centre - start + 3.1))
            ]
        )
        put(v, dry, cue + start - centre, g)
        line = tag(*[(26, 28), (28, 26), (26, 28)][i])
        put(
            v,
            line,
            at(q + 14.54) - prefix - 0.08,
            [-22.22, -21.14, -21.34][i] - level(line[: round(1.28 * SR)]),
        )
        print(
            "Vocal",
            i + 1,
            round(cue - (0.446 if not i else 0), 2),
            round(cue + 2.29, 2),
            round(at(q + 14.54), 2),
        )
    return v


def print_song(z, dest):
    dest.mkdir(parents=True, exist_ok=True)
    f = dest / "All-the-Birds-Go-White.wav"
    m = finish(z, -14.25)
    assert len(m) == N and np.isfinite(m).all() and abs(m).max() < 1
    sf.write(f, m, SR, "PCM_24")
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(f),
            "-map_metadata",
            "-1",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "320k",
            "-metadata",
            "title=All the Birds Go White",
            "-metadata",
            "album=From the beginning",
            str(f.with_suffix(".mp3")),
        ],
        check=True,
        timeout=45,
    )
    print("Rendered", round(len(m) / SR, 2), round(level(m), 2), flush=True)


if __name__ == "__main__":
    music = arrange()
    voices = singers()
    print_song(music + voices, Path(sys.argv[1]))
