"""Who plays: a street at dusk. No drum kit, no synthesiser. Every sound was recorded somewhere (found/SOURCES.json) and is only cut, tuned, stretched and rung.

kick    a car door and a rubber ball        snare  a screen door slamming, a skateboard landing
hat     the sprinkler, a camera, a bicycle  boom   fireworks where a band has cymbals
bass    a porch light's hum, tuned; plucked by a toy guitar strung with elastic
riff    that elastic guitar, high up        strum  a three-string toy
bells   doorbells, a shop's chimes          truck  the ice cream van, playing the hook before anybody has sung it
air     a playground heard through the chord   glass  wine glasses and a blown bottle"""
import numpy as np

from soundings import ledger
from soundings.find.cast import whole
from soundings.players.sampler import Keys, SR, drive_by, hits, pass_, place, ring, strokes, take
from soundings.sound import bell, comp, db, fx, room, shelf, silence, trim
from .score import BOUNCE, KEY, SCORE, STOPS

s, SECONDS = SCORE, SCORE.N / SR
BIG = ("chorus", "chorus2", "chorus3", "climb")
hole = lambda bar, q: any(b == bar and a - .01 <= q < a + n - .3 for b, a, n in STOPS)
bars = lambda *names: [(b, *s.section(b)) for b in range(s.total) if not names or s.section(b)[0] in names]


def ball_at(n):
    return s.at(s.S("ball"), float(BOUNCE[n]))


# ---- the kit
def kick():
    thump = [take("f173009", .33, .42, 0, hi=190, level=-12), take("f82801", .905, .4, 0, hi=170, level=-12)]
    knock = [take("dropball", a - .012, .2, 0, lo=95, hi=3800, level=-20) for a in (11.38, 12.28, 79.47, 87.63, 97.13, 97.56, 1.57)]
    tap = [take("f344709", a - .004, .05, 0, lo=1600, level=-26) for a in (4.43, 5.01, 5.49)]
    ev = []
    for bar, name, k in bars():
        for q, h in {
            "open": [(0, .5), (2, .42)] if 2 <= k < 4 else [(0, .62), (1, .5), (2, .58), (3, .5)] if k >= 4 else [],
            "ride": [(0, .85), (1, .72), (2, .82), (3, .72)],
            "verse": [(0, .85), (2, .8), *([(3.5, .55)] if k % 4 == 3 else [])] if k < 4 else [(0, .88), (1.5, .6), (2, .82), *([(3.5, .6)] if k % 2 else [])],
            "pre": [(0, .85), (1, .75), (2, .82), (3, .78)] if k < 2 else [(q / 2, .7 + .035 * q) for q in range(8)] if k == 2 else [(q / 2, .86) for q in range(5)],
            "verse2": [(0, .85), (2, .76)] if k < 4 else [(0, .88), (1.5, .6), (2, .82), *([(3.5, .6)] if k % 2 else [])],
            "climb": [(0, 1), (1, .85), (2, .95), (3, .85), *([(3.5, .8)] if k % 2 else [])],
            "home": [], "coast": [], "ball": []}.get(name.replace("pre2", "pre"), [(0, 1), (1, .72), (2, .95), (3, .74), *([(3.5, .8)] if k % 2 else [])] if k >= 8 else [(0, 1), (1.5, .78), (2, .95), *([(3.5, .8)] if k % 2 else []), *([(.5, .6)] if name != "chorus" and k % 4 == 2 else [])]):
            if not hole(bar, q):
                ev.append((s.at(bar, q), h))
    a = s.S("coast")
    ev.append((s.at(a), .95)), ev.append((s.at(s.S("home")), 1)), ev.append((s.at(s.S("ball")), 1))
    got = hits([(t, w, h) for t, h in ev for w in ("thump", "knock", "tap") if w != "tap" or h > .7], dict(thump=thump[:1], knock=(knock, 3, 0), tap=tap), SECONDS, seed=2)
    y = got["thump"] * db(3) + got["knock"] * db(-1) + got["tap"] * db(-6)
    return fx(np.repeat(y.mean(1)[:, None], 2, 1), bell(58, 4, .8), bell(300, -4, .8), comp(-16, 4, 6, 70))


