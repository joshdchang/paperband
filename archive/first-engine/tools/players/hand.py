"""A guitarist's hand, learned from other guitarists.

    hand = Hand.load()
    played = hand.perform(strokes, rng)

A planned stroke says when, which way, and over which strings. What comes back
is when each string really sounds, how hard it was struck, and which strings
the stroke missed. The whole passage is drawn at once, because a real stroke
depends on the ones around it: the hand drifts and returns within a couple of
beats, and leans the same way when the same bar of the riff comes round again.

Every number is in hand.json, written by tools/players/fit.py. Units are
milliseconds and decibels.
"""

from dataclasses import dataclass
from pathlib import Path
import json
import numpy as np

PATH = Path(__file__).with_name("hand.json")
# How loud tools/ice/maple_voice plays a string at each force, dB, measured on
# its own renders. It climbs faster above 1, where the winding starts to buzz.
VOICE = np.array([0.08, 0.12, 0.2, 0.3, 0.45, 0.65, 0.9, 1.2, 1.6, 2.2]), np.array([-52.4, -48.4, -43.4, -39.4, -35.4, -31.7, -28.4, -25.4, -22.1, -17.5])
# Force of an ordinary downstroke string when the chart asks for full pressure.
# GuitarSet has no absolute force, so this places its players on the voice's
# scale. A real string has the same shape of attack loud or soft: its peak is
# 9.3 to 9.7 dB over its first 93 ms. The voice agrees up to a force of 0.7,
# and is 2.5 dB too sharp by 1.2. At 0.2 the hardest strokes stay below that.
# 0.2 kept every note under the sharp region but left the touch so light that pick
# and finger noise outweighed the string: the owner heard it as scratchy and less
# resonant. 0.32 with noise that scales with touch (sketch engine) measures within
# 1 dB of the earlier guitar's presence and air.
ORDINARY = 0.32


@dataclass(frozen=True)
class Planned:
    time: float  # seconds
    slot: float  # place in the bar, in beats
    bar: int
    kind: str  # "down", "up" or "pluck"
    strings: tuple  # low to high. For a strum, everything the chord offers
    riff: str = ""  # strokes repeat themselves within the same riff
    whole: bool = False  # the score asks for every string


@dataclass(frozen=True)
class Struck:
    string: int
    time: float
    level: float  # dB against an ordinary string of an ordinary downstroke


def place(slot):
    if slot % 1:
        # Sixteenths between the eighths are "late". Halves and thirds are "off".
        return "late" if abs(slot * 4 % 2 - 1) < 1e-6 else "off"
    return "one" if slot == 0 else "beat"


def scatter(quantiles, n, rng):
    """Draw from a measured spread, which keeps its real shape and its ends."""
    return np.interp(rng.random(n), np.linspace(0, 1, len(quantiles)), quantiles)


def covariance(part, time, slot, bar, kind, riff):
    """How alike two strokes are, apart from what is new in each of them."""
    time, slot, bar = (np.asarray(v, float) for v in (time, slot, bar))
    far = np.abs(time[:, None] - time[None])
    kind = np.unique(kind, return_inverse=True)[1]
    riff = np.unique(riff, return_inverse=True)[1]
    same = (np.abs(slot[:, None] - slot[None]) < 1e-6) & (kind[:, None] == kind[None]) & (riff[:, None] == riff[None])
    pair = same & ((bar[:, None] - bar[None]) % 2 == 0)
    return part["drift"] ** 2 * np.exp(-far / part["back"]) + part["bar"] ** 2 * same + part["pair"] ** 2 * pair


def loudness(force):
    """What the string voice gives for a force. Straight lines beyond the ends."""
    x, y = np.log(VOICE[0]), VOICE[1]
    f = np.log(force)
    ends = [y[0] + (f - x[0]) * (y[1] - y[0]) / (x[1] - x[0]), y[-1] + (f - x[-1]) * (y[-1] - y[-2]) / (x[-1] - x[-2])]
    return np.where(f < x[0], ends[0], np.where(f > x[-1], ends[1], np.interp(f, x, y)))


