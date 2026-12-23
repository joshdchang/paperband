"""Six steel string registers excited by pick pressure and contact speed."""

from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy import signal

from ...sound import band, db
from ... import SR
from ...sound import add, fade, filtered_noise, hz, modes

STIFF = np.array([0.000109, 0.000072, 0.000041, 0.000032, 0.000024, 0.000018])  # how far each string's overtones run sharp


@lru_cache(None)
def registers():
    with np.load(Path(__file__).with_name("steel.npz")) as p:
        return p["level"] * 0.25, p["decay"] * 0.05, p["tuning"].astype(float)


# This guitar's top, and a register with one wound string more than the notes it was measured from: where the first four overtones of each string stand, dB.
FIRST, SECOND = (-28.9, -27.9, -23.5, -21.0, -22.3, -27.6), (-30.3, -33.2, -37.5, -40, -43.2, -42)
THIRD, FOURTH = (-33, -39, -45, -50, -47, -48), (-39, -42, -46, -49, -49, -47)  # at least
SPRUCE = ((100, 220, 350, 445, 630, 915, 1390, 1800, 2580, 3750, 5240, 8410, 13700), (-2.6, .3, -1, -3.1, -.8, 3.9, 5.45, 4.31, 6.28, 9.05, 10.56, 9.62, 3.6))
PICK = ((60, 150, 300, 630, 1050, 1850, 3300, 5300, 7200, 11000, 17000), (-1, .36, 0, -1.1, .1, 1.3, .2, -1.4, -3.4, -8, -14))


def ladder(e, hand, rng, fret):
    """Every overtone of one note, a row each: (Hz, how strong, how fast it dies, where it starts). And which overtone each one is."""
    s, v, fund = e.string, e.force, hz(e.note)
    k = np.arange(1, min(85, int(15000 / fund) + 1))
    levels, rates, tuning = registers()
    stiff = STIFF[s] * 2 ** (fret / 10.9) * (.94 if hand == 1 else 1.04)
    f = k * fund * np.sqrt(1 + stiff * (k ** 2 - 1))
    k, f = k[f < 21000], f[f < 21000]  # a stiff string runs sharp, and the note may still be bent up from here
    r = len(k)
    detune = tuning[s, :r] * np.minimum(.32, k * .04)
    f *= np.exp2((np.clip(detune, -6, 6) + rng.normal(0, .74, r)) / 1200)
    lv = levels[s, :r].copy()
    lv[0], lv[1], lv[2], lv[3] = FIRST[s], SECOND[s], max(lv[2], THIRD[s]), max(lv[3], FOURTH[s])
    lv += np.interp(f, *SPRUCE)
    # how far the pick is from the bridge leaves out every so many overtones, most of all high up and on upstrokes
    pluck = (.173 if hand else .211) * 2 ** (fret / 12) * rng.uniform(.91, 1.12)
    missing = .48 + .78 * np.abs(np.sin(np.pi * k * pluck))
    missing[:2] = 1.
    lv += np.interp(f, *PICK)
    lv += np.interp(f, [250, 1500, 6500], [0, 1, 1.7]) * ((v - .75) * 2.4 + (hand - .5) * 1.23)
    lv += rng.normal(0, .91, r)
    decay = rates[s, :r].copy() * rng.uniform(.87, 1.09, r)
    decay *= np.interp(f, [300, 1000, 4700, 10200], [1., 1.02, .97, 1.12])
    decay[0] = rng.uniform(1.85, 2.35) + .36 * (s == 3) + 1.58 * (s < 2)
    decay += e.mute * (8. + .00094 * f)
    phase = -np.pi * k * pluck + rng.normal(0, .38, r) + np.pi * (not e.down)
    if e.legato:
        lv -= np.interp(f, [200, 1800, 5700, 9400], [.6, 2.3, 6.5, 9.7])
    return np.column_stack((f, db(lv) * missing * np.exp(.073 * decay), decay, phase)), k


