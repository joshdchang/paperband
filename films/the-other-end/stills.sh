#!/bin/zsh
# small stills of several shots at once, then one sheet: ./stills.sh "shot k k" "shot k" ... -> out/look/sheet.jpg
cd "$(dirname "$0")"; typeset -a names; n=0
for a in "$@"; do set -- ${=a}; (LONG=140 ./run.sh film.py still $@ 2>&1 | grep -v Warn | tail -3) & names+=("$a"); n=$((n+1)); [ $((n % ${J:-5})) = 0 ] && wait; done; wait
../../.venv/bin/python - "${names[@]}" <<'P'
import sys, cv2, numpy as np, os
o = []
for a in sys.argv[1:]:
    v = a.split()
    for k in v[1:]:
        f = f"out/look/{v[0]}_{int(k):03d}.jpg"; im = cv2.imread(f); im = np.zeros((540, 960, 3), np.uint8) if im is None else im; cv2.putText(im, f"{v[0]} {k}", (12, 28), 0, .7, (255, 255, 255), 2, cv2.LINE_AA); o.append(im)
c = 2 if len(o) < 7 else 3; o += [np.zeros_like(o[0])] * (-len(o) % c); s = np.vstack([np.hstack(o[i:i + c]) for i in range(0, len(o), c)]); cv2.imwrite("out/look/sheet.jpg", cv2.resize(s, None, fx=1920 / s.shape[1], fy=1920 / s.shape[1], interpolation=cv2.INTER_AREA), [1, 93])
P
