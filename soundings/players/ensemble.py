"""The band most of the songs share: how each of these people plays. What they play is the song's.

A song hands every player a small function, play(bar), or a list of notes; bars and beats go in, (samples, 2) comes out. DESK is how a mixing desk
usually treats them: its tone, how much of the singer's range each gives up while she sings, and how much of each room they are in."""
from functools import lru_cache

import numpy as np
import soundfile as sf
import soxr

from .. import BANKS, ledger
from ..sound import SR, band, bell, both, comp, fx, keys, put, room, shelf, silence, soft_kit, trim
from . import acoustic, drums as big_kit, electric


def secs(s):
    return s.N / SR


def side(y, p):
    """Stand somewhere: -1 left, 1 right."""
    return y * np.sqrt([1 - p, 1 + p]).astype("f")


def hands(shapes):
    """{chord: shape} or {chord: [(sixteenth, shape), ...]}: one shape for the bar, or a finger that moves in the middle of it."""
    return {k: v if isinstance(v, list) else [(0, v)] for k, v in shapes.items()}


# guitars

def pick(s, shapes, play, capo, seed=4, who="picked"):
    """A close acoustic, one string at a time. play(bar) -> [(sixteenth, strength 14-46, strings "65" with 1 the highest, ms late)]"""
    return acoustic.picked(s, hands(shapes), play, seed=seed, capo=capo, who=who)


def strum(s, shapes, play, capo, seed=21):
    """An acoustic strummed twice by the same hands, one take each side. play(bar) as in acoustic.strum."""
    a, b = (acoustic.strum(s, hands(shapes), play, seed=seed + q, capo=capo) for q in (0, 37))
    return side(a, -.8) + side(b, .8)


def ring(s, voicing, hits, drive=9, cab="chime", seed=60, tight=190, spread=.85):
    """Two electric guitars holding whole chords, wide. hits(bar, which side) -> [(beat, strength, beats long)]."""
    out = silence(s.N)
    for q in (0, 1):
        rng, st = np.random.default_rng(seed + q), []
        for bar in range(s.total):
            for b, v, d in hits(bar, q) or ():
                st.append((s.at(bar, b) + rng.normal(0, .003), voicing[s.bars[bar]], v, s.long(bar, b, d), 0, b % 1 == 0))
        if st:
            out += side(both(electric.amp(electric.strings(st, s.N, seed + 10 + q, who="ring"), drive + 1.5 * q, cab, tight, 3, .5, 21 + q)), (-spread, spread)[q])
    return fx(out, bell(420, -2), shelf(4500, 1.5), comp(-24, 2.5, 10, 130))


def chime(s, notes, seed=5, pan=.45, drive=5, late=1.5):
    """A clean electric playing single notes that ring through each other: [(seconds, midi, seconds long, 0-1)]. Its echo answers from the other side."""
    lanes = [notes[j::3] for j in range(3)]
    di = sum((electric.strings([(t, [p], v, d, 0, True) for t, p, d, v in row], s.N, seed + j, who="chime") for j, row in enumerate(lanes) if row), np.zeros(s.N, "f"))
    y = both(electric.amp(di, drive, "chime", 180, 2, .5, seed))
    y = fx(y, bell(300, -3), bell(2400, 1), comp(-24, 2.5, 8, 120))
    out = side(y, pan)
    put(out, side(band(y, 400, 4200), -pan * 1.4), late * s.U / 2, -8)
    put(out, side(band(y, 500, 3400), pan), late * s.U, -14)
    return out


def mutes(s, play, seed=5, pan=-.4, drive=7):
    """A picked electric with the palm down: play(bar) -> [(beat, midi, strength, palm 0-1)]."""
    st = [(s.at(bar, q), [p], v, .5 * s.U, palm, True) for bar in range(s.total) for q, p, v, palm in play(bar) or ()]
    return side(fx(both(electric.amp(electric.strings(st, s.N, seed, who="mutes"), drive, "chime", 160, 3, .4, 2)), bell(300, -2), comp(-22, 3, 6, 90)), pan)


def glide(s, rows):
    """A clean electric sliding between long high notes, far off: rows as in acoustic.glide."""
    return fx(acoustic.glide(s, rows), bell(2600, -2, .8))


# low

