"""Who the players are and how each of them sits. What they play is on the page, song.txt, except two that the page can't say: a steel bar, which is never on a note for long, and a sequencer.

World A is a steel, two picked acoustics and a strummed one. World B is a kick, a bass between the kicks, and a synth that plays exactly the notes the milking machines are knocking (ROW), at first so
shut that you only hear the machines ring a little longer. It takes the whole song to open."""
import numpy as np

from soundings.instruments import synth
from soundings import ensemble as p
from soundings import SR, instruments
from soundings.sound import both, put, silence
from .score import ROW, SCORE as s, SHEET as page

CAPO = 5  # shapes in G, the way a country player would reach for C
SHAPE = {"C": "320033", "C/E": "x20033", "Am": "022033", "F": "x32033", "G": "xx0232", "Dm": "x02010", "Gsus": "xx0233", "Fm": "x31013", "Fmaj9": "x32030"}
LOW = {"C": "6", "Am": "6", "G": "4", "Gsus": "4"}
S = s.S


def fingers():
    """The flat-picked acoustic, close: the only thing here that isn't switched on."""
    lines = [(r[0][0], r[-1][0] + r[-1][2] - r[0][0], .8) for _, r in page.tune]
    return p.pick(s, SHAPE, page.pick("fingers", LOW), CAPO, 4, "fingers", body="measured", hears=lines, sway=.03)


def strum():
    return p.strum(s, SHAPE, page.strum("strum"), CAPO, body="wood")


def call(bar, hard=1.0, up=0, answer=True):
    """The refrain on a steel: picked on the note below, and the bar is late getting there. A second string stays where it is while the first one moves."""
    v = lambda x: min(1, x * hard)
    top = [(bar - 1, 3.0, [(0, 67), (.75, 69)], 1.0, v(.55)), (bar, 0.0, [(0, 69), (1.0, 72)], 3.0, v(.85)),
           (bar, 3.0, [(0, 67), (.75, 69)], 1.0, v(.6)), (bar + 1, 0.0, [(0, 69), (1.2, 74)], 3.6, v(.95))]
    low = [(bar, .04, [(0, 64)], 2.9, v(.45)), (bar + 1, .04, [(0, 65)], 3.4, v(.5))]
    if answer:
        top += [(bar + 2, .5, [(0, 74), (.7, 76)], 1.4, v(.8)), (bar + 2, 1.95, [(0, 74), (.8, 72)], 1.2, v(.7)), (bar + 2, 3.2, [(0, 72), (.75, 69)], 1.6, v(.7)), (bar + 3, .9, [(0, 67), (1.1, 71)], 2.9, v(.8))]
        low += [(bar + 2, .54, [(0, 67)], 2.3, v(.4)), (bar + 3, .94, [(0, 62)], 2.8, v(.45))]
    move = lambda rows: [(b, q, [(u, m + up) for u, m in path], d, h) for b, q, path, d, h in rows]
    return move(top), move(low)


def steel():
    """It has the tune before she does, because it is what the one who came in was humming. In the first chorus it asks the question she leaves out. In the last bars it starts to, and lets go."""
    top, low = [], []

    def add(rows, only=9):
        top.extend(rows[0][:only])
        low.extend(rows[1])
    add(call(S("lean")))
    add(call(S("floor"), .9))
    if "c1" in s.form:
        add(asks(S("c1") + 5))
    if "off" in s.form:
        b = S("off")
        add(([(b + 1, 2.0, [(0, 67), (.9, 69)], 2.2, .55), (b + 2, .2, [(0, 69), (1.6, 72)], 5.5, .6)], [(b + 2, .3, [(0, 64)], 5.2, .35)]))
    return p.steel(s, top, low, pan=.12, far=.6)


def asks(bar, hard=.9):
    """was it LOUD, and nothing after it: the bar comes up to the note from a fourth below."""
    return [(bar - 1, 3.0, [(0, 67), (.75, 69)], 1.0, .6 * hard), (bar, 0.0, [(0, 69), (1.1, 72)], 3.6, hard)], [(bar, .04, [(0, 64)], 3.4, .5 * hard)]


def between():
    """The bass that is only ever where the kick isn't."""
    play = page.bass("bass", 36)
    notes = [(s.at(b, q), m, s.long(b, q, d) * 1.05, v) for b in range(s.total) for q, m, d, v in play(b)]
    return instruments.play("synth", notes, s.N / SR, patch="offbeat", who="between", knob=opened(.32, .55))


def opened(a, z):
    """One hand on one filter, all song: (seconds, 0-1)."""
    n = s.N / SR
    return [(0, a), (n * .45, a + .5 * (z - a)), (n * .85, z), (n, z)]


def row():
    """The sequencer: the machines' own notes, on the machines' own sixteenths."""
    first, last = s.at(S("lean")), s.at(S("off")) if "off" in s.form else s.N / SR
    notes = []
    for bar in range(s.total):
        for k in range(16):
            t = s.at(bar, k / 4)
            if first <= t < last:
                notes.append((t, ROW[k % 8], s.long(bar, k / 4, .22), (.8, .5, .6, .85, .5, .6, .75, .55)[k % 8]))
    y = instruments.play("synth", notes, s.N / SR, patch="pluck", who="row", knob=opened(.12, .8))
    return y + synth.echo(y, s.long(0, 0, .75), again=.4, level=-9)


def drums():
    """One kick, one clap. The hats are the machines."""
    return p.drums(s, page.drums(), kit="live", loose=.15, ghosts=0)


def thump():
    """What is under the kick: a tone that falls from a knock to a low C sharp in a tenth of a second and gets out of the way of the bass."""
    out = silence(s.N)
    n = round(.24 * SR)
    t = np.arange(n) / SR
    f = 48 + 120 * np.exp(-t / .022) + 700 * np.exp(-t / .0035)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-np.maximum(0, t - .05) / .06) * np.clip((.24 - t) / .05, 0, 1)
    y = both(np.tanh(1.6 * y).astype("f"))
    for e in page.events("kick"):
        put(out, y * (int(e.what) / 9) ** 1.3 * .35, s.at(e.bar, e.beat) - .001)
    return out


PLAYERS = dict(fingers=fingers, strum=strum, steel=steel, between=between, row=row, drums=drums, thump=thump)
