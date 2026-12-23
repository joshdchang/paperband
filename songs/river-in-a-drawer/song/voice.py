"""Who sings. She is grown, close, low and not impressed. The other one is her sister: a longer, darker throat, a third under her. She says nothing for half the song, and then she is right beside you.
At the last round everybody who was ever taught the game is there, low, behind both of them.

Each section is rendered by itself, three at a time, and kept (build/cache): changing one line only sings that section again."""
import hashlib
import inspect
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np

from soundings import BUILD, SR, ledger
from soundings.sound import bell, fx, put, silence
from soundings.voice import close, hum, singer
from soundings.voice.gesture import Gestures
from soundings.voice.manner import mean
from soundings.voice.throat import RATE, blur, ramp
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.72, .92, .75, .2, .012), c1=(.8, .95, .65, .22, .008), v2=(.7, .9, .8, .2, .006), c2=(.82, .95, .65, .24, .006), who=(.68, .9, .85, .2, .014), v3=(.8, .95, .65, .22, .004), c3=(.85, .97, .6, .25, .002), c4=(.9, .98, .55, .26, 0), miss=(.62, .88, 1.0, .2, .02))
# how each line comes in and is let go (soundings/voice/manner.py)
WAYS = dict(v1=["clean cut", "sigh fade", "push cut", "clean fade"], c1=["push cut", "clean fade", "clean cut", "sigh swell", "push cut", "sigh fade", "clean cut", "push fade"],
            v2=["clean cut", "sigh cut", "clean fade", "push cut", "push fade", "clean cut"], c2=["clean cut", "sigh swell", "clean cut", "push fade", "push cut", "clean cut", "sigh fade"],
            who=["sigh fade", "clean cut", "sigh cut", "clean fade", "sigh fade", "push cut", "clean swell"], v3=["push cut", "clean cut", "push cut", "sigh fade"],
            c3=["push cut", "clean fade", "clean cut", "push swell", "push cut", "sigh fade", "clean cut", "push cut"],
            c4=["push cut", "clean cut", "clean cut", "push swell", "push cut", "push cut", "clean cut", "push cut", "clean swell"], miss=["sigh cut", "sigh fade"])
# whose throat: size of it, seeds, how dark, where she stands
THROAT = dict(lead=dict(size=1.0, seed=341, play=841, dark=.5, pan=0), other=dict(size=1.13, seed=512, play=207, dark=1.0, pan=.26))
SISTER = (.45, .88, 1.0, .34, -.006)  # she is always a hair early
LOW = [(171, .92, .012, 1.12, -12), (172, -.92, -.004, 1.18, -12), (173, .6, .022, 1.02, 0), (174, -.6, .008, 1.05, 0), (175, .3, .03, 1.2, -12), (176, -.3, .016, 1.15, -12), (177, .78, .006, .98, -12), (178, -.78, .026, 1.08, -12)]


class Alone:
    """A score that begins at zero wherever this section begins, so that a voice only sings the seconds it is in."""

    def __init__(self, seconds):
        self.N, self.U = round(seconds * SR), s.U


