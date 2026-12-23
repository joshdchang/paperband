"""The tune told by instruments: one singer who isn't a person. (Josh, 23 Dec 2026: "use the real instruments to substitute for the voice, in a really refined great way such that it does not sound too orchestral and i can sub out later for my own voice recording.")

    from soundings.voice.told import told
    def lead(): return told(s, TUNE)                                     the same singer for the whole song
    def lead(): return told(s, TUNE, how={"v1": "low", "c1": "open"})    another way for a section: a name from SINGERS, or a dict of what is different: dict(who="low", weight=.4)
    ... {"v1": ["low", dict(who="low", seed=4)]}                         one for each of its lines, the last for the rest. Another seed is another take; the words on the page can ask for things too (telling.py)

One real player has the breath: a whole line, bowed or blown or slid by whoever sings best (any name in `soundings instruments` that sings), with all the life their hand gives it. telling.py decides how each word is said
and bends that sound as a voice would be bent; onethroat.py is how it can be bent without becoming a tape. Another is laid into the same overtones: an electric guitar's finger at the front of a word, and its drive in the body of one that is leaned on.
Put it on the voice bus and nowhere else, and he can stand where it stands."""
import zlib

import numpy as np

from .. import SR, instruments, ledger
from ..instruments import sings
from ..sound import band, comp, db, fx, silence
from .onethroat import RATE, STEP, along, apart, followed, hz, placed, smooth, sound
from .telling import Teller, closed, joined, step

BASE = dict(
    breath="cello", play={}, weight=.7,  # who has the breath, what they are asked for besides, and how hard they lean on it: soft is where the air is
    finger="clean_guitar", touch=.7, body=.5, drive=16,  # who begins the words, how plainly, how much of them stays in a word that is leaned on (1: as much as the bow), and how hard their amplifier is pushed
    air="saxophone", airy=0.0,  # who breathes under the bow, and how much: their reed and their air, on her pitch, mostly over the first few overtones, so that it is never a horn
    hair=.8,  # how much rougher the bow is as a word that matters begins: its own hair, inside the note
    sung=.5, bends=1.0, life=1.0,  # 0 said to somebody near, 1 sung out; how much of a voice's slides there is; how much goes on inside a long note. bends=0 leaves the player alone, for a piano
    vowel=.15, edge=.3,  # how far the words colour it, a dB or so; how hot the little amplifier is that all of it goes through
    beside=None,  # dB of another take at each side, far back
    octave=0, late=0.0, seed=2)
SINGERS = dict(low=dict(sung=.2, weight=.58),  # near you: a verse
               still=dict(sung=0, weight=.4, bends=.6, touch=.6, body=.35, edge=.2),  # hardly said: the quietest place, where a guitar in a low note is a buzz and every slide is noticed
               open=dict(sung=1.0, weight=.8),  # over a whole band: a chorus
               blown=dict(breath="saxophone", sung=.2, weight=.58, bends=.5, touch=.4, body=.15, edge=.1, seed=5), blown_open=dict(breath="saxophone", sung=1.0, weight=.8, bends=.7, touch=.6, body=.4, edge=.25),  # the same two with somebody blowing. A trumpet or a flute can have the breath as well: breath="trumpet"
               keys=dict(breath="piano_felt", bends=0, touch=0, body=0, vowel=0, edge=0, octave=-12))  # a piano with a cloth over its strings, by itself


def played(way, line, seconds, seed):
    """The line by whoever has the breath, as they would play it by themselves: (samples,)."""
    with ledger.quietly():
        instruments.find(way["breath"])
        one = sings.KNOWN.get(way["breath"]) or sings._just_plays(way["breath"])
        y = np.asarray(one.call([line], seconds, seed, **way["play"]), float)
    y = y.mean(1) if y.ndim > 1 else y
    n = round(seconds * SR)
    return np.pad(y, (0, max(0, n - len(y))))[:n]


