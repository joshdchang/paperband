"""Who the players are. One guitar in a cabin, and the lake. What they play is on the page, song.txt; the number after a name is the midi note that 1 is for that player.

Every electronic sound is ice or has been through it: the drums are cracks heard from different distances (paperband/world/ice.py), the bass and the lead are two old machines sent
through a few metres of a frozen sheet, which gets their high notes here first, and the held chord is the real lake at Yellowstone, moaning through strings tuned to the song."""
import numpy as np
from scipy.ndimage import uniform_filter1d

from paperband import ensemble as p
from paperband.instruments import sampler
from paperband.world import ice
from paperband.world.field import whole
from paperband import SR, instruments
from paperband.sound import band, put, silence
from . import world
from .score import K, SCORE as s, SHEET as page, TUNE

CAPO = 2 + K  # below nought: every string let down three semitones, the low one to C sharp
SHAPE = {"D": "x32010", "D/F#": "032010", "G": "133211", "Gmaj7": "103210", "A": "320003", "Asus": "330013", "Bm": "x02210", "Em": "xx0231", "Em7": "xx0211", "F#m": "022000", "C": "x13331", "Dsus": "x30010"}
LOW = {"G": "6", "Gmaj7": "6", "A": "6", "Asus": "6", "F#m": "6", "D/F#": "6", "Em": "4", "Em7": "4"}
HEARS = [(r[0][0], r[-1][0] + r[-1][2] - r[0][0], .8) for _, r in TUNE]


def fingers():
    """The cabin: wood, nail and flesh. Alone it breathes; when the lake comes in it keeps time like the third machine."""
    return p.pick(s, SHAPE, page.pick("fingers", LOW), CAPO, 4, "fingers", tune=[(b, q, m, d, v) for b, q, m, d, v in page.notes("tune", 62 + K, .7)], body="measured", hears=HEARS, sway=.05)


def _ice(y, metres, thick=.25):
    """Both sides through the sheet, each from its own spot."""
    got = [ice.through(y[:, c], metres * (1 + .05 * c), thick, keep=.3)[: s.N] for c in (0, 1)]
    return np.stack([np.pad(g, (0, s.N - len(g))) for g in got], 1).astype("f")


UNDER = 10 ** (-6 / 20)


def bass():
    play = page.bass("bass")
    row = [(s.at(b, q), n, s.long(b, q, d), v) for b in range(s.total) for q, n, d, v in play(b) or ()]
    if not row:
        return silence(s.N)
    # in A the roots are 26 to 33, under what a phone or a small speaker has: the line is an octave up, and where it was written is felt under it
    line, under = (instruments.play("synth", [(a, n + up, d, v) for a, n, d, v in row], p.secs(s), seed=3, who="bass", patch="sequence", cutoff=430, res=.42) for up in (12, 0))
    return _ice(line / line.std() * .1 + under / under.std() * .1 * UNDER, 9)


def glass():
    """One lead. It says one thing at a time, and it is the only thing up there."""
    row = [(s.at(b, q), n, s.long(b, q, d), v) for b, q, n, d, v in page.notes("glass", 74 + K, .65)]
    if not row:
        return silence(s.N)
    a = _ice(instruments.play("synth", row, p.secs(s), seed=5, who="glass", patch="glass"), 16)
    c = instruments.play("synth", row, p.secs(s), seed=6, who="glass", patch="beam")
    b = ice.voice(s, row, metres=22, tilt=1.5, odd=.5, seed=7, quiver=(.07, 5), fade=.16, attack=.007)
    return a / (a.std() + 1e-9) * .035 + c / (c.std() + 1e-9) * .012 + b / (b.std() + 1e-9) * .028


def arp():
    """The machine learns what the guitar has been picking and plays it in sixteenths. On the page 1 to 4 are the chord from the bottom and 5 to 8 the same an octave up. It comes in shut under "take your hat off", and somebody opens it."""
    at = lambda k, bar=0: s.at(s.S(k, bar), 0)
    hand = [(0, .16), (at("pre1", 2), .16), (at("h1"), .5), (at("h1", 1), .62), (at("after1"), .6), (at("after1", 3), .78), (at("v2"), .3), (at("v2", 8), .26), (at("h2"), .62), (at("bridge"), .16),
            (at("bridge", 7), .16), (at("h3"), .2), (at("h3", 3), .26), (at("h3", 4), .68), (at("h3", 11), .84), (at("h3", 11) + 1.3, .12), (at("end"), .12)]
    row = [(s.at(e.bar, e.beat), (s.chord(e.bar)[1] * 2)[int(e.what) - 1] + (0 if int(e.what) < 5 else 12), s.long(e.bar, e.beat, e.beats) * .8, e.hard or (.8 if e.beat % 1 == 0 else .6)) for e in page.events("arp")]
    row += [(a, n + 12, d, v * .6) for a, n, d, v in row if a >= at("h3", 4) - .01]  # an octave on top, the last time only
    return instruments.play("synth", row, p.secs(s), seed=11, who="arp", patch="pluck", knob=hand, env=1.7, res=.08, drive=.45, cutoff=620, amp=(.006, .7, .32, .35), filt=(.004, .45, .2, .35), warm=.3, after="juno") if row else silence(s.N)


