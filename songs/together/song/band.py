"""Who is in which room, and how each of them sits. What they play is on the page, song.txt. The number after a name is the midi note that 1 is for that player."""
import numpy as np

from soundings.instruments.grooves import shaped
from soundings import ensemble as p
from soundings.instruments.guitar import arm, driven
from soundings import SR, instruments
from soundings.sound import room
from soundings.voice import people
from .score import SCORE as s, SHEET as page

T = s.N / SR
SHAPE = {"D": "xx0232", "Bm": "x24432", "G": "320033", "A": "x02220", "Em": "022000", "F#m": "244222"}
UNDER = {69: 66, 71: 67, 73: 69, 74: 71, 76: 73, 78: 74, 79: 76, 81: 78, 83: 79, 86: 81, 88: 85}


def sec(rows, up=0):
    return [(s.at(b, q), m + up, s.long(b, q, d), v) for b, q, m, d, v in rows]


def of(*names):
    """The bars of these sections."""
    return {b for k in names for b in range(s.S(k), s.S(k) + s.form[k][1])}


def piano():
    big = of("c1", "c2", "c3")
    hers = page.notes("piano", 74, .6)
    chord = [(b, q, m, d, .8 * v) for b, q, _, d, v in hers if b in big for m in s.chord(b)[1][1:]]  # in the choruses she is a rhythm
    return instruments.play("piano_felt", sec(hers + chord + page.notes("left", 50, .5)), T, 3)


def harp():
    far = of("open", "spin", "home") | {b for b in of("v1") if b < s.S("v1", 4)} | {s.S("c3", 8), s.S("c3", 9)}  # behind a wall he can be up there; in the room that is a whistle, and he plays the low end
    return instruments.play("harmonica", sec([(b, q, m - 12 * (b not in far), d, v) for b, q, m, d, v in page.notes("harp", 74, .7)]), T, 4)


def squeeze():
    top = page.notes("squeeze", 74, .7)
    two = [(b, q, UNDER[m], d, .8 * v) for b, q, m, d, v in top if b in of("c2", "c3", "home") and m in UNDER]
    rows = [(b, q, m - 12, d, v) for b, q, m, d, v in top + two] + [(b, q, m, d, .5 * v) for b, q, m, d, v in top if m <= 81]  # both sets of reeds, an octave apart, as far up as the box goes
    return instruments.play("accordion", sec(rows), T, 5)


def reeds():
    held = [(b, 0, m, 3.95, .6) for k in ("lift1", "lift2") for b in sorted(of(k)) for m in s.chord(b)[1][:3]]
    held = [(b, q, m, 2.9 if b + 1 in (s.S("c1"), s.S("c2")) else d, v) for b, q, m, d, v in held]
    way = [(0, .3)] + [x for k in ("lift1", "lift2") for x in ((s.at(s.S(k)), .35), (s.at(s.S(k) + s.form[k][1] - 1, 2), 1), (s.at(s.S(k) + s.form[k][1]), .4))] + [(s.at(s.S("alone", 2)), .2), (s.at(s.S("alone", 7)), .6), (s.at(s.S("spin", 1)), .5), (s.at(s.S("hum")), .1)]
    return instruments.play("harmonium", sec(held + [(s.S("spin"), 0, m, 7.5, .5) for m in (57, 64)] + page.notes("reeds", 62, .5)), T, 2, bellows=sorted(way))


def horns():
    low = page.notes("horns", 62, .7)
    more = [(b, q, m, d, .85 * v) for b, q, n, d, v in low if b in of("c1", "c2", "c3", "lift2", "home") for m in sorted((x - 12 * (x > n) for x in s.chord(b)[1][:3] if (x - n) % 12), reverse=True)[:2]]
    # Which recorded breath each note gets depends on every note they play, so a change in a chorus used to play the verse anew, once 4 dB brighter and "blatting". The verse is its own performance now, the darkest of ten.
    verse, rows = of("v2"), low + more
    return instruments.play("horns", sec([r for r in rows if r[0] in verse]), T, 1, apart=1.6) + instruments.play("horns", sec([r for r in rows if r[0] not in verse]), T, 6, apart=1.6)


def glow():
    return instruments.play("tape_strings", sec(page.notes("glow", 74, .6)), T, 2)


def fingers():
    return p.pick(s, SHAPE, page.pick("fingers", {"D": "4", "G": "6", "Em": "6"}), 0, body="measured")


def strum():
    return p.strum(s, SHAPE, page.strum("strum"), 0, body="wood")


def upright():
    return instruments.play("bass_upright", sec([(b, q, m - (12 if m > 50 else 0), d * .95, v) for b, q, m, d, v in page.notes("upright", 38, .7)]), T, 8)


SECTIONS = [(kind, s.S(k), s.S(k) + s.form[k][1]) for kind, k in (("lift", "lift1"), ("chorus", "c1"), ("verse", "v2"), ("lift", "lift2"), ("chorus", "c2"), ("last", "c3"))]
RACING = shaped("racing", s, SECTIONS, hook="..x.x.x.x.x.xx..")
HANDS = dict(loose=.4, ghosts=0)


def BEAT(bar, H, X):
    """He stops with everybody else in the middle of the word, and doesn't announce it."""
    cut = 2 if bar == s.S("c2", 3) else 9
    RACING(bar, lambda q, *a: q < cut and H(q, *a), lambda q, *a: q < cut and X(q, *a))


def drums():
    return p.drums(s, BEAT, kit="live", weight=8, flams=.4, beater=5, **HANDS)


def floor():
    """People. They have only feet and hands and they are not going to be asked twice."""
    ev = [(s.at(e.bar, e.beat), name, int(e.what) / 9) for row, name in (("stomps", "stomps"), ("claps", "claps_all")) for e in page.events(row)]
    from soundings.instruments.small_kit import play
    return sum(play(ev, T, 6).values())


def bass():
    return p.bass(s, page.bass("bass"), player="fingers", kick=p.feet(s, BEAT, **HANDS), dirt=.4, sub=.45)


def lead():
    """The one who only plays when the fan is on. He leans up into her long notes from under them, because the fan did."""
    rows = []
    for b, q, m, d, v in page.notes("lead", 74, .9):
        rows.append((b, q, [(0, m - 2), (.3, m)] if d >= 1.9 and q == 0 else m, d, v))
    h = s.S("hum")
    rows += [(h + 3, 1, [(0, 69), (.5, 71)], 1.4, .8), (h + 3, 2.5, 73, .5, .8), (h + 3, 3, [(0, 74), (.5, 76)], .95, .9)]
    return driven.lead(s, sorted(rows, key=lambda r: r[:2]), 4)


def howl():
    """What comes out of the fan before he does: his amplifier, finding the fan's own fifth."""
    h = s.S("hum")
    y = arm.howl(s, [(s.at(h, 2), 78, s.long(h, 2, 11), .5)], 5)
    y = np.repeat(np.asarray(y)[:, None], 2, 1) if np.ndim(y) == 1 else y
    return y + .6 * room(y, 1.4, 1, 4000)


def crowd():
    rows = [(s.at(b, q), n, s.long(b, q, d), "oh", .9) for b, q, m, d, _ in page.notes("crowd", 62, .9) for n in (m, m - 12, m)]
    return people.sing(s.N, dict(all=rows), people.crowd(14), room="square")


PLAYERS = dict(piano=piano, harp=harp, squeeze=squeeze, reeds=reeds, horns=horns, glow=glow, fingers=fingers, strum=strum, upright=upright, drums=drums, floor=floor, bass=bass, lead=lead, howl=howl, crowd=crowd)
