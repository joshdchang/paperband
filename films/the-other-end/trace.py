# /// script
# requires-python = "==3.12.*"
# dependencies = ["mediapipe", "onnxruntime", "scipy", "transformers>=4.56", "torch==2.9.0+cpu", "torchvision==0.24.0+cpu"]
# [[tool.uv.index]]
# url = "https://download.pytorch.org/whl/cpu"
# [tool.uv]
# index-strategy = "unsafe-best-match"
# ///
"""Trace real movement for The Other End into plates/, one clip at a time, at twelve pictures a second.

    uv run --no-project --script films/the-other-end/trace.py NAME        trace it: _rgb _a _lab _pose _hand _fingers .npy and .jpg
                                        (_hand is where the thread is held, x y seen; _fingers MediaPipe's 21 points of each hand)
    ... trace.py grid NAME 0 40 80      those pictures with a ruler on them, to read clicks from (plates/look/)
    ... trace.py strip NAME             every eighth picture, numbered (plates/look/)
    ... trace.py tie NAME               only _hand and the sheet, after changing where the thread is held
    ... trace.py fetch                  the clips and their licence pages, slowly

Clips are Mixkit's and only those whose own page says videoFree; fetch refuses any other. Models, all free for commercial use:
  models/rvm.onnx                       Robust Video Matting, people. GPL-3.0 code and weights: used as a tool here, never shipped
  models/seg/selfie_multiclass_256x256  MediaPipe hair, skin, face, clothes. Apache 2.0
  models/seg/pose_landmarker_heavy, hand_landmarker   MediaPipe. Apache 2.0
  models/seg/sam2.1-hiera-small         Meta SAM 2.1, follows whatever is clicked on. Apache 2.0

Regions: 1 hair or fur, 2 face, 3 other skin, 4 upper clothes, 5 lower clothes, 6 shoes, 7 hat or bag, 8 thing held, 9 animal.
"""

import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS = HERE.parents[1] / "models"
SEG, REF, PLATES = MODELS / "seg", HERE / "ref", HERE / "plates"
W, H, FPS = 1280, 720, 12

# id, from (s), long (s), crop (left, top, width as fractions of the frame, or of one cell of it), and clicks for SAM: {region: {picture: [(x, y, 1 yes | 0 no), ..]}}.
# (8.5 is a second thing in region 8.) "who" clicks on the figure when there are others about. matte="sam" leaves the people model out. "coat" is how far down the thigh the upper goes.
CLIPS = {
    "kite": dict(
        id=40343,
        start=7.35,
        long=8,
        body=False,
        gamma=0.7,
        clicks={
            8: {
                0: [(667, 130, 1), (787, 187, 1), (533, 240, 1), (333, 440, 1), (640, 213, 0), (713, 227, 0), (620, 450, 0)],
                72: [(747, 200, 1), (933, 287, 1), (720, 347, 1), (667, 333, 0), (540, 330, 0), (850, 620, 0), (1000, 450, 0)],
            }
        },
        tie={0: (855, 535), 22: (870, 535), 27: (875, 528), 32: (885, 535), 37: (883, 548), 42: (912, 555), 47: (928, 575), 52: (907, 590), 57: (862, 618), 62: (880, 622),
             67: (848, 628), 72: (780, 592), 77: (772, 570), 82: (783, 565), 87: (765, 555), 92: (752, 575), 95: (762, 578)},
        smooth=True,
        others=8,
        crumbs=1500,
    ),
    "swing": dict(
        id=8715,
        feet=True,
        start=3.6,
        long=11.2,
        tie=(15, 17, 19),
        clicks={8: {60: [(770, 420, 1), (720, 480, 1), (590, 320, 1), (690, 370, 0), (700, 280, 0), (560, 420, 0)]}},
    ),
    "phone": dict(
        id=239,
        solid=True,
        others=8,
        long=9,
        crop=(0.1, 0, 0.86),
        body=False,
        gamma=0.55,
        clicks={8: {0: [(300, 268, 1), (330, 300, 1), (440, 190, 0), (380, 420, 0)]}},
        tie={0: (435, 400), 24: (486, 396), 48: (513, 405), 72: (537, 405), 88: (546, 420), 90: None},
    ),
    "man": dict(id=4634, long=22, body=False, tie="palm"),
    "dog": dict(
        id=1557,
        step=1,
        start=0.8,
        long=6,
        matte="sam",
        animal=True,
        clicks={"who": {8: [(342, 450, 1), (207, 360, 1), (441, 255, 1), (490, 630, 1), (800, 600, 0)], 40: [(480, 240, 1), (522, 96, 1), (477, 465, 1), (300, 500, 0)]}},
        tie={0: (516, 354), 8: (477, 300), 16: (444, 210), 24: (474, 135), 32: (516, 84), 40: (522, 111), 48: (534, 165), 56: (546, 216), 64: (552, 291)},
    ),
    "dog3": dict(
        id=1549,
        step=1,
        long=9.9,
        crop={0: (0.16, 0.06, 0.46), 64: (0.18, 0.1, 0.46), 72: (0.19, 0.14, 0.46), 80: (0.21, 0.22, 0.46), 88: (0.21, 0.28, 0.46), 96: (0.26, 0.28, 0.46), 104: (0.36, 0.28, 0.46), 112: (0.43, 0.28, 0.46), 118: (0.5, 0.29, 0.46)},
        clicks={"who": {0: [(440, 250, 1), (540, 330, 1), (450, 400, 1), (850, 380, 1), (350, 520, 1), (700, 600, 0)], 72: [(700, 200, 1), (450, 280, 1), (450, 470, 1), (420, 620, 1), (640, 550, 0)], 104: [(560, 260, 1), (820, 300, 1), (800, 560, 1), (580, 600, 1), (300, 330, 0)]}},
        tie={0: (520, 270), 72: (470, 270), 76: (450, 420), 82: (515, 235), 88: (590, 250), 94: (660, 185), 104: (670, 190), 118: (660, 230)},
        matte="sam",
        animal=True,
    ),
    "dog2": dict(
        id=1531,
        start=4,
        step=1,
        long=3.4,
        crop={0: (0.61, 0.34, 0.36), 8: (0.517, 0.34, 0.36), 16: (0.407, 0.34, 0.36), 24: (0.3, 0.34, 0.36), 32: (0.186, 0.34, 0.36), 40: (0.057, 0.34, 0.36)},
        matte="sam",
        animal=True,
        tie={0: (440, 260), 16: (350, 260), 24: (360, 200), 27: (355, 190), 32: (355, 180), 40: (320, 215)},
        clicks={
            "who": {
                0: [(280, 260, 1), (440, 280, 1), (700, 320, 1), (350, 510, 1), (1060, 270, 1), (870, 560, 1), (1070, 130, 1), (1200, 300, 0), (700, 560, 0)],
                16: [(230, 270, 1), (460, 330, 1), (800, 300, 1), (490, 620, 1), (680, 580, 1), (1070, 310, 1), (970, 540, 1), (300, 530, 0), (1200, 500, 0), (730, 480, 1)],
                40: [(200, 260, 1), (600, 300, 1), (900, 250, 1), (150, 590, 1), (640, 560, 1), (1150, 130, 1), (1140, 540, 1), (450, 560, 0), (850, 520, 0), (1130, 350, 0)],
            }
        },
    ),
    "swing2": dict(
        id=4631,
        long=9.5,
        body=False,
        tie=(16, 18, 20),
        clicks={
            "who": {0: [(510, 260, 1), (480, 120, 1), (470, 430, 1), (500, 600, 1), (620, 330, 1), (590, 170, 1), (680, 500, 1), (780, 570, 1), (900, 300, 0), (100, 300, 0)]},
            5: {0: [(500, 420, 1), (510, 260, 0), (500, 550, 0)]},
            5.5: {0: [(610, 405, 1), (620, 330, 0), (650, 480, 0)]},
        }, crop=(0.29, 0.34, 0.45)),
    "man_hands": dict(id=4701, start=1.5, long=10),
    "man_park": dict(id=4728, long=15),
    "fisher": dict(
        id=2048,
        start=5.5,
        long=9.5,
        matte="sam",
        animal=True,
        size=800,
        clicks={
            8: {
                0: [(650, 455, 1), (850, 560, 1), (1110, 500, 1), (460, 365, 1), (380, 335, 1), (1190, 595, 0), (900, 300, 0), (300, 600, 0)],
                80: [(640, 570, 1), (850, 650, 1), (1060, 620, 1), (460, 482, 1), (1210, 660, 0), (300, 690, 0)],
            },
            3: {0: [(1180, 600, 1), (1245, 665, 1), (1110, 500, 0), (850, 560, 0)], 80: [(1205, 650, 1), (1060, 620, 0)]},
        },
        tie={0: (348, 328), 40: (458, 125), 80: (383, 450), 112: (252, 384)},
    ),
    "violin": dict(
        id=657,
        long=10,
        tie={0: (715, 440), 6: (675, 445), 12: (695, 442), 18: (682, 450), 24: (678, 448), 30: (690, 455), 36: (658, 450), 42: (678, 480), 48: (680, 488), 54: (688, 482),
             60: (688, 490), 66: (698, 485), 72: (658, 487), 84: (665, 525), 90: (643, 545), 96: (655, 560), 102: (665, 560), 108: (655, 555), 114: (690, 480)},
        smooth=True,
        wood=True,
        clicks={
            8: {0: [(600, 500, 1), (850, 590, 1), (960, 450, 1), (1130, 560, 1), (1030, 600, 0), (560, 260, 0), (400, 600, 0)], 24: [(520, 520, 1), (900, 470, 1), (1040, 530, 1), (1185, 575, 1), (850, 600, 0), (400, 500, 0)]},
        },
        body=False,
        others=8,
        bow=True,
    ),
    "sitter": dict(id=25586, long=12, gamma=0.7, leaning=True, tie={0: (993, 612), 16: (1007, 612), 33: (997, 612)}),
    "cat_watch": dict(id=13784, long=11, cell=(0, 0, 0.5, 0.5), crop=(-2.16, 0, 3.16), matte="sam", animal=True, clicks={"who": {60: [(1160, 420, 1), (1030, 460, 1), (980, 250, 1), (930, 390, 1), (600, 145, 0)]}}, tie={0: (1029, 131), 26: (1029, 300), 52: (959, 412), 60: (935, 403), 78: (893, 372), 104: (974, 249)}),
}


