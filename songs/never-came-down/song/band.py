"""The band. Straight eighths, plain chords, everybody a recording. Nobody plays all the time.

drums    kick on one and three, a hit on two and four; the shaker is a spray can and the ghost of the snare is a skipping rope
mutes    one electric guitar under the palm, and its echo a dotted eighth behind: this is what makes it fast and wide at once
crunch   two of them, open, only in the hooks          strum   an acoustic that drives the hooks
bass     not until the first "down"                     bells   a pole of the climbing frame, struck: the playground chant
piano    says D when the swing says D                   air     held strings that lean from side to side with the swing (song/mix.py)
under    the bridge: the whole band heard from the top of the swing, and a guitar that swells in as she lets go"""
import numpy as np

from soundings import ledger
from soundings.instruments import big_kit
from soundings.instruments.guitar import acoustic, electric
from soundings.world.field import found
from soundings import instruments  # noqa: F401
from soundings.measure import level  # noqa: F401
from soundings.sound import band, bell, both, comp, db, fx, put, room, shelf, silence, trim  # noqa: F401
from soundings.instruments import small_kit  # noqa: F401
from soundings.instruments.feel import humanize  # noqa: F401
from .score import K, CODA, SCORE, STOPS, TUNE  # noqa: F401

s, SR = SCORE, 48000
SECONDS = SCORE.N / SR
HOOKS = ("hook", "hook2", "hook3", "coda")


def bars(*names):
    """(bar in the song, section, bar in the section, bars in the section)."""
    for name in names:
        a, n = s.form[name]
        for i in range(n):
            yield a + i, name, i, n


# ---------------------------------------------------------------- drums
def groove(name, i, n):
    """[(beat, what, how hard)] for one bar."""
    e = lambda what, beats, v: [(q, what, v) for q in beats]
    eight = [k / 2 for k in range(8)]
    if name == "open":
        if i < 2:
            return []
        if i < 4:
            return e("kick_soft", (0, 2), .34 + .1 * (i - 2))
        return e("kick", (0, 1, 2, 3), .5 + .14 * (i - 4)) + ([(q, "tom", .3 + .1 * k) for k, q in enumerate((2.5, 3, 3.5))] if i == 5 else [])
    if name == "verse":
        if i >= 11:
            return e("kick", (0,), .8) if i == 11 else []
        got = e("kick", (0, 2) if i % 2 == 0 else (0, 2, 2.5), .74) + e("rim", (1, 3), .62 if i < 4 else .74)
        if i >= 4:
            got += e("hat", eight[::2], .42) + e("hat", eight[1::2], .6)
        if i >= 8:
            got += e("clap_dry", (1, 3), .7)
        return got + (e("tom", (3, 3.5), .45) if i == 7 else [])
    if name == "hook2" and i in (12, 13):  # there's a shoe going round the moon: everybody stops to look, and only the hands go on
        return e("hat", eight, .5) + e("tambourine", eight[1::2], .42) + (e("kick", (0,), .92) if i == 12 else e("snare", (2.5, 3, 3.25, 3.5, 3.75), .7) + e("tom", (2, 2.75), .7))
    if name in HOOKS or name == "ohs":
        more = {"hook": 0, "ohs": 0, "hook2": 1, "hook3": 2, "coda": 2}[name]
        kick = [(0, 2, 2.5), (0, 1.5, 2, 3.5)][i % 2] if not more else [(0, .5, 2, 2.5), (0, 1.5, 2, 2.5, 3.5)][i % 2]
        got = e("kick", kick, .92) + e("snare", (1, 3), .9) + e("clap_group", (1, 3), .6 + .1 * more)
        got += e("hat_open", eight[1::2], .5 + .05 * more) + e("hat", eight[::2], .5)
        got += e("tambourine", eight if more else eight[1::2], .42 + .08 * more)
        if more and i % 4 == 3:
            got += e("snare", (3.5, 3.75), .5)
        if name == "hook" and i in (6, 7):  # the map runs out of lines, and so does the band. Hands and shoes keep going
            got = e("clap_group", (1, 3), .75) + e("hat", eight, .5) + e("tambourine", eight[1::2], .42) + (e("snare", (3, 3.5, 3.75), .7) + e("tom", (2.5, 3.25), .7) if i == 7 else e("kick", (0,), .9))
        if name in ("ohs", "coda") and i == n - 1 or i == 7 and more:
            got = [g for g in got if g[0] < 2] + e("snare", (2, 2.5, 2.75, 3, 3.5), .8) + e("tom", (2.25, 3.25, 3.75), .8) + e("kick", (2, 3), .85)
        return got
    if name == "two":  # it breaks up: the same two hands, off the train
        kick = [(0, 1.5, 2.5), (.5, 2.5, 3.5)][i % 2] if i else (0, 1.5, 2.5)
        got = e("kick", kick, .84) + e("snare", (1, 3), .78) + e("snare", (1.75, 2.25) if i % 2 == 0 else (.25, 2.25, 3.75), .26)
        return got + e("hat", eight, .55) + e("hat", (.75, 2.75) if i % 2 else (3.25, 3.75), .34)
    if name == "pre":
        if i == 5:
            return e("kick", (0,), .95) + e("tom", (0,), .95)
        got = e("kick", (0, 1, 2, 3), .72 + .04 * i) + e("snare", [k / 2 for k in range(8)][(6 if i < 2 else 4 if i < 4 else 0):], .34 + .09 * i)
        return got + (e("tom", (0,), .9) if i % 2 == 0 else [])
    if name == "push":
        if i == 5:
            return e("kick", (0,), 1) + e("tom", (0,), 1)
        got = e("kick", (0, 1, 2, 3), .84 + .03 * i) + e("tom", (0, .75, 1.5, 2.25, 3, 3.5) if i % 2 else (0, 1.5, 2.5, 3.5), .6 + .07 * i)
        return got + e("snare", [k / (4 if i == 4 else 2) for k in range(16 if i == 4 else 8)], .32 + .1 * i)
    if name == "spiral":
        got = e("kick", (0, 1, 2, 3), .5 + .09 * i) + e("snare", eight if i == 4 else (3, 3.5), .3 + .1 * (i - 2)) if i in (3, 4) else []
        return got + (e("kick", (0, 1), .95) + e("snare", (0, .5, 1, 1.25, 1.5, 1.75), .7) if i == 5 else [])
    return []


