"""Hold back the changes. The lower voice and the guitar finish the thought."""

import numpy as np
import soundfile as sf
from tools.tide.model import put, band, trim, fx, bell, comp, shelf, room, SR
from tools.flight.wire import finger
from .edit import prefix, LAB
from .track import N, B, at, blank, cabinet, stage
from .mix import band_mix, voice, window, ride, inhale, master


def right_hand():
    r = np.random.default_rng(44820)
    notes = [[] for _ in range(6)]
    dust = np.zeros(N, "f")

    def pick(q, s, p, v, d):
        start = at(q) + r.normal(0, 0.004)
        notes[s].append(
            (
                start,
                p,
                v,
                r.uniform(0.206, 0.241) if s < 2 else r.uniform(0.154, 0.212),
                s >= 4,
                start + d * B,
                [],
                0.74 if s < 2 else 0.985,
            )
        )

    # The upper string is still ringing as the singer comes in.
    pick(1.12, 1, 45, 0.78, 3.2)
    pick(1.19, 3, 55, 0.49, 2.5)
    pick(1.28, 4, 59, 0.54, 1.04)
    pick(2.04, 5, 64, 0.61, 3.95)
    pick(2.57, 4, 60, 0.59, 3.1)
    pick(3.49, 2, 52, 0.31, 1.3)
    pick(4.05, 0, 43, 0.54, 2.04)
    pick(5.49, 3, 55, 0.3, 1.08)
    # Release the low string during "birds". The open D comes in just after white.
    pick(8.54, 2, 50, 0.77, 3.33)
    pick(9.34, 3, 57, 0.58, 1.88)
    pick(9.405, 4, 60, 0.71, 1.73)
    pick(9.54, 5, 65, 0.71, 0.84)
    pick(10.24, 5, 64, 0.59, 1.43)
    pick(10.71, 4, 62, 0.62, 1.04)
    pick(11.52, 3, 55, 0.39, 1.37)
    pick(12.01, 1, 48, 0.66, 2.79)
    pick(12.07, 4, 60, 0.52, 2.96)
    pick(12.57, 2, 52, 0.48, 2.75)
    pick(13.52, 3, 55, 0.43, 1.36)
    pick(14.02, 0, 43, 0.59, 1.24)
    # Repeat the answer on a new bass note. Give the last two notes more time.
    pick(16.02, 0, 41, 0.87, 3.73)
    pick(16.53, 1, 48, 0.55, 2.28)
    pick(17.345, 3, 57, 0.68, 1.8)
    pick(17.424, 4, 60, 0.72, 1.86)
    pick(17.53, 5, 67, 0.83, 0.68)
    pick(18.07, 5, 65, 0.74, 0.46)
    pick(18.56, 5, 64, 0.72, 1.38)
    pick(19.56, 4, 62, 0.49, 1.68)
    pick(20.023, 0, 43, 0.85, 3.9)
    pick(20.07, 2, 50, 0.68, 2.8)
    pick(20.115, 3, 55, 0.61, 3.32)
    pick(20.16, 4, 59, 0.58, 3.15)
    pick(21.57, 5, 67, 0.65, 0.89)
    pick(22.069, 5, 64, 0.57, 2.02)
    pick(22.61, 4, 62, 0.54, 1.6)
    pick(23.54, 3, 55, 0.29, 1.9)
    for k, p, v in [(1, 48, 0.85), (2, 52, 0.51), (3, 55, 0.46), (4, 60, 0.42)]:
        pick(24.03 + 0.058 * (k - 1), k, p, v, 5.69)
    for t in [3.94, 8.39, 11.82, 15.89, 19.82, 23.83]:
        finger(dust, at(t), 0.094, r, 0.158)
    return cabinet(notes, dust, r, False)


def band_parts():
    src = band_mix()
    saved = LAB / "answer-finger.npy"
    if not saved.exists():
        np.save(saved, right_hand())
    g = stage(np.load(saved), -21.36)
    g = fx(g, bell(176, -0.91), shelf(3890, 1.25))
    g = ride(
        g,
        [
            (1, -0.98),
            (2.53, -1.9),
            (4, -2.5),
            (6.02, -4),
            (8, -0.7),
            (9.35, 0.24),
            (11.41, -0.12),
            (12, -3.01),
            (14, -2.3),
            (16, -1.48),
            (17, 0.24),
            (21, 0),
            (24, -1),
        ],
    )

    def late(k, curve):
        z = blank()
        put(z, src[k], -B * 8)
        return ride(z, curve)

    bass = late(
        "bass",
        [
            (15.76, -110),
            (16, -3),
            (17.9, -5.4),
            (19.5, -6),
            (20, -3.86),
            (24, -5),
            (27, -13),
        ],
    )
    sky = late(
        "air", [(14.93, -110), (16, -18), (17.1, -3.2), (21, -2), (23, -3), (27, -12)]
    )
    film = late(
        "orchestra",
        [
            (15.68, -94),
            (16.46, -16),
            (18, -9),
            (20, -8.27),
            (22, -6.7),
            (23.98, -13),
            (25, -24),
        ],
    )
    kick = late(
        "beat",
        [
            (15.88, -102),
            (15.966, -4),
            (16.38, -6.8),
            (16.9, -12),
            (18.2, -8),
            (19.67, -6.4),
            (20, -5.76),
            (22.75, -9.75),
            (23, -63),
        ],
    )
    wire = late(
        "bright",
        [
            (17.12, -98),
            (17.46, -9),
            (18.94, -5),
            (20, -3),
            (22, -7),
            (23, -11),
            (25, -15),
        ],
    )
    return {
        "Fingerpicked": g,
        "Bass": bass,
        "Drums": kick,
        "Slide": sky,
        "Strings": film,
        "Upper strings": wire,
    }


