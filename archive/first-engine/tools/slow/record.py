"""An open-tuned trio, a high response, and the same physical space for both."""

import numpy as np
from scipy import ndimage
import soundfile as sf
from soundings import profile
from soundings.dsp import limit, spread, room, db, band, put, trim
from tools.tide.model import bell, shelf, comp, fx, level
from .revise import revise as book
from .score import SR, N, at, DIR

ROWS, TEXT = book()


def read(k):
    x = np.load(DIR / (k + ".npy"))
    assert len(x) == N and np.isfinite(x).all()
    return x


def blank():
    return np.zeros((N, 2), "f")


def sec(a, b):
    return slice(round(SR * a), round(SR * b))


def part(a, b):
    return sec(at(a * 4), at(b * 4))


def gain(z, target, r=(49, 55)):
    return z * db(target - level(z[part(*r)]))


def ride(x, pairs):
    pos = np.array([at(4 * a) * SR for a, b in pairs])
    assert np.all(np.diff(pos) > 0)
    x *= db(np.interp(np.arange(len(x), dtype="f"), pos, [b for a, b in pairs])).astype(
        "f"
    )[:, None]
    return x


def vel(x, dt):
    return np.sqrt(
        np.maximum(ndimage.uniform_filter1d(x.astype("d") ** 2, round(dt * SR)), 1e-10)
    ).astype("f")


def widen(x, a=0.008, b=0.014):
    # Differential delays drift together on the order of a few cents.
    t = np.arange(0, len(x) + 320, 320) / SR
    out = blank()
    for s, d in enumerate((a, b)):
        offset = SR * (
            d
            + 0.00162 * np.sin(2 * np.pi * t * (0.273 + 0.021 * s) + s * 3.04)
            + 0.00086 * np.sin(2 * np.pi * t * 0.613 + s * 2.71)
        )
        ix = np.arange(len(x)) - np.interp(np.arange(len(x)), t * SR, offset)
        out[:, s] = np.interp(ix, np.arange(len(x)), x)
    return out


def bandmix():
    # Frozen broad tone calibration. This is an EQ, independent of any audio file.
    g = profile.apply(
        spread(read("guitar-steel"), 1.18),
        [
            -5,
            -2,
            0.4,
            1.1,
            -0.38,
            -1.51,
            -1.12,
            0.48,
            2.36,
            3.18,
            3.3,
            1.71,
            0.47,
            -0.78,
            -1.8,
            -2.88,
            -4,
            -4,
        ],
    )
    g = fx(g, comp(-21, 1.75, 46, 131), bell(290, -0.95), shelf(2900, -0.4))
    g = gain(g, -19.36, (8, 15))
    ride(
        g,
        [
            (0, -1),
            (1, 0.88),
            (2, -0.14),
            (3.7, -0.46),
            (5.6, 0.33),
            (7.9, -0.45),
            (9, 0.09),
            (10, -0.71),
            (12, 0.14),
            (15, 0.12),
            (16, 0.81),
            (19, -0.24),
            (20, -0.68),
            (22, -0.29),
            (25, -1.03),
            (27, 0.36),
            (28, -0.43),
            (29, -0.75),
            (32, -1.12),
            (35, -0.86),
            (36, 0.04),
            (39, -0.29),
            (40, -1.7),
            (42, -1.03),
            (46, -0.02),
            (47, 0.35),
            (48, -0.96),
            (49, -0.22),
            (51, -0.79),
            (54, -0.58),
            (56, 0.04),
            (58, -0.33),
            (60, 0.12),
        ],
    )
    high = fx(
        band(read("guitar-second"), 173, 12500), bell(1108, -1.18), shelf(4854, -1.91)
    )
    high = spread(high, 1.27) * db(-15.91)
    ride(
        high,
        [
            (0, 0.5),
            (1, 2.5),
            (4, 0.03),
            (8, -1),
            (15, 0.46),
            (18, 2.37),
            (20, 0),
            (28, 1.27),
            (31, 3.48),
            (37, 2.86),
            (41, -2.1),
            (45, 1.61),
            (48, -4.3),
            (49, 3.49),
            (53, 3.75),
            (56, 4.34),
            (59, -1.67),
        ],
    )
    d = gain(
        fx(
            read("pocket-drums"),
            bell(103, 1.21),
            bell(2600, -1.36),
            comp(-26, 1.61, 17, 100),
        ),
        -19.27,
    )
    b = gain(fx(read("pocket-bass"), comp(-21, 1.61, 23, 206), bell(105, 0.54)), -19.76)
    b *= 1 + 0.045 * np.tanh(b * 3)
    p = gain(read("pocket-percussion"), -40.46)
    ride(
        d,
        [
            (0, -1.36),
            (27, -0.51),
            (29, 0.22),
            (30, -0.41),
            (34, 0.25),
            (46, -0.52),
            (48, 0.45),
            (51, -0.12),
            (56, 0.03),
        ],
    )
    # Reverse the open string's own room and repeat its decay across the edit.
    sheen = blank()
    for where, wanted, dbv in [
        (0, 0, -12.5),
        (7.1, 9, -16.31),
        (15.43, 16, -13.5),
        (26.76, 29, -15),
        (34.86, 36, -14),
        (39, 40, -16.21),
        (44, 46, -12.18),
        (47, 49, -17),
        (55.01, 56, -13),
        (60.33, 61, -15),
    ]:
        y = np.zeros((round(SR * 3.87), 2), "f")
        v = g[sec(at(wanted * 4), at(wanted * 4) + 1.18)]
        put(y, trim(v.copy(), 0.06, 0.37))
        fog = room(band(y, 211, 3381), 3.39, 1.57, 4571)
        if where:
            put(
                sheen,
                trim(fog[::-1].copy(), 0.141, 0.21),
                at(wanted * 4) - len(fog) / SR + 0.095,
                dbv,
            )
        put(sheen, fog, at(wanted * 4) + 0.051, dbv + 1.12)
    # A common space for long unmuted notes and wood.
    wet = room(band(g + 0.49 * high + 0.31 * d, 170, 6570), 1.43, 1.34, 5690)
    put(sheen, wet, 0.023, -11.78)
    return {
        "Open D": g,
        "Second guitar": high,
        "Bass": b,
        "Foot": d,
        "Surface": p,
        "Guitar room": sheen,
    }


