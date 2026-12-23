"""The barn: a door on a rail, the switch, the pump and eight machines (paperband/world/milking.py). And the morning.

Each machine is switched on by hand, one stall at a time, walking away from you; at the end they go off in the other order, coming back."""
import numpy as np

from paperband.world import milking
from paperband.world.field import found, path
from paperband import SR
from paperband.sound import band, bell, both, fx, put, room, shelf, silence, trim
from .score import ROW, SCORE as s

S = s.S
BEAT = lambda bar, q=0.0: 4 * bar + q
KNOCKS, WOOD = (.095, .43, .775, 1.11), 1.43


# somebody opens the pump up while the machines come back on: from the C it has hummed all night to a G, and it stays there through "Go to bed. No."
REV = [(s.at(S("rise")), 0), (s.at(S("rise") + 4), 2.2), (s.at(S("bed")), 7), (s.at(S("c3")) - .02, 7), (s.at(S("c3")) + .5, 0)] if "rise" in s.form else None


def door():
    """The big door on its rail, thrown from inside: it rolls, and it stops against its post on the first beat."""
    out, want = silence(s.N), s.at(0, 0)
    y = milking._speed(found("garage", 1.12, 3.6).mean(1), .86)
    y = fx(band(both(y), 45, 5200), bell(130, 4, .7), shelf(2600, -6))
    u = np.arange(len(y)) / SR
    y *= (np.interp(u, [0, .06, want - .5, want - .02, want + .05, want + .9], [0, .5, .8, 1.15, .4, 0]) / (np.abs(y).max() + 1e-9))[:, None]
    put(out, y.astype("f") * .8, 0)
    n = round(.5 * SR)
    t = np.arange(n) / SR
    post = np.sin(2 * np.pi * np.cumsum(58 + 70 * np.exp(-t / .012)) / SR) * np.exp(-t / .09)
    k = band(found("knocks", WOOD, .5), 40, 1600)
    k = k / (np.abs(k).max() + 1e-9)
    k[: min(n, len(k))] += (.9 * post[: min(n, len(k)), None]).astype("f")
    put(out, trim(k, .0005, .05) * .8, want - .004)
    return out + .7 * room(out, 2.2, 1.3, 3200)


LATCHES = (.62, 4.06, 4.885, 6.295, 6.8, 7.145, 9.06, 12.635, 14.295, 17.16, 22.775, 24.22, 24.595, 27.43, 27.725, 28.515)  # iron latches on a wooden case, thrown one after the other
HOW = dict(air=.6, bar=0, iron=1.0, tone=.6, body=.4, dry=1.0, sung=.7)


LOCK, PACE = 12, (2.0, 2.52, 1.78, 2.86, 2.24, 1.62, 2.66, 2.0)  # beats
ON = [0, .9, 1.7, 2.9, 4.3, 6.1, 8.2, LOCK]


def stalls():
    """Three are going before you have looked round, each at its own steady speed, none of them in step and none of them hurrying; the eighth is switched on, there is a breath, and all of them lock. Off again so that she can hear what is being hummed; on again behind the two of them."""
    on, low = ON, [m - 12 for m in ROW]
    play = lambda a, z, seed, **k: milking.stalls(s, low, a, z, path("latches"), LATCHES, seed, each=2, lean={0: -2, 1: -.5, 3: 1.5, 6: 1.5}, far=.8, **HOW, **k)
    held = np.interp(np.arange(s.N) / SR, [s.at(0, LOCK) - .2, s.at(0, LOCK) - .05], [.7, 1]).astype("f")[:, None]  # out of step they are only a noise in a room
    end = S("off") if "off" in s.form else s.total
    last = [BEAT(end + 3, 2), BEAT(end + 3), BEAT(end + 2, 2), BEAT(end + 2), BEAT(end + 1, 2), BEAT(end + 1), BEAT(end, 2), BEAT(end)]
    if "ask" not in s.form:
        return play(on, last, 3, free=(LOCK, PACE)) * held
    quiet, again = BEAT(S("ask"), 0), BEAT(S("rise"))
    return play(on, [quiet + (7 - j) + 1 for j in range(8)], 3, free=(LOCK, PACE)) * held + play([again + 2 * j for j in range(8)], last, 4)


def hurry():
    """The roll before the last chorus is one of the valves worked by hand: on the beat, then twice, then four times, and climbing."""
    if "rise" not in s.form:
        return silence(s.N)
    b, rows = S("rise"), []
    for bar in range(3, 8):
        n = (0, 0, 0, 4, 4, 8, 8, 16)[bar]
        for k in range(n):
            u = (bar - 3 + k / n) / 5
            rows.append((s.at(b + bar, 4 * k / n), 55 + round(12 * u), .35 + .65 * u - (.12 if k % 2 else 0)))
    return milking.hurry(s, rows, path("latches"), LATCHES[:6], **HOW)


def pump():
    """It starts with the switch and it stops in the last bars, and what it does to the ear when it stops is the point of it."""
    cut = s.at(S("off") + 4, 2) if "off" in s.form else s.N / SR - 1
    return milking.pump(s, path("fridge"), s.at(0, 0), cut, note=36, up=2.0, down=2.6, rev=REV)


def morning():
    """What answers is how quiet it is. The same door that was shut at the start, because she was letting the dark in, is rolled open from the far end of the row, by somebody in no hurry; it never gets to
    its post. A long way off, over the yard, the first blackbird of the day, and the song stops while the door is still open."""
    out = silence(s.N)
    if "off" not in s.form:
        return out
    b = S("off")
    a, bird = s.at(b + 5), s.at(b + 6, .5)
    roll = milking._speed(found("garage", 1.3, 3.0).mean(1), .72)
    roll = fx(band(both(roll), 60, 2400), bell(130, 3, .7))
    u = np.arange(len(roll)) / SR
    roll *= (np.interp(u, [0, .5, 1.6, 2.6, u[-1]], [0, .55, 1, .6, 0]) / (np.abs(roll).max() + 1e-9))[:, None]
    put(out, roll.astype("f") * .17, a)
    out = .5 * out + .9 * room(out, 2.4, 1.6, 2200)
    song = band(found("blackbird", 3.2, 2.85), 1450, 6500)
    song = trim(song / (np.abs(song).max() + 1e-9), .05, .3)
    yard = silence(s.N)
    put(yard, song * .06, bird, 0, .3)
    return out + .5 * yard + .8 * room(yard, 2.6, 1.2, 5200)


PLAYERS = dict(hurry=hurry, morning=morning, door=door, stalls=stalls, pump=pump)
