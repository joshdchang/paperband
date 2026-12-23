"""A voice with no words at all: a round hum that opens to an "uh" and closes again. Leave It On's early versions are sung with it.

sing        the sound of the throat, from a line of pitch, weight and mouth
space       the small room it always stands in
performance the line, from notes and weights; WARM, TALKING and EASY are three ways of phrasing
lead        one person close to you. people: the same person again, beside or above or below herself"""
from dataclasses import dataclass, replace

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, resample_poly, sosfilt

from .. import SR
from ..measure import level
from ..sound import band, bell, comp, db, fx, put, room, shelf, trim

RATE = 400
HZ = 16000
STEP = HZ // RATE


@dataclass
class Airflow:
    pitch: np.ndarray
    weight: np.ndarray
    mouth: np.ndarray


def blur(x, sec):
    return gaussian_filter1d(x, sec * RATE)


def lobe(x, c, w):
    return w * w / (w * w + (x - c) ** 2)


def sing(line, seed, *, octave=0, size=1.0, opening=1.0, air=0.0, edge=0.0):
    """Vary glottal tilt, nasal coupling and vowel independently of volume.
    The upper voice can keep the lips together on a loud note. The lower
    voice needs enough second and third harmonic to survive a small speaker.
    """
    rng = np.random.default_rng(seed)
    n = len(line.pitch)

    def motion(w):
        z = blur(rng.normal(size=n), w)
        return z / max(1.0e-8, z.std())

    def expand(x):
        return np.interp(np.arange(STEP * n) / STEP, np.arange(n), x).astype("f")

    strength = blur(line.weight, 0.008)
    pushed = blur(strength, 0.112)
    aperture = np.clip(blur(line.mouth, 0.032) * opening + 0.023 * motion(0.071), 0.04, 1.0)
    pitch = line.pitch + octave * 12 + 0.059 * motion(0.084) + 0.025 * motion(0.012)
    f = 440.0 * np.exp2((pitch - 69) / 12)
    # Rounded hum to open 'uh'. The first two resonances are mobile.
    throat = size * (334 + 248 * aperture + 38 * pushed + 9 * motion(0.132))
    upper = size * (1015 + 201 * aperture + 31 * motion(0.159))
    tilt = 1.97 - 0.46 * pushed - 0.34 * aperture + 0.055 * motion(0.095) + 0.22 * (1 - size)
    gains = []
    for k in range(1, 38):
        fk = k * f
        if np.min(fk) > 6800:
            break
        mouth = 0.12 + 1.46 * lobe(fk, throat, 137) + 0.75 * lobe(fk, upper, 207) + (0.13 + 0.26 * pushed) * lobe(fk, 2480 * size, 291) + 0.14 * lobe(fk, 3170 * size, 390)
        nose = (0.091 + 1.36 * lobe(fk, 252 * size, 127) + 0.23 * lobe(fk, 980 * size, 169) + 0.11 * lobe(fk, 2430 * size, 320)) * (1 - 0.6 * lobe(fk, 620 * size, 105))
        gain = (mouth * (0.27 + 0.73 * aperture) + nose * 0.82 * (1 - aperture)) * k ** (-tilt)
        if k == 1:
            gain += 0.3
        # Gentle edge appears only on sustained peaks.
        gain += edge * k ** (-1.27) * pushed**2 * lobe(fk, 2130, 1360)
        gains.append(gain * np.clip((7270 - fk) / 550, 0, 1))
    mag = blur(np.sqrt(np.sum(np.square(gains), axis=0)), 0.021)
    phase = 2 * np.pi / HZ * np.cumsum(expand(f), dtype="d") + rng.uniform(0, np.pi)
    voice = np.zeros(n * STEP, "f")
    slow = expand(aperture)
    for k, g in enumerate(gains, 1):
        # Excite every partial with the same pulse. A slight shift in
        # closure changes the higher harmonics more than the first.
        angle = -np.arctan((f * k - throat) / 137) - np.arctan((f * k - upper) / 207)
        voice += expand(g / (0.15 + mag) ** 0.86) * np.sin(k * phase + expand(angle) + 0.04 * k * slow)
    voice *= expand(1 + 0.038 * motion(0.019) + 0.015 * motion(0.003))
    # Optional aspiration for an open vowel. A closed hum has no
    # broadband air layer. Retain small timing and closure variations.
    if air:
        wind = band_at(rng.normal(size=len(voice)), 700, 5360)
        voice += air * wind * (0.92 + 0.5 * np.sin(phase)) * expand(1.28 - 0.69 * pushed)
    voice *= expand(strength**1.09)
    return trim(resample_poly(voice, SR // HZ, 1).astype("f"), 0.01, 0.025)


def band_at(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], fs=HZ, btype="bandpass", output="sos"), x).astype("f")


