#!/bin/sh
# Blender's own Python with this folder's libraries, a few threads, low priority:  ./blend.sh world.py PLACE OUT FIRST LAST
cd "$(dirname "$0")" && export OPENBLAS_NUM_THREADS=1 LD_LIBRARY_PATH="$PWD/../through-the-wall/.venv/syslib/x/usr/lib/x86_64-linux-gnu" && exec nice timeout ${LONG:-600} .venv/bin/python "$@"
