"""The electric line. A bright picked answer and a slower high bend share one contour."""

from .score import DIR, LAB, SR, N, BEAT, at
import numpy as np
import soundfile as sf
from soundings.dsp import band, trim, put, room, db, rms
from tools.tide.model import fx, bell, shelf, comp
from tools.flight.wire import render_string
from tools.shortcut.slide import Stroke, _play, _amp, _space
from tools.tide.air import sweep


def shape():
    events = []

    def n(q, p, length, v=1, up=False, slide=0, glide=None, let=0.0):
        path = [] if glide is None else list(glide)
        if slide:
            path = [(0, slide), (0.09 if slide < 0 else 0.058, -0.034), (0.166, 0.053)]
        events.append((q, p, length, v, up, path, let))

    def question(q, v=1, ending=0):
        # Lower fifth leans into a high major second, answer lands a beat early.
        n(q - 0.51, 64, 0.39, 0.71 * v, True)
        n(q, 69, 1.39, 1.02 * v, slide=-2)
        n(q + 1.52, 73, 0.426, 0.91 * v, True)
        n(q + 1.98, 71, 0.395, 0.92 * v)
        n(
            q + 2.508,
            69,
            1.16,
            0.87 * v,
            True,
            glide=[(0, 0.04), (0.156, -0.09), (0.43, 0.018)],
        )
        n(q + 3.67, 64, 0.316, 0.61 * v, True)
        n(q + 4, 66, 0.7, 0.76 * v, slide=-0.45)
        if ending:
            n(q + 4.946, 69, 0.451, 0.64 * v)
            n(q + 5.493, 71, 1.64, 0.86 * v, True, slide=-2)
        else:
            n(q + 4.97, 64, 1.27, 0.84 * v, True)

    # Exposed earlier in a thinner, wobbly registration.
    question(0, 0.54, 1)
    question(8, 1)
    for q, v in [(27.5, 0.77), (43.8, 0.63), (115.49, 0.86), (130, 0.66)]:
        n(q, 64, 0.406, 0.61 * v, True)
        n(q + 0.49, 69, 1.315, 0.88 * v, slide=-2)
        n(q + 1.973, 73, 0.45, 0.86 * v, True)
        n(q + 2.497, 71, 0.401, 0.71 * v)
        n(q + 3.025, 69, 0.647, 0.75 * v, True)
    # The little E on the far side of 'you' announces the returning line.
    for r in [56, 144, 232]:
        n(r + 10.454, 64, 0.44, 0.62, True)
        n(r + 10.962, 69, 0.93, 0.88, slide=-2)
        n(r + 12, 73, 0.428, 0.91)
        n(r + 12.539, 71, 0.393, 0.8, True)
        n(r + 12.998, 69, 1.16, 0.91, glide=[(0, 0), (0.22, 0.133), (0.361, -0.08)])
        n(r + 26.9, 64, 0.42, 0.67, True)
        n(r + 27.456, 68, 1.18, 0.85, slide=-2)
        n(r + 28.985, 71, 0.42, 0.917)
        n(r + 29.463, 69, 0.438, 0.83, True)
        n(r + 29.954, 68, 0.498, 0.711)
    question(88, 1.09, 1)
    # The tenths below are actually played with a second hand at the return.
    question(176, 1)
    question(264, 1.1, 1)
    for q, v in [(88, 0.42), (176, 0.3), (264, 0.73)]:
        n(q + 0.013, 61, 1.36, 0.71 * v)
        n(q + 1.525, 64, 0.387, 0.74 * v)
        n(q + 2.019, 62, 0.313, 0.69 * v)
        n(q + 2.54, 61, 0.718, 0.67 * v)
        # Development on the second half of the answer.
        n(q + 7.487, 69, 0.383, 0.76, True)
        n(q + 7.991, 71, 1.284, 0.94, slide=-2)
        n(q + 9.559, 76, 0.422, 0.91, True)
        n(q + 10.041, 73, 0.435, 0.85)
        n(q + 10.53, 71, 1.026, 0.84, True)
        if q == 264:
            n(q + 11.746, 73, 0.225, 0.68)
            n(q + 12.054, 76, 0.826, 0.88, True)
            n(q + 13.033, 78, 1.31, 0.92, slide=-2)
        elif q == 88:
            n(q + 11.986, 69, 2.138, 0.81, slide=-0.45)
        else:
            n(q + 12.061, 73, 0.814, 0.96)
            n(q + 13.052, 69, 1.15, 0.86)
    n(132.27, 66, 1.753, 0.76, True, slide=-2)
    n(134.02, 64, 1.09, 0.76)
    n(135.02, 62, 1.17, 0.83, True)
    n(
        136.509,
        61,
        1.56,
        0.811,
        glide=[(0, 0), (0.235, 0.01), (0.4, -1.96), (0.579, -2.01)],
    )
    # A quiet fragment on its own an octave lower before the return.
    for q in [194.286, 198.395, 206.152]:
        n(q, 57, 1, 0.545, True)
        n(q + 1.008, 61, 0.493, 0.58)
        n(q + 1.51, 59, 0.35, 0.547, True)
    n(287.53, 64, 0.395, 0.73, True)
    n(288.021, 69, 1.33, 0.785, slide=-2)
    n(289.492, 73, 0.46, 0.731, True)
    n(290.021, 71, 0.42, 0.768)
    n(290.495, 69, 3.78, 0.763, True)
    return sorted([e for e in events if at(e[0]) > 0.0])


