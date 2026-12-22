"""The score becomes a set of aligned performances and a stereo print."""

from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter
import numpy as np
import pedalboard as pb
import soxr
from scipy.ndimage import uniform_filter1d
from . import SR, direction
from . import acoustic, front, space, groove, keys, bows, electric
from .dsp import auto, spread, band, db, limit, room, put, trim
from .score import clock, normalize
from .write import complete


@dataclass
class Session:
    song: dict
    at: object
    tracks: dict
    timings: dict

    @property
    def seconds(self):
        return len(self.tracks["lead"]) / SR


def sessions(data, workers=3):
    started = perf_counter()
    song = normalize(complete(data))
    at = clock(song)
    n = round((at(len(song["bars"]) * 4) + song["tail"]) * SR)
    stats = {}
    directed = song.get("director") == "tide"

    def play(voice):
        t = perf_counter()
        if directed:
            result = direction.perform(voice, song, at, n)
        elif voice == "guitar":
            result = {
                voice: acoustic.render(song, at, n, mode=song.get("strum", "natural"))
            }
        elif voice == "lead":
            if song["lead"] == "piano":
                x = keys.play(song, at, n)
            elif song["lead"] == "electric":
                x = electric.render(song, at, n)
            else:
                x = front.render(song, at, n, mode=song["lead"])
            result = {voice: x}
        elif voice == "rhythm":
            result = groove.render(song, at, n)
        elif voice == "bed":
            result = {voice: keys.render(song, at, n)}
            if song.get("strings"):
                result["strings"] = bows.render(song, at, n)
        elif voice == "distance":
            result = {voice: space.render(song, at, n)}
        else:
            raise KeyError(voice)
        for name, x in result.items():
            if x.shape != (n, 2) or x.dtype != np.float32 or not np.isfinite(x).all():
                raise ValueError(
                    f"Invalid stem {name} with shape {x.shape} and dtype {x.dtype}"
                )
        return result, (voice, perf_counter() - t)

    tracks = {}
    with ThreadPoolExecutor(max_workers=max(1, min(5, workers))) as pool:
        for result, (voice, delay) in pool.map(
            play,
            direction.PLAYERS
            if directed
            else ["guitar", "lead", "rhythm", "distance", "bed"],
        ):
            tracks.update(result)
            stats[voice] = delay
    tracks["reverse"] = (
        direction.anticipate(song, at, tracks)
        if directed
        else space.anticipate(song, at, tracks["guitar"], tracks["lead"])
    )
    stats["tracking"] = perf_counter() - started
    return Session(song, at, tracks, stats)


def fx(x, *chain):
    return pb.Pedalboard(list(chain))(np.ascontiguousarray(x.T, dtype="f"), SR).T.copy()


def peak(hz, g, q=0.8):
    return pb.PeakFilter(cutoff_frequency_hz=hz, gain_db=g, q=q)


def shelf(hz, g):
    return pb.HighShelfFilter(cutoff_frequency_hz=hz, gain_db=g, q=0.707)


def comp(thresh, ratio, attack, release):
    return pb.Compressor(
        threshold_db=thresh, ratio=ratio, attack_ms=attack, release_ms=release
    )


def _early(x):
    """First reflections off floor, ceiling, panel and walls in a small tracking room."""
    out = np.zeros_like(x)
    # Pairs of path lengths in m from an off-centre source to each ear, net of the direct path.
    for a, b, g in [
        (1.35, 1.39, 0.151),
        (2.65, 2.92, -0.093),
        (3.89, 3.55, 0.123),
        (5.1, 4.97, 0.067),
        (6.11, 6.43, -0.055),
        (7.22, 7.11, 0.065),
    ]:
        for ear, path in enumerate((a, b)):
            first = round(path * SR / 343.0)
            out[first:, ear] += g * x[:-first, ear]
    return band(out, 203, 6800)


def _pull(x, detector, amount):
    # Smoothly clear room beneath the melody. Never let the entire band duck.
    level = uniform_filter1d(np.abs(detector[:, 0]), size=9600)
    env = 1.0 - amount * (np.minimum(level * 13.0, 1.0))
    return x * env[:, None]


