"""Who carries the tune, until Josh sings it: instruments heard as one person, saying the words on the page and not only the notes.

She is in the water, talking up at somebody on a dock. It is one pedal steel all through. Talking (verses and the bridge) it is close and played with the thumb. Calling (choruses) it is
picked, over everybody, with a cello coming up under the long ones. "A definite singer", a listener said of the calling; three polite players sharing the verse were nobody.
All of it is one stem, lead, on the voice bus: without it there is a hole the size of one voice, and nobody in the band has her line."""
import numpy as np

from soundings import SR, instruments, ledger
from soundings.instruments.bowed import bow_take
from soundings.sound import band, bell, comp, db, fx, put, render_voice, room, shelf, silence, trim
from . import water
from .score import SCORE as s, SHEET as page, TUNE

T, STEP = s.N / SR, 48
HARD, SOFT = "bcdgkpqt", "aeiouhwylrmn"  # how a word begins: stopped, or not stopped at all


def words(*sections):
    """[breath] of [(seconds, midi, seconds long, word, leaned on)], the marks taken off."""
    late = lambda k: .012 if k[0] in "vd" else .003
    return [[(t + late(k), p, d, w.strip("^!<_=/").lower(), bool(lean)) for t, p, d, w, lean, *_ in r] for k, r in TUNE if k in sections]


def shut(w):
    """How far the sound stops before this word, 0 to 1."""
    return 0 if w.startswith("~") else .9 if w[0] in HARD else .3 if w[0] in SOFT else .65


def bow(rows, down=0, seed=3, dip=1.0, cutting=True, top=5200, tone=True):
    """One cello. The hand slides only inside a word; a new word is a new bit of bow, stopped before a hard letter and hardly at all before a soft one, bitten where the word is leaned on. Little words are a shade of the
    big ones. It shakes late, a little, on long notes, and lets go of a line the way a person does, by running out."""
    rng, out = np.random.default_rng(seed), silence(s.N)
    for r in rows:
        a, z = r[0][0] - .06, r[-1][0] + r[-1][2] + .16
        n = round((z - a) * SR)
        t = np.arange(0, n + 2 * STEP, STEP) / SR + a
        mean = np.average([p + down for _, p, *_ in r])
        base = min((43, 47, 50, 53, 57, 60, 64, 67), key=lambda b: abs(mean - b))
        raw, sr = bow_take(base)
        pitch, gain = np.full(len(t), r[0][1] + down, float), np.zeros(len(t))
        for j, (at, p, d, w, lean) in enumerate(r):
            if j:
                was = r[j - 1][1]
                run = (.10 if w.startswith("~") else .045) + .004 * abs(p - was)
                pitch += (p - was) * (.5 - .5 * np.cos(np.pi * np.clip((t - at + run * .7) / run, 0, 1)))
            end = r[j + 1][0] if j + 1 < len(r) else at + d
            u = np.clip((t - at) / max(end - at, .05), 0, 1)
            high = (1 if lean else rng.uniform(.5, .66)) * (.86 + .14 * min(1, d))
            path = np.interp(u, (0, .12, .4, 1), (.95, 1.05, 1, .74)) if d > .5 else np.interp(u, (0, .3, 1), (1, 1, .82))
            on = (t >= at - .02) & (t < end - .02)
            gain[on] = (high * path)[on]
            if d > .75:
                shake = np.clip((t - at - .45) / .5, 0, 1) * np.clip((end - t) / .2, 0, 1) * (t < end)
                pitch += .1 * shake * np.sin(2 * np.pi * rng.uniform(4.6, 5.3) * (t - at))
            pitch += rng.normal(0, .03) * ((t >= at) & (t < end))
        k = np.hanning(25)
        gain = np.convolve(gain, k / k.sum(), "same")
        for j, (at, p, d, w, lean) in enumerate(r):
            if j:
                gain *= 1 - dip * shut(w) * np.exp(-((t - at + .022) / (.02 if lean else .014)) ** 2)
        last = r[-1][0] + r[-1][2]
        gain *= np.clip((t - a) / .05, 0, 1) * np.interp(t, (last - .3 * min(1, r[-1][2]), last, last + .15), (1, .5, 0))
        # a different bit of the bow for every word, and the bite of a real beginning for the ones that are leaned on
        rate, src, notes = 2 ** ((pitch - base) / 12) * sr / SR, np.zeros(0, "f"), []
        need = np.concatenate([[0], np.cumsum(rate[:-1]) * STEP])
        total = int(need[-1]) + 9600
        cuts = [0] + ([int(np.interp(at - .02, t, need)) for at, *_ in r[1:]] if cutting else []) + [total]
        src, f = np.zeros(total + 4800, "f"), round(.018 * sr)
        for j, (i, e) in enumerate(zip(cuts, cuts[1:])):
            begin = round((rng.uniform(.03, .07) if r[j][4] else rng.uniform(.35, 1.2)) * sr)
            piece = raw[begin:]
            while len(piece) < e - i + 2 * f:
                g = round(.35 * sr)
                m = np.linspace(0, 1, g, dtype="f")
                body = raw[round(.4 * sr):]
                piece = np.concatenate([piece[:-g], piece[-g:] * (1 - m) + body[:g] * m, body[g:]])
            piece = trim(piece[: e - i + f].copy(), f / sr if j else .002, f / sr) if sr == SR else piece[: e - i + f] * np.minimum(1, np.minimum(np.arange(e - i + f), np.arange(e - i + f)[::-1]) / f).astype("f")
            src[i: i + len(piece)] += piece.astype("f")[: len(src) - i]
        y = render_voice(src, np.stack([rate, gain], 1).astype("f"), STEP, n)
        y = band(np.stack([y, y], 1), 62, top)
        y /= np.sqrt((y ** 2).sum() / max(1, (gain > .3).sum() * STEP * 2)) + 1e-9
        put(out, y.astype("f"), a, -20)
        for at, p, d, *_ in r:
            ledger.note("lead cello", at, p + down, d)
    return out if not tone else fx(out, bell(220, -2.5, .8), bell(900, 1.5, .8), shelf(2500, 1.5))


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
            notes.append((t, p + up, d + (.03 if j + 1 < len(r) else .25), (rng.uniform(.78, .92) if lean and d > .5 else rng.uniform(.55, .7) if lean else rng.uniform(.28, .42)), *(("pull",) if pulled else ())))
    return instruments.play("pedal_steel", notes, T, seed, rock=.1, slow=.2, hide=.45, bright=.65, wet=.3, far=.12)


