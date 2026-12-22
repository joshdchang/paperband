"""Map a syllabic score to continuous pronunciation and glottal gestures."""

from dataclasses import dataclass
import numpy as np
from scipy import ndimage
from scipy.interpolate import PchipInterpolator
from .voice_source import STEP, drift
from .score import at


# F1 through F4 and level at neutral effort. Stops describe the oral locus
# approached immediately before and after closure, rather than audible vowels.
VOWELS = {
    "IY": (298, 2240, 2960, 3500, 0.89),
    "IH": (391, 1960, 2550, 3410, 0.91),
    "EY": (483, 1955, 2570, 3410, 0.97),
    "EH": (558, 1740, 2493, 3380, 1.01),
    "AE": (683, 1688, 2490, 3405, 1.04),
    "AA": (735, 1135, 2450, 3400, 1.05),
    "AO": (604, 1010, 2620, 3360, 0.99),
    "OW": (564, 1020, 2580, 3315, 0.97),
    "UH": (446, 1110, 2260, 3270, 0.93),
    "UW": (315, 1000, 2240, 3275, 0.87),
    "AH": (653, 1323, 2680, 3355, 1.01),
    "AX": (481, 1430, 2490, 3410, 0.75),
    "ER": (474, 1345, 1610, 3290, 0.94),
    "AY": (727, 1392, 2720, 3320, 1.0),
    "AW": (725, 1440, 2490, 3370, 1.01),
    "OY": (562, 876, 2390, 3240, 1.0),
}
ENDINGS = {"AY": "IH", "AW": "UH", "OY": "IY", "OW": "UW", "EY": "IY"}
C = {
    "M": (262, 1060, 2130, 3260, 0.45),
    "N": (271, 1650, 2560, 3370, 0.49),
    "NG": (278, 2010, 2640, 3380, 0.47),
    "R": (346, 1220, 1540, 3210, 0.84),
    "W": (302, 701, 2190, 3230, 0.67),
    "Y": (271, 2290, 3010, 3580, 0.72),
    "L": (376, 1180, 2640, 3400, 0.69),
    "EL": (391, 909, 2520, 3440, 0.64),
    "P": (312, 873, 2190, 3290, 0),
    "B": (298, 895, 2180, 3280, 0.14),
    "T": (314, 1720, 2640, 3410, 0),
    "D": (304, 1690, 2590, 3390, 0.14),
    "K": (314, 1690, 1980, 3380, 0),
    "G": (291, 1580, 2070, 3390, 0.13),
    "S": (353, 1690, 2720, 3440, 0),
    "Z": (314, 1680, 2700, 3410, 0.29),
    "F": (353, 1100, 2170, 3340, 0),
    "V": (307, 1087, 2130, 3310, 0.41),
    "HH": (487, 1450, 2500, 3425, 0),
    "SH": (364, 1570, 2240, 3300, 0),
    "ZH": (329, 1530, 2220, 3340, 0.26),
    "CH": (323, 1580, 2240, 3290, 0),
    "JH": (308, 1540, 2205, 3330, 0.23),
    "TH": (319, 1630, 2540, 3370, 0),
    "DH": (331, 1590, 2560, 3380, 0.37),
    "DX": (306, 1550, 2440, 3330, 0.42),
}
LEN = {
    "M": 0.080,
    "N": 0.079,
    "NG": 0.091,
    "R": 0.081,
    "W": 0.069,
    "Y": 0.061,
    "L": 0.076,
    "EL": 0.072,
    "P": 0.093,
    "B": 0.071,
    "T": 0.080,
    "D": 0.068,
    "K": 0.099,
    "G": 0.084,
    "S": 0.119,
    "Z": 0.092,
    "F": 0.096,
    "V": 0.069,
    "HH": 0.084,
    "SH": 0.138,
    "ZH": 0.115,
    "CH": 0.134,
    "JH": 0.102,
    "TH": 0.091,
    "DH": 0.056,
    "DX": 0.033,
}
STOPS = {"P", "T", "K", "B", "D", "G", "CH", "JH"}
NASAL = {"M", "N", "NG"}
LIQUID = {"R", "W", "Y", "L", "EL"}
TABLE = {**C, **VOWELS}


