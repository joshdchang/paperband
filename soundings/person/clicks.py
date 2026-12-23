"""A browser's microphone that stutters, mended. The longer the singing page had been open, the more of what it recorded was scrambled: about 40 samples (.8 ms) of every block of 512, always at the same place in the block, 94 times a second.
No time is lost there, so what stood in the gap can be worked out from the sound on both sides of it. He heard it as "this weird crinkly quality", a listener as "thin plastic being crumpled very close to a microphone"; it was in the recording and
not in his voice, and everything that brightened him brought it forward.

    mended(y)    the recording with every scrambled sliver filled in; one that never stuttered comes back as it was"""
import numpy as np
from scipy.linalg import cholesky, solve_toeplitz, solve_triangular

BLOCK, ORDER = 512, 64  # the sound card's block at 48 kHz; how many samples back the next one depends on


def bend(y):
    """How sharply the sound turns at every sample, against how sharply it turns in its own block: the blocks as rows."""
    n = len(y) // BLOCK
    d = np.zeros(n * BLOCK)
    d[1:-1] = np.diff(y[: n * BLOCK], 2)
    d = d.reshape(n, BLOCK)
    return d, np.sqrt((d ** 2).mean(1))


def where(y, over=1.25):
    """The part of the block that is scrambled, (first, after last), or None. In sound that is whole no place in a block is any rougher than another."""
    d, size = bend(y)
    loud = size > np.percentile(size, 40)
    if loud.sum() < 60:
        return None
    r = np.sqrt((d[loud] ** 2 / (size[loud, None] ** 2 + 1e-20)).mean(0))
    r /= np.median(r)
    rough = r > over
    peak = int(np.argmax(np.convolve(np.r_[r, r[:31]] - 1, np.ones(32), "valid")[:BLOCK]))
    near = [i for i in range(peak - 16, peak + 48) if rough[i % BLOCK]]
    if len(near) < 8:
        return None
    return near[0] - 6, near[-1] + 12  # it frays towards both ends


def model(*pieces):
    """What the next sample is made of, learned from the whole sound around a gap, and how much of it nobody could have foretold: his breath."""
    r, weight = np.zeros(ORDER + 1), 0.
    for x in pieces:
        w = np.hanning(len(x))
        weight += (w ** 2).sum()
        w = w * x
        r += np.correlate(w, w, "full")[len(w) - 1: len(w) + ORDER]
    r[0] = r[0] * (1 + 1e-7) + 1e-14
    a = np.r_[1, -solve_toeplitz(r[:ORDER], r[1: ORDER + 1])]
    return a, float(max(r @ a, 0)) / weight


def turn_before(out, i, j, sides=128, least=160, most=1000):
    """The same place one turn of the note earlier, and how well it fits: a voice opens once in every turn, and an opening that fell into the gap can only be known from the one before."""
    a, z = i - sides, j + sides
    if a - most < 0:
        return None, 0.
    here, keep = out[a:z], np.r_[np.arange(sides), np.arange(j - a, z - a)]
    past = np.lib.stride_tricks.sliding_window_view(out[a - most: z - least], z - a)
    P, h = past[:, keep], here[keep]
    P, h = P - P.mean(1, keepdims=True), h - h.mean()
    size = (P ** 2).sum(1) + 1e-12
    fit = P @ h / np.sqrt(size * (h @ h + 1e-12))
    k = int(np.argmax(fit))
    full = past[k] - past[k][keep].mean()
    return full * float(P[k] @ h / size[k]) + here[keep].mean(), float(fit[k])


def fill(left, right, gap, a, power, rng):
    """The likeliest sound between the two sides, with as much breath in it as there is beside it: without that the breath would stop 94 times a second, and that is a buzz."""
    n = ORDER + gap + ORDER
    M = np.zeros((n - ORDER, n))
    for i in range(n - ORDER):
        M[i, i: i + ORDER + 1] = a[::-1]
    x = np.r_[left[-ORDER:], np.zeros(gap), right[:ORDER]]
    U = M[:, ORDER: ORDER + gap]
    c = cholesky(U.T @ U + 1e-9 * np.eye(gap), lower=True)
    mean = solve_triangular(c, solve_triangular(c, -U.T @ (M @ x), lower=True), lower=True, trans=1)
    return mean + solve_triangular(c, rng.standard_normal(gap), lower=True, trans=1) * np.sqrt(power)


def mended(y, say=None):
    span = where(y)
    if span is None:
        return y
    a, z = span
    out, rng, n = y.astype("d").copy(), np.random.default_rng(1), 0
    for b in range(0, len(y), BLOCK):
        i, j = b + a, b + z
        if i < 3 * BLOCK or j + BLOCK > len(y):
            continue
        before, after = out[j - BLOCK: i], y[j: i + BLOCK].astype("d")  # whole sound: from the last gap to this one, and from this one to the next
        inside, beside = np.diff(y[i - 1: j + 1].astype("d"), 2), np.r_[np.diff(before, 2), np.diff(after, 2)]
        if np.abs(inside).max() < 2.2 * np.sqrt((beside ** 2).mean()) and (inside ** 2).mean() < 1.3 * (beside ** 2).mean():
            continue
        ways, power = model(before, after)
        last, fit = turn_before(out, i, j)
        if fit > .7:  # a note: what it did a turn ago, and only what is different this time has to be worked out. That turn had his breath in it already
            side = (len(last) - (z - a)) // 2
            left, right = before[-ORDER:] - last[side - ORDER: side], after[:ORDER] - last[side + z - a: side + z - a + ORDER]
            out[i:j] = last[side: side + z - a] + fill(left, right, z - a, ways, 0., rng)
        else:
            out[i:j] = fill(before, after, z - a, ways, power, rng)
        n += 1
    if say:
        say(f"{n} of {len(y) // BLOCK} blocks were scrambled from {a} to {z}, and are filled in")
    return out.astype("f")
