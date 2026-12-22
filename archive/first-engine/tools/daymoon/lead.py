"""Close, rounded wordless guide. The singer carries the high E into the next line."""

from dataclasses import replace

import numpy as np

from soundings import SR
from soundings.dsp import band, put, room, spread, trim
from tools.halflight.daytakes import HIGH, phrase
from tools.halflight.desk import blank, ease, note
from tools.halflight.singers import vowel
from tools.sketch.afterglow import performance
from tools.sketch.round_hum import RATE, blur, sing
from tools.tide.model import bell, comp, fx, shelf

from .strings import s


def shape(i, seed, offset):
    words, seq = HIGH[i]
    pts = phrase(words, seq)
    start = pts[0][0] - 0.21
    seconds = s.at(seq[-1][0]) - start + 0.73
    a = performance(
        [pts],
        [[n[2] for n in seq[:-1]]],
        [[0.46, 0.341, 0.43, 0.408, 0.471, 0.32][i]],
        start,
        seconds,
        seed,
        harmony=offset,
    )
    pitch = a.pitch.copy()
    power = a.weight.copy()
    mouth = a.mouth.copy()
    t = start + np.arange(len(a.pitch)) / RATE
    for j, (on, n, d, token) in enumerate(pts):
        mark = token.strip(".,-").lower()
        u = t - on
        active = ease(u, -0.043, 0.023) * ease(u, d + 0.018, d - 0.038)
        if mark in ("the", "it", "as", "a", "of", "your", "in", "ter", "been"):
            power *= 1 - 0.19 * active
            mouth *= 1 - 0.31 * active
        if mark in ("af", "white", "let", "back", "pill", "solve"):
            power *= 1 - 0.42 * np.exp(-(((u + 0.004) / 0.028) ** 2))
            mouth *= 1 + 0.15 * active
        if mark in ("noon", "moon’s", "pill", "solve", "mouth", "out") or not mark:
            power *= 1 - 0.18 * ease(u, d * 0.56, d * 0.94) * active
            mouth *= 1 - 0.52 * ease(u, d * 0.64, d * 0.92) * active
        if mark == "noon":
            power *= 1 - 0.36 * np.exp(-(((u + 0.002) / 0.044) ** 2))
            pitch -= 0.2 * np.exp(-(((u - 0.08) / 0.083) ** 2))
        if mark == "out" or mark == "mouth" or (i == 5 and mark == "solve"):
            pitch -= 0.23 * ease(u, d - 0.212, d - 0.011) * active
            power *= 1 - 0.28 * ease(u, d - 0.146, d + 0.009) * active
        if not mark:
            power *= 1 - 0.26 * active
            pitch -= 0.25 * ease(u, d - 0.21, d) * active
    return (
        start,
        seconds,
        replace(a, pitch=blur(pitch, 0.009), weight=blur(power, 0.007) ** 0.69, mouth=blur(mouth, 0.016)),
    )


def main(soft=True):
    lead = s.empty()
    echoes = s.empty()
    for i in range(6):
        start, d, a = shape(i, 507 + i, False)
        block = blank(d + 0.21)
        for j, (g, lag, pan, octave, size) in enumerate(
            [
                (0, 0, -0.045, 0, 0.935),
                (-7.7, 0.022, 0.29, 0, 1.063),
                (-14.53, 0.012, -0.21, -1, 0.913),
                (-11.86, 0.029, -0.42, 0, 0.984),
            ]
        ):
            if j == 3 and i in (1, 3, 5):
                continue
            path = shape(i, 704 + j * 51 + i, True)[2] if j in (1, 3) else a
            if soft and j == 0:
                # Let the pitch settle a little behind the attack and open
                # into a rounded vowel as the pressure falls away.
                xx = np.arange(len(path.pitch)) / RATE + start
                n = HIGH[i][1]
                when = s.at(n[-3 if i in (0, 4) else -2][0])
                u = xx - when
                peak = ease(u, -0.012, 0.14) * ease(u, s.at(n[-1][0]) - when + 0.01, 0.41)
                glottis = path.weight * (1 - 0.24 * peak)
                turn = path.pitch - 0.24 * np.exp(-(((u - 0.034) / 0.072) ** 2)) + 0.07 * peak
                take = replace(path, weight=glottis, mouth=path.mouth * (0.86 - 0.26 * peak), pitch=turn)
                x = vowel(take, np.random.default_rng(113 + i), size=0.965, amount=0.52)
            else:
                x = sing(
                    path,
                    1382 + j * 31 + i,
                    size=size,
                    octave=octave,
                    opening=0.71 + 0.09 * j,
                    edge=0.063 if soft else 0.106 + 0.023 * (i == 4),
                )
            if soft and j == 2:
                g += 0.84 if i in (0, 4) else 1.69
            put(block, x, lag, g, pan)
        v = [-18.29, -19.14, -18.18, -18.02, -16.91, -18.47][i]
        note(lead, block, start, v)
        if i in (0, 1, 3, 4, 5):
            t = HIGH[i][1][-1][0]
            cut = round((s.at(t) - start - 0.87) * SR)
            part = trim(block[cut:], 0.14, 0.19)
            note(
                echoes,
                part,
                start + cut / SR + 0.726,
                v - 12.66 if i != 5 else v - 8.61,
                0.69 if i % 2 else -0.61,
            )
    y = fx(
        band(lead, 121, 5860), bell(316, -1.36), bell(941, -1.23), shelf(2628, 1.59), comp(-21, 1.87, 18, 138)
    )
    out = s.empty()
    put(out, y[:, ::-1], 0.038, -16.96, -0.53)
    put(out, y, 0.067, -18.77, 0.67)
    put(out, y, 0.388, -21.16, 0.34)
    out += echoes
    halo = spread(room(band(y + out, 232, 5490), 2.14, 1.14, 4490), 1.41)
    s.write("Round" if soft else "Breath", y + band(out, 224, 3710) + 0.92 * halo)


if __name__ == "__main__":
    main(False)
    main(True)
