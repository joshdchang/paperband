"""The old records, the talking machine, and the street outside.

loop     the marimba record of 1923, stuck. It opens as it would sound across a room, and by the drop it is as wide as the song
brass    the same tune by a brass band in 1914, stuck in the same place, from the turn on
said     the talking machine of 1906, three times
tick     the needle jumping back, once a bar
crank    a 1916 Victrola being wound: the start, and the climb out of the bridge
yard     a sprinkler for a hi-hat, a ball for a kick, a skipping rope for a clap
kids     children playing, before, in the middle and at the end
porch    feet up the steps, the screen door"""
import numpy as np
from scipy.signal import butter, sosfilt

from soundings.world.field import found
from soundings import SR
from soundings.sound import band, bell, comp, fx, put, room, shelf, silence, trim
from .samples import cut, edge, horn, record, slices, stuck, through, words
from .score import SCORE

s, N = SCORE, SCORE.N
S, at = s.S, s.at
BIG = ("chorus1", "chorus2", "last")
GROOVE = .012


def wide(y, late=.011):
    """One old channel made wide: a copy a few ms later on the other side, only above the tune's own body."""
    m = y.mean(1)
    hi = sosfilt(butter(1, 700, fs=SR, btype="highpass", output="sos"), m).astype("f")
    d = np.pad(hi, (round(late * SR), 0))[: len(hi)]
    return np.stack([m + .55 * d, m - .55 * d], 1).astype("f")


def raw(a, z):
    """The record alone, running on by itself. v9 used the transfer before it was cleaned, surface and all; only the cleaned one is in the banks."""
    return record("mar")[round(a * SR): round(z * SR)].copy()


def chop(out, bar, key, gain=0.0):
    """The stuck bar as fingers on a sampler would play it: the start of the shimmer three times, a dotted eighth apart, then the three notes."""
    who = key[0]
    a = slices(key)[0][1]
    for q in (0, .75, 1.5):
        put(out, cut(who, a, a + .4, s.long(bar, q, .62), fade=.03), at(bar, q), gain - (0 if q == 0 else 1.5))
    stuck(out, s, bar, key, first=2.5, shift=2.5, gain=gain)


