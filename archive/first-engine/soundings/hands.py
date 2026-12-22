"""Open-D rhythm guitar and the second, higher take.

The rhythm player can fret G/D → Gm/D → D without shifting the wrist.
The second string walks down one fret, then opens. D rings on either side
of the moving voice. A high overdub answers the first three changes.
Contacts, pressure and releases follow the shared ensemble score.
"""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass

import numpy as np
import pedalboard as pb
import soxr

from soundings import acoustic as ac
from soundings import SR
from soundings.dsp import db, trim, put, render_voice

OPEN_D = (38, 45, 50, 54, 57, 62)
# Values count frets above D A D F# A D.  A dash means that the finger damps
# the course. The first three shapes preserve the high and middle D strings.
SHAPES = {
    "G/D": "0-0120",
    "Gm/D": "0-0110",
    "D": "000000",
    "Dsus2": "002-00",
    "Dadd9": "002000",
    "Dm": "003-00",
    "Dsus4": "000100",
    "D/F#": "400000",
    "D/A": "-00000",
    "Gmaj7": "5-0020",
    "G": "5-0120",
    "Gm": "5-0110",
    "Gadd9": "500120",
    "A": "-02-42",
    "Asus4": "-02-00",
    "A7sus4": "-02100",
    "A/C#": "-42-02",
    "Em7": "220120",
    "Em": "222122",
    "Em9": "220124",
    "E/G#": "622222",
    "Bm": "-20020",
    "Bm7": "-20000",
    "Gm/Bb": "-10110",
    "Bbmaj7": "-13-00",
    "Bb": "-13-10",
    "Cadd9": "-32130",
}


def _n(t):
    return int(round(t * SR))


def _grip(bar):
    """Prefer an idiomatic open grip, then keep the score's absolute notes."""
    name = bar["chord"]
    pcs = {p % 12 for p in bar["voicing"] if p >= 0}
    frets = SHAPES.get(name)
    if frets:
        candidate = tuple(v + int(f) if f != "-" else -1 for f, v in zip(frets, OPEN_D))
        if {p % 12 for p in candidate if p >= 0} == pcs:
            return candidate
    return tuple(bar["voicing"])


@dataclass(frozen=True)
class _Stroke:
    when: float
    stop: float
    note: int
    force: int
    level: float


