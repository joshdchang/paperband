"""The carriage as the glass gives it back: built already mirrored, on the far side of the window, so one camera sees both.   ./blend.sh inside.py VIEW OUT   -> OUT/inside_VIEW.exr, and _front.exr for what stands nearer than she does

y = 0 is the glass and the carriage goes away from us from there. z = 0 is the eye of somebody sitting down. Nothing in here moves against the glass, so each view is drawn once."""
import sys, os; ARGS = sys.argv[1:]; sys.argv = [sys.argv[0], "fields", "x"]
from world import *

SEAT, PANEL, METAL, CLOTH, OPAL, DARKW, SHELF = 1, 2, 3, 4, 5, 6, 7
def slab(P, thick, m, cut=30.): P = np.asarray(P, float); n = len(P); V = np.r_[P, P + thick]; return mesh("slab", V, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, V[:, 2] * cut, V[:, 1], smooth=False)
def arch(y0, y1, z0, z1, r, n=9): c = [(y1 - r, z1 - r, 0), (y0 + r, z1 - r, 90)]; return [(y0, z0), (y1, z0)] + [(cy + r * math.cos(math.radians(a0 + 90 * k / (n - 1))), cz + r * math.sin(math.radians(a0 + 90 * k / (n - 1)))) for cy, cz, a0 in c for k in range(n)]
def seat(x, y0=.16, y1=1.12, face=1, top=.12):
    """a high-backed bench seen from its end, plush, buttoned, with a white cloth over the head"""
    m = mat(SEAT, .55, name="plush"); back = slab([(x, a, b) for a, b in arch(y0, y1, -1.15, top, .16)], (.13 * face, 0, 0), m); q = back.modifiers.new("b", "BEVEL"); q.width = .035; q.segments = 4; base = box(min(x, x + .62 * face), max(x, x + .62 * face), y0, y1, -.78, -.62, m, "y"); w = mat(CLOTH, .9, name="linen"); slab([(x - .012 * face, a, b) for a, b in arch(y0 + .16, y1 - .16, top - .34, top + .012, .1)], (.156 * face, 0, 0), w); rod([(x + .06 * face, y0 - .0, -.40), (x + .30 * face, y0, -.36), (x + .52 * face, y0, -.40)], .03, mat(METAL, .7, name="brass"), n=12)
def carriage():
    P, Bm, O = mat(PANEL, .42, name="panel"), mat(METAL, .8, name="brass"), mat(OPAL, .6, .85, name="opal"); x0, x1 = -4.2, 4.2
    box(x0, x1, 2.62, 2.7, -1.2, 1.2, P, "x", .04); box(x0, x1, .0, 2.7, -1.24, -1.18, mat(PANEL, .2, name="floor")); 
    for k in range(-5, 6):  # the opposite side: windows with nothing in them, and the posts between
        x = k * 1.5 + .55; V = [(x + u, 2.6, v) for u, v in arch(-.52, .52, -.12, .62, .11)]; mesh("night", V, [tuple(range(len(V)))], mat(DARKW, .015, name="night"), smooth=False); r = V + [V[0]]; rod([(a, b - .01, c) for a, b, c in r], .018, Bm, n=8)
        for s in (-1, 1):  # curtains
            u = np.linspace(0, 1, 16); X = x + s * (.60 - .17 * u); Y = 2.55 + .035 * np.sin(u * 21); mesh("curtain", np.r_[np.c_[X, Y, np.full(16, .70)], np.c_[x + s * (.60 - .12 * u), Y, np.full(16, -.2)]], [(i, i + 1, 17 + i, 16 + i) for i in range(15)], mat(CLOTH, .5, name="curtain"), np.r_[u * 12, u * 12])
        box(x - .78, x - .72, 2.52, 2.62, -1.1, 1.1, P, "z", .02)
    A = np.linspace(0, math.pi, 25); V = np.array([(x, 1.31 - 1.33 * math.cos(a), .95 + .42 * math.sin(a)) for x in np.linspace(x0, x1, 15) for a in A]); mesh("roof", V, [(i * 25 + j, (i + 1) * 25 + j, (i + 1) * 25 + j + 1, i * 25 + j + 1) for i in range(14) for j in range(24)], mat(PANEL, .5, name="ceiling"))
    for y in (2.28, .34):  # the net for the luggage, on brass
        rod([(x0, y, .80), (x1, y, .80)], .013, Bm); rod([(x0, y + (.3 if y > 1 else -.3), .84), (x1, y + (.3 if y > 1 else -.3), .84)], .01, Bm)
        for x in np.arange(x0, x1, .075): rod([(x, y, .80), (x + .04, y + (.15 if y > 1 else -.15), .765), (x, y + (.3 if y > 1 else -.3), .84)], .0035, Bm, n=4)
    for x, w, h, d in ((-1.55, .62, .22, 0), (.35, .5, .3, .1), (1.7, .8, .2, 0), (-3, .5, .3, 0)): box(x, x + w, 2.3, 2.55, .81, .81 + h, mat(SHELF, .35 + d, name=f"case{d}"), "x", .05); rod([(x + w * .4, 2.29, .81 + h * .55), (x + w * .5, 2.27, .81 + h * .62), (x + w * .6, 2.29, .81 + h * .55)], .012, Bm)
    for k in (-2, 0, 2):  # a small lamp with a pleated shade on every other post, and it lights what is near it and no more
        x = k * 1.5 - .20; z = .40; rod([(x, 2.5, z - .22), (x, 2.40, z - .20), (x, 2.38, z - .10)], .012, Bm); u = np.linspace(0, 2 * math.pi, 49); r = 1 + .05 * np.cos(u * 12); V = np.r_[np.c_[x + .115 * r * np.cos(u), 2.38 + .115 * r * np.sin(u), np.full(49, z - .10)], np.c_[x + .062 * r * np.cos(u), 2.38 + .062 * r * np.sin(u), np.full(49, z + .09)]]
        o = mesh("shade", V, [(i, i + 1, 50 + i, 49 + i) for i in range(48)], O, np.r_[u * 4, u * 4], smooth=False); o.visible_shadow = False; lamp((x, 2.36, z), 7.5 * (1, .8, 1.1)[k % 3], .05)
    for x, p in ((-.9, 5.), (1.4, 3.5)): lamp((x, .95, .98), p, .12)
    for x in (-3.4, -1.85, -.30, 1.25, 2.8): seat(x - .0, 1.62, 2.5, 1); 
