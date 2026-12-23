"""What is in each case.   ./blend.sh pack.py FRAME... is film.py's work; this only says what goes where, so that a year later it is all in the same place."""
import numpy as np, things as t
from things import at, held

LOOSE = []  # everything that can slide when the belt stops: (its empty, where it lies, how it is turned)
def item(name, fn, x=0, y=0, z=.05, turn=0, size=1, roll=0, who=None, loose=1.):
    with held(name, x, y, z, turn, who) as e:
        with at(size=size, roll=roll): fn()
    LOOSE.append((e, (x, y, z), np.radians(turn), loose)); return e


def his(x=0, keep=None, arm=None, left=False):
    """left: when there is only him, and he has put things where they always went"""
    with held("his things", x, who="his") as g:
        item("hanger", lambda: t.hanger("wood", .213, .122, .0), z=.02, loose=.25)
        with held("shirt"): t.shirt(arm, keep=keep)
        item("clock", t.alarm_clock, -.112, .275, .05, 12, .88); item("glasses", t.spectacles, .150, .268, .06, -16); item("umbrella", lambda: t.umbrella(.50), -.219, -.312, .02, -1.2, loose=.4); item("shoe", t.brogue, -.205, -.330, .03, loose=.6); item("shoe", t.brogue, -.030, -.330, .05, loose=.7)
        item("razor", t.razor, .170, -.155, .05, 4); item("keys", t.keys, .196, .205, .06, 24, loose=1.6); item("comb", t.comb, .030, .312, .05, -5); item("coins", t.coins, .066, .075, .05, loose=1.8); item("matches", t.matches, -.196, -.170, .07, 8); item("letter", t.letter, -.030, -.215, .012, -7, loose=.5)
    return g
def hers(x=0, keep=None):
    with held("her things", x, who="hers") as g:
        item("hanger", lambda: t.hanger("wire", .222, .114, .0), z=.02, loose=.25)
        with held("dress"): t.dress(keep=keep)
        item("trumpet", t.trumpet, .172, .100, .05, -4, loose=.5); item("pearls", lambda: t.pearls(np.array([(-.045, .03), (-.015, .052), (.030, .040), (.052, .006), (.030, -.030), (-.006, -.022), (-.030, -.048), (-.055, -.020)])), -.150, .238, .05, loose=1.5)
        item("heel", t.stiletto, -.120, -.318, .03, loose=.7); item("heel", t.stiletto, .190, -.318, .05, roll=180, loose=.8); item("perfume", t.perfume, -.060, .268, .05, 7); item("lipstick", t.lipstick, -.168, -.155, .05, -4); item("hairpins", t.hairpins, .212, -.215, .05, loose=1.7); item("shell", t.shell, .060, -.285, .05, 24); item("scissors", t.scissors, .214, -.115, .05, 172)
    return g
def theirs():
    with held("their things", who="ours") as g: item("small shoe", t.tiny_shoe, -.036, -.334, .06, 3, 1.12, loose=.9); item("small shoe", t.tiny_shoe, -.022, -.279, .07, -7, 1.12, loose=1.); item("bear", t.bear, .060, .128, .09, -9, 1.12, loose=.8)
    return g
