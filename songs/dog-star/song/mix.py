"""One garage. Drums and bass in the middle, guitars against the walls, the singer in front, and it all stops when it says stop.
soundings mix [final]   Levels are set section by section against the singer, who hardly moves."""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, welch

from soundings import SR
from soundings.measure import held, power
from soundings.mixer import GONE, ROOMS, export, finish, load, total
from soundings.mixer.console import Console, pair
from soundings.sound import band, bell, comp, db, fx, put, room, shelf, silence, stand
from . import SLUG, TITLE
from .band import STOP
from .score import SCORE as s

d = Console(s)
S, at, edges = s.S, s.at, s.edges
# "over" is the overhead cymbals, and it is in two buses: the second place was meant for a harmony voice whose file had the same name (voice.py). So the
# cymbals are set twice and count as a voice, which is why the band-only version has fewer of them. Kept, because that is the mix he was given.
# Inside each bus, before the rides: how loud each piece is against the others.
BUS = dict(drums=dict(kick=1.8, snare=6.5, toms=3.5, over=-4.5, hats=-10, garage=5), bass=dict(bass=0), guitars=dict(tight=0, bright=0, ring=-2.5, answer=-1, clean=-1), party=dict(claps=0, tambourine=-10), voice=dict(lead=0), crew=dict(twins=0, over=0, gang=0), street=dict(street=0, whistle=0, door=0, sticks=0, bark=0))
PAN = dict(tight=-.93, bright=.93, answer=.12, clean=.25)
TONE = dict(
    lead=lambda y: fx(y, bell(280, -3, .8), bell(3000, 2.5, .8), shelf(7000, 3), comp(-26, 3, 3, 70)),
    twins=lambda y: fx(y, bell(320, -4), shelf(4000, 2.5)),
    gang=lambda y: fx(y, bell(350, -4), bell(1800, 2), shelf(5000, 2)),
    tight=lambda y: fx(y, bell(2900, -2, .9)),
    bright=lambda y: fx(y, bell(2900, -2, .9)),
    answer=lambda y: fx(y, bell(2600, -1.5)),
    kick=lambda y: fx(y, bell(240, -3)),
    bass=lambda y: fx(y, bell(180, -1.5), bell(900, 1.5)))
# Each bus against the singer in that section, in dB, both measured while they are playing.
#            street riff   v1          p1        c1    t1    v2    p2     c2    ohs   bridge     c3    c4    home
PLAN = dict(
    drums=  (2.0,   4.6,  (.5, 1.5),   (-1, 3),   5.0,  5.4,  1.8,  3.0,   5.6,  5.8, (-9, 4),    6.0,  6.0,  0),
    bass=   (1.0,   2.6,  (-.6, .4),  (-1, 1.5), 2.0,  2.6,  1.4,  1.6,   2.4,  2.6, (-5, 1.5),  2.6,  2.6,  0),
    guitars=(1.0,   3.4,  (-6.5, -4), (-6, .5),  1.2,  3.4,  (-9, -5), -1, 1.4, 1.4, (-7, 1),    1.5,  0,    0),
    #        street riff   v1          p1        c1    t1    v2    p2     c2    ohs   bridge     c3    c4    home
    party=  (GONE,  -2.5, (GONE, -11), GONE,     -10,  -3,   -7,   GONE,  -9,   -4,  (GONE, -5), -5,   -3,   GONE),
    crew=   (GONE, GONE,  GONE,       -11,      -5,   GONE,  GONE, -8,   -3.2, 1,  (-12, -5), -1.2, 4,   GONE))
SING = dict(street=0, riff=0, v1=0, p1=.6, c1=1.6, t1=1.6, v2=.4, p2=1, c2=2, ohs=1, bridge=-.6, c3=2.4, c4=2.4, home=0)
HALL = dict(lead=.07, twins=.12, over=.3, gang=.25, answer=.12, clean=.25, ring=.08, snare=.05)
NEAR = dict(lead=.12, twins=.2, gang=.35, claps=.4, tambourine=.2, tight=.07, bright=.07, answer=.12, clean=.1, over=.0)
YIELDS = dict(tight=4.5, bright=4.5, ring=5, answer=5, clean=3.5, over=1.5, twins=1, bass=2, tambourine=2)
STREET = dict(street=2, whistle=-1.5, door=1, sticks=6, bark=0)
IN_THE_WAY = butter(1, [650, 4500], fs=SR, btype="bandpass", output="sos")
VOICES = ("lead", "twins", "over", "gang", "throw")
# A hand on the whole thing: the quiet parts are allowed to be quiet, so that the loud ones are.
FADE = dict(street=0, riff=.3, v1=(-3, -2), p1=(-2.2, -.6), c1=.4, t1=0, v2=(-2.8, -1.8), p2=(-1.6, -.6), c2=.6, ohs=.6, bridge=(-4, -1), c3=1, c4=1.2, home=-2.5)
BAND = [k for b in ("drums", "bass", "guitars", "party") for k in BUS[b]]