def singing():
    lead, doubles, harmony, echo = [blank() for _ in range(4)]
    for j, (k, lift) in enumerate([(31, 4.083), (108, 11.968)]):
        pos = at(lift) - prefix
        x = voice(k, "lead")
        x = window(
            x,
            [
                (0, 0),
                (0.64, -0.31),
                (1.06, 0.27),
                (1.42, 0.64),
                (1.74, 0.34),
                (1.99, -0.81),
                (2.23, -0.02),
                (2.54, 0.87),
                (2.87, 1.62),
                (3.32, 2.38),
            ],
        )
        # Take 28 was sung in F. Its opening is an actual A, the note
        # the lower take only reaches on "birds". Give it its own breath.
        anticipation = 0.446 if not j else 0
        if not j:
            high = trim(voice(28, "lead")[: round(1.101 * SR)].copy(), 0.021, 0.068)
            put(lead, high, pos - anticipation, 2.24)
            x = window(x, [(0, -100), (1.095, -100), (1.153, 0)])
        breath = inhale([24, 35][j])
        put(
            lead,
            breath,
            pos + prefix - len(breath) / SR - 0.053 - anticipation,
            -5.8 if not j else -2,
        )
        put(lead, x + 0.141 * np.tanh(3.94 * x), pos, 0.35 if not j else 0.57)
        for u, d, pan in (
            [(29, 0.012, -0.57), (32, -0.011, 0.57)]
            if not j
            else [(109, -0.008, -0.61), (110, 0.022, 0.61)]
        ):
            y = window(
                voice(u),
                [
                    (0, -22 if not j else -5),
                    (0.56, -9 if not j else -2),
                    (1, -14),
                    (1.53, -19),
                    (1.79, -8),
                    (1.94, -2),
                    (2.15, -16),
                    (2.33, -17),
                    (2.61, 0),
                    (3.14, 1),
                    (3.72, -1),
                ],
            )
            if not j:
                y = window(y, [(0, -100), (1.695, -100), (1.857, 0)])
            put(doubles, y, pos + d, -16.9 if not j else -12.92, pan)
        for u, d, pan in [(26, 0.055, -0.78), (28, 0.01, 0.78), (24, 0.047, -0.13)]:
            z = voice(u, "low" if u == 24 else "double")
            z = window(
                z,
                [
                    (0, -97),
                    (2.395, -79),
                    (2.514, -19),
                    (2.653, -0.1),
                    (2.98, 1),
                    (3.225, 0.84),
                    (3.47, -17),
                ],
            )
            put(
                harmony,
                z,
                pos + d,
                (-11.91 if not j else -8.6) - (3.7 if u == 24 else 0),
                pan,
            )
    lead = fx(
        lead,
        bell(172, -1.46),
        bell(421, -1.76),
        bell(1910, 2.21),
        shelf(4900, 1.57),
        comp(-20, 1.95, 16, 97),
    )
    doubles = fx(doubles, bell(398, -2.2), shelf(4980, -2))
    harmony = fx(harmony, bell(395, -1.72), comp(-26, 2, 17, 141))
    dry = lead + doubles + harmony
    put(echo, room(band(dry, 203, 6540), 0.88, 0.98, 5450), 0.027, -10.2)
    send = ride(
        lead + 0.87 * doubles + 1.54 * harmony,
        [
            (4, -11),
            (7.8, -17),
            (8.2, 0),
            (9.3, 1),
            (11.3, -15),
            (14.9, -12.6),
            (16.03, -5.65),
            (16.67, 0),
            (17.91, 1),
        ],
    )
    send = band(send, 265, 5390)
    put(echo, room(send, 2.66, 1.49, 5470), 0.069, -5.2)
    put(echo, send, 0.75 * B, -17.7, 0.51)
    put(echo, room(send, 3.41, 1.16, 5200), 1.5 * B, -10.7, -0.51)
    return {"Lead": lead, "Doubles": doubles, "Harmony": harmony, "Room": echo}


def excerpt(y):
    return trim(y[round(SR * at(0.68)) : round(SR * at(29.75))].copy(), 0.035, 1.86)


def build():
    a, b = singing(), band_parts()
    parts = {k: excerpt(v) for k, v in (a | b).items()}
    for name, x in [
        ("Answer", sum(parts.values())),
        ("Bare", excerpt(sum(a.values()))[: round(SR * 10.92)]),
        ("Guitar", excerpt(sum(b.values()))),
    ]:
        y = master(x, -14.9 if name == "Answer" else -16.5)
        sf.write(LAB / (name + ".wav"), y, SR, "PCM_24")
    return parts


if __name__ == "__main__":
    build()