def drums():
    rng, hits = np.random.default_rng(4), []
    for bar, name, i, n in bars(*s.form):
        for q, what, hard in groove(name, i, n):
            hits.append((s.at(bar, q) + rng.normal(0, .0025), what, min(1, hard * rng.uniform(.94, 1.05))))
    got = small_kit.play(hits, SECONDS, seed=5)
    return {k: got.get(k, silence(s.N)) for k in ("kick", "snare", "hat", "clap", "rim", "tambourine", "tom")}


def big():
    """The rock kit, for size: cymbals where a section opens, its toms in the runs, and a room round every hook snare."""
    rng, hits = np.random.default_rng(8), []
    for bar, name, i, n in bars(*HOOKS, "ohs", "push", "pre"):
        if name in HOOKS or name == "ohs":
            if i % 8 == 0:
                hits += [(s.at(bar), "crash", .9), (s.at(bar), "kick", .9)]
            if i % 8 == 4 and name != "hook":
                hits.append((s.at(bar), "crash2", .7))
            hits += [(s.at(bar, q), "snare", .85) for q in (1, 3) if (name, i) not in (("hook", 6), ("hook", 7), ("hook2", 12), ("hook2", 13))]
            if name in ("hook3", "coda"):
                hits += [(s.at(bar, q), "wash", .55) for q in (0, 1, 2, 3)]
        elif i == 5:
            hits += [(s.at(bar), "crash2", .8), (s.at(bar), "floor", 1)]
        elif name == "push" and i >= 2:
            hits += [(s.at(bar, q), "floor", .5 + .1 * i) for q in (0, 1, 2, 3)]
    hits.append((s.at(s.S("end")), "crash", .7))
    got = big_kit.play([(t + rng.normal(0, .002), k, v) for t, k, v in hits], SECONDS, seed=9)
    pick = lambda *ks: sum((got[k] for k in ks if k in got), silence(s.N))
    return dict(cymbals=pick("cymbals", "over"), bigsnare=pick("snare", "wires"), bigtoms=pick("toms", "kick"))


