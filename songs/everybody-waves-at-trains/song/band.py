"""Who plays. Everybody here is part of a train (soundings/players/railway.py), and everybody can be asked to play either the song on board or the reel that goes past
the field: each player takes the score it should read.

What each does: the freight is the kick, a boxcar door the back beat, the rail joints the hat, couplings and chains the lift in the choruses.
The boats' whistles are the bass and the low chords, a struck rail keeps the eighths, the station chime and the diesel's horn have the hook,
steam whistles sing high, and the roar of the wheels is let through only on the notes of the chord."""
import numpy as np

from soundings import SR, ledger
from soundings.world import railway as shed
from soundings.world.railway import Horn, Takes, place, tapes
from soundings.sound import passband
from soundings.instruments.tape import chords, mono
from soundings.sound import bell, comp, fx, shelf
from .score import SCORE

BIG = ("chorus", "chorus2", "chorus3", "last", "post", "turn", "going", "back", "gone")
DRUMS = ("verse", "verse2", "pre", "pre2", *BIG, "coming")
KIND = dict(coming="verse", going="post", back="chorus2", gone="post")  # what the reel plays


def bars(s):
    for bar in range(s.total):
        name, k = s.section(bar)
        yield bar, KIND.get(name, name), k, s.form[name][1]


def held(name, k, q):
    """The breath before a chorus."""
    return name in ("pre", "pre2") and k == 3 and q >= 2.5


def small(s, bar, q=0.0):
    """On the word SMALL, which comes half a beat before the last bar of a chorus. The band is home by then (song/mix.py makes everything small with her)."""
    name, k = s.section(bar)
    return name.startswith("chorus") and (k == s.form[name][1] - 1 or k == s.form[name][1] - 2 and q >= 3.5)


def tones(s, bar, k, name, q=0):
    return s.chords["C"] if small(s, bar, q) else s.chord(bar)


