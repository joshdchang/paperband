"""Take one thing away at a time from one section, so the listening model can say which sound makes it come across wrong.
soundings blame lift                      (then it runs check/ears.py blame)
soundings blame lift bass+hat only:kick+bass+lead     several at once, or nothing but these: which few sounds are the style, and which spoil it"""
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor

import soundfile as sf

from song.mix import DESK
from .. import BUILD, SR

name = sys.argv[1]
a, z = DESK.score.edges(name)
a, z = max(a, (a + z) / 2 - 4.5), min(z, (a + z) / 2 + 4.5)
x = DESK.build()
out = BUILD / "blame"
shutil.rmtree(out, ignore_errors=True)
out.mkdir()
cut = lambda y: y[round(a * SR): round(z * SR)]
short = {k: cut(v) for k, v in x.items()}
level_ = float(DESK.curve(DESK.by_section(DESK.fade))[round((a + z) / 2 * SR), 0])
whole = sum(short.values())


def job(kv):
    k, gone = kv
    sf.write(out / f"{k}.wav", DESK.master((whole - gone).astype("f") * 10 ** (level_ / 20)), SR)


jobs = {"everything": 0 * whole} | {f"without {k}": v for k, v in short.items() if abs(v).max() > 1e-3 and k not in ("hall", "near", "throw")}
for group in sys.argv[2:]:
    some = [k for k in group.removeprefix("only:").split("+") if k in short]
    jobs[group.replace("+", " ") if group.startswith("only:") else "without " + group.replace("+", " ")] = whole - sum(short[k] for k in some) if group.startswith("only:") else sum(short[k] for k in some)
with ThreadPoolExecutor(4) as crew:
    list(crew.map(job, jobs.items()))
print(f"{len(jobs)} versions of {name}, {a:.1f} to {z:.1f} s")
