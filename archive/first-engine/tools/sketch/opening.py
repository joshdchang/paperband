"""The sound before the first strum, built from the ending of the song."""

import numpy as np
import soundfile as sf
from scipy.interpolate import PchipInterpolator
from scipy.signal import resample_poly

from soundings import SR
from soundings.dsp import band, db, put, room, trim
from tools.tide.model import bell, fx, shelf

from .first_light import DEST, U
from .first_light_space import field, tape, target, unsteady
from .strum import FOLDER

PREFACE = round(6 * U * SR)
DROP = PREFACE / SR + tape(0)
SAMPLES = round(SR * (DROP + 1.4))
CLOCK = np.arange(SAMPLES) / SR


def vessel():
    return np.zeros((SAMPLES, 2), "f")


def curve(*points):
    t, v = zip(*points)
    return PchipInterpolator(t, v)(np.clip(CLOCK, t[0], t[-1])).astype("f")[:, None]


def shape(x, *points):
    return x * db(curve(*points))


def open_out(x, width):
    centre = x.mean(1)[:, None]
    return centre + width * (x - centre)


def read(p):
    x, s = sf.read(p, dtype="float32", frames=SAMPLES)
    assert s == SR
    return x


def wash(x, rt=3.8):
    return room(band(x, 182, 7000), rt, 1.16, 5920)


def past(name):
    x = vessel()
    put(x, read(DEST / "print" / "Tracks" / f"{name}.wav"), PREFACE / SR)
    mark = round((DROP - 0.038) * SR)
    x[:mark] = trim(x[:mark], 0, 0.037)
    x[mark:] = 0
    return x


def echo():
    # Let the little guitar answer print through one turn of the reel
    # before the band. Some direct string remains in the left channel.
    reply = read(FOLDER / "reply.wav")
    low = resample_poly(reply, 2, 1, axis=0)
    x = vessel()
    put(x, band(low, 155, 2630), -0.89, -2, -0.37)
    put(x, band(reply, 290, 2300), 0.29, -8, 0.46)
    x = unsteady(x, 709, 1.47)
    echo = wash(x, 4.43)
    tail = wash(echo[::-1].copy(), 3.94)[::-1].copy()
    x = target(0.33 * x + 1.8 * echo + 0.91 * tail, -30.2)
    x = shape(x, (0, -32), (1, -4.7), (2.27, 0), (3.75, -5), (5.27, -19), (7, -65))
    return x


def arcs():
    # The last suspension turns up through the note that the first
    # guitar will keep ringing. Each bow arrives on a separate breath.
    z = vessel()
    r = np.random.default_rng(384)
    for j, (movement, pan, vol) in enumerate(
        [
            ([(0.04, 64.91), (2.1, 65), (3.1, 65.06), (4.43, 64.99), (5.07, 65.09)], -0.27, -37),
            ([(0.23, 68.12), (1.6, 68.03), (2.95, 67.94), (3.37, 70), (4.46, 70.05), (5.5, 70.02)], 0.39, -37.8),
            (
                [
                    (3.57, 69.89),
                    (4.98, 70),
                    (5.31, 72.94),
                    (6.44, 73.04),
                    (6.9, 72.99),
                    (7.32, 72.01),
                    (7.8, 72.04),
                    (8.16, 73.02),
                    (9.25, 73.01),
                ],
                -0.34,
                -28.9,
            ),
            (
                [(5.06, 65.07), (6.26, 64.91), (6.63, 63.01), (7.93, 62.98), (8.58, 65.01), (9.41, 65.01)],
                0.37,
                -29.7,
            ),
            ([(6.52, 67.91), (7.9, 68), (8.29, 69.97), (9.12, 70.06)], 0.21, -34.7),
        ]
    ):
        ts, p = zip(*movement)
        t = CLOCK[(CLOCK >= ts[0]) & (CLOCK < ts[-1])]
        t0 = t - t[0]
        pitch = PchipInterpolator(ts, p)(t)
        for k in range(4):
            ph = r.uniform(0, 6.28)
            wander = 0.049 * np.sin(2 * np.pi * (t0 * r.uniform(4.21, 5.07) + 0.067 * np.cos(t0 * 2.1)) + ph)
            wander += r.normal(0, 0.035) + 0.026 * np.sin(3.1 * t0 + ph)
            phi = np.cumsum(2 * np.pi * 440 / SR * np.exp2((pitch + wander - 69) / 12))
            y = sum(
                v * np.sin(phi * h + r.uniform(-3, 3)) * (1 + 0.14 * np.sin(h * t0 * 2 + ph))
                for h, v in enumerate([1, 0.31, 0.157, 0.046, 0.026, 0.022, 0.009, 0.006], 1)
            )
            y = trim(y, min(len(y) / SR * 0.44, 1.12), min(0.88, len(y) / SR * 0.39))
            put(z, y, ts[0], vol - 4.1, pan + [-0.45, 0.41, -0.22, 0.26][k])
    z = fx(z, bell(1080, -1.9), shelf(2800, -2.4))
    return z + 0.97 * wash(z, 3.5)


