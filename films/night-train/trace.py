"""Somebody out of a free clip: how lit they are and where they end, at the film's own 24 a second. ../../.venv/bin/python trace.py NAME CLIP [first last]  -> plates/NAME.npz, plates/NAME.jpg"""
import sys, cv2, numpy as np, onnxruntime as ort
from pathlib import Path
HERE = Path(__file__).parent; name, clip, *n = sys.argv[1:]; a, b = map(int, n or (0, 10 ** 6)); c = cv2.VideoCapture(str(HERE / f"ref/{clip}.mp4")); o = ort.SessionOptions(); o.intra_op_num_threads = 4; s = ort.InferenceSession(str(HERE / "../../models/rvm.onnx"), o, providers=["CPUExecutionProvider"]); r = [np.zeros((1, 1, 1, 1), np.float32)] * 4; G, A = [], []; k = 0
while k < b:
    ok, im = c.read()
    if not ok: break
    x = cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA); lift = (x / 255.) ** .62; _, q, *r = s.run(None, {"src": lift[..., ::-1].astype(np.float32).transpose(2, 0, 1)[None], "r1i": r[0], "r2i": r[1], "r3i": r[2], "r4i": r[3], "downsample_ratio": np.array([.4], np.float32)})
    if k >= a: G.append(x); A.append((q[0, 0] * 255).astype(np.uint8))
    k += 1
(HERE / "plates").mkdir(exist_ok=True); np.save(HERE / f"plates/{name}_g", np.stack(G)); np.save(HERE / f"plates/{name}_a", np.stack(A)); i = np.linspace(0, len(G) - 1, 6).astype(int); cv2.imwrite(str(HERE / f"plates/{name}.jpg"), np.vstack([np.hstack([cv2.resize(G[j], (480, 270)) for j in i]), np.hstack([cv2.cvtColor(cv2.resize(A[j], (480, 270)), 8) for j in i])])); print(name, len(G))