class Finger:
    """Somebody who begins the words and is in the body of the ones that matter. Every note is played once, plain, in a place of its own, and taken apart: its bite, its drive and its way of dying are all kept, and bent with the breath."""
    def __init__(self, who, notes, drive):
        self.slots, long = placed([(key, long + .1) for key, long, _ in notes])
        more = dict(drive=drive, space=0) if who == "clean_guitar" else {}
        with ledger.quietly():
            y = instruments.play(who, [(at, key, d + .1, min(1, .35 + .65 * hard), *["flesh"] * (who == "clean_guitar" and hard < .7)) for (at, key, d), (*_, hard) in zip(self.slots, notes)], long, seed=3, **more)
        self.parts = apart(y, [(at - LEAD, key, d) for at, key, d in self.slots])

    def note(self, i, m):
        """Overtones of note i, from LEAD seconds before it, about as loud as 1 while it is new."""
        E = self.parts[i]
        E = E / (np.sqrt((np.abs(E[:, round(.03 * RATE): round(.3 * RATE)]) ** 2).sum(0).mean()) + 1e-9)
        return np.pad(E, ((0, 0), (0, max(0, m - E.shape[1]))))[:, :m]


LEAD = .012


def breathed(way, asked, about, n, seed, E, key):
    """The same line by somebody blowing, taken apart along their own pitch, to be laid into hers."""
    y = played(way | dict(breath=way["air"], play={}), asked, n / RATE, seed + 1)
    B = along(y, followed(y, about, n), n)[: len(E)]
    B = np.pad(B, ((0, len(E) - len(B)), (0, 0)))
    B = B + 2 * (B - smooth(B.real, 31) - 1j * smooth(B.imag, 31))  # what isn't steady in it is the air
    size = lambda X: smooth(np.sqrt((np.abs(X) ** 2).sum(0)), 49)
    a, b = size(E), size(B)
    f = np.arange(1, len(E) + 1)[:, None] * hz(key)
    return way["airy"] * B * np.minimum(a / (b + .05 * b.max() + 1e-9), 4 * a.max() / (b.max() + 1e-9)) * (.25 + 1.5 / (1 + (900 / f) ** 2))


def arm(loud, line, t):
    """dB: what is missing where two words touch. One arm draws a whole breath, and a word in it is a ripple: a player's notes, each borrowed from another moment, sank 7 dB at every join, and "pulsey" is what that was called.
    So between two that touch it may sink a dB and a half, or as far as the consonant shuts, and no more."""
    loud, out = smooth(loud, 25), np.zeros(len(t))
    for i in range(1, len(line)):
        was, q = line[i - 1], line[i]
        if joined(line, i):
            a, z = q.at - min(.16, .5 * was.long), q.at + min(.16, .5 * q.long)
            k = (t >= a) & (t <= z)
            if k.sum() > 8:
                over = np.interp(t[k], [a, z], [loud[k][0], loud[k][-1]]) - 1.5 - 4 * closed(q.word)
                out[k] = np.maximum(out[k], np.clip(over - loud[k], 0, 6))  # more than that lifts the little sounds a player makes between two notes
    return smooth(out, 17)


