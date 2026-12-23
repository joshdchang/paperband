"""One house. Everything is in it, or outside it."""
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings import SR
from soundings.measure import power, strongest
from soundings.mixer import Hand, Room, finish, load, total
from soundings.measure import level
from soundings.sound import band, bell, comp, db, fx, open_out, room, shelf, spread, tame
from . import SLUG, TITLE
from .score import SCORE, SLAM

at, S, N, U, TOTAL = SCORE.at, SCORE.S, SCORE.N, SCORE.U, SCORE.total
DESK = Hand(SCORE)
VOICES = ("lead",)

# A little of one worn tape under whatever holds a note.
WORN = ("piano", "strings", "pad", "far", "glow", "choir")
TONE = dict(
    lead=lambda: fx(load("lead"), bell(3000, 1.2), shelf(7000, 1.5)),
    choir=lambda: load("choir"), riff=lambda: load("riff"), descant=lambda: load("descant"), far=lambda: load("far"),
    low=lambda: fx(load("low"), bell(260, -4.0, .7), bell(2300, 1.5, .7), shelf(6000, 1.0)),
    high=lambda: fx(load("high"), bell(300, -2.0), bell(2300, 1.5, .7), shelf(6000, 1.0)),
    answer=lambda: fx(load("answer"), bell(320, -3.0), shelf(5000, 1.5)),
    glow=lambda: load("glow"), doubles=lambda: fx(load("doubles"), bell(300, -2), bell(3000, 1.5)), broad=lambda: fx(load("broad"), bell(270, -2.5, .8)),
    wall=lambda: np.stack([load("walll").mean(1), load("wallr").mean(1)], 1),
    piano=lambda: fx(band(load("piano"), 70, 9500), bell(300, -1.8), bell(2400, .8)),
    strings=lambda: spread(fx(band(load("strings"), 90, 9000), bell(480, -1.6), shelf(4200, .8)), 1.25),
    pad=lambda: spread(band(load("pad"), 160, 5200), 1.4),
    bells=lambda: band(load("bells"), 900, 12000),
    boom=lambda: load("boom"), finger=lambda: band(load("finger"), 60, 4500),
    kick=lambda: fx(band(load("kick"), 30, 7000), bell(75, 1.5), bell(270, -3.5), bell(3200, 1.5), comp(-14, 2.2, 14, 90)),
    snare=lambda: fx(load("snare") + load("clap") * db(4), bell(190, 1.8), shelf(6000, -1.5), comp(-18, 2.4, 6, 95)),
    small=lambda: tame(load("rim") * db(4), .25) + tame(load("hat") * db(7), .1),
    ticks=lambda: load("ticks"), deep=lambda: fx(load("tom") + load("mallet") * db(1.5), bell(330, -2.5)),
    light=lambda: load("light"),
)

STOPS = ((S("land"), -.95), (S("c1"), -2.0), (S("c2"), -2.0), (S("c3"), -2.0), (SLAM, -.5))
WALL = ("low", "high", "answer", "piano", "strings", "broad", "wall", "choir", "riff", "doubles")  # everything that should lean on everything else
BODY = ("doubles", "broad", "wall", "low", "high", "answer", "strings", "pad", "finger", "boom", "kick", "snare", "small", "ticks", "deep", "bells")

