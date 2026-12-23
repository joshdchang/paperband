"""Who plays, besides the old records and the street.

drums   one big kit playing a tumbling break. Four on the floor with open hats and a tambourine turned the choruses into a circus: never again here
bass    climbs E flat F G A under the chorus and drops back; lands on B flat once, at "ready"
marimba the new one, answering the old one: skipping threes in the verses, low and rolling in the choruses
piano   an upright, one deep chord a bar
wash    two guitars strumming long chords, slow hands over fast drums. Stabs and chops there made it bounce, and bouncing is what turned it into a clown show
bed     quiet strings, a floor
runner  a clean guitar that runs over the top from the second chorus"""
import numpy as np

from soundings.instruments import big_kit
from soundings.instruments.guitar import electric
from soundings import SR, instruments
from soundings.sound import band, bell, both, comp, fx, room, shelf
from soundings.instruments import small_kit
from .score import SCORE, TUNE

s, SECONDS = SCORE, SCORE.N / SR
BIG = ("chorus1", "chorus2", "last", "home")
KIT = ("kick", "snare", "wires", "toms", "hat", "cymbals", "over")

# (beat, what, how hard) in one bar
BREAK = [[(0, "kick", .9), (.5, "kick", .72), (1, "snare", .86), (1.75, "snare", .22), (2.25, "snare", .26), (2.5, "kick", .85), (2.75, "kick", .6), (3, "snare", .88), (3.75, "snare", .24)],
         [(0, "kick", .9), (.5, "kick", .7), (1, "snare", .86), (1.75, "snare", .24), (2.25, "snare", .22), (2.5, "kick", .86), (3.5, "snare", .84)]]
WALK = [[(0, "kick", .78), (1, "snare", .5), (1.5, "kick", .6), (2.5, "kick", .7), (3, "snare", .56)], [(0, "kick", .78), (.5, "kick", .5), (1, "snare", .5), (2.5, "kick", .72), (3, "snare", .58), (3.5, "kick", .5)]]
ROLL = [[(0, "kick", .96), (.5, "kick", .74), (1, "snare", .92), (1.75, "snare", .26), (2, "kick", .6), (2.5, "kick", .92), (3, "snare", .94), (3.5, "kick", .62), (3.75, "snare", .28)],
        [(0, "kick", .96), (.75, "kick", .66), (1, "snare", .92), (1.75, "snare", .28), (2.25, "snare", .24), (2.5, "kick", .92), (2.75, "kick", .66), (3, "snare", .94), (3.5, "snare", .5)]]
FILL = [(0, "kick", .9), (0, "snare", .8), (.5, "snare", .6), (1, "snare", .84), (1.5, "tom1", .75), (1.75, "tom1", .6), (2, "tom1", .82), (2.5, "tom2", .8), (2.75, "tom2", .64), (3, "floor", .88), (3.5, "floor", .9), (3.75, "snare", .8)]


