"""Close microphone, stacked unisons, delayed answers and a moving room."""

from .score import SR, at, BEAT, DIR, N, LAB
from .sing import path, performance, D
from .words import lead
from .voices import supporting
from soundings.dsp import band, room, db, put, rms
from tools.tide.model import fx, bell, shelf
import numpy as np
from scipy.ndimage import gaussian_filter1d as smooth
from scipy.signal import oaconvolve
import soundfile as sf


def reflections(seed, seconds, edges):
    r = np.random.default_rng(seed)
    t = np.arange(round(seconds * SR)) / SR
    d = t - 0.035
    w = np.exp(-6.83 * d / seconds) * np.clip(d / 0.029, 0, 1)
    h = band((r.standard_normal(len(t)) * w).astype("f"), *edges)
    h /= np.linalg.norm(h)
    for dt, v in [
        (0.027, 0.24),
        (0.047, 0.25),
        (0.087, -0.2),
        (0.129, 0.177),
        (0.187, 0.167),
    ]:
        h[round((dt + r.uniform(-0.006, 0.006)) * SR)] += v
    return h


def blank():
    return np.zeros((N, 2), "f")


def flutter(x, midi, r, depth):
    f = 440 * np.exp2((midi - 69) / 12)
    time = np.arange(len(x)) / SR / D
    rate = f * (1 + smooth(r.normal(0, 0.11, len(f)), 1.9))
    ph = np.pi / SR * np.cumsum(np.interp(time, np.arange(len(rate)), rate))
    texture = np.interp(
        time,
        np.arange(len(rate)),
        np.clip(0.88 + smooth(r.normal(0, 0.65, len(rate)), 1.5), 0.21, 1.66),
    )
    return x * (1 + depth * texture * np.sin(ph + r.uniform(-3, 3)))


def level(x):
    return np.percentile(
        np.sqrt(np.mean(np.pad(x, (0, -len(x) % 960)).reshape(-1, 960) ** 2, axis=1)),
        82,
    )


def envelope(x, rate, n):
    size = round(SR / rate)
    raw = np.mean(np.pad(x, (0, -len(x) % size)).reshape(-1, size) ** 2, axis=1)
    return np.sqrt(smooth(raw, n))


