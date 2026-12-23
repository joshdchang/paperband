"""The first six blows and two changes, to see what they are taken for."""
import time
import numpy as np, soundfile as sf
from soundings.instruments import bells as b
from song.method import ROWS, ROUNDS
from song.world import STRIKES
N, g, M = 48000 * 12, 60 / 172, {1: 69, 2: 67, 3: 65, 4: 64, 5: 62, 6: 60}
t = time.time()
d = b.ring([(.2 + g * (i + 6 * r + (r > 1)), M[k], .95) for r, row in enumerate([ROUNDS, ROUNDS, ROWS[1]]) for i, k in enumerate(row)], N, STRIKES)
print(round(time.time() - t, 1), "s")
for name, y in dict(dry=d, above=b.above(d), floor=b.through_the_floor(d), street=b.street(d)).items():
    sf.write(f"build/try/b-{name}.wav", y / np.abs(y).max() * .7, 48000)
