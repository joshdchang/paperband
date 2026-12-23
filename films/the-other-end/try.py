"""Somebody on their patch, looked at quickly: ./run.sh try.py NAME k [k ..] -> out/look/try_NAME.jpg"""
import sys, cv2, numpy as np, ground, cast, lens, stage
from cloth import *
from lens import Eye, Sheet, look
n = sys.argv[1]; ks = [int(q) for q in sys.argv[2:]]; c, r = cast.CAST[n]["cell"]; e = Eye((c * PW + 960, r * PH + 540), 1980, 6, open_=.12); b = e.box(); sh = Sheet(b, lens.W / e.wide * 1.3, ground.on(b), cast.linen); o = []
for k in ks:
    g = 0 if k < 1000 else (k // 1000) / 10; f, hand, h = cast.figure(n, k % 1000, g); im = sh.draw(e.V, [f], [(np.vstack([hole, hand]) if (hole := cast.hole(n) if cast.CAST[n].get("hole") else None) is not None else np.array([[0, 0], [1, 1.]]), RR, RED)] + ([(p, RR, RED if red else stage.CORD) for p, red in cast.cords(n, k % 1000, g)] if "cords" in cast.CAST[n] else []), h); o.append(develop(look(sh, im, e, SS=1.)))
o = [(q[..., ::-1] * 255).astype(np.uint8) for q in o]; o = o if len(o) == 1 else [cv2.resize(q, (960, 540), interpolation=cv2.INTER_AREA) for q in o]; o += [np.zeros_like(o[0])] * (len(o) % 2 if len(o) > 1 else 0); cv2.imwrite(f"out/look/try_{n}.jpg", o[0] if len(o) == 1 else np.vstack([np.hstack(o[i:i + 2]) for i in range(0, len(o), 2)]), [1, 94])
