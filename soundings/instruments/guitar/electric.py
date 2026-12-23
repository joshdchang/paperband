"""Electric guitar and bass, recorded straight off the pickups (FreePats FSBS and Karoryfer Growlybass, CC0), and then an amplifier.

The strings have to be added together BEFORE the distortion. Distort each string alone and a chord never growls."""
import json
from functools import lru_cache

import numpy as np
import soundfile as sf
import soxr
from scipy.signal import butter, fftconvolve, sosfilt

from ... import BANKS, SR, ledger
from ...sound import band, bell, both, comp, fx, lowpass, put, render_voice, room
from .. import instrument


@lru_cache(None)
def index(kind):
    return json.loads((BANKS / kind / "index.json").read_text())


@lru_cache(None)
def roots(kind, tag):
    return sorted({int(k.split("_")[0]) for k in index(kind) if k.split("_")[1] == tag})


@lru_cache(600)
def note(kind, midi, tag, take, sec=3.2):
    near = min(roots(kind, tag), key=lambda m: (abs(m - midi), m))
    takes = [k for k in index(kind) if k.startswith(f"{near}_{tag}_")]
    k = takes[take % len(takes)]
    info = index(kind)[k]
    ratio = 2 ** ((midi - near - info["cents"] / 100) / 12)
    x = np.load(BANKS / kind / f"{k}.npy", mmap_mode="r")[: int((sec + .1) * SR * ratio)]
    return (soxr.resample(np.asarray(x), SR * ratio, SR) / info["level"] * .1).astype("f")


def strings(strokes, n, seed, kind="guitar", tag="hard", tune=2.0, who=None):
    """strokes: (seconds, [notes low to high], how hard 0-1, seconds long, palm on the strings 0-1, down?) -> one dry channel of n samples.

    One hand: a new stroke stops what it lands on. For strings that ring on through each other, play several one-string guitars and add them.
    kind "guitar" has tags hard and soft (soft is picked by itself under .45); kind "bass" has p, f, ff and staccato."""
    rng, out = np.random.default_rng(seed), np.zeros(n, "f")
    strokes = sorted(strokes, key=lambda s: s[0])
    drift = rng.normal(0, tune, 128)
    for i, (t, notes, v, d, palm, down) in enumerate(strokes):
        stop = min(t + d, strokes[i + 1][0] if i + 1 < len(strokes) else 1e9)
        order = notes if down else notes[::-1]
        gap = (.0032 if len(notes) < 4 else .0045) * rng.uniform(.7, 1.3)
        for j, m in enumerate(order):
            ledger.note(who or kind, t, m, stop - t)
            y = note(kind, m, tag if v > .45 or kind == "bass" else "soft", int(rng.integers(8)))
            a = t + j * gap
            k = min(len(y), max(200, round((stop - a) * SR) + 260))
            y = y[:k].copy()
            w = 2 ** (drift[m] / 1200 * rng.uniform(.4, 1.2))
            y = np.interp(np.arange(0, k - 1, w), np.arange(k), y).astype("f")
            u = np.arange(len(y)) / SR
            if palm:
                y = (1 - palm) * y * .55 + palm * lowpass(y, 1900 + 900 * v, 1) * 1.5 * np.exp(-u / (.055 + .05 * (1 - palm))).astype("f")
            f = min(len(y), 300)
            y[-f:] *= np.linspace(1, 0, f, dtype="f") ** 1.5
            b = round(a * SR)
            if 0 <= b < n:
                y = y[: n - b]
                out[b: b + len(y)] += y * v * rng.uniform(.92, 1.06) * (1 if j == 0 or not down else .9)
    return out


