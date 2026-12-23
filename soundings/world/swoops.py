"""A cloud of small things swooping up out of nothing: people sliding down off notes in a big room, over and over, and the tape of it turned round and run too fast.

    swoops(seconds, [81, 84, 86], loud=[(0, 0), (1, 1), (4, .3)])          the notes are where most of them arrive, as heard; loud is a hand on the whole cloud

What a record that opens with it does (measured, 23 Dec 2026): each side has its own, never the same ones. Each comes up a second to a fifth in .1 to .25 s, quickly and then slower, gets louder all the way up and
is cut where it is loudest; some go over the top and come down a little. The overtones are faint, 12 dB under and blurred, and between the swoops there is a dim glow from 800 to 3000 Hz. Nothing under 700 Hz, so it
stands over a guitar without touching it.
The glow is the room: it has to be turned round WITH them, so that each one's echo comes first and swells into it. Clean slides with a room put on afterwards are whistles. No two are cut from the same sound."""
import numpy as np
from scipy.signal import hilbert

from .. import SR, instruments, ledger
from ..sound import highpass, lowpass, room

WHO = ("steel", "cello", "violin", "harmonica", "steel", "cello")  # whoever is let fall


def _stretch(rng, who, seed, note, fast):
    """Two seconds of somebody on a note, dark, from which many pieces are cut. (samples,)"""
    with ledger.quietly():
        if who == "steel":
            from ..instruments.guitar import pedalsteel
            y = pedalsteel.play(round(3.2 * SR), [[(.05, [(0, note)], 2.6, .5)]], seed, rock=.1, hide=.6, wet=0, far=0, loose=.5, hold=9)
        else:
            y = instruments.play(who, [(.05, note, 2.6, float(rng.uniform(.35, .7)))], 3.2, seed=seed)
    return y.mean(1)[round(.15 * SR): round(2.4 * SR)]


def _falls(rng, y, semis, over, long, clear=1.):
    """A piece of it, thrown up a little and falling away: what will be heard backwards, an arch. semis: down by how much in the end; over: how far under its top it begins."""
    n = round(long * SR)
    u, top = np.linspace(0, 1, n), rng.uniform(.2, .42)
    bend = np.where(u < top, -over * (1 - u / top) ** 2, -semis * np.clip((u - top) / (1 - top), 0, 1) ** rng.uniform(1.7, 2.3))
    at = np.cumsum(2 ** (bend / 12))
    at += rng.uniform(0, max(1, len(y) - at[-1] - 2))
    z = np.interp(at, np.arange(len(y)), y)
    z = lowpass(np.stack([z, z], 1).astype("f"), rng.uniform(850, 1500) * clear, 2)[:, 0]
    return z / (np.abs(z).max() + 1e-9) * np.clip(u / .25, 0, 1) ** .7 * (1 - u) ** rng.uniform(.5, 1.1)


def _blurred(rng, x, by=170):
    """Every pitch in it spread out by about this many Hz: a glow and no longer notes."""
    wander = lowpass(rng.standard_normal((len(x), 2)).astype("f"), by, 6)
    return np.real(hilbert(x) * (wander[:, 0] + 1j * wander[:, 1])).astype("f")


def swoops(seconds, notes, loud=((0, 1),), seed=3, who=WHO, often=6, low=800, dark=2300, dry=1.5, size=2.4, stray=1.2, slow=0., clear=1., glints=0.):
    """notes: midi, where they arrive as heard. often: how many a second on each side, counting the ones hardly heard. dark: Hz where the overtones begin to go. dry: how near they are; size: seconds of the room.
    slow: how many of them, 0 to 1, are long ones, half a second to a second and a half on the way up, each still going as the next begins: those are what is missed when they are gone. clear: how much of their overtones is left.
    glints: how loud a few high ones are, two octaves over nothing much, far apart. stray: semitones they land wide of the notes.
    Returns (samples, 2), about -20 dB while the cloud is whole."""
    rng, n = np.random.default_rng(seed), round((seconds + 1) * SR)
    pool = [(_stretch(rng, k, seed + j, 62 + 3 * j % 12, 0), 62 + 3 * j % 12) for j, k in enumerate(who)]
    out = np.zeros((n, 2), "f")
    for side in (0, 1):
        x, t = np.zeros(n + SR, "f"), rng.uniform(0, .1)
        while t < seconds + .7:
            y, own = pool[rng.integers(len(pool))]
            top = float(rng.choice(notes)) + rng.normal(0, stray)
            quick = 2 ** ((top - own) / 12)
            piece = np.interp(np.arange(0, len(y) - 1, quick), np.arange(len(y)), y)
            lazy = slow and rng.random() < slow
            long = min(rng.uniform(.5, 1.4) if lazy else rng.uniform(.1, .26), .8 * len(piece) / SR)
            z = _falls(rng, piece, rng.uniform(1.5, 6.5), rng.uniform(.3, 1.2 if lazy else 3.5), long, clear)
            a, g = round(t * SR), 10 ** (rng.normal(-3 if lazy else -5, 3 if lazy else 5) / 20)
            x[a: a + len(z)] += (min(g, 1.6) * z)[: len(x) - a]
            t += rng.exponential(.75 / often) + .25 / often
        t = rng.uniform(0, 1)
        while glints and t < seconds + .7:
            y, own = pool[rng.integers(len(pool))]
            quick = 2 ** ((float(rng.choice(notes)) + 12 - own) / 12)
            piece = np.interp(np.arange(0, len(y) - 1, quick), np.arange(len(y)), y)
            z = _falls(rng, piece, rng.uniform(1, 3), rng.uniform(.2, 1), min(rng.uniform(.12, .4), .8 * len(piece) / SR), 3 * clear)
            a = round(t * SR)
            x[a: a + len(z)] += (glints * rng.uniform(.4, 1) * z)[: len(x) - a]
            t += rng.uniform(.25, 1.1)
        near = x[:n]
        soft = _blurred(rng, near)
        far = room(np.stack([soft, soft], 1), size, .95, 7000)[:, side]
        out[:, side] = dry * near / (near.std() + 1e-9) + far / (far.std() + 1e-9)
    out = highpass(lowpass(out, dark, 1), low, 4)
    out = (.93 * out + .07 * out[:, ::-1])[::-1][: round(seconds * SR)]  # and round it goes, room and all
    e = np.interp(np.arange(len(out)) / SR, *zip(*loud))[:, None]
    return (out / (out.std() + 1e-9) * .1 * e).astype("f")
