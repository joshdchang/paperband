"""The band most of the songs share: how each of these people plays. What they play is the song's.

A song hands every player a small function, play(bar), or a list of notes; bars and beats go in, (samples, 2) comes out. DESK is how a mixing desk
usually treats them: its tone, how much of the singer's range each gives up while she sings, and how much of each room they are in."""
import numpy as np
import soundfile as sf
import soxr

from . import BANKS, ledger
from . import SR, instruments
from .sound import band, bell, both, comp, db, fx, put, room, shelf, silence, trim
from .instruments import bassist, big_kit, drummer, small_kit
from .instruments.bowed import bows
from .instruments.drummer import shaken
from .instruments.guitar import acoustic, electric


def secs(s):
    return s.N / SR


def side(y, p):
    """Stand somewhere: -1 left, 1 right."""
    return y * np.sqrt([1 - p, 1 + p]).astype("f")


def hands(shapes):
    """{chord: shape} or {chord: [(sixteenth, shape), ...]}: one shape for the bar, or a finger that moves in the middle of it."""
    return {k: v if isinstance(v, list) else [(0, v)] for k, v in shapes.items()}


# guitars

def pick(s, shapes, play, capo, seed=4, who="picked", tune=(), body="model", **air):
    """A close acoustic, one string at a time. play(bar) -> [(sixteenth, strength 14-46, strings "65" with 1 the highest, ms late)]
    tune: [(bar, beat, midi, beats, 0-1)], a melody on the top strings by the same hand
    body="measured": the picked guitar for every new song; under a singer give it her lines, hears=[(seconds, long, how hard)].
    body="twelve": the same with twelve strings. Either stands in one place; for a wide one, or a pair behind another guitar, play it twice with two seeds and put side() round each."""
    return acoustic.picked(s, hands(shapes), play, seed=seed, capo=capo, who=who, tune=[(b, q, m, d, 46 * v) for b, q, m, d, v in tune], body=body, **air)


def sweep(s, shapes, play, capo=0, seed=0, **air):
    """One acoustic. play(bar) -> [(sixteenth, strength 0..1, strings in order, ms late, ms to cross them)].
    Key shapes by chord or by bar. Pass tuning, lift, sustain and space to guitar.wrist.play.
    fingers=True for a soft rolling downstroke and a lighter catch on the way back."""
    from .instruments.guitar import wrist
    return wrist.play(s, hands(shapes), play, capo=capo, seed=seed, **air)


def strum(s, shapes, play, capo, seed=21, body="cut", **air):
    """An acoustic strummed twice by the same hands, one take each side. play(bar) as in acoustic.strum. body="wood": for every new song."""
    a, b = (acoustic.strum(s, hands(shapes), play, seed=seed + q, capo=capo, body=body, **air) for q in (0, 37))
    return side(a, -.8) + side(b, .8)


def ring(s, voicing, hits, drive=9, cab="chime", seed=60, tight=190, spread=.85, push=3, bite=.5, touch="hard"):
    """Two electric guitars holding whole chords, wide. hits(bar, which side) -> [(beat, strength, beats long)].
    A chord held through a driven amp frays: every note grinds on every other, which is what a listener picked first for his "kinda scratchy". Under a singer use drive=2, cab="warm", push=1, bite=.15,
    and touch="soft": the same strings picked gently have 9 dB less between 2 and 4 kHz."""
    out = silence(s.N)
    for q in (0, 1):
        rng, st = np.random.default_rng(seed + q), []
        for bar in range(s.total):
            for b, v, d in hits(bar, q) or ():
                st.append((s.at(bar, b) + rng.normal(0, .003), voicing[s.bars[bar]], v, s.long(bar, b, d), 0, b % 1 == 0))
        if st:
            out += side(both(electric.amp(electric.strings(st, s.N, seed + 10 + q, tag=touch, who="ring"), drive + 1.5 * q, cab, tight, push, bite, 21 + q)), (-spread, spread)[q])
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


