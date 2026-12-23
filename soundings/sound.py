"""Small tools for shaping a sound. All of them take and return (samples, 2) float32 at 48 kHz unless they say otherwise."""
import ctypes as ct
from functools import lru_cache

import numpy as np
import pedalboard as pb

from . import SR, ledger
from .band import keys as _keys
from .band import kit as soft_kit  # noqa: F401
from .band.feel import humanize  # noqa: F401
from .dsp import band, db, kernel, limit, put, render_voice, rms, room, spread, trim  # noqa: F401

# put(out, sound, seconds, dB=0, pan=0)  adds a sound to a track, in place
# band(x, low Hz, high Hz)               keeps what is between
# room(x, seconds, size, dark Hz)        only the reflections, no direct sound
# trim(x, fade in s, fade out s)         no clicks at the ends
# fx(x, bell(Hz, dB, width), shelf(Hz, dB), comp(threshold, ratio, attack ms, release ms))


def silence(n):
    return np.zeros((n, 2), "f")


def both(y):
    return np.repeat(np.asarray(y, "f")[:, None], 2, 1)


INSTRUMENTS = _keys.INSTRUMENTS


def keys(name, notes, seconds, seed=0, who=None, **how):
    """Recorded instruments. notes: [(seconds, midi, seconds long, how hard 0-1)].
    bass_electric 26-72, bass_upright 24-55, piano_soft, piano_upright, rhodes (needs credit), vibraphone, marimba, glockenspiel,
    strings, pad; sub_synth is the only one of these that is not a recording. And the players in band/guests.py, who take one thing more, `how`:
    harmonium, accordion (bellows), piano_felt (pedal), tape_flutes, tape_strings (wide, pedal), synth (patch, knob, gate, and any setting in band/synth.py), harmonica (key, fat, hands, drive), horns (fall)."""
    for t, p, d, _ in notes:
        ledger.note(who or name, t, p, d)
    bad = [n for n in notes if name == "bass_electric" and n[1] < 30]  # its two lowest recordings click: play them from two frets up, slowed
    if not bad:
        return _keys.play(name, notes, seconds, seed=seed, **how)
    out = _keys.play(name, [n for n in notes if n not in bad] or [(0, 40, .1, 0)], seconds, seed=seed)
    r = 2 ** (-2 / 12)
    for i, (t, p, d, v) in enumerate(bad):
        y = _keys.play(name, [(.02, p + 2, d * r, v)], d * r + .4, seed=seed + i)
        k = np.arange(0, len(y) - 1, r)
        put(out, np.stack([np.interp(k, np.arange(len(y)), c) for c in y.T], 1).astype("f"), t - .02 / r, 0)
    return out


def fx(x, *plugins):
    return pb.Pedalboard(list(plugins))(
        np.ascontiguousarray(x.T, dtype="f"), SR
    ).T.copy()


def bell(f, g, q=0.85):
    return pb.PeakFilter(cutoff_frequency_hz=f, gain_db=g, q=q)


def shelf(f, g):
    return pb.HighShelfFilter(cutoff_frequency_hz=f, gain_db=g, q=0.707)


def comp(t, r, a, b):
    return pb.Compressor(threshold_db=t, ratio=r, attack_ms=a, release_ms=b)


def level(x):
    """Loudness while it is playing, roughly in LUFS: quiet stretches are left out."""
    y = fx(x, shelf(1681, 4), pb.HighpassFilter(cutoff_frequency_hz=38))
    w = SR // 10
    power = (
        np.mean(y[: len(y) // w * w].reshape(-1, 2 * w) ** 2, axis=1, dtype=np.float64)
        * 2
    )
    m = np.convolve(power, np.ones(4) / 4, mode="valid")
    if m.max() < 1e-11:
        return -120
    active = m[m > 1.18e-7]
    if not len(active):
        return -100
    return 10 * np.log10(active[active > np.mean(active) / 10].mean()) - 0.691


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def filtered_noise(rng, n, lo, hi):
    x = band(rng.standard_normal(n, dtype="f"), lo, hi)
    return x / max(rms(x), 0.000001)


def add1(x, start, y, gain=1.0):
    k = round(start * SR)
    a = max(0, -k)
    b = min(len(y), len(x) - k)
    if b > a:
        x[k + a : k + b] += gain * y[a:b]


@lru_cache(None)
def modes_fn():
    f = kernel().snd_modes
    f.argtypes = [
        ct.c_void_p,
        ct.c_size_t,
        ct.c_void_p,
        ct.c_size_t,
        ct.c_size_t,
        ct.c_void_p,
        ct.c_size_t,
    ]
    f.restype = ct.c_int
    return f


def controls(n, step=96):
    return (np.arange((n + step - 1) // step) + 0.5) * step / SR


def modes(n, table, pitch=None, step=96):
    y = np.zeros(n, dtype="f")
    curve = (
        np.ones((n + step - 1) // step)
        if pitch is None
        else np.ascontiguousarray(pitch, dtype="d")
    )
    z = np.ascontiguousarray(table, dtype="d")
    assert z.ndim == 2 and z.shape[1] == 4
    result = modes_fn()(
        z.ctypes.data, len(z), curve.ctypes.data, curve.size, step, y.ctypes.data, n
    )
    if result:
        raise ValueError(f"Invalid modal data ({result})")
    return y


def edge_env(y, start, stop):
    a = min(len(y), round(SR * start))
    b = min(len(y), round(SR * stop))
    y[:a] *= np.sin(np.linspace(0, np.pi / 2, a, dtype="f")) ** 2
    if b:
        y[-b:] *= np.cos(np.linspace(0, np.pi / 2, b, dtype="f")) ** 2
    return y