def beats():
    rng, hits, soft = np.random.default_rng(4), [], []
    for bar in range(s.total):
        name, k = s.section(bar)
        n = s.form[name][1]
        end = k == n - 1
        beat, hats, extra = [], [], []
        if name == "open" and k >= 4:  # somebody picks up the skip on a drum, and it runs into the song
            beat = [(0, "kick", .5), (1.5, "kick", .36), (2.5, "kick", .46), (3, "snare", .3), (3.5, "snare", .36)] if not end else [(0, "kick", .6), (.5, "snare", .42), (1, "snare", .5), (1.5, "snare", .58), (2, "snare", .68), (2, "kick", .7), (2.25, "snare", .6)]
        elif name in ("drop", "turn"):
            beat = FILL if end else BREAK[k % 2]
            hats = [(e / 2, "ride" if name == "turn" else "hat_half", .5 if e % 2 == 0 else .34) for e in range(8)] if not end else []
        elif name.startswith("verse"):
            beat = WALK[k % 2] if not end else FILL[:5] + [(2, "kick", .7), (2.5, "snare", .5), (3, "snare", .66), (3.5, "snare", .74), (3.75, "snare", .6)]
            if name == "verse2" and not end:  # harder than the first time, and it leaves room for whatever answers her
                beat = [(0, "kick", .86), (1, "snare", .74), (1.5, "kick", .66), (2.5, "kick", .78), (3, "snare", .8)] if k % 2 == 0 else [(0, "kick", .86), (1, "snare", .74), (2.5, "kick", .7), (3, "snare", .78), (3.5, "kick", .6)]
                hats = [(e, "hat", .4) for e in range(4)] if k < 8 else [(e / 2, "hat_half", .46 if e % 2 == 0 else .3) for e in range(8)]
        elif name.startswith("pre"):
            j = k if name == "pre1" else k + 4
            if j < 4:  # only the feet
                beat = [(0, "kick", .8), (2, "kick", .66)] + ([(1, "snare", .4), (3, "snare", .46)] if k >= 2 else [])
            elif j < 7:
                beat = [(q, "kick", .8) for q in range(4)] + [(e / 2, "snare", .3 + .07 * (j - 4) + .025 * e) for e in range(8)]
            else:
                beat = [(0, "kick", .9), (0, "snare", .8), (.5, "snare", .7), (1, "snare", .85), (1.5, "snare", .9)]
        elif name in BIG:
            late = name == "last" and k >= 12
            beat = ROLL[k % 2] if k % 8 != 7 else ROLL[0][:4] + [(2, "snare", .7), (2.25, "snare", .5), (2.5, "tom1", .8), (3, "tom2", .8), (3.5, "floor", .9)]
            hats = [(e / 2, "hat_half", .62 if e % 2 == 0 else .44) for e in range(8)]
            extra = [(1, "clap_group", .7), (3, "clap_group", .74)] if name != "chorus1" else []
            if name == "chorus1" and 8 <= k < 11:  # everybody leans back: feet and rim, so she and the call are nearly alone
                beat, hats = [(0, "kick", .9), (1.5, "kick", .66), (2.5, "kick", .8), (1, "snare", .5), (3, "snare", .56)], [(e, "hat", .4) for e in range(4)]
            if name == "last" and k < 4:  # it comes back on the toms
                beat = [(0, "kick", .96), (0, "floor", .8), (.75, "floor", .62), (1, "snare", .9), (1.5, "floor", .74), (2, "kick", .8), (2.25, "floor", .6), (2.5, "tom2", .74), (3, "snare", .92), (3.5, "tom2", .7), (3.75, "tom1", .66)]
                hats = []
            elif name == "last" and k < 12:  # and then the ride opens it up
                hats = [(e / 2, "ride", .6 if e % 2 == 0 else .4) for e in range(8)]
            if k % 4 == 0 and not (name == "chorus1" and k == 8):
                beat = beat + [(0, "crash" if k % 8 == 0 else "crash2", .85)]
            if late:  # the needle circles tighter: the floor goes, then a roll, then nothing
                hats, extra = [], []
                beat = [[(0, "kick", .9), (0, "crash", .8), (2, "kick", .8)], [(0, "kick", .8), (2, "kick", .85)], [(q / 2, "snare", .34 + .04 * q) for q in range(8)] + [(0, "kick", .8), (2, "kick", .8)],
                        [(q / 4, "snare", .5 + .03 * q) for q in range(15)] + [(q, "kick", .85) for q in range(4)]][k - 12]
            if name == "home" and k >= 6:
                beat = ROLL[0] if k == 6 else FILL
                hats = hats if k == 6 else []
        elif name == "wind":
            beat = [(q, "kick", .5 + .1 * k) for q in ((0, 2) if k < 2 else range(3 if end else 4))] + ([(e / 4, "snare", .16 + .1 * k + .012 * e) for e in range(12 if k == 3 else 16)] if k >= 1 else [])
        t = lambda q: s.at(bar, q) + rng.normal(0, .0022)
        hits += [(t(q), w, v * rng.uniform(.95, 1.04)) for q, w, v in beat + hats]
        soft += [(t(q) + (.004 if w == "clap_group" else 0), w, v * rng.uniform(.93, 1.05)) for q, w, v in extra]
    t = s.at(s.total)
    hits += [(t, "kick", 1), (t, "snare", .9), (t, "crash", .95), (t, "crash2", .9), (t, "floor", .9)]
    hits = [(a, w, min(v, 1)) for a, w, v in hits]
    return hits, soft


NONE = lambda: np.zeros((s.N, 2), "f")


def drums():
    big = big_kit.play(beats()[0], SECONDS, seed=5)
    out = {k: big.get(k, NONE()) for k in KIT}
    out["kick"] = fx(out["kick"], bell(62, 3, 1), bell(300, -4), bell(3500, 3), comp(-18, 3, 8, 70))
    out["snare"] = fx(out["snare"], bell(200, 2), bell(5000, 3), comp(-18, 3, 6, 80))
    return out


