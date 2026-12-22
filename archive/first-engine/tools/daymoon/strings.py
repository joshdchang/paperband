"""A phase-continuous bank of steel string modes. Learn how each mode
fades from single notes, never mix the recorded pick or fret noise in."""

import json
from functools import lru_cache

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d
from scipy.signal import resample_poly

from soundings import ASSETS, SR
from soundings.dsp import band, put, room, spread, trim
from tools.halflight.desk import Reel, ease, note
from tools.halflight.noon import s as first
from tools.tide.model import bell, comp, fx, hz, shelf

s = Reel("water", 72, 123, 0.33, 1.25)
s.at = first.at
s.seconds = first.seconds
AR = 24000
ROOT = ASSETS / "acoustic"
CENTS = json.loads((ROOT / "cents.json").read_text())
START = (40, 45, 50, 55, 59, 64)
TOP = (44, 50, 55, 60, 66, 74)
STIFF = (0.000101, 0.000062, 0.000041, 0.000033, 0.000022, 0.000018)


@lru_cache(maxsize=90)
def measure(j, p, layer):
    key = f"{j}{layer}_{min(TOP[j], max(START[j], p))}"
    # A window just over four string cycles isolates the partials. At a
    # repeated touch the phase of the new note is independent of this data.
    a, sr = sf.read(ROOT / (key + ".ogg"), frames=SR * 5, dtype="float32")
    assert sr == SR
    f = hz(int(key.split("_")[1]) + CENTS[key] / 100)
    a = a[np.argmax(np.abs(a) > 0.083 * np.max(np.abs(a))) :]
    width = round(max(0.029, 4.5 / f) * SR) // 2
    w = np.hanning(width * 2).astype("f")
    t = np.arange(0.0025, min(4.71, len(a) / SR - 0.04), 0.008)
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(a, (width, width)), 2 * width)[
        (t * SR).astype(int)
    ]
    spectrum = abs(np.fft.rfft(w * frames, n=4096, axis=1))
    k = np.arange(1, min(56, int(9850 / hz(p)) + 1))
    idx = np.round(k * f * 4096 / SR * np.sqrt(1 + STIFF[j] * (k * k - 1))).astype(int)
    energy = np.max(spectrum[:, idx[:, None] + np.arange(-2, 3)], axis=2)
    energy = gaussian_filter1d(energy, 1.22, axis=0)
    # Keep the relative strength of the overtones, leave the noisy floor.
    energy = np.maximum(0, energy / np.max(energy[:24]) - 0.0013)
    return t, energy.T


def ring(j, p, seconds, strength, r, angle, harm=False):
    t, m = measure(j, p, 1 if strength < 0.58 else 2)
    _, z = measure(j, p, 2 if strength < 0.58 else 3)
    length = min(m.shape[1], z.shape[1])
    mix = 0.22 + r.uniform(0, 0.36)
    envelope = m[:, :length] * (1 - mix) + z[:, :length] * mix
    k = np.arange(1, len(envelope) + 1)
    stamp = np.arange(round(seconds * AR)) / AR
    pitch = r.normal([-0.014, 0.014, -0.009, 0.006, 0.013, -0.008][j], 0.007)
    pitch += 0.095 * strength * np.exp(-stamp / 0.052) + 0.014 * np.sin(
        14.2 * stamp + r.uniform(0, 6.28)
    ) * ease(stamp, 0, 0.38)
    freq = hz(p) * np.exp2(pitch / 12)
    phase = np.cumsum(freq) * 2 * np.pi / AR
    rate = r.uniform(0.85, 1.05) if j < 2 else r.uniform(0.76, 0.89)
    soft = 1 - strength
    if harm:
        rate *= 0.51
    x = np.zeros_like(stamp)
    pos = r.uniform(0.136, 0.204) + 0.021 * angle
    for idx, h in enumerate(k):
        fq = h * hz(p)
        if fq > 8800:
            break
        spread_h = 1 if h == 1 else 0.72 + 0.38 * abs(np.sin(np.pi * pos * h))
        gain = spread_h * np.exp(-((fq / (7900 - 2990 * soft)) ** 1.5))
        if h >= 2 and harm:
            gain *= 0.38 / h**0.23
        # Light strokes excite fewer upper modes. A hard stroke still
        # brightens after the rounded release of the finger.
        curve = np.interp(stamp * rate, t[:length], envelope[idx], right=0)
        phi = h * phase * np.sqrt(1 + STIFF[j] * (h * h - 1) * r.uniform(0.89, 1.09))
        phi += -np.pi * h * pos + r.normal(0, 0.25)
        value = np.sin(phi)
        if h < 7:
            value += r.uniform(0.14, 0.28) * np.sin(
                phi * (1 + 0.00132 * r.choice([-1, 1])) + r.uniform(0.2, 2.7)
            )
        x += gain * curve * value
    attack = 0.0056 + 0.0057 * soft + (0.003 if j < 2 else 0)
    if harm:
        attack += 0.015
    return trim(
        resample_poly(x.astype("f"), 2, 1), attack, min(seconds * 0.34, 0.126 if seconds < 1 else 0.221)
    )