def alive(b, rows, begin, seed):
    """No two notes in a row begin the same way or are held as long, and a held note is nearly still. A hum that starts every note alike is a puppet; one that shakes on every long note is a theatre."""
    rng, t = np.random.default_rng(seed), np.arange(len(b.pitch)) / RATE + begin
    pitch, force, calm, before = b.pitch.copy(), b.force.copy(), blur(b.pitch, .1), ""
    for r in rows:  # she steps from note to note. A slide between every two of them is rubber; it is kept inside a word, where the word carries it
        here = (t > r[0][0] - .1) & (t < r[-1][0] + r[-1][2] + .1)
        steps = np.full(len(t), float(r[0][1]))
        for a, p, d, w, k in r[1:]:
            steps = np.where(t > a - (.02 if w.strip("*^!<_\\/=") != "~" else .0), p, steps)
        calm = np.where(here, .3 * calm + .7 * blur(steps, .012), calm)
        pitch = np.where(here, .4 * pitch + .6 * blur(steps, .012), pitch)
    for r in rows:
        for j, (a, p, d, w, k) in enumerate(r):
            u, tied = t - a, w.strip("*^!<_\\/=") == "~"
            nxt = r[j + 1] if j + 1 < len(r) else None
            if d > .3:  # still, except now and then
                on = ramp((u - .1) / .08) * ramp((d - .06 - u) / .06) * (.9 if rng.random() < .75 else .35)
                pitch += (calm - pitch) * on
            scoop = ramp((u + .05) / .03) * ramp((.16 - u) / .06)  # nobody swoops up into a word when they are talking to you
            pitch = np.where((scoop > .5) & (pitch < p - .45) & (u > 0), p - .45, pitch)
            if tied:
                continue
            kind = rng.choice([q for q in ("plain", "soft", "caught", "leant") if q != before])
            before = kind
            here = (u > -.12) & (u < d)
            if kind == "soft":
                force = np.where(here, force * (.3 + .7 * ramp((u + .03) / rng.uniform(.08, .2))), force)
            elif kind == "caught" and j:
                force = force * (1 - .95 * ramp((u + .075) / .03) * ramp((-.004 - u) / .02))
            elif kind == "leant":
                force = np.where(here, force * (1 + .22 * np.exp(-np.maximum(u, 0) / .08)), force)
            if d > .2 and nxt and nxt[3].strip("*^!<_\\/=") != "~" and rng.random() < .5:  # some words are let go early, and then there is a hole
                z = d * rng.uniform(.55, .82)
                force = force * (1 - .97 * ramp((u - z) / .05) * ramp((d - .03 - u) / .03))
    return replace(b, pitch=blur(pitch, .006), force=np.clip(blur(force, .006), 0, 1.2))


def she(who, name, rows, long):
    """One of them, one section at a time."""
    q = THROAT[who]
    bright, wide, low, chest, late = HOW[name] if who == "lead" else SISTER
    a, z = close.span(rows)
    a = max(0, a)
    b, _ = mean(Gestures().perform(rows, a, z - a, q["play"], late, mouth=1.25, clean=1.0, vary=.45, reach=.032, much=.7), rows, a, WAYS[name] if who == "lead" else ["clean cut", "push fade"])
    b = alive(b, rows, a, q["play"] + sum(map(ord, name)))
    y = singer.sing(b, q["seed"], size=q["size"], bright=bright, open_=wide, dark=q["dark"], fat=.45, air=.5)
    if who == "lead":
        h = hum.close(b, low=chest, wide=.5, clear=.2, edge=.05, air=.3)
    else:
        one, under = hum.sing(b, 611, size=1.1, wide=.45, clear=.12, edge=.03), hum.sing(replace(b, force=b.force ** .8), 613, octave=-1, size=1.05, wide=.4, clear=.1, edge=.03)
        h = (one + chest * under)[:, None].repeat(2, 1)
    n = min(len(y), len(h))
    lips = np.interp(np.arange(n) / SR, np.arange(len(b.lips)) / RATE, blur(b.lips, .03)).astype("f")[:, None]
    y, h = y[:n], h[:n]
    y = np.stack([y, y], 1) / y.std() * (1 - .7 * lips) + low * (1 - .25 * lips) * h / h.std()
    out = silence(round(long * SR))
    put(out, close.even(y, -22), a, 0, q["pan"])
    return fx(out, bell(820, -2, .7), bell(1500, -1.5, .8))


def sing(job):
    who, name, rows = job
    a = max(0, rows[0][0][0] - 1.0)
    long = rows[-1][-1][0] + rows[-1][-1][2] + 1.5 - a
    here = [[(t - a, p, d, w, k) for t, p, d, w, k in r] for r in rows]
    how = (inspect.getsource(she), inspect.getsource(alive), THROAT[who], HOW[name], WAYS[name], SISTER) if who in THROAT else (LOW if who == "choir" else close.CROWD)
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
    """Eight low throats, wide, under the last round."""
    return everybody("choir", others("choir"))


PLAYERS = dict(lead=lead, other=other, crowd=crowd, choir=choir)