def hands():
    small = small_kit.play(beats()[1], SECONDS, seed=6)
    return {k: small.get(k, NONE()) for k in ("clap",)}


def bass():
    rng, notes = np.random.default_rng(8), []
    add = lambda bar, q, m, long, v: notes.append((s.at(bar, q) + max(0, rng.normal(.001, .002)), m, s.long(bar, q, long), v * rng.uniform(.95, 1.04)))
    for bar in range(s.total):
        name, k = s.section(bar)
        low, n = s.chord(bar)[0], s.form[name][1]
        nxt = s.chord(bar + 1)[0]
        if name in ("drop", "turn"):
            add(bar, 0, low, 1.3, .92); add(bar, 1.5, low, .8, .78); add(bar, 2.5, low, .45, .8)
            add(bar, 3, low + 12 if k % 2 else low, .45, .84); add(bar, 3.5, nxt - 1 if nxt > low else low, .4, .7)
        elif name in BIG and not (name == "last" and k >= 12):  # eighths, straight ahead: this is what makes it run
            for e in range(8):
                m = nxt - 1 if e == 7 and nxt > low else low
                add(bar, e / 2, m, .47, (.92 if e == 0 else .86 if e in (3, 6) else .68) + (.04 if name in ("last", "home") else 0))
        elif name.startswith("verse"):
            add(bar, 0, low, 1.2, .8); add(bar, 1.5, low, .8, .66); add(bar, 2.5, low, 1.3, .72)
        elif name.startswith("pre"):
            k = k if name == "pre1" else k + 4
            if k < 4:
                add(bar, 0, low, 3.6, .72)
            elif k < 7:
                [add(bar, e / 2, low, .42, .62 + .03 * e) for e in range(8)]
            else:
                [add(bar, e / 2, low, .42, .84) for e in range(4)]
        elif name == "last":
            add(bar, 0, low, 3.7, .85) if k < 14 else [add(bar, e / 2, low, .42, .7 + .03 * e) for e in range(8 if k < 15 else 7)]
        elif name == "wind" and k >= 2:
            [add(bar, e / 2, 41, .42, .5 + .04 * e + .1 * (k - 2)) for e in range(8 if k == 2 else 6)]
    notes.append((s.at(s.total), 34, 2.2, 1))
    y = instruments.play("bass_electric", notes, SECONDS, seed=2)
    loud = np.zeros(len(y), "f")  # in the big sections it goes through a small amp turned right up
    for name in ("drop", "turn", *BIG):
        b, n = s.form[name]
        loud[round(s.at(b) * SR) - 400: round(s.at(b + n) * SR) + (2 * SR if name == "home" else 0)] = 1
    dirt = band(np.tanh(9 * y / (np.abs(y).max() + 1e-9)), 180, 2600) * loud[:, None]
    dirt *= .55 * np.sqrt((y ** 2).mean()) / (np.sqrt((dirt ** 2).mean()) + 1e-9)
    return fx(y + dirt, bell(90, 2), bell(280, -3), bell(1400, 3), comp(-20, 4, 9, 80))


def marimba():
    rng, notes = np.random.default_rng(12), []
    add = lambda bar, q, m, v, long=.5: notes.append((s.at(bar, q) + rng.normal(0, .003), m, s.long(bar, q, long), v * rng.uniform(.9, 1.06)))
    for bar in range(s.total):
        name, k = s.section(bar)
        low, mid = s.chord(bar)
        if name.startswith("verse"):  # threes across the fours, the last two notes turning with the chord
            if name == "verse1" and k < 2 or name == "verse2" and k < 8:
                continue
            hand = [mid[0], mid[2], mid[1], mid[3], mid[2], mid[1], mid[3], mid[2]] if k % 2 == 0 else [mid[0], mid[2], mid[1], mid[3], mid[1], mid[2], mid[3] + 0, mid[1]]
            for e, m in enumerate(hand):
                add(bar, e / 2, m, .66 if e % 3 == 0 else .4)
        elif name in ("chorus1", "chorus2", "last") and not (name == "last" and k >= 12):
            if k % 4 >= 2:  # low and rolling, once the call has been
                for e, m in enumerate([mid[0], mid[2], mid[1], mid[0], mid[2], mid[1], mid[3], mid[2]]):
                    add(bar, e / 2, m, .62 if e % 3 == 0 else .42)
        elif name == "pre1" and 4 <= k < 7 or name == "pre2" and k < 3:
            for e in range(8):
                add(bar, e / 2, mid[e % 2 + 1], .3 + .03 * e + .05 * (k % 4))
        elif name == "spring" and 6 <= k:
            for q, j in ((0, 0), (1.5, 1), (3, 2)):
                add(bar, q, mid[j] + (12 if k % 2 else 0), .34 if k < 10 else .28, 1)
        elif name == "home":
            for e, m in enumerate([mid[0], mid[2], mid[3], mid[1], mid[2], mid[3], mid[2], mid[3]]):
                add(bar, e / 2, m, .6 if e % 3 == 0 else .44)
    for j, m in enumerate((58, 65, 70, 74, 82)):
        notes.append((s.at(s.total) + .004 * j, m, 1.5, .8))
    return fx(instruments.play("marimba", notes, SECONDS, seed=3), bell(350, -2), shelf(4000, 3))


