"""Who is on the quilt. Each has a patch, and holds the thread somewhere between the needle hole where it comes up and their own hand; behind the hand it goes through to the back and on to the next.

    ./run.sh cast.py NAME      sew one of them, every drawing, into out/sewn/NAME.npz
"""
import os, sys, cv2, numpy as np
from functools import lru_cache
import people
from cloth import *

SKIN = ["#2c1c16", "#5e4030", "#96694a", "#c99a70", "#ecc9a0"]; DARK = ["#1a100c", "#38221a", "#5f3d2b", "#8a5e42", "#b58862"]
# cell on the quilt; clip, its size and place on the patch; colours from dark to light for each region; the colour under them; hole: where their end of the thread comes up
def eyes(rgb, lab):
    """The cat's eyes are not fur."""
    h = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV); m = ((h[..., 0] > 21) & (h[..., 0] < 48) & (h[..., 1] > 105) & (h[..., 2] > 62) & (lab > 0)).astype(np.uint8); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); return np.where(m > 0, 10, lab).astype(np.uint8)


def flesh(rgb, lab):
    """An arm across the hair or the dress is still an arm: where it was taken for either, its own colour says so."""
    h = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV); b = cv2.GaussianBlur(rgb, (0, 0), 3).astype(int); near = cv2.dilate(np.isin(lab, (2, 3)).astype(np.uint8), np.ones((61, 61), np.uint8))
    m = (np.isin(lab, (1, 4, 5)) & (b[..., 0] > b[..., 2] + 28) & (b[..., 0] > 95) & (near > 0)).astype(np.uint8); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)), cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8)); return np.where((m > 0) & np.isin(lab, (1, 4, 5)), 3, lab).astype(np.uint8)


def dressed(rgb, lab):
    """His shirt and his tie are not his jacket."""
    g = cv2.GaussianBlur(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), (0, 0), 1.5); on = np.isin(lab, (4, 5, 6)); shirt = cv2.morphologyEx((on & (g > 142)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); between = cv2.morphologyEx(shirt, cv2.MORPH_CLOSE, np.ones((9, 91), np.uint8))
    tie = cv2.morphologyEx((on & (g > 62) & (shirt == 0) & (between > 0)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); _, c = cv2.connectedComponents(cv2.morphologyEx((on & (g > 55) & (shirt == 0)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))); ids = np.unique(c[tie > 0]); tie = np.isin(c, ids[ids > 0]).astype(np.uint8)  # and the end of it, below the shirt
    o = np.where(on, 4, lab); o[(on) & (g > 70)] = 5; o[(on) & (g > 70) & (between == 0) & (cv2.dilate(shirt, np.ones((15, 15), np.uint8)) == 0)] = 4; o[tie > 0] = 6; return o.astype(np.uint8)


def tackle(rgb, lab):
    """The reel is steel and the rod is cane."""
    m = (lab == 8).astype(np.uint8); e = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); reel = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_OPEN, e(97)), e(15)); return np.where((m > 0) & (reel > 0), 7, lab).astype(np.uint8)


def flying(rgb, lab):
    """The child's dress is not the mother's, and the tail is the kite's."""
    h = cv2.cvtColor(cv2.GaussianBlur(rgb, (0, 0), 2), cv2.COLOR_RGB2HSV); m = ((lab == 4) & (h[..., 0] > 24) & (h[..., 0] < 75) & (h[..., 1] > 70)).astype(np.uint8); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8)); o = np.where((m > 0) & (lab == 4), 5, lab); o = np.where(lab == 7, 8, o); n, c, box, mid = cv2.connectedComponentsWithStats((o == 4).astype(np.uint8))
    if n > 2:  # scraps of the wrong colour: beside the child they are hers, in the air they are the kite's
        hers = 1 + int(np.argmax(box[1:, 4]))
        for i in range(1, n):
            if i != hers: o[c == i] = 5 if mid[i][0] > mid[hers][0] and mid[i][1] > 400 else 8
    return o.astype(np.uint8)


