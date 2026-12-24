"""Everybody he has annoyed, cut out of the wall they live on, for the last scene.   ./blend.sh sprites.py [who ...]  -> out/draw/sprites/WHO-0.png and where each belongs, in where.json
States: 0 1 looking at him, 2 3 looking up, 4 5 looking down the hole."""
import os, sys, json, cv2, math, numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/out/draw/sprites"; os.makedirs(OUT, exist_ok=True)
rd = lambda p: cv2.imread(f"{HERE}/out/draw/{p}.png", -1).astype(np.float32) / 255
def save(name, k, im, m, box, edge=None):
    """cut round, and keep only what is there"""
    im = im.copy(); im[..., 3] = im[..., 3] * m if im.shape[2] == 4 else 1; r, c = np.nonzero(im[..., 3] > .02); H, W = m.shape; a, b, u, v = max(0, r.min() - 6), min(H, r.max() + 7), max(0, c.min() - 6), min(W, c.max() + 7); X = lambda q: box[0] + q / W * (box[1] - box[0]); Z = lambda q: box[3] - q / H * (box[3] - box[2]); cv2.imwrite(f"{OUT}/{name}-{k}.png", (im[a:b, u:v] * 255).clip(0, 255).astype(np.uint8)); w_ = f"{OUT}/where-{name}.json"; d = json.load(open(w_)) if os.path.exists(w_) else {}; d[str(k)] = [X(u), X(v), Z(b), Z(a)]; json.dump(d, open(w_, "w"))
def soft(m, s=1.2): return np.clip((cv2.GaussianBlur(m.astype(np.float32), (0, 0), s) - .25) * 2, 0, 1)
def wall(who, name, near, dogs=("coat", "coat2", "tan", "scarf"), grow=.03):
    os.environ["WHO"] = who; import act_guests as g
    for k in range(6):
        im = rd(f"guests-{who}/{k:04d}"); H, W = im.shape[:2]; h = (g.WIDE[1] - g.WIDE[0]) / W; L = g.cast(k); L = L[0] if isinstance(L, tuple) else L; what, _, _, names = L.look(*g.WIDE, h, -3, 1.2); what = what[:H, :W]; x = g.WIDE[0] + (np.arange(W) + .5) * h; m = (what >= 0) & near(x)[None] & ~np.isin(what, [names.index(n) for n in dogs + ("ballgrid", "silver2", "lava", "lavaglow", "leaf") if n in names]); lab, n = nd.label(m); big = np.argmax(nd.sum(m, lab, range(1, n + 1))) + 1; m = nd.binary_fill_holes(lab == big); m = nd.distance_transform_edt(~m) * h < grow; save(name, k, im, soft(m), g.WIDE)
def alone(src, name, frames, box):
    for k, f in enumerate(frames): im = rd(f"{src}/{f:04d}"); save(name, k, im, np.ones(im.shape[:2]), box)
def slab():
    """the hunter, on a piece of the cave: it broke off when he pulled"""
    import cave; r = np.random.default_rng(3); b = cave.WIDE
    for k, f in enumerate((148, 150, 150, 152, 148, 152)):
        im = rd(f"cave/{f:04d}"); H, W = im.shape[:2]; h = (b[1] - b[0]) / W; r = np.random.default_rng(3); cx, cz = (6.32, 6.10) if f > 100 else (6.95, 6.10); a = np.linspace(0, 2 * math.pi, 15)[:-1] + r.uniform(-.12, .12, 14); P = np.c_[cx + 1.02 * np.cos(a) * r.uniform(.86, 1.08, 14), cz + .93 * np.sin(a) * r.uniform(.90, 1.06, 14)]; P[:, 1] = P[:, 1].clip(5.42, 6.92); q = np.c_[(P[:, 0] - b[0]) / h, (b[3] - P[:, 1]) / h]; m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [q.astype(int)], 1); rim = np.zeros((H, W), np.uint8); cv2.fillPoly(rim, [(q + (13, 9)).astype(int)], 1); rim = (rim | nd.binary_dilation(m, iterations=2)) & ~m.astype(bool); d = nd.distance_transform_edt(m); im[..., :3] *= (.86 + .30 * np.clip(d / 9, 0, 1))[..., None]; nz = nd.gaussian_filter(r.normal(size=(H, W)), 2.); im[rim > 0, :3] = (np.array((.16, .27, .40)) * (1 + 1.4 * nz[rim > 0])[:, None]).clip(0, 1); im[(rim > 0) | (m > 0), 3] = 1; save("hunter", k, im, soft((m | rim) > 0), b)
