"""Five people in a garage. Two crunchy guitars out at the walls, one that plays the call, one clean, a bass with a pick, and a drummer who is having the best night of the week."""
import numpy as np
from soundings.instruments import big_kit as K
from soundings.instruments.guitar import electric as G
from soundings import SR
from soundings.sound import band, bell, comp, fx, put, room, shelf
from soundings.instruments import small_kit
from .score import BARS, RIFF, SCORE as s

N, S, TOTAL, U, FORM, at, chord, section = s.N, s.S, s.total, s.U, s.form, s.at, s.chord, s.section

POWER = {"D": [50, 57, 62], "Bm": [47, 54, 59], "G": [43, 50, 55], "A": [45, 52, 57], "Em": [52, 59, 64], "E": [52, 59, 64], "D/F#": [54, 57, 62], "F#": [54, 61, 66], "Asus": [45, 52, 57]}
# The bright guitar plays whole chords, thirds and all, on just enough gain to fray. That is the difference between a garage and a stadium.
TRIAD = {"D": [50, 57, 62, 66], "Bm": [54, 59, 62, 66], "G": [55, 59, 62, 67], "A": [52, 57, 61, 64], "Em": [52, 55, 59, 64], "E": [52, 56, 59, 64], "D/F#": [54, 57, 62, 66], "F#": [54, 58, 61, 66], "Asus": [52, 57, 62, 64]}
# The same chords further up the neck with open strings left ringing in them: the pretty half of the noise.
RING = {"D": [50, 57, 62, 66], "Bm": [47, 57, 62, 66], "G": [55, 59, 62, 69], "A": [57, 61, 64, 69], "Em": [52, 59, 64, 67], "E": [52, 59, 64, 68], "D/F#": [54, 57, 62, 69], "F#": [54, 58, 61, 66], "Asus": [57, 62, 64, 69]}
BIG = ("riff", "c1", "t1", "c2", "ohs", "c3", "c4")
STOP = [(S("p1", 6), 0, 4), (S("p2", 2), 0, 4), *[(S(c, 12), 1, 3) for c in ("c1", "c2", "c3")], *[(S(c, 13), 1, 1) for c in ("c1", "c2", "c3")], (S("c4", 6), 1, 3), (S("c4", 7), 1, 3)]  # bar, beat, beats of nothing


def silent(bar, q):
    return any(b == bar and a <= q < a + n for b, a, n in STOP)


def rhythm(side):
    """Eighth notes, nearly all downstrokes. Side 0 is the tight one, side 1 the bright one; they do not play the same thing until the chorus."""
    rng, st = np.random.default_rng(20 + side), []
    late = lambda bar, q: at(bar, q) + (-.003 if side else -.005) + rng.normal(0, .0028)
    for bar in range(TOTAL):
        name, k = section(bar); c = BARS[bar]; book = TRIAD if side else POWER; P = book[c]; full = lambda q, v=.95, d=9, palm=0, n=None, down=True: st.append((late(bar, q), n or P, v * rng.uniform(.95, 1.04), d * U, palm, down))
        if name in BIG:
            stops = (name[0] == "c" and k in (12, 13)) or (name == "c4" and k in (6, 7))
            if stops:
                full(0, 1.0, .85)
                if k == 13 and name != "c4": [full(q, .8 + .05 * j, .5) for j, q in enumerate((2, 2.5, 3, 3.5))]
                continue
            push = bar + 1 < TOTAL and BARS[bar + 1] != c and k % 2 == 1
            for e in range(8):
                q = e / 2
                if e == 7 and push and section(bar + 1)[0] in BIG and not (name[0] == "c" and k == 11): full(q, 1.0, .6, n=book[BARS[bar + 1]]); continue  # the next chord gets there early
                if side and e in (1, 5) and name != "c4": continue
                full(q, (1.0, .72, .82, .74, .97, .72, .82, .78)[e], .6 if not side else 1.0)
        elif name == "street" and k < 5:
            if k == 4: full(0, 1, 2.2); continue
            for e in range(8): full(e / 2, .95 if e % 2 == 0 else .75, .6)
        elif name == "v1" and not side:
            for e in range(8):
                loud = (k % 4 == 3 and e >= 6) or e == 0 and k % 2 == 0
                full(e / 2, .92 if loud else (.72, .5, .62, .55)[e % 4], .5, 0 if loud and k % 4 == 3 else .92, P if loud else P[:2])
        elif name == "v1" and side and k >= 8:
            if k % 2 == 0: full(0, .75, 3.4)
            if k == 15: [full(q, .8 + .1 * j, .5) for j, q in enumerate((2, 2.5, 3, 3.5))]
        elif name == "v2":
            if side: full(0, .8, .45) if k % 2 == 0 else [full(q, .75, .3) for q in (1.5, 3)] if k in (3, 7) else None
            elif k >= 4: [full(e / 2, (.75, .5, .62, .55)[e % 4], .5, .92, P[:2]) for e in range(8)]
        elif name in ("p1", "p2"):
            if silent(bar, 0): continue
            last = k == FORM[name][1] - 1; climb = (.5 + .08 * k) if name == "p1" else .85 + .1 * k
            if last: [full(q, .8 + .04 * j, .5) for j, q in enumerate((2, 2.5, 3, 3.5))]; continue
            for e in range(8): full(e / 2, min(1, climb + (.12 if e == 0 else 0)), .55, max(0, .85 - .17 * k) if name == "p1" else .25, P if e == 0 or k > 3 else P[:2])
        elif name == "bridge" and k >= 8:
            for e in range(8): full(e / 2, .45 + .055 * (4 * (k - 8) + e / 2) / 2, .5, max(0, .9 - .075 * (4 * (k - 8) + e / 2) / 2 * 2), P if k > 9 else P[:2])
        elif name == "home" and k == 0: full(0, .9, 3.2, n=book["D"])
    di = G.strings(st, N, 40 + side)
    y = G.amp(di, 18, "brit", 170, 6, .25, 5) if not side else G.amp(di, 12, "chime", 190, 4, .5, 9)
    return fx(np.repeat(y[:, None], 2, 1), bell(300, -2.5, .9), comp(-22, 2, 12, 90))