# ---------------------------------------------------------------- what is struck
def drums(s=SCORE, want=("kick", "door", "joint")):
    rng = np.random.default_rng(4)
    kick, door, joint, soft, chain, clink, puff, flap = (Takes(t, i) for i, t in enumerate((shed.kicks(), shed.doors(), shed.joints(), shed.joints(False), shed.chains(), shed.clinks(), shed.puffs(), shed.flaps())))
    out = {k: np.zeros((s.N, 2), "f") for k in want}

    def hit(stem, take, bar, q, hard, pan=0.0, loose=.0025):
        hard *= rng.uniform(.93, 1.05)
        if stem not in want:
            return
        place(out[stem], take(hard), s.at(bar, q) + rng.normal(0, loose), 1, pan)
    for bar, name, k, n in bars(s):
        full = name in ("chorus", "chorus2", "chorus3", "post", "last")
        if name in ("field", "fall", "near", "away", "end", "open"):
            continue
        grid = lambda qs: [(q, h) for q, h in qs if not held(name, k, q)]
        # freight: four to the bar, with a push into the next bar once the song is up to speed
        if name in ("verse", "verse2"):
            feet = [(0, .92), (1, .74), (2, .88), (3, .74)] + ([(3.5, .62)] if k % 2 else [])
        elif name in ("pre", "pre2"):
            feet = [(0, .9), (1, .8), (2, .9), (3, .8)] if k < 2 else [(q / 2, .66 + .04 * q) for q in range(8)]
        else:
            feet = [(0, 1), (1, .86), (2, .96), (3, .86), (3.5, .7)] + ([(1.5, .6)] if name in ("chorus3", "last") or k % 4 == 3 else [])
        for q, h in grid(feet):
            hit("kick", kick, bar, q, h, loose=.0015)
        # the door
        if name not in ("pre", "pre2") or k < 2:
            for q, h in grid([(1, .84), (3, .9)] if full or name == "turn" else [(1, .6), (3, .7)] if name == "verse2" or k >= 4 else [(3, .55)] if k >= 2 else []):
                hit("door", door, bar, q, h, .05 * (-1) ** int(q))
        elif k == 3:  # it shuts
            hit("door", door, bar, 2, 1.0)
        # wheels over the joints: ta-tam, off the beat, one pair each side
        for b in range(4):
            wide = .5 if b % 2 else -.5
            for q, h in grid([(b + .5, .8), (b + .75, .62)]):
                hit("joint", joint if full or name == "turn" else soft, bar, q, h * (1 if b % 2 else .86), wide * (.7 if q % 1 == .5 else 1))
            if full and name != "chorus":
                for q, h in grid([(b, .34)]):
                    hit("joint", soft, bar, q, h, -wide)
        # the departure board's leaves come in short runs, as an answer, and get out of the way
        if name in ("turn", "post") and k % 2 or name.startswith("chorus") and k % 4 == 3 and k < n - 1 or name == "last" and k == 1:
            for i, q in enumerate((2, 2.5, 2.75, 3, 3.25, 3.5, 3.75)):
                hit("flap", flap, bar, q, .38 + .07 * i, .8 * (-1) ** i)
        # chains and couplings only where it is full, and not until half way through the first chorus
        if (full or name == "turn") and not (name == "chorus" and k < 4 or name == "last" and k > 3):
            for q, h in grid([(i / 2, .72 if i % 4 == 2 else .4 if i % 2 else .3) for i in range(8)]):
                hit("chain", chain, bar, q, h, .55)
        if name in ("chorus2", "chorus3", "post", "last"):
            for q, h in grid([(1, .7), (3, .8)]):
                hit("clink", clink, bar, q, h, -.5)
        if k % 8 == 0 and full or name == "turn" and k == 0:
            hit("clink", clink, bar, 0, 1.0, .1)
        # steam: four breaths a bar, like a locomotive with its regulator open
        if name in ("pre", "pre2"):
            for q in np.arange(0, 4, 1 if k < 2 else .5):
                if not held(name, k, q):
                    hit("puff", puff, bar, q, .4 + .1 * k + (.12 if q % 1 == 0 else 0), .3 * (-1) ** int(2 * q))
        elif full or name == "turn":  # steam on every off beat: the air at the top of the band
            for q, h in grid([(b + .5, .66 if b % 2 else .5) for b in range(4)]):
                hit("puff", puff, bar, q, h, -.3)
        # the departure board turns over on the way in to each new part
        turning = name in ("verse", "verse2") and k == n - 1 or name == "turn" and k == n - 1 or name in ("pre", "pre2") and k == 2
        if turning and s is SCORE:
            for i in range(8, 16):
                hit("flap", flap, bar, i / 4 + rng.uniform(-.02, .02), .1 + .03 * i, np.sin(i * .9) * .7)
    if "puff" in out:
        out["puff"] = passband(out["puff"], 260)
    return {k: fx(v, comp(-18, 2, 8, 60)) if k == "door" else v for k, v in out.items()}


def iron(s=SCORE):
    return drums(s, ("chain", "clink", "puff", "flap"))


# ---------------------------------------------------------------- the floor
def bass(s=SCORE):
    """Two boats, one for the weight and one for the growl. It waits for the first chorus, and always arrives on the bar."""
    low, growl = [], []
    for bar, name, k, n in bars(s):
        if name in ("open", "verse", "pre", "field", "fall", "near", "away", "end"):
            continue
        root = tones(s, bar, k, name)[0]
        root = root + 12 if root < 28 else root
        if name in ("verse2", "pre2"):
            row = [(0, 1.4, .8), (1.5, 1.4, .66), (3, .9, .7)] if name == "verse2" else [(q / 2, .4, .6 + .04 * q) for q in range(8)]
        else:
            row = [(q / 2, .42, .95 if q in (0, 3, 6) else .68) for q in range(8)]
        for q, d, h in row:
            if held(name, k, q):
                continue
            t = s.at(bar, q)
            if k != n - 1 and small(s, bar, q):
                root = 36
            low.append((t, root + (12 if root < 31 else 0), s.long(bar, q, d), h))
            growl.append((t, root + 12, s.long(bar, q, d), h))
            ledger.note("bass", t, root, s.long(bar, q, d))
    low = [(t, m if m < 41 else m - 12, d, h) for t, m, d, h in low]
    x = tapes()["floor"].play(low, s.N, 1, attack=.006, release=.05)
    y = tapes()["deep"].play([(t, m, d, h) for t, m, d, h in growl], s.N, 2, attack=.004, release=.05)
    y = passband(y, 70, 1500)
    return dict(bass=fx(x + .42 * y, bell(140, 1.5, .8), comp(-20, 4, 8, 70)))


