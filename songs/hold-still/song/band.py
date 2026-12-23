"""Everyone who plays on Hold Still, and the garden."""
import numpy as np

from paperband import SR
from paperband import instruments
from paperband.instruments import keys, small_kit
from paperband.instruments import oscillator
from paperband.instruments.guitar import acoustic
from paperband.world import clicks
from paperband.sound import band, bell, comp, fx, put
from paperband.voice import carrier
from .score import BARS, DOWN, FIG, FIG2, ROOT, SCORE, SHAPES

at, S, N, U, section, TOTAL = SCORE.at, SCORE.S, SCORE.N, SCORE.U, SCORE.section, SCORE.total
REST = "."


# --- guitars
def picked():
    """The figure. The notes and the order never change; only how hard it is played."""
    press = dict(haze=0, figure=.52, v1=.46, p1=.54, h1=.62, post=.62, v2=.45, p2=.54, h2=.66, bridge=.42, h3=.72, h4=.74, out=0)
    bars = []
    for i, c in enumerate(BARS):
        name, k = section(i)
        pat = FIG if i % 2 == 0 else FIG2
        v = press[name]
        if name in ("haze", "out"):
            pat, v = REST, .3
        if name == "p1" or name == "p2":
            v += .02 * k
        if name == "v2" and k in (4, 5):  # the shoes: only the two notes are left
            pat, v = ". 2 1 . 2 1 . 2", .36
        if name == "bridge":
            if k < 2:
                pat, v = ". . 1 . . 2 . .", .34
            elif k < 4:
                pat, v = ". 2 1 . 2 1 . 2", .38
            else:
                v = .42 + .05 * (k - 4)
        if name in ("h1", "h2") and k == 7:
            pat = "S . . . . . . ."
        if name == "h4" and k == 7:
            pat = REST
        bars.append((c, pat, v))
    # The very end, back in the room: the two notes, once each.
    bars[S("out", 5)] = ("G", "2 . . 1 . . . .", .34)
    bars[S("out", 6)] = ("G", REST, .3)
    return acoustic.charted(SCORE, SHAPES, bars, 41, DOWN, "pick")


def strummed(seed):
    """Wide pair, on the same three-three-two. Nobody strums until the first chorus."""
    a = seed % 2
    bars = []
    for i, c in enumerate(BARS):
        name, k = section(i)
        pat, v = REST, .3
        if name in ("h1", "h2", "h3", "h4", "post"):
            pat = ["S . u D . u D u", "D . u D . u D u"][k % 2] if not a else ["S . . D . u d u", "D . u D . . D u"][k % 2]
            v = dict(h1=.66, post=.74, h2=.72, h3=.82, h4=.86)[name]
        if name in ("h1", "h2") and k == 7:
            pat = "S . . . . . . ."
        if name == "h4" and k == 7:
            pat = REST
        if name in ("p1", "p2") and k >= 4:
            pat, v = "d . . d . . d .", .42 + .06 * (k - 4)
        if name == "bridge" and k >= 6:
            pat, v = "d . u d . u d u", .42 + .1 * (k - 6)
            if k == 9:
                pat = "D . u D . . . ."
        bars.append((c, pat, v))
    return acoustic.charted(SCORE, SHAPES, bars, seed, DOWN, "strum")


# --- rhythm
def walk(r, nxt):
    """One note on the way to the next root, always one that lives in the key."""
    if nxt > r:
        return r + 3 if r in (28, 30) else r + 2
    return r - 1 if nxt == r - 1 else r - 2


