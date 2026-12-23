#!/bin/sh
# ./see.sh out/A.exr out/B.exr ... -> out/see.png, side by side
cd "$(dirname "$0")"; for f in "$@"; do .venv/bin/python develop.py $f ${f%.exr}.png & done; wait; .venv/bin/python -c "
import cv2,numpy as np,sys
cv2.imwrite('out/see.png',np.hstack([cv2.imread(f[:-4]+'.png') for f in sys.argv[1:]]))" "$@"
