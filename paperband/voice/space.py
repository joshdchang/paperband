"""The place a singer stands in: a man in the middle and himself around him, wide, long, and widest when he stops.

    from paperband.voice.space import around
    line = sung_by("told", s, TUNE, HOW)
    y = line + around(line, [sung_by("told", s, TUNE, HOW, seed=k) for k in (5, 8)], beat=60 / s.bpm)     on the voice bus and nowhere else

What it is for: a line alone in the middle is a thread, however good it is. Josh, 23 Dec 2026, on a mix that had one: "this really loses the fullness, the atmospheric feeling". On the record beside it the sides were 8 to 13 dB fuller
between 500 and 5000 Hz whenever the man sang, and it was all him: his other takes out at each side, and a long wide blur of all three that bends when he bends.
Four things, each of them made of nothing but what he sang:
  others   two more goes at it, one to each side. Different takes: a copy put beside itself is a comb. With only one take to hand, others may be left out and he is spread by a few cents and a few hundredths of a second instead
  cloud    all of them again and again within a tenth of a second, no two the same distance off and none of them still, in a room of some seconds that has its own answer at each side
  echo     the ends of his lines coming back from one side and then the other, darker each time
  bloom    while he sings the cloud stays behind him; when he stops it comes up, and that is what is left of the line
What the instrument or the voice hasn't got at the top is put in by warming what goes to the room, not by lifting it: a lifted room is hiss."""
import numpy as np
from scipy import signal

from .. import SR
from ..sound import band, both, fx, highpass, lowpass, pairs, room, shelf


def _slow(rng, n, every, by):
    """A line that wanders by about this much and never jumps: (n,)."""
    k = int(n / SR / every) + 4
    return by * np.interp(np.arange(n) / SR / every, np.arange(k), signal.savgol_filter(rng.standard_normal(k + 6), 5, 2)[3:-3]).astype("f")


def _late(x, seconds):
    """x as heard this many seconds late, a line that may move: which bends it."""
    at = np.arange(len(x), dtype="d") - seconds * SR
    return np.interp(at, np.arange(len(x)), x, left=0).astype("f")


def crowd(x, seed=0, many=7, least=.012, most=.11, moves=.0035):
    """x many times over at each side, all of them moving: (n,) or (n, 2) in, (n, 2) out, about as loud as it was."""
    x, rng = pairs(x), np.random.default_rng(seed + 70)
    out = np.zeros_like(x)
    for side in (0, 1):
        for k in range(many):
            u = (k + rng.uniform(.2, .8)) / many
            out[:, side] += rng.choice((-1, 1)) * (1 - .55 * u) * _late(x[:, side if k % 3 else 1 - side], least + (most - least) * u + _slow(rng, len(x), rng.uniform(.5, 1.1), moves))
    return out / np.sqrt(many * .55)


def present(x, attack=.015, release=.35):
    """How much of him there is now, 0 to 1, against his own usual loudness: (n,)."""
    hop = 240
    e = np.sqrt((x[: len(x) // hop * hop].reshape(-1, hop, x.shape[1]) ** 2).mean((1, 2)))
    usual = np.sqrt((e[e > e.max() * .05] ** 2).mean()) + 1e-9
    out, now = np.empty(len(e)), 0.0
    for i, v in enumerate(np.minimum(e / usual, 1)):
        now += (v - now) * (1 - np.exp(-hop / SR / (attack if v > now else release)))
        out[i] = now
    return np.interp(np.arange(len(x)), np.arange(len(e)) * hop + hop / 2, out).astype("f")


def warmed(x, much):
    """Pushed until it has overtones of its own, at the loudness it had."""
    if not much:
        return x
    usual = x[np.abs(x) > 1e-4].std() + 1e-9
    y = np.tanh(x / usual * much + .25 * much) - np.tanh(.25 * much)
    return (y * usual / (y[np.abs(x) > 1e-4].std() + 1e-9)).astype("f")


def usual(x):
    """How loud it is while there is any of it."""
    return x[np.abs(x) > 1e-4].std() + 1e-9


def mist(x, long=3.6, warm=0., low=260, top=6500, near=.55, middle=.45, seed=0):
    """What is left of x in a wide room when x itself is taken out: (n, 2), as loud as 1. Anybody can have one: under a picked guitar it is what fills the sides between two notes.
    near: how much of the blur is close, against the room. middle: how much of it is let stand in front."""
    blur = crowd(band(warmed(x, warm), low, top), seed)
    wet = room(blur, long, .97, top)
    y = near * blur / usual(blur) + wet / usual(wet)
    y = y - (1 - middle) * y.mean(1, keepdims=True)
    return y / usual(y)


def around(line, others=(), beat=.5, wide=-7., cloud=-5., echo=-13., bloom=4., long=3.6, warm=1.1, bright=5., low=260, top=6500, seed=0):
    """line: (n, 2), him alone. others: more takes of it. beat: seconds. Returns (n, 2), everything but the line itself, which is left as it is.
    wide, cloud, echo: dB against him, of his other takes, of the room full of him, and of what comes back at the ends. bloom: dB the room and the echo come up by when he stops. long: seconds of the room.
    warm, bright: how hard what goes to the room is pushed, and dB its top is lifted by before that: a dark horn needs more of both than a voice. low, top: Hz the room is kept between."""
    n, db = len(line), lambda g: 10 ** (g / 20)
    size = usual(line)
    here = present(line)[:, None]
    line = line.mean(1, keepdims=True)
    takes = [np.asarray(o)[:n].mean(1) for o in others] or [_late(line[:, 0], .017 + _slow(np.random.default_rng(seed + j), n, .8, .0022)) for j in (1, 2)]
    takes = [t * size / usual(t) for t in takes]
    out = np.zeros((n, 2), "f")
    for j, t in enumerate(takes):  # not all the way out: a take in one ear alone is a stranger
        far = np.array([.95, .16] if j % 2 == 0 else [.16, .95], "f")
        out += highpass(t[:, None] * far, low * .8, 2).astype("f")
    out *= db(wide)
    all_of_him = np.zeros((n, 2), "f")
    for j, t in enumerate([line[:, 0], *takes]):
        all_of_him += t[:, None] * np.array([(.8, .8), (1, .3), (.3, 1)][j % 3], "f")
    lit = fx(all_of_him, shelf(1200, bright))
    fog = mist(lit, long, warm, low, top, seed=seed)  # it stands beside him, and hardly in front of him
    send = band(warmed(lit, warm), low, top)
    back, part = np.zeros((n, 2), "f"), send.mean(1)
    for k in range(1, 6):
        d = round((.75 * k * beat) * SR * (1.004 if k % 2 else 1))
        if d >= n:
            break
        part = lowpass(both(part), 4200 / k ** .5, 1)[:, 0]
        far = np.array([1, .12] if k % 2 else [.12, 1], "f")
        back[d:] += (.62 ** (k - 1) * part[: n - d, None] * far).astype("f")
    back = back + .5 * room(back, long * .6, .9, 4500)
    rise = db(bloom * (1 - here))
    rest = lambda x, g: x * size * db(g) / usual(x)
    return (out + (rest(fog, cloud) + rest(back, echo)) * rise).astype("f")
