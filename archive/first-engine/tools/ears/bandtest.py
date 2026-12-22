"""Is the gap in the top octave? Low-pass both real and ours at 8 kHz, then compare.

    .venv-ears/bin/python -m tools.ears.bandtest
"""

import numpy as np
from . import clips as C
from .collect import damage_stems, windows_for, save, SETS
from .damage import lowpass
from .metrics import Space, dist


def main(models=("clap", "mert")):
    if not (SETS / "ours-lowpass-8000.npz").exists():
        cl, meta = [], []
        for stem, player, kind in damage_stems():
            a = windows_for(stem)[0]
            y = C.gs_render(stem)[a : a + int(C.WIN * C.SR)]
            cl.append(C.loudnorm(lowpass(y, 8000)))
            meta.append(dict(stem=stem, player=player, kind="comp", start=a))
        save("ours-lowpass-8000", cl, meta, list(models))
    real = dict(np.load(SETS / "real.npz", allow_pickle=True))
    ours = dict(np.load(SETS / "ours.npz", allow_pickle=True))
    rl = dict(np.load(SETS / "damage-lowpass-8000.npz", allow_pickle=True))
    ol = dict(np.load(SETS / "ours-lowpass-8000.npz", allow_pickle=True))
    keys = set(zip(rl["stem"], rl["start"]))
    rc = np.array([(s, a) in keys for s, a in zip(real["stem"], real["start"])])
    oc = np.array([(s, a) in keys for s, a in zip(ours["stem"], ours["start"])])
    for m in models:
        sp = Space(real[m])
        print(f"{m}: full band ours vs real (same 60 windows) {dist(sp, ours[m][oc], real[m][rc]):.1f}   "
              f"both low-passed at 8 kHz {dist(sp, ol[m], rl[m]):.1f}")


if __name__ == "__main__":
    main()
