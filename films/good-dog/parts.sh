#!/bin/sh
# Several stretches of a drawn scene at once:  ./parts.sh SCRIPT EVERY "a b" "a b" ...
cd "$(dirname "$0")"; s=$1; e=$2; shift 2
for r in "$@"; do T=${T:-4} LONG=${LONG:-300} ./blend.sh $s $r $e 2>&1 | grep -E "Error|line [0-9]|frame" | tail -${TAIL:-4} & done; wait
