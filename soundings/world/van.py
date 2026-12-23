"""A van that plays one tune: a small steel comb, a cheap amplifier, a horn on the roof, and the street it drives through.

The comb is instruments/musicbox.py. Measured on a real van in a street (Freesound 171249, CC0): everything between 250 and 2000 Hz, 15 dB less by 3 kHz.

The street is geometry. Every path from the horn to each ear (straight, off the houses on either side, off the ground) has its own length at every moment, so delay, Doppler, loudness, dullness
and side all come out of one drawing. drive() takes where the van is; nothing in it is called "Doppler"."""
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

from .. import SR
from ..sound import band, room

COLD = 328.4  # metres a second at five below zero
SEMITONE = COLD * (2 ** (1 / 12) - 1) / (2 ** (1 / 12) + 1)  # 9.48 m/s, 34 km/h: a tune falls exactly a semitone as it goes by


def horn(x, drive=1.6):
    """Pickup, amplifier and a folded horn: nothing under 380 Hz, a nose at 900 and 1900, a hole at 4500."""
    x = x / (np.sqrt((x[np.abs(x) > 1e-4] ** 2).mean()) + 1e-9) * .22 if np.abs(x).max() > 1e-4 else x
    x = x + .35 * x ** 2  # a coil hears a tine swinging past it a little more on one side
    x = np.tanh(drive * (x - x.mean()) + .12) - np.tanh(.12)
    f = np.fft.rfftfreq(4096, 1 / SR)
    hz, g = zip(*[(40, -60), (200, -38), (320, -14), (420, -3), (560, 0), (800, 3), (950, 4), (1300, 1), (1900, 4), (2600, 1), (3400, -2), (4500, -11), (5600, -7), (7500, -20), (11000, -40), (24000, -70)])
    c = np.fft.irfft(np.log(10 ** (np.interp(np.log2(np.maximum(f, 20)), np.log2(hz), g) / 20)))
    w = np.zeros(len(c))
    w[0], w[1:len(c) // 2], w[len(c) // 2] = 1, 2, 1
    h = np.fft.irfft(np.exp(np.fft.rfft(c * w)))[:2048]
    y = fftconvolve(x, h)[:len(x)]
    return (y / (np.abs(y).max() + 1e-9)).astype("f")


def track(points, step=.004):
    """points: [(seconds, x, y)], joined by straight lines and rounded like a van goes round a corner. Returns times and places."""
    t = np.arange(points[0][0], points[-1][0], step)
    p = np.stack([np.interp(t, [q[0] for q in points], [q[i] for q in points]) for i in (1, 2)], 1)
    k = np.hanning(int(.9 / step))
    k /= k.sum()
    q = np.stack([np.convolve(np.pad(p[:, i], len(k), mode="reflect", reflect_type="odd"), k, "same")[len(k):-len(k)] for i in (0, 1)], 1)
    return t, q


def heard(t, place, ear=(0., 0.)):
    """For every moment t it leaves the horn: when it gets to the ear, and how far it had to go."""
    far = np.sqrt(((place - np.array(ear)) ** 2).sum(1) + 1.6 ** 2)  # the horn is on the roof
    return t + far / COLD, far


def emitted(t, place, when):
    """When it has to leave the horn to be heard at `when`."""
    return np.interp(when, heard(t, place)[0], t)


def _dull(y, cut, block=960):
    """One low pass whose corner moves with cut (Hz, one value a block)."""
    out, z = np.zeros_like(y), np.zeros((1, 2))
    for i in range(0, len(y), block):
        sos = butter(2, float(np.clip(cut[min(i // block, len(cut) - 1)], 180, 21000)), fs=SR, output="sos")
        out[i:i + block], z = sosfilt(sos, y[i:i + block], zi=z)
    return out


def drive(x, t, place, n, near=3.0, power=1.0, walls=7.5, wet=.5, hidden=None, back=.35, head=.05):
    """x: what the horn plays (seconds on the van's own clock, starting at t[0]). t, place: track(). n: samples of result, which begins at 0 on the listener's clock.
    You stand at (0, 0) facing the street (y grows away from you), the van goes by along x. walls: metres to the houses. power: 1 is real; .7 is what fits on a record.
    hidden: (seconds) before which it is still round the corner and only its echo comes. back: how much of the horn's top is left behind it."""
    now, block = np.arange(n) / SR, 960
    grid = np.arange(0, n, 48) / SR
    going = np.gradient(place, t, axis=0)
    going /= np.linalg.norm(going, axis=1, keepdims=True) + 1e-6
    out = np.zeros((n, 2), "f")

    def path(ear, flip, off):
        """flip: a mirror of the street in a wall at y = flip, or None."""
        p = place.copy()
        g = going.copy()
        if flip is not None:
            p[:, 1], g[:, 1] = 2 * flip - p[:, 1], -g[:, 1]
        when, far = heard(t, p, ear)
        te = np.interp(grid, when, t, left=-9, right=-9)
        r = np.interp(grid, when, far)
        to = np.array(ear) - p
        facing = (to * g).sum(1) / (np.linalg.norm(to, axis=1) + 1e-6)  # 1 it points at you, -1 it has gone
        c = np.interp(grid, when, facing)
        side = np.interp(grid, when, (p[:, 0] - ear[0]) / (np.linalg.norm(to, axis=1) + .8))
        s = np.interp(now, grid, te - t[0]) * SR
        i = np.clip(np.floor(s).astype(int), 1, len(x) - 3)
        f = (s - i).astype("f")
        a, b, d, e = x[i - 1], x[i], x[i + 1], x[i + 2]
        y = b + .5 * f * (d - a + f * (2 * a - 5 * b + 4 * d - e + f * (3 * (b - d) + e - a)))
        y = np.where((np.interp(now, grid, te) > t[0]) & (s < len(x) - 3), y, 0).astype("f")
        gain = (near / np.maximum(r, near * .6)) ** power * (back + (1 - back) * (.5 + .5 * c) ** .8)
        return y * np.interp(now, grid, gain).astype("f") * off, r[::20], c[::20], side[::20]

    for q, ear in enumerate(((-head, 0.), (head, 0.))):
        for flip, off in ((None, 1.0), (walls, .42), (-2.2, .33)):
            y, r, c, side = path(ear, flip, off)
            toward = side * (1 if q else -1)  # 1: on this ear's side
            cut = 16000 / (1 + (r / 45) ** 1.2) * (.38 + .62 * (.5 + .5 * c)) * np.where(toward < 0, 1 + .72 * toward, 1) * (.6 if flip is not None else 1)
            if hidden is not None and flip is None:
                y = y * np.clip((now - hidden) / .5, 0, 1).astype("f") ** 1.5
            elif hidden is not None:
                y = y * (.3 + .7 * np.clip((now - hidden) / .5, 0, 1).astype("f"))
            y = _dull(y, cut) * np.interp(np.arange(n), np.arange(len(toward)) * block, 1 + .72 * np.minimum(toward, 0)).astype("f")
            out[:, q] += y
    # the rest of the street answers for a second and a half, dull with snow
    far = np.interp(now, *heard(t, place)).astype("f")
    send = np.stack([far * 0, far * 0], 1)
    s = np.interp(now, heard(t, place)[0], t - t[0], left=0, right=0) * SR
    send[:] = np.interp(s, np.arange(len(x)), x)[:, None]
    send *= ((near / np.maximum(far, near)) ** (power * .55))[:, None]
    return (out + wet * room(band(send, 380, 2600), 1.7, 1.25, 2400)[:n]).astype("f")
