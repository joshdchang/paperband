#!/bin/sh
# one process of the film's work: a few threads, low priority, memory kept rather than handed back
export NUMBA_NUM_THREADS=${T:-2} OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=${T:-2} MALLOC_MMAP_THRESHOLD_=8000000000 MALLOC_TRIM_THRESHOLD_=16000000000 MALLOC_TOP_PAD_=67108864
cd "$(dirname "$0")" && exec nice timeout ${LONG:-300} ../../.venv/bin/python "$@"