def sat(rgb, lab):
    """What is hair is hair as far as it goes, and a knee is trousers."""
    y, x = np.mgrid[0:lab.shape[0], 0:lab.shape[1]]; o = lab.copy(); o[(lab == 4) & (y < 300)] = 5; o[(lab == 4) & (y < 300) & (x < 420)] = 1; o[(lab == 4) & (y > 660)] = 5; o[(o == 4) & (rgb.mean(2) > 52)] = 5; return o


def whole(rgb, lab):
    """Nothing hanging in the air on its own."""
    n, c, box, _ = cv2.connectedComponentsWithStats((lab > 0).astype(np.uint8)); return np.where(np.isin(c, np.nonzero(box[:, 4] < 900)[0]), 0, lab).astype(np.uint8)


HAIR, FAIR = ["#0c0a0c", "#1c181a", "#332b29", "#574a42", "#8b7a68"], ["#4a3118", "#7d5526", "#b3823f", "#d9b36c", "#f0dba6"]
WOOD, STEEL = ["#24150c", "#51301a", "#8a5527", "#c0853f", "#e8c07c"], ["#0b0e12", "#1f262d", "#424d57", "#7f8c95", "#cdd6d8"]
CAST = {
    "fisher": dict(cell=(0, 2), clip="fisher", take=(2, 114), scale=1.5, put=(0, 0), under="#10151b", hole=(560, 800), face=(1500, 700), tell=tackle, fine={3: .7, 8: .8}, colours={8: ["#3a2415", "#7d5330", "#b98a52", "#e6c891"], 3: SKIN, 2: SKIN, 1: HAIR, 4: ["#6b5a2a", "#a98e3f", "#d9bd63", "#eedc96"], 7: STEEL}),
    "dog": dict(cell=(0, 1), clip="dog2_run", tone=(.14, .47), loop=True, flip=True, scale=1.2, put=(30, 104), under="#16110f", hole=(1700, 360), face=(1230, 480), colours={9: ["#0e0c10", "#1d191e", "#3b3338", "#7a5f49", "#c4a67c", "#f3ebd8"]}),
    "swing": dict(cell=(0, 0), clip="swing_still", scale=1.25, put=(35, 180), under="#5d5748", hole=(1090, 138), cords=(925, 140), give=.04, face=(985, 500), tell=whole, fine={2: .5, 3: .66, 1: .85, 6: .75, 8: .85, 4: .9}, colours={1: HAIR, 2: SKIN, 3: SKIN, 4: ["#a29a83", "#cec6ad", "#e6dfca", "#f8f4e6"], 6: ["#3b2417", "#7a4a2c", "#b98a62", "#efe2c6"], 8: WOOD}),
    "kite": dict(cell=(1, 0), clip="kite", take=(34, 96), scale=1.5, put=(0, 0), under="#4a3a1c", hole=(1780, 170), cords="string", face=(1010, 480), tell=flying, fine={1: .8, 2: .52, 3: .62, 4: .85, 5: .8, 8: .8}, colours={1: HAIR, 2: SKIN, 3: SKIN, 4: ["#7a5417", "#b5832a", "#deb04a", "#f4da90"], 5: ["#8f8a78", "#cfc8b2", "#ece5d2", "#faf6ea"], 6: SKIN, 8: ["#251a36", "#46336a", "#7a62a4", "#c8b6da"]}),
    "phone": dict(cell=(2, 0), clip="phone", take=(0, 89), scale=1.5, put=(0, 0), under="#223c40", hole=(1650, 860), face=(700, 380), fine={2: .6, 3: .7, 8: .8}, colours={1: ["#150d0a", "#33200f", "#6b431f", "#b07a3c"], 2: SKIN, 3: SKIN, 4: ["#1d4347", "#2f6a6b", "#5b9a94", "#a5cfc3", "#dcebdc"], 5: STEEL, 8: STEEL, 7: STEEL}),
    "sitter": dict(cell=(2, 1), clip="sitter", take=(12, 98), scale=1.2, put=(-10, 205), under="#3b3526", hole=(1700, 968), face=(560, 520), tell=sat, fine={1: .85, 2: .52, 3: .7, 4: .9, 5: .9}, colours={1: HAIR, 2: SKIN, 3: SKIN, 4: ["#5a3d10", "#96691e", "#cc9833", "#ecc76c"], 5: ["#77705f", "#aba491", "#d6cfbc", "#f1ecdd"], 6: SKIN, 8: STEEL}),
    "violin": dict(cell=(2, 2), clip="violin", take=(1, 120), scale=1.5, put=(0, 0), under="#15131a", hole=(1700, 250), face=(1000, 400), tell=flesh, colours={1: HAIR, 2: SKIN, 3: SKIN, 4: ["#0d0f1a", "#1d2136", "#343b5a", "#5c6689"], 8: WOOD, 7: WOOD, 5: SKIN}),
    "cat": dict(cell=(1, 2), clip="cat_watch", scale=1.5, put=(0, 0), under="#3d3a38", hole=(1020, 90), face=(1640, 420), tell=eyes, colours={10: ["#1a1408", "#8a7420", "#d3b53a", "#f2dd78"], 9: ["#100e13", "#242028", "#403a42", "#6d625a", "#b9ab95", "#f3ecdc"]}),
    "man": dict(cell=(1, 1), clip="man", scale=1.5, put=(0, 0), under="#2a2019", hole=None, face=(960, 330), tell=dressed, fine={2: .54, 3: .66, 5: .8, 6: .8}, colours={1: ["#120d0b", "#2a1d16", "#46301f", "#6b4b30"], 2: SKIN, 3: SKIN, 4: ["#33271e", "#54402f", "#735a42", "#94795a"], 5: ["#7d776a", "#b9b2a0", "#ddd6c3", "#f3eee0"], 6: ["#1d2f2e", "#304a47", "#4b6b64", "#78968b"]}),
}
ORDER = ["fisher", "dog", "swing", "kite", "phone", "sitter", "violin", "cat"]  # the way the thread goes, round the one in the middle

