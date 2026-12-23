"""The tune told by instruments: one singer who isn't a person. (Josh, 23 Dec 2026: "use the real instruments to substitute for the voice, in a really refined great way such that it does not sound too orchestral and i can sub out later for my own voice recording.")

    from soundings.voice.told import told
    def lead(): return told(s, TUNE)                                     the same singer for the whole song
    def lead(): return told(s, TUNE, how={"v1": "low", "c1": "open"})    another way for a section: a name from SINGERS, or a dict of its own

telling.py decides how each word is said, onethroat.py makes several instruments into one set of overtones, and here is who she is: which instruments, what chest, how rough, through what amplifier.
Put it on the voice bus and nowhere else, and he can stand where it stands."""
import zlib

import numpy as np

from .. import SR, instruments, ledger
from ..instruments.guitar import pedalsteel
from ..sound import band, comp, fx, silence
from . import onethroat
from .onethroat import STEP, Layer, apart, hz, placed, smooth, strength, sung, together, trembling
from .telling import RATE, Teller

# finger: how much of the real string's first moments is kept. sharp: how far its overtones stand apart when it is struck. rasp: how rough the grain is, 1 is a bow. shine: dB over 3000 Hz. start: who begins a word. hold: {who: how much} it is held by. grain: whose hair or breath trembles in it, and how much of that. low: how much there is an octave under, of the grain's instrument.
# sung: 0 said to somebody near, 1 sung out. warm: dB under 500 Hz over the rest, dark: dB an octave taken off the top when she is soft. edge: the amplifier. chest, wood: which body it sounds in, and how much of it. opens: dB an octave darker for every dB softer: much of it is a horn. rings: {who: 0-1}, how much of a struck string's own dying away is left
BASE = dict(start="clean_guitar", begin=.8, finger=1.5, sharp=6e-5, hold=dict(steel=.8, one_cello=.6), grain="one_cello", rasp=1.0, shine=5.0, low=0.0, sung=.6, edge=.7, chest=4, wood=1.6, colour=.6, opens=.1, rings=dict(steel=.4), octave=0, late=0.0, seed=1)
SINGERS = dict(near=dict(sung=.2, edge=.55, begin=.95, hold=dict(steel=.7, one_cello=.8), rasp=1.1),
               open=dict(sung=1.0, edge=1.1, low=.35, hold=dict(steel=.9, one_cello=.6, driven_guitar=.35), rasp=1.0))


def plays(who, slots, hard, long, seed):
    """One instrument playing every note by itself, plain, in the slots: no slide, no shake, no swell. Those are hers."""
    notes = [(at, key, d + .12, h) for (at, key, d), h in zip(slots, hard)]
    with ledger.quietly():
        if who == "steel":
            n = round(long * SR)
            return pedalsteel.play(n, [[[at, [(0, key)], d, .35 + .55 * h] for at, key, d, h in notes]], seed, rock=0, hide=.8, bright=1.15, drive=.45, scoop=0, treble=1.5, cone=4600, wet=0, far=0, loose=.5, hold=10)
        if who == "clean_guitar":
            return instruments.play(who, [(at, key, min(d, 2.0), min(1, .25 + .75 * h), "flesh" if h < .62 else "") for at, key, d, h in notes], long, seed=seed, drive=8, space=0)
        if who == "driven_guitar":
            return instruments.play(who, [(at, key, d, .4 + .5 * h, "flesh") for at, key, d, h in notes], long, seed=seed, drive=16)
        if who == "synth":
            return instruments.play(who, [(at, key, d, .7) for at, key, d, h in notes], long, seed=seed, patch="warm", voices=1, wide=0, glide=0, shake=(6, 5, 0), cutoff=1500)
        if who == "cello":
            return instruments.play(who, [(at, key, d, .3 + .5 * h) for at, key, d, h in notes], long, seed=seed, lift=.4)
        if who in ("one_cello", "one_fiddle"):  # a single player's single bow
            from ..instruments import onebow
            return onebow.play(dict(one_cello="cello", one_fiddle="violin")[who], [(at, key, d, .35 + .5 * h) for at, key, d, h in notes], long, seed, shake=0)
        return instruments.play(who, notes, long, seed=seed)


def chest(seed):
    """The body she sounds in: a dozen places where it rings, hers alone, that stay put while the note moves. So every overtone gets louder and softer by itself as she slides or shakes: that is what a real string or a throat does, and a tape can't."""
    rng = np.random.default_rng([seed, 5])
    f = np.geomspace(60, 12000, 700)
    y = np.zeros(len(f))
    for c in np.geomspace(150, 6500, 17) * np.exp(rng.normal(0, .09, 17)):
        y += rng.uniform(-3, 4.5) * np.exp(-(np.log2(f / c) / rng.uniform(.05, .13)) ** 2)
    return np.log(f), y


