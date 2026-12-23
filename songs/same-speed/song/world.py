"""The railway. Everything here is a real recording from inside or beside a train.

ride: the carriage we sit in. ours: our wheels over the joints, near and to the left, two knocks to a joint, on the beat all the way through.
theirs: the other train, right. It comes up out of step, locks for the choruses, and at the end it drifts off.
tunnel: a Eurostar under the Channel."""
import numpy as np

from soundings.world.field import found
from soundings import SR
from soundings.sound import band, bell, db, fx, put, room, shelf, silence, trim
from .score import S, SCORE as s

NEAR = [("2727", 71.591), ("2727", 68.072), ("2727", 63.576), ("2727", 80.174), ("2727", 60.474)]
FAR = [("3341", 9.812), ("3341", 14.135), ("3341", 24.762)]


def knock(which, j, long, hz, deep):
    name, a = which[j % len(which)]
    y = found(name, a - .012, long + .02, semis=deep, peak=.6)
    n = len(y)
    y = band(y, 70, hz) * np.exp(-np.arange(n) / SR / (long * .33)).astype("f")[:, None]
    weight = found("3341", (9.812, 14.135, 24.762)[j % 3] - .012, long * 1.6, semis=deep - 12, peak=.75)[:n]
    y[: len(weight)] += band(weight, 45, 420) * np.exp(-np.arange(len(weight)) / SR / (long * .5)).astype("f")[:, None]
    return trim(y, .004, .03)


def clack(out, t, j, which, vol, pan, hz=3600, gap=None):
    """ka-KLUNK: the soft one half a beat early, the heavy one on time."""
    gap = s.U / 2 if gap is None else gap
    put(out, knock(which, j + 1, .13, hz * .7, -2), t - gap - .012, vol - 5, pan)
    put(out, knock(which, j, .24, hz, -7), t - .012, vol, pan)


def ours():
    out = silence(s.N)
    for bar in range(s.total):
        name, k = s.section(bar)
        vol = dict(open=-2, v1=-3, v2=-4, c1=-7, c2=-8, c3=-8, tunnel=-1, out=-1)[name]
        for i, q in enumerate((0, 2)):
            if (name == "tunnel" and k == 11 and i) or (name == "tunnel" and k == 0) or (name in ("v1", "v2") and k == 7 and i):
                continue
            if name == "out" and k == 7 and i:
                continue
            clack(out, s.at(bar, q), 2 * bar + i, NEAR, vol, -.45, 2300)  # any brighter and it is a finger snap at the ear
    echo = room(band(out, 200, 5000), 1.6, 1., 3500)
    a, z = round(s.at(S("tunnel")) * SR), round(s.at(S("tunnel", 11), 2) * SR)
    out[a:z] += .9 * echo[a:z]
    return out


def theirs():
    out = silence(s.N)
    t, j, lock = s.at(0) + .35, 0, s.at(S("v1"))
    while t < lock - .2:  # faster than us until it is level, so the knocks slide into step
        u = (t - s.at(0)) / (lock - s.at(0))
        clack(out, t, j, FAR, -20 + 13 * u, .9 - .2 * u, 1200 + 4500 * u, .17 + .03 * u)
        j += 1
        left = lock - t
        t += 2 * s.U * (.80 + .20 * u) if left > 2.2 * s.U else left
    for bar in range(s.total):
        name, k = s.section(bar)
        for i, q in enumerate((0, 2)):
            if name in ("c1", "c2", "c3") or (name in ("v1", "v2") and k >= 4 and not (k == 7 and i)):
                clack(out, s.at(bar, q), 2 * bar + i, FAR, -7 if name[0] == "c" else -11, .6)
    clack(out, s.at(S("tunnel", 11), 3), 1, FAR, 1, .6)  # out of the tunnel, and before she can look: they are still there
    t, j, end = s.at(S("out")), 0, s.at(S("out", 7))
    while t < end:
        u = (t - s.at(S("out"))) / (end - s.at(S("out")))
        clack(out, t, j, FAR, -6 - 20 * u, .6 + .38 * u, 5500 - 4600 * u, .2 + .05 * u)
        t += 2 * s.U * (1 + .09 * u + .02 * (j > 1))
        j += 1
    return out


def ride():
    """The room we are in: low, under everything, gone when the band is loud."""
    x = found("2727", 30, min(s.N / SR, 160) - .01, rms=.1)
    x = np.pad(x, ((0, max(0, s.N - len(x))), (0, 0)))[: s.N]
    t = np.arange(s.N) / SR
    T = lambda name, bar=0, q=0: s.at(S(name, bar), q)
    knots = [(0, -20), (.12, -11), (T("open", 2), -13), (T("open", 3), -15), (T("v1", 1), -19), (T("c1"), -26), (T("c1", 1), -60), (T("v2") - .5, -60), (T("v2", 1), -22), (T("c2"), -26), (T("c2", 1), -60),
             (T("tunnel", 11, 1.6), -60), (T("tunnel", 11, 2), -12), (T("c3"), -14), (T("c3", 1), -60), (T("out") - 1, -60), (T("out", 1), -17), (T("out", 6), -13), (T("out", 7), -15), (T("out", 7, 3.6), -70), (s.N / SR, -70)]  # silent before the knock in the recording at 134.5 s
    y = fx(band(x, 60, 7000), shelf(2500, -4))
    return y * db(np.interp(t, *zip(*knots))).astype("f")[:, None]


def tunnel():
    out = silence(s.N)
    a, z = s.at(S("tunnel")), s.at(S("tunnel", 11), 2)
    x = fx(found("0636", 40, z - a + .02, rms=.1), bell(90, 4), bell(400, 2), shelf(3000, -3))
    u = np.linspace(0, 1, len(x))
    x = x * db(np.interp(u, [0, .012, .1, .3, .75, 1], [-20, 2, -5, -8, -6, 0])).astype("f")[:, None]
    put(out, trim(x, .004, .02), a, -3)
    blow = found("3341", 9.80, .5, semis=-14, peak=.7)  # the air hits the glass
    blow = band(blow * np.exp(-np.arange(len(blow)) / SR / .16).astype("f")[:, None], 32, 420)
    put(out, blow, a - .01, 3)
    put(out, room(blow, 2.2, 1.2, 1500), a, -2)
    return out


def passing():
    """The other train arriving beside us: one rush of air from behind, right."""
    out = silence(s.N)
    x = found("1063", .9, 4.6, rms=.1)
    t = np.linspace(0, 1, len(x))
    x = band(x, 60, 9000) * (np.sin(np.pi * np.clip(t * 1.02, 0, 1)) ** .8).astype("f")[:, None]
    put(out, x, s.at(S("v1")) - 4.5, -3, .55)
    # the sound of rails under the first bars: single knocks alone read as somebody playing a drum
    for a, long, vol, fade in ((s.at(0) - .05, s.at(S("v1", 2)) - s.at(0), -7, 4.5), (s.at(S("out", 1)), 9.5, -5, 4.)):
        y = found("3341", 20 if long < 10 else 20, long, rms=.1)
        u = np.arange(len(y)) / SR
        put(out, y * (np.clip(u / .08 if a < 1 else u / 2, 0, 1) * np.clip((long - u) / fade, 0, 1)).astype("f")[:, None], a, vol, .1)
    return out


PLAYERS = dict(ours=ours, theirs=theirs, ride=ride, tunnel=tunnel, passing=passing)
