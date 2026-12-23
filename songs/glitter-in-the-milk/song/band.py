"""Who the players are and how each of them sits. What they play is on the page, song.txt, except two that the page can't say: a steel bar, which is never on a note for long, and a sequencer.

World A is a steel, two picked acoustics and a strummed one. World B is a kick, a bass between the kicks, and a synth that plays exactly the notes the milking machines are knocking (ROW), at first so
shut that you only hear the machines ring a little longer. It takes the whole song to open."""
import numpy as np

from soundings.instruments import synth
from soundings import ensemble as p
from soundings.instruments.guitar import pedalsteel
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


def call(bar, hard=1.0, answer=True, up=0, lean=False):
    """The refrain on a pedal steel. Three strings under one bar: picked together a little under the note, and then one of them is pulled up while the others stay. The bar line is always there first.
    lean: it only leans into the note, from the one next door; the whole pull is kept for when there is a floor to jump on."""
    a, b, c = (71, 72, 69) if lean else (69, 69, 67)
    out = grip(bar - 1, 3.0, [[(0, 67), (.5, 69)]], 1.0, .6 * hard)
    out += grip(bar, 0.0, [[(0, 57)], [(0, 64)], [(0, a), (.6, 72)]], 3.0, .85 * hard)
    out += grip(bar, 3.0, [[(0, 67), (.5, 69)]], 1.0, .6 * hard)
    out += grip(bar + 1, 0.0, [[(0, 57), (.8, 60)], [(0, 65)], [(0, b), (.8, 74)]], 4.0, .95 * hard)
    if answer:
        out += grip(bar + 2, .5, [[(0, 67)], [(0, 74), (.7, 76)]], 1.5, .8 * hard) + grip(bar + 2, 2.0, [[(0, 65), (.6, 64)], [(0, 74), (.6, 72)]], 1.5, .7 * hard)
        out += grip(bar + 2, 3.5, [[(0, 62)], [(0, 69), (.7, 67)]], 1.4, .7 * hard) + grip(bar + 3, 1.0, [[(0, 55)], [(0, 60), (1, 62)], [(0, c), (1.0, 71)]], 2.9, .8 * hard)
    return [(k, b, q, [(u, m + up) for u, m in path], d, v) for k, b, q, path, d, v in out]


def grip(bar, beat, paths, beats, hard):
    """One hand picks up to three strings, lowest first, and the tune, on top, far harder than what is under it (picked alike, the chord buried the bends): [(string, bar, beat, path, beats, how hard)]."""
    top = 3 - len(paths)  # the tune is always the same string
    return [(k + top, bar, beat + .022 * k, path, beats - .022 * k, hard * (1 if k == len(paths) - 1 else .56)) for k, path in enumerate(paths)]


def asks(bar, hard=.9):
    """was it LOUD, and nothing after it."""
    return grip(bar - 1, 3.0, [[(0, 67), (.5, 69)]], 1.0, .6 * hard) + grip(bar, 0.0, [[(0, 57)], [(0, 64)], [(0, 69), (.7, 72)]], 3.7, hard)


def fill(bar, beat, low, high, beats=1.8, hard=.55):
    """Two strings in the hole she leaves, sixths and thirds the way players have them: picked, slid, and let go before she comes back."""
    n = len(low)
    each = beats / n
    out = []
    for j, (a, b) in enumerate(zip(low, high)):
        path = lambda x: [(0, x[0]), (.16, x[1])] if isinstance(x, tuple) else [(0, x)]
        out += grip(bar, beat + j * each, [path(a), path(b)], each * (.96 if j < n - 1 else 1.25), hard * (.85 + .15 * (j == n - 1)))
    return out


