"""Draws an act, a drawing at a time.   ./blend.sh stage.py ACT FROM TO [every SAMPLES SCALE]   -> out/draw/ACT/0000.png

An act is a module act_NAME with SHOTS = [(from, to, every, (x0, x1, z0, z1), dots across)], a class Act that builds what never moves, and Act.at(f), which puts everything where it is at frame f."""
import os, sys, time, importlib, world as w
HERE = os.path.dirname(os.path.abspath(__file__))
def shot(mod, f): return next(s for s in mod.SHOTS if s[0] <= f < s[1])
def drawn(mod, f): s = shot(mod, f); return s[0] + (f - s[0]) // s[2] * s[2]  # which drawing is on screen at f
def look(px, crop): """the same far-off camera as the big picture, on part of it"""; w.camera(px * w.W / (crop[1] - crop[0]), crop)
def flat(px, crop):
    """from straight in front, with no distance in it, for laying over drawings"""
    import bpy
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); bpy.context.scene.collection.objects.link(o); c.type = "ORTHO"; c.sensor_fit = "HORIZONTAL"; c.ortho_scale = crop[1] - crop[0]; o.location = ((crop[0] + crop[1]) / 2, -30, (crop[2] + crop[3]) / 2); o.rotation_euler = (1.5707963, 0, 0); R = bpy.context.scene.render; bpy.context.scene.camera = o; R.use_border = False; R.resolution_x = int(px); R.resolution_y = int(round(px * (crop[3] - crop[2]) / (crop[1] - crop[0]))); R.resolution_percentage = 100
def go(name, a, b, every=1, samples=40, scale=1.):
    import bpy
    mod = importlib.import_module("act_" + name); solo = os.environ.get("SOLO"); only = os.environ.get("ONLY"); out = os.path.join(HERE, "out", "draw", os.environ.get("OUT") or name + ("-" + (solo or os.environ.get("WHO", "")).split(",")[0] if solo or name == "guests" else "")); os.makedirs(out, exist_ok=True); F = [f for f in range(a, b) if any(s[0] <= f < s[1] for s in mod.SHOTS) and drawn(mod, f) == f][::every]; F = [f for f in F if os.environ.get("AGAIN") or not os.path.exists(f"{out}/{f:04d}.png")]
    if only: F = [int(v) for v in only.split(",")]
    if not F: return print("nothing to draw")
    S = w.fresh(); t = time.time(); S.render.film_transparent = True; bg = S.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.80, .88, 1, 1); bg.inputs[1].default_value = .34; act = mod.Act(S); print("built", round(time.time() - t, 1), "s", flush=True); S.render.use_persistent_data = True; C = S.cycles
    if sys.platform == "darwin":
        p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices(); [setattr(d, "use", d.type == "METAL") for d in p.devices]; C.device = "GPU"; C.denoising_use_gpu = True
    last = None
    for f in F:
        t = time.time(); s = shot(mod, f) if not only else (0, 0, 2, mod.WIDE, 2100); act.at(f); t1 = time.time()
        if os.environ.get('NOLOOT'): [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith(('scarf', 'wreath')) or o in w.GROUPS.get('pawcup', ())]  # he has gone past, and taken it with him
        if solo: keep = {o for g in solo.split(",") for k, v in w.GROUPS.items() if k.startswith(g) for o in v}; [setattr(o, "hide_render", True) for o in bpy.data.objects if o.type not in ("LIGHT", "CAMERA", "EMPTY") and o not in keep]  # one of them, on their own
        if last is not s: [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == "CAMERA"]; (flat if getattr(mod, "FLAT", False) else look)(s[4] * scale, s[3]); last = s
        S.render.image_settings.color_mode = "RGBA"; part = f"{out}/part-{os.getpid()}.png"; w.shoot(part, samples, int(os.environ.get("T", 10)), getattr(mod, "EV", 0.)); os.replace(part, f"{out}/{f:04d}.png"); print(f"frame {f} moved {t1 - t:.1f} drawn {time.time() - t1:.1f}", flush=True)
if __name__ == "__main__": a = sys.argv; go(a[1], int(a[2]), int(a[3]), *(int(v) for v in a[4:6]), *(float(v) for v in a[6:7]))