def snare():
    slam = [take("screendoor", 4.283, .34, 0, lo=130, level=-16), take("screendoor2", 4.335, .3, 0, lo=130, level=-16), take("shackdoor", 16.985, .3, 0, lo=130, level=-16),
            take("shackdoor", 20.785, .32, 0, lo=130, level=-16)]
    body = [take("f89739", .352, .3, 0, lo=110, hi=900, level=-17)]
    clack = [take("f344709", a - .004, .16, 0, lo=900, level=-18) for a in (4.43, 5.01, 5.49)] + [take("f105053", .0, .18, 0, lo=900, level=-18)]
    ev, ghosts = [], []
    for bar, name, k in bars():
        n = name.rstrip("23")
        if n in ("chorus", "climb"):
            ev += [(bar, 1, .95), (bar, 3, 1)] + ([(bar, 3.5, .7)] if k % 8 == 7 else [(bar, 2, .6), (bar, 2.5, .66), (bar, 3.5, .8)] if (name, k) == ("chorus2", 11) else [])
        elif n == "verse" and k >= 4:
            ev += [(bar, 1, .7), (bar, 3, .74)]
        elif n in ("verse", "ride"):
            ghosts += [(bar, 1, .7), (bar, 3, .75)]
        elif n == "pre":
            ev += [(bar, 1, .6), (bar, 3, .66)] if k < 2 else [(bar, q, .5 + .07 * q) for q in range(4)] if k == 2 else [(bar, q / 2, .52 + .05 * q) for q in range(5)]
    ev = [e for e in ev if not hole(*e[:2])]
    got = hits([(s.at(b, q), w, h) for b, q, h in ev for w in ("slam", "body", "clack")] + [(s.at(b, q), "clack", h) for b, q, h in ghosts], dict(slam=slam, body=(body, 5, 0), clack=clack), SECONDS, seed=3)
    y = got["slam"] * db(-1.5) + got["body"] * db(3) + got["clack"] * db(-8)
    y = fx(y, bell(200, 3, .8), bell(3800, -1, .7), shelf(7000, -1), comp(-18, 4, 4, 80))
    return y + .35 * room(y, .5, .6, 6500)


def hat():
    """The sprinkler plays eighths for the whole song. It was already in time: its own rate is the song's tempo."""
    tick = [take("sprinkler", a - .006, .085, 0, lo=2200, gate=14, level=-20) for a in (.05, .22, .38, .55, .73, .92, 1.10)]
    sweep = [take("sprinkler", a - .004, .05, 0, lo=2600, gate=12, level=-20) for a in (5.82, 5.88, 5.939, 5.998, 6.057, 6.114, 6.177, 6.236)]
    shutter = [take(n, a, .07, 0, lo=2500, level=-22) for n, a in (("f409095", .0), ("f410559", .0))]
    wheel = [take("f433861", a - .004, .045, 0, lo=2500, level=-22) for a in strokes("f433861", 0, 12)[:14]]
    fizz = [take("canopen", 0, .16, 0, lo=4000, level=-22), take("f184789", 0, .2, 0, lo=4000, level=-22)]
    ev, rng = [], np.random.default_rng(4)
    for bar, name, k in bars():
        n = name.rstrip("23")
        if n in ("home", "ball"):
            continue  # those belong to the street: see world.py
        if n == "coast":
            continue
        if n == "verse" and name == "verse" and k == 3:  # "it gets to nine and it loses its place": the ninth tick, then the arm runs back
            ev += [(s.at(bar, q / 6), "sweep", .5 + .02 * q, .5 - q / 24) for q in range(24)]
            continue
        loud_ = dict(open=.5, ride=.55, verse=.48, pre=.7, chorus=.68, climb=.66)[n]
        for e in range(8):
            if not hole(bar, e / 2):
                ev.append((s.at(bar, e / 2), "tick", loud_ * (1 if e % 2 else .84), .12))
        if n in ("chorus", "climb", "pre") or (n == "verse" and k >= 4):
            for e in range(16):
                if not hole(bar, e / 4) and rng.random() < (.96 if n in ("chorus", "climb") else .8):
                    ev.append((s.at(bar, e / 4), "wheel", (.8 if e % 4 == 2 else .5 if e % 2 else .6) * loud_ * (1 if n != "pre" else .7 + .12 * k), -.35))
        if n == "pre" and k >= 2:  # the wheel spins up: slower than the beat at first, then faster than you can count
            t, z = s.at(bar) if k == 2 else 1e9, s.at(bar + 1, 2.4)
            while t < z:
                far = 1 - (z - t) / (z - s.at(bar))
                ev.append((t, "wheel", .35 + .3 * far, .6 - 1.2 * far))
                t += .16 * (.05 / .16) ** far
        if n in ("chorus", "climb"):
            ev += [(s.at(bar, q + .5), "fizz", .8, .3) for q in range(4)]
        elif n in ("verse", "ride"):
            ev += [(s.at(bar, 2.5), "shutter", .8, .45)]
        if n in ("open", "pre", "chorus") and k == s.form[name][1] - 1 or (n == "chorus" and k == 7):
            ev += [(s.at(bar, 3 + q / 6 if n != "open" else 2 + q / 6), "sweep", .5 + .04 * q, .5 - q / 9) for q in range(6 if n != "open" else 12) if not hole(bar, 3 + q / 6)]
    got = hits(ev, dict(tick=tick, sweep=sweep, shutter=shutter, wheel=wheel, fizz=fizz), SECONDS, seed=4)
    y = got["tick"] + got["sweep"] * db(1) + got["wheel"] * db(-9) + got["shutter"] * db(-2) + got["fizz"] * db(-6)
    return fx(y, bell(4500, -3, .7), shelf(9000, -1))