def ring():
    """Open strings held over the changes, on the edge of breaking up. Off in the verses, so the choruses get wider without getting louder."""
    rng, st = np.random.default_rng(61), []
    for bar in range(TOTAL):
        name, k = section(bar)
        if name not in ("c1", "c2", "ohs", "c3", "c4") and not (name == "p1" and 2 <= k < 6): continue
        if silent(bar, 1) or name[0] == "c" and k in (12, 13): continue
        for q, v, down in ((0, .9, True), (1.5, .62, False), (2, .8, True), (3.5, .6, False)): st.append((at(bar, q) + rng.normal(0, .003), RING[BARS[bar]], v * (.75 if name == "p1" else 1), 9, 0, down))
    y = G.amp(G.strings(st, N, 71), 8, "chime", 220, 3, .7, 21); y = np.repeat(y[:, None], 2, 1); late = np.zeros_like(y); put(late, y, .013, -1); return fx(np.stack([y[:, 0], late[:, 1]], 1), bell(420, -2), shelf(4500, 2), comp(-24, 2.5, 8, 120))


def lead():
    """The call again, in octaves, every time the singer stops for breath."""
    rng, st = np.random.default_rng(83), []
    def line(bar, notes, v=1.0, oct=True):
        for q, p, d in notes: st.append((at(bar, q) + rng.normal(0, .003), [p - 12, p] if oct else [p], v * (.95 if q % 1 == 0 else .85), d * .97, 0, True))
    for name in ("street", "riff", "t1"): line(S(name), RIFF)
    for o in (0, 4): line(S("ohs", o), RIFF, 1.0); line(S("c4", o), [r for r in RIFF if not (o == 4 and r[0] >= 8)], 1.0)
    for c in ("c1", "c2", "c3"):  # little answers in the holes the tune leaves
        for o, tail in ((3, [(3, 69, .5), (3.5, 71, .5)]), (7, [(0, 69, .5), (.5, 71, .5), (1, 73, 1), (2, 76, .5), (2.5, 73, 1.2)])): line(S(c, o), tail, .85) if c != "c1" or o == 7 else None
    line(S("v2", 1), [(3, 74, .5), (3.5, 71, .8)], .8); line(S("v2", 5), [(2.75, 74, .5), (3.25, 71, .7)], .8)
    st = [(t, n, v, d * U, p, w) for t, n, v, d, p, w in st]
    y = G.amp(G.strings(st, N, 91), 17, "brit", 220, 6, .3, 33); y = fx(np.repeat(y[:, None], 2, 1), bell(1500, 1.5), comp(-22, 3, 6, 110)); echo = np.zeros_like(y); put(echo, y, .75 * U, -11, .6); put(echo, y, 1.5 * U, -17, -.6); return y + band(echo, 400, 3400)