# the two colours of thread each linen is woven from, up and across
LINEN = {(0, 0): ("#3a4130", "#4f553d"), (1, 0): ("#66777f", "#87959a"), (2, 0): ("#7c5830", "#967245"), (0, 1): ("#a59a82", "#bcb299"), (1, 1): ("#10141f", "#1b2130"), (2, 1): ("#22383a", "#324a4a"), (0, 2): ("#15273a", "#243b50"), (1, 2): ("#43301f", "#5d4631"), (2, 2): ("#4c4a52", "#6a6770")}
BACK = ("#8d836f", "#a59b86")  # the lining


def linen(c, r): return [lin(h) for h in LINEN[c, r]] if (c, r) in LINEN else [lin("#14110f") * .35] * 2


def corner(name): c, r = CAST[name]["cell"]; return np.array([c * PW, r * PH], float)


@lru_cache(None)
def sewn(name): return {k: np.load(f"out/sewn/{name}_{k}.npy", mmap_mode="r") for k in ("st", "n", "hand", "mask", "lab")}


here = lambda name: os.path.exists(f"out/sewn/{name}_n.npy")


def stitch(name):
    c = CAST[name]; s, ox, oy = c["scale"], *c["put"]; frm, to = c.get("take", (0, None)); S = people.sew(c["clip"], s, ox, oy, R, frm, to, c.get("flip", False), (PW, PH), 3, True, 1.12, c.get("merge", {}), c.get("tell"), c.get("fine", {})); al, hd = np.load(f"{people.PL}{c['clip']}_a.npy", mmap_mode="r"), f"{people.PL}{c['clip']}_hand.npy"; w0 = al.shape[2]; to = to or len(al); hand = np.load(hd)[frm:to, :2].astype(float) if os.path.exists(hd) else np.full((to - frm, 2), np.nan)
    for i in range(2):  # where the hand was not seen it is on its way between where it was
        ok = np.isfinite(hand[:, i]); hand[:, i] = np.interp(np.arange(len(hand)), np.nonzero(ok)[0], hand[ok, i]) if ok.any() else (640, 360)[i]
    hand = np.stack([np.convolve(np.pad(hand[:, i], 1, mode="edge"), [.25, .5, .25], "valid") for i in range(2)], 1); hx = w0 - hand[:, 0] if c.get("flip") else hand[:, 0]
    os.makedirs("out/sewn", exist_ok=True); n = np.cumsum([0] + [len(q) for q in S]); rgb, lab = (np.load(f"{people.PL}{c['clip']}_{q}.npy", mmap_mode="r")[frm:to] for q in ("rgb", "lab")); tell = c.get("tell")
    for q, v in dict(st=np.concatenate(S).astype(np.float32), hand=np.c_[hx * s + ox, hand[:, 1] * s + oy], mask=np.array(al[frm:to]) if tell is None else np.stack([np.where(cv2.dilate((tell(np.array(x), np.array(y)) > 0).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0, m, 0) for x, y, m in zip(rgb, lab, al[frm:to])]), lab=np.array(lab) if tell is None else np.stack([tell(np.array(x), np.array(y)) for x, y in zip(rgb, lab)]), n=n).items(): np.save(f"out/sewn/{name}_{q}.new.npy", v); os.replace(f"out/sewn/{name}_{q}.new.npy", f"out/sewn/{name}_{q}.npy")
    if "cords" in c: 
        o = dict(swing=roped, kite=flown)[name](c["clip"], np.load(f"out/sewn/{name}_lab.npy", mmap_mode="r"), frm) * s + np.array(c["put"]); np.save(f"out/sewn/{name}_cords.npy", o)
        if name == "kite": np.save(f"out/sewn/{name}_hand.npy", o[:, 0])


def level(o):
    """The path of a few points, with the gaps bridged and the jumps taken out."""
    for i in np.ndindex(o.shape[1:]):
        v = o[(slice(None), *i)]; ok = np.isfinite(v); v = np.interp(np.arange(len(v)), np.nonzero(ok)[0], v[ok]); v = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(v, 3, mode="edge"), 7), 1); o[(slice(None), *i)] = np.convolve(np.pad(v, 2, mode="edge"), np.array([1, 4, 6, 4, 1]) / 16, "valid")
    return o


