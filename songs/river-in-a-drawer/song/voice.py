"""Who sings. She is grown, close, low and not impressed. The other one is her sister: a longer, darker throat, a third under her. She says nothing for half the song, and then she is right beside you.
At the last round everybody who was ever taught the game is there, low, behind both of them.

Each section is rendered by itself, three at a time, and kept (build/cache): changing one line only sings that section again."""
import hashlib
import inspect
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np

from soundings import BUILD, SR, ledger
from soundings.sound import put, silence
from soundings.voice import close, hum, people, singer
from soundings.voice.gesture import Gestures
from soundings.voice.manner import mean
from soundings.voice.throat import RATE, blur
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.5, .94, 1.4, .18, .006), c1=(.6, .95, 1.3, .18, .003), v2=(.48, .93, 1.6, .18, .005), c2=(.62, .96, 1.3, .2, .002), who=(.42, .9, 1.9, .16, .01), v3=(.6, .95, 1.4, .2, 0), c3=(.65, .97, 1.2, .22, 0), c4=(.7, .98, 1.1, .24, -.002), miss=(.36, .88, 2.1, .15, .015))
# how each line comes in and is let go (soundings/voice/manner.py)
WAYS = dict(v1=["clean cut", "lean fade", "push cut", "sigh fall"], c1=["push cut", "lean fade", "clean cut", "sigh fall", "clean cut", "sigh fade", "clean cut", "push fall"],
            v2=["clean cut", "clean fall", "lean fade", "push cut", "sigh fade", "clean cut"], c2=["clean cut", "sigh swell", "clean cut", "lean fade", "push cut", "clean cut", "sigh fall"],
            who=["sigh fade", "clean cut", "sigh cut", "clean fade", "sigh fall", "push cut", "lean swell"], v3=["push cut", "clean cut", "push fall", "lean fade"],
            c3=["clean cut", "push swell", "clean cut", "push fade", "clean cut", "push fall"], c4=["push cut", "push fall", "clean cut", "push swell", "push cut", "clean cut", "push fall", "clean swell"], miss=["sigh cut", "sigh fade"])
# whose throat: size of it, seeds, how dark, where she stands
THROAT = dict(lead=dict(size=1.0, seed=341, play=841, dark=.75, pan=0), other=dict(size=1.13, seed=512, play=207, dark=1.0, pan=.26))
SISTER = (.4, .9, 1.5, .34, -.006)  # she is always a hair early
LOW = [(171, .92, .012, 1.12, -12), (172, -.92, -.004, 1.18, -12), (173, .6, .022, 1.02, 0), (174, -.6, .008, 1.05, 0), (175, .3, .03, 1.2, -12), (176, -.3, .016, 1.15, -12), (177, .78, .006, .98, -12), (178, -.78, .026, 1.08, -12)]


class Alone:
    """A score that begins at zero wherever this section begins, so that a voice only sings the seconds it is in."""

    def __init__(self, seconds):
        self.N, self.U = round(seconds * SR), s.U


def she(who, name, rows, long):
    """One of them, one section at a time. Three other ways were tried and lost blind: a darker hum ("a muted horn"), one that steps from note to note ("saxophone-like"), one whose notes begin each in its own way (no difference heard)."""
    q = THROAT[who]
    bright, wide, low, chest, late = HOW[name] if who == "lead" else SISTER
    a, z = close.span(rows)
    a = max(0, a)
    b, _ = mean(Gestures().perform(rows, a, z - a, q["play"], late, mouth=1.1, clean=1.0, vary=.55, reach=.032), rows, a, WAYS[name] if who == "lead" else ["clean cut", "push fade"])
    y = singer.sing(b, q["seed"], size=q["size"], bright=bright, open_=wide, dark=q["dark"], fat=.3, air=.6)
    if who == "lead":
        h = hum.close(b, low=chest, wide=.55, clear=.35, edge=.08, air=.4)
    else:
        one, under = hum.sing(b, 611, size=1.1, wide=.45, clear=.12, edge=.03), hum.sing(replace(b, force=b.force ** .8), 613, octave=-1, size=1.05, wide=.4, clear=.1, edge=.03)
        h = (one + chest * under)[:, None].repeat(2, 1)
    n = min(len(y), len(h))
    lips = np.interp(np.arange(n) / SR, np.arange(len(b.lips)) / RATE, blur(b.lips, .03)).astype("f")[:, None]
    y, h = y[:n], h[:n]
    y = np.stack([y, y], 1) / y.std() * (1 - .7 * lips) + low * (1 - .25 * lips) * h / h.std()
    out = silence(round(long * SR))
    put(out, close.even(y, -22), a, 0, q["pan"])
    return out


def sing(job):
    who, name, rows = job
    a = max(0, rows[0][0][0] - 1.0)
    long = rows[-1][-1][0] + rows[-1][-1][2] + 1.5 - a
    here = [[(t - a, p, d, w, k) for t, p, d, w, k in r] for r in rows]
    how = (inspect.getsource(she), THROAT[who], HOW[name], WAYS[name], SISTER) if who in THROAT else (LOW if who == "choir" else close.CROWD)
    key = hashlib.sha1(repr((who, name, here, how)).encode()).hexdigest()[:16]
    kept = BUILD / "cache" / f"{who}-{name}-{key}.npy"
    if not kept.exists():
        if who in THROAT:
            y = she(who, name, here, long)
        elif who == "choir":
            y = close.many(Alone(long), here, LOW, .2, 1.9)
        else:
            y = close.many(Alone(long), here, close.CROWD, .25, 1.5)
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
    return everybody("other", others("other"))


def crowd():
    """The refrain, from the edges."""
    return everybody("crowd", others("crowd"))


def choir():
    """Nine deep men, wide, in the octave under the tune, and a little of the old low voices above them for the words' vowels."""
    rows = others("choir")
    rng, notes = np.random.default_rng(6), []
    for _, r in rows:
        for j, (t, p, d, w, k) in enumerate(r):
            notes.append((t, p - 12, d + (.05 if j + 1 < len(r) else 0), "ooh" if w.strip("*^!<_\\/=").upper() in ("OO", "~", "YOU", "ME", "TO") else "la", .95 if k else .75))
    men = [replace(w, part="all") for w in people.crew([("all", "deep", float(rng.uniform(.9, 1.1)), pan, far, 0) for pan, far in zip((-.95, .95, -.7, .7, -.45, .45, -.2, .2, 0), (.3, .35, .1, .15, .5, .45, .7, .75, .9))])]
    out = people.sing(s.N, dict(all=notes), men, "square", wet=-11, seed=4)[: s.N]
    old = everybody("choir", rows)
    return out / out.std() * old.std() + .35 * old


PLAYERS = dict(lead=lead, other=other, crowd=crowd, choir=choir)