TUNE = (40, 47, 52, 56, 59, 64)


class Hand:
    def __init__(self, seed):
        self.r = np.random.default_rng(seed)
        self.events = []
        self.grips = []

    def grip(self, b, shape):
        assert len(shape) == 6
        self.grips.append((b, [n + int(f, 16) if f != "x" else None for n, f in zip(TUNE, shape)]))

    def rake(self, b, strings, v, delay=0, gap=0.007, loose=0.007):
        r = self.r
        pos = s.at(b) + delay + r.normal(0, loose)
        angle = r.normal()
        shape = next(shape for at, shape in reversed(self.grips) if at <= b)
        for i, key in enumerate(strings):
            j = 6 - int(key)
            if shape[j] is None:
                continue
            power = (
                v * r.uniform(0.94, 1.03) * (1 if i == 0 else 0.89) * [0.98, 0.98, 0.94, 0.89, 1.03, 1.07][j]
            )
            self.events.append((pos, b, j, shape[j], power, angle))
            pos += gap * r.uniform(0.67, 1.32)

    def play(self):
        dst = s.empty()
        for i, (at, b, j, p, power, angle) in enumerate(self.events):
            end = next((s.at(st) - 0.027 for st, f in self.grips if st > b + 0.001 and f[j] != p), s.seconds)
            touch = next(
                (
                    st + 0.012 + 0.29 * max(0, 1 - pow2 / power) ** 1.1
                    for st, _, j2, _, pow2, _ in self.events[i + 1 :]
                    if j == j2
                ),
                s.seconds,
            )
            d = min(touch, end, s.seconds, at + 4.16) - at
            if d < 0.067:
                continue
            x = ring(j, p, d, power, self.r, angle)
            v = -24.46 + 18 * np.log10(power / 0.62) + [0.07, -0.33, -0.67, -1.63, -0.91, -0.71][j]
            note(dst, x, at, v, -0.31 + 0.066 * j)
        return dst