def crest():
    # The swell is the first strum heard through the room backwards.
    # Only the reflections run in reverse. Keep the pick out of the tail.
    scene = vessel()
    for ix, (name, side) in enumerate([("neck", -0.63), ("answer", 0.67)]):
        g = read(FOLDER / (name + ".wav"))
        a = round(0.388 * SR)
        seed = trim(g[a : round(1.22 * SR)].copy(), 0.073, 0.4)
        for octave, gain, last in [(False, -22.4, 8.884), (True, -29.4, 8.69 - ix * 0.29)]:
            chord = vessel()
            put(chord, seed[::2].copy() if octave else seed)
            space = wash(chord, 4.72)
            v = unsteady(0.92 * space + 0.83 * wash(space, 3.74), 92 + ix, 0.72)
            v = v[: round(4.11 * SR)][::-1].copy()
            put(scene, target(trim(v, 1.2, 0.115), gain), last - len(v) / SR, 0, side if not octave else -side)
    return scene


def build():
    scene = {}
    radio = past("Radio")
    radio = band(radio, 193, 3420)
    radio = shape(
        radio, (2, -62), (2.63, -20), (3.38, -7.5), (4.89, -4.4), (6.1, -8.1), (7.48, -7), (8.52, -14), (8.85, -42)
    )
    wind = vessel()
    put(wind, band(resample_poly(field("wind"), 2, 1, axis=0), 230, 2490), -0.9)
    wind = target(wind, -55.8)
    wind = shape(wind, (0, -20), (1.6, -1.8), (3, -0.2), (5, -7), (8.3, -14), (8.83, -40))
    scene["Radio"] = radio + wind + echo()
    scene["Voices"] = shape(past("Voices"), (2, -20), (3.13, -4), (4.5, -1.5), (6.9, -3), (8.5, -12))
    scene["Electric"] = shape(past("Electric"), (2, -12), (3, -0.5), (4, 1.58), (7.8, 2.73), (8.7, -11))
    scene["Bass"] = shape(past("Bass"), (3, -8), (4.68, -4.8), (6.2, -3), (7.71, -0.7), (8.75, -3.8))
    scene["Drums"] = shape(past("Drums"), (3, -12), (6, -6), (8, -5))
    scene["Air"] = shape(past("Air"), (2, -13), (3.4, -3), (6.84, -1.1), (8.23, -0.3))
    scene["Strings"] = shape(
        past("Strings"), (2, -9), (3, -7), (4.51, -4.6), (6.15, -3.2), (7.4, -1.9), (8.58, -0.95)
    )
    scene["Reverse"] = shape(past("Reverse"), (3, -8), (6.72, -4.5), (8.74, -5))
    return scene, arcs(), crest()