def roped(clip, lab, frm):
    """Where the ropes of a swing go: each hand, and under it the corner of the seat."""
    f = np.load(f"{people.PL}{clip}_fingers.npy")[frm:, :, 9, :2]; o = np.full((len(lab), 4, 2), np.nan)
    for k in range(len(lab)):
        y, x = np.nonzero(lab[k] == 8); l, r = sorted(f[k].tolist()); mid = (l[0] + r[0]) / 2; o[k, 0], o[k, 2] = l, r
        for i, m in ((1, x < mid), (3, x >= mid)):
            if m.sum() > 60: top = np.percentile(y[m], 4); q = m & (y <= top + 6); o[k, i] = x[q].mean(), top
    return level(o)


def flown(clip, lab, frm):
    """The corner of the kite, and the hand of the child who has the string."""
    o = np.full((len(lab), 2, 2), np.nan)
    for k in range(len(lab)):
        for i, (q, low) in enumerate(((8, 0), (3, 430))):
            y, x = np.nonzero(lab[k][low:] == q)
            if len(x) > 60: e = np.percentile(x, 99.6); m = x > e - 9; o[k, i] = x[m].mean() - 4, y[m].mean() + low
    return level(o)


def cords(name, k, gone=0.):
    """What hangs between the hands and things on one patch, as (points, whether it is the red thread). It comes out with the rest of them."""
    o = np.load(f"out/sewn/{name}_cords.npy", mmap_mode="r")[turnround(name, k, gone)] + corner(name); g = max(0., 1 - 1.3 * gone); out = []
    if g <= .03: return out
    ways = [(o[0], o[1], 0, 0, True, 46)] if name == "kite" else [(corner(name) + CAST[name]["cords"], o[0], 0, 6, False, 5), (o[0], o[1], 16, 0, False, 5), (o[2], o[3], 16, 0, False, 5)]
    for a, b, i, j, red, sag in ways:
        d = b - a; l = np.hypot(*d) + 1e-6; a, b = (a + d * i / l, b - d * j / l) if l > 40 else (a, b); b = a + (b - a) * g; t = np.linspace(0, 1, 40)[:, None]; w = np.array([-d[1], d[0]]) / l * sag * g; z = np.full(40, 1.); z[[0, -1]] = -4; out.append((np.c_[a + (b - a) * t + w * np.sin(np.pi * t), z], red))
    return out