def bass():
    rng = np.random.default_rng(8)
    main, sub = [], []

    def note(bar, beat, p, beats, v, low=True):
        t = at(bar, beat) + .012 + rng.normal(0, .003)
        main.append((t, p + DOWN, beats * U, v))
        if low:
            sub.append((at(bar, beat) + .016, p + DOWN, beats * U * .96, v * .9))

    for i, c in enumerate(BARS):
        name, k = section(i)
        r = ROOT[c]
        nxt = ROOT[BARS[min(i + 1, TOTAL - 1)]]
        turn = i + 1 < TOTAL and BARS[i + 1] != c
        if name == "v1" and k >= 0:
            if k % 2 == 0:
                note(i, 0, r, 5.6 if k >= 4 else 7.4, .5)
            elif k >= 4:
                note(i, 2, r + 7 if r < 35 else r - 5, 1.6, .4, False)
        elif name in ("p1", "p2"):
            note(i, 0, r, 1.4, .56 + .02 * k)
            note(i, 1.5, r, 1.4, .5 + .03 * k)
            note(i, 3, r if not turn else walk(r, nxt), .9, .46 + .03 * k, False)
        elif name in ("h1", "h2", "h3", "h4", "post"):
            if name in ("h1", "h2") and k == 7:
                note(i, 0, r, 3.6, .8)
                continue
            if name == "h4" and k == 7:
                continue
            v = dict(h1=.76, post=.82, h2=.82, h3=.88, h4=.92)[name]
            note(i, 0, r, 1.42, v)
            note(i, 1.5, r, 1.4, v * .86)
            if turn:
                step = walk(r, nxt)
                note(i, 3, step if name != "h1" else r, .95, v * .8, False)
            else:
                note(i, 3, r + (12 if r < 34 and name in ("h3", "h4", "post") else 0), .5, v * .74, False)
                note(i, 3.5, r + 7 if r + 7 < 44 else r, .45, v * .66, False)
        elif name == "v2":
            if k in (4, 5, 6, 7):
                if k == 6:
                    note(i, 0, r, 7, .42)
                continue
            note(i, 0, r, 1.4, .62)
            note(i, 1.5, r, 2.2, .54)
        elif name == "bridge":
            if k in (0, 2):
                note(i, 0, r if c != "Eb" else 27, 7.8, .7)
            elif k in (4, 5):
                note(i, 0, r, 3.8, .62)
            elif k >= 6 and k < 9:
                for q in range(8):
                    note(i, q / 2, r, .42, .42 + .05 * (k - 6) + .02 * (q % 3 == 0), q == 0)
            elif k == 9:
                for q in range(4):
                    note(i, q / 2, r, .42, .66, q == 0)
    a = keys.recorded("bass_electric", main, N / SR, seed=5)
    b = instruments.play("sub_synth", sub, N / SR, seed=5)
    a = fx(band(a, 36, 5200), bell(250, -2.0), bell(820, 2.2), comp(-22, 3.0, 20, 130))
    return dict(bass=np.tanh(a * 3) / 3, sub=b)


def drums():
    rng = np.random.default_rng(12)
    hits = []

    def hit(bar, beat, name, v, late=0.0):
        hits.append((at(bar, beat) + late + rng.normal(0, .0015 if "kick" in name else .0035), name, v * rng.uniform(.95, 1.04)))

    def back(i, v, big):
        hit(i, 2, "snare", .8 * v, .008)
        hit(i, 2, "snare_low", .66 * v, .011)
        hit(i, 2, "clap_group", (.72 if big else .5) * v, .02)
        if big:
            hit(i, 2, "tambourine", .56 * v, .004)

    for i, c in enumerate(BARS):
        name, k = section(i)
        if name == "v1":
            hit(i, 0, "kick_soft", .56)
            if k % 2:
                hit(i, 1.5, "kick_soft", .4)
            if k >= 4:
                hit(i, 2, "rim", .56, .014)
                hit(i, 2, "snap", .42, .02)
        elif name in ("p1", "p2"):
            lift = .03 * k
            if k < 5:
                hit(i, 0, "kick_soft", .62 + lift)
                hit(i, 1.5, "kick_soft", .5 + lift)
                hit(i, 3, "kick_soft", .4 + lift)
                hit(i, 2, "rim", .62 + lift, .012)
                hit(i, 2, "snap", .55 + lift, .018)
                if k >= 2:
                    for q in (0, 1.5, 3):
                        hit(i, q, "tom", .26 + 1.6 * lift, .005)
            else:  # everybody lifts their hands
                hit(i, 0, "kick", .8)
                hit(i, 0, "mallet", .56)
                hit(i, 1.5, "tom", .5)
        elif name in ("h1", "post", "h2", "h3", "h4"):
            big = name in ("post", "h3", "h4")
            v = dict(h1=.86, post=.95, h2=.93, h3=1.0, h4=1.0)[name]
            if name in ("h1", "h2") and k == 7:
                hit(i, 0, "kick", 1.0 * v)
                hit(i, 0, "kick_soft", .8 * v, .01)
                hit(i, 0, "mallet", .7)
                hit(i, 0, "snare_low", .6)
                continue
            if name == "h4" and k == 7:
                continue
            hit(i, 0, "kick", .95 * v)
            hit(i, 0, "kick_soft", .72 * v, .008)
            hit(i, 1.5, "kick", .8 * v)
            if k % 2 or big:
                hit(i, 3, "kick", .7 * v)
            if k == 0:
                hit(i, 0, "mallet", .62)
            back(i, v, big)
            for q in range(8):
                h = (.62, .4, .46, .6, .42, .46, .58, .44)[q] * v
                hit(i, q / 2, "hat", h * (1 if big else .85), .003)
                if big:
                    hit(i, q / 2, "shaker_up" if q % 2 else "shaker", h * 1.15, .002)
            if k in (3, 7) and name != "h1":
                hit(i, 3.5, "snare", .42 * v)
            if name == "h3" and k == 7:  # here is where it stopped before. It does not.
                for q, w in [(0, .7), (.5, .5), (1, .62), (1.5, .8), (2.5, .66), (3, .86), (3.25, .6), (3.5, .92), (3.75, .7)]:
                    hit(i, q, "tom" if q < 2 else "snare", w)
                    hit(i, q, "tom", w * .8, .004)
        elif name == "v2":
            if k < 4:
                hit(i, 0, "kick", .64)
                hit(i, 1.5, "kick_soft", .5)
                hit(i, 2, "rim", .66, .013)
                hit(i, 2, "snap", .6, .02)
                hit(i, 2, "clap_dry", .3, .024)
            if k >= 6:
                hit(i, 0, "kick_soft", .5)
        elif name == "bridge":
            if k == 0:
                hit(i, 0, "mallet", .74)
            if k == 2:
                hit(i, 0, "mallet", .6)
            if k in (4, 5):
                hit(i, 0, "mallet_muted", .56)
                hit(i, 1.5, "mallet_muted", .44)
            if k in (6, 7, 8):
                w = .36 + .15 * (k - 6)
                for q in range(8):
                    hit(i, q / 2, "tom", w * (1.15 if q in (0, 3, 6) else .72))
                    if q in (0, 3, 6):
                        hit(i, q / 2, "kick_soft", w + .1)
                if k == 8:
                    for q in range(16):
                        hit(i, q / 4, "snare", .2 + .028 * q)
            if k == 9:
                for q in range(8):
                    hit(i, q / 4, "snare", .56 + .04 * q)
                hit(i, 0, "kick", .8)
                hit(i, 1.5, "kick", .85)
    return small_kit.play(hits, N / SR, seed=31)