@dataclass
class Syllable:
    onset: list
    core: str
    coda: list
    start: float
    end: float
    pitch: float
    strength: float
    vowel_end: float = 0.0
    edge: bool = False


@dataclass
class Unit:
    start: float
    end: float
    code: str
    syllable: int
    role: str
    joined: bool = False


def parse(notes, start, rng, clock=at):
    syllables = []
    last = None
    for note in notes:
        p = [x.strip("0123").upper() for x in note.phones.split()]
        if note.phones.strip() in ("~", "_", "-", ""):
            if last is None:
                raise ValueError("Continuation without preceding vowel")
            p = [last.core] + last.coda
            last.coda = []
        if len(set(p) - TABLE.keys()):
            raise ValueError((note, "unknown phones", set(p) - TABLE.keys()))
        if len([u for u in p if u in VOWELS]) > 1 and "ER" in p:
            p[p.index("ER")] = "R"
        nuclei = [i for i, u in enumerate(p) if u in VOWELS]
        if len(nuclei) != 1:
            raise ValueError((note, "need one vocal nucleus"))
        k = nuclei[0]
        a = clock(note.q) - start + rng.normal(0.005, 0.0085)
        b = clock(note.end) - start
        if last and a - last.start < 0.053:
            raise ValueError((note, "too close to sing"))
        last = Syllable(
            p[:k],
            p[k],
            p[k + 1 :],
            a,
            b,
            note.pitch,
            note.v * rng.uniform(0.964, 1.036),
        )
        syllables.append(last)
    return syllables


def articulate(syl, rng):
    """The rhythmic anchor is the vowel, so a consonant cluster borrows time
    from the previous sustain. Contacts and closures win over written rests."""
    parts = []

    def consonants(phones, ix, role):
        out = []
        for j, u in enumerate(phones):
            if u == "L" and role == "coda":
                u = "EL"
            d = LEN[u] * rng.uniform(0.92, 1.09)
            if len(phones) > 1:
                d *= 0.811
            if u in STOPS and role == "coda":
                d *= 0.81
            out.append((u, d, ix, role))
        return out

    first = consonants(syl[0].onset, 0, "start")
    t = syl[0].start - sum(x[1] for x in first)
    for code, d, j, role in first:
        parts.append(Unit(t, t + d, code, j, role))
        t += d
    for i, s in enumerate(syl):
        tail = consonants(s.coda, i, "coda")
        onset = []
        next_s = syl[i + 1] if i + 1 < len(syl) else None
        if next_s:
            onset = consonants(next_s.onset, i + 1, "start")
        if tail and onset and tail[-1][0] == onset[0][0]:
            tail = tail[:-1]
            c, d, j, r = onset[0]
            onset[0] = (c, d * 1.21, j, r)
        if tail and onset and tail[-1][0] in STOPS:
            c, d, j, r = tail[-1]
            tail[-1] = (c, d * 0.68, j, r)
        a = sum(x[1] for x in tail)
        b = sum(x[1] for x in onset)
        if next_s:
            span = next_s.start - s.start
            gap = max(0, next_s.start - s.end - 0.75 * b - 0.068)
            gap = 0 if gap < 0.071 else gap
            gap = min(gap, max(0.0, span * 0.95 - 0.063 - a - b))
            room = span - gap
            scale = min(
                1, max(room * 0.24, room - max(0.066, 0.375 * room)) / (a + b + 1e-10)
            )
            s.vowel_end = next_s.start - gap - (a + b) * scale
        else:
            scale = min(1, 0.51 * max(0.071, s.end - s.start) / max(0.001, a))
            s.vowel_end = max(s.start + 0.063, s.end - a * scale + 0.015)
            gap = 0
        s.edge = bool(gap) or not next_s
        parts.append(Unit(s.start, s.vowel_end, s.core, i, "core"))
        t = s.vowel_end
        for j, (c, d, ix, role) in enumerate(tail):
            parts.append(
                Unit(
                    t,
                    t + d * scale,
                    c,
                    ix,
                    role,
                    j + 1 < len(tail) or bool(onset and not gap),
                )
            )
            t += d * scale
        t += gap
        for j, (c, d, ix, role) in enumerate(onset):
            parts.append(Unit(t, t + d * scale, c, ix, role, j + 1 < len(onset)))
            t += d * scale
    return parts


