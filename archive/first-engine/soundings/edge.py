"""Driven rhythm guitars. The two hands make different choices from one accent map."""

from functools import lru_cache
import json
import re
import numpy as np
import soundfile as sf
import soxr
from scipy import signal
from scipy.ndimage import uniform_filter1d

from . import ASSETS, SR
from .dsp import db, put, room, trim, band, render_voice

_BANK = ASSETS / "edge"
_INFO = json.loads((_BANK / "takes.json").read_text())
_PITCH = {v["note"]: k.split("_")[0] for k, v in _INFO.items() if "note" in v}
_NATURAL = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


@lru_cache(maxsize=64)
def _read(key):
    z, r = sf.read(_BANK / (key + ".flac"), dtype="float32")
    if r != SR:
        raise ValueError("The electric-guitar bank needs 48 kHz audio")
    z.flags.writeable = False
    return z


def _tonic(bar):
    """Work from guitar pitch classes. Keep the tuning of the written inversion."""
    pcs = {p % 12 for p in bar["voicing"] if p >= 0}
    code = re.match("([A-G])([#b]?)", bar["chord"])
    if code:
        root = (_NATURAL[code[1]] + {"b": -1, "#": 1, "": 0}[code[2]]) % 12
        if root in pcs:
            return root
    return min(pcs, key=lambda p: ((p + 7) % 12 not in pcs, p != bar["root"] % 12, p))


def _shapes(bar):
    r = _tonic(bar)
    c = {p % 12 for p in bar["voicing"] if p >= 0}
    root = 38 + (r - 38) % 12
    fifth = root + 7
    if fifth % 12 not in c:
        fifth = min(
            (p for p in range(root + 3, root + 11) if p % 12 in c),
            key=lambda p: abs(p - root - 7),
            default=root + 12,
        )
    # The low player leaves the third to the open upper strings and bass.
    low = tuple(dict.fromkeys([root, fifth, root + 12]))
    third = next((v for v in (4, 3, 5, 2) if (r + v) % 12 in c), 0)
    mid = 50 + (r - 50) % 12
    top = mid + third
    if top > 66:
        top -= 12
    anchor = 50 + (fifth - 50) % 12
    high = tuple(sorted(set((anchor, mid, top))))
    color = next(
        (
            p
            for p in (r + 11, r + 10, r + 2, r + 9)
            if p % 12 in c and p % 12 not in {u % 12 for u in high}
        ),
        None,
    )
    if color is not None:
        high = tuple(sorted((*high, 56 + (color - 56) % 12)))
    return low, high


def _echo_pitch(p):
    """Keep the answering note within one octave without changing its pitch class."""
    return 63 + (p - 63) % 12