VIEW = dict(  # where the eye is: how far back from the glass, sideways, up, how wide, what it is turned
    near=dict(eye=(.84, -.75, .02), fov=50.), wide=dict(eye=(.05, -1.5, .0), fov=54.), close=dict(eye=(.0, -.42, -.0), fov=44.))
def frame():
    """our own side of the glass, seen straight: the frame, the ledge, and what she left on it"""
    W_, B_, C_ = mat(PANEL, .38, name="sill"), mat(METAL, .8, name="rim"), mat(CLOTH, .85, name="cup"); a, b, c, d, r = -.60, .60, -.275, .335, .075
    ring = lambda g: [(x, z) for cx, cz, k in ((b - r, d - r, 0), (a + r, d - r, 1), (a + r, c + r, 2), (b - r, c + r, 3)) for t in np.linspace(0, 1, 9) for x, z in [(cx + (r + g) * math.cos((k + t) * math.pi / 2), cz + (r + g) * math.sin((k + t) * math.pi / 2))]]
    R0, R1, R2 = ring(0), ring(.035), [(np.clip(x * 9, -1.4, 1.4), np.clip(z * 9, -.9, .9)) for x, z in ring(0)]; n = len(R0); q = lambda A, ya, B, yb, m: mesh("fr", [(x, ya, z) for x, z in A] + [(x, yb, z) for x, z in B], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, [i * .8 for i in range(n)] * 2, [0] * n + [1] * n); q(R0, .02, R0, -.03, B_); q(R0, -.03, R1, -.045, B_); q(R1, -.045, R1, -.02, W_); q(R1, -.02, R2, -.02, W_)
    box(-1.4, 1.4, -.20, -.02, -.345, -.325, W_, "x", .02); a = np.linspace(0, 2 * math.pi, 33); prof = [(.026, 0), (.035, .088), (.037, .090), (.034, .090), (.033, .078), (0, .078)]; mesh("cup", [(.40 + r_ * math.cos(t), -.11 + r_ * math.sin(t), -.325 + h) for r_, h in prof for t in a], [(i * 33 + j, i * 33 + j + 1, (i + 1) * 33 + j + 1, (i + 1) * 33 + j) for i in range(5) for j in range(32)], C_, [h * 300 for _, h in prof for t in a], [0] * 198); box(.24, .31, -.15, -.13, -.325, -.318, C_, "x", .02); lamp((-.5, -1.1, .75), 7., .1); lamp((.9, -.7, .8), 3., .1)
if __name__ == "__main__":
    view, out = ARGS[:2]; v = VIEW["wide" if view == "frame" else view]; frame() if view == "frame" else (carriage(), seat(v["eye"][0] - 1.12, .22, 1.2, 1, .06)); air(.0)
    vl = S.view_layers[0]; q = vl.aovs.add(); q.name = "cut"; q.type = "COLOR"; vl.use_pass_position = True; vl.use_pass_z = True; c = D.cameras.new("c"); cam = D.objects.new("c", c); COL.objects.link(cam); S.camera = cam; c.angle = math.radians(v["fov"]); c.clip_start = .01; cam.location = v["eye"]; cam.rotation_euler = (math.pi / 2, 0, 0)
    S.render.engine = "CYCLES"; y = S.cycles; y.samples = int(os.environ.get("SM", 64)); y.use_denoising = True; y.max_bounces = 4; y.diffuse_bounces = 3; y.pixel_filter_type = "BOX"; y.filter_width = 1.; R = S.render; R.resolution_x, R.resolution_y = W, H; R.threads_mode = "FIXED"; R.threads = 8; S.view_settings.view_transform = "Standard"; i = R.image_settings
    if hasattr(i, "media_type"): i.media_type = "MULTI_LAYER_IMAGE"
    i.file_format = "OPEN_EXR_MULTILAYER"; i.color_depth = "32"; os.makedirs(out, exist_ok=True); R.filepath = f"{out}/inside_{view}.exr"; bpy.ops.render.render(write_still=True)