def loop():
    small, full, out = silence(N), silence(N), silence(N)
    # the needle goes down, the record plays its own last two bars of introduction, and the tune starts
    g = edge("mar", 10.63)
    x = raw(g - 3.06, g + 1.45)
    k = round(.03 * SR)
    x[:k] *= np.linspace(0, 1, k, dtype="f")
    x[-600:] *= np.linspace(1, 0, 600, dtype="f")
    put(small, x, at(2) - 3.06)
    for bar in range(3, 6):  # stuck
        stuck(small, s, bar, ("mar", 0))
    for bar in range(s.total):
        name, k = s.section(bar)
        if name in BIG and not (name == "last" and k >= 12):  # chopped by hand: three stabs of the shimmer, then the three notes
            key = ("mar", (k // 8) % 2)
            if k % 4 < 2:
                chop(full, bar, key)
            elif k % 4 == 3:  # it answers the end of her line
                stuck(full, s, bar, key, first=2.5, shift=2.5, gain=-2)
        elif name in ("drop", "turn"):
            key = ("mar", 0 if name == "drop" else 1)
            if k % 4 < 3:
                stuck(full, s, bar, key)
            else:  # the sampler's own trick: the tail of the bar, twice
                stuck(full, s, bar, key, first=2.5, shift=.5)
                stuck(full, s, bar, key, first=2.5, shift=2.5)
        elif name.startswith("verse") and k % 4 == 3:  # it interrupts her at the end of every second line
            stuck(full, s, bar, ("mar", 1), first=2.5, shift=2.5, gain=-2)
        elif name == "last" and k >= 12:  # tighter and tighter
            key = ("mar", 0)
            if k < 14:
                stuck(full, s, bar, key)
            elif k == 14:
                stuck(full, s, bar, key, first=2.5, shift=.5); stuck(full, s, bar, key, first=2.5, shift=2.5)
            else:
                for q in range(4):
                    stuck(full, s, bar, key, first=3, shift=q)
    # across the room, coming nearer, and then not a record any more
    n = round(at(6) * SR)
    small = small[:n + SR]
    near = np.clip((np.arange(len(small)) / SR - at(3)) / (at(6) - at(3)), 0, 1).astype("f")[:, None] ** 1.5
    far = horn(small)
    out[: len(small)] += 1.5 * far * (1 - .75 * near) + .12 * room(far, .9, .5, 3000)[: len(small)] * (1 - near) + small * near * .8
    # the spring runs down: the same bar, slower and lower until it stops
    y = silence(4 * SR)
    for i in range(3):
        for q, a, z, q2 in slices(("mar", 1)):
            put(y, cut("mar", a, z, (q2 - q) * s.U), (i * 4 + q) * s.U)
    t = np.arange(round(3.1 * SR)) / SR
    speed = np.clip(1 - (t / 3.05) ** 1.35, 0, 1)
    i = np.cumsum(speed)
    down = np.stack([np.interp(i, np.arange(len(y)), c) for c in y.T], 1).astype("f") * (speed[:, None] ** .3).astype("f")
    put(full, down, at(S("spring")))
    # and is wound up again: from nothing to full speed in three bars and three beats
    long = at(S("wind", 3), 2.9) - at(S("wind"), 0)
    y = silence(8 * SR)
    for i in range(5):
        for q, a, z, q2 in slices(("mar", 0)):
            put(y, cut("mar", a, z, (q2 - q) * s.U), (i * 4 + q) * s.U)
    t = np.arange(round(long * SR)) / SR
    i = np.cumsum(.42 + .58 * (t / long) ** 1.2)
    up = np.stack([np.interp(i, np.arange(len(y)), c) for c in y.T], 1).astype("f")
    put(full, up * np.linspace(.25, .95, len(up), dtype="f")[:, None], at(S("wind")))
    # the needle lets go
    through(full, s, S("home"), "mar", 12.16, 8)
    return out + wide(fx(full, bell(900, -2, 1), bell(2600, 4, 1), shelf(3500, 3), comp(-22, 2.5, 8, 90)))


def brass():
    out = silence(N)
    for bar in range(s.total):
        name, k = s.section(bar)
        if name in ("chorus2", "last") and k % 4 < 2 and not (name == "chorus2" and k < 4) and not (name == "last" and k >= 12):
            chop(out, bar, ("vic", (k // 4) % 2))
        elif name == "last" and k % 4 == 3 and k < 12:  # the last time round the band can't wait for her to finish
            stuck(out, s, bar, ("vic", 0), first=2.5, shift=.5); stuck(out, s, bar, ("vic", 1), first=2.5, shift=2.5)
        elif name == "last" and k >= 14:
            for q in ((.5, 2.5) if k == 14 else range(4)):
                stuck(out, s, bar, ("vic", 0), first=2.5 if k == 14 else 3, shift=q)
    through(out, s, S("home"), "vic", 28.43, 8, 1.54 / 4)
    y = fx(out, bell(700, -2, 1), bell(2400, 3, 1), shelf(3500, 4), comp(-22, 2.5, 10, 100))
    return wide(y, .017)


def said():
    out = silence(N)
    near = lambda a, z: fx(np.repeat(words(a, z)[:, None], 2, 1), bell(500, -3), bell(2000, 5, .9), bell(3400, 3), comp(-26, 5, 3, 90))
    lay = lambda y, t, up=0: put(out, y * (.1 / (np.sqrt((y ** 2).mean()) + 1e-9)), t, up)
    lay(near(28.32, 32.5), at(6) - 4.3)  # "or waken in the aged heart soft memories of youthful | days": the band has gone when he gets to the last word
    lay(near(71.55, 74.72), at(S("turn"), 1.5), 4)  # "I never get tired, and you will never tire of me"
    lay(near(96.72, 103.42), at(S("spring", 2)) - .2)  # "I can enable you to always hear the voices of your loved ones, even though they are far away"
    return out


def tick():
    """The needle jumping back: a real tick from the run-out of a 78, on the first beat of every stuck bar and in the last groove of all."""
    out = silence(N)
    x = found("18627", 0, 60).mean(1)
    h = np.abs(sosfilt(butter(2, 2500, fs=SR, btype="highpass", output="sos"), x))
    where = [int(i) for i in np.argsort(-h[SR: -SR])[:4000] + SR]
    best = []
    for i in where:
        if all(abs(i - j) > SR // 3 for j in best):
            best.append(i)
        if len(best) == 6:
            break
    ticks = [trim(np.repeat(x[i - 200: i + 2600, None], 2, 1).astype("f"), .001, .03) for i in best]
    ticks = [y * (.35 / np.abs(y).max()) for y in ticks]
    for bar in [*range(3, 6), *range(S("last", 12), S("last", 14))]:
        put(out, ticks[bar % 6], at(bar) - .004, 0 if bar < 6 else -5)
        put(out, ticks[(bar + 3) % 6], at(bar, 2) - .004, -6 if bar < 6 else -9)
    end = at(s.total)
    # The last groove goes round under the feet and the door, and runs down with them. Ticks on their own in silence sounded like a playback fault.
    long = round(6.2 * SR)
    groove = np.repeat(x[SR: SR + long, None], 2, 1).astype("f")
    put(out, trim(groove * (GROOVE / groove.std()) * np.linspace(1, .25, long, dtype="f")[:, None], .5, 2.2), end)
    for i in range(5):
        put(out, ticks[i % 6], end + s.U * (4 + 2 * i), -10 - 1.5 * i)
    return out


def crank():
    out = silence(N)
    x = found("350320", 0, 28)
    put(out, trim(x[round(3.45 * SR): round(5.32 * SR)], .03, .12), .02, 2)  # wound, and let go
    long = at(S("wind", 3), 3) - at(S("wind"))
    y = trim(x[round(8.4 * SR): round((8.4 + 3.55) * SR)], .05, .05)
    y = np.concatenate([y, trim(x[round(5.9 * SR): round(9.4 * SR)], .02, .05)])
    i = np.cumsum(.8 + .55 * (np.arange(round(long * SR)) / (long * SR)))
    i = i[i < len(y) - 2]
    up = np.stack([np.interp(i, np.arange(len(y)), c) for c in y.T], 1).astype("f")
    put(out, trim(up * np.linspace(.7, 1.1, len(up), dtype="f")[:, None], .05, .02), at(S("wind")) - .05, -7)
    return fx(out, comp(-24, 3, 4, 80), shelf(6000, -3))


def yard():
    sprinkler, ball, rope = silence(N), silence(N), silence(N)
    x = found("675573", 0, 20)
    clicks = [.049, .218, .384, .554, .735, .919, 1.106, 1.291, 1.477, 1.659, 1.842, 2.023, 2.206]
    clicks = [x[round((t - .006) * SR): round((t + .165) * SR)] for t in clicks]
    clicks = [trim(y * (.09 / y.std()) * .12, .002, .04) for y in clicks]
    b = found("393657", 0, 18)
    ball_ = [trim(b[round((t - .003) * SR): round((t + .3) * SR)], .001, .12) for t in (2.444, 5.437, 7.396, 9.495, 11.091, 13.212, 15.162)]
    r = found("616862", 0, 12)
    rope_ = [trim(r[round((t - .012) * SR): round((t + .13) * SR)], .003, .05) for t in (2.035, 3.003, 4.001, 5.009, 2.493, 3.503)]
    rope_ = [y * (.3 / np.abs(y).max()) for y in rope_]
    rng = np.random.default_rng(6)
    for bar in range(s.total):
        name, k = s.section(bar)
        on = name.startswith("verse") or name == "pre1" and k < 4
        if not on:
            continue
        if not (name == "verse2" and k < 8):
            for e in range(8):
                c = clicks[(bar * 8 + e) % len(clicks)]
                put(sprinkler, c, at(bar, e / 2) - .006, (0 if e % 2 == 0 else -3) + rng.normal(0, .8), .35)
        if name.startswith("verse") and not (name == "verse2" and k in (4, 5)):
            for q in (0, 2.5) if k % 2 == 0 else (0, .5, 2.5):
                y = ball_[int(rng.integers(len(ball_)))]
                put(ball, y * (.5 / np.abs(y).max()), at(bar, q) - .003, 0 if q == 0 else -4, -.2)
            for q in (1, 3):
                put(rope, rope_[int(rng.integers(len(rope_)))], at(bar, q) - .012, rng.normal(0, .6), -.35)
    v = S("verse2")
    # Two of her lines are answered, from far enough down the street that it is a place and not a joke. (A bicycle bell and a hiss close up were children's television.)
    away = silence(N)
    q, gap = 19.5, 1.0  # "the trees ate our ball": it bounces off down the road
    for j in range(9):
        y = ball_[j % len(ball_)]
        put(away, y * (.5 / np.abs(y).max()), at(v, q) - .003, -1.6 * j, .1 + .07 * j)
        q, gap = q + gap, gap * .72
    g, c = found("399449", 0, 3), found("788015", 0, 3)  # "and the gate says good-night": it swings, and the latch drops
    y = trim(g[: round(.62 * SR)], .01, .08)
    put(away, y * (.2 / np.abs(y).max()), at(v, 27.75), 0, .25)
    y = trim(g[round(.78 * SR): round(1.36 * SR)], .02, .08)
    put(away, y * (.18 / np.abs(y).max()), at(v, 29.25), 0, .25)
    i = int(np.abs(c[2 * SR:]).max(1).argmax()) + 2 * SR
    y = trim(c[i - round(.02 * SR): i + round(.3 * SR)], .004, .1)
    put(away, y * (.5 / np.abs(y).max()), at(v, 31) - .02, 0, .25)
    away = band(away, 200, 4200)
    rope += .45 * away + .9 * room(away, 1.8, .9, 4000)[:N]
    return dict(sprinkler=fx(sprinkler, bell(4500, 3)), ball=fx(ball, bell(90, 4), bell(1500, 3), comp(-20, 3, 4, 60)), rope=fx(rope, bell(2500, 3)))


def kids():
    out = silence(N)
    a, b = found("541151", 0, 36), found("541154", 0, 50)
    level = lambda y, r: y * (r / y.std())
    put(out, trim(level(a[: 9 * SR], .05), .4, 5), 0)
    put(out, trim(level(b[11 * SR: 29 * SR], .042), 1.5, 3), at(S("spring", 1)))
    far = np.concatenate([a[9 * SR: 36 * SR], b[29 * SR: 49 * SR]])  # and all through the verses, streets away
    far = level(room(band(far, 250, 2200), 2.0, .9, 2500)[: len(far)], .011)
    for name, last, begin in (("verse1", "pre1", 0), ("verse2", "pre2", 22)):
        t, long = at(S(name)), at(S(last) + s.form[last][1]) - at(S(name))
        put(out, trim(far[begin * SR: round((begin + min(long, len(far) / SR - begin)) * SR)], 1.5, 2), t)
    end = at(s.total)
    y = trim(level(a[12 * SR: 21 * SR], .045), .9, .1)
    shut = round(2.86 * SR)  # the door closes on them
    y[shut:] = band(y, 60, 520)[shut:] * .5
    put(out, y[: N - round((end - .1) * SR)], end - .1)
    return out


def calls():
    """One child calling, bent a hair to the song's notes. At "ready" it calls C and then the B flat everybody has been waiting for, very nearly what was
    really called that day. (Chopped into stabs over the choruses it was a joke.)"""
    out = silence(N)
    bit = lambda a, z, hz, to: found("541154", a, z - a, 12 * np.log2(to / hz))
    x = trim(bit(10.98, 13.05, 941, 932.33), .02, .5)
    x = x * (.12 / x.std())
    for bar, q in ((S("home", 2), 1.0), (S("home", 7), 1.0)):
        put(out, x, at(bar, q), 0, 0)
    return fx(out, bell(400, -4), bell(2500, 2), comp(-24, 3, 4, 90)) + .3 * room(fx(out, bell(400, -6)), 1.4, .6, 4000)[: len(out)]


def porch():
    out = silence(N)
    end = at(s.total)
    x = found("513359", 0, 15)
    put(out, trim(x[round(.40 * SR): round(2.62 * SR)], .02, .12), end + .55, 9)
    put(out, trim(x[round(6.55 * SR): round(8.9 * SR)], .1, .6), end + 2.25, 0)  # it slams at 7.139: .59 s into this piece
    return trim(out, .01, .6)


PLAYERS = dict(loop=loop, brass=brass, said=said, tick=tick, crank=crank, yard=yard, kids=kids, calls=calls, porch=porch)
