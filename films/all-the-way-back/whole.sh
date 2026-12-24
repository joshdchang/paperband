#!/bin/sh
# everybody, then every picture at full size; run it again and it draws only what is missing
cd "$(dirname "$0")"; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
export MALLOC_MMAP_MAX_=0 MALLOC_TRIM_THRESHOLD_=4000000000 MALLOC_TOP_PAD_=268435456  # keep memory and use it again: twice as fast
test -f out/line/whole || { NUMBA_NUM_THREADS=2 nice .venv/bin/python fur.py 148 && touch out/line/whole; }
export NUMBA_NUM_THREADS=2; for k in 0 1 2 3 4 5 6 7 8; do nice .venv/bin/python film.py 1920 $k 9 & done; wait; ls out/frames-1920/?????.jpg | wc -l