def shading(way, did, a, z):
    """What the mouth and the breath do to the colour, dB for any overtone at any moment."""
    where, body = chest(way["chest"])
    soft = np.clip(-did.loud[a:z], 0, 30)[:, None]
    shut, hum = did.shut[a:z, None], did.hum[a:z, None]
    f1, f2 = did.vowel[a:z, :1], did.vowel[a:z, 1:]
    colour = way["colour"]

    def shade(f):
        up = np.clip(np.log2(np.maximum(f, 20) / 500), 0, 4.2)
        out = np.interp(np.log(np.maximum(f, 20)), where, body) * way["wood"] + way["shine"] * np.clip(np.log2(np.maximum(f, 20) / 1500), 0, 1)
        near = lambda c, wide: np.exp(-(np.log2(np.maximum(f, 20) / c) / wide) ** 2)
        out = out + colour * (1 - shut) * (4.0 * near(f1, .38) + 4.5 * near(f2, .3) - 1.5 * near(np.sqrt(f1 * f2), .3))
        out = out - up * (way["opens"] * soft) - up * 6 * shut * (.45 + .55 * hum)
        return out
    return shade


def voice(rows, seconds, way):
    """One take of some lines by one singer: (samples,), and what she did."""
    did = Teller(way["seed"], way["sung"]).told(rows, seconds, way["late"])
    every = [q for line in did.lines for q in line]
    slots, long = placed([(q.key, max(q.long, .12) + .05) for q in every])
    hard = [q.hard for q in every]
    who = dict.fromkeys([way["start"], *way["hold"], way["grain"]])
    played = {p: mono(plays(p, slots, hard, long, 3 + i)) for i, p in enumerate(who)}
    parts = {p: apart(y, slots) for p, y in played.items()}
    n = len(did.key)
    begins = [way["begin"] * q.touch for q in every]
    layers = [Layer(parts[p], much, .03, 1 - way["rings"].get(p, 0)) for p, much in way["hold"].items()] + [Layer(parts[way["start"]], begins, .008, 0.0)]
    under = None
    if way["low"]:
        down, dl = placed([(q.key - 12, max(q.long, .12) + .05) for q in every])
        under = apart(plays(way["grain"], down, hard, dl, 9), down)
    out, i = np.zeros((n - 1) * STEP), 0
    gain = 10 ** (did.loud / 20)
    key = did.key - (12 if under else 0)
    for line in did.lines:
        notes = []
        for q in line:
            a = max(0, round(q.at * RATE) - 24)
            m = min(round(q.long * RATE) + 24 + round(.25 * RATE), n - a)
            T = trembling(parts[way["grain"]][i])
            G = together(layers, i, m)
            E = G * grain(T, m, len(G), way["rasp"] * did.air[a: a + m], hz(q.key))
            if under:
                U = under[i]
                S = strength(U, .03)
                S = S / np.maximum(smooth(np.sqrt((S ** 2).sum(0)), 41), 1e-9)
                S = np.pad(S, ((0, 0), (0, max(0, m - S.shape[1]))), "edge")[:, :m]
                both = np.zeros((max(2 * len(E), len(S)), m), complex)
                both[1: 2 * len(E): 2] = E
                both[: len(S)] += way["low"] * S * grain(trembling(U), m, len(S), way["rasp"] * did.air[a: a + m], hz(q.key - 12))
                E = both
            notes.append((a, m, E * gain[None, a: a + m], q.key))
            i += 1
        a0, z0 = notes[0][0], min(n, notes[-1][0] + notes[-1][1] + 8)
        y = sung([(a - a0, m, E, k) for a, m, E, k in notes], key[a0:z0], shading(way, did, a0, z0), z0 - a0, sharp=way["sharp"])
        size = np.sqrt((y ** 2).mean()) + 1e-9
        out[a0 * STEP: a0 * STEP + len(y)] += y
        for j, q in enumerate(line, i - len(line)):
            if begins[j]:
                front(out, played[way["start"]], slots[j][0], q.at, parts[way["start"]][j], max(begins[j], .4 * way["begin"]) * way["finger"] * size * 10 ** (did.loud[min(n - 1, round((q.at + .03) * RATE))] / 20) / gain[a0:z0].mean())
    return out, did


def mono(y):
    return y.mean(1) if y.ndim > 1 else y


