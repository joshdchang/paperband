"""Where it happens, and the two places the street is left alone: the coast after the first chorus and the ball."""
import numpy as np

from soundings import ledger
from soundings.find.cast import whole
from soundings.instruments.sampler import SR, Keys, bend, drive_by, hits, ring, strokes, take
from soundings.sound import between, comp, db, fx, put, room, silence, trim
from .score import BOUNCE, FREE, KEY, SCORE

s, SECONDS = SCORE, SCORE.N / SR
CHORDS4 = [(low + KEY, [m + KEY for m in mid]) for low, mid in ((48, [60, 64, 67, 72]), (51, [63, 67, 70, 75]), (54, [66, 70, 73, 78]), (57, [69, 73, 76, 81]))]


def bit(name, a, long_, gain=0., fade=(.01, .05), lo=None, hi=None, semis=0):
    """A piece of a recording, at .1 rms in its loud part plus gain."""
    q = take(name, a, long_, 0, lo=lo, hi=hi, fade=.01)
    x = bend(q.x, [(0, semis), (len(q.x) / SR / 2 ** (semis / 12), semis)]) if semis else q.x
    return trim(x * np.float32(db(gain)), *fade)


def scene():
    """The opening, the coast and the end: one evening, one street."""
    out, far = silence(s.N), silence(s.N)
    U = s.U
    # the sprinkler, as recorded: its first tick is at .05 s and every one after it is an eighth of this song
    spr = bit("sprinkler", 0, 5.72, -8, (.05, .05), lo=500)
    put(out, spr, s.at(0) - .05, pan=.25)
    put(out, bit("sprinkler", 5.8, .75, -8, (.01, .1), lo=500), s.at(0) - .05 + 5.75 + .13, pan=-.2)
    # water first, and children in it, so that the ticking is a sprinkler and not a machine
    put(out, bit("sprinklerkids", 3, 7.5, -13, (.05, 4), lo=300), 0, pan=-.35), put(far, bit("sprinklerkids", 3, 7.5, -14, (.05, 4), lo=300), 0, pan=-.35)
    put(far, bit("playing", 6, 13, -14, (.6, 3.5), lo=250, hi=5000), 0)
    # somebody's father, a long way off: a real call, on the two notes this song is made of
    call = bit("dagwood", 2.42, 2.6, -6, (.04, .5), lo=250, hi=3200, semis=-2.6 + KEY)
    put(far, call, s.at(1, .5), pan=-.6), put(out, call * db(-9), s.at(1, .5), pan=-.6)
    # the screen door: its spring, then the slam, exactly on the beat
    put(out, bit("screendoor", 1.42, .5, -9, (.03, .1)), s.at(1, 2.6), pan=-.35)
    slam = s.at(2)
    put(out, bit("screendoor", 4.283, .7, -9, (.002, .3)), slam, pan=-.3), put(out, bit("f89739", .352, .6, -10, (.002, .3)), slam, pan=-.3)
    put(far, bit("screendoor", 4.283, .7, -4, (.002, .3)), slam, pan=-.3)
    for i, a in enumerate((2.18, 2.53, 2.84, 3.16, 3.48, 3.8, 4.13, 5.12, 5.44, 5.79)):  # and off down the drive, a foot on every beat
        put(out, bit("f420400", a - .02, .26, -6 - .9 * i, (.008, .08), lo=90), s.at(2, 1 + i) - .02, pan=-.3 + .1 * i)
    put(out, bit("doorchime", .285, 2.2, -12, (.002, .6), semis=3.7 + KEY), s.at(4), pan=.55), put(far, bit("doorchime", .285, 2.2, -10, (.002, .6), semis=3.7 + KEY), s.at(4), pan=.55)
    put(far, bit("yeah", .14, 1.0, -14, (.01, .2)), s.at(s.S("ride", 1), 2.5) - .05, pan=.5)
    # small things that happen when she says them
    v = s.S("verse")
    w = strokes("f433861", 0, 12)[:12]
    t = s.at(v + 7, .5)
    for i in range(15):  # one wheel still going somewhere: a hub that ticks slower and slower
        put(out, bit("f433861", w[i % 12] - .004, .05, -13 - .7 * i, (.001, .02), lo=1500), t, pan=.5 - .05 * i)
        t += .07 * 1.16 ** i
    for i, q in enumerate((0, .5, 1.25, 1.5, 2.5)):
        put(out, bit("f409094", 0, .06, -24 - i, (.001, .02), lo=2500), s.at(s.S("verse2") + 1, 1 + q), pan=.6 - .1 * i)
    put(out, bit("porchsign", 4, 2.2, -19, (.2, .5), lo=500), s.at(s.S("verse2") + 3, 0), pan=-.5)
    # the coast: two bars with nobody singing. A bicycle that has stopped being pedalled, and somebody finding it funny
    c = s.at(s.S("coast"))
    wheel = bit("f218300", 1.0, 3.6, -7, (.05, .9), lo=700)
    put(out, drive_by(wheel, lambda t: (-9 + 6.2 * t, 2.2), near=2.4, dull=22), c + .15)
    put(far, bit("giggle", 1.0, 2.2, -10, (.3, .9), lo=300, hi=3500), c + 2 * U, pan=.45)  # far down the road, in the same air as everything else
    # home: the last firework falls apart, the sprinkler never stopped, and the call comes from the far end of the street
    h = s.S("home")
    for i in range(6):
        put(out, bit("sprinkler", 0 if i else .55, 2.9 if i else 2.3, -13 - .7 * i, (.12, .12), lo=500), s.at(h + 1, 0) + (i * 8 - (0 if i == 0 else 3.02)) * U - .05, pan=.25)
    put(far, bit("playing", 30, 11, -17, (2, 5), lo=250, hi=4000), s.at(h + .5))
    call2 = bit("dagwood", 2.42, 2.6, -3, (.04, .5), lo=250, hi=3000, semis=-2.6 + KEY)
    put(far, call2, s.at(h + 2, 2) - .1, pan=.5), put(out, call2 * db(-8), s.at(h + 2, 2) - .1, pan=.5)
    put(out, bit("porchsign", 4, 2.4, -17, (.3, .6), lo=500), s.at(h + 5, 2), pan=-.5)
    put(out, bit("screendoor", 1.42, .5, -12, (.03, .1)), s.at(h + 6, 1.6), pan=-.3)
    shut = s.at(h + 7)
    put(out, bit("f89739", .352, .7, -9, (.002, .3)), shut, pan=-.2), put(out, bit("screendoor", 4.283, .9, -10, (.002, .5)), shut, pan=-.2), put(far, bit("screendoor", 4.283, .9, -7, (.002, .5)), shut, pan=-.2)
    return fx(out, comp(-14, 2, 6, 80)) + 1.0 * room(far, 2.3, 1.8, 3400) + .25 * far