def pitch_path(syl, rng, t):
    """Short pickups fold into accented notes. Vibrato sets in on a sustain."""
    knots = []
    rough = np.zeros_like(t)
    depth = np.zeros_like(t)
    phase_rate = 5.17 + rng.normal(0, 0.31) + drift(rng, len(t), 0.125) * 0.21
    vib = np.sin(2 * np.pi * np.cumsum(phase_rate) * STEP)
    for i, s in enumerate(syl):
        first = not i or syl[i - 1].edge
        begin = s.start
        length = s.vowel_end - s.start
        key = s.pitch + rng.normal(-0.026, 0.092 if length < 0.18 else 0.063)
        if first:
            knots.extend(
                [
                    (begin - 0.134, key - rng.uniform(1.05, 2.7)),
                    (begin - 0.034, key - rng.uniform(0.70, 1.89)),
                ]
            )
            rough += np.exp(-(((t - begin + 0.019) / 0.071) ** 2)) * rng.uniform(
                0.11, 0.59
            )
        else:
            prev = syl[i - 1]
            interval = s.pitch - prev.pitch
            if abs(interval) < 0.4:
                knots.append((begin - 0.018, key + rng.uniform(-0.61, -0.165)))
            else:
                gap = begin - prev.vowel_end
                arrival = 0.71 if gap > 0.068 else 0.63
                p0 = prev.vowel_end + min(0.026, 0.14 * gap) - 0.038
                knots.append((p0, prev.pitch + rng.normal(-0.055, 0.18)))
                knots.append((begin - 0.021, key - interval * (1 - arrival)))
        length = max(0.033, length)
        leap = 0 if first else s.pitch - syl[i - 1].pitch
        knots.append(
            (
                begin + min(0.089, 0.343 * length),
                key + 0.235 * np.sign(leap) + rng.normal(0.019, 0.162),
            )
        )
        if length > 0.133:
            knots.append((begin + min(0.21, 0.59 * length), key + rng.normal(0, 0.059)))
        if length > 0.41:
            knots.append((s.vowel_end - 0.15, key + rng.uniform(-0.41, 0.195)))
            active = np.clip((t - begin - 0.125) / 0.32, 0, 1)
            active *= np.clip((s.vowel_end - t + 0.02) / 0.063, 0, 1)
            depth += active * rng.uniform(0.282, 0.401)
        if s.edge:
            dip = rng.uniform(1.85, 3.35) * np.clip(length / 0.29, 0.26, 1.0)
            knots.extend(
                [
                    (s.vowel_end - 0.015, key - dip * 0.67),
                    (s.vowel_end + 0.082, key - dip),
                ]
            )
            rough += np.exp(-(((t - s.vowel_end) / 0.079) ** 2)) * rng.uniform(
                0.12, 0.44
            )
        elif syl[i + 1].start - s.vowel_end > 0.075:
            knots.append((s.vowel_end - 0.006, key + rng.uniform(-0.43, 0.0)))
    knots = np.array(sorted(knots))
    knots = knots[np.r_[np.diff(knots[:, 0]) > 0.003, True]]
    x, y = knots.T
    curve = PchipInterpolator(x, y)(np.clip(t, x[0], x[-1]))
    pitch = ndimage.gaussian_filter1d(curve, 6.05) + depth * vib
    pitch += 0.046 * drift(rng, len(t), 0.031) + 0.042 * drift(rng, len(t), 0.077)
    return pitch, rough + 0.128