def bass(s, play, seed=8, dirt=.3):
    """An electric bass through a small amp. play(bar) -> [(beat, midi, beats, strength)]"""
    rng = np.random.default_rng(seed)
    st = [(s.at(bar, q) - .008 + rng.normal(0, .002), [p], v * rng.uniform(.95, 1.04), s.long(bar, q, d), 0, True) for bar in range(s.total) for q, p, d, v in play(bar) or ()]
    di = electric.strings(st, s.N, seed, "bass", "f", 1.0, who="bass")
    low, top = band(di, 32, 300, 2), electric.amp(di, 9, "fridge", 90, 2, .2, 55)
    y = low * .1 / (low[np.abs(low) > 1e-4].std() + 1e-9) + dirt * top
    return fx(both(y.astype("f")), bell(65, 2), bell(250, -2.5), comp(-20, 4, 9, 90))


# bows, bars and keys

BOWED = dict(vc=(43, 47, 50, 53, 57, 60, 64, 67), vn=(62, 66, 69, 72, 76, 79))


@lru_cache(None)
def _bow(name, note):
    return sf.read(BANKS / "bows" / f"{name}{note}.flac", dtype="float32")


def bowed(s, row, name="vc", low=75, high=4800, wet=.55, lift=1.0, grow=None):
    """A cello (vc) or a violin (vn), each note from the nearest recording: [(bar, beat, midi, beats long, dB)]. lift: how much every note swells in
    its middle. grow: beats it takes to arrive, for long notes that should not be noticed starting."""
    out = silence(s.N)
    for j, (bar, q, p, d, g) in enumerate(row):
        near = min(BOWED[name], key=lambda m: abs(p - m))
        raw, sr = _bow(name, near)
        long = s.long(bar, q, d) + .16
        i = round((.16 + .05 * (j % 4)) * sr)
        y = soxr.resample(raw[i: i + int(sr * (long * 1.3 + .1))], sr * 2 ** ((p - near) / 12), SR)[: round(long * SR)]
        long = len(y) / SR
        y = trim(band(y, low, high), min(grow * s.U if grow else .16, .6 * long if grow else .3 * long), min(.35, .4 * long))
        swell = (1 + .35 * np.sin(np.pi * np.linspace(0, 1, len(y))) * lift).astype("f")
        y = y * (swell[:, None] if y.ndim == 2 else swell)
        put(out, y, s.at(bar, q) - .07, g - 20 * np.log10(y.std() + 1e-9), .1 * np.sin(j))
        ledger.note(name, s.at(bar, q), p, s.long(bar, q, d))
    return out + wet * room(out, 1.9, .95, 4800)


def vibes(s, row, seed=2, high=5200):
    """A soft vibraphone: [(bar, beat, midi, 0-1)]"""
    y = band(keys("vibraphone", [(s.at(b, q), p, 1.8, f) for b, q, p, f in row], secs(s), seed=seed, who="vibes"), 230, high)
    return y + .7 * room(y, 2.2, 1.1, 5400)


def piano(s, row, seed=1, name="piano_soft"):
    """[(bar, beat, midi, beats, 0-1)]"""
    rng = np.random.default_rng(seed)
    n = [(s.at(b, q) + rng.normal(0, .003), p, s.long(b, q, d), v * rng.uniform(.94, 1.05)) for b, q, p, d, v in row]
    return fx(keys(name, n, secs(s), seed=seed, who="piano"), bell(300, -3), bell(2600, 2.5), shelf(6000, 1.5))


def strings(s, row, seed=3):
    """A section of them, held: [(bar, beat, midi, beats, 0-1)]"""
    return fx(keys("strings", [(s.at(b, q), p, s.long(b, q, d), v) for b, q, p, d, v in row], secs(s), seed=seed, who="strings"), bell(300, -2))


# drums