def fills():
    """Where she stops, it answers. Never under a word."""
    r = []
    if "v1" in s.form:
        b = S("v1")
        r += fill(b + 1, 0.25, [(62, 64), 67], [(71, 72), 76], 1.5) + fill(b + 3, .25, [(65, 64), 60], [(74, 72), 69], 1.5, .5) + fill(b + 4, 2.75, [(64, 62), 60, (57, 60)], [(72, 71), 69, (67, 69)], 1.5, .5) + fill(b + 7, .75, [59, (60, 62)], [67, (69, 71)], 2.2, .6)
    if "pre1" in s.form:
        b = S("pre1")
        r += fill(b + 1, 1.75, [(62, 64), 60], [(71, 72), 67], 1.4, .45) + fill(b + 3, .5, [62, (65, 67)], [71, (74, 76)], 2.0, .65)
    for k in ("c1", "c2", "c3"):
        if k in s.form:
            b, v = S(k), .75 if k == "c3" else .6
            r += fill(b + 1, 2.25, [(65, 69), 65], [(74, 77), 72], 2.0, v) + fill(b + 7, 1.75, [(65, 67), 62], [(74, 76), 71], 1.6, v)
    if "v2" in s.form:
        b = S("v2")
        r += fill(b + 1, .25, [(65, 64), 60], [(74, 72), 69], 1.5) + fill(b + 3, .5, [60, (62, 64), 67], [69, (71, 72), 76], 2.6, .55)
    if "pre2" in s.form:
        b = S("pre2")
        r += fill(b + 1, .5, [(62, 64), 60], [(71, 72), 67], 1.8, .5) + fill(b + 3, .75, [62, (65, 67)], [71, (74, 76)], 1.9, .65)
    return r


def over(b, hard=1.0):
    """The second singer: the floor's tune is under it, and it leans a third above, and at the end goes where the tune can't."""
    r = grip(b - 1, 3.0, [[(0, 64), (.4, 67)], [(0, 71), (.4, 72)]], 1.0, .7 * hard) + grip(b, 0, [[(0, 67), (.35, 69)], [(0, 74), (.35, 76)]], 2.9, hard) + grip(b, 3, [[(0, 69)], [(0, 76)]], .9, .7 * hard)
    r += grip(b + 1, 0, [[(0, 65), (.4, 69)], [(0, 74), (.4, 77)]], 2.4, hard) + grip(b + 1, 2.5, [[(0, 69), (.25, 72)], [(0, 77), (.25, 79)]], 1.4, .75 * hard)
    r += grip(b + 2, 0, [[(0, 72)], [(0, 79)]], 1.9, .85 * hard) + grip(b + 2, 2, [[(0, 67)], [(0, 76)]], 1.4, .8 * hard) + grip(b + 2, 3.5, [[(0, 65), (.3, 67)], [(0, 74), (.3, 76)]], .5, .7 * hard)
    return r + grip(b + 3, 0, [[(0, 67), (.4, 65)], [(0, 76), (.4, 74)]], 1.9, .9 * hard) + grip(b + 3, 2, [[(0, 62), (.5, 67)], [(0, 71), (.5, 76)]], 1.8, .85 * hard)


