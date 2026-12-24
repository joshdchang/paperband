"""The things in the middle that nobody drew: his ball, and what he is wearing. Laid over middle.py's drawings, so seen from straight in front."""
import bpy, numpy as np, math, world as w, wear, middle
from act_party import tennis, tball
from act_caveprops import hole
SHOTS = [(a, b, 2, c, 2100) for a, b, _, c, _ in middle.SHOTS]; FLAT = True
class Act:
    def __init__(A, S):
        A.felt = tennis(); A.crown = wear.wreath(); A.shoe = wear.cup(); A.old = []; S.world.node_tree.nodes["Background"].inputs[1].default_value = .75; w.lamp((1.5, -7, 5.), (4.8, 0, -.7), 900, 3., (1, .97, .92))
    def at(A, f):
        w.drop(A.old); before = set(bpy.data.objects); p = middle.dog(f); [setattr(o, "hide_render", p is None) for o in A.shoe.children]; A.crown.hide_render = p is None
        if p: t = f if f > 90 else 91; up = f < 88; wear.scarf(p, f // 2 * 2, (0, 0, .9) if up else (.62 * math.sin(f * .045), -.1, .45 + .4 * math.sin(f * .06)) if f < 290 else (0, 0, -.5), .85); wear.shod(A.shoe, p, 0); wear.crown(A.crown, p); hole(A, p)
        b = middle.ball(f)
        if b is not None: tball(A.felt, (b[0], -1.0 if 210 < f else -.5, b[1]), f if f < 120 else 120 + (f - 120) * .4, 0., .21)
        A.old = [o for o in bpy.data.objects if o not in before]
