"""The fan in the air shaft. It turns at one speed all night and that speed is a low B, 61.7 a second. Nobody hears it until it stops.

It is written as a wheel and not as a note: how fast it is going decides the pitch, how loud it is, how much of it is blade and how much is air, and how fast the uneven blade comes round."""
import numpy as np
from scipy.signal import butter, sosfilt

from paperband import SR
from paperband.sound import band, put, room, silence
from .score import FAN, SCORE as s

B = 61.735


def speed():
    """0 to 1 for every sample. A motor that is switched off runs down slower and slower; one that is switched on hurries, then settles."""
    t = np.arange(s.N) / SR
    v = np.zeros(s.N)
    for on, up, off, down in FAN:
        rise = 1 - np.exp(-np.clip(t - on, 0, None) / (up / 4.2)) if up else np.ones(s.N)
        rise = np.clip(rise / (1 - np.exp(-4.2)), 0, 1) if up else rise
        fall = np.where(t < off, 1, np.clip(1 - (t - off) / down, 0, 1) ** 1.6)
        v = np.maximum(v, np.where(t >= on, rise, 0) * fall)
    return v


def fan():
    rng, v = np.random.default_rng(7), speed()
    n, t = s.N, np.arange(s.N) / SR
    slow = lambda every, wide: np.interp(t, np.arange(0, t[-1] + 2 * every, every), 1 + wide * rng.normal(size=len(np.arange(0, t[-1] + 2 * every, every))))
    turn = 2 * np.pi * np.cumsum(B * v * (1 + .0007 * (slow(.9, 1) - 1))) / SR
    out = np.zeros((n, 2), "f")
    # the shaft is a pipe: it likes some of the wheel's overtones and not others, and those are the ones a small loudspeaker can play
    for k, g in {1: 1., 2: .8, 3: .5, 4: .4, 5: .05, 6: .16, 8: .1, 9: .03, 12: .035, 16: .014}.items():
        for side in (0, 1):
            y = np.sin(k * turn + rng.uniform(0, 2 * np.pi)) + .35 * np.sin(k * turn * 1.0011 + rng.uniform(0, 6))
            out[:, side] += (g * y * slow(.35 + .1 * k, .13) * v ** (1.1 + .25 * k)).astype("f")
    bent = .05 + .4 * np.clip(1 - v, 0, .6)  # six blades, one of them bent: at full speed it is a hum, and as it slows you begin to hear them go by
    out *= (1 + bent * np.sin(turn / 6) + .4 * bent * np.sin(turn / 3 + 1))[:, None].astype("f")
    puff = np.stack([sosfilt(butter(2, [140, 900], "bandpass", fs=SR, output="sos"), rng.normal(size=n)) for _ in (0, 1)], 1)
    out += (.3 * puff * (v ** 2.5 * (1 + 2 * bent * np.sin(turn / 6 + .5)))[:, None]).astype("f")
    mid = out.mean(1, keepdims=True)  # in the middle of the building, not one half in each ear
    side = out - mid
    return (1.4 * mid + .5 * band(side, 160, 6000)) * .1


def switch():
    """A contactor in a cupboard: a clack, and the thing it is screwed to."""
    out, rng = silence(s.N), np.random.default_rng(3)
    u = np.arange(int(.25 * SR)) / SR
    for on, up, off, _ in FAN:
        for t, g in ((on, up > 0), (off, off < s.N / SR - .5)):
            if not g:
                continue
            y = sum(a * np.sin(2 * np.pi * f * u + rng.uniform(0, 6)) * np.exp(-u / d) for f, a, d in ((87, 1.2, .05), (212, .8, .03), (640, .35, .012), (1730, .3, .007), (3100, .16, .004))) + .5 * rng.normal(size=len(u)) * np.exp(-u / .003)
            put(out, np.stack([y, y], 1).astype("f") * .3, t, 0)
            put(out, np.stack([y, y], 1).astype("f") * .16, t + .019, 0, .2)
    return out + .5 * room(band(out, 150, 4000), .7, .6, 3000)


PLAYERS = dict(fan=fan, switch=switch)