def steel(s, *lanes, seed=7, pan=.2, **k):
    """A steel guitar singing: the bar slides, slowly, and is hardly ever still. Each lane is one string: [(bar, beat, [(beats in, midi), ...], beats long, 0-1)], one row for each pick. Two lanes, one of them
    standing still while the other moves, is the sound people know it by. electric.steel says how it is played and takes the rest."""
    rows = [[(s.at(b, q), [(s.long(b, q, u), m) for u, m in path], s.long(b, q, d), v) for b, q, path, d, v in lane] for lane in lanes]
    return side(electric.steel(rows, s.N, seed, **k), pan)


# low

def bass(s, play, seed=8, dirt=.3, sub=0.0, smooth=False, player=None, **hand):
    """An electric bass through a small amp. play(bar) -> [(beat, midi, beats, strength)]
    smooth: another bass, played with the fingers and no amp. The first one is a Growlybass with a pick: it buzzes as fast as the note itself, on every note, however little
    dirt it is given. He called a song "kinda scratchy" and two listeners who were told only that picked it, with the driven guitars. It has 13 to 30 dB more over 500 Hz.
    dirt: how much of the amp's growl is on top of the first one.
    player: "fingers", "pick" or "palm", for every new song: one person's line instead of separate notes (instruments/bassist.py): it slides, mutes, and follows the foot if it is given
    kick=feet(s, page.drums()). Also takes slides, ghosts, lock, reach (it slides on to the next chord before it plucks it) and lets (how slowly a note is let go).
    sub: 0 to 1, a plain low note under either, between 35 and 62 Hz. Records are loudest there and a recorded bass has little."""
    rng = np.random.default_rng(seed)
    st = [(s.at(bar, q) - .008 + rng.normal(0, .002), [p], v * rng.uniform(.95, 1.04), s.long(bar, q, d), 0, True) for bar in range(s.total) for q, p, d, v in play(bar) or ()]
    if not st:
        return silence(s.N)
    if player:
        y = bassist.play([(t, p[0], d, min(1, v)) for t, p, v, d, *_ in st], secs(s), seed, player, **hand)
        y = y * .1 / (y[np.abs(y) > 1e-4].std() + 1e-9)
        y = fx(y, bell(70, 2, .7), bell(300, -4, .8), shelf(700, -11 if player == "pick" else 2), comp(-20, 2.5, 15, 120))
        y = y + dirt * band(np.tanh(6 * y) * .1, 150, 2200, 2)
        y = y + (sub * under(s, st) if sub else 0)
        return both(y.astype("f"))
    if smooth:
        di = instruments.play("bass_electric", [(t, p[0], d, min(1, v)) for t, p, v, d, *_ in st], secs(s), seed=seed, who="bass").mean(1)[: s.N]
        low, top = band(di, 32, 5000, 2), 0
    else:
        di = electric.strings(st, s.N, seed, "bass", "f", 1.0, who="bass")
        low, top = band(di, 32, 300, 2), electric.amp(di, 9, "fridge", 90, 2, .2, 55)
    y = low * .1 / (low[np.abs(low) > 1e-4].std() + 1e-9) + dirt * top
    if sub:
        y = y + sub * under(s, st)
    return fx(both(y.astype("f")), bell(65, 2), bell(250, -2.5), comp(-20, 4, 9, 90))


def under(s, strokes):
    """The same notes as a bass, as one soft low tone each, moved by octaves to where a speaker still moves: about .1 rms."""
    out = np.zeros(s.N, "f")
    strokes = sorted(strokes, key=lambda r: r[0])
    for i, (t, (p, *_), v, d, *_) in enumerate(strokes):
        while p > 35:
            p -= 12
        while p < 24:
            p += 12
        long = min(d, (strokes[i + 1][0] if i + 1 < len(strokes) else 1e9) - t) + .03
        u = np.arange(round(long * SR)) / SR
        f = 440 * 2 ** ((p - 69) / 12)
        y = np.sin(2 * np.pi * f * u) + .12 * np.sin(4 * np.pi * f * u + .5)
        y *= np.minimum(1, u / .012) * np.minimum(1, (long - u) / .03) * (.75 + .25 * np.exp(-u / .25))
        a = round(t * SR)
        if 0 <= a < s.N:
            y = y[: s.N - a]
            out[a: a + len(y)] += (.15 * v * y).astype("f")
    return out