def boom():
    """Fireworks where a band would have a crash cymbal: the burst on the beat, the crackle after it."""
    a = take("f335983", 1.525, 3.0, 0, lo=70, level=-16, fade=.6)
    b = take("f394174", .0, 2.0, 0, lo=70, level=-16, fade=.6)
    c = take("f140723", 1.44, .66, 0, lo=70, level=-16, fade=.3)
    up = take("f140723", .1, 1.32, 0, lo=500, hi=2600, level=-36, fade=.02)  # far off: close, a rocket going up is a squeaky wheel
    up2 = take("f140721", .08, .94, 0, lo=500, hi=2600, level=-34, fade=.02)
    ev = []
    for name in ("chorus", "chorus2", "chorus3"):
        b0 = s.S(name)
        ev += [(s.at(b0), "a", 1, -.2), (s.at(b0, .02), "b", .9, .3), (s.at(b0 + 8), "b", .9, .35)] + ([(s.at(b0 + 4), "c", .8, -.5)] if name != "chorus" else [])
        ev.append((s.at(b0) - 1.34 - s.U * 1.35, "up", .9, .4)) if name != "chorus3" else None
    b0 = s.S("climb")
    ev += [(s.at(b0 + 2 * i, 0), "abab"[i], 1, (-.5, .5, -.3, .3)[i]) for i in range(4)] + [(s.at(b0 + 2 * i + 1, 0), "c", .8, (.6, -.6, .5, -.5)[i]) for i in range(4)]
    ev += [(s.at(b0 + 2 * i) - 1.0, "up2", .75, (.6, -.6, .5, -.4)[i]) for i in range(1, 4)]
    ev += [(s.at(s.S("home")), "a", 1, 0), (s.at(s.S("ball")), "b", .9, 0), (s.at(s.S("coast")), "c", .9, -.3)]
    got = hits(ev, dict(a=[a], b=[b], c=[c], up=[up], up2=[up2]), SECONDS, seed=5)
    y = sum(got.values())
    return y + .5 * room(y, 2.4, 1.2, 5200)


# ---- the notes
def elastic(level=-18):
    return [take("f173047", .208, 1.6, 50.6, level=level), take("f173048", .1, 1.6, 49.7, level=level), take("f173054", .15, 1.2, 48.2, level=level)]