def yard():
    """The playground's own percussion, cut to the grid. can: a spray can's pea, sixteenths. rope: skipping rope on stone. ball: a basketball. wheel: a bicycle freewheel."""
    rng, out = np.random.default_rng(11), {k: silence(s.N) for k in ("can", "rope", "ball", "wheel")}
    pea = [trim(found("850429", a - .004, .085, peak=.5), .002, .04) for a in (.480, .727, .971, 1.212, 1.433, 1.692, 2.063, 2.228)]
    slap = [trim(found("210160", a - .006, .2, peak=.6), .002, .1) for a in (.044, .511, .974, 1.407, 1.861, 2.302, 2.752, 3.212, 3.643)]
    bounce = [trim(found("811910", a - .005, .3, peak=.8), .002, .15) for a in (.304, .881, 1.430, 2.086, 2.692, 3.352)]
    tick = trim(found("156996", .294 - .002, .05, peak=.5), .001, .03)
    one = lambda pool: pool[int(rng.integers(len(pool)))]
    where = dict(open=(4, 6, -9), verse=(2, 11, -7), hook=(0, 16, -3), ohs=(0, 4, -3), two=(0, 10, -5), pre=(0, 5, -4), hook2=(0, 16, -2), push=(0, 5, -3), hook3=(0, 16, -1), coda=(0, 3, -1), spiral=(3, 5, -6))
    for bar, name, i, n in bars(*where):
        a, z, v = where[name]
        if a <= i < z:
            for k in range(16):
                put(out["can"], one(pea), s.at(bar, k / 4) + rng.normal(0, .003), v + (0, -8, -3, -9)[k % 4] + rng.uniform(-1.5, 1), .35)
    for bar, name, i, n in bars("open", "verse", "two", "spiral"):
        if name == "open" and i < 1 or name == "verse" and i > 10 or name == "spiral" and i > 4:
            continue
        for q in ((1, 3) if name != "spiral" else (0, 1, 2, 3)):
            put(out["rope"], one(slap), s.at(bar, q) + rng.normal(0, .003), (-6 if name == "open" else -2) + rng.uniform(-1, 1), (-.2, .2)[q % 2])
    for bar, name, i, n in bars(*HOOKS, "ohs", "two"):
        for q in (1, 3):
            put(out["ball"], one(bounce), s.at(bar, q) + rng.normal(0, .002), -1, 0)
    # three clicks to a turn while the drums count four, faster as it comes round
    for k in range(48):
        for j in range(1 if k < 24 else 2):
            put(out["wheel"], tick, s.at(s.S("spiral"), k / 2 + j / 4), -14 + 9 * k / 48 + (4 if k % 3 == 0 and not j else 0), np.sin(2 * np.pi * k / 6) * .8)
    return out


# ---------------------------------------------------------------- strings and keys
FIG = [0, 2, 1, 2, 3, 2, 1, 2]  # which note of the chord, eighth by eighth


def figure(mid, k):
    return mid[FIG[k % 8]]


def echo(y, first=-5.5, times=4, fall=5):
    """A dotted eighth behind, side to side."""
    out = y.copy()
    for i in range(1, times):
        put(out, band(y, 300, 5200)[:, :: (1, -1)[i % 2]], .75 * s.U * i, first - fall * (i - 1), (.6, -.6)[i % 2])
    return out


def mutes():
    rng, strokes = np.random.default_rng(21), []
    for bar, name, i, n in bars("open", "verse", "ohs", "two", "pre", "hook", "hook2", "push", "hook3", "coda"):
        if name == "open" and i < 2 or name == "verse" and i >= 12 or name in ("pre", "push") and i == 5:
            continue
        mid = s.chord(bar)[1]
        for k in range(8):
            if name == "verse" and i == 11 and k > 2:
                break
            v = (.72 if k in (0, 3, 6) else .5) * (.6 + .1 * i if name == "open" else 1)
            open_ = name in ("pre", "push") and i > 2 or name in HOOKS
            strokes.append((s.at(bar, k / 2) + rng.normal(0, .003), [figure(mid, k)], v * rng.uniform(.93, 1.05), s.U * .5, .35 if open_ else .72, k % 2 == 0))
    di = electric.strings(strokes, s.N, 5, tag="hard", who="mutes")
    y = both(electric.amp(di, 7, "chime", tight=160, push=3, bite=.3, seed=2))
    return echo(fx(y, bell(260, -2), shelf(5200, 2)))