def tone(row, r, support=False):
    path1 = path(row)
    take = np.load(path1)
    start = int(take["i"]) / SR
    midi = take["midi"]
    x = take["x"].copy()
    phrase = row.name
    # Place the upper consonants a little closer to the mic. Shorten a few stops where
    # the following syllable is the point of the line.
    a, p, d, _, _ = performance(
        row, 8020 + sum((i + 1) * ord(c) for i, c in enumerate(phrase))
    )
    consonants = {
        "p",
        "t",
        "k",
        "g",
        "d",
        "b",
        "s",
        "z",
        "ch",
        "jh",
        "v",
        "th",
        "f",
        "sh",
        "hh",
    }
    movement = np.repeat(
        [
            1.53
            if ph in consonants
            else 1.27
            if ph == "AP"
            else 1.14
            if ph == "r"
            else 1
            for ph in p
        ],
        d,
    )
    t = np.arange(len(x)) / SR
    x *= np.interp(t / D - 0.5, np.arange(len(movement)), smooth(movement, 1.0))
    verse = phrase[0] in "vf" or phrase in ("za", "zf", "m1", "m2", "m3", "m7")
    airy = row.mode in ("head", "haze")
    x = band(x, 125 if not support else 173, 14951)
    # Gentle saturation of the chest register, breath noise follows the vowel.
    x = flutter(
        x,
        midi,
        r,
        0.056 if airy else 0.17 if verse else 0.293 if row.mode == "call" else 0.172,
    )
    x /= level(x)
    x += 0.101 * band(np.tanh(1.72 * x), 843, 4320)
    breath = band(r.standard_normal(len(x), dtype="f"), 3913, 13762)
    s = envelope(band(x, 92, 1350), 200, 1.78)
    x += (
        breath
        * np.interp(t * 200, np.arange(len(s)), s)
        * (0.042 if support else 0.053 if airy else 0.054)
    )
    x = 1.42 * np.tanh(0.655 * x)
    x = fx(
        x.astype("f"),
        bell(325, 0.84, 0.91),
        bell(734, -1.61, 0.88),
        bell(1323, 0.84),
        bell(2395, -1.87, 0.84),
        shelf(4050, 2.54 if support else 4.27),
        shelf(7921, 1.65),
    )
    # Tame sibilants only where the singer is already bright.
    loud = envelope(x, 200, 2)
    air = envelope(band(x, 5834, 14500), 200, 1.23)
    reduction = np.clip((air / (0.036 + loud) - 0.33) * 1.36, 0, 0.60)
    x -= band(x, 5630, 16411) * np.interp(t * 200, np.arange(len(loud)), reduction)
    # Word-level rides. Flick the end of the arch back into the room.
    velocity = {
        "v1": [0.93, 0.61, 0.64, 1, 0.72, 1.19, 0.72, 1.08],
        "v2": [1.28, 0.74, 1.19, 0.85, 0.87, 0.6, 1.08],
        "v3": [0.66, 0.71, 1.11, 0.77, 0.72, 0.85, 1.31, 0.873],
        "v4": [0.8, 0.71, 1.28, 0.68, 0.91, 1.12],
        "v5": [0.56, 1.35, 0.62, 1, 0.78],
        "v6": [0.77, 1.17, 0.79, 1.39],
        "f1": [0.78, 1.27, 0.51, 1.23, 0.77, 0.71, 0.82, 1.21],
        "f4": [0.63, 1.29, 0.71, 1.13, 0.66, 1.224],
    }
    rhy = {
        "a": [0.77, 0.74, 1.12, 0.78, 0.87, 0.73, 1.2, 0.73, 0.91],
        "b": [0.59, 1.24, 0.81, 1.13],
        "c": [0.69, 0.87, 0.95, 1.14, 0.87, 1.17],
        "d": [0.71, 0.64, 1.1, 0.83, 1.16, 1.19],
    }
    base = phrase[1:] if phrase[0] in ("e", "u", "d") else phrase
    if base[0] in "jk" or base == "zd":
        sel = rhy[base[-1]]
    else:
        sel = velocity.get(base)
    if sel is not None:
        xx = []
        yy = []
        for j, v in enumerate(sel):
            origin = at(row.start + row.hits[j]) - start
            end = at(row.start + row.hits[j + 1]) - start
            xx.extend([origin - 0.046, end - 0.126])
            yy.extend([v, v * 0.94])
        x *= np.interp(t, xx, yy)
    x *= np.interp(
        t + start - row.end,
        [-0.56, -0.36, -0.146, 0.019, 0.138],
        [1, 0.94, 0.76, 0.56, 0.0],
    )
    x = x / max(0.013, level(x))
    return start, x


def room_bus(song, rng):
    out = blank()
    for k in range(2):
        ir = reflections(
            int(rng.integers(220000)), 1.69 if not k else 1.88, [201, 6790]
        )
        out[:, k] = oaconvolve(song[:, k], ir.astype("f"))[:N]
    return out