def sprinkler():
    """A lawn sprinkler that happens to run at eighth notes. The arm knocks, the water
    answers, the head walks across the garden, and every eight bars it runs back twice as fast."""
    rng = np.random.default_rng(94)
    x = np.zeros((N, 2), "f")
    level = dict(haze=-1, figure=-3, v1=0, p1=0, h1=-1, post=0, v2=1, p2=0, h2=-1, bridge=-4, h3=0, h4=0, out=-1)
    mist = band(rng.standard_normal(N + SR).astype("f"), 1500, 11000)
    for i in range(TOTAL):
        name, k = section(i)
        if name == "h4" and k == 7 or name == "out" and k >= 4:
            continue
        if name == "v2" and k in (4, 5):
            continue  # it is an hour of the floor, indoors
        if name in ("h1", "h2") and k == 7:
            continue
        run = name not in ("haze",) and (i - 5) % 8 == 7
        steps = 16 if run else 8
        for q in range(steps):
            beat = q * 4 / steps
            if run and beat < 2 and q % 2:
                continue
            fast = run and beat >= 2
            turn = ((i - 5) % 8 + beat / 4) / 7.5
            pan = np.interp(turn, [0, .95, 1.07], [-.75, .75, -.75])
            near = 1 - .5 * abs(pan)
            v = level[name] + (0 if q % 8 in (0, 3, 6) or fast else -5) + rng.normal(0, .8)
            t = at(i, beat) + rng.normal(0, .003)
            size = .055 if fast else .15
            a = rng.integers(0, N)
            wet = mist[a:a + round(size * 1.6 * SR)] if a + SR < N else mist[:round(size * 1.6 * SR)]
            u = np.arange(len(wet)) / SR
            wet = wet * np.exp(-u / (size * .33)) * np.minimum(u / .006, 1)
            wet = wet + .8 * band(wet, 1500, 2600 + 5200 * near)
            knock = clicks.ping([(1870, 1, 1), (2950, .6, .7), (4720, .35, .5), (690, .5, .8)], .009, .06, rng) * rng.uniform(.8, 1.2)
            put(x, wet.astype("f") * .5, t, v - 21, pan)
            put(x, knock.astype("f") * .5, t - .004, v - 27, pan * .8)
    return x