# bows, bars and keys

def bowed(s, row, name="vc", low=75, high=4800, wet=.55, lift=1.0, grow=None):
    """A cello (vc) or a violin (vn), each note from the nearest recording: [(bar, beat, midi, beats long, dB)]. lift: how much every note swells in
    its middle. grow: beats it takes to arrive, for long notes that should not be noticed starting."""
    out = bows([(s.at(bar, q), p, s.long(bar, q, d), g) for bar, q, p, d, g in row], s.N, name, low, high, lift, grow * s.U if grow else None)
    return out + wet * room(out, 1.9, .95, 4800)


def vibes(s, row, seed=2, high=5200):
    """A soft vibraphone: [(bar, beat, midi, 0-1)]"""
    y = band(instruments.play("vibraphone", [(s.at(b, q), p, 1.8, f) for b, q, p, f in row], secs(s), seed=seed, who="vibes"), 230, high)
    return y + .7 * room(y, 2.2, 1.1, 5400)


def piano(s, row, seed=1, name="piano_soft"):
    """[(bar, beat, midi, beats, 0-1)]"""
    rng = np.random.default_rng(seed)
    n = [(s.at(b, q) + rng.normal(0, .003), p, s.long(b, q, d), v * rng.uniform(.94, 1.05)) for b, q, p, d, v in row]
    return fx(instruments.play(name, n, secs(s), seed=seed, who="piano"), bell(300, -3), bell(2600, 2.5), shelf(6000, 1.5))


def strings(s, row, seed=3):
    """A section of them, held: [(bar, beat, midi, beats, 0-1)]"""
    return fx(instruments.play("strings", [(s.at(b, q), p, s.long(b, q, d), v) for b, q, p, d, v in row], secs(s), seed=seed, who="strings"), bell(300, -2))


def on(s, name, row, seed=1, who=None, **settings):
    """Anything in instruments/, by name: [(bar, beat, midi, beats, 0-1)], with how it is played in a sixth place if the instrument can be played in more than one way. on(s, "banjo", row), on(s, "synth", row, patch="glass")"""
    return instruments.play(name, [(s.at(b, q), p, s.long(b, q, d), v, *how) for b, q, p, d, v, *how in row], secs(s), seed=seed, who=who, **settings)


# drums

def asked(s, play, seed):
    """What the page asks of the big kit and of the small one: [(seconds, name, 0-1)] each."""
    rng, ev, small = np.random.default_rng(seed), [], []
    for bar in range(s.total):
        def add(where):
            return lambda q, n, v, late=0.: where.append((s.at(bar, q) + late + rng.normal(0, .002), n, float(np.clip(v * rng.uniform(.94, 1.05), .05, 1))))
        play(bar, add(ev), add(small))
    return ev, small