def drip():
    """The third machine: short high notes, the same few over and over, that never quite line up with her."""
    row = [(s.at(b, q), n, s.long(b, q, min(d, .3)), v) for b, q, n, d, v in page.notes("drip", 62 + K, .5)]
    return _ice(instruments.play("synth", row, p.secs(s), seed=9, who="drip", patch="sequence", cutoff=900, env=2.2, low=180, voices=4, wide=.6), 30) if row else silence(s.N)


def moan():
    """The lake itself, held by strings tuned to the chord (National Park Service, public domain). Slow, so that its own note, about C sharp, is our A."""
    spans = [(s.at(e.bar, e.beat), s.at(e.bar, e.beat) + s.long(e.bar, e.beat, e.beats), s.chord(e.bar)[1]) for e in page.events("moan")]
    if not spans:
        return silence(s.N)
    y, r = whole("singinglake"), 2 ** ((K + 1) / 12)
    k = np.arange(0, min(len(y) - 1, s.N * r), r)
    y = np.stack([np.interp(k, np.arange(len(y)), c) for c in y.T], 1).astype("f")
    y = np.pad(y, ((0, max(0, s.N - len(y))), (0, 0)), mode="wrap")[: s.N]
    y = band(y, 126, 2600)
    e = np.sqrt(uniform_filter1d((y ** 2).mean(1), 9600) + 1e-9)[:, None]
    out = sampler.ring((y / e ** .75).astype("f"), spans, p.secs(s) + .1, decay=2.2, partials=5, slope=7, spread=5)[: s.N]
    return out / (out.std() + 1e-9) * .08


def _mono(name, a, long):
    y = whole(name)[round(a * SR): round((a + long) * SR)].mean(1)
    y = y * np.minimum(1, np.arange(len(y)) / 40) * np.minimum(1, np.arange(len(y))[::-1] / 2000)
    return y / np.abs(y).max()


REAL = dict(snare=([_mono("field1", a, .22) for a in (.955, 12.76, 3.17, 8.68)], .2), split=([_mono("field1", a, .16) for a in (3.45, 4.05, 10.575, 13.12)], .35),
            kick=([_mono("crack1", .0, .2)], .12), tick=([_mono("field1", a, .06) for a in (.965, 8.69, 10.585, 4.06, 13.13)], .7))


def _far():
    """Cracks out on the lake while they talk. Not falls: any fall this long is heard as a ray gun (99 of 100, the listening model; "game", a listener). A far splinter with the weight of the sheet under it, duller the softer it is written."""
    out = silence(s.N)
    for i, (b, q, n, d, v) in enumerate(page.notes("pew", 50, .7)):
        if b >= s.S("cabin"):  # the ones before there is a song are in world.runs
            y = band(ice.rift(world.splinters(), seed=40 + i % 5, seconds=.3, width=160, near=60, deep=1.5, after=1.5, way=(1, -1)[i % 2]), 35, 500 + 2600 * v ** 2)
            put(out, y / np.abs(y).max() * v ** 1.3, s.at(b, q) - .12, 0, (-.5, .6, -.35, .4)[b % 4])
    return out


def drums():
    """The drum machine is the lake: kick and snare are cracks a few metres off, the toms are further out and land on a note of the chord, the pews are right across it."""
    row = []
    for what, name in (("kick", "kick"), ("snare", "snare"), ("tick", "tick"), ("split", "split")):
        for e in page.events(name):
            side = 0 if what in ("kick", "snare") else (.45 if round(e.beat * 4) % 4 else -.35) if what == "tick" else -.3
            row.append((s.at(e.bar, e.beat), what, int(e.what) / 9, None, None, side))
    for b, q, n, d, v in page.notes("tom", 50 + K, .7):
        row.append((s.at(b, q), "tom", v, n, 60 + 40 * d, np.clip((n - 50 - K) / 14, -.7, .7)))
    got = ice.drums(s, row, real=REAL)
    return {k: got.get(k, silence(s.N)) for k in ("kick", "snare", "tick", "split", "tom")} | dict(pew=_far())


PLAYERS = dict(fingers=fingers, bass=bass, glass=glass, arp=arp, drip=drip, moan=moan, drums=drums)