def over(x, line):
    """A line over a sound, worked out in full precision: the low cut on this mix is so steep that a rounding here would be heard by a meter at the end."""
    return x * np.interp(np.arange(len(x)), d.clock * SR, line).astype("f")[:, None]


def even_out(x):
    """Everybody as loud as their neighbours in the first chorus, or where they really play. The street and the drums keep their own balance."""
    for b, inside in BUS.items():
        for k, g in inside.items() if b != "street" else ():
            if b != "drums":
                h = held(d.cut(x[k], "c1"))
                g += -24 - (h if h > -80 else held(x[k][: round(at(s.total) * SR)]))
            x[k] = x[k] * np.float32(db(g))


def set_voice(x):
    """The singer where the singer belongs in every section. Returns the level of the first chorus, and when there are words, 0 to 1."""
    y = x["lead"]
    ref = held(d.cut(y, "c1"))
    y = x["lead"] = over(y, db(d.by_section({n: ref + SING[n] - h if (h := held(d.cut(y, n))) > -80 else 0 for n in d.order}, ready=.02, out=.1)))
    return ref, d.words(d.follow(np.sqrt(power(y, 480)), .14), db(ref), 9)


def balance(x, ref):
    """Every bus against the singer, out of the way of the kick, and silent in the stops."""
    kick = d.follow(np.sqrt(power(x["kick"], 480)), .07)
    kick = np.clip(kick / np.percentile(kick, 97), 0, 1)
    stop = d.flat()
    for bar, q, n in STOP:
        a, z = at(bar, q) - .015, at(bar, q + n) - .012
        stop = np.minimum(stop, d.line([a - .02, a + .03, z, z + .008], [1, 0, 0, 1]))
    for b, row in PLAN.items():
        both, table = total({k: x[k] for k in BUS[b]}), {}
        for name, want in zip(d.order, row):
            have = held(d.cut(both, name))
            table[name] = tuple(float(np.clip(ref + max(w, -40) - have, -45, 40)) if have > -80 else 0 for w in pair(want))
        g = db(d.by_section(table)) * (stop if b in ("guitars", "bass") else 1) * db(-dict(bass=3.5, guitars=1.6).get(b, 0) * kick)
        for k in BUS[b]:
            x[k] = over(x[k], g)


def give_way(y, amount, sung):
    """Out of the middle of the singer's way, by up to `amount` dB, while there are words."""
    return y - over(sosfiltfilt(IN_THE_WAY, y, axis=0).astype("f"), 1 - db(-amount * sung))


def behind_the_door(x):
    """Only what comes through wood, from one place, until it starts to lift. And at the end the other way: the top goes first."""
    j, u = round((at(S("riff")) - .01) * SR), lambda n, a, z: np.clip((np.arange(n) / SR - a) / (z - a), 0, 1)[:, None]
    inside = sum(x[k][:j] for k in BAND).mean(1, keepdims=True)
    through = lambda hz, order: np.repeat(sosfilt(butter(order, hz, fs=SR, output="sos"), inside, axis=0), 2, 1)
    a, z = at(S("street", 3), 2.5), at(S("street", 4), 2.6)
    lift = u(j, a, z) * 2
    shut = fx((through(270, 3) + .05 * through(1500, 2)).astype("f"), bell(96, 5, 2), bell(178, 4, 3))
    door = sum(g * y * np.clip(1 - np.abs(lift - c), 0, 1) for c, (g, y) in enumerate(((1.25, shut), (.8, through(1100, 2)), (.72, through(5200, 2))))).astype("f")
    door = door * np.interp(np.arange(j) / SR, [0, .5, z, z + .25], [0, 1, 1, 0])[:, None].astype("f")
    home = round(at(S("home")) * SR)
    tail = sum(x[k][home:] for k in BAND)
    gone = u(s.N - home, 0, 1.9)
    low = fx(sosfilt(butter(2, 420, fs=SR, output="sos"), tail, axis=0).astype("f"), bell(120, 3))
    out = silence(s.N)
    out[:j] = .36 * (door + .3 * room(door, .8, .9, 2500))
    out[home:] = tail * (1 - gone) ** 2 + low * gone
    for k in BAND:
        x[k][:j] = x[k][home:] = 0
    x["door_band"] = out


