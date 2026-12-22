"""The hand-set line, kept only so the evaluation can show what replaced it was better or worse."""

import numpy as np
from scipy.ndimage import gaussian_filter1d
from tools.sketch.carry import SR, Line


def rules(phrases, n, seed=1, steady=False):
    """What carry.written did before it learned. steady drops its timing."""
    rng = np.random.default_rng(seed)
    t = np.arange(n) / SR
    pitch = np.full(n, np.nan)
    effort = np.zeros(n)
    closed = np.zeros(n)
    every = [e for ph in phrases for e in ph]
    low, high = min(e[1] for e in every), max(e[1] for e in every)
    peak = max(range(len(phrases)), key=lambda i: max(e[1] for e in phrases[i]))
    for index, ph in enumerate(phrases):
        a = max(0, round((ph[0][0] - 0.1) * SR))
        b = min(n, round((ph[-1][0] + ph[-1][2] + 0.1) * SR))
        seg = t[a:b]
        line = np.full(b - a, float(ph[0][1]))
        eff = np.zeros(b - a)
        lips = np.zeros(b - a)
        span = max(0.4, ph[-1][0] + ph[-1][2] - ph[0][0])
        lay = rng.normal(0.008, 0.01)
        for j, (when, p, d, syllable) in enumerate(ph):
            lay = 0.5 * lay + rng.normal(0.006, 0.011)
            on = when if steady else when + lay
            u = seg - on
            if j:
                step = p - ph[j - 1][1]
                # Wide intervals take longer, and a leap up arrives late and from below.
                width = 0.02 + 0.0055 * abs(step) + rng.uniform(0, 0.008)
                late = 0.012 + (0.02 if step >= 3 else 0.0)
                line += step / (1 + np.exp(-(u - late) / width))
                if step <= -3:
                    line -= rng.uniform(0.15, 0.45) * np.exp(-np.maximum(u, 0) / 0.07) * (u > 0)
            height = (p - low) / max(1, high - low)
            where = (when - ph[0][0]) / span
            body = 0.5 + 0.36 * height + 0.12 * np.sin(np.pi * where) + rng.normal(0, 0.05)
            if index == peak:
                body += 0.1
            end = d if j + 1 == len(ph) or ph[j + 1][0] - when - d > 0.09 else ph[j + 1][0] - when + 0.03
            held = (u >= 0) & (u < end)
            shape = np.ones(held.sum())
            if d > 0.38:
                # A held note swells and gives way, and its vibrato arrives after it settles.
                shape = 1 + rng.uniform(0.1, 0.3) * np.sin(np.pi * np.clip(u[held] / d, 0, 1)) - 0.08
                wait = rng.uniform(0.16, 0.3)
                depth = rng.uniform(0.22, 0.55) * (0.7 + 0.5 * body)
                grow = np.clip((u - wait) / 0.28, 0, 1) * (u < end)
                rate = rng.uniform(5.1, 5.9) + 0.5 * np.clip(u / d, 0, 1)
                line += depth * grow * np.sin(2 * np.pi * np.cumsum(rate) / SR + rng.uniform(0, 6.28))
            else:
                shape = 1 - 0.18 * np.clip(u[held] / max(d, 0.12), 0, 1)
            eff[held] = np.maximum(eff[held], body * shape)
            if syllable:
                lips += np.exp(-0.5 * ((u + 0.028) / 0.017) ** 2)
        first = seg - ph[0][0]
        line -= rng.uniform(0.8, 2.4) * np.exp(-np.maximum(first, 0) / rng.uniform(0.045, 0.08))
        last = seg - (ph[-1][0] + ph[-1][2])
        line -= rng.uniform(0.3, 1.6) * np.clip((last + 0.15) / 0.15, 0, 1) ** 2
        eff *= np.clip(-last / 0.2, 0, 1) ** 0.8
        eff *= np.clip((first + 0.02) / 0.05, 0, 1)
        pitch[a:b] = line
        effort[a:b] = np.maximum(effort[a:b], eff)
        closed[a:b] = np.maximum(closed[a:b], np.clip(lips, 0, 1))
    idx = np.flatnonzero(~np.isnan(pitch))
    pitch = np.interp(np.arange(n), idx, pitch[idx])
    effort = gaussian_filter1d(effort, SR * 0.009)
    effort *= 1 - 0.5 * closed
    wide = np.clip(gaussian_filter1d(effort, SR * 0.05) * 1.25 - 0.3, 0, 1)
    return Line(pitch, effort, closed, wide, [ph[0][0] for ph in phrases])