def steel():
    """It has the tune before she does, because it is what the one who came in was humming. In the first chorus it asks the question she leaves out. In the last bars it asks once more, for her."""
    form, r = s.form, fills()
    if "lean" in form:
        r += call(S("lean"), lean=True)
    if "floor" in form:
        r += call(S("floor"), .95, lean=True)
    if "c1" in form:
        r += asks(S("c1") + 5)
    if "go" in form:
        r += call(S("go"), 1.0)
    if "ask" in form:  # she asks what they finished on, and it only offers the first two notes
        r += grip(S("ask") + 3, 1.0, [[(0, 55)], [(0, 62)], [(0, 67), (.6, 69)]], 2.8, .4)
    if "open" in form:
        b = S("open")
        r += call(b, .9, lean=True)[:-3] + grip(b + 3, 0.5, [[(0, 55)], [(0, 60), (.9, 62)], [(0, 67), (.9, 71)]], 2.6, .6)
        r += grip(b + 5, 2.0, [[(0, 60)], [(0, 64)], [(0, 72), (.6, 76)]], 2.0, .65) + grip(b + 6, 1.0, [[(0, 56), (.8, 60)], [(0, 65)], [(0, 76), (.9, 80)]], 2.9, .75)
        r += grip(b + 7, 0.0, [[(0, 60)], [(0, 65), (.8, 64)], [(0, 80), (.8, 79)]], 4.0, .7)
    if "rise" in form:
        b = S("rise")
        r += grip(b + 4, 0.0, [[(0, 57)], [(0, 64)], [(0, 69), (1.2, 72)]], 7.0, .5) + grip(b + 6, 0.0, [[(0, 55), (2, 59)], [(0, 62)], [(0, 71), (2.0, 74)]], 7.6, .8)
    if "c3" in form:
        r += asks(S("c3") + 5, 1.0)
    if "sky" in form:
        b = S("sky")
        r += call(b, 1.0) + over(b + 4)
    if "off" in form:
        b = S("off")
        r += grip(b + 1, 2.0, [[(0, 55)], [(0, 60)], [(0, 76), (.7, 74)]], 1.9, .5) + grip(b + 2, 0, [[(0, 57)], [(0, 64)], [(0, 74), (.7, 72)]], 2.4, .5) + grip(b + 2, 2.5, [[(0, 55)], [(0, 60)], [(0, 69), (.7, 67)]], 4.0, .45)
        r += grip(b + 3, 3.0, [[(0, 67)]], .48, .35) + grip(b + 3, 3.5, [[(0, 69)]], .48, .38) + grip(b + 4, 0, [[(0, 57)], [(0, 65)], [(0, 71), (.5, 72)]], 5.0, .5)
    strings = [[(s.at(b, q), [(s.long(b, q, u) if u else 0, m) for u, m in path], s.long(b, q, d), min(1, v)) for k, b, q, path, d, v in r if k == n] for n in range(3)]
    return p.side(pedalsteel.play(s.N, strings, 5, **HANDS), .1)


HANDS = dict(slow=.23, bright=1.25, grow=.12, hide=.5, hold=8, click=2.2, rock=.16, wet=.6)  # the pick is what says steel once a band is round it; held level it is a reed


def between():
    """The bass that is only ever where the kick isn't."""
    play = page.bass("bass", 36)
    notes = [(s.at(b, q), m, s.long(b, q, d) * 1.05, v) for b in range(s.total) for q, m, d, v in play(b)]
    return instruments.play("synth", notes, s.N / SR, patch="offbeat", who="between", knob=opened(.32, .55))


def opened(a, z):
    """One hand on one filter, all song: (seconds, 0-1)."""
    n = s.N / SR
    if "c3" not in s.form:
        return [(0, a), (n, z)]
    t = lambda k: s.at(S(k))
    m = a + .45 * (z - a)
    return [(0, a), (t("ask"), m), (t("rise"), a * .6), (t("rise") + .5 * (t("bed") - t("rise")), m), (t("bed") - .05, min(1, z + .12)), (t("bed") + .3, a), (t("c3") - .02, a), (t("c3") + .02, z), (n, z)]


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


def pad():
    """A held chord that only opens where the loud machines are: 3, 3, 2. It is the floor remembered, so it is hardly there until the last choruses."""
    notes = []
    for b in range(s.total):
        if s.section(b) in (("c4", 6), ("c4", 7)):  # what is left before the switch-off is the machines' own figure
            continue
        if s.section(b)[0] in ("floor", "c1", "go", "c2", "rise", "c3", "sky", "c4"):
            low, tones = s.chord(b)
            notes += [(s.at(b), m + 12 * (m < 60), s.long(b, 0, 4) * .985, .62) for m in tones]
    y = instruments.play("synth", notes, s.N / SR, patch="glitter", who="pad", knob=opened(.2, .72), gate=synth.steps(s, "7-.8-.6.8-.7-.6."))
    return y