def force(level, press):
    """The force that makes the string voice this much louder than ordinary."""
    x, y = np.log(VOICE[0]), VOICE[1]
    d = loudness(press**0.8 * ORDINARY) + level
    if d < y[0]:
        return float(np.exp(x[0] + (d - y[0]) * (x[1] - x[0]) / (y[1] - y[0])))
    if d > y[-1]:
        return float(np.exp(x[-1] + (d - y[-1]) * (x[-1] - x[-2]) / (y[-1] - y[-2])))
    return float(np.exp(np.interp(d, y, x)))


class Hand:
    def __init__(self, data):
        self.d = data

    @classmethod
    def load(cls, path=PATH):
        return cls(json.loads(Path(path).read_text()))

    def _draw(self, name, plan, rng):
        part = self.d[name]
        k = covariance(part, [p.time for p in plan], [p.slot for p in plan], [p.bar for p in plan], [p.kind for p in plan], [p.riff for p in plan])
        k += np.eye(len(plan)) * part["new"] ** 2
        x = np.linalg.cholesky(k + 1e-9 * np.eye(len(plan))) @ rng.standard_normal(len(plan))
        # The takes were measured about their own averages, so this one is too.
        return x - x.mean()

    def _catch(self, p, u, rng):
        n = len(p.strings)
        table = self.d["catch"][p.kind].get(place(p.slot)) or self.d["catch"][p.kind]["off"]
        if p.whole or n < 4:
            return p.strings
        low, high, share = np.array(table[str(n)]).T
        i = min(int(np.searchsorted(np.cumsum(share), u * share.sum())), len(share) - 1)
        a, b = int(low[i]), n - int(high[i])
        inside = rng.random(n) >= self.d["catch"][p.kind]["inside"]
        return tuple(s for j, s in enumerate(p.strings) if j in (a, b - 1) or a < j < b - 1 and inside[j])

    def perform(self, plan, rng):
        """One list of Struck strings for every planned stroke, in order."""
        if not plan:
            return []
        lean = self._draw("lean", plan, rng)
        push = self._draw("push", plan, rng)
        pace = self._draw("pace", plan, rng) + rng.normal(0, self.d["pace"]["take"])
        # The stroke levels of real takes have a longer tail on the quiet side.
        shape = np.array(self.d["push"]["shape"])
        size = np.sqrt(sum(self.d["push"][k] ** 2 for k in ("new", "drift", "bar", "pair")))
        push = size * np.interp(push / size, shape[:, 0], shape[:, 1])
        aim = {}
        out = []
        for p, dt, db, slow in zip(plan, lean, push, pace):
            # The edge of a repeated stroke usually falls on the same strings.
            key = (p.riff, p.kind, p.slot, len(p.strings))
            if key not in aim or rng.random() >= self.d["catch"]["keep"]:
                aim[key] = rng.random()
            strum = p.kind != "pluck"
            strings = self._catch(p, aim[key], rng) if strum else tuple(p.strings)
            where = place(p.slot)
            centre = p.time * 1e3 + dt + self.d["lean"]["mean"][p.kind][where]
            loud = db + self.d["push"]["mean"][p.kind][where]
            k = np.array(strings, float)
            if len(k) == 1:
                at = np.zeros(1)
            elif len(k) == 2 and not strum:
                q = self.d["pinch"]["near" if k[1] - k[0] == 1 else "wide"]
                at = np.array([-0.5, 0.5]) * scatter(q, 1, rng)
            else:
                m = self.d["pace"]
                kind = p.kind if strum else "down"
                gap = np.exp(m["mean"][kind] + m["wide"] * (np.ptp(k) - 3) + m["loud"] * db + slow)
                x = (k - k[0]) / np.ptp(k)
                if kind == "up":
                    # A return stroke leaves the top strings slowly and speeds up.
                    x = 1 - x
                    x = x + m["rush"] * x * (1 - x)
                at = gap * np.ptp(k) * (x - x.mean()) + scatter(m["own"], len(k), rng)
            tilt = np.array([self.d["string"][p.kind][s] for s in strings])
            # A hard stroke catches its strings evenly, a soft one does not.
            own = scatter(self.d["string"]["own"], len(k), rng)
            if strum:
                own = own * self.d["push"]["loose"] * np.exp(self.d["push"]["even"] * db)
            out.append([Struck(s, float((centre + a) / 1e3), float(loud + e)) for s, a, e in zip(strings, at, tilt + own)])
        return out