# --- strings, keys
def orchestra():
    s, p, g = [], [], []

    def bow(bar, beat, notes, beats, v, lead=.09):
        for j, n in enumerate(np.atleast_1d(notes)):
            s.append((at(bar, beat) - lead + .012 * j, int(n) + DOWN, beats * U + .1, v))

    def key(bar, beat, notes, beats, v, roll=.012):
        for j, n in enumerate(np.atleast_1d(notes)):
            p.append((at(bar, beat) + roll * j, int(n) + DOWN, beats * U, v))

    # First pass at the words: nobody yet. Second half of the verse, one cello.
    bow(S("v1", 4), 0, [48, 55], 8.4, .2)
    bow(S("v1", 6), 0, [43, 55], 8.4, .22)
    for sec, m in (("p1", 0), ("p2", .05)):
        for k, notes, beats, v in [(0, [40, 52, 55], 8.3, .26), (2, [45, 52, 60], 8.3, .3), (4, [42, 57, 62], 4.3, .36), (5, [50, 57, 62], 3, .42)]:
            bow(S(sec, k), 0, notes, beats, v + m)
        # one line climbing out of the drone
        for k, b, n, d, v in [(0, 0, 67, 8.4, .2), (2, 0, 69, 8.4, .26), (4, 0, 74, 4.2, .34), (5, 0, 79, 3, .42)]:
            bow(S(sec, k), b, n, d, v + m)
    for sec, m in (("h1", 0), ("post", .06), ("h2", .06), ("h3", .12), ("h4", .16)):
        stop = 7 if sec in ("h1", "h2", "h4") else 8
        low = [(0, [48, 55, 64], 8.3), (2, [47, 55, 62], 8.3), (4, [40, 52, 59], 8.3), (6, [48, 55, 64], 4.3), (7, [50, 57, 62], 4.3)]
        for k, notes, beats in low:
            if k < stop or sec in ("h1", "h2"):
                bow(S(sec, k), 0, notes, beats, .34 + m)
        bow(S(sec), 0, 79, 28 if stop == 7 else 32, .22 + m)  # the G never lets go
        bow(S(sec), 0, 74, 28 if stop == 7 else 32, .2 + m)
        if sec in ("post", "h3", "h4"):
            top = [(0, 83, 8.2), (2, 81, 8.2), (4, 79, 6.2), (5, 83, 4.2), (6, 86, 4.2), (7, 86, 4.0)]
            if sec == "post":
                top = [(0, 76, 8.2), (2, 74, 8.2), (4, 76, 8.2), (6, 76, 4.2), (7, 81, 4.2)]
            for k, n, d in top:
                if k < stop:
                    bow(S(sec, k), 0, n, d, .36 + m)
        # piano says the three notes the hook lands on, in octaves, and gets out of the way
        for k, b, notes, d in [(0, 0, [59, 71, 83], 6), (2, 0, [57, 69, 81], 6), (4, 0, [55, 67, 79], 3.5), (5, 2, [57, 69], 2), (6, 0, [60, 64, 76], 4), (7, 0, [62, 69, 74], 4)]:
            if k < stop or sec in ("h1", "h2"):
                key(S(sec, k), b, notes, d, .44 + m)
        if sec in ("post", "h3", "h4"):
            for k in range(stop):
                for q, n in ((1.5, 91), (3, 86)) if k % 2 == 0 else ((0, 91), (1.5, 86), (3, 91)):
                    g.append((at(S(sec, k), q), n + DOWN, .8, .26 + .5 * m))
    # The shoes. One hand on the piano.
    key(S("v2", 4), 0, 79, 3, .3)
    key(S("v2", 5), 0, 74, 3, .26)
    key(S("v2", 6), 0, [55, 67], 6, .3)
    bow(S("v2", 6), 0, [43, 55], 8.3, .2)
    B = "bridge"
    for k, notes, beats, v in [(0, [39, 51, 58, 67], 8.4, .3), (2, [46, 53, 58, 65], 8.4, .32), (4, [48, 51, 67], 4.3, .36), (5, [48, 51, 58, 70], 4.3, .42),
                               (6, [50, 57, 62], 8.3, .42), (8, [42, 57, 62, 69], 4.3, .5), (9, [50, 57, 69], 2.4, .56)]:
        bow(S(B, k), 0, notes, beats, v)
    for k, n, d, v in [(0, 74, 8.4, .24), (2, 77, 8.0, .28), (4, 79, 8.6, .34), (6, 81, 8.4, .42), (8, 86, 6.4, .54)]:
        bow(S(B, k), 0, n, d, v)
    for k, notes, v in [(0, [39, 51, 58, 62], .42), (1, [67, 74], .28), (2, [34, 46, 58, 62], .42), (3, [65, 74], .28), (4, [36, 51, 67], .42), (5, [48, 58, 70], .44)]:
        key(S(B, k), 0 if k % 2 == 0 or k == 5 else 1.5, notes, 6 if k % 2 == 0 and k < 4 else 3, v, .03)
    # Last bar of the room: one low piano note under the two guitar strings.
    key(S("out", 5), 0, [43, 55], 8, .3)
    sec = N / SR
    return dict(strings=instruments.play("strings", s, sec, seed=17), piano=instruments.play("piano_soft", p, sec, seed=18),
                bells=instruments.play("glockenspiel", g, sec, seed=19))