def take(line, way, teller, seed, finger, first):
    """One breath: where it begins, in moments, and the sound of it."""
    a = max(0, round((line[0].at - .3) * RATE))
    n = round((line[-1].at + line[-1].long + .7) * RATE) - a
    off, t = a / RATE, (a + np.arange(n)) / RATE
    asked = [q.word._replace(at=q.at - off, long=max(.06, q.long), hard=float(np.clip(q.hard ** .7 * way["weight"], .08, 1)), rest=q.word.rest if not joined(line, i + 1) else 0.0) if i + 1 < len(line) else
             q.word._replace(at=q.at - off, long=max(.06, q.long), hard=float(np.clip(q.hard ** .7 * way["weight"], .08, 1))) for i, q in enumerate(line)]
    y = played(way, asked, n / RATE, seed)
    if not way["bends"]:
        return a, y[: (n - 1) * STEP]
    about = np.full(n, float(line[0].key))
    for was, q in zip(line, line[1:]):
        about += (q.key - was.key) * step(t, q.at - .012, .034)
    key = followed(y, about, n)
    E = along(y, key, n)
    if way["airy"]:
        E = E + breathed(way, asked, about, n, seed, E, key) * teller.air(line, t)
    E = E * 10 ** (arm(20 * np.log10(np.sqrt((np.abs(E) ** 2).sum(0)) + 1e-9), line, t) / 20)
    if way["hair"]:
        E = E + way["hair"] * teller.hair(line, t) * (E - smooth(E.real, 31) - 1j * smooth(E.imag, 31))
    if finger:
        size = smooth(np.sqrt((np.abs(E) ** 2).sum(0)), 97)
        size = np.maximum(size, np.r_[size[round(.05 * RATE):], np.zeros(round(.05 * RATE))])  # the bow is still coming when the string has begun
        G = np.zeros(E.shape, complex)
        for i, q in enumerate(line):
            b = round((q.at - LEAD) * RATE) - a
            z = min(n, round((line[i + 1].at - LEAD) * RATE) - a + 30 if i + 1 < len(line) else n)
            if b < 0 or z - b < 40:
                continue
            u, many = np.arange(z - b) / RATE - LEAD, min(len(E), len(finger.parts[first + i]))
            # low down a guitar is a buzz at the front of a small word, and high up it is thin, "pinched": it belongs in the middle, and in the words that matter
            much = way["body"] * (1 if q.big else .75 if q.word.lean else .3) * np.clip(q.hard, .3, 1) * np.interp(q.key, [50, 58, 64, 76], [.35, 1, 1, .5]) + way["touch"] * q.touch * np.interp(q.key, [50, 58], [.45, 1]) * np.exp(-np.clip(u, 0, None) / .09)
            much = much * np.clip((u + LEAD) / .004, 0, 1) * (np.clip((u[-1] - u) / .025, 0, 1) if i + 1 < len(line) else 1)  # the next word stops the string
            wool = 1 / (1 + (np.arange(1, many + 1) * hz(q.key) / 3200) ** 2)[:, None]  # its brightest part stood in front of her as somebody else
            G[:many, b:z] += finger.note(first + i, z - b)[:many] * wool * much * size[b:z]
        E = E + G
    E = E * 10 ** (teller.leans(line, t) / 20)
    vowel = teller.vowels(line, t)
    f1, f2 = vowel[:, :1], vowel[:, 1:]
    near = lambda f, c, wide: np.exp(-(np.log2(np.maximum(f, 20) / c) / wide) ** 2)
    y = sound(E, key + way["bends"] * teller.bends(line, t), (lambda f: way["vowel"] * (4 * near(f, f1, .38) + 4.5 * near(f, f2, .3) - 1.5 * near(f, np.sqrt(f1 * f2), .3))) if way["vowel"] else None)
    return a, y


def amplifier(y, edge):
    """One little valve amplifier with all of her in it: clean when she is quiet, and it answers when she leans. (samples,)"""
    y = y / (np.sqrt((y[np.abs(y) > .02 * np.abs(y).max()] ** 2).mean()) + 1e-9) * .16
    only = lambda x, lo, hi: band(np.repeat(x[:, None], 2, 1).astype("f"), lo, hi)[:, 0]
    hot = only(y, 150, 4200) * (1 + 7 * edge)
    return y + only(np.tanh(hot + .18 * edge) - np.tanh(.18 * edge), 170, 5200) * .16 * edge / (.35 + edge) * 1.6