def guitar():
    data = shape()
    tot = np.zeros((N, 2), "f")
    rng = np.random.default_rng(861)
    for j in range(2):
        lines = [[] for _ in range(6)]
        for q, p, length, v, up, path, g in data:
            if p >= 69:
                string = 5
            elif p >= 63:
                string = 4
            elif p >= 58:
                string = 3
            else:
                string = 2
            if j == 1 and p < 63:
                continue
            if j == 1 and p >= 69:
                string = 4
            elif j == 1:
                string = 3
            t = at(q) + rng.normal(0.021 if j else -0.0006, 0.0041)
            decay = 0.8 if not j else 1.41
            lines[string].append(
                (
                    t,
                    p,
                    0.74 * v * rng.uniform(0.93, 1.03),
                    0.155 if not j else 0.081,
                    up,
                    t + length * BEAT,
                    path,
                    decay,
                )
            )
        dry = np.zeros(N, "f")
        for s, e in enumerate(lines):
            if not e:
                continue
            a, b = render_string(e, s, N, 4231 + 54 * s + j * 918, True)
            dry += a + 0.412 * b
        dry = fx(
            band(dry, 129, 6778),
            bell(2479, 2.66, 1.54),
            bell(915, -2.8, 0.76),
            shelf(3106, -2.24),
        )
        dry = np.tanh(dry * 2.45 + 0.086) - np.tanh(0.086)
        dry = fx(
            band(dry, 175, 5840),
            bell(416, -0.73),
            bell(1438, 1.55, 0.76),
            shelf(3753, -2.84),
            comp(-14, 3.41, 8, 170),
        )
        body = dry.copy()
        body[73:] -= 0.18 * dry[:-73]
        put(tot, body, 0, -9 * j, 0.44 if not j else -0.84)
    delay = np.zeros_like(tot)
    for delaytime, vol, pan in [
        (0.021, -11, -0.8),
        (0.75 * BEAT, -11, -0.65),
        (1.5 * BEAT, -16, 0.54),
        (2.25 * BEAT, -20, -0.33),
    ]:
        put(delay, band(tot[:, ::-1], 300, 2980), delaytime, vol, pan)
    ret = room(tot + 0.52 * delay, 2.89, 1.14, 4903)
    x = tot + delay + 0.59 * ret
    # A passing chord, like hearing the tune through the ice first.
    a = round(at(7.88) * SR)
    opening = fx(band(x[:a], 314, 1760), bell(715, 3.88), shelf(1449, -4))
    x[:a] = trim(opening * 0.76 + 1.36 * ret[:a], 0.065, 0.076)
    x *= db(-23.65 - 20 * np.log10(x[round(at(88) * SR) : round(at(102) * SR)].std()))
    return x