def piano():
    rng, notes = np.random.default_rng(3), []

    def chord(bar, q, long, v, mid, low=None):
        for j, m in enumerate(([low] if low else []) + list(mid)):
            notes.append((s.at(bar, q) + .003 * j + rng.normal(0, .003), m, s.long(bar, q, long), v * rng.uniform(.92, 1.05)))
    for bar in range(s.total):
        name, k = s.section(bar)
        low, mid = s.chord(bar)
        if name == "chorus1" and 8 <= k < 12:  # a clearing in the middle of the chorus
            continue
        if name in BIG and not (name == "last" and k >= 12):
            up = [m + 12 for m in mid] if name in ("last", "home") else mid
            chord(bar, 0, 3.8, .7, [*up, up[0] + 12], low + 12 if low + 12 < 58 else low)
        elif name == "last" and k >= 12:
            [chord(bar, e / 2, .4, .4 + .03 * e + .08 * (k - 12), mid) for e in range(8 if k < 15 else 7)]
        elif name.startswith("pre"):
            k = k if name == "pre1" else k + 4
            if k < 4:
                chord(bar, 0, 3.8, .46, mid, low)
            else:
                chord(bar, 0, 1.9 if k < 7 else 1.8, .54, mid, low); chord(bar, 2, 1.9, .5, mid) if k < 7 else None
        elif name == "spring" and k >= 6:
            chord(bar, 0, 3.9, .34, mid, low if k < 10 else None)
    chord(s.total, 0, 5, .85, [58, 62, 65, 70, 74], 46)
    return fx(instruments.play("piano_upright", notes, SECONDS, seed=1), bell(300, -3), bell(2600, 2))


def wash():
    """Two people strumming long chords through amplifiers that are nearly too loud: slow hands over fast drums. In the second verse only a few muted strokes."""
    out = []
    for who in (0, 1):
        rng, big, small = np.random.default_rng(21 + who), [], []
        for bar in range(s.total):
            name, k = s.section(bar)
            mid = sorted(s.chord(bar)[1])
            notes = [mid[0] - 12, *mid] if who else [*mid, mid[1] + 12]
            hit = lambda to, q, v, d, palm=0.0, down=True: to.append((s.at(bar, q) + rng.normal(0, .004), notes, v * rng.uniform(.94, 1.05), s.long(bar, q, d), palm, down))
            if name in BIG and not (name == "last" and (k >= 12 or k < 6)) and not (name == "chorus1" and 8 <= k < 12):
                hit(big, 0, .8, 1.5); hit(big, 1.5, .6, 1.5, 0, False); hit(big, 3, .68, 1)  # the record's own three, three, two, left ringing
            elif name.startswith("pre") and (k >= 4 or name == "pre2") and k < s.form[name][1] - 1:
                [hit(small, e / 2, .36 + .04 * e, .4, .6) for e in range(8)]
            elif name == "verse2" and not who:
                hit(small, 1, .5, .3, .5); hit(small, 3, .5, .3, .5)
        big.append((s.at(s.total), [58, 62, 65, 70] if who else [46, 53, 58, 65], .85, 5, 0, True))
        y = electric.amp(electric.strings(big, s.N, 33 + who, who="wash"), 11, "brit", tight=140, push=4, bite=.2, seed=1 + who) + .7 * electric.amp(electric.strings(small, s.N, 43 + who, who="wash"), 7, "chime", tight=190, push=3, bite=.4, seed=3 + who)
        out.append(y)
    n = min(len(out[0]), len(out[1]))
    y = np.stack([out[0][:n] + .25 * out[1][:n], out[1][:n] + .25 * out[0][:n]], 1).astype("f")
    return y + .35 * room(band(y, 250, 5000), 1.6, .8, 4500)[: len(y)]