def score():
    g = Hand(1234)
    for beat, shape in [
        (0, "5x0100"),
        (8, "000000"),
        (14.4, "000002"),
        (16, "x22000"),
        (20, "x22020"),
        (22.25, "x22000"),
        (24, "x02x00"),
        (26.66, "x02x02"),
        (29.08, "x02x00"),
        (32, "5x0100"),
        (37.18, "5x0120"),
        (38.82, "5x0100"),
        (40, "000000"),
        (45.24, "000002"),
        (47.03, "000000"),
        (48, "x22000"),
        (53.24, "x22020"),
        (54.86, "x22000"),
        (56, "x02300"),
        (59.37, "x02302"),
        (60.65, "x02300"),
        (64, "5x0100"),
    ]:
        g.grip(beat, shape)
    # Start with the bottom pair. Let the first treble string speak
    # nearly a bar later. The broad downstrokes have a tiny forward lean.
    for b, path, v, gap in [
        (7.99, "654", 0.54, 0.016),
        (9.57, "32", 0.46, 0.022),
        (11.14, "1", 0.52, 0.01),
        (12.04, "54", 0.42, 0.013),
        (13.52, "23", 0.44, 0.009),
        (14.55, "1", 0.34, 0.012),
        (15.47, "23", 0.21, 0.006),
    ]:
        g.rake(b, path, v, gap=gap)
    A = [
        (0, "654321", 0.76),
        (0.52, "4", 0.28),
        (1.05, "32", 0.42),
        (1.53, "123", 0.62),
        (2.05, "54", 0.39),
        (2.59, "3", 0.27),
        (3.01, "4321", 0.59),
        (3.53, "23", 0.3),
    ]
    B = [
        (0, "6543", 0.68),
        (0.54, "32", 0.34),
        (1.02, "4321", 0.65),
        (1.54, "23", 0.36),
        (2.52, "123", 0.53),
        (3.03, "543", 0.42),
        (3.55, "23", 0.34),
    ]
    C = [
        (0, "65432", 0.69),
        (1.03, "43", 0.37),
        (1.52, "123", 0.57),
        (2.55, "23", 0.37),
        (3.04, "4321", 0.58),
    ]
    D = [
        (0, "654321", 0.66),
        (0.54, "2", 0.27),
        (1.04, "43", 0.34),
        (1.57, "23", 0.46),
        (2, "54", 0.37),
        (2.59, "23", 0.28),
        (3.03, "4321", 0.63),
        (3.56, "23", 0.3),
    ]
    E = [
        (0, "6543", 0.62),
        (0.55, "2", 0.31),
        (1.03, "4321", 0.55),
        (1.56, "123", 0.34),
        (2.54, "2", 0.33),
        (3.03, "43", 0.52),
        (3.53, "23", 0.38),
    ]
    F = [(0, "54321", 0.66), (0.56, "2", 0.29), (1.51, "23", 0.42), (2.5, "2", 0.21)]
    for j, fig in enumerate([A, B, D, C, C, E, A, B, D, B, A, F]):
        for u, keys, v in fig:
            b = 16 + 4 * j + u
            g.rake(
                b,
                keys,
                v * (1 if j < 4 else 0.94 if j in [4, 5] else 1.08),
                delay=-0.008 if u == 0 else 0.001,
                gap=0.0068 if u == 0 else 0.005,
            )
    g.rake(64, "64321", 0.51, gap=0.024)
    return g


def hand():
    from tools.ice.maple import Pluck
    from tools.sketch.resonance import render

    g = score()
    strokes = []
    for i, (at, b, j, p, power, angle) in enumerate(g.events):
        end = next((s.at(st) - 0.021 for st, f in g.grips if st > b + 0.001 and f[j] != p), s.seconds)
        touch = next(
            (
                st + 0.011 + 0.28 * max(0, 1 - pow2 / power) ** 1.4
                for st, _, j2, _, pow2, _ in g.events[i + 1 :]
                if j == j2
            ),
            s.seconds,
        )
        stop = min(touch, end, s.seconds, at + 3.52)
        down = g.events[i + 1][2] > j if i + 1 < len(g.events) and g.events[i + 1][0] - at < 0.06 else j <= 2
        if stop > at + 0.031:
            strokes.append(
                Pluck(j, p, down, power * 0.645 * ([1, 1, 0.95, 0.83, 0.88, 1.08][j]), at, stop, 0.083, 0)
            )
    x = render(strokes, [(s.at(t), g) for t, g in g.grips], [], TUNE, len(s.empty()), 1741, finger_pad=True)
    x = fx(
        band(x, 79, 12700),
        bell(117, -1.47),
        bell(247, 1.12),
        bell(520, 1.32),
        bell(964, -5.1, 1.55),
        bell(1739, 0.78, 1.73),
        shelf(3510, 0.43),
    )
    y = s.empty()
    put(y, x, 0, 0, -0.28)
    y += 0.58 * spread(room(band(x, 171, 6070), 1.21, 0.92, 5790), 1.21)
    s.write("Hand", y)


def main():
    g = score()
    x = g.play()
    x = fx(
        band(x, 74, 13380),
        bell(129, 1.64),
        bell(308, -1.84),
        bell(902, -2.47),
        shelf(2380, 1.89),
        comp(-24, 2.23, 19, 153),
    )
    wall = s.empty()
    put(wall, x[:, ::-1], 0.0084, -15.39, 0.76)
    put(wall, x, 0.0161, -19.74, -0.52)
    x += band(wall, 220, 6640)
    x += 0.62 * spread(room(band(x, 162, 6460), 1.23, 0.87, 5510), 1.31)
    s.write("Fingers", x)


if __name__ == "__main__":
    main()
    hand()
