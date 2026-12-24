#!/bin/sh
# Some of it, side by side; pictures already drawn are kept.   ./render.sh "FROM TO" "FROM TO" ...  -> out/frames.   With nothing: says what is missing
cd "$(dirname "$0")"; mkdir -p out/logs out/frames
for r in "$@"; do LONG=9000 ./blend.sh story.py $r 1 1920 3 > "out/logs/$(echo $r | tr ' ' -).log" 2>&1 < /dev/null & done; wait
.venv/bin/python -c "
import story, os
m = [f for f in range(story.END) if story.drawn(f) and not os.path.exists(f'out/frames/{f:04d}.png')]; print('missing', len(m), m[:1], m[-1:])"
