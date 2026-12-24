#!/bin/sh
# Work done on Josh's Mac and brought back. It has to be awake. Same Blender as here, all in one folder there, ~/carry-on-render, thrown away at the end (./mac.sh clean).
#   ./mac.sh send                         the code and what it needs
#   ./mac.sh do "worn.py drop ..." ...    each of these at the same time
#   ./mac.sh bring out/worn/01_his.npz    files, back to the same place here
cd "$(dirname "$0")"; H=joshs-macbook-pro; D=carry-on-render; X="ssh -o BatchMode=yes -o ConnectTimeout=15 -o ServerAliveInterval=20"; what=$1; shift
case $what in
send) $X $H "mkdir -p $D/out/worn $D/out/frames $D/ref; cd $D; test -d .venv || zsh -lc 'uv venv -q --python 3.13 .venv && uv pip install -q --python .venv/bin/python --extra-index-url https://download.blender.org/pypi/ bpy==5.3.1 numpy==2.5.5 opencv-python-headless==5.1.0.95 openexr==3.5.5 scipy==1.18.1 scikit-image==0.26.0 numba==0.68.1'" && rsync -az -e "$X" *.py ../through-the-wall/bodies.py $H:$D/ && rsync -az -e "$X" out/cloth $H:$D/out/ && rsync -az -e "$X" --include='cut_*' --exclude='*' out/worn/ $H:$D/out/worn/ && rsync -az -e "$X" ref/models $H:$D/ref/ && rsync -az -e "$X" ../through-the-wall/ref/60_*.bvh ../through-the-wall/ref/61_*.bvh $H:$D/ref/ ;;
do) for j in "$@"; do $X $H "cd $D && caffeinate -i .venv/bin/python $j 2>&1 | grep --line-buffered -vE 'WARN|Saved'" & done; wait ;;
bring) for f in "$@"; do rsync -az -e "$X" "$H:$D/$f" "$(dirname "$f")/"; done ;;
clean) $X $H "rm -rf ~/$D" ;;
esac