def loud(y, vol):
    a = np.abs(y).max(1) > .02 * np.abs(y).max()
    return y * np.float32(db(vol) / (y[a].std() + 1e-9))


def blooms(rows, least=.42):
    """Only the words that are held, each growing out of the note that was struck."""
    return [[(t + .06, p, d - .04, "ah", True)] for r in rows for t, p, d, w, _ in r if d > least]


def only(y, rows):
    """Nothing at all between her lines: a recording's own hiss would be turned up with them."""
    g = np.zeros(s.N // 480 + 2, "f")
    at = np.arange(len(g)) * .01
    for r in rows:
        g = np.maximum(g, np.interp(at, [r[0][0] - .12, r[0][0] - .06, r[-1][0] + r[-1][2] + .5, r[-1][0] + r[-1][2] + 1.3], [0, 1, 1, 0]))
    return y * np.interp(np.arange(s.N) / 480, np.arange(len(g)), g).astype("f")[:, None]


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
    c = loud(near(steel(call)), -20) + loud(near(only(keys(call, 0, 6, hard=.5), call)), -29) + loud(bow(blooms(call, .7), -12, 8, top=9000), -30)
    y += only(c, call)
    y = fx(y, comp(-22, 2, 12, 140))
    return y + .08 * room(band(y, 200, 5000), .5, .5, 4500)


def answers():
    """What comes back when the line lets go: the others, from under the water, on a piano and bells. It belongs to the band and never has her notes."""
    notes = [(t + .02, p, d + .4, .6 if lean else .48) for r in page.sings("all") for t, p, d, w, lean, *_ in r]
    y = instruments.play("piano_felt", notes, T, 4) + .8 * instruments.play("vibraphone", [(t, p + 12, d, v * .7) for t, p, d, v in notes], T, 5)
    return water.under(y.astype("f"), .25)


PLAYERS = dict(lead=lead, answers=answers)