def space(y, send=0.68):
    direct = fx(band(y, 85, 8600), bell(270, -1.05), bell(475, 0.75), shelf(1900, 1.1))
    side = np.zeros_like(direct)
    put(side, direct[:, ::-1], 0.029, -18, -0.49)
    put(side, direct, 0.053, -20, 0.71)
    put(side, direct[:, ::-1], 0.276, -19.5, 0.48)
    x = direct + band(side, 210, 3300)
    return x + send * room(band(x, 170, 4800), 1.97, 0.97, 4620)


def ramp(t):
    return .5 - .5 * np.cos(np.pi * np.clip(t, 0, 1))


@dataclass(frozen=True)
class Manner:
    """How a person gets from one word to the next."""
    stops: tuple = (.3, .42, .55, .72)  # how much breath is left behind st and ch, p and t, b and d, m and l
    past: float = .08  # semitones a step goes past its note before it settles
    scoop: tuple = (.42, .16)  # how far under the first note she starts, long and short
    shake: tuple = (.09, .14)  # a held note under a second, and over
    fall: float = .2  # what the last note loses at its end
    held: tuple = (.74, 1, .9, .72, .62)  # the loudness of a long note: start, middle, late, late if it is the last, end


WARM = Manner()
TALKING = Manner(stops=(.2, .28, .42, .6), past=.04, scoop=(.16, .08), shake=(.025, .025), fall=.34, held=(1, .96, .88, .7, .5))
EASY = Manner(scoop=(.3, .12), shake=(.06, .1))


def hard(word, stops):
    """How much of the breath a word's first sound stops."""
    w = word.lower().strip(".,?-")
    if not w:
        return .98
    return stops[0] if w[:2] in ("st", "ch", "sh") else stops[1] if w[0] in "ptkcqs" else stops[2] if w[0] in "bdgj" else stops[3] if w[0] in "lmnrwy" else .8


def performance(groups, weights, mouths, begin, seconds, seed, late=0.0, way=WARM):
    """groups: [[(seconds, midi, long, word)]], one list a breath; weights 0-120 for every note; mouths one for every breath.
    Long words are held and grow, little words are tucked in, the last note of a line is let down gently."""
    t = np.arange(round(seconds * RATE)) / RATE + begin
    rng = np.random.default_rng(seed)
    pitch, energy, aperture = np.full(len(t), np.nan), np.zeros(len(t)), np.zeros(len(t))
    for row, vel, width in zip(groups, weights, mouths, strict=True):
        shift = late + rng.normal(0, .004)
        row = [(a + shift, p, d, w) for a, p, d, w in row]
        start, stop = row[0][0], row[-1][0] + row[-1][2]
        on = (t >= start - .05) & (t < stop + .06)
        s = t[on]
        if not len(s):
            continue
        line = np.full(len(s), float(row[0][1]))
        breath = ramp((s - start + .02) / (.09 if row[0][2] > .3 else .045)) * ramp((stop + .03 - s) / min(.34, row[-1][2] * .6))
        stamp, amp, vowel = [], [], []
        for j, ((a, p, d, w), v) in enumerate(zip(row, vel, strict=True)):
            u, slow, tied = s - a, d > .43, not w
            if j:
                step = p - row[j - 1][1]
                run = min(.72 * d, .20 if tied else .085 + .009 * abs(step))
                line += step * ramp(.55 + u / run)
                keep = hard(w, way.stops) if p != row[j - 1][1] else min(hard(w, way.stops), .6)
                breath *= 1 - (1 - keep) * np.exp(-((u + .014) / (.036 if keep < .5 else .026)) ** 2)
                line += np.sign(step) * way.past * np.exp(-((u - .036) / .048) ** 2)
            else:
                line -= way.scoop[0 if slow else 1] * np.exp(-np.maximum(u, 0) / (.045 if slow else .02))
            if d > .5:
                end = ramp((u - d + .12) / .142)
                grow = ramp((u - .22) / min(.5, d * .5)) * (1 - end)
                line += grow * way.shake[0 if d < 1 else 1] * np.sin(2 * np.pi * (rng.uniform(4.7, 5.3) * u + .06 * u ** 2) + rng.uniform(0, 6))
                if j == len(row) - 1:
                    line -= way.fall * ramp((u - d + .16) / .18)
            v = v * .01
            m = width * (.5 + .5 * v) * (.7 if tied or w.lower().strip(".,?-") in ("on", "home", "in", "strange") else 1)
            if slow:
                stamp += [a + .03 * d, a + .34 * d, a + .76 * d, a + .965 * d]
                first, middle, late_, last, end_ = way.held
                amp += [v * first, v * middle, v * (last if j == len(row) - 1 else late_), v * end_]
                vowel += [.3 * m, m, .84 * m, .35 * m]
            else:
                stamp += [a + .15 * d, a + .53 * d, a + .88 * d]
                amp += [v * .88, v, v * .86]
                vowel += [.63 * m, .88 * m, .7 * m]
        pitch[on], energy[on], aperture[on] = line, breath * np.interp(s, stamp, amp), np.interp(s, stamp, vowel) * breath
    live = np.isfinite(pitch)
    pitch = np.interp(t, t[live], pitch[live])
    return Airflow(blur(pitch, .004), blur(energy, .011), blur(aperture, .017))


