"""python pace.py F ..  -> how fast the sand and the water really go by in the picture, beside how fast they should"""
import sys, numpy as np, cv2, os; os.environ.setdefault("NUMBA_NUM_THREADS", "4"); import film, draw, sea
W = draw.Walk(film.COUNT); P = film.way(); w = 1280; H = 720
def only(f):  # the water and sand with nobody on them
    c = W.cam(P[f], film.close(f / 24)); L = draw.light(c["u"]); L["up"] = 0; V = dict(xi=float(np.interp(P[f], W.gi, W.gx)), cx=c["x"], D=c["d"], hc=c["h"], foc=1.83 * H, hy=H * .5, w=w, H=H, s=c["s"], t=10., u=c["u"], f=0, sunx=640); return sea.behind(V, L), V
for f in map(int, sys.argv[1:]):
    a, V = only(f); b, V2 = only(f + 1); out = []
    for y in (430, 480, 640):
        d = V["foc"] * V["hc"] / (y - V["hy"]); should = -(V2["cx"] - V["cx"]) / d * V["foc"]; A, B = (cv2.GaussianBlur(q[y - 14:y + 14].mean(2).astype(np.float32), (0, 0), 1.2) for q in (a, b)); A = A - A.mean(1, keepdims=True); B = B - B.mean(1, keepdims=True); s = np.arange(-40, 41); e = [np.mean((A[:, 45:-45] - B[:, 45 + k:w - 45 + k]) ** 2) for k in s]; out.append(f"row {y}: {s[int(np.argmin(e))]} should be {should:.1f}")
    print(f"{f / 24:.0f} s |", " | ".join(out))
