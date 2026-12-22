"""A single melodic guitar. Recorded gesture endpoints are the *arrival* pitch.

Between longer gestures, use separate takes of a clean electric. Finger pressure
recovers during a hold, then releases before the next stroke. The guitarist may
finish a sentence through an ensemble cut.
"""

from functools import lru_cache

import numpy as np
import soundfile as sf
import soxr
from scipy import signal
from scipy.ndimage import uniform_filter1d

from . import ASSETS, SR, edge
from .dsp import band, db, put, render_voice, strongest, trim

# Calibrated on the held part of a gesture, ignoring its initial attack.
TARGET_HZ = {"slow": 417.4, "quick": 417.0, "fall": 419.7, "cry": 664.7}


@lru_cache(maxsize=4)
def _gesture(kind):
    x, s = sf.read(ASSETS / "rising" / (kind + ".flac"), dtype="float32")
    if s != SR or x.ndim != 1:
        raise ValueError("Guitar gestures must be mono at 48 kHz")
    x.flags.writeable = False
    return x


def _move(a, b, t):
    x = np.clip((t - a) / (b - a), 0.0, 1.0)
    return x * x * (3 - 2 * x)


def _tone(n, prev, span, release, rr, heat):
    pitch, touch = n["pitch"], n["touch"]
    v = n["velocity"]
    take = touch in TARGET_HZ
    step = 64
    if take:
        src = _gesture(touch)
        rate = 440 * 2 ** ((pitch - 69) / 12) / TARGET_HZ[touch]
        span = min(span, len(src) / SR / rate)
        if touch == "cry":
            release = 0.087
    else:
        k = min(edge._PITCH, key=lambda a: abs(a - pitch))
        key = f"{edge._PITCH[k]}_{'f' if v > 0.75 else 'mf'}_rr{rr}"
        info = edge._INFO[key]
        src = edge._read(key)
        rate = 2 ** ((pitch - k - info["cents"] * 0.0092) / 12)
    frames = max(100, round(SR * span))
    t = np.arange((frames + step - 1) // step + 1) * step / SR
    if take:
        speed = np.full_like(t, rate)
        pressure = (
            np.interp(
                t, [0, 0.14, 0.53, 0.91, 1.57, 2.2], [0, 0.6, 5.1, 10.8, 16.2, 18.47]
            )
            if touch != "cry"
            else np.zeros_like(t)
        )
        attack = 0.003
    else:
        move = touch in ("slide", "slur")
        # The first note after a rest has a shorter uphill approach.
        speed = 6.7 * v * np.exp(-t / 0.074) - 2.3 * np.sin(t * 8.2 + pitch)
        if move:
            glide = 0.126 if touch == "slide" else 0.043
            dist = np.clip(prev - pitch, -3.1, 3.4) if prev is not None else -1.4
            speed += 100 * dist * (1 - _move(0.003, glide, t))
        if touch == "hang":
            # Stop a thirty-cent bend near the peak of the attack and lean
            # on the fret again just before leaving it.
            speed += np.interp(
                t,
                [0, 0.048, 0.14, 0.29, 0.47, 0.69, 0.93, 1.31],
                [-51, -39, 9.0, 1.8, -8.6, 14.8, 19.4, -6],
            )
        # An uneven, late oscillation of the fingertip, closer to a bend
        # and relaxation than the modulation on a synth.
        depth = (23.5 if touch in ("trail", "hang") else 13.7) * (0.64 + 0.46 * heat)
        phase = (
            2 * np.pi * (t * (4.44 + 0.16 * rr) + 0.16 * t * t) + np.sin(t * 9.5) * 0.21
        )
        speed += (
            depth
            * _move(0.24, 0.62, t)
            * (0.14 + 0.81 * np.sin(phase) + 0.19 * np.sin(2.05 * phase + 0.5))
        )
        speed -= (48 if touch == "accent" else 24 if touch == "trail" else 13) * _move(
            max(0.08, span - 0.129), span, t
        )
        speed = rate * np.exp2(speed / 1200)
        pressure = np.interp(
            t, [0, 0.03, 0.145, 0.43, 0.72, 1.15, 2.75], [0, 0.7, 3.3, 5.4, 7, 8.8, 12]
        )
        if touch == "mute":
            pressure -= 67 * t
        elif touch == "accent":
            pressure -= np.interp(t, [0, 0.027, 0.4, 1.0], [0, 1, 3.5, 6])
        elif touch == "trail":
            pressure -= np.interp(t, [0, 0.29, 0.61, 1.8], [0.1, 1.47, 2.0, 0.54])
        if touch in ("pick", "slide") and span < 0.49:
            pressure -= 5 * _move(0.1, 0.48, t)
        attack = {"soft": 0.018, "slur": 0.013, "slide": 0.021, "trail": 0.004}.get(
            touch, 0.0012
        )
    mono = render_voice(src, np.stack((speed, db(pressure)), axis=1), step, frames)
    mono = trim(mono, attack, min(release, 0.37 * span))
    mono = mono * (0.115 / max(strongest(mono, 0.103), 1.0e-5))
    # Mellow the pick on the quiet verse. A strong attack drives the breakup
    # and pulls the gain back, preserving the note as the string dies away.
    if touch == "cry":
        body = band(mono, 260, 5700, 3)
        body = body - 0.29 * band(body, 2100, 3400)
    else:
        drive = 1.89 + heat**1.51 * 6.29 + (2.8 if touch in ("accent", "hang") else 0.0)
        x = band(mono, 162, 6850, 2)
        x = x + 0.57 * band(x, 1420, 4700)
        y = soxr.resample(x, SR, 2 * SR, quality="MQ")
        y = (np.tanh(y * drive + 0.114) - np.float32(np.tanh(0.114))) / drive
        y = soxr.resample(y, SR * 2, SR, quality="MQ")[: len(x)]
        y = band(y, 150, 6900)
        cone = signal.oaconvolve(y, edge._cabinet(True))[: len(x)]
        body = cone * 0.83 + y * 0.45
        body = band(body, 146, 3980 + heat * 1710, 3)
        # Purely mechanical pick transients sit outside the amp channel.
        body += band(mono, 3650, 11300) * np.float32(
            0.89 if touch in ("mute", "accent") else 0.4
        )
        body = body / (1 + 1.47 * uniform_filter1d(abs(body), size=2280))
    body = trim(body, 0.0006, 0.008)
    gain = -19.6 + (v - 0.87) * 13.5 + (0.5 if take else -1.8 if touch == "mute" else 0)
    return body * (db(gain) / max(strongest(body, 0.151), 0.0001))


def _sustain(x, pitch, span):
    """Let the second partial emerge as this string couples to the speaker.

    Use the overtone of the actual take, including its drift. Saturation makes
    it linger while the fretted string weakens. No independent oscillator.
    """
    center = 880 * 2 ** ((pitch - 69) / 12)
    y = band(x, 0.935 * center, 1.064 * center, 2)
    scale = strongest(y, 0.134)
    if scale < 0.00048:
        return np.zeros_like(x)
    y = np.tanh(y / scale)
    y = band(y, 0.87 * center, 1.21 * center, 2)
    t = np.arange(len(x), dtype="f") / SR
    y *= _move(0.157, min(0.94, span * 0.71), t) * (1 - _move(span * 0.79, span, t))
    return y * strongest(x, 0.17) * 0.44


def render(song, at, frames):
    out = np.zeros((frames, 2), "f")
    notes = song["melody"]
    counts = {}
    # One hand follows the entire phrase. The run-up to a high note steals
    # time from the outgoing note while the destination stays on the beat.
    starts = []
    for n in notes:
        pull = {
            "slide": -0.063,
            "slur": -0.014,
            "soft": 0.016,
            "trail": 0.017,
            "slow": -0.015,
            "cry": 0.001,
        }.get(n["touch"], 0.008)
        start = at(n["beat"]) + pull
        starts.append(max(starts[-1] + 0.029, start) if starts else start)
    for i, (n, start) in enumerate(zip(notes, starts)):
        if not n["velocity"]:
            continue
        p = n["pitch"]
        last = notes[i - 1] if i else None
        stop = at(n["beat"] + n["length"])
        gap = 99 if not last else start - at(last["beat"] + last["length"])
        prev = last["pitch"] if gap < 0.159 else None
        heat = song["bars"][max(0, int(n["beat"] // 4))]["energy"]
        heat = np.clip((heat - 0.46) * 1.9, 0, 1)
        tail = starts[i + 1] - stop if i + 1 < len(starts) else 2.0
        release = np.clip(0.11 + tail * 0.5, 0.048, 0.395)
        span = max(
            0.035,
            min(
                stop + release - start,
                starts[i + 1] - start + 0.028 if i + 1 < len(starts) else 10.0,
            ),
        )
        rr = counts.get(p, 0) % 2 + 1
        counts[p] = counts.get(p, 0) + 1
        x = _tone(n, prev, span, release, rr, heat)
        put(out, x, start, pan=-0.052)
        if span > 0.69 and heat > 0.49 and n["touch"] not in TARGET_HZ:
            halo = _sustain(x, p, span)
            put(out, halo, start + 0.015, 20 * np.log10(heat), 0.37)
            put(out, halo, start + 0.038, 20 * np.log10(heat) - 5.47, -0.7)
        if n["touch"] in ("mute", "accent") or (
            tail > 0.29 and n["touch"] not in TARGET_HZ and n["velocity"] > 0.58
        ):
            press = n["touch"] in ("mute", "accent")
            raw = edge._read(f"muted{1 if press else 5}_rr{1 + (i % 3)}")
            damp = band(trim(raw[: round(0.127 * SR)], 0.003, 0.068), 422, 9550)
            put(
                out,
                damp / max(strongest(damp, 0.034), 0.0003),
                start + span - min(release, 0.075),
                -36.5 if press else -44.4,
                -0.1,
            )
        if prev and abs(p - prev) >= 4 and n["touch"] == "slide":
            y = edge._read(f"fingering1_rr{1 + (i % 3)}")
            y = trim(y[: round(0.148 * SR)], 0.012, 0.065)
            put(out, y / max(strongest(y, 0.05), 0.001), start - 0.085, -43.2, 0.21)
    return out
