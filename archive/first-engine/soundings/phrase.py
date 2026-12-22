"""One grip at a time. A slur changes the vibrating string without a fresh pick.
The pick, neighbouring strings, hand movements and trailing notes meet at one amp.
"""

import numpy as np
import soxr
from scipy import signal
from scipy.ndimage import uniform_filter1d
from scipy.interpolate import PchipInterpolator
from . import SR, edge, solo
from .dsp import band, db, put, render_voice, trim, strongest


def _lay(buf, x, t, level):
    pos = round(t * SR)
    lo = max(0, -pos)
    hi = min(len(x), len(buf) - pos)
    if hi > lo:
        buf[lo + pos : hi + pos] += x[lo:hi] * db(level)


def _fret(p, vel, take):
    key = min(edge._PITCH, key=lambda k: abs(k - p))
    k = f"{edge._PITCH[key]}_{'f' if vel >= 0.745 else 'mf'}_rr{take}"
    meta = edge._INFO[k]
    tune = 440 * 2 ** ((key - 69 + 0.009 * meta["cents"]) / 12)
    return edge._read(k), tune, meta["attack_rms_db"]


def _finger(t, d, touch, vel, rng):
    """A player leans into some notes, lets others go before they settle."""
    shape = {
        "bend": (
            [0, 0.113, 0.223, 0.323, 0.477, 0.637, 0.813, 1],
            [-201, -193, -156, -36, 14, -10, 7, -7],
        ),
        "lean": (
            [0, 0.105, 0.21, 0.30, 0.46, 0.58, 0.77, 1],
            [-97, -88, -19, 18, 3, -6, 5, -12],
        ),
        "hang": ([0, 0.1, 0.22, 0.43, 0.62, 0.78, 1], [-32, 9, 5, -8, 22, 2, -9]),
    }
    if touch in shape:
        q, c = shape[touch]
        hand = PchipInterpolator(q, c)(np.clip(t / min(d, 1.44), 0, 1))
    elif touch == "slide":
        q = np.array(
            [0, 0.013, 0.037, 0.071, 0.081, 0.093, 0.114, 0.155, 0.238, 0.41]
        ) * rng.uniform(0.89, 1.42)
        hand = PchipInterpolator(q, [-188, -176, -117, -100, -92, -61, -14, 7, 2, -2])(
            np.clip(t, 0, q[-1])
        )
    else:
        hand = rng.uniform(4.6, 12.4) * vel * np.exp(-t / 0.055)
    depth = {"trail": 30, "bend": 34, "hang": 24, "lean": 27, "slide": 17}.get(
        touch, 10
    )
    if d > 0.39:
        offset = min(
            d * 0.61, {"bend": 0.591, "lean": 0.33, "trail": 0.23}.get(touch, 0.31)
        )
        # Plot the motion of successive pushes. Unequal high and low half cycles
        # leave the finger a little sharp, with a natural hesitation at the top.
        time = [0.0, offset]
        pitch = [0.0, 0.0]
        i = 0
        while time[-1] < d + 0.22:
            dt = rng.uniform(0.08, 0.123) * (0.94 if i > 3 else 1.12)
            time.append(time[-1] + dt)
            start = 0.5 if i < 2 else 1.0
            pitch.append(
                start
                * depth
                * (rng.uniform(0.48, 1.12) if i % 2 == 0 else -rng.uniform(0.22, 0.68))
            )
            i += 1
        hand = hand + PchipInterpolator(time, pitch)(np.minimum(t, time[-1]))
    hand = hand + rng.uniform(-4.9, 4.2)
    return hand