def performed(rows, seconds, way):
    """Some lines by one singer: (samples,), about as loud as 1 while she sings, and how she said them, which is also what teaches somebody else to."""
    teller = Teller(way["seed"], way["sung"], way["life"])
    lines = teller.said(rows, way["late"])
    finger = Finger(way["finger"], [(q.key, q.long, q.hard) for line in lines for q in line], way["drive"]) if way["bends"] and (way["touch"] or way["body"]) else None
    out, first = np.zeros(round(seconds * SR) + SR), 0
    for i, line in enumerate(lines):
        a, y = take(line, way, teller, zlib.crc32(repr((way["seed"], i)).encode()) % 100000, finger, first)
        y = y[: max(0, len(out) - a * STEP)]
        out[a * STEP: a * STEP + len(y)] += y
        first += len(line)
    if way["edge"]:
        out = amplifier(out, way["edge"])
    on = np.zeros(len(out), bool)
    for line in lines:
        on[max(0, round(line[0].at * SR)): round((line[-1].at + line[-1].long) * SR)] = True
    return out[: round(seconds * SR)] / (np.sqrt((out[on] ** 2).mean()) + 1e-9), lines


def cast(tune, how, seed):
    """Who says which lines: (section, their way, the places of those lines in the tune)."""
    groups, count = {}, {}
    for n, (section, _) in enumerate(tune):
        count[section] = i = count.get(section, -1) + 1
        here = how.get(section, "open") if isinstance(how, dict) else how
        here = here[min(i, len(here) - 1)] if isinstance(here, list) else here
        groups.setdefault((section, repr(here)), (here, []))[1].append(n)
    for (section, _), (here, lines) in groups.items():
        way = BASE | (SINGERS[here] if isinstance(here, str) else SINGERS.get(here.get("who"), {}) | {k: v for k, v in here.items() if k != "who"})
        if unknown := set(way) - set(BASE):
            raise ValueError(f"{section}: no singer has {' '.join(sorted(unknown))}; there is {' '.join(BASE)}")
        yield section, way | dict(seed=[way["seed"] if seed is None else seed, zlib.crc32(section.encode())]), lines


def timing(tune, how="open", seed=None):
    """The same tune with every word when she says it and as long: give it to a made-up singer, sung_by("him", s, timing(TUNE, HOW), ..), and he teaches exactly what she did."""
    out = list(tune)
    for section, way, lines in cast(tune, how, seed):
        a = max(0, round((tune[lines[0]][1][0][0] - .5) * SR)) / SR  # as told has it, so that it is the same take
        said = Teller(way["seed"], way["sung"], way["life"]).said([[(t - a, *rest) for t, *rest in tune[n][1]] for n in lines], way["late"])
        for n, line in zip(lines, said):
            out[n] = (section, [(q.at + a, m, q.long, *rest) for q, (_, m, _, *rest) in zip(line, tune[n][1])])
    return out


def told(s, tune, how="open", level=.05, seed=None):
    """Returns (samples, 2), every section about level loud while it plays, and nothing at all between the lines. seed: another take of all of it."""
    out = silence(s.N)
    for section, way, places in cast(tune, how, seed):
        rows = [tune[n][1] for n in places]
        a = max(0, round((rows[0][0][0] - .5) * SR))
        z = min(s.N, round((rows[-1][-1][0] + rows[-1][-1][2] + 1.2) * SR))
        rows = [[(t - a / SR, m + way["octave"], *rest) for t, m, *rest in r] for r in rows]
        y, lines = performed(rows, (z - a) / SR, way)
        y = np.repeat(y[:, None], 2, 1)
        if way["beside"] is not None:
            for side, more in enumerate((20, 40)):
                x, _ = performed(rows, (z - a) / SR, way | dict(seed=[*way["seed"], more], touch=0, body=0))
                y[:, side] += band(np.repeat(x[:, None], 2, 1).astype("f"), 330, 6000)[:, 0] * db(way["beside"])
        for line in lines:
            for q in line:
                ledger.note("lead", q.at + a / SR, q.key, q.long)
        out[a: a + len(y)] += (y * level).astype("f")
    return fx(out, comp(-24, 1.6, 18, 160)).astype("f")