def crunch():
    """Two people, not one person twice."""
    out = silence(s.N)
    for who, pan in ((0, -.9), (1, .9)):
        rng, strokes = np.random.default_rng(31 + who), []
        for bar, name, i, n in bars(*HOOKS, "push"):
            if name == "hook" and i < 8 and who or name == "push" and i in (0, 1, 5):
                continue
            low, mid = s.chord(bar)
            low = low + 12 if low < 40 else low
            grip = [low, low + 7, *mid[1:]]
            hits = [(0, 1.4, .85, 1), (1.5, .45, .62, 0), (2, 1.4, .75, 1), (3.5, .45, .6, 0)] if (i + who) % 2 == 0 else [(0, 2.4, .85, 1), (2.5, .95, .7, 0), (3.5, .45, .6, 1)]
            if name == "coda" and i == 3:
                hits = [(0, 4, .9, 1)]
            if name == "hook2" and i in (12, 13):
                hits = [(0, 3, .85, 1)] if i == 12 else []
            if name == "hook" and i in (6, 7):
                hits = [(0, 6, .9, 1)] if i == 6 else []
            for q, d, v, down in hits:
                strokes.append((s.at(bar, q) + rng.normal(0, .004), grip, v * rng.uniform(.93, 1.05), d * s.U, 0, bool(down)))
        y = electric.amp(electric.strings(strokes, s.N, 40 + who, who="crunch"), 13.5, "brit", tight=120, push=5, seed=who, sag=.15)
        put(out, y, 0, 0, pan)
    return out


HANDS = {k: [(0, v)] for k, v in dict(D="x02220", G="xx0232", Bm="244222", A="022100", As="022200", Bb="133211", F="x32010", C="320033").items()}


def strum():
    def play(bar):
        name, i = s.section(bar)
        if name == "inside":  # one guitar, close, and nobody else up here
            return [(0, .5, "D", 1)] if i % 2 == 0 else None
        if name == "spiral":
            return [(0, .5 + .06 * i, "D", 1), (8, .4 + .06 * i, "D", 1)] + ([(q, .4 + .05 * i, "u", 1) for q in (6, 14)] if 1 < i < 5 else []) if i < 5 else [(0, .8, "D", 1)]
        if name not in HOOKS or name == "coda" and i == 3:
            return None
        f = dict(hook=.8, hook2=.9, hook3=1, coda=1)[name]
        row = [(0, .85, "D", 1), (4, .7, "D", 1), (6, .5, "u", 1), (8, .8, "D", 1), (10, .5, "u", 1), (12, .72, "D", 1), (14, .55, "u", 1)]
        return [(q, v * f, w, r) for q, v, w, r in (row if i % 2 == 0 else row + [(2, .45, "u", 1)])]
    return acoustic.strum(s, HANDS, lambda b: sorted(got) if (got := play(b)) else None, seed=6)


