"""How far away something is. One sound, played whole, and a list of where it is and when: over the hill, down the lane, in the garden, behind the door, on the stairs, in the room.

    distance.walk(x, [(0, "valley"), (12, "valley"), (60, "lane"), (61, "door")], side=[(0, .7), (60, -.2)])

What distance does, and nothing else does it (a fader is not a distance):
  - air eats the top: about 5 dB a kilometre at 1 kHz, 10 at 2, 30 at 4, over 100 at 8 (ISO 9613-1, a mild night), and wind moves that about
  - a wide band becomes one point, a little to one side
  - what the ground and the hills send back is late and from somewhere else: over a second in a valley, a tenth in a street, almost none in a bedroom
  - behind a door only the bottom gets through, and a stairwell rings
How loud it is belongs to the mix."""
import numpy as np
from scipy.signal import fftconvolve, firwin2

from .. import SR
from ..sound import band, bell, db, fx, put, room, shelf

# metres, how wide (1 is as recorded), its echoes [(seconds, dB, side)], tail (seconds, size, dark Hz, dB), door: Hz it lets through
PLACES = dict(
    valley=dict(m=1500, wide=.12, echo=[(1.31, -7, -.8), (2.18, -14, .7)], tail=(3.4, 1.6, 1500, -5)),
    hill=dict(m=380, wide=.3, echo=[(.23, -9, .75), (1.16, -10, -.8), (1.9, -17, .6)], tail=(2.4, 1.4, 3000, -11)),
    lane=dict(m=260, wide=.42, echo=[(.31, -11, -.7), (.52, -16, .8)], tail=(1.6, 1.2, 3600, -10)),
    street=dict(m=70, wide=.7, echo=[(.115, -10, -.9), (.19, -14, .9)], tail=(1.1, 1.0, 5200, -12)),
    garden=dict(m=15, wide=.9, echo=[(.062, -12, .8)], tail=(.7, .8, 6500, -15), door=2600),
    stairs=dict(m=5, wide=.45, echo=[(.021, -7, .4), (.043, -9, -.4)], tail=(1.0, .5, 3000, -5), door=700),
    room=dict(m=2, wide=1.9, echo=[(.009, -12, .8), (.014, -13, -.8)], tail=(.32, .4, 7500, -13)))


def air(metres, door=None):
    f = np.array([0, 60, 250, 500, 1000, 2000, 4000, 8000, 12000, 24000.])
    a = np.array([0, 0, 1, 2.5, 5, 10, 29, 105, 210, 400.]) * metres / 1000
    a = np.minimum(a, 90) + (np.array([4, 2, 0, 0, 0, 0, 0, 0, 0, 0.]) if metres > 200 else 0)
    grid = np.geomspace(20, 23999, 160)
    g = -np.interp(np.log(grid), np.log(np.maximum(f, 1)), a)
    if door:
        g -= 10 * np.log10(1 + (grid / door) ** 3) * 1.0
    return firwin2(1025, np.r_[0, grid, 24000] / 24000, db(np.r_[g[0], g, g[-1]]))


def stand(x, place):
    """The whole of x as it is from one place."""
    q = PLACES[place]
    y = fftconvolve(x, air(q["m"], q.get("door"))[:, None], axes=0)[512: 512 + len(x)].astype("f")
    mid = y.mean(1, keepdims=True)
    y = mid + (y - mid) * q["wide"]
    out = y.copy()
    for t, g, side in q["echo"]:
        put(out, band(mid.repeat(2, 1), 90, 2600 if t > .2 else 7000), t, g, side)
    rt, size, dark, g = q["tail"]
    return out + room(band(y, 110, 9000), rt, size, dark) * np.float32(db(g))


def walk(x, way, side=((0, 0),), wind=True, seed=4):
    """way: [(second, place)], going evenly from one to the next in between. side: [(second, -1 to 1)], where the point of it is."""
    n, t = len(x), np.arange(0, len(x), 480) / SR
    names = [p for i, (_, p) in enumerate(way) if p not in [q for _, q in way[:i]]]
    out, whole = np.zeros((n, 2), "f"), np.arange(n) / SR
    for name in names:
        g = np.zeros(len(t))
        for i, (a, p) in enumerate(way):
            if p == name:
                before, after = way[i - 1][0] if i else -1e9, way[i + 1][0] if i + 1 < len(way) else 1e9
                if i and way[i - 1][1] == name:
                    before = a - 1e-3 if False else before
                up = np.clip((t - before) / max(a - before, 1e-3), 0, 1) if i and way[i - 1][1] != name else (t >= (before if i else -1)).astype(float)
                down = np.clip((after - t) / max(after - a, 1e-3), 0, 1) if i + 1 < len(way) and way[i + 1][1] != name else (t <= after).astype(float)
                g = np.maximum(g, np.minimum(up, down))
        if g.max() <= 0:
            continue
        g = np.sin(np.pi / 2 * g)
        if wind and PLACES[name]["m"] >= 250:  # it comes and goes on the wind
            rng = np.random.default_rng(seed)
            w = np.interp(t, np.arange(0, t[-1] + 4, 1.7), rng.normal(0, 1.5, len(np.arange(0, t[-1] + 4, 1.7))))
            g = g * db(w)
        on = np.flatnonzero(g > 1e-4)
        a, z = max(0, on[0] * 480 - 3 * SR), min(n, on[-1] * 480 + 480)
        out[a:z] += stand(x[a:z], name) * np.interp(whole[a:z], t, g).astype("f")[:, None]
    p = np.interp(whole, *zip(*side)).astype("f")
    return out * np.stack([np.sqrt(1 - p), np.sqrt(1 + p)], 1)
