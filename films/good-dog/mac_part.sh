#!/bin/sh
# Stretches of a scene that is drawn, not lit, on the Mac's processor:  ./mac_part.sh SCRIPT ACT EVERY "a b" "a b" ...
cd "$(dirname "$0")"; H=$(cat out/mac-host); D=good-dog-render; X="ssh -o BatchMode=yes -o ConnectTimeout=15"; s=$1; act=$2; e=$3; shift 3; mkdir -p out/draw/$act
rsync -az -e "$X" *.py $H:$D/ || exit 1; [ -n "$SEND" ] && rsync -azR -e "$X" $SEND $H:$D/
for r in "$@"; do $X -n $H "cd $D && NUMBA_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 caffeinate -i .venv/bin/python $s $r $e 2>&1 | grep -E 'Error|line [0-9]|frame' | tail -${TAIL:-3}" & done; wait
rsync -az --remove-source-files -e "$X" --include="[0-9]*.png" --exclude="*" $H:$D/out/draw/$act/ out/draw/$act/
