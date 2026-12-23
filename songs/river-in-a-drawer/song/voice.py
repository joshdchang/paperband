"""Who sings. She is close, low and not impressed; she stands up for the refrain. The other one is her sister: she says nothing for half the song, and then she is right beside you.

Each section is rendered by itself, three at a time, and kept (build/cache): changing one line only sings that section again."""
import hashlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from soundings import BUILD, SR, ledger
from soundings.sound import bell, fx, put, silence
from soundings.voice import close, hum, singer
from soundings.voice.gesture import Gestures
from soundings.voice.manner import breathed, mean
from soundings.voice.throat import RATE, blur
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.24, .9, 2.4, .18, .004), c1=(.4, .95, 1.8, .2, 0), v2=(.27, .9, 2.3, .18, .003), c2=(.46, .96, 1.6, .22, 0), who=(.18, .87, 2.7, .16, .008), v3=(.36, .93, 1.9, .2, 0), c3=(.5, .97, 1.5, .24, -.002), c4=(.56, .98, 1.4, .26, -.004), miss=(.12, .84, 3.0, .15, .01))
# how each line comes in and is let go (soundings/voice/manner.py). Heard blind three times, one breath curve for every line was what gave her away.
WAYS = dict(v1=["clean cut", "lean fade", "push cut", "sigh fall"], c1=["push cut", "lean fade", "clean cut", "push fall", "lean lift", "sigh fade", "clean cut", "push fall"],
            v2=["push cut", "clean fall", "lean cut", "push fade", "sigh lift", "clean cut"], c2=["clean cut", "sigh cut", "push swell", "clean lift", "lean fade", "push cut", "clean fall"],
            who=["sigh fade", "clean cut", "sigh cut", "clean fade", "sigh fall", "push lift", "lean swell"], v3=["push cut", "clean cut", "push fall", "lean fade"],
            c3=["push cut", "push fall", "clean cut", "push swell", "lean lift", "push fade", "clean cut", "push fall"],
            c4=["push cut", "push lift", "clean cut", "push swell", "clean lift", "push cut", "clean cut", "push fall", "clean cut"], miss=["sigh cut", "sigh fade"])
AIR = dict(v1=.01, who=.014, miss=.02)  # how much of her breath is let through; .006 where it is not said. At seven times this a listener heard "sh", like another percussion instrument
SISTER = [(91, .3, .004, 1.1, 0)]


class Alone:
    """A score that begins at zero wherever this section begins, so that a voice only sings the seconds it is in."""

    def __init__(self, seconds):
        self.N, self.U = round(seconds * SR), s.U


def she(name, rows, long):
    """close.lead, one section at a time, each line meant differently and with the breath left in."""
    bright, wide, low, chest, late = HOW[name]
    a, z = close.span(rows)
    a = max(0, a)
    b, air = mean(Gestures().perform(rows, a, z - a, 841, late, mouth=1.0, clean=1.0, vary=.55, reach=.032), rows, a, WAYS[name])
    y = singer.sing(b, 341, bright=bright, open_=wide, dark=1.1, fat=.3, air=.6)
    h = hum.close(b, low=chest, wide=.55, clear=.2, edge=.06, air=.4)
    n = min(len(y), len(h))
    lips = np.interp(np.arange(n) / SR, np.arange(len(b.lips)) / RATE, blur(b.lips, .03)).astype("f")[:, None]
    y, h = y[:n], h[:n]
    y = np.stack([y, y], 1) / y.std() * (1 - .7 * lips) + low * (1 - .25 * lips) * h / h.std()
    y = y / y.std() + AIR.get(name, .006) * 10 ** .5 * breathed(air, n, len(rows))[:, None]
    out = silence(round(long * SR))
    put(out, close.even(y, -22), a)
    return fx(out, bell(300, -1, .8), bell(820, -1.5, .7), bell(2400, 1.5, .8))


def sing(job):
    who, name, rows = job
    a = max(0, rows[0][0][0] - 1.0)
    long = rows[-1][-1][0] + rows[-1][-1][2] + 1.5 - a
    here = [[(t - a, p, d, w, k) for t, p, d, w, k in r] for r in rows]
    key = hashlib.sha1(repr((who, name, here, HOW.get(name), SISTER, *((2, WAYS[name], AIR.get(name)) if who == "lead" else (1,)))).encode()).hexdigest()[:16]
    kept = BUILD / "cache" / f"{who}-{name}-{key}.npy"
    if not kept.exists():
        if who == "lead":
            y = she(name, here, long)
        else:
            y = close.many(Alone(long), here, *((SISTER, .34, 1.7) if who == "other" else (close.CROWD, .45, 1.1)))
        kept.parent.mkdir(parents=True, exist_ok=True)
        np.save(kept, y.astype("f"))
    return a, np.load(kept)


def everybody(who, rows):
    jobs = {}
    for name, r in rows:
        jobs.setdefault(name, []).append(r)
        for t, p, d, *_ in r:
            ledger.note(who, t, p, d)
    out = silence(s.N)
    with ProcessPoolExecutor(3) as crew:
        for a, y in crew.map(sing, [(who, k, r) for k, r in jobs.items()]):
            put(out, y, a)
    return out


def others(row):
    return [(s.section(s.where(r[0][0] + .05)[0])[0], r) for r in page.sings(row)]


def lead():
    return everybody("lead", TUNE)


def other():
    """Her sister: a little smaller, a little to the right, exactly as close."""
    return everybody("other", others("other"))


def crowd():
    """Everybody who was ever taught it, at the edges."""
    return everybody("crowd", others("crowd"))


PLAYERS = dict(lead=lead, other=other, crowd=crowd)