def sideways(rows, rng):
    """The same string moving the other way across, a hair out of tune: the two beat slowly against each other as it rings."""
    out = rows[rows[:, 0] < 3850].copy()
    out[:, 0] *= rng.choice([-1., 1.]) * rng.uniform(.00082, .0022) + 1
    out[:, 1] *= rng.uniform(.19, .45, len(out))
    out[:, 2] *= rng.uniform(.55, .87, len(out))
    out[:, 3] += rng.uniform(.49, 2.92, len(out))
    return out


def pulled(e, hand, rng, fret, t):
    """Cents from the note at each moment: a string struck hard starts sharp, a hammered one arrives from the fret before, and no finger is still."""
    offset = (-2.32, 1.09, -1.62, .45, 1.65, -.51)[e.string] * (-1 if hand else 1)
    offset += (-1.96 if hand else 1.93) + rng.normal(0, 1.18) + .37 * fret
    bend = offset + e.force * rng.uniform(11, 29) * np.exp(-t / .035) + e.force * 3.3 * np.exp(-t / .14)
    if e.legato:
        bend += (-54. if e.down else 47.) * np.exp(-t / .022)
    bend += np.minimum(1, t * 3.7) * rng.uniform(1.1, 3.7) * np.sin(t * 22.43 + rng.uniform(-3, 3))
    return bend


def edge(rows, k, e):
    """What is only there while it is struck: short, bright, and gone before the note rings."""
    out = rows[(rows[:, 0] > 910) & (rows[:, 0] < 11000)].copy()
    out[:, 0] *= 1 + .006 * np.sin(k[: len(out)] * 1.37 + rows[0, 3])
    out[:, 1] *= .94 * (.47 + e.force ** 2 * (1.85 if e.down else 1.12))
    out[:, 2] += 12. + 17. * e.force
    out[:, 3] += 1.4
    return out


