"""Where a mix spends its time, step by step, and how much memory it holds. soundings pace [final]"""
import resource
import runpy
import sys
import time

from ..mixer import Desk, console, rooms

BEGAN = time.time()


def say(what):
    r = resource.getrusage(resource.RUSAGE_SELF)
    print(f"{time.time() - BEGAN:6.1f} s gone, {r.ru_utime:6.1f} working, {r.ru_stime:5.1f} in the system, {r.ru_maxrss / 1e6:4.1f} GB  {what}", flush=True)


def timed(home, name, called):
    """The same function, but it says when it is done."""
    real = getattr(home, name)

    def and_say(*a, **k):
        y = real(*a, **k)
        say(called(a))
        return y
    setattr(home, name, and_say)


timed(Desk, "load", lambda a: f"loaded {a[1]}")
timed(rooms, "room", lambda a: "a room")
timed(console, "loudly", lambda a: "made loud")
for step in ("build", "total", "master"):
    timed(Desk, step, lambda a, step=step: dict(build="levels set, everybody in place", total="added up", master="mastered")[step])
sys.argv = ["song.mix", *sys.argv[1:]]
runpy.run_module("song.mix", run_name="__main__")
say("done")