PICKS = [(0, 0), (.5, 2), (1, 3), (1.5, 2), (2, 1), (2.5, 3), (3, 2), (3.5, 1)]
def clean():
    """One clean guitar picking through the chord, wobbling a little, like a tape that was left in a car."""
    rng, st = np.random.default_rng(97), []
    for bar in range(TOTAL):
        name, k = section(bar); R = RING[BARS[bar]]
        if name == "v1" and k >= 8 or name == "v2" and k >= 2: [st.append((at(bar, q) + rng.normal(0, .003), [R[i] + (12 if R[i] < 57 else 0)], .62 if q % 1 == 0 else .5, .9 * U, .35, True)) for q, i in PICKS]
        elif name == "bridge" and k < 10:
            for q, i, v in ((0, 0, .6), (.5, 1, .42), (1, 2, .5), (1.5, 3, .5), (2, 1, .5), (2.5, 2, .42), (3, 3, .5), (3.5, 2, .42)): st.append((at(bar, q) + rng.normal(0, .004), [R[i]], v, 6 * U, 0, True))
        elif name == "home" and k == 0: pass
    # every string rings on by itself here, so it is played as four one-string guitars
    di = sum(G.strings([s for j, s in enumerate(st) if j % 3 == w], N, 101 + w) for w in range(3)); y = G.amp(di, 5, "chime", 150, 2, .5, 44)
    t = np.arange(N) / SR; out = np.stack([np.interp(np.arange(N) - SR * (.0062 + .0021 * np.sin(2 * np.pi * .7 * t + ph)), np.arange(N), y) for ph in (0, 2.2)], 1).astype("f"); return fx(.75 * y[:, None] + .75 * out, bell(350, -2), shelf(5000, 2), comp(-26, 2.5, 10, 140))


def bass():
    """A pick, round-wound strings, eighth notes. The dirt is on top; the bottom stays clean."""
    rng, st = np.random.default_rng(7), []
    for bar in range(TOTAL):
        name, k = section(bar); r = chord(bar)[0]; nx = chord(bar + 1)[0]; r, nx = (r if r > 27 else r + 12), (nx if nx > 27 else nx + 12)
        play = lambda q, n, d, v: st.append((at(bar, q) + rng.normal(0, .0025) - .008, [n], v * rng.uniform(.95, 1.04), d * U, 0, True))
        if silent(bar, 0) or name == "home": continue
        if silent(bar, 1): play(0, r, .9, 1); [play(q, r, .45, .85 + .04 * j) for j, q in enumerate((2, 2.5, 3, 3.5)) if k == 13]; continue
        if name == "bridge" and k < 8: play(0, r, 3.8, .7); continue
        if name == "street" and k >= 4: play(0, r, 2, .9) if k == 4 else None; continue
        for e in range(8):
            q, n = e / 2, r
            if nx != r and e >= 6 and name in (*BIG, "v2", "street"): n = (nx - 2, nx - 1)[e - 6] if nx > r else (nx + 3, nx + 2)[e - 6] if name == "v2" else (r, nx + 2)[e - 6]
            if name == "v2" and e in (3, 6) and k % 2: n = r + 12
            play(q, n, .46, (.98, .74, .86, .78)[e % 4] * (.85 if name in ("v1", "p1") else 1))
    di = G.strings(st, N, 8, "bass", "ff", 1.0); low = band(di, 32, 260, 2); dirt = G.amp(di, 20, "fridge", 90, 3, .4, 55); g = .1 / (low[np.abs(low) > 1e-4].std() + 1e-9)
    y = low * g + .62 * fx(np.repeat(dirt[:, None], 2, 1), bell(1100, 2), comp(-20, 2, 5, 80))[:, 0]; return fx(np.repeat(y[:, None], 2, 1).astype("f"), bell(75, 1.5), bell(250, -2.5), comp(-20, 4, 9, 80))