def chop():
    """The hook without words: short bright chords on three, three, two. Only where nobody sings."""
    rng, one = np.random.default_rng(21), []
    for bar in range(s.total):
        name, k = s.section(bar)
        if name not in ("drop", "turn"):
            continue
        mid = s.chord(bar)[1]
        top = sorted([*mid[1:], mid[0] + 12])
        for e in range(8):
            on = e in (0, 3, 6)
            one.append((s.at(bar, e / 2) + rng.normal(0, .003), top, (.82 if on else .46) * rng.uniform(.94, 1.05), s.long(bar, e / 2, .6 if on else .46), 0 if on else .55, e % 2 == 0))
    return both(electric.amp(electric.strings(one, s.N, 33, who="chop"), 14, "brit", tight=150, push=5, bite=.3, seed=1))


def bed():
    """The evening itself: a few strings, bowed long and quiet, so there is a floor under everything that stops."""
    rng, notes = np.random.default_rng(9), []
    for bar in range(s.total):
        name, k = s.section(bar)
        low, mid = s.chord(bar)
        if name == "open":  # low and warm under the record from its first bar, and leaning harder every bar it is stuck
            for j, m in enumerate([41, 48, 53, 60, 63][: 3 if k < 3 else 5] if k >= 2 else []):
                notes.append((s.at(bar) - (.25 if k == 2 else .05), m, s.U * 4.3, .3 + .07 * (k - 2)))
            continue
        if name == "wind":
            continue
        up = 12 if name in ("chorus2", "last", "home") else 0
        a, z = s.at(bar), s.at(bar + 1)
        hers = [p for _, row in TUNE for t, p, d, *_ in row if d > .25 and t < z and t + d > a]
        for j, m in enumerate([mid[0], mid[2], mid[3] + up]):
            free = [q for q in (m, *(next(q for q in range(m, m - 12, -1) if q % 12 == (low + d) % 12) for d in (0, 7))) if not any((q - p) % 12 in (1, 11) for p in hers)]
            if not free:  # out of the way of what she holds: another note of the chord, or none
                continue
            m = free[0]
            notes.append((s.at(bar) - .05 + .01 * j, m, s.U * 4.25, (.42 + .05 * j) * rng.uniform(.92, 1.05)))
    for m in (46, 58, 65, 74):
        notes.append((s.at(s.total), m, 4.5, .5))
    return fx(instruments.play("strings", notes, SECONDS, seed=4), bell(300, -3), shelf(5000, -2))


def runner():
    """The other one runs along the top, from the second chorus: small quick figures in the holes she leaves."""
    rng, one = np.random.default_rng(22), []
    run = {"Eb": [79, 75, 72, 75, 79, 75, 72, 70], "F": [77, 72, 69, 72, 77, 75, 72, 69], "G": [79, 75, 72, 75, 79, 82, 79, 75], "A": [81, 77, 72, 77, 81, 77, 72, 69], "Bb": [82, 77, 74, 77, 82, 77, 74, 70]}
    for bar in range(s.total):
        name, k = s.section(bar)
        if name in ("chorus2", "last", "home") and not (name == "last" and k >= 12) or name == "turn":
            for e, m in enumerate(run[s.bars[bar]]):
                if name != "home" and k % 4 >= 2 and e < 7 and name != "turn":  # she is singing here: only the last push
                    continue
                one.append((s.at(bar, e / 2) + rng.normal(0, .003), [m], (.74 if e % 3 == 0 else .5) * rng.uniform(.93, 1.05), s.long(bar, e / 2, .6), .12, e % 2 == 0))
    return both(electric.amp(electric.strings(one, s.N, 32, who="runner"), 7, "chime", tight=250, push=2, bite=.4, seed=2))


PLAYERS = dict(drums=drums, hands=hands, bass=bass, marimba=marimba, piano=piano, wash=wash, chop=chop, bed=bed, runner=runner)