def stack():
    v = read("alt-voice")
    twin = read("take-twin")
    third = read("take-wing")
    centre = np.zeros(N, "f")
    pair = blank()
    harm = blank()
    throws = blank()
    for i, row in enumerate(ROWS):
        lo = at(row[0].q)
        hi = at(row[-1].end)
        j = sec(lo - 0.607, hi + 0.232)
        rel = np.arange(len(v[j]), dtype="f") / SR - 0.607
        other = i in (7, 8, 9, 10, 19, 20, 21, 22, 31, 32, 33)
        refrain = i in (3, 4, 5, 6, 15, 16, 17, 18, 27, 28, 29, 30)
        close = i in (0, 1, 2, 11, 12, 13, 14, 23, 26, 34)
        pocket = at(row[-1].q) - lo
        env = np.interp(
            rel,
            [
                -0.56,
                -0.33,
                -0.2,
                -0.135,
                -0.03,
                0.15,
                min(0.45, hi - lo - 0.48),
                hi - lo - 0.36,
                hi - lo - 0.09,
                hi - lo + 0.13,
            ],
            [0.01, 0.58, 0.5, 0.6, 0.84, 1, 1, 0.95, 0.71, 0.22],
        )
        # A slightly quicker release on the second pass leaves an answer.
        aim = -17.91 if close else -16.4 if refrain else -19.7 if other else -16.71
        aim += {
            0: -0.27,
            2: -0.34,
            3: -0.34,
            4: -0.08,
            6: -0.18,
            13: 0.45,
            14: -1.63,
            15: 0.48,
            16: 0.38,
            17: 0.46,
            19: 0.23,
            23: -0.78,
            24: 0.21,
            25: 0.68,
            26: -2.97,
            27: -0.73,
            28: 0.87,
            29: 1.11,
            30: 0.12,
            31: 1.03,
            33: 0.58,
            34: -2.1,
        }.get(i, 0)

        def balance(x):
            y = x[j].copy()
            amp = np.percentile(vel(y, 0.135), 79)
            if amp < 0.0001:
                return np.zeros_like(y)
            return y * (db(aim) * 0.73 / amp) * env

        lead = balance(v)
        centre[j] += lead
        dbl = balance(twin)
        h = balance(third)
        swell = np.interp(
            rel - pocket,
            [-0.48, -0.131, 0.032, 0.189, 0.55, 0.85],
            [0.04, 0.13, 0.6, 0.96, 1, 0.7],
        )
        if other:
            swell = np.ones_like(rel)
        unison = dbl * (0.27 + swell * 0.73)
        put(
            pair,
            unison,
            lo - 0.607 + 0.009,
            -8.61 if other else -9.65 if i >= 15 else -13.4,
            -0.82 if i % 2 else 0.79,
        )
        put(
            harm,
            h * swell,
            lo - 0.607 + 0.027,
            -12.4 if other else -6.1 if i in (15, 17, 25, 28, 29, 30) else -7.8,
            0.84 if i % 2 else -0.77,
        )
        if refrain or i in (2, 13, 14, 21, 22, 23, 24, 25, 26, 34):
            send = lead * np.interp(
                rel - pocket, [-0.05, 0.05, 0.31, 0.78], [0, 0.5, 1, 0.68]
            )
            put(
                throws,
                send,
                lo - 0.607 + 0.424,
                -17.6 if i != 26 else -26,
                0.51 if i % 2 else -0.65,
            )
            put(
                throws,
                send,
                lo - 0.607 + 0.87,
                -22.6 if i != 26 else -32,
                -0.6 if i % 2 else 0.61,
            )
    centre = band(centre, 90, 13900)
    ess = vel(band(centre, 5220, 12300), 0.013)
    centre *= db(-np.clip((20 * np.log10(ess + 1e-6) + 32) * 0.52, 0, 5.45))
    y = np.column_stack([centre, centre])
    y = profile.apply(
        y,
        [
            -5,
            -4,
            -3,
            -3,
            -2.9,
            -0.96,
            0.47,
            1.27,
            0.89,
            0.29,
            -0.13,
            -1.34,
            -1.65,
            -0.59,
            1.2,
            1.3,
            0.43,
            -1.22,
        ],
    )
    y = fx(
        y,
        comp(-21, 2.27, 16, 107),
        comp(-16, 1.53, 4, 51),
        bell(203, 1.33),
        shelf(4183, -0.61),
    )
    y = 0.94 * y + 0.095 * np.tanh(3.14 * y)
    # Tiny amplitude flutter on vowels, with an independent drifting reflection.
    y = gain(y, -18.21, (28, 35))
    wide = widen(y[:, 0], 0.009, 0.019)
    early = room(band(y, 182, 7080), 0.63, 1.05, 5350)
    spreader = blank()
    put(spreader, wide, 0, -9.6)
    put(spreader, early, 0.023, -10.44)
    ride(
        spreader,
        [
            (0, -2),
            (4, -1.32),
            (8, 0.29),
            (9, 2.1),
            (14, 1.66),
            (16, 3),
            (19, 2.14),
            (20, -1.41),
            (27, -1),
            (29, 1.7),
            (37, 3.16),
            (40, -2.45),
            (45, 0.7),
            (46, -1.18),
            (47, -4),
            (49, 2.43),
            (56, 2.65),
            (59, -2),
        ],
    )
    pair = band(pair, 173, 6400)
    harm = band(harm, 158, 6900)
    throws = band(throws, 287, 3420)
    hall = room(
        band(y + 0.65 * pair + harm + throws * 0.76, 240, 6900), 2.75, 1.41, 5350
    )
    tail = blank()
    put(tail, hall, 0.049, -7.25)
    put(tail, room(band(pair + harm, 260, 6410), 3.51, 1.86, 4270), 0.011, -3.4)
    put(tail, throws, 0, -1.01)
    duck = np.clip((vel(y[:, 0], 0.113) - 0.008) * 10, 0, 1)
    tail *= db(-2.8 * ndimage.uniform_filter1d(duck, round(0.155 * SR)))[:, None]
    ride(
        tail,
        [
            (0, -1.81),
            (5, -0.61),
            (7, 0.27),
            (10, 0.4),
            (13, 0.51),
            (16, 2.96),
            (18, 2.85),
            (21, -1.19),
            (26, -0.73),
            (29, 0.26),
            (35, 0.43),
            (36, 2.4),
            (40, -1.71),
            (45, 1.29),
            (46, -2),
            (47, -6.4),
            (48, -1.2),
            (50, 0.46),
            (55, 0.57),
            (56, 3.33),
            (59, 0.31),
            (61, 2.66),
        ],
    )
    return {
        "Singer": y,
        "Reflection": spreader,
        "Doubles": pair,
        "High part": harm,
        "Vocal room": tail,
    }


def master(x, goal=-14.5):
    x = band(x, 27, 17500)
    x *= db(goal - level(x))
    x = fx(
        x,
        bell(284, -0.42),
        bell(1430, -0.54),
        shelf(8500, 0.4),
        comp(-15, 1.42, 35, 155),
    )
    x = 1.37 * np.tanh(x / 1.37)
    x *= db(goal - level(x))
    return limit(trim(x, 0.056, 1.18), -1.59, 0.006, 0.094)


def output():
    a = bandmix()
    s = stack()
    for k, x in (a | s).items():
        np.save(DIR / ("mix-" + k + ".npy"), x)
        print(
            k,
            *[
                round(float(level(x[part(i, j)])), 1)
                for i, j in [(2, 8), (8, 16), (28, 35), (49, 55)]
            ],
            flush=True,
        )
    b = sum(a.values())
    v = sum(s.values())
    m = master(b + v)
    sf.write(DIR / "First.wav", m, SR, "PCM_24")


if __name__ == "__main__":
    output()
