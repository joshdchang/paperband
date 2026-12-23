"""Everything that shapes a sound. A sound is (samples, 2) float32 at 48 kHz, or (samples,) where it says one channel. Measuring is measure.py.

put(out, sound, seconds, dB, pan)      adds a sound to a track, in place: this is how everything is placed in time
fx(x, bell(Hz, dB, width), shelf(Hz, dB), comp(threshold, ratio, attack ms, release ms))
band(x, low Hz, high Hz)               keeps what is between
room(x, seconds, size, dark Hz)        only the reflections, no direct sound
trim(x, fade in s, fade out s)         no clicks at the ends
stand(x, pan)                          somewhere between left (-1) and right (1)"""
from functools import lru_cache

import numpy as np
import pedalboard as pb
from scipy import signal

from . import SR, engine
from .measure import rms


def db(gain):
    """Decibels as a factor."""
    return 10.0 ** (gain / 20.0)


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def silence(n):
    return np.zeros((n, 2), "f")


# where a sound is: in time, and between left and right

def both(y):
    """One channel as two."""
    return np.repeat(np.asarray(y, "f")[:, None], 2, 1)


def sides(pan):
    return np.sqrt([1 - pan, 1 + pan])


def stand(y, pan):
    return (y[:, None] if y.ndim == 1 else y) * sides(pan).astype("f")


def put(dst, src, when=0.0, gain=0.0, pan=0.0):
    _lay(dst, src, when, (sides(pan) * db(gain)).astype("f"))


def add(dst, src, when, gain=1.0):
    """put() without the desk: any number of channels, a plain factor, nowhere in particular."""
    _lay(dst, src, when, float(gain))