def targets(parts, syllables, rng, n):
    """Coarticulate formants, jaw, velum, effort, and noise across phonemes."""
    t = np.arange(n) * STEP
    pitch, rough = pitch_path(syllables, rng, t)
    bpoints = []
    pressure = np.zeros(n)
    seal = np.zeros(n)
    effort = np.zeros(n)
    nose = np.zeros(n)
    consonant = np.zeros(n)
    breath = np.zeros(n)
    for j, p in enumerate(parts):
        a, b, c = p.start, p.end, p.code
        d = b - a
        s = syllables[p.syllable]
        left = max(0, round(a / STEP))
        right = min(n, round(b / STEP))
        u = slice(left, right)
        frac = np.clip((t[u] - a) / d, 0, 1)
        if not len(frac):
            continue
        amp = 0.07 + 0.94 * s.strength**0.85
        start = j == 0 or parts[j - 1].end < a - 0.03
        stop = j + 1 == len(parts) or parts[j + 1].start > b + 0.03
        after = "" if stop else parts[j + 1].code
        before = "" if start else parts[j - 1].code
        target = np.array(TABLE[c][:4], dtype=float)
        if c in VOWELS:
            # Gradual opening of the jaw and a little centralization on passing syllables.
            relax = np.clip((1 - s.strength) * 0.33 + (0.151 - d) * 0.61, 0.0, 0.29)
            if c in ("IY", "UW"):
                relax *= 0.56
            target = target * (1 - relax) + np.array(VOWELS["AX"][:4]) * relax
            if after == "R":
                target[2] -= 178
            if after == "EL":
                target[1] -= min(178, 0.08 * target[1])
            target[0] += np.clip(
                (s.pitch - 49) * 3.3 + 39 * (s.strength - 0.69), -15, 52
            )
            target *= rng.normal(1, [0.023, 0.016, 0.014, 0.008])
            early = target.copy()
            early[0] *= rng.uniform(0.922, 1.04)
            late = target.copy()
            late[0] *= rng.uniform(0.93, 1.027)
            late[1] *= rng.uniform(0.981, 1.027)
            bpoints.append((a + min(0.041, d * 0.24), early))
            if c in ENDINGS:
                # The sustained pitch belongs to the first vowel, with late closure.
                transition = min(0.287, d * 0.51)
                final = np.array(VOWELS[ENDINGS[c]][:4])
                if c in {"OW", "EY"}:
                    final = final * 0.77 + late * 0.23
                bpoints.extend([(b - transition, late), (b - 0.009, final)])
            else:
                if d > 0.21:
                    bpoints.append((a + 0.52 * d, target))
                bpoints.append((b - min(0.034, d * 0.21), late))
            # Short vowels peak at the front, long ones open slowly then lean back.
            strength = 0.71 + 0.381 * np.sin(
                np.pi * frac ** (0.72 if d < 0.233 else 0.896)
            )
            if d > 0.288:
                strength *= 1 + 0.08 * np.sin(14 * frac - 0.34)
            if start or before in VOWELS:
                strength *= np.clip(
                    (t[u] - a + 0.011) / (0.052 if start else 0.026), 0.22, 1.0
                )
            if not stop and after in VOWELS:
                strength *= np.clip((b - t[u] + 0.012) / 0.044, 0.37, 1.0)
            if s.edge:
                strength *= 0.15 + 0.85 * np.clip(
                    (1 - frac) * d / min(0.43, d * 0.59), 0, 1
                )
                breath[u] += 0.036 * np.clip((frac - 0.54) * 2.2, 0, 1)
            pressure[u] = amp * strength * TABLE[c][4]
        else:
            consonant[u] = 1
            if c in ("K", "G"):
                ref = before if p.role == "coda" else after
                if ref in VOWELS:
                    ff = TABLE[ref][1]
                    target[1] = np.clip(1660 + 0.61 * (ff - 1420), 1270, 2170)
                    target[2] = max(1980, target[1] + 365)
            if c == "HH" and after in VOWELS:
                target = np.array(VOWELS[after][:4])
            if c in NASAL:
                nose[u] = 1
            mv = min(0.021, 0.28 * d)
            bpoints.extend([(a + mv, target), (b - mv, target)])
            pressure[u] = amp * TABLE[c][4]
            if c in STOPS:
                seal[u] = 1
                pressure[u] *= 0.87 - 0.43 * frac
                if after in VOWELS and c in ("P", "K", "T"):
                    breath[right : min(n, right + 15)] += 0.097 * np.linspace(
                        1, 0, min(15, n - right)
                    )
            if c in LIQUID and p.role == "coda":
                pressure[u] *= 1 - 0.4 * frac
        if start:
            pressure[u] *= np.clip((t[u] - a + 0.007) / 0.037, 0.22, 1.0)
        if stop:
            pressure[u] *= np.clip(
                (b - t[u]) / (0.075 if c in VOWELS else 0.042), 0.015, 1.0
            )
        effort[u] = np.clip(s.strength * 0.75 + (s.pitch - 48) * 0.023, 0.03, 1.11)
    ts, fs = zip(*sorted(bpoints, key=lambda k: k[0]))
    form = np.column_stack([np.interp(t, ts, k) for k in np.array(fs).T])
    form = ndimage.gaussian_filter1d(form, 2.2, axis=0)
    for j, f in enumerate([0.0128, 0.0095, 0.0064, 0.0062]):
        form[:, j] *= 1 + drift(rng, n, 0.057) * f
    nz = ndimage.gaussian_filter1d(nose, 5.94)
    ob = ndimage.gaussian_filter1d(consonant, 2.78)
    stress = ndimage.gaussian_filter1d(effort, 6.1)
    bw = np.array([77.0, 101.0, 143.0, 194.0])[None, :] + (form[:, 0] - 480)[
        :, None
    ] * np.array([0.039, 0.009, 0.013, 0.016])
    bw += (ob + ndimage.gaussian_filter1d(seal, 3.1))[:, None] * np.array(
        [48.0, 110.0, 146.0, 214.0]
    )
    bw += (1 - stress)[:, None] * np.array([21.0, 37.0, 50.0, 64.0])
    # Light closure on the ends, more efficient contact when leaning into pitch.
    closure = np.clip(pressure, 0, 1)
    rd = np.clip(
        1.89
        - 0.58 * stress
        - 0.36 * closure
        + 0.17 * ob
        + 0.111 * drift(rng, n, 0.122),
        0.74,
        2.42,
    )
    asp = (
        0.023
        + (1.04 - stress) * 0.049
        + 0.082 * (1 - closure)
        + ndimage.gaussian_filter1d(breath, 2.45)
    )
    aspirating = ndimage.gaussian_filter1d(pressure, 8.51) - ndimage.gaussian_filter1d(
        pressure, 2.6
    )
    asp += np.clip(aspirating, 0.0, 0.6) * 0.38
    tilt = 0.081 + 0.24 * stress + 0.031 * drift(rng, n, 0.087)
    pressure = ndimage.gaussian_filter1d(pressure, 2.85)
    pressure *= np.maximum(
        0.77, 1 + 0.049 * drift(rng, n, 0.044) + 0.043 * drift(rng, n, 0.112)
    )
    # Record the small amplitude coupling of an unsteady source without locking
    # the amplitude to the vibrato oscillator.
    pressure *= 0.98 + 0.11 * np.clip(
        pitch - ndimage.gaussian_filter1d(pitch, 11.4), -0.6, 0.6
    )
    return pitch, rd, rough, asp, form, bw, nz, tilt, pressure