def calls():
    r = np.random.default_rng(65752)
    y = np.zeros((N, 2), "f")

    def cry(q, pts, dur, drive=0.69, move=1, amp=-24, swell=1.13):
        # Bow the rising note from below. Wires have a little drift, then catch.
        p = pts[0][1]
        path = tuple((t - lag, t, n) for (t, n, lag) in pts[1:])
        s = Stroke(q, p, path, dur, swell, drive, 0, 4 if p < 67 else 5, 1.04)
        picked = _space(_amp(_play(s, r, at)), q, r, at)
        sing = np.zeros_like(picked)
        for side in (-1, 1):
            tx = [0]
            pp = [p + side * 0.028]
            for t, n, lag in pts[1:]:
                tt = t - lag
                if tt > tx[-1]:
                    tx.append(tt)
                    pp.append(pp[-1] + side * r.uniform(-0.045, 0.045))
                tx.append(t)
                pp.append(n + side * r.uniform(0.01, 0.072))
            tx.append(dur)
            pp.append(pp[-1] - 0.21)
            z = sweep(pp, np.asarray(tx) * BEAT, BEAT * dur, r)
            put(sing, z, 0.014 + 0.013 * side, 0, 0.65 * side)
        sing += room(sing, 3.65, 1.44, 4380) * 1.21
        n = round(dur * BEAT * SR)
        picked /= max(1.0e-5, rms(picked[:n]))
        sing /= max(1.0e-5, rms(sing[:n]))
        put(y, move * 0.57 * picked + 0.74 * sing, at(q), amp)

    cry(
        1.06,
        [(0, 69), (1.804, 73, 0.818), (3.46, 71, 0.82)],
        5.86,
        move=0.27,
        amp=-27.9,
        swell=1.78,
    )
    cry(
        11.1,
        [(0, 66), (1.206, 69, 0.697), (2.116, 68, 0.36)],
        4.28,
        move=0.69,
        amp=-24.6,
        swell=1.17,
    )
    cry(40.0, [(0, 64), (1.175, 66, 0.387)], 3.83, move=0.43, amp=-33.3)
    cry(
        60.6, [(0, 69), (1.71, 73, 0.83), (3.86, 71, 0.58)], 6.42, move=0.77, amp=-31.22
    )
    cry(
        89.89,
        [(0, 69), (2.303, 73, 0.974), (3.828, 71, 0.465)],
        5.55,
        move=0.44,
        amp=-31.37,
    )
    cry(110.38, [(0, 68), (1.742, 66, 0.38)], 4.03, move=0.57, amp=-32.33)
    cry(
        127.42,
        [(0, 71), (1.409, 76, 0.558), (2.822, 73, 0.888)],
        4.38,
        move=0.89,
        amp=-23.86,
    )
    cry(
        148.4,
        [(0, 69), (1.293, 73, 0.568), (3.524, 71, 0.71)],
        5.317,
        move=0.73,
        amp=-30.69,
    )
    # The high version takes the lead here while the guitar marks time below.
    cry(
        175.36,
        [(0, 69), (1.446, 73, 0.734), (2.56, 76, 0.56), (4.367, 73, 1.012)],
        5.38,
        move=1.04,
        amp=-22.27,
    )
    cry(
        180.24,
        [(0, 73), (1.08, 71, 0.528), (2.314, 69, 0.379)],
        3.37,
        move=1.13,
        amp=-22.54,
        swell=0.71,
    )
    cry(
        183.32,
        [(0, 68), (1.249, 71, 0.72), (2.389, 76, 0.6), (3.6, 78, 0.49)],
        6.196,
        move=1.04,
        amp=-22.05,
    )
    cry(
        187.94,
        [(0, 76), (1.326, 73, 0.33), (2.187, 69, 0.396)],
        3.61,
        move=1.07,
        amp=-24.46,
        swell=0.7,
    )
    cry(
        211.91,
        [(0, 69), (1.443, 73, 0.64), (3.633, 71, 0.46)],
        4.746,
        move=0.57,
        amp=-30.86,
    )
    cry(
        243.34,
        [(0, 69), (1.252, 76, 0.83), (2.61, 73, 0.796)],
        3.42,
        move=0.71,
        amp=-26.67,
    )
    cry(
        263.36,
        [(0, 69), (1.497, 73, 0.726), (2.56, 76, 0.56), (4.367, 73, 1.012)],
        5.38,
        move=1.17,
        amp=-22.18,
    )
    cry(
        268.24,
        [(0, 73), (1.08, 71, 0.528), (2.314, 69, 0.379)],
        3.37,
        move=1.24,
        amp=-23.18,
        swell=0.71,
    )
    cry(
        271.32,
        [(0, 68), (1.249, 71, 0.72), (2.389, 76, 0.6), (3.6, 78, 0.49)],
        6.196,
        move=0.96,
        amp=-22.17,
    )
    cry(
        276.42,
        [(0, 76), (1.266, 73, 0.33), (2.135, 69, 0.396)],
        3.063,
        move=1.134,
        amp=-23.175,
        swell=0.71,
    )
    return y


if __name__ == "__main__":
    for name, src in [("line", guitar), ("sky", calls)]:
        x = src()
        assert np.isfinite(x).all()
        print(name, np.std(x), np.max(abs(x)), flush=True)
        np.save(DIR / f"{name}.npy", x)
        sf.write(LAB / f"{name}.wav", x, SR)