def _lay(dst, src, when, gain):
    i = round(when * SR)
    a, b = max(-i, 0), min(len(dst) - i, len(src))
    if b <= a:
        return
    to, part = dst[i + a: i + b], src[a:b]
    pair = np.ndim(gain) > 0
    if dst.ndim == 2 and dst.shape[1] == 2 and (part.shape == to.shape or pair and part.shape in ((b - a,), (b - a, 1))) and dst.dtype == np.float32 and part.dtype in (np.float32, np.float64) \
            and to.flags.c_contiguous and part.flags.c_contiguous:
        engine.call("snd_lay", to, part, b - a, part.size // (b - a), part.dtype == np.float64, *(gain if pair else (gain, gain)))
    else:
        to += (part[:, None] if pair and part.ndim == 1 else part) * gain


def spread(x, factor):
    """Wider (over 1) or narrower."""
    x = pairs(x)
    out = np.empty_like(x)
    engine.call("snd_width", x, out, len(x), factor, wrong="a width has to be a number")
    return out


def open_out(x, width):
    """spread(), by a width that may be a line of its own."""
    m = x.mean(1, keepdims=True)
    return m + width * (x - m)


def pairs(x):
    x = np.ascontiguousarray(x, "f")
    if x.ndim != 2 or x.shape[1] != 2:
        raise ValueError("this needs two channels: (samples, 2)")
    return x


# beginnings and ends

def fade(y, attack=0.0, release=0.0):
    """In place."""
    n, m = min(len(y), round(attack * SR)), min(len(y), round(release * SR))
    tall = (-1,) + (1,) * (y.ndim - 1)
    if n:
        y[:n] *= (np.sin(np.linspace(0, np.pi / 2, n, dtype="f")) ** 2).reshape(tall)
    if m:
        y[-m:] *= (np.cos(np.linspace(0, np.pi / 2, m, dtype="f")) ** 2).reshape(tall)
    return y


def trim(x, attack=0.002, release=0.032):
    return fade(x.copy(), attack, release)


def auto(x, points):
    """A level drawn by hand, [(seconds, dB)], straight lines between. In place."""
    t, v = np.array([round(t * SR) for t, _ in points]), np.array([v for _, v in points])
    assert (np.diff(t) >= 0).all(), "time only goes forward"
    for i in range(0, len(x), 131072):
        part = x[i: i + 131072]
        part *= db(np.interp(np.arange(i, i + len(part)), t, v).astype("f")).reshape((-1,) + (1,) * (part.ndim - 1))
    return x


def warp(x, depth, seed, slow=.43, quick=5.1, block=1 << 15):
    """Uneven tape speed, one curve for both channels."""
    r = np.random.default_rng(seed)
    knots = np.arange(0, len(x) / SR + 1, .55)
    drift = r.normal(size=len(knots))
    out = np.empty_like(x)
    for a in range(0, len(x), block):
        n = min(block, len(x) - a)
        t = (a + np.arange(n)) / SR
        d = .0016 * np.sin(2 * np.pi * slow * t + seed) + .0011 * np.interp(t, knots, drift) + .00008 * np.sin(2 * np.pi * quick * t)
        place = np.clip(a + np.arange(n) + depth * d * SR, 0, len(x) - 1.001)
        i = place.astype(np.int64)
        f = (place - i).astype("f")[:, None]
        lo = i[0]
        near = x[lo:i[-1] + 2]
        i -= lo
        out[a:a + n] = near[i] * (1 - f) + near[i + 1] * f
    return out


# colour

@lru_cache(1024)
def _sections(lo, hi, order, rate):
    """A filter as the engine takes it: its sections, what they remember of a steady sound, and how far each end is turned round for a sound that goes through twice."""
    sos = signal.butter(order, [lo, hi] if lo and hi else lo or hi, "bandpass" if lo and hi else "highpass" if lo else "lowpass", fs=rate, output="sos")
    taps = 2 * len(sos) + 1 - min((sos[:, 2] == 0).sum(), (sos[:, 5] == 0).sum())
    return np.ascontiguousarray(sos), np.ascontiguousarray(signal.sosfilt_zi(sos)), 3 * int(taps)


def between(x, lo=None, hi=None, order=2, twice=False, exact=True, rate=SR):
    """What of a sound lies between lo and hi Hz; leave one out for an open end. twice: forwards and then backwards, so nothing in it is late. exact: worked out in 64 bits, for low corners."""
    x = np.asarray(x)
    x = x if x.dtype in (np.float32, np.float64) else x.astype("d")
    n, channels = len(x), x.shape[1] if x.ndim > 1 else 1
    if channels > 2:
        return np.stack([between(c, lo, hi, order, twice, exact, rate) for c in x.T]).T
    sos, steady, edge = _sections(lo, hi, order, rate)
    out, (hop, *apart) = np.empty(x.shape, "f", "F"), (q // x.itemsize for q in x.strides)
    engine.call("snd_filter", sos, steady, len(sos), edge, x, hop, *apart or (0,), out, n, channels, x.dtype == np.float64, exact or twice, twice, wrong="too short to filter there and back")
    return out


def band(x, lo, hi, order=2):
    return between(np.asarray(x, "f"), lo, hi, order, exact=False)


def lowpass(x, hz, order=2):
    return between(x, None, hz, order)


def highpass(x, hz, order=2):
    return between(x, hz, None, order)


def passband(x, lo=None, hi=None, order=2):
    """band() run forwards and backwards, so nothing in it is late. Leave out lo or hi for an open end."""
    return between(x, lo, hi, order, twice=True)


def tilt(y, amount, corner):
    """Everything over `corner` Hz raised or lowered by `amount` dB, gently (6 dB an octave)."""
    if abs(amount) < 0.1:
        return y
    b, a = signal.butter(1, corner, "high", fs=SR)
    return y + (db(amount) - 1) * signal.lfilter(b, a, y, axis=0).astype("f")


def fx(x, *plugins):
    return pb.Pedalboard(list(plugins))(np.ascontiguousarray(x.T, dtype="f"), SR).T.copy()


def bell(f, g, q=0.85):
    return pb.PeakFilter(cutoff_frequency_hz=f, gain_db=g, q=q)


def shelf(f, g):
    return pb.HighShelfFilter(cutoff_frequency_hz=f, gain_db=g, q=0.707)


def comp(t, r, a, b):
    return pb.Compressor(threshold_db=t, ratio=r, attack_ms=a, release_ms=b)


def limit(x, ceiling=-1.35, look=0.004, release=0.072):
    """Nothing gets past the ceiling (dB)."""
    x = pairs(x).copy()
    engine.call("snd_limit", x, len(x), db(ceiling), round(look * SR), release)
    return x


def tame(x, top):
    """Round off the very tip of a hit so it can be turned up without pricking."""
    return top * np.tanh(x / top)


# rooms

def room(x, seconds=1.5, size=0.78, dark=5800):
    x = pairs(x)
    out = np.empty_like(x)
    engine.call("snd_space", x, out, len(x), seconds, size, dark)
    return out


def through(x, answer):
    """Heard through a recorded or made answer, (samples, 2), one for each ear. Longer than x by the answer."""
    x = x if x.ndim > 1 else np.stack([x, x], 1)
    return np.stack([signal.oaconvolve(x[:, i], answer[:, i]) for i in (0, 1)], 1).astype("f")


# sounds made from nothing, one channel

def render_voice(samples, controls, step, frames, start=0.0):
    """A recording played at a speed and a level that both move: controls is (how many times as fast, factor) every `step` samples.
    Take the top off the recording first if it goes up a long way."""
    x, ctl = np.ascontiguousarray(samples, "f"), np.ascontiguousarray(controls, "f")
    if x.ndim != 1 or ctl.ndim != 2 or ctl.shape[1] != 2 or step < 1 or frames < 0:
        raise ValueError("needs one channel, and (speed, level) rows a positive step apart")
    out = np.zeros(frames, "f")
    engine.call("snd_play", x, len(x), ctl, len(ctl), step, out, frames, start, wrong="a speed or level that can't be, or too few of them for this long")
    return out


def modes(n, table, pitch=None, step=96):
    """Things that ring. table: rows of (Hz, how loud, how fast it dies, phase). pitch: factors every `step` samples, if it bends."""
    out, table = np.zeros(n, "f"), np.ascontiguousarray(table, "d")
    curve = np.ones((n + step - 1) // step) if pitch is None else np.ascontiguousarray(pitch, "d")
    assert table.ndim == 2 and table.shape[1] == 4
    engine.call("snd_modes", table, len(table), curve, curve.size, step, out, n)
    return out


def filtered_noise(rng, n, lo, hi):
    x = band(rng.standard_normal(n, dtype="f"), lo, hi)
    return x / max(rms(x), 0.000001)