def bass():
    rng, notes = np.random.default_rng(12), []

    def hit(bar, q, p, long, v):
        notes.append((s.at(bar, q) + rng.normal(0, .003), p, s.long(bar, q, long) * .94, v * rng.uniform(.95, 1.03)))
    for bar, name, i, n in bars("hook", "ohs", "two", "pre", "hook2", "push", "hook3", "coda", "end"):
        low = s.chord(bar)[0]
        nxt = s.chord(bar + 1)[0]
        if (name, i) in (("hook", 6), ("hook", 7), ("hook2", 12)):
            hit(bar, 0, low, 4, .85)
        elif (name, i) == ("hook2", 13):
            continue
        elif name == "hook":
            for q, d, v in ((0, 1.45, .88), (1.5, .5, .7), (2, 1.45, .8), (3.5, .5, .7)):
                hit(bar, q, low, d, v)
        elif name in ("hook2", "hook3", "coda", "ohs"):
            for k in range(8):
                p = low + 12 if k in (3, 7) and name != "ohs" and i % 2 else low
                hit(bar, k / 2, nxt if k == 7 and nxt != low and abs(nxt - low) < 6 else p, .5, .88 if k % 2 == 0 else .7)
        elif name == "two":
            for q, p, d, v in ((0, low, 1.4, .85), (1.5, low, .9, .7), (2.5, low + 7, .5, .72), (3, low + 12, .45, .62), (3.5, low + 7, .45, .6)):
                hit(bar, q, p, d, v)
        elif name in ("pre", "push"):
            if i == 5:
                hit(bar, 0, low, 1.3 if name == "pre" else 3, .95)
                continue
            for k in range(8):
                hit(bar, k / 2, low, .48, .55 + .06 * i)
        elif name == "end" and i == 0:
            hit(bar, 0, low, 3.5, .7)
    y = instruments.play("bass_electric", notes, SECONDS, seed=2, who="bass")
    grit = both(electric.amp(y.mean(1), 14, "fridge", tight=60, push=2, seed=3))
    return fx(y * db(-20 - level(y)) + .4 * grit * db(-20 - level(grit)), bell(220, -2), comp(-22, 4, 9, 80))


def piano():
    rng, notes = np.random.default_rng(3), []

    def chord(bar, q, ps, long, v, roll=.009):
        for j, p in enumerate(ps):
            notes.append((s.at(bar, q) + roll * j + rng.normal(0, .003), p, s.long(bar, q, long), v * rng.uniform(.92, 1.05)))
    for bar, name, i, n in bars(*s.form):
        low, mid = s.chord(bar)
        if name == "open":  # it answers the swing on the swing's own notes, and then starts the tune
            chord(bar, 0, [p + K for p in ((62, 74, 86), (57, 69, 81), (62, 74, 86), (57, 66, 81), (55, 71, 79), (57, 73, 81))[i]], 3.6, .4 + .04 * i)
            for q, p in {2: ((2.5, 74), (3, 74), (3.5, 76)), 3: ((0, 81),), 4: ((2.5, 74), (3, 74), (3.5, 76)), 5: ((0, 81), (1.5, 83), (2, 81))}.get(i, ()):
                chord(bar, q, (p + K,), .9, .5 + .03 * i)
        elif name == "verse" and i < 11 and i % 2 == 0:
            chord(bar, 0, [mid[0], mid[2], mid[0] + 12], 7, .42)
            if i % 4 == 0:
                chord(bar + 1, 2.5, ((86 if i % 8 else 81) + K,), 1.4, .3)
        elif name in HOOKS:
            for k in range(8 if name != "hook" else 4):
                q = k / 2 if name != "hook" else k
                chord(bar, q, [m + 12 for m in mid[1:]] if k % 2 == 0 else [mid[3] + 12], .5, (.66 if k % 4 == 0 else .5) + (.06 if name == "hook3" else 0), .004)
        elif name == "two" and i % 2 == 0:
            chord(bar, 0, [mid[0], mid[2], mid[3]], 6, .4)
        elif name == "pre" and i % 2 == 0 or name == "push" and i % 2 == 0:
            chord(bar, 0, [low + 12, *mid], 5, .7)
        elif name == "end" and i == 2:
            chord(bar, 0, (45, 52, 57, 64), 8, .42, .02)
    return fx(instruments.play("piano_upright", notes, SECONDS, seed=1, who="piano"), bell(320, -2.5), shelf(4500, 2))




