"""Trace a clip into film/plates/NAME: twelve grey pictures a second, plus who is in front. crop is in fractions of the frame, for a tighter composition than the source."""

import argparse
import sys

import cv2
import numpy as np

from . import HERE, MATTE

W, H = 1280, 720


def pictures(path, crop, start, long):
    c = cv2.VideoCapture(path)
    fps = c.get(cv2.CAP_PROP_FPS) or 25
    c.set(cv2.CAP_PROP_POS_MSEC, start * 1000)
    n, t, out, (cx, cy, cw) = 0, 0, [], crop
    while len(out) < 12 * long:
        ok, im = c.read()
        if not ok:
            break
        if n / fps >= t:
            h, w = im.shape[:2]
            im = im[int(cy * h) : int(min(1, cy + cw) * h), int(cx * w) : int(min(1, cx + cw) * w)]
            h, w = im.shape[:2]
            s = max(W / w, H / h)
            im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
            y, x = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2
            out.append(im[y : y + H, x : x + W])
            t += 1 / 12
        n += 1
    return out


def people(pictures):
    """Where the people are, 0..255, followed from picture to picture."""
    import onnxruntime as ort

    if not MATTE.exists():
        sys.exit(f"missing {MATTE}: see banks/README.md")
    o = ort.SessionOptions()
    o.intra_op_num_threads, o.inter_op_num_threads = 2, 1
    s = ort.InferenceSession(str(MATTE), o, providers=["CPUExecutionProvider"])
    r, out = [np.zeros((1, 1, 1, 1), np.float32)] * 4, []
    for f in pictures:
        x = (f[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None]
        _, q, *r = s.run(None, {"src": x, "r1i": r[0], "r2i": r[1], "r3i": r[2], "r4i": r[3], "downsample_ratio": np.array([0.4], np.float32)})
        out.append((q[0, 0] * 255).astype(np.uint8))
    return out


def main(args):
    cv2.setNumThreads(1)
    p = argparse.ArgumentParser(prog="soundings film clip", description=__doc__)
    p.add_argument("name")
    p.add_argument("file")
    p.add_argument("--person", action="store_true")
    p.add_argument("--crop", nargs=3, type=float, default=(0, 0, 1), metavar=("X", "Y", "WIDTH"))
    p.add_argument("--from", dest="start", type=float, default=0)
    p.add_argument("--long", type=float, default=15)
    a = p.parse_args(args)
    out = pictures(a.file, a.crop, a.start, a.long)
    if not out:
        sys.exit("no pictures read from " + a.file)
    who, plates = people(out) if a.person else [], HERE / "plates"
    plates.mkdir(exist_ok=True)
    np.save(plates / f"{a.name}_g.npy", np.stack([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in out]))
    np.save(plates / f"{a.name}_a.npy", np.stack(who) if who else np.zeros(0, np.uint8))
    six = [int(i) for i in np.linspace(0, len(out) - 1, 6)]
    rows = [np.hstack([cv2.resize(out[i], (480, 270)) for i in six])]
    if who:
        rows.append(np.hstack([cv2.cvtColor(cv2.resize(who[i], (480, 270)), cv2.COLOR_GRAY2BGR) for i in six]))
    cv2.imwrite(str(plates / f"{a.name}.jpg"), np.vstack(rows))
    print(a.name, len(out), "pictures; look at", plates / f"{a.name}.jpg")
    return 0
