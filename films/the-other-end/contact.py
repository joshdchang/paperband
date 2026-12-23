"""The finished drawings at a glance. ./run.sh contact.py [N]: every shot, N to a page -> out/look/page_K.jpg
./run.sh contact.py SHOT ... : the last drawing so far of each, larger -> out/look/new.jpg   (SHOT:K for drawing K)"""
import glob, os, sys, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
import stage, film
S = stage.SHOTS; A = sys.argv[1:]
def read(f, w, h, how=cv2.IMREAD_COLOR): return cv2.resize(cv2.imread(f, how), (w, h), interpolation=3) if f and os.path.exists(f) else np.zeros((h, w, 3), np.uint8)
def name(im, s): cv2.putText(im, s, (6, 16), 0, .45, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, s, (6, 16), 0, .45, (255, 255, 255), 1, cv2.LINE_AA); return im
def page(o, n, f): o = o + [np.zeros_like(o[0])] * (-len(o) % n); cv2.imwrite(f, np.vstack([np.hstack(o[i:i + n]) for i in range(0, len(o), n)]), [1, 92])
def one(i):
    k = stage.drawings(i)[0]; s = S[i]["name"]; return name(np.hstack([read(f"out/frames/{s}/{q:04d}.jpg", 320, 180, cv2.IMREAD_REDUCED_COLOR_4) for q in (k // 5, k - 1 - k // 5)]), s)
def big(s):
    s, _, k = s.partition(":"); f = f"out/frames/{s}/{int(k):04d}.jpg" if k else (sorted(glob.glob(f"out/frames/{s}/*.jpg")) or [""])[-1]; return name(read(f, 960, 540), s + " " + f[-8:-4])
with ThreadPoolExecutor(6) as p:
    if A and not A[0].isdigit(): page(list(p.map(big, A)), 2, "out/look/new.jpg")
    else:
        n = int(A[0]) if A else 24; o = list(p.map(one, range(len(S))))
        for g in range(0, len(o), n): page(o[g:g + n], 3, f"out/look/page_{g // n}.jpg")