def pal():
    """the other dog, who is still only a drawing"""
    import middle, puppet as p_, world as w; from sculpt import Lump, turn; from puppet import pose
    A = middle.Paper(); mirror = 1
    for k in range(6):
        s = k // 2; look = ((.95, -.25, .10), (.85, -.30, .50), (.80, -.42, -.42))[s]; x = 2.5; p = pose(path=np.c_[np.full(8, x), np.full(8, .2), np.linspace(-4.2, -2.30, 8)], neck=-2.3, thick=.86, head=(x + .22 + .05 * (s == 2), -.5, -1.62 + .03 * (k % 2) - .06 * (s == 2)), yaw=-30, roll=(-6, -20, 14)[s], s=.90, jaw=(17, 8, 5)[s], tongue=(1., 0, 0)[s], swing=(-.7, .7)[k % 2], ears=(4 + 8 * (k % 2), 10 + 8 * (k % 2)), look=look); L = Lump(); p_.hound(L, p); middle.hat(L, p, 10 + 5 * k); g = middle.Page(300 + k); S_ = g.see(L); g.trace(S_, 1, .72, .0086); g.trace(S_, 1, .40, .0066, wob=.017); g.hatch(S_, 7500, 31 + k, .80, (p["head"][0], p["head"][2])); R = p_.frame(p); hd = lambda a, b: (np.asarray(p["head"]) + R @ np.array((a, 0, b)) * p["s"])[[0, 2]]; g.circle(hd(0, .05), .49, 20, .94, 1.7, r=.009, dark=.46, blue=True, wob=.009); g.circle(hd(1.15, -.12), .22, 0, .9, 1.6, r=.008, dark=.42, blue=True, wob=.009); g.line([hd(-.55, .12), hd(1.65, -.13)], r=.007, dark=.36, blue=True)
        lead = np.clip(g.lead * A.tooth, 0, .93)[..., None]; blue = np.clip(g.blue * A.tooth, 0, .9)[..., None]; c = A.pap * 1.02 * (1 - blue) + A.bl * blue; c = c * (1 - lead) + A.gr * lead; c = np.clip(c, 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055); m = cv2.resize((S_[0] >= 0).astype(np.float32), (g.W, g.H)) > .5; m = nd.distance_transform_edt(~m) / middle.D < .085; m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 9) > .5; save("pal", k, np.concatenate([c[..., ::-1], np.ones((g.H, g.W, 1))], -1).astype(np.float32), soft(m), middle.WIDE)
if __name__ == "__main__":
    who = sys.argv[1:] or ["pal", "hunter", "lady", "soldier", "gent", "rex"]
    if "pal" in who: pal()
    if "hunter" in who: slab()
    if "lady" in who: wall("party", "lady", lambda x: x < 4.3)
    if "soldier" in who: wall("romans", "soldier", lambda x: x > 6.1, dogs=("leaf",))
    if "gent" in who: import act_tea; alone("tea-gent", "gent", (6, 18, 60, 60, 120, 120), act_tea.WIDE)
    if "rex" in who: import act_dinos; alone("dinos-r_", "rex", (140, 140, 66, 110, 206, 206), act_dinos.WIDE)