# ---------------------------------------------------------------- what keeps time and has a note
def rail(s=SCORE):
    """The struck rail: eighths that lean three, three, two. G and C stay put while the chord moves under them, like the wires outside."""
    out, rng = np.zeros((s.N, 2), "f"), np.random.default_rng(6)
    for bar, name, k, n in bars(s):
        if name in ("field", "fall", "near", "away", "end", "open"):
            continue
        mid = tones(s, bar, k, name)[1]
        high = [m + 12 for m in mid]
        a, b, c = (high[0], high[1], high[2]) if name in ("verse", "verse2", "pre", "pre2") else (high[1], high[2], high[3])
        fig = [c, a, b, c, a, b, c, b] if k % 2 == 0 else [c, a, b, c, a, b, high[3], c]
        for i, m in enumerate(fig):
            q = i / 2
            if held(name, k, q):
                continue
            if k != n - 1 and small(s, bar, q):
                m = 76
            h = (.95 if i in (0, 3, 6) else .6) * rng.uniform(.9, 1.06)
            t = s.at(bar, q) + rng.normal(0, .003)
            x = shed.rail(m, int(rng.integers(5)))
            place(out, x if h > .75 else passband(x, None, 2600, 1), t, h, (-.7, .55, -.35, .7, -.55, .35, -.7, .55)[i])
            ledger.note("rail", t, m, .2)
    return dict(rail=out)


def whistles(s=SCORE):
    """The tape keyboard: held chords on the boat's whistle, close and low, and in the big parts a line of steam whistles above her."""
    T, low, high = tapes(), [], []
    for bar, name, k, n in bars(s):
        if name in ("field", "fall", "near", "away", "end", "open"):
            continue
        mid, prev = tones(s, bar, k, name)[1], s.chord(bar - 1)[1] if k else None
        if mid != prev or small(s, bar):  # hold a chord for as long as it lasts
            m = 1
            while k + m < n and s.chord(bar + m)[1] == mid and not small(s, bar + m):
                m += 1
            d = s.at(bar + m) - s.at(bar) - .03
            if not small(s, bar) and small(s, bar + m - 1, 3.5):
                d = s.at(bar + m - 1, 3.45) - s.at(bar)
            if name in ("pre", "pre2") and k + m >= 4:
                d = s.at(bar + m - 1, 2.4) - s.at(bar)
            for j, p in enumerate(mid[:3] if name in ("verse", "verse2") else mid):
                low.append((s.at(bar) + .012 * j, p, d, .8 if j else .95))
                ledger.note("whistles", s.at(bar), p, d)
    line = {  # (bar, beat, note, beats): above her, moving when she holds
        "chorus2": [(0, 3.5, 79, 3), (1, 3, 77, 1), (2, 0, 76, 4.5), (4, 3.5, 76, 3), (5, 3, 74, 1), (6, 0, 74, 5), (8, 3.5, 81, 3), (9, 3, 79, 1), (10, 0, 79, 4.5), (12, 3.5, 84, 4.4), (14, 0, 80, 3.4)],
        "post": [(0, 0, 81, 1.4), (0, 1.5, 81, 1.4), (0, 3, 79, .45), (0, 3.5, 84, 3.4), (2, 0, 76, 1.4), (2, 1.5, 76, 1.4), (2, 3, 74, .45), (2, 3.5, 79, 3.6)]}
    line["chorus2"] = line["chorus3"] = line["chorus2"][:6] + [(8, 3.5, 84, 4.4), (10, 0, 80, 3.4)]
    line["last"] = line["post"] + [(b + 4, q, m, d) for b, q, m, d in line["post"]]
    for name, (first, n) in s.form.items():
        for b, q, m, d in line.get(KIND.get(name, name), ()):
            if b < n:
                high.append((s.at(first + b, q), m, s.long(first + b, q, d), .9))
                ledger.note("steam", s.at(first + b, q), m, s.long(first + b, q, d))
    a = T["deep"].play(low, s.N, 3, spread=.95, attack=.05, release=.18)
    b = T["flute"].play(high, s.N, 4, pan=.35, attack=.03, release=.16) + .6 * T["english"].play([(t + .012, m, d, h) for t, m, d, h in high], s.N, 5, pan=-.4, attack=.04, release=.16)
    return dict(whistles=fx(passband(a, 150, 6000), bell(420, -2, .8)), steam=passband(b, 500))