# Loudspeakers, drawn by hand: (Hz, dB)
CAB = dict(
    brit=[(30, -30), (70, -9), (95, 0), (130, 2.5), (220, 0), (420, -4), (800, -3), (1300, -1), (2000, 2.5), (2700, 5), (3500, 4), (4300, 1), (5200, -5), (6500, -14), (9000, -28), (20000, -60)],
    chime=[(30, -34), (80, -12), (120, -1), (200, 1.5), (350, -1), (650, -3.5), (1100, -1.5), (1800, 1), (2600, 3), (3600, 5.5), (4700, 3.5), (6000, -3), (7500, -11), (10000, -24), (20000, -55)],
    warm=[(30, -34), (80, -8), (120, 0), (200, 1.5), (350, 0), (650, -1.5), (1100, -1), (1800, -1), (2600, -2.5), (3600, -6), (4700, -11), (6000, -18), (8000, -30), (20000, -62)],
    small=[(30, -50), (120, -24), (220, -7), (400, 0), (800, 2), (1500, 3), (2600, 2), (3400, -4), (4500, -16), (8000, -40), (20000, -70)],
    fridge=[(25, -20), (45, -3), (70, 1.5), (120, 1), (250, -2), (500, -3), (900, 0), (1600, 1.5), (2600, 0), (3600, -6), (5000, -16), (9000, -36), (20000, -60)],
    # drawn from what is left of guitars alone on records: hard over 3.5 kHz, whatever the amplifier
    twin=[(30, -34), (80, -9), (120, -2), (200, 1), (350, 0), (650, -3), (1100, -3), (1800, 1), (2500, 4), (3100, 2), (3700, -6), (4600, -12), (6000, -20), (10000, -40), (20000, -60)],
    fuzz=[(30, -30), (80, -8), (130, 0), (250, 2), (450, 1), (800, -4), (1300, -5), (2000, 0), (2900, 3.5), (4000, 3), (5200, 0), (6500, -7), (8500, -20), (12000, -40), (20000, -60)],
    push=[(30, -32), (80, -9), (120, -2), (200, 0), (350, 1), (650, 2), (1100, 0), (1700, 1.5), (2500, 2.5), (3400, 0), (4300, -5), (5500, -14), (7500, -26), (11000, -45), (20000, -60)],
    sing=[(30, -32), (80, -8), (120, 0), (200, 2), (350, 3), (650, 3), (1100, 1), (1700, 1), (2500, 0), (3400, -3), (4300, -8), (5500, -17), (7500, -28), (11000, -46), (20000, -60)])