def balance(source, top, turn, *, strings=0, rise=0, memory=0):
    take = {k: x.copy() for k, x in source.items()}
    take["Radio"] *= db(memory)
    take["Strings"] += top * db(strings)
    take["Reverse"] += turn * db(rise)
    width = curve((0, 0.24), (1.8, 0.4), (3.4, 0.79), (5.4, 0.95), (6.7, 0.91), (8.44, 1.31), (8.91, 1.1))
    top = curve((0, 0.035), (1.4, 0.16), (3.29, 0.35), (5.8, 0.41), (7, 0.46), (8.2, 0.86), (8.77, 0.99))
    # The centre comes forward first. The last rise comes mostly
    # from the high strings and the sides, then the note is let go.
    level = curve(
        (0, 0), (0.6, 0.56), (1.7, 0.93), (3.75, 1), (6.45, 0.97), (7.23, 0.93), (8.27, 1.03), (8.78, 1.16)
    )
    for k, x in take.items():
        if k in ("Air", "Strings", "Reverse"):
            end = curve((8.754, 1), (8.84, 0.71), (8.925, 0.12), (9.132, 0.04), (9.585, 0))
        else:
            end = curve((8.692, 1), (8.814, 0.63), (8.892, 0))
        dark = band(x, 33, 1970, 1)
        x = dark * (1 - top) + x * top
        x = open_out(x, width)
        take[k] = trim(x * level * end, 0.19, 0.16)
        # No pick from the original arrangement may leak across
        # the cut, even in stems whose final reflections carry on.
        take[k][round(DROP * SR) :] *= curve((DROP, 1), (DROP + 0.05, 0.3), (DROP + 0.2, 0))[round(DROP * SR) :]
    return take


def harmonic():
    # F is the high open course on the first grip. Sound its octave
    # early, catching the last whole step before the chord appears.
    start = round(5.53 * SR)
    t = CLOCK[start:]
    at = t - t[0]
    midi = curve(
        (5.4, 73.05),
        (6.33, 73.0),
        (6.81, 74.94),
        (7.7, 75.01),
        (7.89, 74.9),
        (8.39, 77.08),
        (8.76, 77.0),
        (9.52, 76.91),
    )[start:, 0]
    line = vessel()
    r = np.random.default_rng(821)
    # A moving node on a lightly touched string lets the odd partials
    # through only while the finger is moving.
    for q, pan in enumerate([-0.14, 0.71, -0.82]):
        w = r.uniform(-2, 2)
        p = midi + 0.037 * np.sin(w + at * 2.1) + (0.01 + 0.041 * np.sin(at * 2.63) ** 2) * np.sin(at * 29.6 + w)
        ph = np.cumsum(2 * np.pi * 440 / SR * np.exp2((p + q * 0.026 - 0.019 - 69) / 12))
        tone = sum(
            vol * np.sin(ph * h + r.uniform(-2.3, 2.3)) * (0.74 + 0.21 * np.sin(at * (h * 2.7) + w))
            for h, vol in enumerate([1, 0.188, 0.119, 0.027, 0.033, 0.012], 1)
        )
        put(line, trim(tone, 1.62, 1.12), t[0], -3 * q, pan)
    y = unsteady(line, 23, 0.32)
    x = target(0.55 * y + 1.38 * wash(y, 4.14), -26.3)
    return shape(
        x,
        (5.47, -40),
        (6.67, -15.1),
        (7.42, -8),
        (8.16, -1.7),
        (8.69, 0.7),
        (8.796, -0.6),
        (8.95, -18),
        (9.42, -45),
        (10, -80),
    )