QUIET = -60
LEAN = [(0, QUIET), (S("land"), -10), (S("v1"), -14), (S("p1"), -10), (S("c1"), -4), (S("post"), -5), (S("v2"), -13), (S("p2"), -9), (S("c2"), -3), (S("bridge"), -8), (S("c3"), -8), (SLAM, -2), (S("c4", 6), QUIET)]
DRUMROOM = [(0, QUIET), (S("land"), -4), (S("v1"), QUIET), (S("c1"), 0), (S("post"), 0), (S("v2"), QUIET), (S("c2"), 1), (S("bridge"), 0), (SLAM, 2.5), (S("c4", 6), QUIET)]
# How big each part of the song is allowed to be.
SIZE = [(0, 1.5), (S("land"), 1), (S("v1"), 0), (S("p1"), -.4), (S("c1"), .2), (S("post"), .5), (S("v2"), -.2), (S("p2"), 0), (S("c2"), .8), (S("bridge"), -.8), (S("bridge", 6), 0), (S("c3"), -.4), (SLAM, 1.6), (S("c4"), 2.2), (S("c4", 6), -.3), (S("out"), 0)]
HALL = dict(doubles=.4, broad=.5, wall=.3, lead=.3, choir=.55, riff=.5, descant=.8, far=.35, low=.2, high=.2, answer=.3, glow=.42, piano=.34, strings=.45, pad=.4, bells=.7, back=.2, snare=.34, small=.5, ticks=.5, deep=.22, light=.5)
NEAR = dict(low=.4, high=.4, lead=.35, snare=.4, small=.7, ticks=.8, piano=.3, glow=.5)
UNDER = dict(low=-6, high=-6, answer=-9.5, piano=-8.5, strings=-7.5, pad=-13, finger=-9, boom=1.5, kick=1.5, snare=-3, small=-17, ticks=-15.5, deep=-7, bells=-21, choir=-3, riff=-2.5, descant=-10, far=-9, glow=-7.5, doubles=-5, broad=-6, wall=-8)
# Where each part is measured against the singer in the first chorus: (section, beats).
WHERE = dict(low=("c1", 28), high=("c3", 28), answer=("c2", 28), piano=("c1", 28), strings=("c2", 28), pad=("p1", 14), finger=("c1", 28), boom=("c1", 28), kick=("c1", 28), snare=("c1", 28), small=("c2", 28),
             ticks=("c1", 28), deep=("c1", 28), bells=("post", 14), choir=("c1", 28), riff=("post", 14), descant=("c4", 22), far=("intro", 14), glow=("intro", 14), doubles=("c2", 28), broad=("c2", 28), wall=("c2", 28))
RIDES = dict(
    lead=DESK.held((0, 1.2), (S("p1") - .2, .8), (S("c1") - .2, 1.2), (S("v2") - .2, 1.4), (S("p2") - .2, 1), (S("c2") - .2, 2.2), (S("bridge") - .1, 1.4), (S("c3") - .2, 1.8), (SLAM - .2, 3.2), (S("c4") - .2, 4), (S("c4", 6) - .1, -1.5)),
    low=DESK.held((0, 0), (S("v1"), 2), (S("p1"), 1), (S("c1"), 1), (S("post"), 1.5), (S("v2"), 1.5), (S("c2"), 1)),
    high=[(0, 0), (S("bridge"), 2), (S("bridge", 6), 0), (SLAM, 1), (S("c4"), 1.5), (S("out"), 5), (TOTAL, 5)],
    answer=DESK.held((0, 3), (S("c2"), 3), (SLAM, 3.5)),
    piano=DESK.held((0, 4), (S("land"), 4), (S("v1"), 3.5), (S("p1"), 2.5), (S("c1"), 1.8), (S("post"), 1.5), (S("v2"), 3.8), (S("p2"), 2.5), (S("c2"), .5), (S("bridge"), 4), (S("bridge", 6), 2), (S("c3"), 6), (SLAM, 1), (S("c4", 6), 5)),
    strings=DESK.held((0, 5.5), (S("land"), 1.5), (S("v1"), 4), (S("p1"), 2), (S("c1"), 3), (S("post"), 3), (S("v2"), 4), (S("p2"), 2), (S("c2"), 1.5), (S("bridge"), 3), (S("bridge", 6), 2), (S("c3"), 3), (SLAM, 2), (S("c4"), 2.5)),
    broad=DESK.held((0, 0), (S("c1"), -1), (S("c2"), 0), (S("bridge"), -1), (SLAM, .5), (S("c4"), 1)),
    wall=DESK.held((0, 0), (S("c1"), -1), (S("c2"), 0), (SLAM, 0), (S("c4"), .5)),
    pad=[(0, 4), (S("p1"), 2), (TOTAL, 1)],
    boom=DESK.held((0, 0), (S("land"), -2), (S("v1"), -7), (S("v1", 4), -6.5), (S("p1"), -5.5), (S("c1"), -.6), (S("v2"), -6), (S("p2"), -5), (S("c2"), -.3), (S("bridge"), -3), (SLAM, 2)),
    kick=DESK.held((0, 0), (S("land"), 0), (S("v1"), -4), (S("p1"), -3), (S("c1"), -.3), (S("post"), -1), (S("v2"), -3), (S("p2"), -3), (S("c2"), 0), (SLAM, .5)),
    snare=DESK.held((0, 0), (S("c1"), 1), (S("post"), 1), (S("v2"), 0), (S("c2"), 1.5), (SLAM, 2)),
    deep=DESK.held((0, 0), (S("c1"), 2), (S("bridge"), 4), (S("c3"), 4), (SLAM, 3)),
    ticks=[(0, 1), (S("c1"), 0), (TOTAL, 0)],
    glow=DESK.held((0, 0), (S("land"), 1.5), (S("v1"), 4), (S("p1"), 2), (S("post"), -.5), (S("v2"), 4), (S("c2"), 1.5), (S("out"), 1), (S("out", 4), 3)),
    choir=DESK.held((0, 0), (S("c1"), 0), (S("c2"), 1), (S("c3"), 3.4), (SLAM, 1.8), (S("c4"), 2)),
    riff=DESK.held((0, 0), (S("c4"), -1.5)),
    far=DESK.held((0, 0), (S("land"), 1), (S("out"), 0)),
)


