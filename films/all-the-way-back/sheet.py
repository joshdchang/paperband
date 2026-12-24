"""python sheet.py PICTURES ..  -> out/sheet.jpg, side by side"""
import cv2, sys, numpy as np
P = sys.argv[1:]; a = [cv2.imread(p if "/" in p else f"out/try/{float(p):.3f}.jpg") for p in P]; a = [cv2.resize(x, (1040, 585), interpolation=cv2.INTER_AREA) for x in a]; a += [np.zeros_like(a[0])] * (len(a) % 2); cv2.imwrite("out/sheet.jpg", np.vstack([np.hstack(a[i:i + 2]) for i in range(0, len(a), 2)]), [1, 92])
