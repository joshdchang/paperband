"""The whole picture, or one layer of it:  ./blend.sh slice.py OUT WIDTH SAMPLES [layer ...] [x0,x1,z0,z1]"""
import os, sys, time, importlib, world as w
FILE = dict(garden="paper", party="rug", tea="china", romans="tiles", cave="rock", dinosaurs="clay", middle="pencil")
if __name__ == "__main__":
    out, px, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); rest = sys.argv[4:]; crop = [tuple(float(v) for v in a.split(",")) for a in rest if "," in a]; which = [a for a in rest if "," not in a] or w.LAYERS; S = w.fresh(); t = time.time()
    import bpy
    def own(name, make):  # a layer's lamps light that layer and nobody else's
        old = set(bpy.data.objects); make(S); new = [o for o in bpy.data.objects if o not in old]; c = bpy.data.collections.new(name); [c.objects.link(o) for o in new if o.type != "LIGHT"]
        for o in new:
            if o.type == "LIGHT": o.light_linking.receiver_collection = c
        print(name, round(time.time() - t, 1), "s", flush=True); return c
    lit = bpy.data.collections.new("daylight")
    for l in which:
        c = own(l, importlib.import_module(FILE[l]).build)
        if l == "tea": [lit.objects.link(o) for o in c.objects if o.type != "LIGHT" and not o.name.startswith("wall")]  # or the sun comes through the hole and burns out the tiles
        elif l != "cave": lit.children.link(c)  # no sun gets that far down
    if "dinosaurs" in which: import loot; keep = own("loot", loot.build); lit.children.link(keep); [bpy.data.collections["dinosaurs"].objects.link(o) for o in keep.objects]
    if not crop and len(which) == 1: i = w.LAYERS.index(which[0]); crop = [(0, 12, max(w.BOTTOM, w.EDGE[i + 1] - .15), min(18, w.EDGE[i] + .15))]
    bg = S.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.80, .88, 1, 1); bg.inputs[1].default_value = .34
    w.sun((.42, .72, -.62), 2.3, 9, (1, .95, .87)).light_linking.receiver_collection = lit; w.camera(px, crop[0] if crop else None); w.shoot(out, n, exposure=float(os.environ.get('EV', 0))); print("done", round(time.time() - t, 1), "s")