def bass():
    """The hum of a porch light is 120 Hz and never moves. Slowed to the note it is a bass; the elastic guitar gives it a finger."""
    lamp = Keys([take("lighthum", 8, 14, 47.41, hold=(1, 13), level=-16)], attack=.004, release=.05, tilt=4, name="bass")
    pluck = Keys(elastic(), attack=.001, release=.06, tilt=5, name="bass")
    long_, short = [], []
    for bar, name, k in bars("verse2", *BIG):
        low = s.chord(bar)[0]
        low = low + 12 if low < 28 else low
        nxt = s.chord(bar + 1)[0]
        beats = [(0, 1.4, 0), (1.5, .9, 0), (2.5, .45, 0), (3, .45, 12), (3.5, .45, nxt - low if k % 4 == 3 and abs(nxt - low) < 8 else 0)]
        if name == "verse2":  # after a chorus the verse keeps the floor: long, soft, one note a bar
            beats = [(0, 2.8, 0), (3.5, .4, 0)]
        if name in ("chorus3", "climb"):
            beats = [(e / 2, .42, 12 if e in (3, 6) else 0) for e in range(8)]
        for q, d, up in beats:
            hard = .95 if q == 0 else .8
            long_.append((s.at(bar, q), low + up, s.long(bar, q, d), hard)), short.append((s.at(bar, q), low + up, min(.4, s.long(bar, q, d)), hard))
    y = fx(lamp.play(long_, SECONDS, seed=1), bell(90, 3, .8)) * db(-1)
    y = pass_(y, hi=300, order=3) + pass_(pluck.play(short, SECONDS, seed=2), lo=60, hi=900, order=1) * db(-4)
    y = np.repeat(y.mean(1)[:, None], 2, 1)
    return fx(np.tanh(.7 * y / .25) * .25 / .67, comp(-20, 4, 8, 80))


RIFF = [(0, 0), (1, 0), (1.5, 2), (2.5, 1), (3.5, 0), (4.5, 0), (5, 2), (6, 1), (7, 1), (7.5, 3)]  # (beat in two bars, which chord note): straight, a skipping rope


def riff():
    pl = Keys(elastic(), attack=.001, release=.05, tilt=8, name="riff", detune=.06)
    ev = []
    for bar, name, k in bars("open", "ride", "verse", "verse2", "pre", "pre2", *BIG):
        if name == "open" and k < 4 or name in ("pre", "pre2") and k > 2 or name == "verse2" and k < 4:
            continue
        low, mid = s.chord(bar)
        root = 48 + (low - 48) % 12 - (12 if (low % 12) > 7 else 0)
        third = next(d for d in (3, 4) if (low + d) % 12 in {m % 12 for m in mid} | {(low + 4) % 12})
        third = 3 if (low + 3) % 12 in {m % 12 for m in mid} else 4
        deg = [0, third, 7, 12]
        for q, j in RIFF:
            if (q >= 4) == bool(k % 2):
                up = 12 if name in BIG else 0
                ev.append((s.at(bar, q % 4), root + deg[j] + up, s.long(bar, q % 4, .8), (.92 if q % 4 == 0 else .76) * (.75 if name == "open" else 1), -.3))
    return fx(pl.play(ev, SECONDS, seed=3), bell(200, -3, .8), bell(1800, 4, .7), comp(-22, 3, 5, 70))


def strums():
    """Three strings, somebody's first instrument. In choruses it is the whole rhythm guitar section, twice, one at each side."""
    bank = [take(f"vstrum{i:02d}", 0, 2.2, None, level=-18) for i in range(1, 39)]
    for i, q in enumerate(bank):  # a string's octave can fool the ear: say it
        q.root = [50, 50, 52, 52, 54, 54, 55, 55, 57, 57, 59, 59, 61, 61, 62, 62, 69, 69, 81, 81, 71, 71, 73, 73, 74, 74, 64, 64, 76, 76, 66, 66, 78, 78, 67, 67, 79, 79][i] + .02
    out = {}
    for side, seed in ((-.8, 5), (.8, 6)):
        k_, rng, ev = Keys(bank, attack=.001, release=.05, tilt=9, name="strum"), np.random.default_rng(seed), []
        for bar, name, k in bars():
            low, mid = s.chord(bar)
            top = [m + (12 if m < 57 else 0) for m in mid]
            n = name.rstrip("23")
            if name == "climb":  # only at the very end, when everybody is out in the street with whatever they can play
                for e in range(8):
                    down = e % 2 == 0
                    for j, m in enumerate(sorted(top)[:4] if down else sorted(top, reverse=True)[:3]):
                        ev.append((s.at(bar, e / 2) + .005 * j + rng.normal(0, .003), m, s.long(bar, e / 2, .62), (.86 if e in (0, 3, 6) else .62) * rng.uniform(.92, 1.05), side))
            elif n == "verse" and k >= 4:
                fig = [0, 2, 1, 2, 3, 2, 1, 2] if side < 0 else [3, None, 2, None, 1, None, 2, None]
                for e, j in enumerate(fig):
                    if j is not None:
                        ev.append((s.at(bar, e / 2) + rng.normal(0, .003), sorted(top)[j] + (12 if side > 0 else 0), s.long(bar, e / 2, .9), (.62 if e % 4 == 0 else .46) * rng.uniform(.9, 1.05), side * .7))
            elif n == "pre" and k < 3:
                for e in range(0, 8, 2 if k < 2 else 1):
                    for j, m in enumerate(sorted(top)[:3]):
                        ev.append((s.at(bar, e / 2) + .005 * j, m, s.long(bar, e / 2, .5), .5 + .08 * k + .02 * e, side))
        out[seed] = k_.play(ev, SECONDS, seed=seed)
    return fx(out[5] + out[6], bell(250, -3, .8), bell(2600, 3, .7), shelf(8000, 2), comp(-22, 2.5, 6, 80))