def takeoff(source, z, turn, *, shine=0, alt=0):
    # Lead with an echo of the ending. Pull in the middle, then lean
    # forward only once, well into the fourth bar.
    z = shape(
        z,
        (0, -1.6),
        (2.6, -2.6),
        (4.42, -5.8),
        (5.38, -8),
        (5.92, -10),
        (6.58, -7.5),
        (7.41, -4),
        (8.39, -4.7),
        (8.91, -4),
    )
    turn = shape(turn, (6, -3.7), (7.83, -2.2), (8.4, -1.8), (8.89, 1.3))
    scene = balance(source, z, turn, memory=1.4)
    scene["Radio"] = fx(scene["Radio"], bell(1830, -1.15), shelf(3000, -3.1))
    scene["Electric"] += harmonic() * db(shine)
    scene["Reverse"] *= curve((0, 0.6), (7, 0.64), (8, 0.84), (8.89, 0.91))
    for k, y in scene.items():
        if k not in ("Bass", "Drums"):
            y = fx(y, bell(552, -1.3, 0.87), shelf(2490, -1.7))
            y = unsteady(y, 638, 0.3 + alt * 0.33)
        scene[k] = shape(
            y,
            (0, -5.7),
            (1.12, -2.3),
            (2.29, -1.35),
            (4.85, -1.5),
            (5.78, -2.56),
            (6.45, -1.63),
            (7.73, -0.2),
            (8.52, 0.12),
            (8.89, 1.67),
        )
    return scene


# One more measure of air precedes the moving guitar reflection.
PORCH = round(6 * U * SR)
LEAD = PREFACE + PORCH
LANDING = LEAD / SR + tape(0)
OPEN_SIZE = SAMPLES + PORCH


