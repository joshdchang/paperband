"""A clip whose camera moves, held still, so that whoever is in it can be sewn in one place.

    ./run.sh steady.py swing     -> plates/swing_still_*.npy    moved back by however far the place behind her has moved
    ./run.sh steady.py dog2      -> plates/dog2_run_*.npy       one whole stride, kept to one size, so that it can go round and round
"""
import sys, cv2, numpy as np
P = "plates/"
load = lambda n: [np.load(f"{P}{n}_{q}.npy", mmap_mode="r") for q in ("rgb", "a", "lab")]


def write(to, frames, H, W):
    """frames: (rgb, a, lab, matrix) for each drawing."""
    o = [np.lib.format.open_memmap(f"{P}{to}_{q}.npy", "w+", np.uint8, (len(frames), H, W, *t)) for q, t in (("rgb", (3,)), ("a", ()), ("lab", ()))]
    for k, (*v, M) in enumerate(frames):
        for q in range(3): o[q][k] = cv2.warpAffine(np.array(v[q]), np.float32(M), (W, H), flags=0 if q == 2 else 1, borderMode=cv2.BORDER_REPLICATE if q == 0 else cv2.BORDER_CONSTANT)


def swinging(n="swing"):
    rgb, a, lab = load(n); d = [np.zeros(2)]; last = None; H, W = a.shape[1:]
    for k in range(len(rgb)):
        g = cv2.cvtColor(np.array(rgb[k]), cv2.COLOR_RGB2GRAY); away = (cv2.dilate(np.array(a[k]), np.ones((41, 41), np.uint8)) < 40).astype(np.uint8)
        if last is not None:
            p = cv2.goodFeaturesToTrack(last[0], 500, .01, 12, mask=last[1]); q, ok, _ = cv2.calcOpticalFlowPyrLK(last[0], g, p, None, winSize=(25, 25)); m = (q - p)[ok[:, 0] > 0].reshape(-1, 2); d.append(d[-1] + np.median(m, 0))
        last = g, away
    d = np.array(d); f = np.load(f"{P}{n}_fingers.npy"); x = np.nanmean(f[:, :, 9, 0], 1) - d[:, 0]; ok = np.isfinite(x); t = np.arange(len(x)); best = None
    for T in np.arange(40, 70, .5):  # she swings about one place: what is left over after the swinging is the person with the camera walking
        A = np.c_[np.ones(len(t)), t, np.cos(2 * np.pi * t / T), np.sin(2 * np.pi * t / T)]; c, *_ = np.linalg.lstsq(A[ok], x[ok], rcond=None); r = ((A @ c - x)[ok] ** 2).sum()
        if best is None or r < best[0]: best = r, c
    c = best[1]; d[:, 0] += c[0] + c[1] * t - 760
    write(n + "_still", [(rgb[k], a[k], lab[k], [[1, 0, -d[k, 0]], [0, 1, -d[k, 1]]]) for k in range(len(rgb))], H, W)
    h = np.load(f"{P}{n}_hand.npy"); h[:, :2] -= d; np.save(f"{P}{n}_still_hand.npy", h); f[..., :2] -= d[:, None, None]; np.save(f"{P}{n}_still_fingers.npy", f)


def running(n="dog2", first=1, last=28, grows=1.115, foot=(1080, 655)):
    """From one stride to the same place in the next, the dog comes this much nearer. The sun gets into the glass half way: what it adds is taken off again."""
    rgb, a, lab = load(n); H, W = a.shape[1:]; o, hand = [], []
    for k in range(first, last):
        s = grows ** (-(k - first) / (last - first)); M = np.array([[s, 0, foot[0] * (1 - s)], [0, s, foot[1] * (1 - s)]]); im = np.array(rgb[k]).astype(np.float32); m = np.array(a[k]) > 160
        g = cv2.cvtColor(np.array(rgb[k]), cv2.COLOR_RGB2GRAY).astype(np.float32); d = cv2.resize(np.where(m, g, 255), None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA); veil = cv2.GaussianBlur(cv2.erode(d, np.ones((15, 15), np.uint8)), (0, 0), 7); veil = np.clip(cv2.resize(veil, (W, H)) - 12, 0, 90)[..., None]
        im = np.clip((im - veil) * 235 / (235 - veil), 0, 255).astype(np.uint8); q = np.nonzero(m[:430].any(0))[0][0]; y = np.nonzero(m[:430, q:q + 6].any(1))[0].mean(); hand.append(M @ [q + 56, y + 30, 1]); o.append((im, a[k], lab[k], M))
    write(n + "_run", o, H, W); h = np.array(hand); h = sum(np.roll(h, i, 0) * w for i, w in ((-1, .25), (0, .5), (1, .25))); np.save(f"{P}{n}_run_hand.npy", np.c_[h, np.ones(len(h))])


dict(swing=swinging, dog2=running)[sys.argv[1]]()