def breaths_in(x, g, loud):
    """Chords drawn in backwards. The source is people and strings, so it blooms instead of scraping."""
    def mixture(weights, bar):
        a = round((at(bar) + .05) * SR) // DESK.grid * DESK.grid
        n = round(3.2 * U * SR)
        return sum(w * DESK.lay(x[k][a:a + n].copy(), g[k], a) for k, w in weights.items())
    back = np.zeros((N, 2), "f")
    pull = lambda src, arrive, source, beats, gain, pan=0.0, **k: DESK.backwards(back, mixture(src, source), arrive, beats, loud * db(gain), pan, **k)
    choir = dict(choir=1, strings=.7, piano=.5)
    small = dict(piano=1, glow=.8, pad=.5)
    pull(small | dict(low=.5), S("land"), S("land"), 3.4, -5, seconds=4.6)
    pull(choir, S("land"), S("c1"), 2.2, -9, .3, seconds=5, half=True)
    for sec, v in (("c1", -4.5), ("c2", -3.5), ("c3", -3.5)):
        pull(choir, S(sec), S(sec), 2.6, v)
        pull(choir, S(sec), S(sec), 1.3, v - 5, -.4, half=True, seconds=2.6)
        for k, pan in ((2, -.55), (4, .55), (6, 0)):
            pull(choir, S(sec, k), S(sec, k), 1.5, v - 5.5, pan)
    pull(choir, S("c3"), S("c3"), 7.5, -9, dark=4500, seconds=6)
    pull(choir | dict(broad=.8), SLAM, SLAM, 4.5, -3, seconds=5)
    pull(choir, SLAM, SLAM, 1.6, -7, -.4, half=True, seconds=2.6)
    pull(choir, S("c4"), S("c4"), 2.2, -3.5)
    for k in range(4):  # zoop, zoop, zoop, in the holes the second hook leaves
        for q, pan in ((.75, -.7), (1.5, .7), (2.5, -.2)):
            pull(dict(riff=1, piano=.4), S("post", k), S("post", k), .72, -10, pan, beat=q, seconds=1.8)
    pull(small, S("v2"), S("v2"), 2, -9, .4)
    pull(choir, S("bridge"), S("c3"), 3, -8, -.3, half=True)
    pull(small, S("bridge", 4), S("bridge", 4), 2.5, -9, .3)
    return back


