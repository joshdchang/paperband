"""A steel-string guitar from recordings of its strings: every fret of every string at three strengths (banks/flattop).

    y = render(plucks, grips, tuning, samples, seed)        plucks: guitar.Pluck, grips: [(seconds, six notes, None where nobody holds one)]

What makes separate recordings one instrument:
- a note is never the same recording as the last one on its string: the frets beside it, moved a semitone or two, are its other takes
- a string rings until something stops it, and then its top goes before its body does
- every string hears the other five through the bridge and rings along (resonance.py's strings, with nobody plucking them)
- how hard it is played decides the tone, not which file it came from: every note is brought to the brightness its force asks for. Left as recorded, a run of even notes jumped between
  a dull guitar and a sharp one, and a listener heard "separate sampled sounds combined"
- fingers and wood: the recordings are nearly bare string, heard as "an electric, amplified twang". The touch on the string and the box under it come from the string model
- no two strokes meet the strings at the same angle or the same place
- hammered, pulled and slid notes keep the string's own vibration and get no new pick"""
import json
from functools import lru_cache

import numpy as np
import soundfile as sf
import soxr
from scipy.signal import butter, fftconvolve, oaconvolve, sosfilt

from .. import BANKS
from ..sound import SR, band, db, hz
from . import resonance, steel

LOUD = np.array([.17, .66])  # the force where the next strength begins
# What stands between a string and the listener, drawn by hand: (Hz, dB). The recordings were made close to the sound hole: over a middle string the octave from
# 125 Hz is 15 to 30 dB louder than the one from 1 kHz. Four guitars he loves are nearly level from 200 Hz to 2 kHz and then fall away.
MIC = dict(
    warm=[(40, -30), (75, -13), (110, -8), (170, -8), (240, -6.5), (350, -1), (600, 4.5), (1000, 9), (1800, 11), (2800, 10), (4000, 5), (5500, -1), (8000, -4), (12000, 0), (20000, -14)],
    open=[(40, -34), (75, -17), (110, -11), (170, -10), (240, -7), (350, -1.5), (600, 4), (1000, 8.5), (1800, 11.5), (2800, 12), (4000, 10.5), (5500, 8), (8000, 5), (12000, 1), (20000, -14)])


@lru_cache(None)
def index():
    return json.loads((BANKS / "flattop" / "index.json").read_text())


