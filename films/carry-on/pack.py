"""What is in each case and where: so that a year later it is all in the same place."""
import numpy as np, things as t, more as m
from things import at, held

LOOSE = []  # everything that can slide when the belt stops: (its empty, where it lies, how it is turned, how loose)
def item(fn, x=0, y=0, z=.05, turn=0, size=1, roll=0, loose=1.):
    with held(getattr(fn, "__name__", "thing"), x, y, z, turn) as e:
        with at(size=size, roll=roll): fn()
    LOOSE.append((e, (x, y, z), np.radians(turn), loose)); return e


def his(x=0, keep=None, arm=None, shared=False):
    with held("his things", x, who="his") as g:
        # underneath: what he put in first
        item(m.jumper, -.006, -.040, .008, 2, loose=.2); item(m.jeans, -.030, -.252, .010, -2, loose=.2); item(m.book, .060, -.115, .014, -8, .98, loose=.3); item(m.fern, .052, -.165, .026, -14, loose=.3)
        item(lambda: t.hanger("wood", .213, .122, .0), z=.02, loose=.25)
        with held("shirt"): t.shirt(arm, keep=keep)
        # on top and down the sides
        item(t.alarm_clock, -.112, .275, .05, 12, .88); item(m.glasses, .152, .272, .06, -14); item(lambda: t.umbrella(.50), -.219, -.312, .02, -1.2, loose=.4); item(t.brogue, -.205, -.330, .03, loose=.6); item(t.brogue, -.030, -.330, .05, loose=.7); item(m.socks, -.172, -.292, .045, 20, .74, loose=.6); item(m.socks, .004, -.292, .065, 80, .74, loose=.7)
        item(m.razor, .172, -.205, .05, 5, loose=1.2); item(m.toothbrush, .199, -.185, .055, -4, loose=1.4); item(m.toothpaste, *((.226, -.215, .05, 3) if shared else (.213, -.283, .05, 7)), .92, loose=1.); item(m.pills, -.200, .262, .06, 84, .84, loose=1.3)
        item(m.camera, .186, -.062, .055, -6, .93, loose=.7); item(lambda: m.strap([(-.052, .012, 0), (-.060, .050, .002), (-.030, .072, .004), (.004, .050, .002), (.030, .066, 0), (.050, .040, 0), (.050, .012, 0)]), .186, -.062, .058, -6, .93, loose=.9)
        item(m.player, -.070, -.128, .055, 7, .94, loose=.8); item(m.headphones, -.062, -.030, .06, -24, .98, loose=1.1); item(lambda: m.cord([(-.002, -.052), (.020, -.075), (-.012, -.090), (.028, -.104), (.040, -.076), (.012, -.062), (.018, -.100), (-.022, -.092)], .0008), -.062, -.030, .06, -24, loose=1.)
        item(m.watch, -.066, .092, .058, 14, loose=1.5); item(lambda: m.chain([(-.072, .124), (-.060, .150), (-.034, .128), (-.018, .092), (.000, .100)]), 0, 0, .058, loose=.6)
        item(t.keys, .200, .196, .06, 24, loose=1.6); item(t.comb, .030, .312, .05, -5); item(t.coins, .066, .075, .05, loose=1.8); item(t.matches, -.150, .205, .07, 38, .9, loose=1.2); item(m.lighter, .112, .070, .058, 18, .8, loose=1.4); item(t.letter, .030, -.030, .012, 11, loose=.5); item(m.belt, -.176, -.205, .04, 40, .95, loose=.8)
        item(m.tag, -.060, .366, .07, 24, loose=2.6)
    return g
def hers(x=0, keep=None, shared=False):
    """shared: one case for both of them, and only one of what they need one of"""
    with held("her things", x, who="hers") as g:
        shared == "child" or item(m.hat, -.132, .232, .010, 10, .92, loose=.3); item(m.cardigan, .005, -.175, .010, 3, loose=.2); item(lambda: m.book(.086, .124, .017), .165, -.215, .014, 9, loose=.3)
        item(lambda: t.hanger("wire", .222, .114, .0), z=.02, loose=.25)
        with held("dress"): t.dress(keep=keep)
        item(t.trumpet, .172, .100, .05, -4, loose=.5); shared == "child" or item(lambda: t.pearls(np.array([(-.045, .03), (-.015, .052), (.030, .040), (.052, .006), (.030, -.030), (-.006, -.022), (-.030, -.048), (-.055, -.020)])), -.150, .238, .05, loose=1.5)
        item(t.stiletto, -.120, -.318, .03, loose=.7); item(t.stiletto, .190, -.318, .05, roll=180, loose=.8); item(t.perfume, -.060, .272, .05, 7); item(t.lipstick, -.168, -.160, .05, -4); item(t.hairpins, .150, -.130, .05, loose=1.7); item(t.shell, .062, -.282, .05, 24); item(t.scissors, .222, -.120, .05, 172)
        shared or item(m.dryer, -.190, -.262, .05, 14, .92, loose=.7); shared or item(lambda: m.cord([(-.150, -.318), (-.120, -.298), (-.075, -.290), (-.040, -.312), (-.010, -.288), (-.048, -.268), (-.088, -.300), (-.030, -.322), (.014, -.306)]), 0, 0, .045, loose=.5); shared or item(m.plug, .020, -.302, .055, -62, .95, loose=.9)
        item(m.hairbrush, .082, .262, .05, -7, .78); item(m.compact, .100, -.222, .05, 20, .95, loose=1.2); item(m.cards, .214, -.195, .045, -8, .86, loose=.7); shared or item(m.opera, -.200, .062, .05, 84, .80, loose=.9); item(m.elephant, -.070, -.205, .05, 6, .90, loose=1.2); item(m.toothbrush, -.146, -.165, .055, 7, loose=1.4); item(m.cup, .032, .318, .05, 118, .74, loose=.9)
    return g
def theirs():
    with held("their things", who="ours") as g:
        item(t.tiny_shoe, -.036, -.334, .06, 3, 1.12, loose=.9); item(t.tiny_shoe, -.022, -.279, .07, -7, 1.12, loose=1.); item(t.bear, .058, .196, .09, -5, 1.36, loose=.8); item(m.duck, .010, .318, .08, -8, 1.05, loose=1.6); item(lambda: m.brick("A"), .040, .118, .08, 6, 1.05, loose=1.5); item(lambda: m.brick("B"), .073, .114, .08, -9, 1.05, loose=1.5)
    return g