def _passage(batch, end, tail, take, rng, shade):
    n, first = batch[0]
    v, touch, p = n["velocity"], n["touch"], n["pitch"]
    special = touch in solo.TARGET_HZ
    if special:
        src = solo._gesture(touch)
        freq = solo.TARGET_HZ[touch]
        level = 20 * np.log10(max(0.0001, strongest(src, 0.108)))
    else:
        src, freq, level = _fret(p - (2 if touch == "bend" else 0), v, take)
    duration = max(0.041, end - first)
    step = 48
    count = round(SR * duration)
    times = np.arange((count + step - 1) // step + 1) * step / SR
    path = np.full(len(times), float(p))
    delta = np.zeros_like(times)
    # Keep the recorded decay, only returning part of the lost string energy.
    if special:
        env = np.interp(
            times, [0, 0.16, 0.48, 0.95, 1.63, 2.65], [0, 0.1, 3.9, 9.1, 14.1, 16.0]
        )
    else:
        env = np.interp(
            times,
            [0, 0.049, 0.195, 0.55, 0.83, 1.64, 3.0],
            [0, -0.35, 1.18, 3.25, 5.28, 8.83, 11.6],
        )
    for j, (note, now) in enumerate(batch):
        local = times - (now - first)
        localend = batch[j + 1][1] if j + 1 < len(batch) else end
        d = localend - now
        sel = (local >= 0) & (local <= d + 0.001)
        if not special and np.any(sel):
            delta[sel] = _finger(local[sel], d, note["touch"], note["velocity"], rng)
        if j:
            # Hammering changes the length of a sounding string within a few ms.
            up = note["pitch"] > batch[j - 1][0]["pitch"]
            travel = solo._move(-0.003, 0.009 if up else 0.014, local)
            path += (note["pitch"] - batch[j - 1][0]["pitch"]) * travel
            env += travel * (1.6 if up else 0.8)
            env -= 2.9 * np.exp(-(((local - 0.001) / 0.008) ** 2))
            env += 1.67 * np.exp(-(((local - 0.025) / 0.021) ** 2))
    if not special:
        pull = (
            rng.uniform(51, 105) if duration > 0.77 and v > 0.6 else rng.uniform(12, 38)
        )
        delta -= pull * solo._move(
            duration - min(0.194, 0.37 * duration), duration - 0.012, times
        )
    speed = 440 * np.exp2((path - 69 + delta / 100) / 12) / freq
    if speed.max() > 1.33:
        src = band(src, 72, 12500, 3)
    if touch == "mute":
        env -= 66 * times
    if touch == "accent":
        env -= np.minimum(4.3, times * 9.4)
    a = {"soft": 0.012, "slide": 0.006, "trail": 0.0023, "lean": 0.0017}.get(
        touch, 0.0006
    )
    x = render_voice(src, np.stack([speed, db(env)], axis=1), step, count)
    x = trim(x, a, min(tail, duration * 0.4))
    loud = -21.9 + (v - 0.79) * 16 + shade
    loud += 1.6 if special else 0.0
    x = x * db(loud - level)
    return x.astype("f")


def _amplify(x):
    """Continuously driven amp with attack-dependent power sag and cone breakup."""
    clean = band(x, 108, 8500)
    pre = clean + 0.77 * band(clean, 782, 3550)
    oversampled = soxr.resample(pre, SR, SR * 2, quality="MQ")
    pushed = np.tanh(oversampled * 10.75 + 0.134) - np.float32(np.tanh(0.134))
    pushed = band(pushed, 49, 4900)
    sag = uniform_filter1d(abs(pushed), size=round(0.116 * SR))
    wet = np.tanh(pushed * 2.88 / (1 + sag * 1.24) - 0.15) + np.float32(np.tanh(0.15))
    wet = soxr.resample(wet, SR * 2, SR, quality="MQ")[: len(x)]
    wet = band(wet, 145, 5710, 2)
    wet = signal.oaconvolve(wet, edge._cabinet(False))[: len(wet)]
    # A ribbon-like second mic keeps a soft edge on the scrape.
    cone = band(wet, 141, 4160, 2)
    cone = cone - 0.37 * band(cone, 2010, 3710)
    air = band(clean, 3160, 10640, 2)
    return (cone * 0.171 + clean * 0.157 + air * 0.52).astype("f")


def _second(batch, take, duration, stage, rng):
    """Fret a simultaneous line in a second position. Keep a genuinely
    different attack in each speaker, playing through the same changes."""
    n, start = batch[0]
    p = n["pitch"]
    span = min(duration, 2.26)
    count = max(96, round(span * SR))
    times = np.arange(1 + (count + 95) // 96) * 96 / SR
    notes = tuple(e[0]["pitch"] for e in batch)
    if n["touch"] == "slow":
        tones = np.interp(
            times,
            [0, 0.091, 0.273, 0.38, 0.6, 0.78, 1.21],
            [p - 2, p - 1.97, p - 1.81, p - 0.91, p + 0.13, p - 0.05, p],
        )
    else:
        tones = np.full(len(times), float(p))
        if n["touch"] in ("lean", "slide"):
            tones -= (1.12 if n["touch"] == "lean" else 1.8) * (
                1 - solo._move(0, 0.18, times)
            )
    for j, (_, now) in enumerate(batch[1:], 1):
        tones += (notes[j] - notes[j - 1]) * solo._move(
            now - start - 0.018, now - start + 0.046, times
        )
    tones += (
        0.062 * np.sin(26.75 * times + np.sin(5.6 * times) + rng.uniform(0, 5)) + 0.044
    )
    takes = []
    for side in range(2):
        # Lower string alternates octave and unison, behind the upper attack.
        octave = (
            12
            if not side and p >= 69 and (stage == "crest" or n["velocity"] > 0.82)
            else 0
        )
        src, hz, vol = _fret(
            p - octave, 0.61 if side else 0.82, 3 - take if side else take
        )
        ratio = (
            440 * np.exp2((tones - 69 - octave + (-0.128 if side else 0.061)) / 12) / hz
        )
        strength = np.interp(
            times, [0, 0.04, 0.15, 0.5, 1.4, 2.2], [-12, -2, 1, 5, 10, 12]
        )
        v = render_voice(src, np.column_stack((ratio, db(strength))), 96, count)
        v = trim(v, 0.03 if side else 0.016, min(0.24, span * 0.43))
        v = band(v, 229, 3850)
        v = np.tanh(v * db(-11 - vol))
        v = signal.oaconvolve(v, edge._cabinet(not side))[: len(v)]
        v = band(v, 176, 4170)
        takes.append(v / max(0.001, strongest(v, 0.174)))
    return takes


def render(song, at, frames):
    notes = [n for n in song["melody"] if n["velocity"] > 0]
    out = np.zeros((frames, 2), "f")
    if not notes:
        return out
    rng = np.random.default_rng(song["seed"] + 438)
    starts = []
    batches = []
    # Phrase starts sit very slightly back. Borrow time from the previous note
    # for large slides. Connected notes share a moving attack and release.
    for i, n in enumerate(notes):
        drift = at(n["beat"])
        prev = notes[i - 1] if i else None
        gap = drift - at(prev["beat"] + prev["length"]) if prev else 99
        if gap > 0.21 or not i:
            wrist = rng.uniform(0.001, 0.022)
        touch = n["touch"]
        approach = {
            "slide": -0.074,
            "bend": -0.054,
            "lean": -0.046,
            "slow": -0.016,
            "soft": 0.012,
            "slur": -0.022,
            "mute": -0.012,
        }.get(touch, 0.0)
        when = (
            drift + approach + (wrist if touch != "slow" else 0) + rng.normal(0, 0.003)
        )
        if starts:
            when = max(when, starts[-1] + 0.029)
        starts.append(when)
        if (
            touch == "slur"
            and batches
            and gap < 0.194
            and abs(prev["pitch"] - n["pitch"]) <= 4
            and abs(n["pitch"] - batches[-1][0][0]["pitch"]) <= 5
            and when - batches[-1][0][1] < 1.84
            and batches[-1][0][0]["touch"] not in solo.TARGET_HZ.keys() | {"mute"}
        ):
            batches[-1].append((n, when))
        else:
            batches.append([(n, when)])
    doubles = np.random.default_rng(song["seed"] + 3914)
    takes = {}
    direct = np.zeros(frames, "f")
    for i, batch in enumerate(batches):
        n, start = batch[0]
        q, v, p, art = n["beat"], n["velocity"], n["pitch"], n["touch"]
        b = song["bars"][max(0, int(q // 4))]
        loud = b["section"] in ("flood", "crest")
        endnote = batch[-1][0]
        nexttime = batches[i + 1][0][1] if i + 1 < len(batches) else frames / SR + 1.0
        written = at(endnote["beat"] + endnote["length"])
        wait = nexttime - written
        rr = 1 + takes.get(p, 0) % 2
        takes[p] = takes.get(p, 0) + 1
        release = 0.043 if art == "mute" else np.clip(0.122 + 0.41 * wait, 0.055, 0.334)
        ring = 0.081 if len(batch) > 1 or art in ("trail", "lean") else 0.033
        end = max(start + 0.051, min(written + release, nexttime + ring))
        shade = 0.9 if loud else -1.51 if b["section"] in ("verse", "ebb") else -0.26
        x = _passage(batch, end, release, rr, rng, shade)
        _lay(direct, x, start, 0.0)
        # Focus doubles on the sustained notes. The quick words stay narrow.
        if loud and v > 0.64 and end - start > 0.29:
            for part, y in enumerate(
                _second(batch, rr, end - start, b["section"], doubles)
            ):
                level = -27.4 if b["section"] == "crest" else -29.96
                put(
                    out,
                    y,
                    start + (0.015 if part else 0.037),
                    level + (v - 0.89) * 14,
                    0.82 if part else -0.82,
                )
        # Brush a real muted neighbouring string on the way to a hard note.
        if v > 0.68 and art not in solo.TARGET_HZ:
            rake = edge._read(f"muted{5 if v > 0.82 else 1}_rr{i % 3 + 1}")
            pick = band(trim(rake[: int(0.13 * SR)], 0.0003, 0.045), 526, 9300)
            _lay(
                direct,
                pick / max(0.001, strongest(pick, 0.031)),
                start - rng.uniform(0.014, 0.043),
                -44 + 16 * (v - 0.7),
            )
        # A second, lower string catches under the pick on a stressed syllable.
        # It runs into the same preamp so even a low level colours the first note.
        if (
            v >= 0.73
            and art not in solo.TARGET_HZ
            and (loud or art in ("lean", "hang", "bend", "accent"))
        ):
            opts = [k for k in b["voicing"] if p - 16 <= k <= p - 5]
            if opts:
                lower = min(
                    opts,
                    key=lambda k: abs((p - k) - (12 if art in ("lean", "hang") else 7)),
                )
                src, f, level = _fret(lower, 0.68, 3 - rr)
                d = min(end - start, 0.28 if v < 0.88 else 0.64)
                m = round(d * SR)
                y = render_voice(
                    src,
                    [
                        [440 * 2 ** ((lower - 69) / 12) / f, 1],
                        [440 * 2 ** ((lower - 69) / 12) / f, 0.29],
                    ],
                    m,
                    m,
                )
                _lay(
                    direct,
                    trim(y, 0.0006, 0.106),
                    start - 0.017,
                    -32.5 - level + (v - 0.8) * 16,
                )
        if i and abs(p - batches[i - 1][-1][0]["pitch"]) > 3:
            slide = edge._read("fingering1_rr" + str(1 + (i + 1) % 3))
            squeak = band(trim(slide[: int(0.152 * SR)], 0.014, 0.05), 621, 7140)
            _lay(
                direct,
                squeak / max(strongest(squeak, 0.06), 0.001),
                start - 0.119,
                -50.5,
            )
    # Only process the interval containing guitar, including room for the speaker tail.
    a = max(0, round((starts[0] - 0.24) * SR))
    b = min(frames, round((end + 0.3) * SR))
    if b <= a:
        return out
    g = _amplify(direct[a:b])
    put(out, g, a / SR, -0.4, -0.047)
    put(out, band(g, 405, 4920), (a / SR) + 0.0148, -16.6, 0.78)
    put(out, band(g, 329, 4690), (a / SR) + 0.0271, -19.2, -0.76)
    return out