def page(i):
    p = REF / "lic" / f"{i}.html"
    if not p.exists() or not p.stat().st_size:
        p.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["curl", "-sLf", "-m", "20", "-A", "Mozilla/5.0", f"https://mixkit.co/free-stock-video/clip-{i}/", "-o", str(p)])
        time.sleep(4)
    m = re.search(r'data-license="([A-Za-z]*)"', p.read_text(errors="ignore") if p.exists() else "")
    return m[1] if m else "UNKNOWN"


def fetch(i):
    if (said := page(i)) != "videoFree":
        sys.exit(f"{i} is {said}: not used")
    to = REF / "hd" / f"{i}.mp4"
    if not to.exists():
        to.parent.mkdir(parents=True, exist_ok=True)
        base = f"https://assets.mixkit.co/videos/{i}/{i}-"
        for q in (REF / "search").glob("*.html"):  # the newer clips have a dated address, given only on the search pages
            if m := re.search(rf"https://assets\.mixkit\.co/active_storage/video_items/{i}/[^\"]*?-video-", q.read_text(errors="ignore")):
                base = m[0]
        for size in ("1080", "720"):
            part = to.with_suffix(".part")
            if not subprocess.run(["curl", "-sLf", "-m", "110", "-A", "Mozilla/5.0", f"{base}{size}.mp4", "-o", str(part)]).returncode:
                part.replace(to)
                break
        else:
            sys.exit(f"{i}: could not be fetched")
    return to