def render():
    singer, shadow, stack, early, throws, spread = [blank() for i in range(6)]
    g = np.random.default_rng(882)
    keys = {
        "v1": -20.36,
        "v2": -21.54,
        "v3": -19.86,
        "v4": -20.96,
        "v5": -20.88,
        "v6": -18.36,
        "f1": -20.04,
        "f2": -20.69,
        "f3": -18.94,
        "f4": -19.93,
        "f5": -20.06,
        "f6": -18.66,
        "ja": -16.54,
        "jb": -16.79,
        "jc": -17.03,
        "jd": -16.37,
        "ka": -16.49,
        "kb": -16.39,
        "kc": -17.08,
        "kd": -16.74,
        "m1": -21.67,
        "m2": -21.13,
        "m3": -19.72,
        "m4": -18.66,
        "m5": -17.75,
        "m6": -16.18,
        "m7": -19.44,
        "za": -19.24,
        "zb": -16.33,
        "zc": -16.25,
        "zd": -16.29,
        "ze": -17.34,
        "zf": -21.33,
    }
    for phrase in lead():
        a, x = tone(phrase, g)
        k = phrase.name
        y = x * db(keys[k])
        put(singer, y, a)
        put(early, y, a, -2 if k[0] in "vfm" else -1)
        t = a + np.arange(len(y)) / SR
        mm = np.interp(
            t - phrase.end,
            [-1.05, -0.568, -0.403, -0.164, -0.015],
            [-49, -13, -2, 1.65, -4.4],
        )
        # Syllables on the far shore. Delay only line endings.
        send = (
            y
            * db(mm)
            * (
                0.425
                if k
                not in [
                    "v2",
                    "f4",
                    "jb",
                    "kb",
                    "m1",
                    "m2",
                    "jd",
                    "m6",
                    "zd",
                    "zb",
                    "zf",
                ]
                else 1.0
            )
        )
        for wait, strength, pan in [
            (0.757, -10.8, -0.71),
            (1.503, -15.4, 0.62),
            (2.25, -22.6, -0.52),
        ]:
            put(throws, send, a + BEAT * wait, strength, pan)
        if k in [
            "v1",
            "v3",
            "v4",
            "f1",
            "f3",
            "f4",
            "m3",
            "m5",
            "kd",
            "zd",
            "zc",
            "ze",
        ]:
            z = band(y, 224, 6497)
            for delay, pan in [
                (g.uniform(0.017, 0.024), 0.54),
                (g.uniform(0.031, 0.042), -0.58),
            ]:
                index = np.arange(len(z))
                w = np.interp(
                    index + 0.00065 * SR * np.sin(index / SR * 7.27 + pan), index, z
                )
                put(spread, w, a + delay, -18.91, pan)
    for phrase in supporting():
        t, x = tone(phrase, g, True)
        k = phrase.name
        if k[0] in "deu":
            original = k[1:]
            bal = (
                -12.64
                if original[0] == "j"
                else -13.5
                if original[0] in "vf"
                else -15.46
                if original in ("za", "m7")
                else -11.0
            )
            if k[0] == "e":
                bal -= 1.56
            if k[0] == "u":
                bal -= 1.1
            vol = keys[original] + bal
            pan = {"d": 0.602, "e": -0.68, "u": -0.19}[k[0]]
            put(shadow, x, t + g.uniform(-0.004, 0.008), vol, pan)
        else:
            vol = (
                -33.56
                if k[-1] == "p"
                else -29.7
                if k[-1] == "c"
                else -28.41
                if k.startswith("h")
                else -34.0
            )
            put(stack, x, t, vol, -0.58 if k[-1] in "ct" else 0.49)
            put(
                stack,
                band(x, 265, 4725),
                t + 0.037,
                vol - 6.533,
                0.78 if k[-1] in "ct" else -0.74,
            )
    z = room_bus(early + 0.57 * stack + 0.77 * shadow, g)
    tail = band(throws, 337, 4830)
    space = (
        z * 0.42
        + tail * 0.799
        + room(
            tail * 0.845 + early * 0.39 + stack * 0.893 + shadow * 0.58,
            3.27,
            1.61,
            5640,
        )
        * 0.94
    )
    space = fx(band(space, 210, 8790), bell(906, -1.6), shelf(3745, -0.51))
    return {"sing": singer, "double": shadow + spread, "stack": stack, "space": space}


if __name__ == "__main__":
    stems = render()
    for k, w in stems.items():
        print(k, np.max(abs(w)), 20 * np.log10(rms(w)))
        np.save(DIR / (k + ".npy"), w.astype("f"))
    all = sum(stems.values())
    sf.write(LAB / "stage.wav", all, SR, "FLOAT")
