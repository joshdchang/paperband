#!/bin/sh
# The same Blender as here, in one folder on the Mac that can be thrown away.   ./mac_setup.sh
H=${MAC_HOST:-$(cat out/mac-host)}; X="ssh -o BatchMode=yes -o ConnectTimeout=15"; D=good-dog-render
$X $H "mkdir -p $D/out/maps; cd $D; test -x .venv/bin/python && .venv/bin/python -c 'import bpy, numba, skimage, shapely, cv2, scipy' 2>/dev/null || zsh -lc 'uv venv -q --python 3.13 .venv && uv pip install -q --python .venv/bin/python --extra-index-url https://download.blender.org/pypi/ bpy==5.3.1 numpy==2.5.5 opencv-python-headless==5.1.0.95 scipy==1.18.1 numba==0.68.1 scikit-image==0.26.0 shapely==2.2.0'; .venv/bin/python -c 'import bpy, numba, skimage, shapely, cv2; print(\"ready\", bpy.app.version_string)'; df -h . | tail -1"
rsync -az -e "$X" out/maps/*.npy $H:$D/out/maps/ && echo maps there