def throw(y):
    """Ends of lines come back a dotted eighth later, dark, from the other wall."""
    y, out = band(y, 450, 3600).mean(1), silence(s.N)
    for i in range(1, 4):
        put(out, y, .75 * s.U * i, -13 - 5 * i, (.7, -.7)[i % 2])
    return out


def build():
    names = dict.fromkeys(k for b in BUS.values() for k in b)
    with ThreadPoolExecutor(6) as crew:
        x = dict(zip(names, crew.map(lambda k: TONE.get(k, lambda y: y)(load(k)), names)))
        for k, p in PAN.items():
            x[k] = stand(x[k], p)
        even_out(x)
        ref, sung = set_voice(x)
        balance(x, ref)
        x |= dict(zip(YIELDS, crew.map(lambda k: give_way(x[k], YIELDS[k], sung), YIELDS)))
        for k, g in STREET.items():
            x[k] = x[k] * np.float32(db(g) * (db(ref) / .1))  # the street was recorded against a level of .1
        behind_the_door(x)
        back = dict(hall=crew.submit(ROOMS["hall"].fed, dict(x), HALL, s.N), near=crew.submit(ROOMS["near"].fed, dict(x), NEAR, s.N), throw=crew.submit(throw, x["lead"]))
        return x | {k: y.result() for k, y in back.items()}


def master(x, leave=()):
    y = over(total(x, leave), db(d.by_section(FADE, ready=.02, out=.07)))
    return finish(y, -9.6, bell(52, 3.5, .7), bell(300, -1, .7), bell(800, -1.2, .7), shelf(7500, -1), comp(-14, 1.6, 22, 110), low=30, lead_in=.05, tail=.4, soft=1.25, look=.004, release=.07)


def report(x, y):
    mid = lambda q: power(sosfilt(butter(2, [500, 4000], fs=SR, btype="bandpass", output="sos"), q, axis=0), 480)
    voice = total({k: x[k] for k in VOICES})
    ev, eo, lead = mid(voice), mid(total(x, VOICES)), mid(x["lead"])
    t = (np.arange(len(ev)) + .5) * 480 / SR
    print("section  loud | voice over band 500-4k, how often on top | drums bass guitars against voice | width")
    for name in d.order:
        a, z = edges(name)
        i = (t >= a) & (t < z)
        on = i & (lead > max(1e-12, lead[i].max() * .02))
        on, v, w = on if on.any() else i, held(d.cut(voice, name)), d.cut(y, name)
        sings = v > -60
        print(f"{name:7s} {20 * np.log10(w.std() + 1e-9):6.1f} |", f"{10 * np.log10(ev[on].mean() / eo[on].mean()):+5.1f} {100 * np.mean(ev[on] > eo[on]):3.0f}%" if sings else "     -     ",
              "|", " ".join(f"{held(d.cut(sum(x[k] for k in BUS[b]), name)) - v:+5.1f}" if sings else "   - " for b in ("drums", "bass", "guitars")), f"| {(w[:, 0] - w[:, 1]).std() / (w.sum(1).std() + 1e-9):.2f}")
    q = 10 * np.log10(power(y, 480) + 1e-9)
    mid_of = lambda a, z: round(np.median(q[(t > at(*a)) & (t < at(*z))]), 1)
    print("just before the door", mid_of((S("street", 1),), (S("street", 3),)), "dB, first bar inside", mid_of((S("riff"),), (S("riff", 1),)), "dB")
    f, p = welch(d.cut(y, "c1").mean(1), SR, nperseg=8192)
    c = [10 * np.log10(p[(f >= a) & (f < b)].sum() + 1e-14) for a, b in ((30, 60), (60, 120), (120, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000))]
    print("chorus colour", [round(q - max(c)) for q in c], " (West 22nd: -1 0 0 -2 -3 -5 -8 -13 -21)")


if __name__ == "__main__":
    x = build()
    y = master(x)
    export(SLUG, y, TITLE)
    d.note_form()
    report(x, y)
    if d.final():
        export(SLUG + "-band-only", master(x, VOICES), TITLE + " (band only)")
