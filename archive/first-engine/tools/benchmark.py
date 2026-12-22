"""Repeatable work units. Reports medians, wall time on this machine, excluding startup."""

from time import perf_counter
from statistics import median
import numpy as np
from soundings.dsp import render_voice, room, limit
from soundings import SR


def time_case(label, f, reps=5):
    f()
    t = []
    for i in range(reps):
        begin = perf_counter()
        result = f()
        t.append(perf_counter() - begin)
    print(f"{label:30s} {median(t) * 1000:8.2f} ms", flush=True)
    return result


def reference(source, ctrl, step, n):
    # Cubic interpolation with a continuous play head, including edge extension.
    t = np.arange(n, dtype=np.float64)
    knots = np.arange(len(ctrl)) * step
    pos = np.interp(t, knots, ctrl[:, 0])
    pos = np.cumsum(pos) - pos
    p = np.floor(pos).astype(int)
    f = pos - p
    a, b, c, d = (source[np.clip(p + i, 0, len(source) - 1)] for i in (-1, 0, 1, 2))
    y = b + 0.5 * f * (
        (c - a) + f * ((2 * a - 5 * b + 4 * c - d) + f * (3 * (b - c) + d - a))
    )
    return (
        np.interp(t, knots, ctrl[:, 1]) * np.where(pos >= len(source), 0.0, y)
    ).astype("f")


def run():
    rng = np.random.default_rng(132)
    n = 10 * SR
    src = rng.normal(0, 0.08, size=n * 2).astype("f")
    step = 120
    rates = np.linspace(0.92, 1.14, n // step + 1, dtype="f")
    gains = np.linspace(1.0, 0, len(rates), dtype="f")
    ctrl = np.column_stack((rates, gains))
    base = time_case("10 s bend NumPy", lambda: reference(src, ctrl, step, n))
    other = time_case("10 s bend Rust", lambda: render_voice(src, ctrl, step, n))
    print("peak absolute difference", np.max(np.abs(base - other)), flush=True)
    np.testing.assert_allclose(base, other, atol=3.0e-6, rtol=1e-5)
    a = src.reshape(-1, 2)
    time_case("10 s stereo room Rust", lambda: room(a))
    time_case("10 s linked limiter Rust", lambda: limit(a))


if __name__ == "__main__":
    run()
