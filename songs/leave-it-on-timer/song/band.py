"""Everyone who is not singing. There are not many of them."""
import numpy as np

from soundings import SR
from soundings.instruments import small_kit
from soundings.instruments import oscillator
from soundings.instruments.guitar import acoustic
from soundings.world import clicks
from soundings.instruments.guitar.wall import tired
from soundings.sound import band, bell, db, fx, put, shelf, trim
from .score import BARS, CHORD, SCORE

at, S, N, U, section, TOTAL = SCORE.at, SCORE.S, SCORE.N, SCORE.U, SCORE.section, SCORE.total

HAND = {"Cm": [(0, "x02210")], "Ab": [(0, "1x3010")], "Fm": [(0, "xx0211")], "Gm": [(0, "022030")], "Eb/G": [(0, "032010")], "Bbsus": [(0, "3x0013")]}
HOLD = [(0, 74, "654321", 0), (10, 44, "4321", 4)]
PICK = [(0, 34, "5", 0), (3, 20, "3", 4), (6, 27, "2", 4), (9, 16, "4", 4), (11, 22, "3", 4), (14, 25, "1", 4)]


def pick():
    """One quiet guitar, single notes, second verse on."""
    play = lambda bar: (PICK, 1.0)
    return acoustic.brushed(SCORE, HAND, play, S("v2"), S("bridge"), 732, 3, who="pick") + acoustic.brushed(SCORE, HAND, play, S("c3"), S("out"), 733, 3, who="pick")


def wall(side):
    """A chord a bar left ringing through a tired amplifier, one player a side."""
    y = sum(acoustic.brushed(SCORE, HAND, lambda bar: (HOLD, 1.0), S(a), S(z), 900 + 37 * side + S(a), 3, who="wall") * db(v) for a, z, v in (("c2", "bridge", -2), ("c3", "out", 0)))
    return tired(y, side, 3000, 1, 2600, .4, 1.7, 3400)


def glow():
    """The hook on its own, before anyone sings it."""
    rng = np.random.default_rng(77)
    x = np.zeros((N, 2), "f")

    def tap(bar, beat, note, v, seconds=2.8):
        put(x, oscillator.touch(note, seconds, rng, v), at(bar, beat, True) + rng.normal(0, .005), 0, float(np.clip((note - 62) / 34, -.4, .4)))
    for sec, first, force in (("intro", 0, 1.0), ("out", 0, .8)):
        for half in range(2):
            low = CHORD[BARS[S(sec, half * 2)]][0] + 12
            for beat, note, v in [(0, low, .4), (0, low + 7, .26), (.5, 67, .3), (.75, 67, .32), (1, 70, .46)] + [(2.5, 65, .28), (2.75, 65, .3), (3, 67, .42), (4, CHORD[BARS[S(sec)]][0] + 12, .3), (5.5, 67, .28), (5.75, 67, .3), (6, 65, .38), (6.5, 63, .36)] * (half == 0) + [(2.5, 67, .28), (2.75, 70, .3), (3, 72, .44), (5, 70, .3), (5.5, 67, .3)] * (half == 1):
                if sec == "out" and half == 1:
                    continue
                tap(S(sec, half * 2), beat, note, v * force)
    return fx(x, bell(794, -1.4), shelf(2600, -2.4))


def chordal(side):
    """A dark synthesizer holding plain chords from start to finish. The mixer chops them into eighths, so they tick."""
    rng = np.random.default_rng((71, 172)[side])
    out = np.zeros(N)
    for bar in range(TOTAL):
        low, mid = CHORD[SCORE.bars[bar]]
        big = section(bar)[0] in ("c2", "c3", "c4")
        for n, v in [(low + 12, .9), *((m, .7) for m in mid)] + ([(mid[0] + 12, .3), (mid[1] + 12, .3)] if big else []):
            y = trim((oscillator.saw(440 * 2 ** ((n - 69) / 12), 4.05 * U + .06, rng) * v).astype("f"), .02, .05)
            a = round((at(bar) - .02) * SR)
            out[a:a + len(y)] += y[: max(0, N - a)]
    return np.repeat(band((out * .05).astype("f")[:, None], 90, 7500), 2, 1)


