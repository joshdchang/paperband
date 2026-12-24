"""The walk.   python film.py W K N  -> frames K, K+N, K+2N .. in out/frames-W/ ;   python film.py  -> how long it is and how fast we go"""
import numpy as np, sys, os, cv2, time
FPS = 24; COUNT = 148; HALF = COUNT // 2
# seconds, and how many of them we pass in a second (as a part of full speed)
SPEED = [(0, .0), (3.0, .0), (13., 1.), (46., 1.), (54., .05), (58.5, .05), (65., 1.), (95., 1.), (105., .0), (120., .0)]; REST = 56.2; END = int(SPEED[-1][0] * FPS)
ease = lambda a, b, x: (lambda z: z * z * z * (z * (6 * z - 15) + 10))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def close(t):
    """how near we stand: at first so near that only the girl has a head; a little nearer again in the middle of the night, and at the end"""
    return .45 + .55 * ease(1.8, 12.5, t) - .10 * (ease(49, 56, t) - ease(58, 65, t)) - .53 * ease(104.5, 118, t)
def way():
    """where we are in every picture. While we step back we also move along, so that the dog is not seen, only its tail"""
    from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d
    t = np.arange(END) / FPS; v = PchipInterpolator(*zip(*SPEED))(t); m = int(REST * FPS); c = np.r_[0, np.cumsum(v)][:-1]; a, b, z = 1.32, HALF, COUNT + .45; p = np.where(np.arange(END) < m, a + c / c[m] * (b - a), b + (c - c[m]) / (c[-1] - c[m]) * (z - b)); return gaussian_filter1d(np.maximum(p, np.where(t < 20, 1.32 + (close(t) - .45) * 3.1, 0)), 9, mode="nearest") - .62 * ease(104.5, 118, t)
def frame(W, P, f, w):
    t = f / FPS; g = lambda f: W.cam(P[f], close(f / FPS)); a, b = g(max(f - 1, 0)), g(min(f + 1, END - 1)); pan = (b["x"] - a["x"]) / 2 * 1.83 * (w * 9 / 16) / g(f)["d"] * .45; return W.draw(P[f], t=t, w=w, close=close(t), f=f, pan=pan)
if __name__ == "__main__":
    P = way()
    if len(sys.argv) < 3: v = np.diff(P) * FPS; print(END, "pictures,", END / FPS, "s; past", round(v.max(), 2), "of them a second at most;", [(s, round(float(P[min(s * FPS, END - 1)]), 1)) for s in range(0, 112, 6)]); sys.exit()
    import draw; w, k, n = map(int, sys.argv[1:4]); d = f"out/frames-{w}"; os.makedirs(d, exist_ok=True); W = draw.Walk(COUNT); step = int(sys.argv[4]) if len(sys.argv) > 4 else 1; a, b = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, END); L = range(a, b, step)[k::n]; t0 = time.time()
    for j, f in enumerate(L):
        p = f"{d}/{f:05d}.jpg"
        if not os.path.exists(p): cv2.imwrite(p + ".tmp.jpg", frame(W, P, f, w), [1, 96]); os.replace(p + ".tmp.jpg", p)
        if j == 20: print("part", k, round((time.time() - t0) / 20, 2), "s a picture,", len(L), "to do", flush=True)