SIGNAL = ((0, 1.35), (1.5, 1.35), (3, .42), (3.5, 3.1))  # long, long, short, long


def horn(s=SCORE):
    """The diesel, at a crossing, in the choruses: always the same four blasts, on whatever chord the song is on."""
    one, notes = Horn(seed=3), []
    for name, (first, n) in s.form.items():
        kind = KIND.get(name, name)
        if kind not in ("chorus", "chorus2", "chorus3", "turn", "post", "last"):
            continue
        for b in range(0, n, 4 if kind.startswith("chorus") else 2):
            if kind.startswith("chorus") and kind == "chorus" and b < 4:
                continue  # it waits until the second half of the first chorus
            for i, (q, d) in enumerate(SIGNAL):
                bar = first + b
                ch = s.chord(bar + (1 if q >= 3.5 else 0))[1] if b + 1 < n else s.chord(bar)[1]
                for j, m in enumerate(ch[1:] if kind.startswith("chorus") else ch):
                    t = s.at(bar, q) + .004 * j
                    notes.append((t, m, s.long(bar, q, d), .9 if i != 2 else .8))
                    ledger.note("horn", t, m, s.long(bar, q, d))
    x = one.play(notes, s.N, 7, spread=1.0, attack=.028, release=.11)
    return dict(horn=fx(x, bell(500, -2, .8), bell(3000, -2.5, .8), shelf(5200, -2)))


def chime(s=SCORE):
    """The station chime has the tune of the hook, small, before anybody has sung it, and again where she stops."""
    out = np.zeros((s.N, 2), "f")
    for name, (first, n) in s.form.items():
        kind = KIND.get(name, name)
        rows = {"turn": [(0, (74, 76, 72, 79)), (2, (74, 76, 72, 74))], "verse2": [(b, (74, 76, 72, 79)) for b in (3, 7)], "chorus3": [(b, (74, 76, 72, 79)) for b in (0, 4)], "last": [(b, (74, 76, 72, 79)) for b in (0, 2, 4, 6)]}.get(kind, [])
        for b, tune in rows:
            for (q, _), m in zip(SIGNAL, tune):
                if b < n:
                    t = s.at(first + b, q)
                    place(out, shed.chime(m, int(q) % 2), t, .8, .3)
                    ledger.note("chime", t, m, .5)
    return dict(chime=out)


def roar(s=SCORE):
    """Wheels at fifty miles an hour, let through only on the chord."""
    noise, plan = mono("mph50")[int(8 * SR): int(98 * SR)], []
    for bar, name, k, n in bars(s):
        if name in ("field", "fall", "near", "away", "end", "open"):
            continue
        low, mid = tones(s, bar, k, name)
        z = s.at(bar + 1)
        if name in ("pre", "pre2") and k == 3:
            z = s.at(bar, 2.5)
        if not small(s, bar) and small(s, bar, 3.5):
            z = s.at(bar, 3.5)
        plan.append((s.at(bar), z, [m + 12 for m in mid] + [mid[0]], 1.0))
    return dict(roar=passband(chords(noise, plan, s.N, narrow=16, top=5200, tilt=.55, seed=8), 220))


PLAYERS = dict(drums=drums, iron=iron, bass=bass, rail=rail, whistles=whistles, horn=horn, chime=chime, roar=roar)