def _voice(course, stroke, n, unison):
    """One continuous ring until a new attack or an intentional left-hand lift."""
    key = max(ac.OPEN[course], min(stroke.note, ac.OPEN[course] + ac.FRETS[course]))
    tag = f"{course}{stroke.force}_{key}"
    x = ac._load(tag + ".ogg")
    correction = -0.82 * ac._PITCH[tag] + unison
    speed = 2 ** ((stroke.note - key + 0.01 * correction) / 12.0)
    # High capo positions and custom voicings can lie well above the last
    # recorded fret. Band-limit before applying the small pitch envelope.
    if speed > 1.26:
        x = soxr.resample(x[: int(n * speed) + 256], SR * speed, SR, quality="HQ")
        speed = 1.0
    n = min(n, int((len(x) - 4) / speed))
    if n < 40:
        return np.zeros(0, "f")
    step = 96
    t = np.arange(1 + (n + step - 1) // step) * step / SR
    # Heavier downstrokes start a few cents sharp and relax into the string.
    rate = speed * np.exp2((1.7 * stroke.force - 1.3) * np.exp(-t / 0.051) / 1200.0)
    pressure = 1.0 + np.minimum(0.51, t * 0.73)
    vec = render_voice(x, np.column_stack((rate, pressure)), step, n)
    # Open chords decay into the space. A fret change takes a small fraction
    # of a beat, even when the string it cuts has been ringing for a while.
    release = min(n / SR * 0.41, 0.089)
    if n / SR > 3.2:
        release = min(n / SR * 0.38, 1.38)
    return trim(vec, 0.00045, release)


def _single(section, accents):
    return section == "breath" or (len(accents) == 1 and section in ("ebb", "crest"))


def _focus(grip, bar, at, i, phase, rng, lanes, settings):
    strings = [i for i, p in enumerate(grip) if p >= 0]
    if not strings:
        return
    sec = bar["section"]
    energy = bar["energy"]
    base = 4 * i
    accents = list(bar.get("accents", [0, 1.5, 3]))
    cut = bar.get("cut")
    if cut is None:
        cut = 4
    if not accents or cut <= 0:
        return
    border = at(base + cut) - (0.008 if cut < 4 else 0.0)
    wide = sec in ("flood", "crest")
    open_ = sec in ("shore", "ebb")
    root = strings[0]
    third = 4 if grip[4] >= 0 else strings[-1]
    cross = [c for c in strings if c > root and c <= 4]
    wrist = (0, 0.009, 0.003, -0.008)[phase]
    level = (energy - 0.57) * 6.7 + (0.21, -0.29, 0.46, -0.56)[phase] - 2.73
    if sec == "breath" or (sec == "ebb" and len(accents) == 1):
        level += 3.56

    def sweep(offset, picks, weight, pressure, spread=0.011, lag=0.0):
        if offset >= cut or offset < 0:
            return
        picks = list(dict.fromkeys(p for p in picks if p in strings))
        if not picks:
            return
        t = at(base + offset) + wrist + lag + rng.uniform(-0.003, 0.003)
        for k, c in enumerate(picks):
            limit = min(t + 4.63, border) if cut < 4 else t + 4.63
            pitch = grip[c]
            vel = pressure[k] if isinstance(pressure, list) else pressure
            v = (
                weight
                + level
                + (-1.13, -1.87, -0.68, -2.11, 0.13, -2.37)[c]
                + rng.uniform(-0.8, 0.68)
                - 0.42 * k
            )
            if vel == 1:
                v -= 1.7
            if sec == "verse" and c >= 3:
                v -= 2.31
            lanes[c].append(_Stroke(t, limit, pitch, vel, v))
            t += spread * (1 + rng.uniform(-0.19, 0.16))

    if _single(sec, accents):
        sweep(accents[0], strings, -1.72, [2, 1, 1, 1, 1, 1], 0.023, lag=-0.013)
        return
    for j, beat in enumerate(accents):
        if beat >= cut:
            continue
        if j == 0:
            # Low thumb. On the offbeat, catch a pair of upper strings.
            if wide:
                sweep(beat, strings, -0.82, [3, 2, 2, 3, 2, 2], 0.0095, lag=-0.009)
            else:
                body = [root] + cross
                if len(body) > 4:
                    body = [c for c in body if c != 1]
                sweep(beat, body, -0.47, [2, 2, 1, 2, 1], 0.0113, lag=-0.007)
        elif j == 1:
            if wide:
                sweep(
                    beat,
                    list(reversed(strings[-4:])),
                    0.42,
                    [2, 2, 3, 2],
                    0.009,
                    lag=-0.01,
                )
            else:
                sweep(
                    beat,
                    [third, 3],
                    -0.82,
                    [2 if phase != 3 else 1, 1],
                    0.0121,
                    lag=-0.01,
                )
        else:
            if wide:
                sweep(beat, strings[:-1], -0.9, [2, 2, 3, 2, 2], 0.0098, lag=-0.012)
            elif open_:
                sweep(
                    beat,
                    [root, 2, 3],
                    -0.53,
                    [1 + (phase % 2 == 0), 2, 1],
                    0.012,
                    lag=-0.005,
                )
            else:
                sweep(beat, [root, 2], -1.44, [2, 2], 0.01)
    if wide:
        sweep(0.51, [5, 4], -7.75, 1, 0.009)
        sweep(1, [2, 3, 4], -4.12, 2, 0.013, lag=0.002)
        if 2 not in accents:
            sweep(2, [root, 2], -1.2, [2, 2], 0.013, lag=0.013)
        if phase in (0, 2, 3) and not any(abs(t - 3.5) < 0.12 for t in accents):
            sweep(3.51, [5, 4, 3], -6.43, 1, 0.01, lag=0.004)
    elif open_:
        if phase in (0, 1, 2):
            if settings.get("voice", True) and sec == "shore" and min(grip[4:]) >= 0:
                # While the dark second string rings, answer it on the first
                # an octave higher, then return to the open string.
                for q, stop, n, v in [
                    (0.48, 1.98, grip[4] + 12, -9.71),
                    (1.995, 2.6, grip[5], -9.27),
                ]:
                    if q < cut:
                        lanes[5].append(
                            _Stroke(at(base + q), at(base + min(cut, stop)), n, 1, v)
                        )
            else:
                sweep(0.55, [5], -3.78, 1, 0.01, lag=0.006)
        if phase in (0, 1):
            sweep(1.0, [2], -5.47, 1, 0.014, lag=0.014)
        # A small second-string answer holds the minor third through the gap
        # between the downbeat and the ensemble's delayed second accent.
        if (
            sec == "shore"
            and phase == 1
            and accents == [0, 2.5]
            and grip[4] >= 0
            and cut > 1.49
        ):
            lanes[4].append(
                _Stroke(at(base + 1.49), at(base + min(2.5, cut)), grip[4], 1, -7.53)
            )
        if phase == 3:
            sweep(1.0, [2], -2.3, 2, 0.012, lag=0.004)
        sweep(2.04, [2], -3.58, 1, lag=0.01)
        if phase in (0, 1, 3):
            sweep(2.53, [5], -5.22, 1, 0.013)
        if phase in (1, 2):
            sweep(3.53, [3], -6.33, 1, 0.017)
    else:
        if phase % 2 == 0 or sec == "rise":
            sweep(0.53, [3], -7.8, 1, 0.009)
        sweep(1, [2], -5.41, 1, 0.009, lag=0.012)
        sweep(2, [2, 3], -3.6, [2, 1], 0.013, lag=0.009)
        if sec == "rise" and not any(abs(t - 3.5) < 0.12 for t in accents):
            sweep(3.53, [4, 3], -5.0, 2, 0.008)
        elif phase == 3:
            sweep(3.54, [4], -7.6, 1)
    if not any(abs(t - 2.5) < 0.12 for t in accents) and wide:
        sweep(2.51, [5, 4, 3], -3.1, [1, 2, 2], 0.01, lag=0.012)


def _background(bus, bar, at, i, phase, rng, settings):
    """Place the second player's brush across the ensemble accents."""
    if not settings.get("brush", True):
        return
    sec = bar["section"]
    e = bar["energy"]
    cut = bar.get("cut") if bar.get("cut") is not None else 4.0
    beat0 = i * 4
    pcs = tuple(sorted({p % 12 for p in bar["voicing"] if p >= 0}))
    shifts = ac._voice(pcs)
    accents = bar.get("accents", [0, 1.5, 3])
    if not shifts or not accents:
        return
    single = _single(sec, accents)
    g = 1.17 + (e - 0.55) * 6
    if sec == "ebb":
        g -= 4
    if sec == "verse":
        g -= 1.8
    if set(pcs) == {2, 4, 9}:
        shifts = (-3, -5, -3)
    if set(pcs) == {2, 6, 9}:
        shifts = (-3, -3, -3)
    if sec in ("shore", "verse", "rise") and len(accents) == 2 and accents[1] == 2.5:
        accents = [0, 1.5, 2.5]
    notes = ac._chord(bar["voicing"], i)
    if notes and settings.get("ring", True):
        index, delta = notes
        speed = 2 ** ((delta - 0.053 + rng.uniform(-0.024, 0.024)) / 12.0)
        start = at(beat0 + accents[0]) - 0.023
        end = at(beat0 + cut)
        if single and cut == 4:
            end += 0.23
        v = -8.5 + (e - 0.58) * 5.0
        ac._touch(
            bus,
            _n(start),
            f"chord{index}.flac",
            speed,
            _n(end - start),
            v,
            0.57 if single else -0.86,
            0.34 if single else 0.22,
            0.003,
        )
    if single:
        # The ensemble release is a hand on the strings. On the last
        # resolution leave the upper ninth from the other guitar in the air.
        if cut < 4:
            ac._touch(
                bus,
                _n(at(beat0 + cut) - 0.086),
                "mute_strings1_rr2.flac",
                0.86,
                _n(0.086),
                -14.8,
                0.12,
                0.032,
                0.004,
            )
        elif sec == "ebb" and bar["chord"] == "Dadd9":
            start = at(beat0 + accents[0]) + 0.098
            for course in (4, 5):
                st = _Stroke(start, start + 4.63, bar["voicing"][course], 1, -5.94)
                if st.note >= 0:
                    put(bus, _voice(course, st, _n(4.63), -4.2), start, st.level, 0.62)
                start += 0.026
        return
    for j, q in enumerate(accents):
        if q >= cut:
            continue
        k = (i % 2) * 3 + j % 3
        offset = (0.012, 0.032, 0.026, 0.040, 0.024, 0.028)[k]
        start = at(beat0 + q) - offset + 0.015 + rng.uniform(-0.006, 0.006)
        end = min(cut, accents[j + 1] if j + 1 < len(accents) else 4.0)
        n = _n(at(beat0 + end) - start - 0.013)
        if n < 120:
            continue
        y = np.zeros(n, "f")
        length = 0
        for lane, shift in enumerate((*shifts, shifts[0])):
            z = ac._swing(lane, k, shift)
            m = min(n, len(z))
            y[:m] += z[:m]
            length = max(length, m)
        y = y[:length]
        y = trim(y, 0.0004, 0.145)
        level = g + (0.7, -0.74, -2.16)[j % 3]
        if j == 1 and bar.get("accents") == [0, 2.5]:
            level -= 3.3
        ac._paint(bus, _n(start), y, level, 0.91, 0.001, 0.038)
    if settings.get("palm", True):
        # Shadows of the hand landing on the wood maintain the round-trip motion.
        palm = ac._hands()[1]
        for j in range(8):
            if j * 0.5 >= cut or (j % 2 and j != 3 and phase not in (1, 3)):
                continue
            index = phase * 8 + j
            z = palm[index * 9600 : index * 9600 + 9600]
            if np.max(abs(z)) < 0.016:
                continue
            y = soxr.resample(z, SR * rng.uniform(0.77, 0.99), SR, quality="MQ")
            offset = 0.009 if j % 2 else -0.002
            when = at(beat0 + j * 0.5) + offset - 0.018
            v = -11.93 - 2.3 * (j == 4) - 2.3 * (sec == "verse")
            ac._paint(bus, _n(when), y, v + (e - 0.55) * 5.0, -0.32, 0.003, 0.092)
        for j, q in enumerate(accents):
            if q >= cut:
                continue
            k = (phase + j + 1) % 3
            x = ac._load(f"rake{k}.flac")
            when = at(beat0 + q) - (0.022, 0.017, 0.024)[k] + 0.005
            ac._paint(
                bus,
                _n(when),
                x,
                -20.67 + (e - 0.53) * 9 + 0.42 * (j == 0),
                0.27,
                0.003,
                0.066,
            )
        if phase == 3 and sec not in ("ebb", "breath") and cut >= 3.9:
            ac._touch(
                bus,
                _n(at(beat0 + 4) - 0.183),
                f"glide{phase % 2}.flac",
                rng.uniform(0.95, 1.17),
                _n(0.206),
                -23.0 + rng.uniform(-2.0, 0.7),
                -0.57,
                0.066,
                0.031,
            )


def _ring(lanes, events, bus):
    for s, row in enumerate(lanes):
        row.sort(key=lambda item: item.when)
        for j, x in enumerate(row):
            end = x.stop
            if j + 1 < len(row):
                end = min(end, row[j + 1].when + 0.003)
            idx = bisect_right(events[s], x.when)
            if idx < len(events[s]):
                end = min(end, events[s][idx])
            n = _n(end - x.when)
            if n < 235:
                continue
            y = _voice(s, x, n, (-1.85, 1.78, 0.65, -1.56, 1.73, -0.3)[s])
            pan = (s - 2.5) * 0.061 - 0.746
            put(bus, y, x.when, x.level, pan)


def _signal(x):
    # Three reflections cross the room before the compressor hears the pair.
    v = x.copy()
    for seek, weight in [(0.0061, 0.18), (0.0118, 0.096), (0.0158, 0.13)]:
        put(v, x[:, ::-1], seek, 20 * np.log10(weight), 0.08)
    y = ac._filter(v, 64)
    z = pb.Pedalboard(
        [
            pb.PeakFilter(cutoff_frequency_hz=172, gain_db=1.74, q=1.3),
            pb.PeakFilter(cutoff_frequency_hz=565, gain_db=-3.31, q=0.88),
            pb.PeakFilter(cutoff_frequency_hz=1020, gain_db=-3.45, q=1.24),
            pb.PeakFilter(cutoff_frequency_hz=2560, gain_db=-1.21, q=0.68),
            pb.HighShelfFilter(cutoff_frequency_hz=4850, gain_db=-2.16, q=0.72),
            pb.Compressor(
                threshold_db=-18.6, ratio=2.3, attack_ms=19.0, release_ms=127.0
            ),
        ]
    )
    return z(np.ascontiguousarray(y.T), SR).T.copy()


def render(song, at, frames):
    """Render the recorded steel-string pair, with timing in score quarters.

    hand_options.first and second are dB trims. For isolated auditions use
    mode="direct" or "brush". The switches voice, palm, ring and brush select
    the high answer, contact sounds, whole-chord resonance and second take.
    """
    rng = np.random.default_rng(int(song["seed"]) + 8977)
    bus = np.zeros((frames, 2), "f")
    if frames < 3:
        # The stereo processor needs at least three frames to infer its layout.
        return render(song, at, 3)[:frames] if frames else bus
    b2 = np.zeros_like(bus)
    lanes = [[] for _ in range(6)]
    lifts = [[] for _ in range(6)]
    prev = [-1] * 6
    rests = []
    settings = song.get("hand_options", {})
    for i, bar in enumerate(song["bars"]):
        grip = _grip(bar)
        cut = bar.get("cut")
        if (
            bar["energy"] <= 0
            or not bar.get("accents", [0])
            or bar.get("pattern") == "rest"
        ):
            cut = 0
        if cut is not None and cut < 4:
            start = _n(at(4 * i + cut))
            stop = _n(at(4 * i + 4))
            if rests and rests[-1][1] == start:
                start, _ = rests.pop()
            rests.append((start, stop))
        for c in range(6):
            if prev[c] != grip[c] or cut == 0:
                lifts[c].append(at(4 * i) - 0.043)
            if cut is not None:
                lifts[c].append(at(4 * i + cut))
        prev = grip
        if cut == 0:
            continue
        _focus(grip, bar, at, i, i % 4, rng, lanes, settings)
        _background(b2, bar, at, i, i % 4, rng, settings)
    # A full-bar cut and the fret lift for its successor may straddle one
    # another by a few milliseconds.
    for events in lifts:
        events.sort()
    _ring(lanes, lifts, bus)
    if settings.get("mode") == "brush":
        bus = b2
    elif settings.get("mode") != "direct":
        bus *= db(settings.get("first", 0))
        bus += b2 * db(settings.get("second", 0))
    out = _signal(bus)
    # Cut both takes together, including the room. Preserve pre-roll on the
    # next downstroke or we would remove the pick hitting the first string.
    last = _n(at(4 * len(song["bars"])))
    for start, stop in rests:
        a = max(0, start - _n(0.009))
        b = min(len(out), start)
        if b > a:
            out[a:b] *= ac._response(b - a)[::-1, None]
        end = len(out) if stop == last else max(0, stop - _n(0.032))
        out[max(0, start) : end] = 0
    return out
