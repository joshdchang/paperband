"""A quick look without Blender: painted back to front.   ./blend.sh peep.py TAKE frame,frame,... [yaw]"""
import sys, cv2, numpy as np
d = np.load(f"out/{sys.argv[1]}.npz"); T = d["T"]; to = d["to"]; R = []; col = np.random.default_rng(1).uniform(90, 235, (len(to), 3)); fc = np.repeat(np.arange(len(to) - 1), np.diff(to)); yaw = np.radians(float(sys.argv[3]) if len(sys.argv) > 3 else 25)
for f in map(int, sys.argv[2].split(",")):
    X = d["X"][f].astype(float) * 40 / 32767; c = X.mean(0); x = X - (c[0], c[1], 0); u = x[:, 0] * np.cos(yaw) + x[:, 1] * np.sin(yaw); w = -x[:, 0] * np.sin(yaw) + x[:, 1] * np.cos(yaw); s = 62; p = np.c_[380 + u * s, 940 - x[:, 2] * s]; n = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; sh = .45 + .55 * np.abs(n @ np.array([.5, -.5, .7])); o = np.argsort(-w[T].mean(1)); im = np.full((980, 760, 3), (190, 150, 90), np.uint8)
    for k in o: cv2.fillConvexPoly(im, p[T[k]].astype(np.int32), tuple(col[fc[k]] * sh[k]))
    R.append(im)
cv2.imwrite("out/peep.jpg", np.hstack(R))