def saws():
    """Hands up: whole chords, wide, from the bottom of the piano to the top, leaning back from every kick. They are nowhere in the song until the last word of the breakdown."""
    notes = []
    for b in range(s.total):
        k, i = s.section(b)
        if k in ("c3", "sky", "c4") and not (k == "c4" and i > 5):
            low, tones = s.chord(b)
            up = sorted({m + 12 * o for m in tones for o in (0, 1)})
            notes += [(s.at(b), low + 12, s.long(b, 0, 4) * .99, .7), (s.at(b), low + 19, s.long(b, 0, 4) * .99, .6)] + [(s.at(b), m, s.long(b, 0, 4) * .99, .85) for m in up if m < 82]
    y = instruments.play("synth", notes, s.N / SR, patch="glitter", who="saws", knob=[(0, .62)], voices=12)
    return synth.breathe(y, [s.at(e.bar, e.beat) for e in page.events("kick") if int(e.what) > 8], 13, .27)


def sparks():
    """Glitter: the machines' three loud notes, two octaves up and thrown from side to side. A few in the second chorus, all of it at the end."""
    notes = []
    for b in range(s.total):
        k, i = s.section(b)
        if k in ("c1", "c2", "c3", "sky", "c4") and not (k == "c4" and i > 5):
            up = [m + 24 for m in s.chord(b)[1]]
            for j, q in enumerate((0, 3, 6, 8, 11, 14)):
                notes.append((s.at(b, q / 4), up[(0, 2, 1, 3, 2, 1)[j]], s.long(b, 0, .3), .8 if q in (0, 6, 14) else .6))
    y = instruments.play("synth", notes, s.N / SR, patch="pluck", who="sparks", knob=[(0, .8)], low=700)
    return .7 * y + synth.echo(y, s.long(0, 0, .75), again=.5, level=-4, dark=9000, low=900)


def beam():
    """The same tune as the steel, on the thing that plays it in the room they came from. Only where nobody sings."""
    rows = []
    for b, k in [(S("go"), 1)] * ("go" in s.form) + [(S("sky"), 1), (S("sky") + 4, 1)] * ("sky" in s.form):
        if k:
            rows += [(b - 1, 3, 67, .5), (b - 1, 3.5, 69, .5), (b, 0, 72, 3), (b, 3, 67, .5), (b, 3.5, 69, .5), (b + 1, 0, 74, 3.6), (b + 2, .5, 76, 1.5), (b + 2, 2, 72, 1.5), (b + 2, 3.5, 69, .5), (b + 3, 0, 71, 2.4)]
    return instruments.play("synth", [(s.at(b, q), m - 12 * (b < S("ask") if "ask" in s.form else 0), s.long(b, q, d) * 1.01, .8) for b, q, m, d in rows], s.N / SR, patch="beam", who="beam", knob=opened(.3, .7))


def twelve():
    """In the breakdown somebody else picks too, across the barn, on twelve strings."""
    return p.pick(s, SHAPE, page.pick("twelve", LOW), CAPO, 9, "twelve", body="twelve")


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
    if "c3" in s.form:  # the once: the first one goes down through the floor
        t = np.arange(round(1.1 * SR)) / SR
        drop = np.sin(2 * np.pi * np.cumsum(33 + 45 * np.exp(-t / .16)) / SR) * np.exp(-t / .38) * np.clip(t / .004, 0, 1) * np.clip((1.1 - t) / .2, 0, 1)
        put(out, both(np.tanh(1.3 * drop).astype("f")) * .3, s.at(S("c3")))
    return out


PLAYERS = dict(fingers=fingers, strum=strum, steel=steel, between=between, row=row, drums=drums, thump=thump, pad=pad, saws=saws, sparks=sparks, beam=beam, twelve=twelve)
