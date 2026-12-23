"""Who carries the tune, until Josh sings it: instruments heard as one person, saying the words on the page and not only the notes.

She is in the water, talking up at somebody on a dock. It is one pedal steel all through. Talking (verses and the bridge) it is close and played with the thumb. Calling (choruses) it is
picked, over everybody. "A definite singer", a listener said of the calling; three polite players sharing the verse were nobody.
All of it is one stem, lead, on the voice bus: without it there is a hole the size of one voice, and nobody in the band has her line."""
import numpy as np

from soundings import SR, instruments
from soundings.sound import band, bell, comp, db, fx, put, room, shelf, trim
from . import water
from .score import SCORE as s, SHEET as page, TUNE

T = (s.N + .25) / SR


def words(*sections):
    """[breath] of [(seconds, midi, seconds long, word, leaned on)], the marks taken off."""
    late = lambda k: .012 if k[0] in "vd" else .003
    return [[(t + late(k), p, d, w.strip("^!<_=/").lower(), bool(lean)) for t, p, d, w, lean, *_ in r] for k, r in TUNE if k in sections]


def keys(rows, down=0, seed=6, ring=.0, hard=.62):
    """A felt piano: the front of every word, and it doesn't hold what it can't hold."""
    rng, notes = np.random.default_rng(seed), []
    for r in rows:
        for t, p, d, w, lean in r:
            notes.append((t - .004, p + down, d + ring + (.25 if d > .5 else .02), (hard if lean else hard * rng.uniform(.62, .74))))
    return instruments.play("piano_felt", notes, T, seed, who="lead piano")


def steel(rows, up=0, seed=12):
    """Every word is picked where it is. Only the last "August" is reached for: the pedal pulls it up out of "still". A listener called the same bend in every chorus a mannerism."""
    notes, rng = [], np.random.default_rng(seed)
    for r in rows:
        for j, (t, p, d, w, lean) in enumerate(r):
            pulled = w == "au" and t > s.at(s.S("c3")) or w.startswith("~") and j and abs(p - r[j - 1][1]) <= 3
            notes.append((t, p + up, d + (.03 if j + 1 < len(r) else .25), (rng.uniform(.78, .92) if lean and d > .5 else rng.uniform(.55, .7) if lean else rng.uniform(.4, .5)), *(("pull",) if pulled else ())))
    return instruments.play("pedal_steel", notes, T, seed, rock=.1, slow=.2, hide=.45, bright=.65, wet=.3, far=.12)


def loud(y, vol):
    a = np.abs(y).max(1) > .02 * np.abs(y).max()
    return y * np.float32(db(vol) / (y[a].std() + 1e-9))


def only(y, rows):
    """Nothing at all between her lines: a recording's own hiss would be turned up with them."""
    g = np.zeros(s.N // 480 + 2, "f")
    at = np.arange(len(g)) * .01
    for r in rows:
        g = np.maximum(g, np.interp(at, [r[0][0] - .12, r[0][0] - .06, r[-1][0] + r[-1][2] + .5, r[-1][0] + r[-1][2] + 1.3], [0, 1, 1, 0]))
    return y * np.interp(np.arange(s.N) / 480, np.arange(len(g)), g).astype("f")[:, None]


def means(rows, small=-4.5):
    """What the line is about stands out and the words round it nearly disappear: a listener heard every note as important as the last."""
    t, g = np.arange(s.N // 240 + 2) / 200, np.zeros(s.N // 240 + 2)
    for r in rows:
        big = max((j for j, q in enumerate(r) if q[4]), key=lambda j: r[j][2] + .05 * r[j][1], default=0)
        for j, (at, p, d, w, lean) in enumerate(r):
            g[(t >= at - .02) & (t < (r[j + 1][0] - .02 if j + 1 < len(r) else at + d + .8))] = 2.5 if j == big else 0 if lean else small
    k = np.hanning(9)
    return db(np.interp(np.arange(s.N) / SR, t, np.convolve(g, k / k.sum(), "same"))).astype("f")[:, None]


def near(y, wide=.35):
    """A piano as wide as a person."""
    m = y.mean(1, keepdims=True)
    return m + wide * (y - m)


def told_close(rows, seed=15):
    """Somebody telling one other person something. She leans on one word of a line and hurries the little ones after it; a word that ends on a t is over, an open one rings; the end of the line dies away."""
    rng, notes = np.random.default_rng(seed), []
    for r in rows:
        at = [q[0] for q in r]
        big = max((j for j, q in enumerate(r) if q[4]), key=lambda j: r[j][2] + .05 * r[j][1], default=0)  # what the line is about
        for j in range(1, len(r)):
            near = min(r[j - 1][2], r[j][2])
            at[j] += min(.07 if j == big else .05, .24 * near) * (rng.uniform(.35, 1) if r[j][4] else -rng.uniform(.1, .7))
        for j, (t, (_, p, d, w, lean)) in enumerate(zip(at, r)):
            end = at[j + 1] if j + 1 < len(r) else t + d
            over = w[-1] in "tkpd" and w != "and"
            hold = (end - t) * (.85 if over else 1.0) + (.35 if j + 1 == len(r) and not over else .03)
            hard = .9 if j == big else rng.uniform(.46, .6) if lean else rng.uniform(.14, .3)
            slid = j == 2 and not lean and r is rows[2]  # once, early, where the breath is seen
            notes.append((t, p, hold, hard, slid))
    return instruments.play("pedal_steel", [(*n[:4], *(("pull",) if n[4] else ())) for n in notes], T, seed, rock=.07, slow=.2, hide=.6, bright=.5, wet=.18, far=.06)


def lead():
    """One player all through: close, with the thumb, when she talks; with the pick, over everybody, when she calls."""
    talk, call = words("v1", "v2", "down"), words("c1", "c2", "c3")
    y = loud(only(near(told_close(talk), .25), talk), -21)
    y += loud(near(only(keys(talk, 0, 6, hard=.45), talk)), -32)
    c = loud(near(steel(call)), -20) + loud(near(only(keys(call, 0, 6, hard=.5), call)), -29)
    y += only(c, call)
    y = fx(y * means(talk) * means(call, -1.5), comp(-14, 2, 12, 140))
    return y + .08 * room(band(y, 200, 5000), .5, .5, 4500)


def answers():
    """What comes back when the line lets go: the others, from under the water, on a piano and bells. It belongs to the band and never has her notes."""
    notes = [(t + .02, p, d + .4, .6 if lean else .48) for r in page.sings("all") for t, p, d, w, lean, *_ in r]
    y = instruments.play("piano_felt", notes, T, 4) + .8 * instruments.play("vibraphone", [(t, p + 12, d, v * .7) for t, p, d, v in notes], T, 5)
    return water.under(y.astype("f"), .25)


PLAYERS = dict(lead=lead, answers=answers)