def pictures(c):
    import cv2
    import numpy as np

    v = cv2.VideoCapture(str(fetch(c["id"])))
    fps, start, crop = v.get(cv2.CAP_PROP_FPS) or 25, c.get("start", 0), c.get("crop", (0, 0, 1))
    n, out = 0, []
    while len(out) < round(FPS * c.get("long", 8)):
        ok, im = v.read()
        if not ok:
            break
        if n / fps >= start + len(out) / FPS - 1e-6:
            h, w = im.shape[:2]
            l, t, r, d = (int(k * n) for k, n in zip(c.get("cell", (0, 0, 1, 1)), (w, h, w, h)))
            im = im[t:d, l:r]
            h, w = im.shape[:2]
            if isinstance(crop, dict):  # {picture: (left, top, width)}: the frame goes along with the figure
                at = sorted(crop)
                cx, cy, cw = (np.interp(len(out), at, [crop[k][i] for k in at]) for i in range(3))
            else:
                cx, cy, cw = crop
            x, y, w2 = round(cx * w), round(cy * h), round(cw * w)
            h2 = round(w2 * 9 / 16)
            if "cell" not in c:  # inside the picture; with a cell the crop may hang over its edge, and the edge is drawn out
                w2 = min(w2, w, h * 16 // 9)
                h2 = min(h, round(w2 * 9 / 16))
                x, y = max(0, min(x, w - w2)), max(0, min(y, h - h2))
            im = cv2.copyMakeBorder(im, max(0, -y), max(0, y + h2 - h), max(0, -x), max(0, x + w2 - w), cv2.BORDER_REPLICATE)[max(0, y) :, max(0, x) :]
            im = cv2.resize(im[:h2, :w2], (W, H), interpolation=cv2.INTER_AREA if w2 > W else cv2.INTER_CUBIC)
            out.append(im[:, ::-1].copy() if c.get("flip") else im)
        n += 1
    return out


def matte(f):
    """People, 0..1. The first second is run backwards first, so that picture 0 is as sure as the rest."""
    import cv2  # noqa: F401
    import numpy as np
    import onnxruntime as ort

    o = ort.SessionOptions()
    o.intra_op_num_threads, o.inter_op_num_threads = 2, 1
    s = ort.InferenceSession(str(MODELS / "rvm.onnx"), o, providers=["CPUExecutionProvider"])
    r, out, lead = [np.zeros((1, 1, 1, 1), np.float32)] * 4, [], f[12:0:-1]
    for im in [*lead, *f]:
        x = (im[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None]
        _, q, *r = s.run(None, {"src": x, "r1i": r[0], "r2i": r[1], "r3i": r[2], "r4i": r[3], "downsample_ratio": np.array([0.4], np.float32)})
        out.append(q[0, 0])
    return np.stack(out[len(lead) :])


def follow(f, clicks, size=640, step=2):
    """What was clicked on, followed by SAM: {region: 0..1 per picture}. SAM sees the pictures smaller, and every second one unless step is 1;
    those between are carried along the movement, which goes soft on a fast paw."""
    import cv2
    import numpy as np
    import torch
    from transformers import Sam2VideoConfig, Sam2VideoModel, Sam2VideoProcessor

    torch.set_num_threads(4)
    where = str(SEG / "sam2.1-hiera-small")
    cfg = Sam2VideoConfig.from_pretrained(where)
    cfg.image_size = cfg.prompt_encoder_config.image_size = size
    cfg.vision_config.backbone_config.image_size = [size, size]
    cfg.vision_config.backbone_feature_sizes = [[size // k, size // k] for k in (4, 8, 16)]
    cfg.memory_attention_rope_feat_sizes = [size // 16, size // 16]
    model, proc = Sam2VideoModel.from_pretrained(where, config=cfg).eval(), Sam2VideoProcessor.from_pretrained(where)
    model.num_maskmem = 4  # looks back on three pictures and the clicked ones, not six: much quicker, and at 12 a second nothing is lost
    proc.target_size = size
    proc.video_processor.size = proc.image_processor.size = {"height": size, "width": size}
    seen = list(range(0, len(f), step))
    small = [cv2.resize(f[t], (size, size * 9 // 16), interpolation=cv2.INTER_AREA)[..., ::-1].copy() for t in seen]
    out = {}
    with torch.inference_mode():
        fro, to = flows(f)
        for first in sorted({min(at) for at in clicks.values()}):  # those first clicked on in the same picture are followed together
            keys = [k for k, at in clicks.items() if min(at) == first]
            s = proc.init_video_session(video=small, inference_device="cpu", dtype=torch.float32)
            for t in sorted({t for k in keys for t in clicks[k]}):
                if t % step:
                    sys.exit(f"clicks at {t}: only pictures that divide by {step} are seen")
                on = [(i, clicks[k][t]) for i, k in enumerate(keys) if t in clicks[k]]
                most = max(len(pts) for _, pts in on)
                pts = [[[[x * size / W, y * size / W] for x, y, _ in p] + [[-10, -10]] * (most - len(p)) for _, p in on]]
                yes = [[[int(k) for *_, k in p] + [-10] * (most - len(p)) for _, p in on]]
                proc.add_inputs_to_inference_session(inference_session=s, frame_idx=t // step, obj_ids=[i for i, _ in on], input_points=pts, input_labels=yes)
                model(inference_session=s, frame_idx=t // step)
            m = np.zeros((len(keys), len(seen), H // 2, W // 2), np.float32)
            for back in (False, True):
                if back and not first:
                    continue
                for o in model.propagate_in_video_iterator(s, start_frame_idx=first // step, reverse=back):
                    for i, q in zip(o.object_ids, o.pred_masks[:, 0].numpy()):
                        m[i, o.frame_idx] = 1 / (1 + np.exp(-np.clip(cv2.resize(q, (W // 2, H // 2), interpolation=cv2.INTER_CUBIC), -12, 12)))
            for key, q in zip(keys, m):
                every = []
                for t in range(len(f)):
                    if t % step == 0:
                        every.append(q[t // step])
                        continue
                    u = cv2.remap(q[t // step], fro[t], None, cv2.INTER_LINEAR)
                    every.append((u + cv2.remap(q[t // step + 1], to[t], None, cv2.INTER_LINEAR)) / 2 if t // step + 1 < len(q) else u)
                out[key] = np.stack([cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR) for q in every])
    return out


def flows(f):
    import cv2
    import numpy as np

    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    g = [cv2.cvtColor(cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for im in f]
    grid = np.stack(np.meshgrid(np.arange(W // 2), np.arange(H // 2)), -1).astype(np.float32)
    fro = [None] + [grid + d.calc(g[i], g[i - 1], None) for i in range(1, len(g))]  # where each point was, one picture back
    to = [grid + d.calc(g[i], g[i + 1], None) for i in range(len(g) - 1)] + [None]
    return fro, to


def steady(p, flow, keep=0.6):
    """p[t] (h/2, w/2, k), averaged along the movement in both directions."""
    import cv2
    import numpy as np

    def warp(a, m):
        return cv2.remap(a, m, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(a.shape)

    fro, to = flow
    a, b = list(p), list(p)
    for t in range(1, len(p)):
        a[t] = (1 - keep) * p[t] + keep * warp(a[t - 1], fro[t])
    for t in range(len(p) - 2, -1, -1):
        b[t] = (1 - keep) * p[t] + keep * warp(b[t + 1], to[t])
    return [(x + y) / 2 for x, y in zip(a, b)] if len(p) > 1 else [np.asarray(x) for x in p]


def box(a, pad=0.12, square=False):
    import numpy as np

    ys, xs = np.where(a > 0.5)
    if len(ys) < 400:
        return 0, 0, W, H
    x0, x1, y0, y1 = np.percentile(xs, 0.3), np.percentile(xs, 99.7), np.percentile(ys, 0.3), np.percentile(ys, 99.7)
    s = pad * max(x1 - x0, y1 - y0) + 8
    x0, x1, y0, y1 = x0 - s, x1 + s, y0 - s, y1 + s
    if square:
        n, cx, cy = max(x1 - x0, y1 - y0) / 2, (x0 + x1) / 2, (y0 + y1) / 2
        x0, x1, y0, y1 = cx - n, cx + n, cy - n, cy + n
    return tuple(int(v) for v in (x0, y0, x1, y1))


def cut(im, b):
    import cv2

    x0, y0, x1, y1 = b
    l, t, r, d = max(0, -x0), max(0, -y0), max(0, x1 - W), max(0, y1 - H)
    im = im[max(0, y0) : min(H, y1), max(0, x0) : min(W, x1)]
    return cv2.copyMakeBorder(im, t, d, l, r, cv2.BORDER_REPLICATE)


def landmarks(f, a):
    """(pose n,33,3) and (hands n,2,21,3), x y in plate pixels, smoothed; nan and 0 where nothing was seen."""
    import cv2
    import mediapipe as mp
    import numpy as np
    from mediapipe.tasks.python import BaseOptions, vision

    def of(name):
        return BaseOptions(model_asset_path=str(SEG / name))

    b = [box(x) for x in a]
    b = (max(0, min(x[0] for x in b)), max(0, min(x[1] for x in b)), min(W, max(x[2] for x in b)), min(H, max(x[3] for x in b)))
    pose, hand = np.full((len(f), 33, 3), np.nan), np.full((len(f), 2, 21, 3), np.nan)
    kw = dict(running_mode=vision.RunningMode.VIDEO)
    P = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(base_options=of("pose_landmarker_heavy.task"), min_pose_detection_confidence=0.3, min_tracking_confidence=0.3, **kw))
    Q = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(base_options=of("hand_landmarker.task"), num_hands=2, min_hand_detection_confidence=0.3, min_tracking_confidence=0.3, **kw))
    for t, im in enumerate(f):
        c = cv2.cvtColor(cut(im, b), cv2.COLOR_BGR2RGB)
        z = 1100 / max(c.shape)
        c = cv2.resize(c, None, fx=z, fy=z) if z > 1 else c
        m, w, h = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(c)), b[2] - b[0], b[3] - b[1]
        ms = int(t * 1000 / FPS)
        if (r := P.detect_for_video(m, ms)).pose_landmarks:
            pose[t] = [(b[0] + q.x * w, b[1] + q.y * h, q.visibility) for q in r.pose_landmarks[0]]
        r = Q.detect_for_video(m, ms)
        for lm, side in zip(r.hand_landmarks, r.handedness):
            k = int(side[0].category_name == "Right")
            hand[t, k] = [(b[0] + q.x * w, b[1] + q.y * h, side[0].score) for q in lm]
    P.close()
    Q.close()

    def smooth(v):
        ok = ~np.isnan(v[:, 0])
        if ok.sum() < 3:
            return v
        t = np.arange(len(v))
        x = np.stack([np.interp(t, t[ok], v[ok, k]) for k in range(v.shape[1])], 1)
        q = np.pad(x, ((2, 2), (0, 0)), mode="edge")
        q = np.median(np.stack([q[1:-3], q[2:-2], q[3:-1]]), 0)  # one wild picture goes; then a light average
        q = np.pad(q, ((2, 2), (0, 0)), mode="edge")
        return sum(k * q[i : len(q) - 4 + i] for i, k in enumerate((0.06, 0.24, 0.4, 0.24, 0.06)))

    seen = ~np.isnan(pose[:, 0, 0])
    for j in range(33):
        pose[:, j] = smooth(pose[:, j])
    pose[~seen, :, 2] = 0
    for k in range(2):
        gone = np.isnan(hand[:, k, 0, 0])
        near = np.convolve(~gone, np.ones(7), "same") > 0  # gaps up to three pictures are filled, longer ones left empty
        for j in range(21):
            hand[:, k, j] = smooth(hand[:, k, j])
        hand[~near, k] = np.nan
    return np.nan_to_num(pose).astype(np.float32), hand.astype(np.float32)


def clothes(f, a):
    """MediaPipe's six (nothing, hair, body skin, face skin, clothes, others), half size, seen whole and close to the head."""
    import cv2
    import mediapipe as mp
    import numpy as np
    from mediapipe.tasks.python import BaseOptions, vision

    s = vision.ImageSegmenter.create_from_options(
        vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=str(SEG / "selfie_multiclass_256x256.tflite")), output_confidence_masks=True)
    )

    def look(im, b):
        c = cv2.resize(cv2.cvtColor(cut(im, b), cv2.COLOR_BGR2RGB), (512, 512), interpolation=cv2.INTER_AREA)
        r = s.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(c))).confidence_masks
        r = np.dstack([np.squeeze(q.numpy_view()) for q in r]).astype(np.float32)
        k = (b[2] - b[0]) / r.shape[1] / 2
        m = np.array([[k, 0, b[0] / 2], [0, k, b[1] / 2]], np.float32)
        q = np.dstack([cv2.warpAffine(r[..., i], m, (W // 2, H // 2), flags=cv2.INTER_LINEAR) for i in range(6)])
        inside = cv2.warpAffine(np.ones(r.shape[:2], np.float32), m, (W // 2, H // 2))
        return q, inside[..., None]

    out = []
    for im, x in zip(f, a):
        b = box(x, 0.1, True)
        q, _ = look(im, b)
        n = b[3] - b[1]
        if n > 420:  # the upper half again, larger
            ys, xs = np.where(x[: b[1] + int(n * 0.62)] > 0.5) if b[1] + int(n * 0.62) > 0 else ([], [])
            if len(ys):
                top, mid, r = int(np.percentile(ys, 0.5)), int(np.median(xs[ys < np.percentile(ys, 40)])), int(n * 0.27)
                z, w = look(im, (mid - r, top - r // 3, mid + r, top - r // 3 + 2 * r))
                w = cv2.GaussianBlur(cv2.erode(w[..., 0], np.ones((25, 25))), (0, 0), 8)[..., None] * 0.65
                q = q * (1 - w) + z * w
        out.append(q)
    s.close()
    return out


def split(f, q, a, pose, coat):
    """Clothes into upper, lower and shoes: by the nearest bone, then by what colour each turned out to be over the whole clip."""
    import cv2
    import numpy as np

    y, x = np.mgrid[0:H:2, 0:W:2].astype(np.float32)

    def bone(p, u, v):
        (ax, ay), (bx, by) = p[u][:2], p[v][:2]
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
        return np.hypot(x - ax - t * dx, y - ay - t * dy)

    prior, lab = [], [cv2.cvtColor(cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2LAB) for im in f]
    for p in pose:
        p = p.copy()
        size = np.hypot(*(p[23, :2] + p[24, :2] - p[11, :2] - p[12, :2])) / 2 + 1e-3
        hip = np.stack([p[23] + coat * (p[25] - p[23]), p[24] + coat * (p[26] - p[24])])
        q2 = np.vstack([p, hip, (p[11] + p[12])[None] / 2, (p[23] + p[24])[None] / 2, hip.mean(0)[None]])
        up = np.min([bone(q2, *s) for s in ((11, 12), (11, 13), (13, 15), (12, 14), (14, 16), (11, 33), (12, 34), (35, 37), (33, 34))], 0)
        lo = np.min([bone(q2, *s) for s in ((33, 25), (25, 27), (34, 26), (26, 28))], 0) + 0.04 * size
        sh = np.min([bone(q2, *s) for s in ((29, 31), (30, 32))], 0) + 0.05 * size
        d = np.dstack([up, lo, sh]) / (0.07 * size)
        e = np.exp(-(d - d.min(-1, keepdims=True)))
        prior.append(e / e.sum(-1, keepdims=True))
    # colour of each, 16x16x16 of Lab, from where the bones are sure
    hist = np.full((3, 16, 16, 16), 1e-6)
    for t in range(0, len(f), 3):
        i = lab[t] >> 4
        for k in range(3):
            m = (prior[t][..., k] > 0.93) & (q[t][..., 4:].sum(-1) > 0.6) & (a[t][::2, ::2] > 0.9)
            np.add.at(hist[k], tuple(i[m].T), 1)
    from scipy.ndimage import gaussian_filter

    hist = np.stack([gaussian_filter(h, 0.8) + 1e-7 for h in hist])
    hist /= hist.sum((1, 2, 3), keepdims=True)
    hist = hist**0.5
    hist /= hist.sum(0, keepdims=True)
    out = []
    for p, i in zip(prior, lab):
        c = hist[(slice(None), *(np.moveaxis(i >> 4, -1, 0)))].transpose(1, 2, 0)
        e = p * c
        out.append((e / (e.sum(-1, keepdims=True) + 1e-9)).astype(np.float32))
    return out


def regions(f, a, q, parts, clicked):
    """One region for every pixel of the figure, on the figure's own edges."""
    import cv2
    import numpy as np
    from scipy.ndimage import distance_transform_edt

    keys = [k for k in clicked if not isinstance(k, str)]
    flow = flows(f)
    p = []
    for t in range(len(f)):
        z = np.zeros((H // 2, W // 2, 8), np.float32)
        if q:
            z[..., 1], z[..., 2], z[..., 3] = q[t][..., 1], q[t][..., 3], q[t][..., 2]
            z[..., 4:7] = q[t][..., 4:5] * parts[t]
            z[..., 6] += q[t][..., 5] * parts[t][..., 2]
            z[..., 7] = q[t][..., 5] * (1 - parts[t][..., 2])
        p.append(z)
    p = steady(p, flow, 0.72)
    extra = {k: steady([cv2.resize(m, (W // 2, H // 2), interpolation=cv2.INTER_AREA)[..., None] for m in clicked[k]], flow, 0.4) for k in keys}
    out = []
    for t, im in enumerate(f):
        g = im.astype(np.float32) / 255
        z = cv2.resize(p[t], (W, H), interpolation=cv2.INTER_LINEAR)
        full = np.zeros((H, W, 10), np.float32)
        for k in range(1, 8):
            full[..., k] = cv2.ximgproc.guidedFilter(g, z[..., k], 9, 6e-4)
        for k in keys:
            m = cv2.ximgproc.guidedFilter(g, cv2.resize(extra[k][t], (W, H)), 5, 6e-4)
            full[..., int(k)] = np.where(m > 0.5, 9, full[..., int(k)] if int(k) not in (4, 5, 6, 7) else 0)
        lab = np.where(full.max(-1) > 0.02, full.argmax(-1), 0).astype(np.uint8)
        inside = a[t] > 0.4
        lab[~inside] = 0
        small = np.zeros((H, W), bool)
        for k in range(1, 10):
            _, c, st, _ = cv2.connectedComponentsWithStats((lab == k).astype(np.uint8), connectivity=4)
            few = st[:, 4] < (60 if k in (2, 3, 8) else 260)
            few[0] = False
            small |= few[c]
        lab[small] = 0
        if (lab > 0).any():
            i = distance_transform_edt(lab == 0, return_distances=False, return_indices=True)
            lab = np.where(inside, lab[i[0], i[1]], 0).astype(np.uint8)
        out.append(lab)
    # three-picture majority along the movement: a patch that lives for one picture is gone
    fro, to = flow
    big = lambda m: cv2.resize(m, (W, H)) * 2  # noqa: E731
    voted = [out[0]]
    for t in range(1, len(out) - 1):
        u = cv2.remap(out[t - 1], big(fro[t]), None, cv2.INTER_NEAREST)
        v = cv2.remap(out[t + 1], big(to[t]), None, cv2.INTER_NEAREST)
        voted.append(np.where((u == v) & (u > 0) & (out[t] > 0), u, out[t]).astype(np.uint8))
    return np.stack([*voted, out[-1]] if len(out) > 1 else voted)


def seams(a, lab):
    """Where a figure meets the thing it holds, a hairline is left between them: closed, and given to the nearer."""
    import cv2
    import numpy as np
    from scipy.ndimage import distance_transform_edt

    ring, few = np.ones((13, 13), np.uint8), np.ones((9, 9), np.uint8)
    for t in range(len(a)):
        by = [cv2.dilate(m.astype(np.uint8), ring) for m in (lab[t] == 8, (lab[t] > 0) & (lab[t] != 8))]
        near = (by[0] & by[1]) > 0
        if near.any():
            a[t] = np.where(near, cv2.morphologyEx(a[t], cv2.MORPH_CLOSE, few), a[t])
            bare = near & (lab[t] == 0) & (a[t] > (102 if a.dtype == np.uint8 else 0.4))
            i = distance_transform_edt(lab[t] == 0, return_distances=False, return_indices=True)
            lab[t] = np.where(bare, lab[t][i[0], i[1]], lab[t])
    return a, lab


def crumbs(a, lab, least):
    """Bits of figure that belong to nothing, swept away."""
    import cv2
    import numpy as np

    for t in range(len(a)):
        _, c, st, _ = cv2.connectedComponentsWithStats((lab[t] > 0).astype(np.uint8), connectivity=8)
        few = st[:, 4] < least
        few[0] = False
        loose = cv2.dilate(few[c].astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        loose &= few[c] | (lab[t] == 0)
        a[t][loose] = lab[t][loose] = 0
    return a, lab


def leaning(a, lab, pose):
    """Someone in a dark top with dark hair, leaning back on a pillow: a top above the shoulders is hair, a top apart from the top is trousers,
    and the wisp of pillow about the head goes."""
    import cv2
    import numpy as np
    from scipy.ndimage import median_filter

    full = 255 if a.dtype == np.uint8 else 1
    high = median_filter(pose[:, [11, 12], 1].min(1), 9, mode="nearest")
    for t in range(len(a)):
        y = int(high[t]) + 5
        top = lab[t][:y]
        top[top == 4] = 1
        head = a[t][: y - 10]
        head[head < 0.7 * full] = 0
        lab[t][: y - 10][head == 0] = 0
        _, c, st, _ = cv2.connectedComponentsWithStats((lab[t] == 4).astype(np.uint8), connectivity=4)
        if len(st) > 2:
            lab[t][(c > 0) & (c != 1 + st[1:, 4].argmax())] = 5
    return crumbs(a, lab, 3000)


def solid(a, lab):
    """For a figure with no gaps in it: whatever shows through the middle (the shine on a phone) is filled."""
    import cv2
    import numpy as np
    from scipy.ndimage import binary_fill_holes, distance_transform_edt

    full = 255 if a.dtype == np.uint8 else 1
    for t in range(len(a)):
        whole = binary_fill_holes(a[t] > 0.4 * full)
        a[t][cv2.erode(whole.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0] = full
        i = distance_transform_edt(lab[t] == 0, return_distances=False, return_indices=True)
        lab[t] = np.where((a[t] > 0.4 * full) & (lab[t] == 0), lab[t][i[0], i[1]], lab[t])
    return a, lab


def feet(lab, pose, below=0.6):
    """Socks and shoes that come and go in the clothes model: everything on a leg further down than below, knee 0 to ankle 1, is shoe; above it bare leg.
    Shirt and shorts become one."""
    import numpy as np
    from scipy.ndimage import median_filter

    p = median_filter(pose[..., :2], (5, 1, 1), mode="nearest")
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    bones = [(23, 25, 0), (25, 27, 1), (27, 31, 2), (24, 26, 0), (26, 28, 1), (28, 32, 2), (11, 13, 9), (13, 15, 9), (12, 14, 9), (14, 16, 9), (11, 23, 9), (12, 24, 9)]
    for t in range(len(lab)):
        on = np.isin(lab[t], (3, 5, 6, 7))
        y, x = yy[on], xx[on]
        best, what = np.full(len(x), 1e9), np.zeros(len(x))
        for i, j, k in bones:
            (ax, ay), (bx, by) = p[t, i], p[t, j]
            s = ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / max(1.0, (bx - ax) ** 2 + (by - ay) ** 2)
            c = np.clip(s, 0, 1)
            d = np.hypot(x - ax - c * (bx - ax), y - ay - c * (by - ay))
            what = np.where(d < best, np.where(k == 1, 1 + s, k * 10), what)
            best = np.minimum(d, best)
        old = lab[t][on]
        shoe, leg = (what == 20) | ((what > 1 + below) & (what < 9)), (what == 0) | ((what > -9) & (what <= 1 + below))
        new = np.where(shoe, 6, np.where(leg & (what != 0), 3, np.where(leg & (old >= 6), 3, old)))
        lab[t][on] = np.where(new == 5, 4, np.where((new == 7) & ~leg, 8, new))
    return lab


def whole(a, lab, at):
    """After the bow is drawn: the slit beside it and the spots of top inside the violin are violin."""
    import cv2
    import numpy as np

    full, disc = 255 if a.dtype == np.uint8 else 1, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (35, 35))
    for t in range(len(a)):
        x, y = int(at[t, 0]), int(at[t, 1])
        box = (slice(max(0, y - 130), H), slice(max(0, x - 170), x + 200))
        L, A = lab[t][box], a[t][box]
        shut = cv2.morphologyEx((L == 8).astype(np.uint8), cv2.MORPH_CLOSE, disc) > 0
        shut[:18], shut[:, :18], shut[:, -18:] = False, False, False
        slit = shut & ((L == 0) | (A < 0.9 * full))
        L[slit & (L == 0)], A[slit] = 8, full
        _, c, st, _ = cv2.connectedComponentsWithStats((lab[t] == 4).astype(np.uint8), connectivity=4)
        for j in range(1, len(st)):
            if st[j, 4] < 8000:
                m = c == j
                rim = lab[t][(cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & ~m]
                if (rim == 8).mean() > 0.6:
                    lab[t][m] = 8
    return crumbs(a, lab, 1500)


def bow(f, a, lab, at):
    """A violin's bow, which is too thin and quick to follow: a straight line past the bridge (at), found in every picture as what isn't there in the pictures
    around it, by the steadiest way through the clip, and drawn into matte and regions (8) from its tip to the hand."""
    import cv2
    import numpy as np

    n, t_ = len(f), np.arange(len(f))
    ok = at[:, 2] > 0
    hx, hy = (np.interp(t_, t_[ok], at[ok, i]) for i in (0, 1))
    corner = (slice(0, 330), slice(760, W))
    grey = [cv2.GaussianBlur(cv2.cvtColor(im[corner], cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 4) for im in f]
    win = cv2.createHanningWindow((W - 760, 330), cv2.CV_32F)
    sh = np.array([cv2.phaseCorrelate(grey[n // 2], g, win)[0] for g in grey])  # how the camera sways
    few = np.arange(0, n, 3)
    still = np.array([cv2.resize(cv2.warpAffine(f[t], np.float32([[1, 0, -sh[t, 0]], [0, 1, -sh[t, 1]]]), (W, H), borderMode=cv2.BORDER_REPLICATE), (W // 2, H // 2)) for t in few])
    ang, off, r = np.radians(np.arange(24, 92, 0.75)), np.arange(-60, 130, 4.0), np.arange(60, 900, 4.0)
    A, O = np.meshgrid(ang, off, indexing="ij")
    score, seen, cores = [], [], []
    for t in range(n):
        if t % 6 == 0:
            med = np.median(still[np.argsort(np.abs(few - t))[:27]], 0).astype(np.float32)
        back = cv2.warpAffine(cv2.resize(med, (W, H)), np.float32([[1, 0, sh[t, 0]], [0, 1, sh[t, 1]]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        d = np.minimum(cv2.GaussianBlur(np.abs(cv2.GaussianBlur(f[t].astype(np.float32), (0, 0), 1.5) - back).max(-1), (0, 0), 2), 40)
        d -= cv2.GaussianBlur(d, (0, 0), 25)
        core = cv2.dilate(cv2.morphologyEx((a[t] > 0.4).astype(np.uint8), cv2.MORPH_OPEN, np.ones((45, 45), np.uint8)), np.ones((13, 13), np.uint8))
        d[core > 0] = np.nan
        x, y = hx[t] + O[..., None] + r * np.cos(A)[..., None], hy[t] - r * np.sin(A)[..., None]
        v = np.where((x >= 0) & (x < W - 1) & (y >= 0), d[np.clip(y, 0, H - 1).astype(int), np.clip(x, 0, W - 1).astype(int)], np.nan)
        k = np.isfinite(v).sum(-1)
        score.append(np.where(k > 25, np.nansum(np.nan_to_num(v) - 2, -1) / np.sqrt(np.maximum(k, 1)), -50) / 10)
        seen.append(d)
        cores.append(core)
    na, no = len(ang), len(off)
    ker = -np.add.outer((np.arange(-14, 15) / 8.0) ** 2, (np.arange(-7, 8) / 4.0) ** 2)
    best, back = score[0], []
    for t in range(1, n):
        p = np.full((na + 28, no + 14), -1e9)
        p[14:-14, 7:-7] = best
        q = (np.lib.stride_tricks.sliding_window_view(p, (29, 15)) + ker).reshape(na, no, -1)
        back.append(q.argmax(-1))
        best = score[t] + q.max(-1)
    i = np.unravel_index(best.argmax(), best.shape)
    way = [i]
    for k in back[::-1]:
        u, v = np.unravel_index(k[i], (29, 15))
        i = (i[0] + u - 14, i[1] + v - 7)
        way.append(i)
    way = np.array(way[::-1])
    al, ox = ang[way[:, 0]], hx + off[way[:, 1]]
    line = lambda t, r: (ox[t] + r * np.cos(al[t]), hy[t] - r * np.sin(al[t]))  # noqa: E731
    tip = []
    for t in range(n):  # the tip: where the line stops being anything
        x, y = line(t, r)
        inside = (x >= 0) & (x < W) & (y >= 0)
        v = np.where(inside, np.nan_to_num(seen[t][np.clip(y, 0, H - 1).astype(int), np.clip(x, 0, W - 1).astype(int)], nan=8), 0)
        v = np.convolve(v, np.ones(9) / 9, "same")
        far = r[inside][-1]
        end = max([q for q, z in zip(r, v) if z > 3.5] or [far])
        tip.append(900 if far - end < 60 else end)
    tip = np.array(tip, float)
    tip = np.median(np.stack([np.roll(tip, k) for k in (-1, 0, 1)]), 0)
    Y, X = np.mgrid[0:H, 0:W]
    for t in range(n):
        above = Y < hy[t] - 110 + 0.3 * (X - hx[t])
        ghost = above & (X > hx[t] - 40) & (cores[t] == 0)
        a[t][ghost] = 0
        lab[t][ghost] = 0
        down = np.arange(0, 700, 6.0)
        x, y = line(t, -down)
        on = (x >= 0) & (x < W) & (y >= 0) & (y < H)
        skin = np.zeros(len(down), bool)
        skin[on] = lab[t][y[on].astype(int), x[on].astype(int)] == 3
        low = down[on][-1] + 40 if not skin.any() else min(down[on][-1] + 40, down[skin][0] + 110)  # past the bow hand only the frog shows
        draw = np.zeros((H, W), np.uint8)
        p, q = line(t, tip[t]), line(t, -low)
        cv2.line(draw, tuple(int(v * 16) for v in p), tuple(int(v * 16) for v in q), 255, 13, cv2.LINE_AA, 4)
        hand = (lab[t] == 3) & (X < ox[t] + 60)
        draw[cv2.dilate(hand.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = 0
        a[t] = np.maximum(a[t], draw / 255.0)
        lab[t][draw > 110] = 8
        lab[t][(lab[t] > 0) & (a[t] <= 0.4)] = 0
    return a, lab


FLAT = [(38, 34, 30), (40, 70, 120), (150, 190, 240), (110, 150, 215), (170, 110, 50), (90, 60, 130), (40, 200, 230), (60, 160, 60), (60, 60, 230), (200, 200, 90)]


def wood(f, lab):
    """What the clothes model calls a black top but is red-brown, beside the thing held, is the violin."""
    import cv2
    import numpy as np

    for t, im in enumerate(f):
        c = cv2.GaussianBlur(im, (0, 0), 2).astype(np.float32)
        near = cv2.dilate((lab[t] == 8).astype(np.uint8), np.ones((61, 61), np.uint8)) > 0
        red = cv2.GaussianBlur(((c[..., 2] > 1.45 * c[..., 0] + 12) & near).astype(np.float32), (0, 0), 3) > 0.5
        lab[t][red & (lab[t] == 4)] = 8
        shut = cv2.morphologyEx((lab[t] == 8).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
        lab[t][(shut > 0) & (lab[t] == 4)] = 8  # the slivers left beside the bow
    return lab


def tie(f, how, pose, hand=None, lab=None, smooth=False):
    """Where the thread is held, x y seen for every picture. how is a pose point (15 left wrist, 16 right, 19 and 20 the fingers; several are averaged),
    or {picture: (x, y)} read off a grid, followed between by the movement of the picture; None ends or begins a stretch where it can't be seen."""
    import cv2
    import numpy as np

    out = np.full((len(f), 3), np.nan, np.float32)
    out[:, 2] = 0
    if how is None:
        return out
    if how == "palm":  # the middle of the hand that MediaPipe found, whichever it is
        p = hand[:, :, [0, 5, 9, 13, 17], :2].mean(2)
        for t in range(len(f)):
            for q in p[t]:
                if q[0] == q[0] and 0 <= q[0] < W and 0 <= q[1] < H - 4 and lab[t][int(q[1]), int(q[0])] in (2, 3):  # a hand that has left the picture is still guessed at, on the sleeve
                    out[t] = (*q, 1)
        return out
    if not isinstance(how, dict):
        j = list(np.atleast_1d(how))
        out[:, :2], out[:, 2] = pose[:, j, :2].mean(1), pose[:, j, 2].min(1) > 0.4
        out[(out[:, 1] >= H - 4) | (out[:, 2] == 0)] = np.nan, np.nan, 0
        return out
    if smooth:  # something keeps crossing it, so it can't be followed: a curve through the places read off by eye
        from scipy.interpolate import PchipInterpolator

        at = sorted(how)
        out[:, :2] = PchipInterpolator(at, [how[t] for t in at])(np.clip(np.arange(len(f)), at[0], at[-1]))
        out[:, 2] = 1
        return out
    g, keys = [cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) for im in f], sorted(how)

    def run(t0, t1):
        way, p = [np.array(how[t0], np.float32)], np.array([[how[t0]]], np.float32)
        for t in range(t0, t1, 1 if t1 > t0 else -1):
            q, ok, _ = cv2.calcOpticalFlowPyrLK(g[t], g[t + (1 if t1 > t0 else -1)], p, None, winSize=(41, 41), maxLevel=4)
            p = q if ok[0, 0] else p
            way.append(p[0, 0].copy())
        return np.array(way)

    for t0, t1 in zip(keys, keys[1:]):
        if how[t0] is None or how[t1] is None:
            continue
        k = np.linspace(0, 1, t1 - t0 + 1)[:, None]
        u, v = run(t0, t1), run(t1, t0)[::-1]
        u, v = u + k * (how[t1] - u[-1]), v + (1 - k) * (how[t0] - v[0])  # each made to arrive where it was seen to be
        out[t0 : t1 + 1, :2], out[t0 : t1 + 1, 2] = u * (1 - k) + v * k, 1
    for t, stop in ((keys[0], 0), (keys[-1], len(f) - 1)):  # before the first and after the last it is simply followed
        if how[t] is not None:
            way = run(t, stop)
            out[min(t, stop) : max(t, stop) + 1, :2], out[min(t, stop) : max(t, stop) + 1, 2] = way if stop > t else way[::-1], 1
    for t in keys:
        if how[t] is not None:
            out[t] = (*how[t], 1)
    out[(out[:, 0] < 0) | (out[:, 0] >= W) | (out[:, 1] < 0) | (out[:, 1] >= H)] = np.nan, np.nan, 0
    return out


def sheet(name, f, a, lab, pose, hand, end=None, at=None):
    import cv2
    import numpy as np

    rows = [[], [], []]
    for t in np.linspace(0, len(f) - 1, 6).astype(int) if at is None else at:
        im = f[t].copy()
        r = np.array(FLAT, np.uint8)[lab[t]]
        for h in (15, 16, 19, 20):
            if pose is not None and pose[t, h, 2] > 0.3:
                cv2.circle(r, tuple(int(v) for v in pose[t, h, :2]), 9 if h < 17 else 5, (0, 0, 255) if h % 2 else (255, 255, 255), 3)
        for k in range(2):
            if hand is not None and not np.isnan(hand[t, k, 0, 0]):
                for q in hand[t, k]:
                    cv2.circle(r, (int(q[0]), int(q[1])), 3, (0, 255, 255), -1)
        if end is not None and end[t, 2]:
            for x in (im, r):
                cv2.circle(x, (int(end[t, 0]), int(end[t, 1])), 18, (0, 0, 255), 5)
        cv2.putText(im, f"{name} {t}", (16, 44), 0, 1.3, (0, 0, 0), 7)
        cv2.putText(im, f"{name} {t}", (16, 44), 0, 1.3, (255, 255, 255), 2)
        for row, x in zip(rows, (im, cv2.cvtColor(a[t], cv2.COLOR_GRAY2BGR), r)):
            row.append(cv2.resize(x, (640, 360), interpolation=cv2.INTER_AREA))
    # two halves, one under the other, so it can be read at full size
    cv2.imwrite(str(PLATES / f"{name}.jpg"), np.vstack([np.hstack(r[:3]) for r in rows] + [np.hstack(r[3:]) for r in rows]), [cv2.IMWRITE_JPEG_QUALITY, 88])


def trace(name):
    import cv2
    import numpy as np

    c, t0 = CLIPS[name], time.time()
    f = seen = pictures(c)
    if "gamma" in c:  # a dark clip is lifted for the models to look at; what is kept is as it was filmed
        f = [(255 * (im / 255.0) ** c["gamma"]).astype(np.uint8) for im in f]
    clicked = follow(f, c["clicks"], c.get("size", 640), c.get("step", 2)) if c.get("clicks") else {}
    print(f"{name}: {len(f)} pictures read, clicks followed, {time.time() - t0:.0f} s", flush=True)
    who = clicked.pop("who", None)
    no = clicked.pop("not", None)
    people = c.get("matte") != "sam"
    a = matte(f) if people else np.zeros((len(f), H, W), np.float32)
    if who is not None:
        who = np.stack([np.clip(cv2.ximgproc.guidedFilter(im.astype(np.float32) / 255, x, 4, 1e-4) * 1.6 - 0.3, 0, 1) for im, x in zip(f, who)])
        near = np.stack([cv2.GaussianBlur(cv2.dilate(m, np.ones((15, 15))), (0, 0), 3) for m in who])
        a = np.where(near > 0.5, np.maximum(a * near, np.where(who > 0.9, who, 0) if c.get("fill") else 0), 0) if people else who
    for m in clicked.values():
        a = np.maximum(a, np.stack([np.clip(cv2.ximgproc.guidedFilter(im.astype(np.float32) / 255, x, 4, 1e-4) * 1.6 - 0.3, 0, 1) for im, x in zip(f, m)]))
    if no is not None:
        a = a * (1 - no)
    if "cell" in c:  # nothing beyond the real edge of the picture is the figure
        x, y, w = c["crop"]
        a[:, :, : max(0, int(-x / w * W))] = a[:, :, max(0, int((1 - x) / w * W)) :] = 0
    print(f"{name}: matte, {time.time() - t0:.0f} s", flush=True)
    animal = c.get("animal")
    pose = hand = q = parts = None
    if not animal:
        pose, hand = landmarks(f, a)
        q = clothes(f, a)
        if c.get("body", True) and pose[..., 2].max() > 0:
            parts = split(f, q, a, pose, c.get("coat", 0.0))
        else:
            parts = [np.dstack([np.ones((H // 2, W // 2)), np.zeros((H // 2, W // 2)), np.zeros((H // 2, W // 2))]).astype(np.float32)] * len(f)
    print(f"{name}: pose and clothes, {time.time() - t0:.0f} s", flush=True)
    lab = np.where(a > 0.4, 9, 0).astype(np.uint8) if animal and not clicked else regions(f, a, q, parts, clicked)
    if "others" in c:
        lab[lab == 7] = c["others"]
    if c.get("feet"):
        lab = feet(lab, pose)
    if 8 in clicked and not c.get("bow"):
        a, lab = seams(a, lab)
    if c.get("leaning"):
        a, lab = leaning(a, lab, pose)
    if c.get("crumbs"):
        a, lab = crumbs(a, lab, c["crumbs"])
    if c.get("solid"):
        a, lab = solid(a, lab)
    if c.get("wood"):
        lab = wood(f, lab)
    end = tie(f, c.get("tie"), pose, hand, lab, c.get("smooth"))
    if c.get("bow"):
        a, lab = whole(*bow(f, a, lab, end), end)
    a8 = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    PLATES.mkdir(exist_ok=True)
    np.save(PLATES / f"{name}_rgb.npy", np.stack(seen)[..., ::-1])
    np.save(PLATES / f"{name}_a.npy", a8)
    np.save(PLATES / f"{name}_lab.npy", lab)
    if not animal:
        np.save(PLATES / f"{name}_pose.npy", pose)
        np.save(PLATES / f"{name}_fingers.npy", hand)
    np.save(PLATES / f"{name}_hand.npy", end)
    sheet(name, seen, a8, lab, pose, hand, end)
    jump = [float((x != y).mean() / max(1e-6, (x > 0).mean())) for x, y in zip(lab, lab[1:])]
    print(f"{name}: {len(f)} pictures, {time.time() - t0:.0f} s; regions change by {np.median(jump):.3f} of the figure a picture, {max(jump):.3f} at worst (at {int(np.argmax(jump)) + 1})")


def again(name):
    """The thread's point and the sheet only, after changing a tie."""
    import cv2  # noqa: F401
    import numpy as np

    f, load = pictures(CLIPS[name]), lambda k: np.load(PLATES / f"{name}_{k}.npy") if (PLATES / f"{name}_{k}.npy").exists() else None  # noqa: E731
    end = tie(f, CLIPS[name].get("tie"), load("pose"), load("fingers"), load("lab"), CLIPS[name].get("smooth"))
    np.save(PLATES / f"{name}_hand.npy", end)
    sheet(name, f, load("a"), load("lab"), load("pose"), load("fingers"), end)


def look(name, at=None):
    import cv2
    import numpy as np

    f, d = pictures(CLIPS[name]), PLATES / "look"
    d.mkdir(parents=True, exist_ok=True)
    if at is None:
        s = []
        for t in range(0, len(f), 8):
            im = cv2.resize(f[t], (426, 240))
            cv2.putText(im, str(t), (6, 26), 0, 0.9, (0, 0, 0), 5)
            cv2.putText(im, str(t), (6, 26), 0, 0.9, (0, 255, 255), 2)
            s.append(im)
        s += [np.zeros_like(s[0])] * (-len(s) % 4)
        cv2.imwrite(str(d / f"{name}_strip.jpg"), np.vstack([np.hstack(s[i : i + 4]) for i in range(0, len(s), 4)]))
        return
    for t in at:
        im = f[int(t)].copy()
        for x in range(0, W, 100):
            cv2.line(im, (x, 0), (x, H), (0, 255, 255), 1)
            cv2.putText(im, str(x), (x + 2, 12), 0, 0.45, (0, 255, 255), 1)
        for y in range(0, H, 100):
            cv2.line(im, (0, y), (W, y), (0, 255, 255), 1)
            cv2.putText(im, str(y), (2, y + 12), 0, 0.45, (0, 255, 255), 1)
        cv2.imwrite(str(d / f"{name}_{t}.jpg"), im)


def main(args):
    if not args or args[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if args[0] == "fetch":
        for c in CLIPS.values():
            print(c["id"], fetch(c["id"]))
    elif args[0] == "grid":
        look(args[1], args[2:] or ["0"])
    elif args[0] == "tie":
        for n in args[1:]:
            again(n)
    elif args[0] == "strip":
        for n in args[1:]:
            look(n)
    else:
        for n in args:
            trace(n)


if __name__ == "__main__":
    if "TRACE" not in os.environ:  # MediaPipe wants a few window libraries a server lacks; they are kept beside the models
        env = dict(os.environ, TRACE="1", LD_LIBRARY_PATH=str(SEG / "lib"), GLOG_minloglevel="2", TF_CPP_MIN_LOG_LEVEL="3")
        env.update({k: "1" for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")})
        os.execve(sys.executable, [sys.executable, *sys.argv], env)
    os.nice(10)
    import cv2

    cv2.setNumThreads(1)
    main(sys.argv[1:])