def boom():
    """Verse: short and restless, like someone tapping a steering wheel. Chorus: one long note a bar, all the way down."""
    notes = []
    for bar in range(TOTAL):
        name, k = section(bar)
        r = CHORD[SCORE.bars[bar]][0]
        nxt = CHORD[BARS[min(bar + 1, TOTAL - 1)]][0]
        put_ = lambda beat, n, beats, v, slide=None: notes.append((at(bar, beat, True), n, beats * U, v, slide))
        if name in ("v1", "v2"):
            for q, v in [(0, .95), (.5, .5), (.75, .66), (1.5, .74), (2, .84), (2.5, .5), (2.75, .66), (3.5, .6)]:
                if not (k % 4 == 3 and q > 2.6):
                    put_(q, r + (12 if q == 3.5 and k % 2 and r < 33 else 0), .3 if name == "v1" else .42, v)
        elif name in ("p1", "p2") and k < 3:
            put_(0, r, 3.8, .55 + .06 * k)
        elif name in ("c1", "c2", "c3", "c4"):
            put_(0, r, 2.4 if name != "c4" else 1.4, 1.0)
            put_(2.5 if name != "c4" else 1.5, r, 1.2 if name != "c4" else .9, .86)
            if name == "c4":
                put_(2.5, r, .9, .9)
            if k % 2 or name in ("c3", "c4"):
                put_(3.5 if k % 4 != 3 else 3.25, nxt, .45, .7, r)
    return oscillator.boom(SCORE, notes, .07, .045, (5, .01), 1.7, (.065, 1.3), (.18, .06), .9, .6)


def drums():
    rng = np.random.default_rng(9)
    hits, ticks = [], []

    def hit(bar, beat, name, v, late=0.0):
        hits.append((at(bar, beat, True) + late + rng.normal(0, .0015 if "kick" in name else .003), name, v * rng.uniform(.95, 1.04)))

    def tick(bar, beat, v, pan):
        ticks.append((at(bar, beat, True) + rng.normal(0, .002), v * rng.uniform(.85, 1.1), pan))

    for bar in range(TOTAL):
        name, k = section(bar)
        chorus = name in ("c1", "c2", "c3", "c4")
        # A pulse: two soft knocks close together, twice a bar.
        if name in ("intro", "bridge") and not (name == "bridge" and k == 7) or name in ("v1", "v2"):
            for q, v in [(0, .62), (.3, .4), (2, .56), (2.3, .36)]:
                hit(bar, q, "kick_soft", v * (.8 if name in ("intro", "bridge") else 1.1))
        if name in ("v1", "v2") and (name == "v2" or k >= 4) or name in ("p1", "p2") and k < 3:
            for q in (1, 3):
                hit(bar, q, "snap", .74, .012)
        if name in ("p1", "p2") and k < 3:
            hit(bar, 0, "kick_soft", .8)
            hit(bar, 2.5, "kick_soft", .5)
        if name in ("v1", "v2", "p1", "p2", "bridge") and not (name in ("p1", "p2") and k == 3):  # the timer
            for q in range(8):
                tick(bar, q / 2, (.6, .34, .44, .34)[q % 4] * (.8 if name == "bridge" else 1), .25)
        if chorus:
            feet = {"c1": [(0, 1), (1.5, .7), (2.5, .9)], "c2": [(0, 1), (.75, .6), (1.5, .72), (2.5, .92), (3.5, .5)], "c3": [(0, 1), (.75, .66), (1.5, .76), (2.5, .95), (3.25, .6)],
                    "c4": [(0, 1), (.75, .66), (1.5, .8), (2.5, .95), (2.75, .6), (3.5, .74)]}[name]
            for q, w in feet:
                hit(bar, q, "kick", w)
                hit(bar, q, "kick_soft", w * .85, .006)
            hit(bar, 2, "snare_low", .84, .01)
            hit(bar, 2, "snare", .5, .012)
            hit(bar, 2, "clap_group", .8, .018)
            for q in (1, 3):
                hit(bar, q, "snap", .74, .012)
            for q in range(16 if name in ("c3", "c4") else 8):
                beat = q / (4 if name in ("c3", "c4") else 2)
                tick(bar, beat, (.62, .3, .46, .36)[q % 4], .45 * (-1 if q % 4 < 2 else 1))
            if name != "c1":
                for q in (.5, 1.5, 2.5, 3.5):
                    hit(bar, q, "hat", .5, .004)
    stems = small_kit.play(hits, N / SR, seed=31)
    small = np.zeros((N, 2), "f")
    makes = [clicks.switch(j % 2 == 0, np.random.default_rng(40 + j), .5) for j in range(6)]
    for j, (t, v, pan) in enumerate(ticks):
        put(small, band(makes[int(rng.integers(0, 6))][: round(.09 * SR)], 500, 6500), t - .021, 20 * np.log10(max(v, .05)) * 1.3 - 23, pan)
    # The timer itself: small, dry, and only where the words mention it, and once at the end.
    light = np.zeros((N, 2), "f")
    for bar, beat, up, vol in [(S("p1", 3), 2.5, True, -17), (S("p2", 3), 2.5, True, -17), (S("out", 3), 2, False, -15)]:
        put(light, band(clicks.switch(up, np.random.default_rng(3), .6), 200, 6000), at(bar, beat) - .021, vol, .1)
    zero = np.zeros((N, 2), "f")
    return dict(kick=stems["kick"], snare=stems["snare"], clap=stems["clap"], hat=stems.get("hat", zero), ticks=small, light=light)


PLAYERS = dict(pick=pick, walll=lambda: wall(0), wallr=lambda: wall(1), glow=glow, chordl=lambda: chordal(0), chordr=lambda: chordal(1), boom=boom, drums=drums)