def ball():
    """The bridge. Each landing is a real bounce, lights a porch lamp, and moves the street a minor third up. Then the bounces run together into one note."""
    out, lamp_, wet = silence(s.N), silence(s.N), silence(s.N)
    b0 = s.S("ball")
    at = [s.at(b0, float(q)) for q in BOUNCE]
    good = (11.38, 12.28, 79.47, 87.24, 87.63, 97.13, 97.56, 13.08, 97.96, 98.33, 1.57, .74)
    # it gets away: a shoe on the road, a hand that misses, then nothing but the evening
    put(out, bit("f353955", .15, .8, -9, (.02, .4), lo=300), s.at(b0, .5), pan=-.4)
    put(out, bit("hush", 6, 7, -20, (.8, 3), lo=250), s.at(b0, 1), pan=.2)
    for i in range(12):
        put(out, take("sprinkler", (.05, .22, .38, .55, .73, .92, 1.10)[i % 7] - .006, .09, 0, lo=1500, gate=14, level=-32 - .5 * i).x, s.at(b0, 2 + i / 2), pan=.3)
    rng = np.random.default_rng(8)
    glass = Keys([take("storechimes", .135, 2.6, 71.35, level=-20, fade=.6)], rings=True, tilt=5, name="ball")
    cup = Keys([take(f"vglass{i}", a, 7, r, hold=(1.2, 6.8), level=-20) for i, a, r in ((1, 2, 75.25), (2, 1.5, 77.88), (3, 1, 82.57), (4, 1, 86.09))], attack=.02, release=.5, tilt=4, name="ball", fall=2.6)
    hum = Keys([take("lighthum", 8, 14, 47.41, hold=(1, 13), level=-18)], attack=.006, release=.12, tilt=3, name="ball", fall=2.0)
    chime, held, hums, run = [], [], [], []
    for i in range(FREE):
        t, gap = at[i], at[i + 1] - at[i]
        size = 1 - .02 * i
        x = take("dropball", good[i % len(good)] - .012, .34, 0, lo=70, level=-13).x
        put(out, x * np.float32(size), t, pan=(-.35, .35)[i % 2] * min(1, i / 6))
        put(out, take("f173009", .33, .42, 0, hi=170, level=-14).x * np.float32(db(-3 - .12 * i)), t)
        put(wet, x * np.float32(size), t, pan=(.35, -.35)[i % 2])
        put(out, take("f409095", 0, .07, 0, lo=1500, level=-26).x, t + .012, pan=(-.6, .6)[i % 2])  # the switch
        low, mid = CHORDS4[i % 4]
        # notes that climb for ever: as each chord goes up, its top fades and a new bottom comes in underneath
        for m in mid[:3]:
            for o in (-24, -12, 0, 12, 24):
                n = m + o
                loud_ = np.exp(-((n - 70) / 11) ** 2)
                if loud_ > .12:
                    chime.append((t + rng.uniform(0, .01), n, 1, .35 + .6 * loud_, rng.uniform(-.6, .6)))
                    if o <= 12:
                        held.append((t, n, max(.12, gap - .04), .3 + .55 * loud_, rng.uniform(-.8, .8)))
        for n in (low - 12, low, low + 7):
            hums.append((t + .012, n - (12 if n > 60 else 0), max(.1, gap - .05), .9, 0))
        parts = 4 if i < 8 else 2  # feet, running after it: always the same share of the gap, so they speed up too
        for j in range(1, parts):
            if i > 1:
                run.append((t + gap * j / parts, "foot", .45 + .03 * i, (-.5, .5)[j % 2]))
    feet = [take("f420400", a - .02, .24, 0, lo=100, level=-22) for a in (2.18, 2.53, 2.84, 3.16, 3.48, 3.8, 4.13, 5.12, 5.44, 5.79)]
    lamp_ += glass.play(chime, SECONDS, seed=21) + cup.play(held, SECONDS, seed=22) * db(-3) + between(hum.play(hums, SECONDS, seed=23), hi=1500, order=1) * db(-1)
    out += hits(run, dict(foot=feet), SECONDS, seed=24)["foot"]
    # faster than anybody can count: every hit is still a ball. At 392 a second it is a G
    one = [between(take("dropball", a - .003, .06, 0, lo=150, hi=5200, level=-14).x, lo=150)[: int(.03 * SR)] for a in good]
    tone = silence(s.N)
    for i in range(FREE, len(BOUNCE) - 1):
        gap = at[i + 1] - at[i]
        n = int(np.clip(gap * 1.6, .0045, .03) * SR)
        y = one[i % 3 if gap < .02 else i % len(one)][: n]
        put(tone, y * np.hanning(2 * n)[n:, None].astype("f") * np.float32((gap / .3) ** .34), at[i], pan=.5 * np.sin(i / 7) if gap > .02 else 0)
    z0, z1 = at[FREE], s.at(b0, 66.5)
    k = np.arange(s.N) / SR
    tone *= np.interp(k, [z0, s.at(b0, 60), s.at(b0, 62.5), s.at(b0, 63.5), s.at(b0, 65), z1 - .02, z1], [.8, .4, .42, 1.0, 1.0, .8, 0]).astype("f")[:, None]
    tone = between(tone, hi=3400, order=1)  # in between it is a rattle, and a rattle that fast is a motor: hurry through it, further off
    tone += .8 * room(tone, 1.4, 1.2, 4200)
    # while it speeds up the street holds one chord, and more and more of the evening is inside it
    kids = np.tile(whole("cheer"), (3, 1))[: int((z1 - z0) * SR)]
    e = np.sqrt(np.convolve((kids ** 2).mean(1), np.ones(9600) / 9600, "same") + 1e-9)
    x = silence(s.N)
    put(x, between(kids / e[:, None].astype("f") * .08, lo=300) * np.linspace(.3, 1, len(kids), dtype="f")[:, None], z0)
    swell = ring(x, [(z0, z1, [m + KEY for m in (55, 62, 67, 71, 74, 79)])], SECONDS, decay=.9, partials=8, slope=4, seed=31)
    for y in (swell, tone, lamp_):
        a, z, n = round(z1 * SR), round(s.at(b0 + 17) * SR), round(.02 * SR)
        y[a - n: a] *= np.linspace(1, 0, n, dtype="f")[:, None]
        y[a: z] = 0
    ledger.note("ball", s.at(b0, 63.5), 67 + KEY, 1)
    return dict(bounce=out + .55 * room(wet, 2.2, 1.6, 4200), lamps=lamp_ + .25 * room(lamp_, 2.0, 1.4, 5200), tone=tone, swell=swell)


PLAYERS = dict(scene=scene, ball=ball)