def drums():
    rng, ev, cut = np.random.default_rng(4), [], {}
    def hit(bar, q, name, v, late=0.0): ev.append((at(bar, q) + late + rng.normal(0, .0022), name, float(np.clip(v * rng.uniform(.95, 1.04), .05, 1))))
    for bar in range(TOTAL):
        name, k = section(bar); H = lambda q, n, v, l=0.0: hit(bar, q, n, v, l); fill = lambda start, seq: [H(start + j / 4, n, .72 + .28 * j / len(seq)) for j, n in enumerate(seq) if n]
        last = k == FORM[name][1] - 1
        if name == "street" or name == "riff" or name in ("t1", "ohs"):
            if name == "street" and k == 4: H(0, "crash", .9); H(0, "kick", 1); continue
            if name == "street" and k > 4: continue
            if k % 4 == 0: H(0, "crash", .95); H(0, "crash2", .8) if name == "ohs" else None
            for q in (0, 1.5, 2, 3.5) if k % 2 else (0, 2, 2.5): H(q, "kick", .97)
            for q in (1, 3): H(q, "snare" if name == "riff" else "crack", .95, .002)
            for e in range(8): H(e / 2, "wash" if e % 2 == 0 and name == "ohs" else "hat_half" if name == "riff" else "hat_open", .74 if e % 2 == 0 else .5)
            if name in ("riff", "t1") and last or name == "ohs" and k in (3, 7): fill(3, ["crack", "tom1", "tom2", "floor"] if k == 3 else ["crack", "crack", "floor", "floor"])
        elif name == "v1":
            if k in (0, 8): H(0, "crash", .8)
            for q in ((0, 2, 2.5) if k % 2 == 0 else (0, 1.5, 2.5)): H(q, "kick", .9)
            for q in (1, 3): H(q, "snare", .88, .002)
            for e in range(8): H(e / 2, "hat" if k < 8 or e % 2 else "hat_loose", .7 if e % 2 == 0 else .42)
            if k in (3, 11): H(3.5, "hat_open", .7); H(3.5, "snare", .6)
            if k == 7: fill(3, ["snare", None, "crack", "floor"])
            if last: fill(2, ["crack", None, "crack", None, "tom1", "tom1", "floor", "floor"])
        elif name in ("p1", "p2"):
            if name == "p1" and k == 6 or name == "p2" and k == 2: H(0, "kick", 1); H(0, "crash", .95); cut = True; continue
            if last: fill(1, ["crack", None, "crack", None, "crack", "crack", "tom1", "tom1", "tom2", "tom2", "floor", "floor"]); [H(q, "kick", .9) for q in (0, 1, 2, 3)]; continue
            f = .55 + .07 * k if name == "p1" else .85
            for e in range(8): H(e / 2, "floor", f * (1 if e % 2 == 0 else .8)); H(e / 2, "snare", f * (.95 if e in (2, 6) else .34))
            for q in range(4): H(q, "kick", .8 + .03 * k)
            if k % 2 == 0: H(0, "crash2", .5 + .06 * k)
        elif name in ("c1", "c2", "c3"):
            if k == 12: H(0, "crash", 1); H(0, "kick", 1); H(0, "crack", .9); continue
            if k == 13: H(0, "crash2", 1); H(0, "kick", 1); H(0, "crack", .9); fill(2, ["crack", "crack", "crack", "crack", "crack", "tom1", "floor", "floor"]); H(2, "kick", .9); H(3, "kick", .9); continue
            if k in (0, 4, 8): H(0, "crash", .97)
            if k in (2, 6, 10) and name != "c1": H(0, "crash2", .85)
            for q in ((0, 2, 2.5) if k % 2 == 0 else (0, 1.5, 2, 3.5)): H(q, "kick", .97)
            for q in (1, 3): H(q, "crack", .97, .002)
            for e in range(8): H(e / 2, "hat_open" if name == "c1" or e % 2 else "wash", .78 if e % 2 == 0 else .5)
            if k == 7: fill(3, ["crack", "crack", "tom1", "floor"])
            if k == 11: fill(3, ["crack", None, "crack", None])
        elif name == "v2":
            for q in ((0, 2, 2.5) if k % 2 == 0 else (0, 1.5, 2.5)): H(q, "kick", .94)
            for q in (1, 3): H(q, "snare", .9, .002)
            for q in range(4): H(q + .5, "hat", .6)
            if k == 0: H(0, "crash", .85)
            if last: fill(3, ["crack", "crack", "floor", "floor"])
        elif name == "bridge":
            if k < 8: H(0, "kick", .7); H(2, "edge", .5); [H(q, "ride", .42 if q % 2 else .52) for q in range(4)] if k >= 4 else None; H(2.5, "kick", .5) if k % 2 else None
            else:
                for q in range(4): H(q, "kick", .7 + .07 * (k - 8))
                n = 8 if k < 10 else 16
                for j in range(n): H(4 * j / n, "snare", .34 + .15 * (k - 8) + .1 * j / n)
                if k == 8: H(0, "crash2", .5)
                if last: [H(2 + j / 4, "floor", .8 + .02 * j) for j in range(8)]
        elif name == "c4":  # everybody dancing: a kick on every beat and the hats thrown open in between
            if k in (6, 7): H(0, "crash", 1); H(0, "crash2", .9) if k == 7 else None; H(0, "kick", 1); H(0, "crack", .95); continue
            if k % 2 == 0: H(0, "crash" if k % 4 == 0 else "crash2", .97)
            for q in range(4): H(q, "kick", .97); H(q + .5, "hat_open", .85); H(q, "hat", .6); H(q, "snare", .92, .002) if q % 2 else None
            if k == 3: fill(3, ["crack", "tom1", "tom2", "floor"])
            if k == 5: fill(2, ["crack", "crack", "tom1", "tom1", "tom2", "tom2", "floor", "floor"])
    got = K.play(ev, N / SR, 5); z = lambda k: got.get(k, np.zeros((N, 2), "f"))[:N]
    for bar, a, n in STOP:  # hands on the cymbals
        i, j = round((at(bar, a) - .02) * SR), round(at(bar, a + n) * SR); m = round(.09 * SR); g = np.zeros(j - i, "f"); g[:m] = np.linspace(1, 0, m) ** 1.5
        for k in ("over", "cymbals", "hat", "wires"): got[k][i:j] *= g[:, None]
    i = round(at(S("street", 4), 2.2) * SR); got["over"][i:round(at(S("riff")) * SR) - 200] = 0; got["cymbals"][i:round(at(S("riff")) * SR) - 200] = 0
    kick = fx(z("kick"), bell(62, 5, 1.1), bell(330, -8, .8), bell(3600, 7, .8), comp(-16, 4, 6, 60)); snare = fx(z("snare") + .55 * z("wires"), bell(195, 3.5, 1.1), bell(520, -4, 1.2), bell(4200, 5, .7), shelf(7000, 3), comp(-18, 4, 5, 90)); toms = fx(z("toms"), bell(110, 4), bell(420, -6, .8), bell(3500, 5), comp(-18, 3, 8, 90))
    over = fx(band(z("over"), 180, 17000), bell(420, -3), shelf(9000, 1.5), comp(-24, 3, 4, 110)); hats = fx(band(z("hat") + z("cymbals"), 350, 17000), comp(-24, 2, 3, 80))
    air = room(band(z("snare") + .7 * z("toms") + .35 * z("kick") + .5 * z("over"), 140, 9000), .55, .62, 6500); air = fx(air, comp(-30, 8, 2, 70)); return dict(kick=kick, snare=snare, toms=toms, over=over, hats=hats, garage=air)


