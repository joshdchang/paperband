"""Exact beats for vowel placement. Pitch knots are in semitones, fractions in beats."""

import sys
import hashlib
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d as smooth
from .line import Line as Line
from .score import BEAT, SR, DIR, at

D = 512 / 44100


# Per consonant targets in ms. A slash delimits the onset, vowel and coda.
TIME = dict(
    s=102,
    z=87,
    t=86,
    d=67,
    sh=109,
    p=81,
    k=93,
    f=101,
    th=97,
    dh=59,
    g=75,
    b=66,
    m=89,
    n=81,
    ch=86,
    jh=77,
    r=68,
    phrase=72,
    w=72,
    y=65,
    ng=84,
    v=71,
    hh=72,
    dx=37,
)


def parse(sym):
    if sym == "-":
        return ([], [], [])
    pair = sym.split("/")
    if len(pair) == 1:
        return [], [sym], []
    assert len(pair) == 3, sym
    return [p.split(".") if p else [] for p in pair]


def performance(line, seed):
    rng = np.random.default_rng(seed)
    sy = [parse(x) for x in line.syllables.split()]
    t = np.array(line.hits) * BEAT + at(line.start)
    assert len(sy) + 1 == len(t), (line.name, len(sy), len(t))
    assert np.diff(t).min() > 0.075, line.name
    vel = rng.uniform(0.99, 1.082, len(sy))
    prec = np.array([sum(TIME.get(p, 45) for p in x[0]) * 0.001 for x in sy]) * vel
    prec = np.minimum(prec, np.r_[0.22, np.diff(t)[:-1] * 0.509])
    phones = []
    d = []
    start = t[0] - prec[0] - line.breath - 0.127

    def put(p, end):
        n = round((end - start) / D) - sum(d)
        if p == "SP" and n < 1:
            return
        phones.append(p)
        d.append(max(1, n))

    put("SP", start + 0.118)
    if line.breath > 0.02:
        put("AP", t[0] - prec[0] - 0.026)
        put("SP", t[0] - prec[0])
    for j, (a, v, b) in enumerate(sy):
        finish = t[j + 1] - (prec[j + 1] if j + 1 < len(sy) else 0.0)
        if not v:
            put("SP", finish)
            continue
        for i, p in enumerate(a):
            put(p, t[j] - (1 - (i + 1) / len(a)) * prec[j])
        coda = min(
            sum(TIME.get(p, 49) for p in b) * 0.001 * rng.uniform(1.05, 1.25),
            (finish - t[j]) * 0.51,
        )
        for i, p in enumerate(v):
            put(p, t[j] + (finish - coda - t[j]) * (i + 1) / len(v))
        for i, p in enumerate(b):
            put(p, finish - coda * (1 - (i + 1) / len(b)))
    put("SP", t[-1] + 0.19)
    grid = (start + (np.arange(sum(d)) + 0.5) * D - at(line.start)) / BEAT
    knots = np.array([float(x) for x in line.pitch.split()]).reshape(-1, 2)
    xp, h = knots.T
    assert np.all(np.diff(xp) > 0), line.name
    midi = PchipInterpolator(xp, h)(grid.clip(xp[0], xp[-1]))
    # Soft attack deviance, voiced motion and loss of breath at the end of a line.
    midi += 0.13 * smooth(rng.normal(size=len(grid)), 1.4) + 0.09 * smooth(
        rng.normal(size=len(grid)), 0.66
    )
    age = np.minimum(1, np.maximum(0, grid - line.hits[0]) * 0.76)
    midi += age * 0.096 * np.sin(15.47 * grid + 0.63 * np.sin(grid * 3))
    # Stress the open vowels. The preparatory dip and small overshoot are tied
    # to the speed of the approach, never to a looped vibrato oscillator.
    real = line.name[0] not in ("d", "u", "e", "h", "l")
    intimate = line.mode in ["low", "head"]
    for pos, (pre, vowel, tail) in enumerate(sy):
        if not vowel:
            continue
        dt = (grid - line.hits[pos]) * BEAT
        width = (line.hits[pos + 1] - line.hits[pos]) * BEAT
        depth = (1.15 if width > 0.27 else 0.64) * (0.86 if real else 0.45)
        if pos == 0:
            depth *= 1.42
        midi -= (
            depth * rng.uniform(0.41, 1.39) * np.exp(-0.5 * ((dt + 0.024) / 0.038) ** 2)
        )
        midi += (
            depth * rng.uniform(0.06, 0.39) * np.exp(-0.5 * ((dt - 0.076) / 0.042) ** 2)
        )
        if width > 0.42:
            midi += (
                np.clip((dt - 0.17) * 5, 0, 1)
                * np.clip((width - dt) * 11, 0, 1)
                * (0.104 if intimate else 0.18)
                * np.sin(dt * rng.uniform(27, 39))
            )
    midi -= np.clip((grid - line.hits[-1] + 0.227) / 0.196, 0, 1) ** 1.32 * rng.uniform(
        0.61, 1.63
    )
    midi = smooth(midi, 0.83)
    mood = (
        line.attitude
        + 0.064 * (midi - np.percentile(midi, 64))
        + 0.144 * np.sin(grid * 3.05 + 0.17)
    )
    mood -= 0.36 * np.clip(1 - (t[-1] - at(line.start) - grid * BEAT) / 0.242, 0, 1)
    return start, phones, np.array(d), midi, smooth(np.clip(mood, -0.84, 0.84), 2.0)


def path(line, steps=23):
    return DIR / (
        line.name
        + "-"
        + hashlib.sha1(repr((line, steps, 9)).encode()).hexdigest()[:10]
        + ".npz"
    )


def sing(line, steps=23):
    import soxr
    from tools.benchmarks.war_voice import synth, tiger

    dst = path(line, steps)
    if dst.exists():
        return
    seed = 8020 + sum((i + 1) * ord(c) for i, c in enumerate(line.name))
    tiger.ort.set_seed(seed)
    start, phones, d, midi, effort = performance(line, seed)
    x = synth(phones, d, midi, line.mode, effort, line.color, steps)
    env = np.repeat(
        [0.008 if p == "SP" else 0.55 if p == "AP" else 1.0 for p in phones], d
    )
    x *= np.interp(
        np.arange(len(x)) / 512 - 0.5, np.arange(len(env)), smooth(env, 1.16)
    )
    x[:1600] *= np.linspace(0, 1, 1600)
    x[-1150:] *= np.linspace(1, 0, 1150)
    z = soxr.resample(x, 44100, SR, quality="VHQ")
    assert np.isfinite(z).all() and z.std() > 0.001
    np.savez(dst, i=round(start * SR), x=z, midi=midi, effort=effort)
    print(line.name, len(z), round(float(np.max(abs(z))), 3), flush=True)


if __name__ == "__main__":
    from .words import all_lines

    inp = sys.argv[1:]
    for line in all_lines():
        if not inp or any(line.name.startswith(k) for k in inp):
            sing(line)