def build():
    x = DESK.tones(TONE, WORN)
    piece = lambda name, bar, beats: x[name][round(at(bar) * SR):round((at(bar) + beats * U) * SR)]
    vr = strongest(piece("lead", S("c1"), 28), .4)
    g = {}
    for k in x:
        base = vr * db(UNDER[k]) / max(1e-6, strongest(piece(k, S(WHERE[k][0]), WHERE[k][1]), .4)) if k in WHERE else 1.0
        g[k] = (db(DESK.ride(*RIDES[k])) if k in RIDES else DESK.flat()) * float(base)
    x["back"], g["back"] = breaths_in(x, g, vr), DESK.flat()

    # The stops. The band lets go together; nothing but the singer, the breath in, and the switch.
    for k in x:
        if k in ("lead", "back", "light"):
            continue
        hold = DESK.flat()
        floor = .035 if k in ("strings", "far", "pad", "descant") else 0.0
        for bar, beat in STOPS:
            a, z, f = at(bar, beat), at(bar) - .003, .09 if floor else .035
            hold = np.minimum(hold, np.interp(DESK.clock, [a - f, a, z, z + .002], [1, floor, floor, 1]))
        if k in BODY:  # on the last "I know it's not for me" the band is simply gone
            a = at(S("c4", 6))
            hold *= np.interp(DESK.clock, [a, a + .25, at(S("out")) - .002, at(S("out"))], [1, 0, 0, 1]) ** 2
        g[k] = g[k] * hold.astype("f")

    kick = np.sqrt(power(x["kick"], 240)) * g["kick"][::5][: N // 240]
    duck = DESK.follow(np.clip(kick / .2, 0, 1), .15, 240)
    voice = np.sqrt(power(x["lead"], 480)) * g["lead"][::10][: N // 480]
    singing = np.interp(DESK.clock, (np.arange(len(voice)) + .5) * .01, np.convolve(np.clip(voice / (.45 * vr), 0, 1), np.ones(14) / 14, "same"))
    for k, amount in dict(low=1.6, high=1.6, answer=2.4, piano=2.2, strings=3, pad=4, choir=2.0, riff=1.4, descant=2, back=1.5, boom=1.2, finger=2.0, broad=3, wall=3, doubles=1).items():
        g[k] = g[k] * db(-amount * duck)
    for k, amount in dict(low=1.2, high=1.2, answer=2, piano=1, strings=1.2, choir=2, glow=1.5, broad=2.4, wall=2.4).items():
        g[k] = g[k] * db(-amount * singing).astype("f")

    # The switch goes off and takes the house with it.
    off = at(S("out", 4), 4.75) + .02
    dark = np.interp(DESK.clock, [off, off + .03], [1, 0]).astype("f")

    # The opening starts as a small dark window a long way off, and it opens. The close notes are the only thing near.
    window = DESK.bend((0, .03), (1, .12), (2, .34), (2.8, .55), (3.4, .95), (3.7, 1), (S("out"), 1), (S("out", 1), .3), (S("out", 3), .06), (TOTAL, .02))
    width = DESK.bend((0, .15), (1.2, .45), (2.4, .85), (3.4, 1.35), (3.72, 1.4), (4, 1), (S("out"), 1), (S("out", 2), .5), (TOTAL, .2))
    rise = db(DESK.bend((0, -5), (1, -3.2), (2, -1.6), (3, 0), (3.6, 2.4), (3.74, 2.8), (4, 0), (TOTAL, 0)))
    ends = [(0, round(at(S("v1")) * SR) // DESK.grid * DESK.grid), (round(at(S("out"), -1) * SR) // DESK.grid * DESK.grid, N)]

    def house(k, a, z):
        y = x[k][a:z]
        w = DESK.draw(window, a, z - a)
        y = band(y, 60, 900, 1) * (1 - w) + y * w
        return open_out(y, DESK.draw(width, a, z - a)) * DESK.draw(rise, a, z - a)

    # One guitar near the middle in the verses; a player on each side when it is meant to be big.
    pans = dict(low=DESK.held((0, -.3), (S("c1"), -.82), (S("post"), -.35), (S("c2"), -.82), (S("bridge"), -.35)), high=DESK.held((0, -.35), (SLAM, -.82), (S("out"), -.3)), answer=[(0, .82), (TOTAL, .82)])

    def place(k):
        y = x[k]
        if k in ("strings", "pad", "far"):
            for a, z in ends if k == "far" else ends[:1]:
                q = house(k, a, z)
                if k == "far":
                    wet = room(band(q[::-1].copy(), 180, 4200), 5.0, 1.4, 3600)[::-1]
                    q = .55 * q + 1.1 * wet * float(strongest(q, .4) / max(1e-6, strongest(wet.copy(), .4)))
                y[a:z] = q
        DESK.lay(y, g[k] * (dark if k != "light" else 1))
        if k in pans:
            y = np.roll(y, 288, 0) if k == "answer" else y
            side = DESK.ride(*pans[k])
            DESK.lay(y[:, :1], np.sqrt(1 - side))
            DESK.lay(y[:, 1:], np.sqrt(1 + side))
        return y

    with ThreadPoolExecutor(4) as crew:
        out = dict(zip(x, crew.map(place, x)))

        # One hall for the whole song, and a small room for what is close.
        def lean():
            """The whole band squeezed hard and tucked under itself, so the sound does not sag between the drums."""
            y = total({k: out[k] for k in WALL})
            a, z = (round(at(S(q)) * SR) for q in ("c2", "bridge"))
            y *= float(db(-18 - level(y[a:z])))
            return fx(y, comp(-32, 6, 6, 130), bell(300, -3.5, .7), bell(1500, -2, .7)), a, z

        def drumroom():
            y = room(band(out["snare"] + .8 * out["deep"] + .3 * out["kick"], 90, 7000), 1.5, 1.2, 5200)
            a, z = (round(at(S(q)) * SR) for q in ("c2", "bridge"))
            y *= float(db(-18 - level(y[a:z])))
            return fx(y, comp(-28, 5, 4, 160)), a, z
        leaning, drums = crew.submit(lean), crew.submit(drumroom)
        hall = crew.submit(Room(3.8, 1.3, 4800, 200, 7000).fed, out, HALL, N)
        near = crew.submit(Room(.6, .5, 6200, 170, 8000).fed, out, NEAR, N)
        hall, near = hall.result(), near.result()
        for name, job, gain in (("lean", leaning, LEAN), ("drums", drums, DRUMROOM)):
            y, a, z = job.result()
            ref = level(total({k: out[k] for k in WALL})[a:z]) if name == "lean" else level(out["snare"][a:z])
            gate = np.ones(len(DESK.clock))
            for bar, beat in STOPS:
                gate[(DESK.clock >= at(bar, beat)) & (DESK.clock < at(bar))] = 0
            out[name] = DESK.lay(y, (db(DESK.ride(*DESK.held(*gain)) + ref - level(y[a:z])) * gate * dark).astype("f"))
    # The hall is allowed to ring into the first half of each stop and is gone before the drop.
    hush = np.ones(len(DESK.clock))
    for bar, beat in STOPS:
        a, z = at(bar, beat), at(bar)
        on = (DESK.clock >= a) & (DESK.clock < z)
        hush[on] = .06 ** ((DESK.clock[on] - a) / (z - a))
    out["hall"] = DESK.lay(hall, (hush * db(1 - 2.2 * duck) * dark).astype("f"))
    out["near"] = DESK.lay(near, (np.full(len(DESK.clock), db(-4)) * dark).astype("f"))
    return out


def master(x, goal=-12.4):
    DESK.lay(x, db(DESK.ride(*DESK.held(*SIZE))))
    return finish(x, goal, bell(300, -1.2), bell(2300, 1.8, .6), shelf(8000, 1.2), comp(-17, 1.6, 30, 170))


if __name__ == "__main__":
    mix = build()
    DESK.report(mix, DESK.print(SLUG, TITLE, mix, VOICES, master), VOICES)