def drums(s, play, seed=5, length=None, kit="big", **drummer):
    """play(bar, H, X): H(beat, name, strength) hits the big kit, X the small one. Returns the stems a desk wants; KIT is their balance.
    kit="live": for every new song. The same page played by one person in one room: instruments/drummer.py says what was measured, and takes loose, ghosts, own and push for the hands, note, tone, long and room for the kit."""
    ev, small = asked(s, play, seed)
    if kit == "live":
        return one_drummer(s, ev, small_kit.play(shaken(small, seed), secs(s), seed=31), seed, **drummer)
    big, little = big_kit.play(ev, secs(s), seed, length or {}), small_kit.play(small, secs(s), seed=31)

    def z(got, k):
        return got[k][: s.N] if k in got else silence(s.N)
    kick = fx(z(big, "kick"), bell(56, 5, 1.1), bell(330, -7, .8), bell(3600, 3.5, .8), comp(-16, 4, 8, 70))
    foot = fx(z(little, "kick"), bell(60, 3), bell(2500, 2))
    snare = fx(z(big, "snare") + .45 * z(big, "wires"), bell(190, 3.5, 1.1), bell(520, -4, 1.2), bell(4200, 2, .7), comp(-18, 4, 5, 90))
    toms = fx(z(big, "toms"), bell(95, 4), bell(420, -5, .8), bell(3500, 3, .8), comp(-18, 3, 8, 90))
    over = fx(band(z(big, "over"), 250, 14000), bell(420, -3), comp(-24, 3, 4, 110))
    hats = fx(band(z(big, "hat") + z(big, "cymbals"), 400, 14000), comp(-24, 2, 3, 80))
    clap = fx(band(z(little, "clap") + z(little, "snare") + z(little, "rim"), 180, 9000))
    air = fx(room(band(z(big, "snare") + .8 * z(big, "toms") + .5 * clap, 160, 7500), 1.2, 1.0, 5000), comp(-30, 5, 4, 120))
    out = dict(kick=kick, foot=foot, snare=snare, toms=toms, over=over, hats=hats, clap=clap, air=air, shakes=fx(z(little, "shaker") + .8 * z(little, "tambourine"), comp(-36, 3, 1, 60)))
    return out | {k: little[k][: s.N] for k in ("stomps", "claps_all") if k in little}  # a floor full of people, for songs that ask


def sat(s, events, seed=5, **hands):
    """What the person at the live kit does with a page."""
    return drummer.played(events, [(s.at(b, q / 4), b, q) for b in range(s.total) for q in range(round(4 * s.meter(b)))], seed, **hands)


def feet(s, play, seed=5, **drummer):
    """The seconds the live kit's kick comes down, for a bass player to listen to: give it what drums() was given."""
    return [t for t, k, _ in sat(s, asked(s, play, seed)[0], seed, **drummer) if k == "kick"]


def one_drummer(s, events, little, seed, **how):
    """The live kit, at levels that make KIT its balance as well."""
    hands = {k: how.pop(k) for k in ("loose", "ghosts", "take", "own", "push", "flams") if k in how}
    big = drummer.play(sat(s, events, seed, **hands), secs(s), seed, **how)

    def z(k):
        return little[k][: s.N] if k in little else silence(s.N)
    out = {k: (big[k] * db(LIVE - KIT[k])).astype("f") for k in ("kick", "snare", "toms", "over", "hats", "air")}
    out |= dict(foot=fx(z("kick"), bell(60, 3), bell(2500, 2)), clap=fx(band(z("clap") + z("snare") + z("rim"), 180, 9000)), shakes=fx(z("shaker") + .8 * z("tambourine"), comp(-36, 3, 1, 60)))
    return out | {k: little[k][: s.N] for k in ("stomps", "claps_all") if k in little}


KIT = dict(kick=6.5, foot=2, snare=6, toms=4.5, over=-5.5, hats=-9.5, clap=0, air=3, shakes=1)
LIVE = -3  # dB: as loud as the big kit playing the same page
PEOPLE = dict(stomps=-8, claps_all=-10)  # for a song whose drums ask for them: drums=KIT | PEOPLE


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
    yields=dict(fingers=5, second=5, strum=6.5, ring=7, chime=5.5, steel=5, mutes=5.5, cello=3.5, violin=2.5, vibes=3, piano=5, strings=3, others=2.5, joiners=2, clap=1.5, snare=1, bass=2.5, glide=3, over=1.5),
    hall=dict(lead=.12, others=.22, joiners=.32, fingers=.06, snare=.07, clap=.1, strum=.04, ring=.06, chime=.1, steel=.06, piano=.1, toms=.05),
    near=dict(lead=.09, others=.15, joiners=.14, fingers=.08, strum=.09, snare=.08, clap=.08, bass=.02, ring=.06, piano=.06))
