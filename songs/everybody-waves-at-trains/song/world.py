"""Where it happens: a crossing at night, with one person in the long grass.

Out here the train is something that comes and goes, so the band is one recording (build/reel.wav) driven past by soundings/players/passing.py. The crossing bell keeps
the time while nothing else does: one stroke every beat and a half, which is about how fast the real one rings."""
import numpy as np

from soundings import SR
from soundings.world import railway as shed
from soundings.world.passing import far, ride
from soundings.world.railway import Horn, place, tapes
from soundings.sound import passband
from soundings.instruments.tape import bend, chords, edge, mono
from soundings.sound import room
from .band import SIGNAL
from . import reel
from .score import REEL, SCORE as s

S = s.S


def later(out, y, t):
    i = int(t * SR)
    y = y[-i if i < 0 else 0:]
    i = max(0, i)
    n = min(len(y), len(out) - i)
    out[i: i + n] += y[:n]


def train():
    """The song, from outside. It is sharp by a semitone coming and flat by two going, and the pitch falls as it goes by."""
    out, x = np.zeros((s.N, 2), "f"), reel.heard()
    U, up, down = s.U, 2 ** (1 / 12), 2 ** (-2 / 12)
    n = lambda sec: int(sec * SR)
    # in: from far down the line to right here, and on the bar she is on board
    a, z = s.at(0), s.at(4)
    total = z - a
    t = np.arange(n(total)) / SR
    y, _ = ride(x, REEL.at(0), [0, total - .32, total], [1, 1, -.6], total, .1)
    y = far(y, 260 * np.exp(-t / total * 3.9) + 3, near=7, power=.95, side=-.75 * (1 - t / total) ** .5)
    later(out, y * np.clip(t / 1.2, 0, 1)[:, None].astype("f"), a)
    # going past without her: the first bar of "fall" is where she is standing
    a, z = s.at(S("fall")), s.at(S("fall", 5)) + 5
    total = z - a
    t = np.arange(n(total)) / SR
    y, _ = ride(x, REEL.at(4), [0, .16, 1.0, total], [0, 0, -2, -2], total, .3)
    y = far(y, 5 + 19 * np.maximum(0, t - .3) ** 1.12, near=7, power=.92, side=.8 * np.clip((t - .1) / 1.4, 0, 1))
    later(out, y * (np.clip(t / .005, 0, 1) * np.clip((total - t) / 6, 0, 1))[:, None].astype("f"), a)
    # coming back for her
    a, z = s.at(S("near")), s.at(S("near", 6))
    total = z - a
    t = np.arange(n(total)) / SR
    y, _ = ride(x, REEL.at(9), [0, total - .5, total], [1, 1, -.8], total, .12)
    y = far(y, 330 * np.exp(-t / total * 4.3) + 2.5, near=7, power=.95, side=-.8 * (1 - t / total) ** .6)
    later(out, y * np.clip(t / 2.2, 0, 1)[:, None].astype("f"), a)
    # and gone
    a = s.at(S("away"))
    total = s.at(S("away", 6)) + 3 - a
    t = np.arange(n(total)) / SR
    y, _ = ride(x, REEL.at(15), [0, .16, 1.0, total], [0, 0, -2, -2], total, .3)
    y = far(y, 5 + 24 * np.maximum(0, t - .3) ** 1.18, near=7, power=.95, side=-.8 * np.clip((t - .1) / 1.4, 0, 1))
    later(out, y * (np.clip(t / .005, 0, 1) * np.clip((total - t) / 5, 0, 1))[:, None].astype("f"), a)
    return dict(train=out, hills=room(passband(out, 250, 3800), 2.6, 1.0, 3200) * .5)


def iron_by():
    """Real wheels, for the second it is right in front of you."""
    out, w = np.zeros((s.N, 2), "f"), mono("empty")
    for name, side in (("verse", 1), ("fall", 1), ("chorus3", 1), ("away", -1)):
        y = np.stack([w[int(20 * SR): int(24 * SR)], w[int(26 * SR): int(30 * SR)]], 1)
        t = np.arange(len(y)) / SR - 1.15
        g = 1 / (1 + (t / (.32 if name in ("fall", "away") else .22)) ** 2) * (1 if name in ("fall", "away") else np.where(t > 0, np.exp(-t / .12), 1))
        y, _ = ride(y, 0, [0, 1.0, 1.7, 4], [1, 1, -2, -2], 3.4, .3)
        g = g[: len(y)]
        p = side * np.tanh(3 * t[: len(y)])
        y = y * g[:, None] * np.stack([np.sqrt((1 - .7 * p) / 2), np.sqrt((1 + .7 * p) / 2)], 1) * 1.414
        later(out, (passband(y.astype("f"), 90) / .35), s.at(S(name)) - 1.15 + (.1 if name in ("fall", "away") else 0))
    return dict(iron_by=out)


def bell():
    out, rng = np.zeros((s.N, 2), "f"), np.random.default_rng(3)
    rows = [("open", b, q) for b in range(4) for q in (0, 1.5, 3)]
    rows += [("fall", b, q) for b in range(1, 5) for q in (0, 1.5, 3)] + [("field", b, q) for b in range(10) for q in (0, 1.5, 3)] + [("near", b, q) for b in range(6) for q in (0, 1.5, 3)]
    rows += [("away", b, q) for b in range(1, 6) for q in (0, 1.5, 3)] + [("end", 0, 0), ("end", 0, 1.5), ("pre", 3, 3), ("pre2", 3, 3)]
    for i, (name, b, q) in enumerate(rows):
        h = dict(open=.9, near=.42 + .07 * b, fall=.5 - .02 * b, away=.34 + .03 * b, field=.4, pre=.8, pre2=.8, end=.5).get(name, .7)
        d = shed.ding(i)
        d = passband(d, None, 2600, 1) if name in ("fall", "field", "away", "end") else d  # she isn't standing next to it
        place(out, bend(d, rng.normal(0, .02)), s.at(S(name, b), q), h * (1 if q == 0 else .82) * rng.uniform(.92, 1.05), .38)
    return dict(bell=out)