def longer(f, seconds):
    k = round(seconds * RATE)
    return Airflow(np.pad(f.pitch, (0, k), "edge"), np.pad(f.weight, (0, k)), np.pad(f.mouth, (0, k)))


def close(line, low=.15, opening=.73, edge=.19, wet=.6, even=.62):
    """One person: herself, a shadow an octave down, and a softer copy a little to the side. even: under 1 brings the quiet words up."""
    line = replace(line, weight=line.weight ** even)
    x = None
    for seed, size, octave, mouth, late, gain, pan in [(341, .94, 0, opening, 0, 0, -.05), (147, .9, -1, 1.0, .016, 20 * np.log10(low), .13), (17, 1.08, 0, opening * .87, .023, -6.2, .34)]:
        y = sing(line, seed, size=size, octave=octave, opening=mouth, edge=edge)
        x = np.zeros((len(y), 2), "f") if x is None else x
        put(x, y, late, gain, pan)
    return space(x, wet)


def breaths(score, sung):
    """{section: [(((beat, midi, word), ...), the beat she lets go, how hard, how open the mouth)]} -> [(section, [(seconds, midi, seconds long, word)], weights, mouth)].
    Notes on a beat are leaned on and notes between the eighths are passed over."""
    out = []
    for name, rows in sung.items():
        for row, stop, w, mouth in rows:
            ts = [score.at(score.S(name), r[0], True) for r in row] + [score.at(score.S(name), stop)]
            strong = [w + (10 if r[0] % 1 == 0 else -8 if r[0] % .5 else 0) for r in row]
            out.append((name, [(t, r[1], e - t, r[2]) for t, e, r in zip(ts, ts[1:], row)], strong, mouth))
    return out


def of(lines, name):
    return [r for r in lines if r[0] == name]


def span(rows):
    return rows[0][1][0][0] - .3, rows[-1][1][-1][0] + rows[-1][1][-1][2] + .4


def lead(n, lines, how, way=WARM, late=0.0, squeeze=(-16, 1.75, 22, 145), rest=2.0, fade=.5, **sound):
    """lines: [(section, breath, weights, mouth)]. how: {section: (octave below, mouth, edge, level)}."""
    out = np.zeros((n, 2), "f")
    for name, (low, mouth, edge, vol) in how.items():
        mine = of(lines, name)
        a, z = span(mine)
        flow = performance([r[1] for r in mine], [r[2] for r in mine], [r[3] for r in mine], a, z - a, 841, late, way)
        y = fx(close(longer(flow, rest), low, mouth, edge, **sound), comp(*squeeze))
        put(out, trim(y * db(vol - level(y)), .02, fade), a)
    return out


PAIRS = dict(same=[(611, .85, .012, .97, 0), (977, -.85, .023, 1.04, 0)], above=[(433, .6, .02, .95, 0), (257, -.6, .03, .9, 0)], low=[(389, .5, .01, .92, -1), (199, -.5, .02, .96, -1)])


def people(score, lines, plan, way=WARM):
    """The same person again: either side of herself, a soft line over the top, or an octave down. plan: {section: {kind: dB}}."""
    out = np.zeros((score.N, 2), "f")
    for name, kinds in plan.items():
        rows = of(lines, name)
        a, z = span(rows)
        for kind, vol in kinds.items():
            groups = [[(t, score.above(m, t) if kind == "above" else m, d, w) for t, m, d, w in r[1]] for r in rows]
            for seed, pan, late, size, octave in PAIRS[kind]:
                flow = longer(performance(groups, [r[2] for r in rows], [r[3] for r in rows], a, z - a, seed, late, way), .6)
                y = sing(replace(flow, weight=flow.weight ** .5), seed, size=size, octave=octave, opening=.45 if kind == "above" else .6, edge=.04 if kind == "above" else .14)
                put(out, y, a, vol - 26, pan)
    return fx(band(out, 130, 9000), comp(-28, 3, 8, 110))
