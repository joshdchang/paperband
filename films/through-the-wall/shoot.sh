#!/bin/sh
# Lit and empty renders, then the carving:  ./shoot.sh SHOT [width] [samples]      KEEP=1 uses the empty rooms from last time
cd "$(dirname "$0")"; w=${2:-1920}; n=${3:-24}; t() { ./blend.sh building.py "$1" "$w" "$n" 2>&1 | grep -E "Error:|Trace|line [0-9]"; }
if [ -z "$KEEP" ]; then EMPTY=1 t "$1" & fi; t "$1"; wait; nice .venv/bin/python carve.py "$1" 2160