def bells():
    """The pole of a climbing frame rings D, near enough; the shorter one is an octave and a bit over it."""
    out = silence(s.N)
    long_, short = found("335975", .028, 1.6, peak=.7), found("406490", 0, 1.8, peak=.7)

    def ring(t, p, v, d=1.2, pan=0.0):
        n = p - 74.7
        k = np.arange(0, len(long_) - 2, 2 ** (n / 12))
        y = np.stack([np.interp(k, np.arange(len(long_)), c) for c in long_.T], 1).astype("f")
        top = np.arange(0, len(short) - 2, 2 ** ((p + 12 - 89.75) / 12))
        y[: len(top)] += .25 * np.stack([np.interp(top, np.arange(len(short)), c) for c in short.T], 1).astype("f")[: len(y)]
        ledger.note("bells", t, p, d * s.U)
        put(out, trim(y[: round(d * SR)], .001, .3), t, v, pan)
    for sec, v in (("ohs", -5), ("coda", -7)):  # struck once a bar and left to ring, a long way up
        for i in range(4):
            top = s.chord(s.S(sec, i))[1]
            ring(s.at(s.S(sec, i)), top[3], v, 1.6, (-.4, .4)[i % 2])
            ring(s.at(s.S(sec, i), 2.5), top[2], v - 4, 1.4, (-.4, .4)[i % 2])
    for sec in ("hook2", "hook3"):  # the answer in the holes she leaves
        for i in (1, 9):
            for q, p in ((1.5, 78 + K), (2, 83 + K)):
                ring(s.at(s.S(sec, i), q), p, -7, 1, .5)
    ring(s.at(0), 74 + K, -11, 1.5, -.3)
    ring(s.at(s.S("end", 2)), 74 + K, -9, 1.6, .2)
    return fx(band(out, 250, 12000), bell(2600, -2)) + .5 * room(band(out, 400, 6000), 1.6, 1.2, 5000)


def air():
    """Held notes, no hurry. The desk leans them from side to side."""
    notes = []
    for bar, name, i, n in bars("open", "verse", "hook", "ohs", "two", "pre", "hook2", "push", "inside", "spiral", "hook3", "coda", "end"):
        if i % 2 and name not in ("ohs", "spiral") or name == "open" and i < 2 or name == "verse" and i > 10:
            continue
        low, mid = s.chord(bar)
        two = 1 if name in ("ohs", "spiral") else 2
        ps = [mid[0], mid[2], mid[3]] + ([mid[1] + 12] if name in HOOKS or name in ("push", "pre") else [])
        notes += [(s.at(bar) - .08, p, s.long(bar, 0, 4 * two) + .1, .55) for p in ps]
    return fx(instruments.play("pad", notes, SECONDS, seed=7, who="air"), bell(400, -2), shelf(2500, 3))


def bows():
    """A few cellos and violas: a floor from the second hook on, and the tune of the far side."""
    notes = []
    for bar, name, i, n in bars("hook2", "hook3", "push"):
        if i % 2 == 0:
            low, mid = s.chord(bar)
            notes += [(s.at(bar) - .06, p, s.long(bar, 0, 8), v) for p, v in ((low + 12, .62), (low + 19, .5))]
    for i in range(0, 12, 2):
        low, mid = s.chord(s.S("inside", i))
        notes += [(s.at(s.S("inside", i)) - .08, p, s.long(0, 0, 8) + .1, v) for p, v in ((low + 12 if low < 34 else low, .5), (mid[1], .4), (mid[2], .36))]
    for i in range(6):
        low = s.chord(s.S("spiral", i))[0]
        notes.append((s.at(s.S("spiral", i)) - .04, low + 12, s.long(0, 0, 4 if i < 5 else 2.4), .5 + .07 * i))
    return fx(instruments.play("strings", notes, SECONDS, seed=8, who="bows"), bell(300, -1.5))


# ---------------------------------------------------------------- the far side of the bar
MIRROR = {"D": "Dm", "G": "Am", "Bm": "F", "A": "Gm"}


SWELL = [(2, 74, 4.5), (9, 72, 4), (17.5, 76, 3.4), (25.5, 74, 3.4), (33.5, 78, 3.2), (41.5, 76, 2.7), (44, 81, 4)]