@lru_cache(None)
def speaker(kind, seed=0, size=2048):
    """A loudspeaker and one microphone: the drawn curve with small, uneven teeth in it, and no pre-echo."""
    f = np.fft.rfftfreq(size * 4, 1 / SR)
    hz, g = zip(*CAB[kind])
    rng = np.random.default_rng(seed + 77)
    x = np.log2(np.maximum(f, 20))
    teeth = sum(rng.uniform(.4, 1.3) * np.sin(2 * np.pi * (x * r + rng.random())) for r in (2.1, 3.7, 6.3, 9.1)) * np.clip((x - 7.5) / 2, 0, 1)
    lin = 10 ** ((np.interp(x, np.log2(hz), g) + teeth) / 20)
    c = np.fft.irfft(np.log(lin + 1e-6))
    w = np.zeros_like(c)
    w[0], w[1: len(c) // 2], w[len(c) // 2] = 1, 2, 1
    h = np.fft.irfft(np.exp(np.fft.rfft(c * w)))[:size]
    h[-600:] *= np.linspace(1, 0, 600)
    return (h / np.sqrt((np.abs(np.fft.rfft(h, 8192))[34:700] ** 2).mean())).astype("f")


def amp(di, drive, cab="brit", tight=130, push=6, bite=0.0, seed=0, sag=0.0):
    """One dry channel in, one amplified channel out, at a fixed level.

    drive in dB: 5 clean, 12 frays when you dig in, 18 a crunch, 26 a lot, 36 a wall (which reads as metal).
    tight: Hz under which the bass is held back before the distortion. push: dB of extra middle. bite: extra pick."""
    fast, out = SR * 4, np.zeros(len(di), "f")
    live = np.flatnonzero(np.abs(di[: len(di) // 512 * 512]).reshape(-1, 512).max(1) > 1e-5)
    if not len(live):
        return out
    a, z = live[0] * 512, min(len(di), (live[-1] + 60) * 512)
    x = soxr.resample(di[a:z].astype("f"), SR, fast)
    x *= np.float32(.05 / (np.sqrt((di[a:z] ** 2).mean()) + 1e-9))

    def running(*q, **k):
        """A filter that remembers where it was, so the whole can go through in pieces that stay in the cache: four times as fast as one array after another."""
        sos = butter(*q, fs=fast, output="sos", **k)
        state = np.zeros((len(sos), 2))

        def go(piece):
            y, state[:] = sosfilt(sos, piece, zi=state)
            return y
        return go
    low, middle, pick, slow = running(1, tight, btype="highpass"), running(1, [650, 2600], btype="bandpass"), running(1, 3200, btype="highpass"), running(1, 7)
    tubes, last = running(1, [45, 7800], btype="bandpass"), running(2, 11000)
    for i in range(0, len(x), 1 << 15):
        p = low(x[i: i + (1 << 15)])
        p = p + (10 ** (push / 20) - 1) * middle(p) + bite * pick(p)
        if sag:
            p = p / (1 + sag * slow(np.abs(p)) / .05)
        p = tubes(np.tanh(p * 10 ** (drive / 20) + .22) - np.tanh(.22))
        x[i: i + len(p)] = last(np.tanh(1.7 * p - .1) + np.tanh(.1))
    y = soxr.resample(x, fast, SR)[: z - a]
    y = fftconvolve(y, speaker(cab, seed))[: z - a].astype("f")
    out[a: a + len(y)] = y * (.1 / (np.sqrt((y ** 2).mean()) + 1e-9))
    return out


def travel(lane, end, rng, shake):
    """Where the bar is, in semitones, every 16 samples. It leaves late, arrives a little off and settles; it rocks only after it has rested a while, and wider the longer it rests."""
    step = 16 / SR
    c = np.arange(int(np.ceil(end / step)) + 1) * step
    pitch = np.full(len(c), float(lane[0][1][0][1]))
    for j, (t, path, long, v) in enumerate(lane):
        stop = lane[j + 1][0] if j + 1 < len(lane) else end
        here, now = c >= t - .001, pitch[max(0, np.searchsorted(c, t) - 1)]
        if j and abs(now - path[0][1]) > .1:  # carried over while the palm is down
            u = np.clip((c - t + .1) / .085, 0, 1)
            pitch += (path[0][1] - now) * (.5 - .5 * np.cos(np.pi * u))
        elif not j:
            pitch[:] = path[0][1]
        base, off = np.full(here.sum(), float(path[0][1])), 0.
        x = c[here] - t
        for (a, p), (b, q) in zip(path, path[1:]):
            if p == q:
                continue
            wide = b - a
            a = a + rng.uniform(0, .22) * wide
            b = a + wide * rng.uniform(.62, 1.02)
            u = np.clip((x - a) / max(.05, b - a), 0, 1) ** np.exp(rng.normal(-.05, .28))
            off = float(np.clip(rng.normal(-.12, .2), -.42, .24)) * min(1, abs(q - p) / 3) * np.sign(q - p)
            base += (q - p + off) * (.5 - .5 * np.cos(np.pi * u))
            base -= off * (.5 - .5 * np.cos(np.pi * np.clip((x - b - .02) / rng.uniform(.12, .34), 0, 1)))
        pitch[here] = base
    speed = np.abs(np.gradient(pitch, step))
    rest, r = np.zeros(len(c)), 0.
    for i, moving in enumerate(speed > 1.2):
        r = 0. if moving else r + step
        rest[i] = r
    grow = np.clip((rest - .3) / 1.1, 0, 1) ** 1.3
    grow = np.convolve(np.pad(grow, 150, "edge"), np.hanning(301) / 150, "valid")
    rate = 5.0 + .35 * np.interp(c, np.arange(0, end + 2, 1.), rng.normal(0, 1, len(np.arange(0, end + 2, 1.))))
    rock = shake * 1.5 * grow * (np.sin(2 * np.pi * np.cumsum(rate) * step) - .25)
    drift = np.interp(c, np.arange(0, end + 1, .3), rng.normal(0, .018, len(np.arange(0, end + 1, .3))))
    return c, pitch + rock + drift, speed


def steel(lanes, n, seed=0, shake=.09, drive=6, cab="warm", swell=.07, far=.5, seconds=2.8):
    """A steel guitar: a bar sliding on strings that were picked once, a foot on the volume, an amplifier, a long room. (samples, 2)

    lanes: one list for each string that sounds, usually one or two, of picks [(seconds, [(seconds in, midi) ..], seconds long, how hard 0-1)]. The bar is moving most of the time:
    each pick is a path through notes, and between two of its points the pitch leaves and arrives slowly. On the record this was measured from, a step of a tone to a fourth took .4 to .9
    seconds, a new pick came every 1 to 1.6 seconds and often just before the bar moved, and one string stayed while the other moved under it.
    shake: semitones of the hand's rocking once it has rested. swell: how slowly the foot lets a pick through. far: how much of the room, which keeps the note just left sounding under the next.
    """
    tune = json.loads((BANKS / "electric" / "tuning.json").read_text())
    have = sorted({int(k.split("_")[0]) for k in tune})
    rng, dry = np.random.default_rng(seed), np.zeros(n, "f")
    for lane in lanes:  # each string gets its own path through the amplifier: together they ground on each other, "crowded and buzzy"
        di = np.zeros(n, "f")
        lane = sorted(lane, key=lambda r: r[0])
        if not lane:
            continue
        _, bar, moving = travel(lane, n / SR, rng, shake)
        for j, (t, path, long, v) in enumerate(lane):
            stop = min(t + long, lane[j + 1][0] + .02 if j + 1 < len(lane) else 1e9)
            size = round((stop - t) * SR)
            if size < 400:
                continue
            for (u, m), (w, _) in zip(path, [*path[1:], (long, 0)]):
                ledger.note("steel", t + u, m, min(w, stop - t) - u)
            step = 48
            c = np.arange(0, size + 2 * step, step) / SR
            here = np.minimum(round(t * SR / 16) + 3 * np.arange(len(c)), len(bar) - 1)
            pitch, speed = bar[here], moving[here]
            near = min(have, key=lambda b: abs(b - pitch.max()))
            key = f"{near}_{1 + j % 2}"
            raw, _ = sf.read(BANKS / "electric" / f"{key}.flac", dtype="float32")
            rate = 2 ** ((pitch - near - tune[key] / 100) / 12)
            raw = np.pad(raw, (0, max(0, int(rate.sum() * step) + 4800 - len(raw))))
            y = render_voice(raw, np.stack([rate, np.ones(len(rate))], 1).astype("f"), step, size)
            # The foot goes down as the string dies: what it loses after its first moment it gets back, up to 16 dB. A steel bar is heavy and hardly takes
            # anything from the overtones, a finger does, and these strings were held by a finger. So the overtones get theirs back separately.
            parts = [lowpass(y, 750, 2)]
            parts.append(y - parts[0])
            for q, back in ((0, 6), (1, 12)):
                e = np.sqrt(np.convolve(parts[q] ** 2, np.ones(4801) / 4801)[2400: 2400 + size]) + 1e-6
                parts[q] = parts[q] * np.minimum(e[: SR // 3].max() / e, back) ** .8
            y = parts[0] + 1.35 * parts[1]
            y = y / (np.sqrt((y ** 2).mean()) + 1e-9) * (.35 + .65 * v) * .05
            u = np.arange(size) / SR
            y *= np.clip(u / (swell * (1.6 - v)), .22, 1) * np.clip((stop - t - u) / .09, 0, 1) ** 1.3
            y *= 1 + .16 * np.sin(np.pi * np.clip(u / (stop - t), 0, 1))
            y = y + 3.2 * (y ** 2 - (y ** 2).mean())  # each string through its own pickup: the octave, which a clean recording high up the neck has little of
            y[:240] *= np.linspace(0, 1, min(240, size), dtype="f")
            # A steel bar on wound strings whispers while it moves.
            whisper = band(rng.standard_normal(size, dtype="f"), 900, 3600) * np.interp(u, c, np.minimum(speed / 14, 1)).astype("f")
            y = y + .0009 * whisper
            a = round(t * SR)
            if 0 <= a < n:
                di[a: a + size] += y[: n - a].astype("f")
        dry += lowpass(amp(di, drive, cab, 90, 1, 0, seed + 3), 3300, 2) * (np.sqrt((di ** 2).mean()) / .05)
    y = fx(both(dry), bell(420, 2.5, .7), bell(1500, -2, .8), comp(-24, 2.2, 25, 220))
    back = np.zeros_like(y)
    put(back, band(y, 250, 3000), .19, -9)
    put(back, band(y, 300, 2400), .38, -16)
    return y + back[:, ::-1] + far * room(y + back, seconds, 1.15, 3600)


# written as notes

def strokes(notes):
    """Notes as strokes of one hand: what starts together is one chord."""
    out = []
    for at, key, long, hard, how in sorted(notes):
        if out and at - out[-1][0][0] < .012:
            out[-1].append((at, key, long, hard, how))
        else:
            out.append([(at, key, long, hard, how)])
    return [(c[0][0], [n[1] for n in c], max(n[3] for n in c), max(n[2] for n in c), .9 if "palm" in c[0][4] else 0, "up" not in c[0][4]) for c in out]


@instrument("electric_guitar", 40, 88, ways=("palm", "up"))
def electric_guitar(notes, seconds, seed=0, drive=9, cab="chime", tight=150, push=3, bite=.4, touch="hard"):
    """One guitarist and an amplifier; a new stroke stops the last one. drive: dB, 5 clean, 12 frays, 18 a crunch, 26 a lot. cab: chime warm brit fridge. touch: hard, or soft for a plain finger."""
    return .5 * both(amp(strings(strokes(notes), round(seconds * SR), seed, tag=touch), drive, cab, tight, push, bite, seed))


@instrument("steel_guitar", 45, 88, ways=("slide",))
def steel_guitar(notes, seconds, seed=0, shake=.09, drive=6, far=.5):
    """A bar on a string, a foot on the volume. "slide": the bar moves there without a new pick. shake: semitones of the hand's rocking. far: how much room."""
    lanes = []
    for at, key, long, hard, how in sorted(notes):
        if "slide" in how and lanes:
            lane = min(lanes, key=lambda lane: abs(lane[-1][1][-1][1] - key))
            begun, path, _, v = lane[-1]
            lane[-1] = begun, [*path, (at - begun, key)], at + long - begun, v
            continue
        lane = next((lane for lane in lanes if at - lane[-1][0] > .012), None)  # two notes picked together are two strings
        if lane is None:
            lanes.append(lane := [])
        lane.append((at, [(0., key)], long, hard))
    return steel(lanes, round(seconds * SR), seed, shake=shake, drive=drive, far=far)