LEFT = dict(violin=40, sitter=52, phone=52, kite=42, swing=42, dog=2, fisher=60, cat=100)  # how each of them was when they were unpicked: the holes stay where they were


def rank(st, hand):
    """In what order the stitches of somebody come out: from the hand outwards, unevenly."""
    mx, my = (st[:, 0] + st[:, 2]) / 2, (st[:, 1] + st[:, 3]) / 2; d = np.hypot(mx - hand[0], my - hand[1]); d = d / d.max(); return d + .05 * np.sin(mx / 37 + 1.7 * np.sin(my / 53)) + .03 * (st[:, 16] - .5)


@lru_cache(4)
def pricked(name):
    (st, *_), hand, _ = figure(name, LEFT[name]); d = rank(st, hand); return np.r_[st[:, :2], st[:, 2:4]], np.r_[d, d], .55 + .5 * np.modf(np.r_[st[:, 16], st[:, 16]] * 77.7)[0]


def turnround(name, k, gone=0.):
    """Which drawing: to the end and back again, or round and round. Once a stitch of theirs is out they do not move any more."""
    N = len(sewn(name)["n"]) - 1; k = LEFT[name] if gone > 0 else int(k); k = k % (N if CAST[name].get("loop") else max(1, 2 * N - 2)); return k if k < N else 2 * N - 2 - k


def figure(name, k, gone=0.):
    """One drawing of somebody, in the quilt's units: (stitches, mask, matrix, colour under), where their hand is, and the empty holes. gone: how far they have been unpicked, 0 to 1, from the hand outwards."""
    c, z = CAST[name], sewn(name); N = len(z["n"]) - 1; k = turnround(name, k, gone); q = z["st"][z["n"][k]:z["n"][k + 1]]; o = corner(name); hand = z["hand"][k] + o; st = shift(people.colour(q, ramps(name), R, fine=c.get("fine", {}), tone=c.get("tone", (0., 1.))), *o); s, (ox, oy) = c["scale"], c["put"]; w0 = z["mask"].shape[2]
    M = np.float32([[-1 / s, 0, (o[0] + ox) / s + w0], [0, 1 / s, -(o[1] + oy) / s]]) if c.get("flip") else np.float32([[1 / s, 0, -(o[0] + ox) / s], [0, 1 / s, -(o[1] + oy) / s]]); mask, holes = z["mask"][k], None
    if gone > 0:
        d = rank(st, hand); e = gone * 1.16 - .06; on = d >= e; near = np.clip((e + .10 - d) / .10, 0, 1)[on]; st = st[on]; st[:, 9] += near ** 2 * (7 + 26 * st[:, 16] ** 3); st[:, 5] += near ** 2 * 5 * (st[:, 16] - .5); mask = None; p, d, o = pricked(name); holes = np.c_[p, o][d < e]
        if gone >= 1: hand = z["hand"][LEFT[name]] + corner(name)
    if mask is not None: L = z["lab"][k]; mask = np.dstack([mask, beneath(name)[L]])
    return (st, mask, M), hand, holes


@lru_cache(None)
def beneath(name):
    """What each part of somebody is laid over, so that a gap between two stitches is a darker thread and not a hole. As bytes, square-rooted."""
    o = np.zeros((256, 3), np.float32) + lin(CAST[name]["under"]); r = ramps(name)
    for q, v in r.items(): o[q] = v[len(v) // 2 - (q not in (2, 3))] * (.80 if q in (2, 3) else .75)
    return (np.sqrt(o) * 255).astype(np.uint8)


@lru_cache(None)
def ramps(name): return {k: [lin(h) for h in v] for k, v in CAST[name]["colours"].items()}


def hole(name): return corner(name) + np.array(CAST[name]["hole"], float)


if __name__ == "__main__":
    for n in sys.argv[1:]: stitch(n)
