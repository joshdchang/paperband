"""Everybody he barges in on. One way of building a person, dressed for the year; each layer then makes them out of its own stuff. They face right unless face=-1; hands, feet and head are put where they are wanted."""
import numpy as np, math
from sculpt import Lump, turn
FLIP = np.diag([-1., 1., 1.])


def person(L, at, s=1., face=1, hips=(0, 0, .80), chest=(.02, 0, 1.22), head=(.06, -.04, 1.72), hands=((.5, -.3, 1.4), (.45, .3, 1.5)), elbows=None, feet=((-.12, -.12, .05), (.16, .12, .05)), knees=None, skin="skin", top="top", legs="legs", shoe="shoe", sleeve=None, girth=1., yaw=-38, tilt=0, big=1.18, mouth="shout", lids="hair", cross=1., flare=0., look=(.6, -.7, .1), fist=False, point=False):
    b = Lump.sub(L, at, FLIP if face < 0 else None, s); hips, chest, head = (np.asarray(v, float) for v in (hips, chest, head)); sleeve = sleeve or top
    b.limb(top, [hips + (0, 0, .02), (hips + chest) / 2, chest], [.20 * girth, .19 * girth, .215 * girth], k=.12); b.cone(skin, chest + (0, 0, .15), head - (0, 0, .15), .085, .085, k=.05)
    for i, y in enumerate((-.12, .12)):
        f = np.asarray(feet[i], float); h = hips + (0, y * .9, -.02); k = np.asarray(knees[i], float) if knees else (h + f) / 2 + (.05, 0, .02); b.limb(legs, [h, k, f + (0, 0, .10)], [.15, .115, .09 + flare], k=.08); b.egg(shoe, f + (.08, -.01, .015), (.19, .10, .075), k=.02)
    for i, y in enumerate((-.20, .20)):
        a = chest + (0, y, .10); c = np.asarray(hands[i], float); e = np.asarray(elbows[i], float) if elbows else (a + c) / 2 + np.array([-.02, y * .4, -.10]); b.limb(sleeve, [a, e, e + (c - e) * .72], [.105, .085, .075], k=.06); b.cone(skin, e + (c - e) * .7, c, .055, .055, k=.02); d = (c - e) / (np.linalg.norm(c - e) + 1e-9); b.egg(skin, c + d * .05, .095, k=.03); up = np.cross(d, (0, -1, 0)); up /= np.linalg.norm(up) + 1e-9
        if fist: continue
        if point and i == 0: b.cone(skin, c + d * .08, c + d * .30, .036, .03, k=.02); b.cone(skin, c + d * .04, c + d * .05 + up * .14, .035, .028, k=.02); continue
        for q in (-1.1, -.45, .2, .85): v = d * math.cos(q * .55) + up * math.sin(q * .55); b.cone(skin, c + d * .07, c + v * .23, .034, .026, k=.02)
        b.cone(skin, c + d * .02, c + up * .13 + d * .06, .034, .028, k=.02)
    h = b.sub(head, turn(yaw=yaw, roll=tilt), big); h.egg(skin, (0, 0, .02), (.235, .215, .27), k=.06).egg(skin, (.05, 0, -.13), (.17, .16, .13), k=.06).egg("nose" if "nose" in L.root.names else skin, (.255, 0, .0), (.075, .055, .06), k=.03).egg(skin, (-.03, -.215, .0), (.05, .03, .07), k=.02)
    for y in (-.095, .095):
        h.egg("white", (.190, y, .095), (.055, .088, .098), k=0); d = np.asarray(look, float); h.egg("black", (.232, y + .018 * np.sign(d[1] or 1) * abs(d[1]) * -1 + d[1] * .02, .080 + d[2] * .02), (.035, .042, .050), k=0)
        if lids: h.cone(lids, (.215, y * 1.75, .238 + .028 * cross - .03 * min(cross, 0)), (.245, y * .35, .238 - .045 * cross), .018, .024, k=0)
    if mouth == "shout": h.egg("mouth", (.195, 0, -.145), (.055, .085, .075), k=0); h.box("white", (.225, 0, -.092), (.02, .06, .016), r=.008)
    elif mouth == "oh": h.egg("mouth", (.20, 0, -.14), (.045, .05, .065), k=0)
    elif mouth == "smile": h.limb("mouth", [(.17, -.115, -.105), (.215, -.05, -.155), (.225, 0, -.165), (.215, .05, -.155), (.17, .115, -.105)], [.018, .034, .040, .034, .018], k=0)
    elif mouth == "grim": h.limb("mouth", [(.19, -.09, -.165), (.215, 0, -.135), (.19, .09, -.165)], .018, k=0)
    return b, h


def tache(h, stuff="hair", r=.05, droop=.05): [h.limb(stuff, [(.245, .0, -.055), (.235, y * .6, -.065), (.18, y * 1.3, -.075 - droop)], [r, r * .9, r * .35], k=.02) for y in (-.12, .12)]
def curls(h, stuff, R, r, n=70, c=(-.05, 0, .10), seed=1, front=.12):
    """a great round head of hair, kept off the face"""
    rng = np.random.default_rng(seed)
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996; d = np.array([math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z])
        if d[0] > front and d[2] < .74: continue
        if d[2] < -.62: continue
        h.egg(stuff, np.asarray(c) + d * R * (.80 + .06 * rng.normal()), r, k=.03)
    h.egg(stuff, (c[0] - .16, c[1], c[2]), (R * .62, R * .86, R * .8), k=.03)
