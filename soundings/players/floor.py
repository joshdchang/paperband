"""What is under the boards: a sub that is one voice and slides like one, and feet heard from below.

    sub(s, page.notes("sub", 32))        44 to 66 Hz is where it lives; enough of its octave and twelfth that a small speaker still tells you the tune
    below(s, [(seconds, how hard)])      a roomful of feet with the floor in between"""
import numpy as np

from .. import SR, ledger
from ..band.guests import crowd
from ..sound import band, bell, comp, fx, room, silence, trim


def sub(s, notes, glide=.055, front=.016, let=.07, warm=1.0, name="sub"):
    """notes: [(bar, beat, midi, beats, how hard)]. Notes that touch are one breath: the pitch slides and nothing is struck again."""
    n, hop = s.N, 48
    t = np.arange(n // hop + 1) * hop / SR
    pitch, amp = np.full(len(t), np.nan), np.zeros(len(t))
    rows = sorted((s.at(b, q), p, d * s.U, v) for b, q, p, d, v in notes)
    for i, (a, p, d, v) in enumerate(rows):
        ledger.note(name, a, p, d)
        z = a + d
        tied = i and a - (rows[i - 1][0] + rows[i - 1][2]) < .03
        on = i + 1 < len(rows) and rows[i + 1][0] - z < .03
        k = (t >= a) & (t < z + (0 if on else let))
        old = rows[i - 1][1] if tied else p
        u = t[k] - a
        pitch[k] = p + (old - p) * .5 * (1 + np.cos(np.pi * np.clip(u / glide, 0, 1))) + (0 if tied else .8 * np.exp(-u / .012))
        e = np.ones(k.sum()) if tied else .5 - .5 * np.cos(np.pi * np.clip(u / front, 0, 1))
        e = e * (1 - .16 * np.clip(u / max(d, .1), 0, 1))
        if not on:
            e = e * (.5 + .5 * np.cos(np.pi * np.clip((t[k] - z + .02) / let, 0, 1)))
        amp[k] = np.maximum(amp[k], e * v)
    live = np.isfinite(pitch)
    if not live.any():
        return silence(n)
    pitch = np.interp(t, t[live], pitch[live])
    f = np.interp(np.arange(n) / SR, t, 440 * 2 ** ((pitch - 69) / 12))
    a = np.interp(np.arange(n) / SR, t, amp)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph)
    edge = np.tanh(2.2 * a * (np.sin(ph) + .35 * np.sin(2 * ph + .4))) - .75 * np.tanh(2.2 * a) * body
    y = a * body + warm * .5 * band(np.repeat(edge[:, None].astype("f"), 2, 1), 60, 520)[:, 0]
    return trim(np.repeat((y * .25).astype("f")[:, None], 2, 1), .002, .01)


def below(s, hits, seed=9, size=.9):
    """The same people, under the floor: no slap, all weight, and the space down there answers a little late."""
    y = crowd("stomps", hits, s.N / SR + .5, seed, size)[: s.N]
    y = band(y, 34, 210)
    return fx(y * 3.2 + 1.6 * room(y, .8, .5, 1000)[: s.N], bell(62, 6, .9), comp(-24, 3, 12, 160))


def feet(s, hits, seed=4, size=1.0):
    """Everybody's feet on the boards, in the same room as the singing."""
    y = crowd("stomps", hits, s.N / SR + .5, seed, size)[: s.N]
    y = fx(y, bell(75, 5, .8), bell(400, -2), bell(2400, -2), comp(-26, 3, 8, 110))
    return y + .55 * room(y, .75, .62, 4200)[: s.N]