def front(out, y, slot, at, E, much):
    """The first moments of the real string, as they were: a finger leaving it isn't made of overtones, and without it a string is a horn. It hands over to the one body within a twentieth of a second."""
    level = np.sqrt((np.abs(E[:, : round(.3 * RATE)]) ** 2).sum(0).mean() / 2) + 1e-9
    n, lead = round(.075 * SR), round(.012 * SR)
    a, b = round(slot * SR) - lead, round(at * SR) - lead
    if a < 0 or b < 0 or b + n > len(out):
        return
    t = (np.arange(n) - lead) / SR
    x = band(np.repeat(y[a: a + n, None], 2, 1).astype("f"), 900, 11000)[:, 0]
    out[b: b + n] += x * np.clip((t + .012) / .003, 0, 1) * np.exp(-np.clip(t - .008, 0, None) / .018) * np.clip((t[-1] - t) / .01, 0, 1) * much / level


def grain(T, m, many, much, f0):
    """The trembling of a real bow, as deep as she wants it: hardly any in the low overtones, which carry the tune, and more and more towards the top, as in anything with hair or breath in it. much: 0-1 or so, moment by moment."""
    T = np.pad(T[:many], ((0, max(0, many - len(T))), (0, max(0, m - T.shape[1]))), "edge")[:, :m]
    turn = np.unwrap(np.angle(smooth(T.real, 61) + 1j * smooth(T.imag, 61)), axis=1)
    calm = np.exp(1j * smooth(turn, 121))  # where it is on the whole; a sudden flip, where two hairs cancel, is part of the trembling
    rough = (T - calm) * np.conj(calm)
    slow = max(5, round(5.5 * RATE / f0)) | 1  # no faster than about a fifth of the note itself: then it stays round each overtone, and the space between them, where hiss would be, stays black
    rough = smooth(rough.real, slow) + 1j * smooth(rough.imag, slow)
    deep = strength(rough, .16) + 1e-3  # as rough in the middle of a note as at its start: how much of it there is, is hers to say
    f = f0 * np.arange(1, many + 1)[:, None]
    want = np.interp(np.log2(f / 250), [0, 1, 2, 3, 4, 5], [.05, .12, .3, .6, .85, .95])
    return calm * (1 + much[None] * want * np.clip(rough / deep, -3, 3).real + 1j * much[None] * want * np.clip((rough / deep).imag, -3, 3))


def amplifier(y, edge):
    """One little valve amplifier with all of her in it: clean when she is quiet, and it answers when she leans. (samples,)"""
    on = np.abs(y) > .02 * np.abs(y).max()
    y = y / (np.sqrt((y[on] ** 2).mean()) + 1e-9) * .16
    flat = lambda x, lo, hi: band(np.repeat(x[:, None], 2, 1).astype("f"), lo, hi)[:, 0]
    hot = flat(y, 150, 4200) * (1 + 7 * edge)
    bite = flat(np.tanh(hot + .18 * edge) - np.tanh(.18 * edge), 170, 5200)
    return y + bite * .16 * edge / (.35 + edge) * 1.6


def told(s, tune, how="open", level=.05, seed=None):
    """how: one way for everybody, or {section: way}, or a list of ways for a section, one for each of its lines, the last one for the rest. A way is a name from SINGERS, or a dict of what is different from BASE.
    seed: another take. Returns (samples, 2), every section about level loud while it plays, and nothing at all between the lines."""
    out, groups, count = silence(s.N), {}, {}
    for section, line in tune:
        count[section] = i = count.get(section, -1) + 1
        here = how.get(section, "open") if isinstance(how, dict) else how
        here = here[min(i, len(here) - 1)] if isinstance(here, list) else here
        groups.setdefault((section, repr(here)), (here, []))[1].append(line)
    for (section, _), (here, rows) in groups.items():
        way = BASE | (SINGERS[here] if isinstance(here, str) else SINGERS.get(here.get("who"), {}) | here)
        way["seed"] = [way["seed"] if seed is None else seed, zlib.crc32(section.encode())]
        a = max(0, round((rows[0][0][0] - .5) * SR))
        z = min(s.N, round((rows[-1][-1][0] + rows[-1][-1][2] + 1.2) * SR))
        rows = [[(t - a / SR, m + way["octave"], *rest) for t, m, *rest in r] for r in rows]
        y, did = voice(rows, (z - a) / SR, way)
        for line in did.lines:
            for q in line:
                ledger.note("lead", q.at + a / SR, q.key, q.long)
        y = amplifier(y, way["edge"])
        on = np.interp(np.arange(len(y)) / STEP, np.arange(len(did.loud)), did.loud) > -40
        y = y * level / (np.sqrt((y[on] ** 2).mean()) + 1e-9)
        out[a: a + len(y)] += y[: s.N - a, None].astype("f")
    return fx(out, comp(-24, 1.8, 18, 160)).astype("f")