def air():
    # A far line of little whistles. Each one comes and goes
    # independently of the metre and lives well out to the sides.
    rng = np.random.default_rng(39829)
    x = np.zeros((OPEN_SIZE, 2), "f")
    for i in range(26):
        n = int(SR * rng.uniform(0.65, 3.95))
        t = np.arange(n) / SR
        carrier = rng.normal(4425, 130) if i % 4 else rng.normal(3305, 116)
        p = carrier + rng.uniform(9, 53) * np.sin(2 * np.pi * t * rng.uniform(0.59, 2.2) + i)
        mod = 2 * np.pi * t * rng.uniform(16, 34) + 0.67 * np.sin(t * rng.uniform(11, 23))
        a = (0.64 + 0.34 * np.cos(mod)) * (0.65 + 0.32 * np.cos(t * rng.uniform(3, 11)))
        w = a * np.sin(np.cumsum(2 * np.pi * p / SR))
        put(
            x,
            trim(w, 0.23, 0.42),
            rng.uniform(-1.08, 9.53),
            rng.uniform(-11, -3),
            rng.uniform(0.41, 0.97) * (-1 if i % 2 else 1),
        )
    y = vessel()
    # Scatter the transients in the field recording while preserving
    # the colour and the stereo position of the two microphones.
    shore = field("wind")
    phase = np.exp(2j * np.pi * rng.random(len(shore) // 2 + 1))
    steady = np.fft.irfft(np.fft.rfft(shore, axis=0) * phase[:, None], n=len(shore), axis=0)
    floor = band(steady, 240, 2890)
    put(y, trim(floor, 0.77, 1.79), -0.18)
    put(y, trim(floor[::-1], 1.46, 1.82), 4.28)
    bed = np.zeros_like(x)
    put(bed, target(y, -54.1))
    bed += target(x, -57.9)
    # The high air falls away in the foreground. Keep a soft edge
    # on both transitions to avoid the impression of a drum pickup.
    return trim(bed, 0.53, 4.76)


def touch(note, seconds, rng, force):
    # A thumb excites the lower strings and a lightly stopped node on
    # the upper course. Two planes of motion beat against each other.
    t = np.arange(round(seconds * SR)) / SR
    f = 440 * 2 ** ((note - 69) / 12)
    high = note >= 70
    slip = 0.0073 * np.exp(-t / 0.018) + 0.00091 * np.sin(t * 10 + rng.random() * 6.1)
    phase = np.cumsum(2 * np.pi * f / SR * (1 + slip))
    y = np.zeros_like(t)
    for j, amt in enumerate(
        (
            [1, 0.156, 0.069, 0.023, 0.017, 0.006]
            if high
            else [1, 0.47, 0.24, 0.135, 0.088, 0.044, 0.022, 0.014, 0.006]
        ),
        1,
    ):
        a = rng.uniform(-np.pi, np.pi)
        stiff = 1 + (j * j - 1) * (0.000029 if high else 0.000061)
        k = j * stiff * phase
        fall = (1.43 if high else 1.97) + 0.52 * (j - 1) ** 1.53
        y += amt * (
            np.cos(k + a) * np.exp(-t * fall) + 0.23 * np.cos(1.00145 * k + a + 0.72) * np.exp(-t * fall * 0.59)
        )
    y = trim(y, 0.0058 if high else 0.0085, 0.38)
    # A little soundboard underneath the soft release of the string.
    tap = sum(
        np.sin(t * 2 * np.pi * f0) * np.exp(-t * decay)
        for f0, decay in [(119, 57), (216, 78), (394, 114), (712, 172)]
    )
    y += 0.073 * trim(tap, 0.0027, 0.03)
    return force * np.tanh(y * 1.25).astype("f")


def chime():
    # Db6, then Bb minor. Let each hand finish at its own pace.
    rng = np.random.default_rng(1408)
    z = np.zeros((OPEN_SIZE, 2), "f")
    for t, n, v, pan in [
        (2.453, 49, 0.55, -0.13),
        (2.491, 56, 0.5, -0.03),
        (2.523, 65, 0.32, 0.15),
        (2.559, 80, 0.34, 0.29),
        (2.756, 77, 0.44, 0.08),
        (4.596, 46, 0.46, -0.15),
        (4.652, 61, 0.31, 0.16),
        (4.69, 73, 0.43, 0.03),
        (5.247, 70, 0.28, -0.31),
        (6.348, 68, 0.19, -0.35),
        (6.766, 54, 0.29, -0.31),
        (6.828, 65, 0.18, 0.11),
        (6.924, 77, 0.23, 0.13),
    ]:
        put(z, touch(n, 3.52, rng, v), t, 0, pan)
    z = unsteady(z, 131, 0.69)
    z = fx(z, bell(794, -1.4), shelf(2180, -3.1))
    ref = np.zeros_like(z)
    put(ref, z[:, ::-1], 0.037, -12, -0.61)
    put(ref, z, 0.092, -15, 0.67)
    put(ref, z[:, ::-1], 0.387, -19, 0.38)
    y = z + ref + 1.29 * wash(z + ref, 3.53)
    return target(trim(y, 0.12, 3.52), -25.9)


def prologue(scene, *, level=0, distance=0, insects=0):
    # Narrow and very far away until the first real string.
    x = {k: np.pad(y, ((PORCH, 0), (0, 0))) for k, y in scene.items()}
    t = np.arange(OPEN_SIZE) / SR
    g = PchipInterpolator(
        [0, 2.36, 3.85, 5.3, 6.4, 8.1, 10.08, 11.3, 12.8], [-5, -7, -6, -3, -1.8, -1, 0, 0.2, 0]
    )(t)
    for k in x:
        x[k] *= db(g + distance * np.minimum(1, np.maximum(0, (9 - t) / 3)))[:, None].astype("f")
    # The reflected high note is already present when the air opens up.
    wet = wash(x["Radio"][::-1].copy(), 4.56)[::-1].copy()
    x["Air"] += trim(target(wet, -36.3), 2.38, 6.14)
    x["Radio"] += air() * db(insects)
    x["High"] = chime() * db(level)
    return x


def play():
    scene = takeoff(*build(), shine=3.34, alt=0.59)
    return prologue(scene, level=-0.7, distance=-0.8, insects=0.3)
