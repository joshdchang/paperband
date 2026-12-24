"""Only some of a take, to send somewhere.   slim.py TAKE FROM TO -> out/slim/TAKE.npz"""
import sys, os, numpy as np
n, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); d = dict(np.load(f"out/{n}.npz")); d["X"] = d["X"][a:b]; d["C"] = d["C"][a:b]; d["first"] = a; os.makedirs("out/slim", exist_ok=True); np.savez(f"out/slim/{n}.npz", **d)