def far_horn():
    """Long, long, short, long, a mile off. The very last one stops before the last blast; you hear that one yourself."""
    H, out = Horn(chord=True, seed=9), np.zeros((s.N, 2), "f")
    for bar, m, d, blasts, side, bright in ((S("open"), 73 - 12, 220, 4, -.6, 2600), (S("field", 8), 73 - 12, 420, 4, -.7, 1500), (S("end", 0), 70 - 12, 700, 3, .5, 1300)):
        notes = [(s.at(bar, 2 * q), m, s.long(bar, 2 * q, 2 * L), .9) for q, L in SIGNAL[:blasts]] if bar != S("open") else [(s.at(bar, q), m, s.long(bar, q, L), .9) for q, L in SIGNAL]
        y = H.play(notes, s.N, 3, attack=.05, release=.16)
        y = passband(y.mean(1), 200, bright)
        echo = np.concatenate([np.zeros(int(.62 * SR), "f"), y])[: len(y)] * .4 + np.concatenate([np.zeros(int(1.31 * SR), "f"), y])[: len(y)] * .18
        out += np.stack([y * (1 - side) + echo * (1 + side), y * (1 + side) + echo * (1 - side)], 1) * .7
    return dict(far_horn=out + .8 * room(out, 2.8, 1.0, 2400))


def night():
    """Wind in the grass, and after it has gone by the grass lies down and gets up again."""
    out, w = np.zeros((s.N, 2), "f"), mono("prairie")
    for name, long, seat in (("open", 4, 8), ("fall", 5, 22), ("field", 10, 30), ("near", 6, 50), ("away", 6, 12), ("end", 3, 34)):
        a, z = s.at(S(name)) - (.45 if name == "open" else .3), s.at(S(name, long)) + (3 if name == "end" else .3)
        m = int((z - a) * SR)
        y = np.stack([w[int(seat * SR): int(seat * SR) + m], w[int((seat + 1.7) * SR): int((seat + 1.7) * SR) + m]], 1)
        y = np.pad(y, ((0, m - len(y)), (0, 0)))
        t = np.arange(m) / SR
        g = np.clip(t / .4, 0, 1) * np.clip((z - a - t) / (2.8 if name == "end" else .4), 0, 1)
        if name in ("open", "near"):
            g = g * np.clip((z - a - t) / 1.6, 0, 1)
        gust = {"fall": 1 + 1.6 * np.exp(-.5 * ((t - 1.6) / 1.0) ** 2), "away": 1 + 1.6 * np.exp(-.5 * ((t - 1.8) / 1.1) ** 2)}.get(name, 1.0)
        later(out, (y / w.std() * (g * gust)[:, None]).astype("f"), a)
    return dict(night=passband(out, 180, 5200))


def rails_hum():
    """Before you can hear a train you can hear the rails. She sings the F of the bell; the rails take it from her, and then the chord opens around it."""
    noise, bar = mono("mph50")[int(8 * SR): int(98 * SR)], S("near")
    f8, end = s.at(S("field", 8), 2.5), s.at(bar, 0)
    plan = [(f8, end, [65, 77], .55), (end, s.at(bar, 8), [66, 70, 73, 78, 65], .8), (s.at(bar, 8), s.at(bar, 16), [65, 68, 73, 77], .95), (s.at(bar, 16), s.at(bar, 20), [65, 70, 73, 77], 1.05), (s.at(bar, 20), s.at(bar, 24) - .1, [68, 72, 75, 80], 1.1)]
    y = chords(noise, plan, s.N, narrow=5, top=6500, tilt=.35, join=.5, seed=5)
    t = np.arange(s.N) / SR
    grow = np.interp(t, [f8, f8 + 3, end, s.at(bar, 24)], [0, .5, .8, 1.25])
    low = tapes()["deep"].play([(f8 + .8, 53, end - f8, .5), *((s.at(bar, b), m, s.long(bar, b, d), .6) for b, d, ms in ((0, 8, (54, 61)), (8, 8, (56, 61, 65)), (16, 4, (58, 61, 65)), (20, 3.6, (56, 60, 63))) for m in ms)], s.N, 6, spread=.5, attack=.9, release=.5)
    return dict(rails=passband(y * grow[:, None].astype("f"), 250), breath=passband(low * grow[:, None].astype("f"), 120, 3000))


def under():
    """Inside the carriage: quiet, and only while there is room for it."""
    w, out = mono("pullman"), np.zeros((s.N, 2), "f")
    for name, n in (("verse", 8), ("pre", 4), ("verse2", 8), ("pre2", 4)):
        a, z = s.at(S(name)), s.at(S(name, n)) - (.55 if name.startswith("pre") else -.1)
        m = int((z - a) * SR)
        y = np.stack([w[int(6 * SR): int(6 * SR) + m], w[int(31 * SR): int(31 * SR) + m]], 1)
        later(out, edge(y / w.std(), .05, .1) if y.ndim == 1 else (y / w.std() * np.clip(np.minimum(np.arange(m) / SR / .06, (m - np.arange(m)) / SR / .1), 0, 1)[:, None]).astype("f"), a)
    return dict(under=passband(out, 160, 4200))


PLAYERS = dict(train=train, iron_by=iron_by, bell=bell, far_horn=far_horn, night=night, rails_hum=rails_hum, under=under)