def voice(e, hand, rng, open_notes):
    """One note of one string."""
    n, s, v, fret = round((e.stop - e.start) * SR), e.string, e.force, e.note - open_notes[e.string]
    rows, k = ladder(e, hand, rng, fret)
    other = sideways(rows, rng)
    bend = pulled(e, hand, rng, fret, (np.arange((n + 95) // 96) + .5) * 96 / SR)
    y = modes(n, np.vstack([rows, other, edge(rows, k, e)]), np.exp2(bend / 1200))
    tip = max(.52, 1.31 - .83 * v) if e.down else .94
    fade(y, tip * (.0071 if s < 2 else .0027 if s < 4 else .00131), e.release)
    if s < 4 and v > .44:  # a slack wound string may just touch a fret where it swings furthest
        k = min(n, round(.078 * SR))
        loud = max(abs(y[:k]).max(), .001)
        pressure = np.maximum(0., y[:k] / loud - .61 + .19 * v - np.arange(k) * 3 / SR)
        y[:k] += loud * .75 * band(pressure, 1380, 7790)
    return y * v ** 1.13


def brush(e, rng):
    """Back of the nail scraping up the ribbed winding before a stroke."""
    length = rng.uniform(0.067, 0.126)
    n = round(length * SR)
    t = np.linspace(0, 1, n)
    pressure = np.sin(t * np.pi) ** 1.3
    release = np.exp(-0.5 * ((t - 0.67) / 0.217) ** 2)
    # Two broadband contacts and a series of close twangs as the fingernail
    # clears the steel. Pressure and speed are coupled to the next attack.
    bands = filtered_noise(rng, n, 2430, 7850)
    low = filtered_noise(rng, n, 470, 2650)
    rub = filtered_noise(rng, n, 5800, 10710)
    speed = (711 + 1849 * np.sin(t * np.pi * 0.83) ** 1.8) * (
        1 + 0.41 * rng.standard_normal(n)
    )
    j = np.cumsum(2 * np.pi * speed / SR)
    ridge = np.sin(j) + 0.26 * np.sin(2.05 * j)
    # The pressure changes as the edge crosses successive windings.
    edge = (
        0.76 + 0.17 * np.sin(t * 28.4 + 2 * np.sin(t * 13.0)) + 0.08 * np.sin(t * 56.0)
    )
    signal = (
        (0.92 * bands + 0.24 * rub) * release + (0.83 * low + 0.52 * ridge) * pressure
    ) * edge
    return fade(signal * rng.uniform(0.87, 1.21) * e.force**0.62, 0.009, 0.013)


def contact(e, rng):
    # Broadband rubbing lasts through the winding contact, with a shorter
    # hard edge as the pick springs into its next position.
    speed = rng.uniform(0.79, 1.22)
    n = round(0.075 * SR)
    t = np.arange(n) / SR - 0.007
    wood = filtered_noise(rng, n, 212, 1620)
    scrape = filtered_noise(rng, n, 1660, 5650)
    edge = filtered_noise(rng, n, 4750, 10950)
    velocity = np.interp(t, [-0.007, -0.001, 0.004, 0.01], [610, 1310, 2270, 4500])
    wire = np.sin(np.cumsum(2 * np.pi * velocity / SR))
    release = np.where(
        t < 0, np.clip((t + 0.007) / 0.007, 0, 1), np.exp(-t / (0.0109 * speed))
    )
    tip = np.exp(-abs(t - 0.0002) / (0.0056 * speed))
    slap = 0.0071 * np.exp(-(((t + 0.00031) / 0.00043) ** 2)) - 0.0041 * np.exp(
        -(((t + 0.0018) / 0.00151) ** 2)
    )
    sound = release * (0.007 * wood + 0.0035 * scrape + 0.0029 * edge) + tip * (
        0.0062 * scrape + 0.0048 * edge
    )
    if e.string < 4:
        sound += 0.0035 * wire * tip
    return fade(
        (sound + slap) * rng.uniform(0.84, 1.23) * e.force**0.85, 0.001, 0.008
    )


def shift(dst, move, rng):
    t, v, prev, new = move
    fingers = [
        i for i, (p, q) in enumerate(zip(prev, new)) if p and q and p != q and i < 4
    ]
    if not fingers:
        return
    i = fingers[0]
    dur = rng.uniform(0.061, 0.108)
    u = np.arange(round(SR * dur)) / SR
    tension = 934 + 112 * i + rng.normal(0, 103)
    pulse = (
        tension
        * (1 + 0.53 * np.sin(np.pi * u / dur))
        * (1 + 0.21 * rng.standard_normal(len(u)))
    )
    phase = np.cumsum(2 * np.pi * pulse / SR)
    rub = filtered_noise(rng, len(u), 840, 4360)
    z = (rub + 0.91 * np.sin(phase) + 0.35 * np.sin(phase * 2)) * np.sin(
        np.pi * u / dur
    ) ** 2
    add(dst, z, t, 0.00204 * v * rng.uniform(0.47, 1.21))


@lru_cache(2)
def plate(hand):
    rng = np.random.default_rng(5784 + hand)
    x = np.zeros(round(0.141 * SR))
    x[0] = 1
    ir = 0.92 * x.copy()
    for f, q, g in [
        (102, 7, 0.56),
        (176, 14, 0.39),
        (209, 19, 0.27),
        (237, 16, 0.35),
        (268, 17, 0.24),
        (350, 16, 0.34),
        (451, 27, 0.45),
        (511, 26, 0.42),
        (680, 27, 0.31),
        (773, 31, 0.39),
        (1127, 27, 0.24),
    ]:
        a, b = signal.iirpeak(f * (1.038 if hand else 0.992), q, fs=SR)
        ir += g * signal.lfilter(a, b, x)
    for f in np.geomspace(1210, 12780, 64):
        a, b = signal.iirpeak(f * rng.uniform(0.97, 1.04), rng.uniform(21, 52), fs=SR)
        ir += rng.choice([-1, 1]) * rng.uniform(0.14, 0.43) * signal.lfilter(a, b, x)
    return ir.astype("f")