# --- the far-off guitar
def whale():
    x = np.zeros((N, 2), "f")

    def call(bar, beat, knots, level, pan, **kw):
        put(x, oscillator.steel(knots, U, bar * 7 + 3, tuned=DOWN, **kw), at(bar, beat), level, pan)

    call(1, 1, [(0, 69), (1.6, 73.9), (3.4, 74.1), (5, 70.9), (7.5, 71)], -21, .35, onset=.9, tail=1.4, bright=.8)
    call(3, 2.5, [(0, 71), (1.2, 74), (2.6, 79), (4.2, 78.9), (6, 74), (9, 74)], -23, -.4, onset=.8, tail=1.8, bright=.75)
    P = "post"
    call(S(P), 0, [(0, 67), (.8, 74), (3.6, 74.05), (4.6, 71), (6.9, 71)], -17.5, .16)
    call(S(P, 2), 0, [(0, 67), (.7, 74), (2.4, 74), (3.3, 69), (6.8, 69.05)], -17.5, .16)
    call(S(P, 4), 0, [(0, 67), (.9, 76), (3, 76.05), (3.7, 74), (5.2, 74), (6, 71), (7.2, 71)], -16.5, .16)
    call(S(P, 6), 0, [(0, 72), (1.4, 71), (2.8, 69), (4.2, 67), (5, 69), (6.6, 69), (7.4, 74), (9.6, 74.1)], -17.5, .16, tail=1.2)
    call(S("v2", 4), 2.5, [(0, 74), (1.4, 79), (3.2, 79), (4.6, 74), (7.5, 73.9)], -27, .55, onset=.8, tail=1.5, bright=.7)
    call(S("bridge", 1), 1, [(0, 74), (1.5, 79), (3, 79), (4.4, 74), (6.4, 74)], -21, -.35, onset=.7, tail=1.2)
    call(S("bridge", 3), 1, [(0, 74), (1.3, 77), (2.8, 77), (3.8, 74), (4.6, 72)], -21, .35, onset=.7)
    for k, knots, pan in [(0, [(0, 74), (1, 79), (6.6, 79)], -.5), (2, [(0, 79), (1, 81), (3.4, 81), (4.4, 79), (6.6, 79)], .5), (4, [(0, 74), (1.2, 83), (4.6, 83), (5.6, 79), (8, 79)], -.4)]:
        call(S("h4", k), .5, knots, -20.5, pan, onset=.5)
    call(S("out", 1), 2, [(0, 74), (1.4, 79), (3, 79), (4.6, 74), (7.4, 71), (11, 71)], -23, .3, onset=.9, tail=2.4, bright=.75)
    return x


def drone():
    """The two notes held by an amplifier at the back of the choruses."""
    push = carrier.smooth(carrier.drawn(SCORE, [(0, 0), (S("h1") - .02, 0), (S("h1", 1), .45), (S("h1", 7), .6), (S("post"), .75), (S("post", 7.8), .7), (S("v2"), 0),
                               (S("h2") - .02, 0), (S("h2", 1), .65), (S("h2", 7), .75), (S("bridge"), .1), (S("bridge", 6), .15), (S("bridge", 9), .8),
                               (S("h3"), .85), (S("h4"), .95), (S("h4", 6.98), 1), (S("h4", 7), 0), (TOTAL, 0)]), .1)
    out = np.zeros((N, 2), "f")
    for j, (p, pan) in enumerate([(62, -.7), (67, .7)]):
        r = np.random.default_rng(60 + j)
        wob = .05 * carrier.smooth(r.normal(size=N), .4) * np.sqrt(SR * .4 * 3.5)
        ln = carrier.Line(np.full(N, float(p + DOWN)) + wob, push * (1 + .1 * np.sin(2 * np.pi * (.11 + .04 * j) * np.arange(N) / SR)), np.zeros(N), np.zeros(N), [])
        out += carrier.swell(ln, .8, seed=80 + j, tame=True) * np.sqrt([1 - pan, 1 + pan]).astype("f")
    return out * (push[:, None] > .005)


PLAYERS = dict(pick=picked, left=lambda: strummed(112), right=lambda: strummed(211), bass=bass, drums=drums, sprinkler=sprinkler, orchestra=orchestra, whale=whale, drone=drone)