def party():
    """Hands and a tambourine: whoever was not holding an instrument."""
    rng, ev = np.random.default_rng(15), []
    def H(bar, q, name, v, late=0.0): ev.append((at(bar, q) + late + rng.normal(0, .003), name, float(np.clip(v * rng.uniform(.92, 1.06), .05, 1))))
    def hands(bar, q, v, people=4): [H(bar, q, ("clap_group", "clap", "clap_group", "clap")[j % 4], v * rng.uniform(.75, 1), .002 + abs(rng.normal(0, .009))) for j in range(people)]
    for bar in range(TOTAL):
        name, k = section(bar)
        if silent(bar, 1) or name[0] == "c" and k in (12, 13) or name == "c4" and k > 5: continue
        if name in ("riff", "t1", "v2", "ohs", "c4") or name == "c3" and k >= 8: [hands(bar, q, .8 if name != "v2" else .62) for q in (1, 3)]
        if name == "bridge" and k >= 8: [hands(bar, q, .4 + .12 * (k - 8), 3) for q in range(4)]
        if name in ("riff", "t1", "c2", "ohs", "c3", "c4"): [H(bar, e / 2, "tambourine", .72 if e in (2, 6) else .38 if e % 2 else .3, .004) for e in range(8)]
        if name == "c1" or name == "v1" and k >= 8: [H(bar, q, "tambourine", .6, .004) for q in (1, 3)]
    got = small_kit.play(ev, N / SR, seed=31); z = np.zeros((N, 2), "f"); return dict(claps=fx(got.get("clap", z), comp(-26, 4, 1, 70), bell(1100, 1.5), shelf(6000, -3)), tambourine=fx(got.get("tambourine", z), comp(-36, 3, 1, 60), shelf(9000, -2)))


PLAYERS = dict(tight=lambda: rhythm(0), bright=lambda: rhythm(1), ring=ring, answer=lead, clean=clean, bass=bass, drums=drums, party=party)