def mix(session):
    if session.song.get("director") == "tide":
        return direction.mix(session)
    t = perf_counter()
    s, at, tracks = session.song, session.at, session.tracks
    pop = s["feel"] == "pop"
    gains = {
        "guitar": -1.22,
        "lead": -0.8,
        "bass": -2.88,
        "drums": -3.33,
        "bed": -2.1,
        "distance": -0.47,
        "reverse": 0.54,
        "room": 0.0,
        **s["mix"],
    }
    if "strings" in tracks:
        gains.setdefault("strings", 0.0)
    if set(gains) - set(tracks) - {"room"}:
        raise ValueError("Unknown input channel in mix")
    if any(not -120 <= v <= 24 for v in gains.values()):
        raise ValueError("Mix levels outside -120 to +24 dB")
    stems = {k: tracks[k] * db(gains[k]) for k in tracks}
    acoustic_level = []
    line_level = []
    breadth = []
    for i, b in enumerate(s["bars"]):
        g = b["groove"]
        q = 4 * i
        band_in = g in ("pocket", "lift")
        v = b.get(
            "guitar_gain",
            -1.83 if band_in else -0.88 if g in ("pulse", "bass") else 0.27,
        )
        w = b.get("lead_gain", 1.73 if band_in else 0.6)
        for hist, gain in [
            (acoustic_level, v),
            (line_level, w),
            (breadth, b.get("width", 1.15 if band_in else 0.98)),
        ]:
            if i:
                hist.append((at(q) - 0.145, hist[-1][1]))
            hist.append((at(q) + 0.069, gain))
    g = auto(stems["guitar"], acoustic_level)
    g = fx(
        g,
        peak(284, -0.96),
        peak(840, -0.91),
        shelf(2900, 0.33),
        comp(-17.0, 1.67, 23, 136),
    )
    sides = (g[:, 0] - g[:, 1]) * 0.5
    diff = (
        auto(sides, [(t, 20 * np.log10(v)) for t, v in breadth])
        - (g[:, 0] - g[:, 1]) * 0.5
    )
    g[:, 0] += diff
    g[:, 1] -= diff
    line = auto(stems["lead"], line_level)
    line = fx(
        line,
        peak(490, -0.67),
        peak(1160, -0.96),
        shelf(3110, 1.81),
        comp(-17.1, 1.97, 14, 122),
    )
    # Early sound on the lead stays near the middle. One long return dissolves behind it.
    tap = np.zeros_like(g)
    if np.any(line):
        src = band(line, 312, 3800)
        for subdivision, delta, p in [(0.749, -16.9, 0.73), (1.496, -20.55, -0.71)]:
            put(tap, src, subdivision * 60 / s["bpm"], delta, p)
        tap += room(src + 0.65 * tap, 2.13, 1.14, 4840) * 0.253
    stems["lead"] = line
    stems["guitar"] = _pull(g, line, 0.14)
    stems["bass"] = fx(
        stems["bass"], peak(127, 1.27), peak(302, -1.2), comp(-18.84, 2.11, 15, 171)
    )
    stems["bed"] = _pull(stems["bed"], line, 0.223)
    kit = fx(
        stems["drums"],
        peak(177, -0.57),
        peak(2770, -1.54),
        shelf(7800, -1.31),
        comp(-16.2, 1.64, 22, 105),
    )
    stems["drums"] = np.tanh(kit * 1.12) / 1.06
    mics = band(
        line + 0.65 * g + 0.37 * stems["drums"] + 0.41 * stems["bed"], 155, 6950
    )
    near = _early(mics)
    far = room(mics, 0.92 if pop else 1.22, 0.91, 5300)
    stems["room"] = spread((0.86 * near + 0.233 * far + tap) * db(gains["room"]), 1.22)
    if s.get("levels"):
        points = [(at(q), v) for q, v in s["levels"]]
        env = auto(np.ones(len(g), "f"), points)
        for y in stems.values():
            y *= env[:, None]
    for k, y in stems.items():
        if not np.isfinite(y).all():
            raise ArithmeticError(f"{k} contains a non-finite value")
    session.timings["mix"] = perf_counter() - t
    return stems


def loudness(y):
    """BS.1770-style relative gate on K-weighted stereo, in 400 ms windows."""
    x = fx(y, shelf(1681.97445, 4.0), pb.HighpassFilter(cutoff_frequency_hz=38.13547))
    # For exact metering, use the ITU meter on the final file. This inexpensive
    # pass is used when gain staging intermediate mixes.
    stride = SR // 10
    p = (x[: len(x) // stride * stride].reshape(-1, stride * 2) ** 2).mean(
        axis=1, dtype=np.float64
    ) * 2
    if not len(p) or max(p) < 1.0e-13:
        return -120.0
    w = np.convolve(p, np.ones(4) / 4, mode="valid") if len(p) >= 4 else p
    ok = w[w > 10 ** ((-70 + 0.691) / 10.0)]
    if not len(ok):
        return -120.0
    return float(-0.691 + 10 * np.log10(ok[ok >= np.mean(ok) * 0.1].mean()))


def print_mix(raw, goal=-14.1, *, gains_db=None):
    """Recall both bus trims for a local edit so unrelated sections retain their level."""
    if not np.any(raw):
        return np.zeros_like(raw)
    x = band(raw, 25, 20200)
    x *= db(min(goal - loudness(x), 21.0) if gains_db is None else gains_db[0])
    x = fx(x, peak(322, -0.45), shelf(8500, 0.63), comp(-16.0, 1.41, 32, 168))
    x *= db(min(goal - loudness(x), 8.0) if gains_db is None else gains_db[1])
    # Apply a soft transfer at double rate, then link the peak limiter.
    y = soxr.resample(x, SR, SR * 2, quality="HQ")
    y = 1.93 * np.tanh(y / 1.93)
    y = limit(y, -1.42, 0.0075, 0.046)
    y = soxr.resample(y, SR * 2, SR, quality="HQ")[: len(x)]
    return trim(y, 0.018, 0.49)


def produce(session):
    stems = mix(session)
    t = perf_counter()
    # Print the exact 24-bit performances before the final bus. This ensures a
    # lossless export can be summed and run through the same master offline.
    maximum = max(
        float(np.max(np.abs(sum(stems.values())))),
        max(float(np.max(np.abs(v))) for v in stems.values()),
    )
    safety = 0.94 / max(0.94, maximum)
    for x in stems.values():
        x *= safety * 8388608.0
        np.rint(x, out=x)
        x *= 1.0 / 8388608.0
    raw = sum(stems.values())
    y = print_mix(
        raw,
        session.song.get("target", -14.1),
        gains_db=session.song.get("master_gains_db"),
    )
    session.timings["master"] = perf_counter() - t
    return y, stems
