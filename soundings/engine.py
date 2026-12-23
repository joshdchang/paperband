"""The fast part of the program, written in Rust (native/), and the only place that talks to it. Songs never import this: sound.py and the instruments do."""
import ctypes as c
import sys
from functools import lru_cache

from . import ROOT

F, D, U, S, P, I = c.c_float, c.c_double, c.c_size_t, c.c_ssize_t, c.c_void_p, c.c_int
API = 4
CALLS = dict(
    snd_lay=[P, P, U, U, I, D, D],                     # one sound added into another
    snd_stretch=[P, U, U, U, U, P],                    # a slow control as fine as the sound it moves
    snd_filter=[P, P, U, U, P, S, S, P, U, U, I, I, I], # what is between two pitches, once or there and back
    snd_play=[P, U, P, U, U, P, U, D],                 # one recording at a pitch and a level that both move
    snd_space=[P, P, U, F, F, F],                      # a room, reflections only
    snd_width=[P, P, U, F],                            # nearer to the middle or further from it
    snd_limit=[P, U, F, U, F],                         # the last ceiling
    snd_modes=[P, U, P, U, U, P, U],                   # things that ring: a table of overtones
    snd_wire=[P, P, U, P, U, U, F, I],                 # a string as a loop of travelling waves
    snd_string=[U, P, U, P, P, U, D, D, P, P])         # a string as its overtones, with fingers on it


@lru_cache(1)
def library():
    at = ROOT / "native/target/release" / {"darwin": "libsoundings.dylib", "win32": "soundings.dll"}.get(sys.platform, "libsoundings.so")
    if not at.is_file():
        raise RuntimeError("the engine is not built. Run: soundings setup")
    lib = c.CDLL(str(at))
    lib.soundings_api.restype = I
    if lib.soundings_api() != API:
        raise RuntimeError("the engine was built from another version of the program. Run: soundings setup")
    for name, takes in CALLS.items():
        call = getattr(lib, name)
        call.argtypes, call.restype = takes, I
    return lib


def call(name, *args, wrong="the engine refused these settings"):
    """Arrays go in as they are and have to be the right kind and in one piece."""
    if err := getattr(library(), name)(*(a.ctypes.data if hasattr(a, "ctypes") else a for a in args)):
        raise ValueError(f"{wrong} ({name}: {err})")
