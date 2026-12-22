"""Give the band the second answer. The other voices get the third."""

import numpy as np

from soundings.dsp import band, put, room, trim
from tools.band import keys, kit
from tools.halflight.colors import pick
from tools.halflight.desk import note
from tools.tide.model import bell, comp, fx, shelf

from .chart import SR, Q, at, s
from .leads import print_line


def high():
    y = s.empty()

    def line(b, u, p, end, v, pan):
        a = [
            (at(b, t), n, (e - t) * Q, 92 if j % 2 == 0 else 71, "oh")
            for j, (t, n, e) in enumerate(zip(u, p, u[1:] + [end]))
        ]
        print_line(y, a, v, pan, 7011 + round(11 * b + 4 * u[0]), "ah", 1.052 if pan > 0 else 0.99)

    line(35, [-0.47, 0.09, 0.68], [73, 69, 66], 1.51, -30.74, -0.6)
    line(51, [1.29, 1.8, 2.29], [68, 65, 61], 2.88, -26.13, 0.22)
    line(55, [-0.21, 0.33, 1.02], [73, 69, 64], 2.14, -28.13, -0.48)
    line(63, [2.12, 2.62, 3.09], [66, 64, 61], 3.87, -25.14, -0.47)
    line(67, [-0.46, 0.14, 0.69], [73, 69, 66], 1.62, -28.42, -0.59)
    line(70, [1.72, 2.44], [69, 64], 3.54, -28.51, -0.4)
    line(71, [2.08, 2.48], [70, 64], 3.21, -26.09, 0.42)
    line(73, [1.01, 2.02, 3.03], [68, 68, 68], 3.88, -25.12, 0.29)
    line(74, [0.53, 1.7, 2.26], [71, 68, 66], 3.64, -25.57, -0.37)
    # After the naked question the low part walks down, while the top
    # line weaves through the spaces between lead phrases.
    line(76, [1.85, 2.78, 3.17], [69, 66, 64], 4.03, -25.83, -0.38)
    line(77, [0.02, 0.98, 1.59], [65, 61, 56], 2.66, -24.82, 0.45)
    line(78, [1.54, 2.57, 3.17], [69, 68, 66], 3.97, -24.17, 0.47)
    line(79, [-0.06, 0.44, 1.01], [73, 69, 64], 2.31, -23.44, -0.41)
    line(81, [2.07, 3.03, 3.47], [65, 61, 59], 4.37, -27.72, -0.35)
    line(83, [-0.39, 0.91], [61, 64], 1.54, -25.57, 0.29)
    line(84, [1.53, 2.48, 3.06], [69, 66, 62], 3.74, -24.68, 0.31)
    line(85, [1.59, 2.55, 3.05], [68, 64, 61], 3.76, -24.91, -0.31)
    line(86, [1.54, 2.64, 3.12], [69, 68, 64], 3.76, -24.52, 0.41)
    line(87, [1.56, 2.54, 3.02], [70, 66, 64], 3.71, -25.04, -0.36)
    line(89, [1.09, 2.06, 2.73, 3.19], [65, 68, 71, 68], 4, -25.14, 0.33)
    line(90, [-0.44, 0.54, 1.13, 2.23, 2.78], [69, 68, 66, 64, 61], 3.59, -24.18, -0.38)
    line(91, [-0.48, 0.05, 0.61], [73, 69, 66], 1.47, -24.53, 0.44)
    y = fx(band(y, 246, 6970), shelf(3300, 0.66), comp(-20, 2.6, 16, 104))
    e = s.empty()
    put(e, y[:, ::-1], Q * 0.748, -16.42, -0.61)
    s.write("Answer", y + e + 0.78 * room(band(y + e, 324, 5180), 1.42, 0.82, 5210))


def fill():
    lead = s.empty()
    bass = s.empty()
    drums = s.empty()
    r = np.random.default_rng(229)
    # A short, almost bass-only fill for the second 'cold'. Keep the
    # kick in motion through the end of the last question.
    for i, beats in [
        (47, [2.58]),
        (51, [1.76]),
        (55, [2.51, 3.47]),
        (59, [1.53, 2.56, 3.52]),
        (63, [3.53]),
        (79, [2.56, 3.07, 3.52]),
        (87, [2.53, 3.56]),
    ]:
        for j, u in enumerate(beats):
            a = trim(kit.hit("kick", 0.77, r)[:10270], 0.0006, 0.092)
            note(drums, a, at(i, u), -19.87 if i == 59 else -20.61)
        if i in (55, 59, 79):
            for k, d, g, p in [
                ("clap_dry", 0.005, -27.18, -0.27),
                ("clap_group", 0.018, -29.71, 0.16),
                ("rim", 0.001, -30.34, 0.31),
            ]:
                a = trim(kit.hit(k, 0.8, r)[:9430], 0.001, 0.14)
                note(drums, a, at(i, 3) + d, g, p)
    for i, items in [
        (47, [(2.58, 35, 0.39)]),
        (55, [(2.51, 45, 0.46), (3.49, 37, 0.43)]),
        (59, [(1.42, 33, 0.47), (2.06, 45, 0.34), (2.54, 40, 0.37), (3.06, 36, 0.36), (3.5, 34, 0.48)]),
        (63, [(3.54, 34, 0.37)]),
        (79, [(2.48, 45, 0.36), (3.03, 44, 0.42), (3.56, 40, 0.44)]),
        (87, [(2.99, 46, 0.37), (3.54, 34, 0.43)]),
    ]:
        for n, (u, p, d) in enumerate(items):
            a, pre = keys.note("bass_electric", p, d * Q, 0.75, n % 4)
            a = trim(a[: round((d * Q + 0.076) * SR)], 0.003, 0.073)
            note(bass, a, at(i, u) - pre, -21.57 if u > 2 else -20.61)
    for i, pts in [
        (55, [(2.56, 61, 0.53), (3.48, 64, 0.6)]),
        (59, [(1.53, 57, 0.71), (2.52, 52, 0.48), (3, 48, 0.34), (3.54, 46, 0.45)]),
        (79, [(2.23, 64, 0.72), (2.96, 68, 0.49), (3.56, 69, 0.47)]),
        (87, [(2.46, 64, 0.49), (3.05, 66, 0.66)]),
    ]:
        for n, (u, p, d) in enumerate(pts):
            for j in [0, 1]:
                raw = pick(p + j * 7, d * Q, r)
                a = np.tanh(4.1 * raw)
                note(lead, a, at(i, u) + j * 0.008, -27.62 - j * 3.39, -0.26 if n % 2 else 0.38)
    y = band(lead, 144, 5460)
    s.write("Pickup", y + 0.58 * room(y, 0.68, 0.87, 5220))
    s.write("Walk", fx(band(bass, 42, 3090), bell(241, -1.57), comp(-15, 2.14, 7, 74)))
    s.write("Steps", band(drums, 37, 9710))


if __name__ == "__main__":
    high()
    fill()
