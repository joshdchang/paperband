#!/bin/sh
# Drawings made on the Mac and brought back.   ./mac_draw.sh ACT FROM TO [every SAMPLES SCALE]     (AGAIN=1 to draw over; P= how many at once; ENVS= settings for the act; DIR= where they come out)
cd "$(dirname "$0")"; H=${MAC_HOST:-$(cat out/mac-host)}; D=good-dog-render; X="ssh -o BatchMode=yes -o ConnectTimeout=15"; act=$1; a=$2; b=$3; shift 3; dir=${DIR:-$act}; n=${P:-1}; mkdir -p out/draw/$dir out/logs
rsync -az -e "$X" *.py $H:$D/ || exit 1
[ -n "$AGAIN" ] && $X $H "cd $D && rm -rf out/draw/$dir" && find out/draw/$dir -name '[0-9]*.png' | while read f; do k=$(basename $f .png | sed 's/^0*//'); [ "${k:-0}" -ge $a ] && [ "${k:-0}" -lt $b ] && rm -f $f; done
[ -n "$HAVE" ] && rsync -az -e "$X" --include='[0-9]*.png' --exclude='*' out/draw/$act $H:$D/out/draw-have/ 2>/dev/null
timeout ${LONG:-3000} $X $H "cd $D; mkdir -p out/draw/$dir; for i in \$(seq 0 $((n - 1))); do s=\$(( $a + ($b - $a) * i / $n )); e=\$(( $a + ($b - $a) * (i + 1) / $n )); env $ENVS caffeinate -i .venv/bin/python stage.py $act \$s \$e $* 2>&1 | grep -E '^frame|^built|Error|error|Traceback|line [0-9]|nothing' & done; wait" 2>&1 | tee out/logs/$dir.log | tail -${TAIL:-6}
rsync -az --remove-source-files -e "$X" --include="[0-9]*.png" --exclude="*" $H:$D/out/draw/$dir/ out/draw/$dir/
