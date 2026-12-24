"""Drawings side by side, to look at.   .venv/bin/python sheet.py ACT OUT COLUMNS WIDTH f f f ... | all"""
import sys, glob, cv2, numpy as np
act, out, c, W = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); F = sys.argv[5:]; P = sorted(glob.glob(f"out/draw/{act}/[0-9]*.png")) if F[0] == "all" else [f"out/draw/{act}/{int(f):04d}.png" for f in F]; A = []
for p in P:
    if cv2.imread(p) is None: print("not there yet", p); continue
    a = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32); a = a[..., :3] * (a[..., 3:] / 255) + 90 * (1 - a[..., 3:] / 255) if a.shape[2] == 4 else a; a = cv2.resize(a, (W, int(a.shape[0] * W / a.shape[1])), interpolation=cv2.INTER_AREA).clip(0, 255).astype(np.uint8).copy(); cv2.putText(a, p[-8:-4], (6, 20), 0, .6, (255, 255, 255), 3); cv2.putText(a, p[-8:-4], (6, 20), 0, .6, (0, 0, 0), 1); A.append(a)
h = max(a.shape[0] for a in A); A = [cv2.copyMakeBorder(a, 0, h - a.shape[0], 0, 0, cv2.BORDER_CONSTANT) for a in A]; A += [np.zeros_like(A[0])] * (-len(A) % c); cv2.imwrite(out, np.vstack([np.hstack(A[i:i + c]) for i in range(0, len(A), c)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
