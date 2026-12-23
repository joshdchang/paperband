#!/bin/sh
# Frames drawn on Josh's Mac (its GPU: 3.5 s each) and brought back here; two parts at a time. It has to be awake.   ./mac.sh "FROM TO" "FROM TO" ...
# Same Blender as here, all in one folder there, ~/carry-on-render, which can be thrown away.
cd "$(dirname "$0")"; H=joshs-macbook-pro; D=carry-on-render; X="ssh -o BatchMode=yes -o ConnectTimeout=15"; mkdir -p out/mac out/frames
$X $H "mkdir -p $D/out/frames $D/ref; cd $D; test -d .venv || zsh -lc 'uv venv -q --python 3.13 .venv && uv pip install -q --python .venv/bin/python --extra-index-url https://download.blender.org/pypi/ bpy==5.3.1 numpy==2.5.5 opencv-python-headless==5.1.0.95 openexr==3.5.5 scipy==1.18.1'" || exit 1
rsync -az -e "$X" *.py $H:$D/ && rsync -az -e "$X" out/cloth $H:$D/out/ && rsync -az -e "$X" ref/models $H:$D/ref/ || exit 1
bring() { rsync -az --include='[0-9]*.png' --exclude='*' -e "$X" $H:$D/out/frames/ out/mac/ && for f in out/mac/*.png; do n=out/frames/$(basename $f); [ -e $n ] || { cp $f out/part.tmp && mv out/part.tmp $n; }; done; }
printf '%s\n' "$@" | $X $H "cd $D; caffeinate -i xargs -P 2 -L 1 sh -c '.venv/bin/python film.py \$0 \$1 1 1920 3 2>&1 | grep -E \"^frame|Traceback|Error:\"'" > out/logs/mac.log 2>&1 &
p=$!; while kill -0 $p 2>/dev/null; do sleep 15; bring; done; bring; grep -c '^frame' out/logs/mac.log; grep -v '^frame' out/logs/mac.log | head
