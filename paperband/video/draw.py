"""Draws a film: moments side by side, every frame, contact sheets."""

import importlib
import os
import sys
import time
import traceback
from multiprocessing import Pool

import cv2
import numpy as np

from .. import SONG
from . import HERE

WHICH = os.environ.get("PAPERBAND_FILM", "film")
FRAMES = HERE / "out" / ("frames" if WHICH == "film" else f"frames-{WHICH}")


def load():
    """Read the film itself. It says which times it uses, so it comes before anything that needs them."""
    global film, engine, song
    sys.path.insert(0, str(SONG))
    film = importlib.import_module(f"film.{WHICH}")
    from . import engine, song


def name(f):
    return FRAMES / f"{f:05d}.jpg"


def two(f):
    """One drawing, two film frames, unless the film draws every one (on=1). The camera keeps gliding between drawings."""
    engine.BEAT[0] = f // 4
    im = film.FILM.draw(f)
    yield f, film.grade(im, f)
    g = film.FILM.glide(f)
    if getattr(film.FILM, "on", 2) == 1 or g and abs(g[0]) < 0.9995:  # pulling back shows more than was drawn, so draw that too
        im = film.FILM.draw(f + 1)
    elif g:
        a, c = g
        im = cv2.warpAffine(im, np.float32([[a.real, -a.imag, c.real], [a.imag, a.real, c.imag]]), (engine.W, engine.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    yield f + 1, film.grade(im, f + 1)


def moment(t):
    try:
        x = next(two(int(t * 24)))[1]
    except Exception:
        traceback.print_exc()
        return None
    x = np.uint8(np.clip(cv2.resize(np.float32(x), (640, 360), interpolation=cv2.INTER_AREA), 0, 1) * 255)
    cv2.putText(x, f"{t:.1f}", (6, 18), 0, 0.5, (255, 0, 255), 1)
    return np.float32(x) / 255


def one(f):
    if name(f).exists() and name(f + 1).exists():
        return
    for g, x in two(f):
        part = name(g).with_suffix(".tmp.jpg")
        engine.save(str(part), x)
        part.replace(name(g))


def sheet(I, n):
    while len(I) % n:
        I.append(np.zeros_like(I[0]))
    return np.vstack([np.hstack(I[i : i + n]) for i in range(0, len(I), n)])


def peek(args):
    cols, times, began = int(args[0]), [float(x) for x in args[1:]], time.time()
    load()
    with Pool(min(8, len(times))) as crew:
        I = crew.map(moment, times, chunksize=1)
    out = HERE / "out/peek.jpg"
    out.parent.mkdir(exist_ok=True)
    engine.save(str(out), sheet([np.zeros((360, 640, 3), np.float32) if x is None else x for x in I], cols))
    print(out, f"{time.time() - began:.0f} s")
    return any(x is None for x in I)


def render(args):
    load()
    FRAMES.mkdir(parents=True, exist_ok=True)
    lo, hi = (int(float(x) * 24) // 2 * 2 for x in args[1:3]) if len(args) > 2 else (0, song.N)
    todo, began = range(lo, min(hi, song.N), 2), time.time()
    with Pool(int(args[0]) if args else 8) as crew:
        for i, _ in enumerate(crew.imap_unordered(one, todo, chunksize=2), 1):
            if i % 100 == 0:
                print(f"{i} of {len(todo)} drawings, {(time.time() - began) / i * (len(todo) - i) / 60:.0f} min left", flush=True)
    print("done", sum(name(f).exists() for f in range(song.N)), "of", song.N, "frames in", FRAMES)
    return 0


def redo(args):
    """Forget the frames of those seconds, so render draws them again."""
    lo, hi = (int(float(x) * 12) * 2 for x in args[:2])
    for f in range(lo, hi + 2):
        name(f).unlink(missing_ok=True)
    print("now paperband film render")
    return 0


def strip(args):
    """A still every three quarters of a second."""
    load()

    def still(f):
        x = cv2.resize(cv2.imread(str(name(f)), cv2.IMREAD_REDUCED_COLOR_4), (192, 108))
        return cv2.putText(x, f"{f / 24:.1f}", (3, 11), 0, 0.35, (255, 0, 255), 1)

    F = [f for f in range(6, song.N, 18) if name(f).exists()]
    half = len(F) // 2 + 1
    for k in (0, 1):
        if part := F[k * half : (k + 1) * half]:
            out = HERE / f"out/strip{k}.jpg"
            cv2.imwrite(str(out), sheet([still(f) for f in part], 10))
            print(out)
    return 0
