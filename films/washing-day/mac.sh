#!/bin/sh
# Draw on a Mac's graphics chip and bring the pictures home. Everything lives in one folder there that can be thrown away.
#   ./mac.sh setup      ./mac.sh one TAKE FRAME WIDTH SAMPLES SHOT -> out/SHOT_FRAME.png      ./mac.sh film TAKE FROM TO EVERY WIDTH SAMPLES SHOT -> out/draw/SHOT      ./mac.sh clean
cd "$(dirname "$0")"; H=${MAC_HOST:-$(cat out/mac-host)}; D=washing-day-render; X="ssh -o BatchMode=yes -o ConnectTimeout=15"; c=$1; shift
case $c in
setup) $X $H "mkdir -p $D/out; cd $D; test -x .venv/bin/python && .venv/bin/python -c 'import bpy' 2>/dev/null || zsh -lc 'uv venv -q --python 3.13 .venv && uv pip install -q --python .venv/bin/python --extra-index-url https://download.blender.org/pypi/ bpy==5.3.1 numpy'; .venv/bin/python -c 'import bpy; print(\"ready\", bpy.app.version_string)'; du -sh .; df -h . | tail -1";;
one) take=$1; f=$2; w=$3; s=$4; shot=$5; rsync -a -e "$X" *.py $H:$D/ && ./blend.sh slim.py $take $f $((f + 1)) && rsync -a -e "$X" out/slim/$take.npz $H:$D/out/ && timeout ${LONG:-600} $X $H "cd $D && GPU=1 caffeinate -i .venv/bin/python town.py $take $f out/one.png $w $s $shot 2>&1 | grep --line-buffered -E \"built|DREW|Error|error|line|stands\"" && rsync -a -e "$X" $H:$D/out/one.png out/${shot}_$f.png;;
film) take=$1; a=$2; b=$3; e=$4; w=$5; s=$6; shot=$7; o=out/draw/$shot; mkdir -p $o; rsync -a -e "$X" *.py $H:$D/ && ./blend.sh slim.py $take $a $b && rsync -a -e "$X" out/slim/$take.npz $H:$D/out/; $X $H "mkdir -p $D/$o"  # frames A to B, every E: brought home as they are drawn
  timeout ${LONG:-7000} $X $H "cd $D && GPU=1 caffeinate -i .venv/bin/python town.py $take $a:$b:$e $o $w $s $shot 2>&1 | grep --line-buffered -E 'built|DREW|Error|error|line|stands'" & p=$!; while kill -0 $p 2>/dev/null; do sleep 20; rsync -a --remove-source-files -e "$X" --include='[0-9][0-9][0-9][0-9].png' --exclude='*' $H:$D/$o/ $o/; done; rsync -a --remove-source-files -e "$X" --include='[0-9][0-9][0-9][0-9].png' --exclude='*' $H:$D/$o/ $o/; ls $o | wc -l;;
more) take=$1; n=$2; w=$3; s=$4; shot=$5; o=out/draw/$shot; rsync -a -e "$X" *.py $H:$D/; $X $H "mkdir -p $D/$o"  # what is still missing of frames 0 to N, eight at a time in a fresh process, and only while the Mac has memory and disk to spare; the take is there already from film
  while :; do
    l=$(i=0; while [ $i -lt $n ]; do f=$(printf %04d $i); [ -e $o/$f.png ] || echo $i; i=$((i + 1)); done | head -${BATCH:-8} | paste -sd, -); [ -z "$l" ] && break
    r=$($X $H "memory_pressure -Q | grep -oE '[0-9]+%' | tr -d %; df -m /System/Volumes/Data | awk 'END{print \$4}'" | paste -sd' ' -); set -- $r; echo "$(date +%T) free memory ${1:-?}%, disk ${2:-?} MB"
    if [ "${1:-0}" -lt ${ROOM:-25} ] || [ "${2:-0}" -lt 3000 ]; then sleep 45; continue; fi
    timeout 900 $X $H "cd $D && GPU=1 caffeinate -i .venv/bin/python town.py $take $l, $o $w $s $shot 2>&1 | grep --line-buffered -E 'DREW|Error|error'"
    rsync -a --remove-source-files -e "$X" --include='[0-9][0-9][0-9][0-9].png' --exclude='*' $H:$D/$o/ $o/; done; echo all home;;
clean) $X $H "rm -rf $D"; echo gone;;
esac
