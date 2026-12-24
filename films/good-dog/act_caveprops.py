"""The things in the cave that are not paint: his ball, and what he is wearing. Laid over act_cave afterwards."""
import bpy, numpy as np, math, world as w, wear
from act_party import tennis, tball
import cave
SHOTS = [(a, b, 2, c, 2100) for a, b, _, c, _ in cave.SHOTS]
def hole(A, p, back=0.):
    """he is painted, or drawn, so he is not here; but what is behind him is behind him"""
    from sculpt import Lump
    L = Lump(); __import__("puppet").hound(L, p)
    if not hasattr(A, "gone"): A.gone = w.Mat("gone").bsdf(Base_Color=(.5, .5, .5))
    for n, (V, F) in L.solid(.035).items(): o = w.mesh("gone", V, F, A.gone); o.is_holdout = True; o.location.y = back; o.visible_diffuse = o.visible_glossy = False
class Act:
    def __init__(A, S):
        A.felt = tennis(); A.crown = wear.wreath(); A.shoe = wear.cup(); A.old = []; S.world.node_tree.nodes["Background"].inputs[1].default_value = .12
        w.lamp((3.0, -2.6, 5.6), (4.4, 0, 6.0), 130, .5, (1, .58, .27)); w.lamp((7.4, -2.6, 5.6), (5.2, 0, 6.0), 110, .5, (1, .58, .27)); w.lamp((4.8, -4., 7.5), (4.8, 0, 6.0), 60, 1., (1, .74, .48))
    def at(A, f):
        w.drop(A.old); before = set(bpy.data.objects); p = cave.dog(cave.when(f)); [setattr(o, "hide_render", p is None) for o in A.shoe.children]; A.crown.hide_render = p is None
        if p: wear.scarf(p, f, (0, 0, .9) if f < 56 or f >= 134 else (0, 0, 0), .8 if f < 60 or f >= 134 else .62); wear.shod(A.shoe, p, 0, .27); wear.crown(A.crown, p)
        if cave.BALL[0][0] <= f < cave.BALL[-1][0]: x, z, sq = cave.ball(f); tball(A.felt, (x, -.62, z), f, sq, .19)
        if p: hole(A, p, .30)
        A.old = [o for o in bpy.data.objects if o not in before]