def drums(s, play, seed=5, length=None):
    """play(bar, H, X): H(beat, name, strength) hits the big kit, X the small one. Returns the stems a desk wants; KIT is their balance."""
    rng, ev, small = np.random.default_rng(seed), [], []
    for bar in range(s.total):
        def add(where):
            return lambda q, n, v, late=0.: where.append((s.at(bar, q) + late + rng.normal(0, .002), n, float(np.clip(v * rng.uniform(.94, 1.05), .05, 1))))
        play(bar, add(ev), add(small))
    big, little = big_kit.play(ev, secs(s), seed, length or {}), soft_kit.play(small, secs(s), seed=31)

    def z(got, k):
        return got[k][: s.N] if k in got else silence(s.N)
    kick = fx(z(big, "kick"), bell(56, 5, 1.1), bell(330, -7, .8), bell(3600, 3.5, .8), comp(-16, 4, 8, 70))
    foot = fx(z(little, "kick"), bell(60, 3), bell(2500, 2))
    snare = fx(z(big, "snare") + .45 * z(big, "wires"), bell(190, 3.5, 1.1), bell(520, -4, 1.2), bell(4200, 2, .7), comp(-18, 4, 5, 90))
    toms = fx(z(big, "toms"), bell(95, 4), bell(420, -5, .8), bell(3500, 3, .8), comp(-18, 3, 8, 90))
    over = fx(band(z(big, "over"), 250, 14000), bell(420, -3), comp(-24, 3, 4, 110))
    hats = fx(band(z(big, "hat") + z(big, "cymbals"), 400, 14000), comp(-24, 2, 3, 80))
    clap = fx(band(z(little, "clap") + z(little, "snare"), 180, 9000))
    air = fx(room(band(z(big, "snare") + .8 * z(big, "toms") + .5 * clap, 160, 7500), 1.2, 1.0, 5000), comp(-30, 5, 4, 120))
    return dict(kick=kick, foot=foot, snare=snare, toms=toms, over=over, hats=hats, clap=clap, air=air, shakes=fx(z(little, "shaker") + .8 * z(little, "tambourine"), comp(-36, 3, 1, 60)))


KIT = dict(kick=6.5, foot=2, snare=6, toms=4.5, over=-5.5, hats=-9.5, clap=0, air=3, shakes=1)


# out of doors

def whistle(s, row):
    """A real boat's whistle at A below middle C (USC Hefner Archive, CC0), a long way off: [(bar, beat, midi, beats, dB, pan)]."""
    raw, sr = sf.read(BANKS / "trains" / "haunting.flac", dtype="float32", always_2d=True)
    raw = raw.mean(1)
    out = silence(s.N)
    for bar, q, p, d, g, pan in row:
        r = 2 ** ((p - 56.86) / 12)
        y = soxr.resample(raw[round(52.2 * sr): round((52.2 + min(2.95, s.long(bar, q, d) * r)) * sr)], sr * r, SR)
        y = trim(band(np.stack([y, y], 1), 130, 2600), .12, .5)
        put(out, y / (y.std() + 1e-9) * .1, s.at(bar, q), g, pan)
        ledger.note("whistle", s.at(bar, q), p, len(y) / SR)
    return .35 * out + 1.1 * room(out, 3.2, 1.2, 3600)


DESK = dict(
    tone=dict(ring=lambda y: fx(y, bell(340, -4, .7), bell(2600, 1.5), shelf(4500, 1.5)), others=lambda y: fx(y, bell(330, -3.5, .7), bell(2600, 2)), joiners=lambda y: fx(y, bell(330, -3, .7)),
              cello=lambda y: fx(y, bell(300, -2.5, .7), bell(1900, 1.5)), piano=lambda y: fx(y, bell(330, -3, .7)), lead=lambda y: fx(y, bell(330, -2, .7), bell(2500, 2.5, .8)),
              strum=lambda y: fx(y, bell(300, -5, .7), shelf(5000, 2)), fingers=lambda y: fx(y, bell(250, -3), bell(1500, 1.5), shelf(4500, 3)), second=lambda y: fx(y, bell(250, -4), shelf(4500, 2))),
    yields=dict(fingers=5, second=5, strum=6.5, ring=7, chime=5.5, mutes=5.5, cello=3.5, violin=2.5, vibes=3, piano=5, strings=3, others=2.5, joiners=2, clap=1.5, snare=1, bass=2.5, glide=3, over=1.5),
    hall=dict(lead=.12, others=.22, joiners=.32, fingers=.06, snare=.07, clap=.1, strum=.04, ring=.06, chime=.1, piano=.1, toms=.05),
    near=dict(lead=.09, others=.15, joiners=.14, fingers=.08, strum=.09, snare=.08, clap=.08, bass=.02, ring=.06, piano=.06))