@lru_cache(None)
def mic(kind, size=2048):
    """The drawn curve as a filter that starts at once."""
    f = np.fft.rfftfreq(size * 4, 1 / SR)
    at, g = zip(*MIC[kind])
    c = np.fft.irfft(np.log(10 ** (np.interp(np.log2(np.maximum(f, 20)), np.log2(at), g) / 20)))
    w = np.zeros_like(c)
    w[0], w[1: len(c) // 2], w[len(c) // 2] = 1, 2, 1
    h = np.fft.irfft(np.exp(np.fft.rfft(c * w)))[:size]
    h[-400:] *= np.linspace(1, 0, 400)
    return h.astype("f")


@lru_cache(400)
def note(string, layer, fret_note, midi, kind):
    """One recording, moved to the note that is wanted and heard through the microphone, its first quarter second at a fixed loudness."""
    x, _ = sf.read(BANKS / "flattop" / f"{string}{layer}_{fret_note}.flac", dtype="float32")
    r = 2 ** ((midi - fret_note - index()[f"{string}{layer}_{fret_note}"]["cents"] / 100) / 12)
    x = soxr.resample(x, SR * r, SR) if abs(r - 1) > 1e-5 else x
    x = fftconvolve(x, mic(kind))[: len(x)].astype("f")
    return x * (.05 / (np.sqrt((x[240: 240 + SR // 4] ** 2).mean()) + 1e-9))


@lru_cache(400)
def shine(string, layer, fret_note, midi, kind):
    """How much there is of a note from 1 to 3 kHz, and over 3 kHz, in dB against what is under 1 kHz, from just after the touch."""
    x = note(string, layer, fret_note, midi, kind)[round(.02 * SR): round(.32 * SR)]
    p = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    low, mid, top = (10 * np.log10(p[(f >= a) & (f < b)].sum() + 1e-12) for a, b in ((70, 1000), (1000, 3000), (3000, 9000)))
    return mid - low, top - low


def onepole(x, hz_, kind="lowpass"):
    return sosfilt(butter(1, hz_, kind, fs=SR, output="sos"), x).astype("f")


def bent(x, semitones):
    """x with its pitch moved over time: semitones, one value for each sample of the answer."""
    k = np.cumsum(2 ** (semitones / 12)) - 1
    return np.interp(k, np.arange(len(x)), x, right=0).astype("f")


def render(plucks, grips, tuning, n, seed, kind="warm", pick=.55, ring=1.0):
    """One guitar, one channel. pick: how much of the tip is heard, 0 a soft thumb, 1 a plectrum. ring: how much the other strings join in."""
    rng = np.random.default_rng(seed)
    six, last, touch = np.zeros((6, n), "f"), {}, np.zeros(n, "f")
    before, angle, place = -1, 0., .18
    for e in sorted(plucks, key=lambda p: p.start):
        if e.start - before > .045:  # a new stroke: the hand has turned a little, moved a little along the string
            angle = .55 * angle + rng.normal(0, 1.5)
            place = float(np.clip(.18 + .6 * (place - .18) + rng.normal(0, .018), .11, .27))
            if not (e.legato or e.slid):
                u = np.arange(5000) / SR
                box = sum(w * np.cos(2 * np.pi * u * f + rng.uniform(-2, 2)) * np.exp(-u * r) for f, r, w in ((101, 38, .5), (187, 60, .7), (223, 50, .5), (391, 80, .5), (640, 120, .35)))
                _add(touch, box * np.minimum(u / .003, 1), e.start - .004, .05 * e.force ** .9 * rng.uniform(.6, 1.2))
        before = e.start
        s, soft = e.string, e.legato or e.slid
        force = e.force * (.62 if soft else 1)
        layer = 1 + int(np.searchsorted(LOUD, force * rng.uniform(.93, 1.08)))
        near = sorted((abs(m - e.note) + rng.uniform(0, 1.6), m) for m in range(e.note - 2, e.note + 3) if f"{s}{layer}_{m}" in index() and (layer, m) != last.get(s))
        if not near:  # above the last fret that was recorded
            near = [(0, max(int(k[3:]) for k in index() if k.startswith(f"{s}{layer}_")))]
        last[s] = (layer, near[0][1])
        x = note(s, layer, near[0][1], e.note, kind)
        long = round((e.stop - e.start + 3.2 * e.release) * SR)
        y = x[(2400 if soft else 0):][:long].copy()
        t = np.arange(len(y), dtype="f") / SR
        have = shine(s, layer, near[0][1], e.note, kind)
        hard = np.log2(force / .3) + angle / 6
        want = (-10.5 + 4.5 * hard - .5 * (s < 3), -20 + 6.5 * hard - 1.5 * (s < 3))
        mid, top = (float(np.clip(w - h, -14, 12)) for w, h in zip(want, have))
        over = y - onepole(onepole(y, 1100), 1100)
        air = over - onepole(onepole(over, 3000), 3000)
        y = y - over + (over - air) * db(mid) + air * db(top)
        gap = SR / hz(e.note) * place  # where it is picked: what has a still point there is missing
        if gap > 2:
            y -= .35 * np.interp(np.arange(len(y)) - gap, np.arange(len(y)), y, left=0).astype("f")
        if soft:
            y[: 170] *= np.linspace(0, 1, min(170, len(y)), dtype="f")[: len(y)]
            y *= np.interp(t, [0, .03, .2], [.7, .82, 1]).astype("f")
        else:
            edge = y - onepole(y, 2300)
            y -= edge * ((1 - pick) * np.exp(-t / .014)).astype("f")
        fall = np.zeros(len(y))
        if e.slid:
            fall = -e.slid * (1 - np.clip(t / (.035 + .022 * abs(e.slid)), 0, 1)) ** 1.4
        elif not e.legato:
            fall = .10 * force * np.exp(-t / .05)  # a plucked string starts a little sharp
        if np.abs(fall).max() > .004:
            y = bent(np.pad(y, (0, 2400)), fall)[: len(y)]
        if e.mute:
            y = onepole(y, 1500 + 2500 * (1 - e.mute)) * np.exp(-t * 22 * e.mute).astype("f")
        # Skin on a ringing string takes the top in a few milliseconds and the body more slowly.
        off = np.maximum(0, t - (e.stop - e.start))
        if off[-1:].any():
            body = onepole(y, 500)
            y = body * np.exp(-off / (e.release * .75)).astype("f") + (y - body) * np.exp(-off / (e.release * .3)).astype("f")
            y[-64:] *= np.linspace(1, 0, min(64, len(y)), dtype="f")
        a = round(e.start * SR) - 240 * (not soft)
        if a < 0:
            y, a = y[-a:], 0
        y = y[: max(0, n - a)]
        six[s, a: a + len(y)] += y * (force / .32) ** 1.05
        if not soft:
            _add(touch, steel.contact(e, rng), e.start - .007, (.35 + .5 * pick) * rng.uniform(.5, 1.3))
    direct = six.sum(0) + onepole(onepole(touch, 5200), 7000)
    wood = oaconvolve(direct, steel.plate(0))[:n].astype("f")
    direct = .45 * direct + .55 * wood + .55 * onepole(onepole(direct, 260), 260)  # and the air in the box
    if not ring:
        return direct
    along = np.zeros(n, "f")
    for s in range(6):
        ctl = held(grips, tuning, n, s)
        feed = band(direct - six[s], 95, 5000) * (.0052 * 190 / hz(tuning[s]))
        along += resonance.wire(feed, ctl, s) - feed
    return direct + ring * band(along, 100, 5500)


def _add(out, y, t, g):
    a = round(t * SR)
    if a < 0:
        y, a = y[-a:], 0
    if a < len(out):
        out[a: a + len(y)] += (g * y[: len(out) - a]).astype("f")


def held(grips, tuning, n, s):
    """For the strings that ring along: their pitch and how fast they lose it, 32 samples a row."""
    rows = (n + resonance.STEP - 1) // resonance.STEP + 1
    pitch, loss = np.full(rows, float(tuning[s])), np.full(rows, 225.0)
    for t, grip in grips:
        k = max(0, round(t * SR / resonance.STEP))
        loss[k:] = 225 if grip[s] is None else 1.5 + .2 * (5 - s)
        if grip[s] is not None:
            pitch[k:] = grip[s]
    f = hz(pitch)
    return np.ascontiguousarray(np.column_stack([SR / f, np.exp(-loss / f), .053 * (174 / f) ** .64 * (1 - .045 * s), np.zeros(rows)]), "f")
