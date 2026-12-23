#!/bin/sh
# All of it, five parts at a time with about the same number of drawn frames in each; frames already drawn are kept.  ./render.sh  -> out/frames
cd "$(dirname "$0")"; mkdir -p out/logs out/frames
.venv/bin/python -c "
import film
D = [f for f in range(film.END) if film.drawn(f)]; n = 5; C = [D[len(D) * i // n] for i in range(n)] + [film.END]; [print(a, b) for a, b in zip(C, C[1:])]" > out/logs/parts
while read a b; do LONG=6000 ./blend.sh film.py $a $b 1 1920 3 > out/logs/$a.log 2>&1 < /dev/null & done < out/logs/parts; wait
.venv/bin/python -c "
import film, os
m = [f for f in range(film.END) if film.drawn(f) and not os.path.exists(f'out/frames/{f:04d}.png')]; print('missing', len(m), m[:20])"