def porch():
    """Every porch light on the street, each tuned to one note of the chord and flicked on and off in straight eighths. A mains hum has all the edge of a
    synthesiser and it is only a bulb. Closed and small in the verse; the shade comes off as the chorus nears."""
    lamp = Keys([take("lighthum", 8, 14, 47.41, hold=(1, 13), level=-18)], attack=.003, release=.045, tilt=2, name="porch", detune=.07)
    out, cut = {-.75: [], .75: []}, np.full(s.N // 480 + 2, 500.)
    for bar, name, k in bars("ride", "verse", "pre", "verse2", "pre2", *BIG):
        n = name.rstrip("23")
        if n == "verse" and k < 4:
            continue
        low, mid = s.chord(bar)
        a, z = int(s.at(bar) * 100), int(s.at(bar + 1) * 100)
        frm, to = dict(ride=(700, 900), verse=(480 + 70 * k, 550 + 70 * k), pre=(900 + 700 * k, 1600 + 700 * k), chorus=(3000, 3000), climb=(3600, 4200))[n]
        cut[a: z] = np.linspace(frm, to, z - a)
        for e in range(8):
            if hole(bar, e / 2):
                continue
            for j, m in enumerate(sorted(mid)):
                side = (-.75, .75)[j % 2]
                hard = (1 if e in (0, 3, 6) else .72) if n in ("chorus", "climb") else (.85 if e % 2 == 0 else .6)
                out[side].append((s.at(bar, e / 2), m - (12 if m > 66 else 0) + (12 if n == "climb" and j == 0 else 0), s.long(bar, e / 2, .36 if n != "chorus" else .42), hard, side))
    y = sum(lamp.play(row, SECONDS, seed=40 + i) for i, row in enumerate(out.values()))
    y = np.tanh(.6 * y / .2) * .2 / .62
    wide, soft = pass_(y, hi=3000, order=2), pass_(y, hi=650, order=2)
    open_ = np.interp(np.arange(s.N), np.arange(len(cut)) * 480, np.clip(np.log(cut / 420) / np.log(4800 / 420), 0, 1)).astype("f")[:, None]
    return fx(soft * (1 - .6 * open_) + (wide - soft) * open_ ** 1.3, bell(300, -4, .8), bell(1500, 2, .8))


def doorbells(level=-18):
    return [take("doorchime", .285, .43, 75.3, level=level, fade=.05), take("doorchime", .715, 1.8, 71.4, level=level, fade=.3), take("f361564", .015, .28, 78.5, level=level, fade=.05),
            take("f361564", .295, 1.5, 74.4, level=level, fade=.3), take("f110165", .05, 1.6, 77.6, level=level, fade=.4), take("f110165", 2.59, 1.8, 73.3, level=level, fade=.4)]


CALL = [(0, 0, 1.4), (1.5, 1, 1.4), (3.5, 0, 1.4), (5, 1, 2.4)]  # beats, first or second note, beats long: "YE-et ... YE-et"


def bells():
    """Doorbells ring the hook with the singer: every "yet" is somebody else's front door."""
    door, shop = Keys(doorbells(), rings=True, tilt=6, name="bells"), Keys([take("storechimes", .135, 2.6, 71.35, level=-18, fade=.5)], rings=True, tilt=6, name="bells")
    tube = Keys([take(f"vtube{i}", 0, 1.6, r, level=-20, fade=.3) for i, r in ((4, 96.0), (5, 98.13), (6, 100.14), (8, 91.23), (3, 95.08))], rings=True, tilt=6, name="bells")
    ev, low, hi = [], [], []
    for name in ("chorus", "chorus2", "chorus3"):
        b = s.S(name)
        for start_, notes in ((0, (79, 76)), (4, (79, 76))):
            for q, j, d in CALL:
                n = notes if not (start_ == 4 and q >= 3) else (83, 79)
                ev.append((s.at(b + start_, q), n[j] + KEY, 1, .85 if j == 0 else .7, (-.45, .45)[int(q >= 3)]))
        for bar in range(b, b + s.form[name][1]):  # an arpeggio only in the long second half, and only later on
            k = bar - b
            if name != "chorus" and (k >= 8 or name == "chorus3"):
                m = sorted(x + 24 for x in s.chord(bar)[1])
                for e in range(8):
                    hi.append((s.at(bar, e / 2), m[(0, 2, 1, 3, 2, 1, 3, 2)[e]] + (12 if e == 3 else 0), 1, .5 if e % 2 else .62, .55 * (-1) ** e))
    for i, (hi_, lo_) in enumerate(((79, 76), (82, 79), (85, 82), (88, 85))):
        b = s.S("climb", 2 * i)
        for q, j, d in CALL:
            ev.append((s.at(b, q), (hi_, lo_)[j] + KEY, 1, .8 if i > 1 else .9, (-.5, .5)[int(q >= 3)])), low.append((s.at(b, q), (hi_, lo_)[j] - 12 + KEY, 1, .8, 0))
        for bar in (b, b + 1):
            m = sorted(x + 24 for x in s.chord(bar)[1])
            hi += [(s.at(bar, e / 2), m[(0, 2, 1, 3, 2, 1, 3, 2)[e]], 1, .4, .55 * (-1) ** e) for e in range(8)]
    b = s.S("ride")
    ev += [(s.at(b, 0), 79 + KEY, 1, .7, -.5), (s.at(b, 1.5), 76 + KEY, 1, .6, -.5)]
    for b in (s.S("verse"), s.S("verse2")):  # the street answers the ends of her lines, a few times
        for bar, q, n in ((1, 1.5, (79, 76)), (5, 1.5, (76, 72)), ):
            ev += [(s.at(b + bar, q), n[0] + KEY, 1, .5, .6), (s.at(b + bar, q + 1), n[1] + KEY, 1, .42, .6)]
    y = door.play(ev, SECONDS, seed=7) + shop.play(low, SECONDS, seed=8) * db(-3) + tube.play(hi, SECONDS, seed=9) * db(-7)
    return y + .3 * room(y, 1.6, 1.0, 6000)


HOOK = [(0, 67), (1.5, 64), (3.5, 67), (5, 64), (8, 67), (9, 64), (9.5, 62), (10, 64), (11, 62), (11.5, 60), (12, 60)]  # what the van plays: the chorus, before there is one


def truck():
    """The ice cream van: chimes through a tin horn on the roof, really driving. Two streets over in the first pre-chorus, one street over in the second."""
    tin = Keys([take("storechimes", .135, 1.2, 71.35, level=-18, fade=.3), take("doorchime", .715, 1.0, 71.4, level=-18, fade=.3)], rings=True, tilt=3, name="truck")
    out = silence(s.N)
    for name, start_, stop, path in (("pre", -2, 3.6, lambda t: (-60 + 9 * t, 34)), ("pre2", -1, 3.6, lambda t: (-30 + 8.5 * t, 7))):
        t0, bar = s.at(s.S(name) + start_), s.S(name) + start_
        long_ = s.at(s.S(name) + stop) - t0
        row = []
        for q, m in HOOK * 2:
            q = q + (16 if len(row) >= len(HOOK) else 0)
            if s.at(bar, 0) + q * s.U < t0 + long_ - .3:
                row.append((q * s.U + .02, m + KEY + 12 + (2 if (q % 16) in (9.5, 11) else 0), .5, .8, 0))
        y = tin.play(row, long_ + 1.5, seed=11)
        y = pass_(pass_(np.tanh(3 * y / .1) * .1, lo=600, order=3), hi=4200, order=2)
        y = drive_by(y, path, near=7, dull=60)
        y = y + .6 * room(y, 1.9, 1.3, 3500)
        place(out, trim(y, .4, .5), t0)
    return out


def spans(which, up=0, notes=None):
    """[(from, to, notes)] with neighbouring bars on one chord joined."""
    out = []
    for bar, name, k in which:
        m = [x + up for x in (notes(bar) if notes else s.chord(bar)[1])]
        if out and out[-1][2] == m and abs(out[-1][1] - s.at(bar)) < .01:
            out[-1] = (out[-1][0], s.at(bar + 1), m)
        else:
            out.append((s.at(bar), s.at(bar + 1), m))
    return out


def air():
    """A school playground at the far end of the street, heard through strings tuned to the chord. The children supply the rhythm; the chord is ours."""
    n = s.N
    kids = np.concatenate([whole("playground"), whole("playing"), whole("schoolyard")])
    kids = pass_(np.tile(kids, (int(n / len(kids)) + 1, 1))[:n], lo=250, order=2)
    e = np.sqrt(np.convolve((kids ** 2).mean(1), np.ones(9600) / 9600, "same") + 1e-9)
    kids = kids / e[:, None].astype("f") * .08  # even, so that every bar has a crowd in it
    use = bars("open", "ride", "verse", "pre", "chorus", "verse2", "pre2", "chorus2", "chorus3", "climb")
    y = ring(kids, spans(use), SECONDS, decay=1.1, partials=8, slope=4.5, seed=1)
    y += db(-5) * ring(kids, spans([b for b in use if b[1] in BIG], 12), SECONDS, decay=.8, partials=5, slope=5, seed=2)
    ticks = silence(n)  # and the sprinkler through the same strings: eighths that change chord
    tk = [take("sprinkler", a - .006, .06, 0, lo=1200, gate=14, level=-14) for a in (.05, .22, .38, .55, .73, .92, 1.10)]
    ev = [(s.at(bar, e / 2), "t", (.95 if e in (0, 3, 6) else .62) * (.5 + .1 * k if name == "open" else 1), (-1) ** e * .5) for bar, name, k in bars("open", "ride", "verse", "pre", "verse2", "pre2") for e in range(8)
          if not hole(bar, e / 2) and not (name == "open" and k < 3) and not (name == "verse" and k == 3)]
    ticks += hits(ev, dict(t=tk), SECONDS, seed=6)["t"]
    pulse = ring(ticks, spans(use, 12), SECONDS, decay=.42, partials=6, slope=3.5, seed=3)
    for bar, q, d in STOPS:  # nothing rings through a stop
        a, z = round(s.at(bar, q) * SR), round(s.at(bar, q + d) * SR)
        y[a: z] *= 0
    return dict(air=fx(y, bell(350, -2, .8), shelf(6000, 3)), pulse=fx(pulse, shelf(5000, 3)))


def glass():
    """Wine glasses and a blown bottle: the slow thing under the fast ones."""
    cup = Keys([take(f"vglass{i}", a, 7, r, hold=(1.2, 6.8), level=-20) for i, a, r in ((1, 2, 75.25), (2, 1.5, 77.88), (3, 1, 82.57), (4, 1, 86.09))], attack=.25, release=.5, tilt=4, name="glass")
    jug = Keys([take("f268586", 1.0, 2.4, 70.15, hold=(.4, 2.3), lo=280, level=-20)], attack=.08, release=.25, tilt=4, name="glass", detune=.03)
    a, b, rng = [], [], np.random.default_rng(12)
    for t0, t1, m in spans(bars("pre", "pre2", "coast", *BIG)):
        for j, x in enumerate(sorted(m)):
            a.append((t0 + rng.uniform(0, .02), x + 12, t1 - t0 - .05, .8, (-.7, .7, -.35, .35)[j % 4]))
            b.append((t0 + rng.uniform(0, .012), x, t1 - t0 - .08, .8, (.6, -.6, .3, -.3)[j % 4]))
    return cup.play(a, SECONDS, seed=13) + jug.play(b, SECONDS, seed=14) * db(1)


PLAYERS = dict(kick=kick, snare=snare, hat=hat, boom=boom, bass=bass, riff=riff, porch=porch, strum=strums, bells=bells, truck=truck, air=air, glass=glass)
