"""Who sings. She is close, low and not impressed; she stands up for the refrain. The other one is her sister: she says nothing for half the song, and then she is right beside you.

Each section is rendered by itself, three at a time, and kept (build/cache): changing one line only sings that section again."""
import hashlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from soundings import BUILD, SR, ledger
from soundings.sound import put, silence
from soundings.voice import close
from soundings.voice.gesture import Gestures
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.24, .9, 2.4, .18, .004), c1=(.4, .95, 1.8, .2, 0), v2=(.27, .9, 2.3, .18, .003), c2=(.46, .96, 1.6, .22, 0), who=(.18, .87, 2.7, .16, .008), v3=(.36, .93, 1.9, .2, 0), c3=(.5, .97, 1.5, .24, -.002), c4=(.56, .98, 1.4, .26, -.004))
SISTER = [(91, .3, .004, 1.1, 0)]


class Alone:
    """A score that begins at zero wherever this section begins, so that a voice only sings the seconds it is in."""

    def __init__(self, seconds):
        self.N, self.U = round(seconds * SR), s.U


def sing(job):
    who, name, rows = job
    a = max(0, rows[0][0][0] - 1.0)
    long = rows[-1][-1][0] + rows[-1][-1][2] + 1.5 - a
    here = [[(t - a, p, d, w, k) for t, p, d, w, k in r] for r in rows]
    key = hashlib.sha1(repr((who, name, here, HOW.get(name), SISTER, 1)).encode()).hexdigest()[:16]
    kept = BUILD / "cache" / f"{who}-{name}-{key}.npy"
    if not kept.exists():
        if who == "lead":
            y = close.lead(Alone(long), [(name, r) for r in here], {name: HOW[name]}, vary=.55, reach=.032, gestures=Gestures())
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