def _pluck(p, rr, span, hard, side, accent):
    """Bend under the pick. Let the overshoot settle before the amp sustains it."""
    nearest = min(_PITCH, key=lambda k: abs(k - p))
    key = f"{_PITCH[nearest]}_{'f' if hard else 'mf'}_rr{rr}"
    info = _INFO[key]
    n = int(round(SR * span))
    step = 64
    t = np.arange((n + step - 1) // step + 1, dtype=np.float64) * step / SR
    drift = 3.7 if side else -2.3
    settle = (7.6 if hard else 3.5) * np.exp(-t / 0.074)
    offset = (p - nearest) * 100 + drift - 0.79 * info["cents"] + settle
    motion = (0.68 if side else 1.08) * np.sin(t * 21.87 + 0.4 * p)
    speed = np.exp2((offset + motion) / 1200.0)
    strength = np.clip(-info["tail_db"] * 0.42, 4.2, 10.0)
    hold = np.interp(
        t,
        [0, 0.038, 0.18, 0.47, 1.31, 2.6, 4.0],
        [0.0, -0.5, 1.4, 2.9, strength * 0.80, strength, strength + 0.7],
    )
    v = db(hold + accent - 16.4 - info["attack_rms_db"])
    z = render_voice(_read(key), np.stack((speed, v), axis=1), step, n)
    return trim(z, 0.00045, min(span * 0.31, 0.086))


@lru_cache(maxsize=2)
def _cabinet(side):
    """Build a minimum-phase speaker response with small off-axis cone returns."""
    n = 4096
    f = np.fft.rfftfreq(n, 1 / SR)
    hz = [
        0,
        39,
        61,
        92,
        113,
        162,
        235,
        332,
        443,
        520,
        677,
        850,
        1024,
        1137,
        1363,
        1766,
        2080,
        2380,
        2470,
        2730,
        3010,
        3370,
        3650,
        3920,
        4250,
        4560,
        5120,
        5700,
        6660,
        8000,
        11000,
        24000,
    ]
    response = [
        -64,
        -40,
        -16,
        -2,
        3.9,
        1.1,
        -1.0,
        -0.5,
        -2.7,
        -1.8,
        -4.8,
        -3.7,
        -2.0,
        -4.5,
        -1.2,
        1.6,
        -1.7,
        0.9,
        -2.7,
        -1.6,
        1.1,
        -1.3,
        -4.1,
        -2.2,
        -5.1,
        -8.7,
        -15,
        -24,
        -25,
        -36,
        -53,
        -70,
    ]
    dbs = np.interp(f * (1.043 if side else 0.992), hz, response)
    dbs += np.interp(
        f,
        [0, 144, 232, 394, 601, 1000, 1690, 2560, 3200, 4870, 16000],
        [0, -0.6, -2.66, -1.83, -0.4, -0.53, 1.12, 3.61, 3.97, 2.4, 0.0],
    )
    dbs -= np.interp(
        f,
        [0, 750, 3100, 4750, 24000],
        [0, 0, 1.9 if side else -0.7, 3.01 if side else 0.3, 0],
    )
    # Leave space for the bass attack without taking weight out of the low D.
    dbs -= np.interp(f, [125, 175, 214, 250, 345], [0.0, 0.84, 1.11, 0.86, 0.0])
    logamp = dbs * np.log(10) / 20.0
    ceps = np.fft.irfft(logamp)
    ceps[1 : n // 2] *= 2
    ceps[n // 2 + 1 :] = 0
    ir = np.fft.irfft(np.exp(np.fft.rfft(ceps)))[:1300]
    for delta, value in (
        [(12, -0.19), (26, 0.122), (79, -0.116), (138, 0.109)]
        if side
        else [(9, -0.172), (34, 0.14), (66, -0.132), (169, 0.106)]
    ):
        ir[delta:] += ir[:-delta] * value
    ir[-420:] *= np.linspace(1, 0, 420) ** 2
    return ir.astype("f")


def _amp(x, side, force):
    """Drive the amp as a chord, so the ringing strings interact at the input."""
    # The input stage runs at twice the sample rate. Low notes are filtered
    # before the first gain stage and restored in the resonant loudspeaker.
    clean = band(x, 80 if side else 93, 7400)
    pre = clean + 1.08 * band(clean, 1270, 6420)
    y = soxr.resample(pre, SR, SR * 2, quality="MQ")
    bias = 0.084 if side else 0.116
    y = np.tanh(y * force + bias) - np.float32(np.tanh(bias))
    y = soxr.resample(y, SR * 2, SR, quality="MQ")[: len(x)]
    y = band(y, 103, 9910)
    y = np.tanh(y * (1.36 if side else 1.84) + 0.11) - np.float32(np.tanh(0.11))
    sag = uniform_filter1d(abs(y), size=round(SR * 0.069))
    y *= 1.0 / (1.0 + sag * 0.99)
    y = signal.oaconvolve(y, _cabinet(side))[: len(x)]
    y = 0.83 * y + 0.49 * band(y, 1610, 5380)
    return band(y, 122 if side else 94, 6440, 2)


def _rhythm(bar, phase, side):
    offsets = list(bar["accents"])
    if not offsets or bar.get("cut", 4) <= 0:
        return []
    section = bar["section"]
    if section == "rise":
        if phase < 2:
            return [(offsets[0], -1.0)]
        return [(q, 0 if not idx else -1.93) for idx, q in enumerate(offsets[:2])]
    if section == "breath":
        return [(offsets[0], 0.0)]
    if side:
        # Let the high part bloom through the spaces in the downstrokes.
        if section == "crest" and len(offsets) > 2:
            return [(offsets[0], 0.0), (offsets[-1], -3.36)]
        return [(offsets[0], 0.0)]
    if section == "flood" and phase == 0:
        offsets = offsets[:1]
    if section == "flood" and phase % 2 == 0:
        offsets = offsets[:2]
    if section == "crest" and phase == 2:
        offsets = offsets[:1]
    return [
        (v, 0.0 if j == 0 else (-2.58 if j == 1 else -3.46))
        for j, v in enumerate(offsets)
    ]


def _ringing(p, rr, span, side):
    """A sustained upper note becomes feedback as the player turns toward the amp."""
    nearest = min(_PITCH, key=lambda k: abs(k - p))
    key = f"{_PITCH[nearest]}_mf_rr{rr}"
    info = _INFO[key]
    n = round(span * SR)
    step = 64
    t = np.arange((n + step - 1) // step + 1) * step / SR
    peak = np.clip((t - 0.12) / 0.67, 0, 1)
    bend = np.interp(
        t / float(span),
        [0, 0.08, 0.27, 0.45, 0.71, 0.91, 1.0],
        [-0.54, -0.09, 0.015, 0.06, 0.014, -0.05, -0.32],
    )
    bend += 0.086 * np.sin(t * 26 + rr * 0.4 + 1.8 * np.sin(3.64 * t)) * peak
    rate = np.exp2((p - nearest + (-info["cents"] + 3.2 * side) * 0.01 + bend) / 12.0)
    controls = np.stack([rate, db(np.minimum(t * 10.03, 16.0))], axis=1)
    x = render_voice(_read(key), controls, step, n, 840)
    f = 440 * 2 ** ((p - 69) / 12.0)
    direct = band(x, f * 0.81, f * 1.281, 3)
    shimmer = band(x, f * 1.67, f * 2.31, 2)

    def level(z):
        u = uniform_filter1d(z.astype("d") ** 2, size=round(0.108 * SR))
        return z / (
            np.sqrt(np.maximum(u, 0.0)) + max(np.sqrt(np.max(u)) * 0.11, 0.0001)
        )

    # The hand lets a touch harmonic float above the fretted note.
    k = np.linspace(0.0, 1.0, n, dtype="f")
    y = level(direct) * (0.86 - 0.36 * k) + level(shimmer) * (0.06 + 0.25 * k)
    return trim(y.astype("f"), span * 0.44, span * 0.29)


def _play_phrase(song, at, bars, first, last, frame0, count):
    """One complete passage. No ambient tail from a muted chord crosses a cut."""
    section = bars[first]["section"]
    pair = np.zeros((count, 2), "f")
    air = np.zeros_like(pair)
    for side in [0, 1]:
        random = np.random.default_rng(
            np.random.SeedSequence([song["seed"], 1831, side, first])
        )
        drift = random.uniform
        raw = np.zeros(count, "f")
        for i in range(first, last):
            b = bars[i]
            q = i * 4
            stop = at(q + b.get("cut", 4))
            strikes = _rhythm(b, i - first, side)
            shape = _shapes(b)[side]
            if (
                side
                and b["section"] in ("crest", "flood", "rise")
                and (i - first) % 2 == 0
            ):
                span = stop - at(q)
                if span > 1.35:
                    top = shape[-1] + (12 if shape[-1] < 61 else 0)
                    # An overtone in the first chord rises in the space left by the right hand.
                    start = at(q) + 0.214
                    ring = _ringing(top, 1 + (i // 2) % 2, span - 0.14, side)
                    v = (
                        -30.57
                        if b["section"] == "crest"
                        else -34.0
                        if b["section"] == "flood"
                        else -37.2
                    )
                    _add(raw, ring * db(v), round(start * SR) - frame0)
                    put(air, ring, start - frame0 / SR + 0.39, v + 8.0, -0.61)
            for j, (offset, gain) in enumerate(strikes):
                t = at(q + offset)
                end = (
                    at(q + strikes[j + 1][0]) + 0.026 if j + 1 < len(strikes) else stop
                )
                if end - t < 0.112:
                    continue
                hard = b["section"] not in ("rise", "breath") and (not j or not side)
                if i == first and not j and not side:
                    rake = _read("muted1_rr2")
                    _add(
                        raw,
                        trim(rake[:4720], 0.00083, 0.051) * 0.223,
                        round(t * SR) - frame0 - 788,
                    )
                arpeggio = bool(j and not side and ((i - first + j) % 2 == 0))
                for k, p in enumerate(reversed(shape) if arpeggio else shape):
                    micro = k * (0.014 if side else 0.0107)
                    onset = (
                        t + micro + (0.014 if side else -0.005) + drift(-0.004, 0.004)
                    )
                    dur = min(end - onset + 0.014, 3.34)
                    if dur < 0.052:
                        continue
                    rr = 1 + (i + side + j + k) % 2
                    v = (
                        gain
                        + drift(-0.68, 0.69)
                        + 7.82 * (b["energy"] - 0.8)
                        - k * (1.11 if not side else 0.65)
                    )
                    if j and k > 1 and b["section"] != "crest":
                        continue
                    if j and len(strikes) > 2 and j < len(strikes) - 1:
                        dur = min(0.255, dur)
                    z = _pluck(p, rr, dur, hard, side, v)
                    slot = round(onset * SR) - frame0
                    _add(raw, z, slot)
                if not j and i > first and (i - first) % 2 == 0:
                    sound = _read(f"fingering1_rr{1 + (i + side) % 3}")
                    _add(
                        raw,
                        trim(sound[:9170], 0.014, 0.059) * 0.047,
                        round(t * SR) - frame0 - 8079,
                    )
                muted = _read(f"muted{1 if not side else 5}_rr{1 + (i + j + side) % 3}")
                _add(
                    raw,
                    trim(muted[:5900], 0.001, 0.044) * 0.085,
                    round(t * SR) - frame0 - 308,
                )
                if (
                    side
                    and j == 0
                    and b["section"] not in ("rise", "breath")
                    and stop - t > 0.48
                ):
                    # The upper note reappears a dotted eighth later, with its attack erased.
                    pitch = _echo_pitch(shape[-1])
                    quiet = _pluck(
                        pitch, 1 + (i % 2), min(1.95, stop - t - 0.17), False, 1, 0.0
                    )
                    z = trim(band(quiet, 280, 2880), 0.26, 0.22)
                    put(air, z, t - frame0 / SR + (at(q + 0.75) - at(q)), 1.61, -0.69)
                    put(air, z, t - frame0 / SR + (at(q + 1.5) - at(q)), -2.67, 0.72)
        gain = {
            "rise": (2.63, 1.82),
            "breath": (4.82, 3.74),
            "flood": (10.4, 6.96),
            "crest": (14.46, 9.74),
        }[section][side]
        y = _amp(raw, side, gain)
        pan = 0.89 if side else -0.91
        put(pair, y, 0, 0.0, pan)
    # Let the lower amp carry the rhythmic impact. A diffuse return enters behind it.
    wet = room(band(pair, 285, 4510), 2.33 if section == "crest" else 1.93, 1.2, 6200)
    trail = band(air, 296, 2710) + room(air, 2.48, 1.34, 5460)
    return pair + 0.64 * wet + 1.37 * trail


def _add(dst, src, index):
    lo = max(0, -index)
    hi = min(len(dst) - index, len(src))
    if hi > lo:
        dst[index + lo : index + hi] += src[lo:hi]


def render(song, at, frames):
    """Driven guitars and their returns, printed together in stereo."""
    bars = song["bars"]
    out = np.zeros((frames, 2), "f")
    i = 0
    while i < len(bars):
        section = bars[i]["section"]
        if (
            section not in ("rise", "breath", "flood", "crest")
            or not bars[i].get("accents")
            or bars[i].get("cut", 4) <= 0
            or bars[i]["energy"] <= 0
        ):
            i += 1
            continue
        j = i + 1
        while (
            j < len(bars)
            and bars[j]["section"] == section
            and bars[j - 1].get("cut", 4) >= 4
            and bars[j]["energy"] > 0
            and bars[j].get("accents")
            and bars[j].get("cut", 4) > 0
        ):
            j += 1
        frame0 = max(0, round(at(i * 4) * SR) - 1500)
        frame1 = min(frames, round(at((j - 1) * 4 + bars[j - 1].get("cut", 4)) * SR))
        if frame1 - frame0 >= 4096:
            y = _play_phrase(song, at, bars, i, j, frame0, frame1 - frame0)
            env = {"rise": 0.098, "breath": 0.116, "flood": 0.15, "crest": 0.166}[
                section
            ]
            if section == "rise":
                y *= np.interp(
                    np.arange(len(y)),
                    [0, 0.32 * len(y), 0.6 * len(y), len(y)],
                    [0, 0.27, 0.69, 1.0],
                )[:, None]
            out[frame0:frame1] += trim(
                y * env, 0.003, 0.071 if bars[j - 1].get("cut", 4) < 4 else 0.066
            )
        i = j
    return out