def under():
    """below: the whole band, playing the hook without stopping, heard from the top of the swing; and then the ground coming up.
    swell: a guitar with the pick taken off every note, answering as she lets go."""
    b, n, U = s.S("inside"), 18, s.U
    rng, hits, pick, chug, low_ = np.random.default_rng(17), [], [], [], []
    for i in range(n):
        bar = b + i
        low, mid = s.chord(bar)
        hits += [(s.at(bar, q) + rng.normal(0, .0025), what, v) for q, what, v in groove("hook2", i % 4, 16)]
        pick += [(s.at(bar, k / 2) + rng.normal(0, .003), [figure(mid, k) + 12 * (k % 4 == 2)], .7 if k in (0, 3, 6) else .5, U * .5, .4, k % 2 == 0) for k in range(8)]
        root = low + 12 if low < 40 else low
        chug += [(s.at(bar, q), [root, root + 7, *mid[1:]], v, d * U, 0, True) for q, d, v in ((0, 1.4, .85), (1.5, .45, .62), (2, 1.4, .75), (3.5, .45, .6))]
        low_ += [(s.at(bar, k / 2), low, U * .48, .85 if k % 2 == 0 else .7) for k in range(8)]
    kit = small_kit.play(hits, SECONDS, seed=15)
    parts = [(sum(db(v) * kit[k] for k, v in dict(kick=0, snare=-1, hat=1, hat_open=1, clap=-8, tambourine=-7).items() if k in kit), 0),
             (both(electric.amp(electric.strings(pick, s.N, 61, tag="hard", who="below"), 7, "chime", tight=160, push=3, seed=6)), -4),
             (both(electric.amp(electric.strings(chug, s.N, 62, who="below"), 13, "brit", tight=120, push=5, seed=7)), -7), (instruments.play("bass_electric", low_, SECONDS, seed=8, who="below"), -4)]
    a, z = round(s.at(b) * SR), round(s.at(b + n) * SR)
    y = sum(p * db(v - 20 - level(p[a:z])) for p, v in parts).astype("f")
    one = both(y.mean(1))  # from up there it is one small thing in one place
    far = .8 * band(one, 330, 3000) + .75 * room(band(one, 380, 2800), 2.0, 1.5, 2800)
    mid = .8 * band(.5 * one + .5 * y, 170, 5500) + .5 * room(band(y, 250, 4000), 1.4, 1.2, 4000)
    t = np.arange(s.N) / SR
    u = np.clip((t - s.at(b + 12)) / (s.at(b + 17) - s.at(b + 12)), 0, 1) ** 1.3
    u = np.maximum(u, .3 * np.clip((t - s.at(b + 5)) / (s.at(b + 9) - s.at(b + 5)), 0, 1))  # 0 up there, 1 back on the ground
    w = lambda c: np.cos(np.pi / 2 * np.clip(np.abs(u - c) * 2, 0, 1))[:, None].astype("f")
    size = lambda q: db(-20 - level(q[a:z]))
    out = w(0) * far * size(far) + w(.5) * mid * size(mid) + w(1) * y * size(y)
    out *= np.interp(t, [s.at(b) - .02, s.at(b) + .05, s.at(b + 2), s.at(b + n) - .01, s.at(b + n)], [0, .25, 1, 1, 0])[:, None].astype("f")
    tracks = []
    for odd in (0, 1):
        di = electric.strings([(s.at(b, q), [p + K], .6, d * U, 0, True) for q, p, d in SWELL[odd::2]], s.N, 71 + odd, who="swell")
        g = electric.amp(di, 11, "chime", tight=160, push=4, seed=8 + odd)
        e = np.zeros(s.N, "f")
        for q, p, d in SWELL[odd::2]:
            m, c = round(d * U * SR), round(s.at(b, q) * SR)
            v = np.arange(m) / m
            e[c: c + m] = np.sin(np.pi * np.clip(v / 1.1, 0, 1) ** .8) ** 1.4
        tracks.append(both(g * e))
    swell = echo(fx(tracks[0] + tracks[1], bell(2400, -2)), -4, 4, 4)
    return dict(below=out, swell=swell + .7 * room(band(swell, 300, 6000), 2.8, 1.6, 4500))


PLAYERS = dict(drums=drums, big=big, yard=yard, mutes=mutes, crunch=crunch, strum=strum, bass=bass, piano=piano, bells=bells, air=air, bows=bows, under=under)
