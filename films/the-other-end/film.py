"""The Other End: every shot, when it is cut to, where we stand, who is moving and what the thread is doing.

    ./run.sh film.py list                 the shots, with their times
    ./run.sh film.py SHOT [part of]       draw one (or every OFth drawing of it, starting at PART) into out/frames/SHOT/
    ./run.sh film.py still SHOT k [k ..]  only those drawings, small and quick, into out/look/
    ./run.sh film.py join [FILE A B]     put it together with the song (or only from shot A to shot B)

The way the thread goes: us, fisher, dog, swing, kite, phone, sitter, violin, cat. The man in the middle has nothing.
"""
import os, sys, numpy as np
import cast, ground, turn
from functools import lru_cache
from cloth import *
from stage import *

A, B = lead(); N = len(A); beat = BAR / 4


# ---- the first stitches: one to a note. The thread comes up, makes a loop, and is pulled down as the note is struck
def sewing(first, notes, high=58., every=None):
    """notes: seconds into the shot; the stitch `first` is the one the first of them pulls tight."""
    def more(t, k, e, hands, th):
        j = np.arange(N); done = np.zeros(N, bool); done[:first] = True; ropes, pulls, holes = [], [], []
        for i, w in enumerate(notes):
            q = first + i
            if q >= N: break
            if t >= w + .30: done[q] = True; continue
            up = high * (smooth((t - (w - .46)) / .42) if t < w else 1 - out((t - w) / .20) * .985)
            if up > .4: ropes.append((arc(A[q], B[q], max(up, 2.4), (6 if q % 2 else -5) * min(1, up / 30), foot=2.), RR, RED)); pulls.append((*A[q], *B[q], .30 * (t >= w) * np.exp(-(t - w) * 6)))
        n = int(done.sum()); holes = [np.c_[A[n:n + 1], [.9]]] if n < N else []
        return dict(ropes=ropes, pulls=pulls, holes=holes, figs=[(rows19(np.c_[A[done], B[done]], RED, RR, .5, seed=5), None, None)] if done.any() else [])
    return more


class Tail:
    """The thread where it leaves the quilt and runs over the table to us."""

    def __init__(self, slack, to=(-330, 330), hum=lambda t: 0.): self.slack, self.to, self.hum, self.line = slack, np.array(to, float), hum, None

    def __call__(self, t, k, e, hands, th):
        a = A[0] - [2, 0]; b = A[0] + self.to
        if self.line is None: self.line = Line(a, b, self.slack(0), 60, .25, seed=8, bend=1.1); [self.line.step(a, b, self.slack(0)) for _ in range(4)]
        p = self.line.step(a, b, self.slack(t), hum=self.hum(t)); f = max(0., 1.03 - self.slack(t)) / .03; return dict(ropes=[(thick(p, (True, False)), RR, RED)], pulls=[(*A[0], *b, .7 * f)] if f > .05 else [])


drawn = lambda notes: (lambda t: 1.16 - .13 * max([np.exp(-(t - w) * 5) for w in notes if w <= t], default=0.))  # each stitch takes a little of it
merge2 = lambda *f: (lambda t, k, e, h, th: merge([g(t, k, e, h, th) for g in f]))
def merge(ds): o = {}; [o.__setitem__(n, o[n] + v if n in o and isinstance(v, list) else v) for d in ds for n, v in d.items()]; return o


def close(q, wide, **k): p = (A[q] + B[q]) / 2; return dict(dict(at=(p[0], p[1]), wide=wide, tilt=46, turn=12, roll=0, sharp=.05, open_=.42), **k)


n1 = [at(1, b) - at(1) + .02 for b in (0.35, 2)] + [at(2, b) - at(1) for b in range(4)]
n2 = [at(3, b) - at(3) for b in range(4)] + [at(4, b) - at(3) for b in (0, 1, 2, 2.5, 3, 3.5)]
rest = N - len(n1) - len(n2) - 1; n3 = list(np.linspace(0, 1, rest) ** .72 * (at(6, 3) - at(5)))
fade = lambda f: (lambda t, k, e, h, th: dict(f(t, k, e, h, th), bright=.02 + .98 * smooth(t / 2.6)))
shot(1, 0, "a1", close(1, 400, turn=16, tilt=50), close(4, 330, turn=8, tilt=46), lead=False, more=fade(merge2(sewing(0, n1), Tail(drawn(n1)))), who={}, without=set(CAST), ground=True)
shot(3, 0, "a2", close(8, 250, turn=-24, tilt=54, dx=0) if False else close(8, 260, turn=-24, tilt=54), close(13, 260, turn=-18, tilt=52), lead=False, more=sewing(len(n1), n2, 46), without=set(CAST))
shot(5, 0, "a3", close(20, 1050, turn=6, tilt=36, open_=.35), close(N - 10, 1500, turn=2, tilt=24, open_=.28), lead=False, more=sewing(len(n1) + len(n2), n3, 40), tug={"fisher": idle}, fine=1.8)

# ---- who they are. Each is met where the thread comes up
shot(7, 0, "fisher1", eye("fisher", wide=2000, tilt=14, turn=4), eye("fisher", wide=1880, tilt=12, turn=2), who={"fisher": 0})
shot(8, 2, "fisher2", eye("fisher", "hole", 520, tilt=44, turn=-14, dy=-40, sharp=.1, open_=.5), who={"fisher": 34}, tug={"fisher": tug(.05, .6, .3)})
shot(9, 0, "dog1", eye("dog", wide=2000, tilt=12, turn=-5), eye("dog", wide=1900, tilt=12, turn=-3), who={"dog": 0})
shot(10, 2, "dog2", eye("dog", "face", 760, tilt=26, turn=10, open_=.4), who={"dog": 30}, tug={"dog": tug(.1, .5, .3)})
shot(11, 0, "swing1", eye("swing", wide=1950, tilt=13, turn=5), eye("swing", wide=1860, tilt=11, turn=3), who={"swing": 0})
shot(12, 2, "swing2", eye("swing", "hole", 620, tilt=-34, turn=8, dy=60, open_=.45), who={"swing": 34})
shot(13, 0, "kite1", eye("kite", wide=1950, tilt=14, turn=-4), eye("kite", wide=1840, tilt=12, turn=-2), who={"kite": 0})
shot(14, 2, "kite2", eye("kite", "hand", 640, k=36, tilt=34, turn=-12, open_=.45), who={"kite": 34}, tug={"kite": tug(.1, .5, .3)})
shot(15, 0, "phone1", eye("phone", wide=1900, tilt=11, turn=4), eye("phone", wide=1800, tilt=10, turn=3), who={"phone": 0})
shot(16, 0, "sitter1", eye("sitter", wide=1900, tilt=11, turn=-4), eye("sitter", wide=1800, tilt=10, turn=-3), who={"sitter": 0})
shot(17, 0, "violin1", eye("violin", wide=1900, tilt=11, turn=4), eye("violin", wide=1790, tilt=10, turn=3), who={"violin": 0})
# it goes tight
shot(18, 0, "tight1", eye("violin", "hole", 420, tilt=46, turn=14, open_=.5), who={"violin": 22}, tug={"violin": tighten(.05, .40)})
shot(18, 1, "tight2", eye("phone", "hole", 440, tilt=44, turn=-16, open_=.5), who={"phone": 26}, tug={"phone": tighten(.03, .36)})
shot(18, 2, "tight3", eye("fisher", "hole", 300, tilt=50, turn=10, dy=-20, open_=.5), who={"fisher": 40}, tug={"fisher": tighten(0, .8)})

# ---- one pull goes all the way along
shot(19, 0, "pull_fisher", eye("fisher", "hand", 1500, k=48, dx=300, dy=140, tilt=16, turn=6), who={"fisher": 44}, tug={"fisher": tug(0, 1.1, .8)})
shot(20, 0, "pull_dog", eye("dog", "face", 1650, tilt=14, turn=-6), who={"dog": 12}, tug={"dog": tug(0, 1.1, .8)})
shot(20, 3, "pull_dog2", eye("dog", "hole", 460, tilt=40, turn=16, open_=.45), who={"dog": 30}, tug={"dog": tug(0, 1., .5)})
shot(21, 0, "pull_swing", eye("swing", "face", 1500, tilt=12, turn=7), who={"swing": 40}, tug={"swing": tug(0, 1.1, 1.)})
shot(22, 0, "pull_kite", eye("kite", "face", 1640, tilt=14, turn=-7), who={"kite": 50}, tug={"kite": tug(0, 1.1, .8)})
shot(22, 3, "pull_kite2", eye("kite", "hole", 440, tilt=-40, turn=-14, open_=.45), who={"kite": 64}, tug={"kite": tug(0, 1., .5)})
shot(23, 0, "pull_phone", eye("phone", "face", 1250, tilt=10, turn=5), who={"phone": 40}, tug={"phone": tug(0, 1.1, .8)})
shot(24, 0, "pull_sitter", eye("sitter", (760, 660), 1500, tilt=12, turn=-5), who={"sitter": 30}, tug={"sitter": tug(0, 1.1, .8)})
shot(25, 0, "pull_violin", eye("violin", "face", 1300, dy=60, tilt=12, turn=6), who={"violin": 36}, tug={"violin": tug(0, 1.1, 1.)})
shot(26, 0, "row", dict(at=(2880, 560), wide=5100, tilt=16, turn=-6, roll=0, sharp=0, open_=.12), dict(at=(2980, 560), wide=4700, tilt=16, turn=-3, roll=0, sharp=0, open_=.12), tug={"swing": tug(0, 1.2, .2), "kite": tug(beat, 1.2, .2), "phone": tug(2 * beat, 1.2, .2), "all": idle}, who={"swing": 50, "kite": 60, "phone": 50})
back_ = ["violin", "sitter", "phone", "kite", "swing", "dog", "fisher"]
for i, w in enumerate(back_): shot(27 + i // 4, i % 4, "back_" + w, eye(w, "hand" if i % 2 or w == "fisher" else "face", (900, 620, 820, 560)[i % 4], k=60, tilt=20 + 8 * (i % 2), turn=(-1) ** i * 12, open_=.35), who={w: 60}, tug={w: tug(0, 1.2, .3)})
shot(28, 3, "back_hole", eye("fisher", "hole", 260, tilt=52, turn=-12, open_=.5), who={"fisher": 70}, tug={"fisher": tug(0, 1.3, .3)})
whole = lambda wide=6000, **k: dict(dict(at=(2880, 1620), wide=wide, tilt=9, turn=0, roll=0, sharp=0, open_=.08), **k)
billow = lambda amount=1., speed=1.: (lambda t, k, e, h, th: dict(swell=lambda x, y: amount * (90 * np.sin(x / 760 - t * 3.1 * speed + y / 1500) + 46 * np.sin(x / 390 + y / 520 - t * 4.7 * speed))))
beats = [i * beat for i in range(8)]
shot(29, 0, "all1", whole(6050, turn=3), whole(5500, turn=1), who=dict({w: 60 + 5 * i for i, w in enumerate(CAST)}, cat=36), tug={w: many(beats[i % 2::2], .8) for i, w in enumerate(ORDER)}, more=billow(.7), fine=1.35)
# ---- except him
shot(31, 0, "in", whole(5200), eye("man", wide=2050, tilt=9), ease=lambda x: smooth(x) ** 1.4, who={"man": 0}, fine=1.2, rate={})
shot(32, 0, "man1", eye("man", wide=1960, tilt=10, turn=-4), eye("man", wide=1900, tilt=10, turn=-3), who={"man": 14})
shot(33, 2, "man2", eye("man", "face", 980, dy=40, tilt=8, turn=5, open_=.3), who={"man": 84})
shot(34, 2, "man3", eye("man", "patch", 1500, dy=60, tilt=14, turn=-7), who={"man": 197})


# ---- the loose end: it hangs over the cat's patch, and the cat has seen it
class Loose:
    """The end nobody has: from the hole at the top of the cat's patch. where(t, hands) says where its tip is held, or None when it is only lying there."""

    def __init__(self, where, slack=lambda t: 1.12, hard=lambda t: 0., start=(-150, 330), free=lambda t: False): self.free, self.where, self.slack, self.hard, self.start, self.line = free, where, slack, hard, start, None

    def __call__(self, t, k, e, hands, th):
        h = hole("cat"); b = self.where(t, hands)
        if self.line is None: p = np.array(b, float) if b is not None else h + self.start; self.line = Line(h, p, self.slack(0), 44, .8, seed=3, bend=1.6); [self.line.step(h, p, self.slack(0)) for _ in range(5)]
        p = self.line.step(h, b, self.slack(t) if b is not None else None, hum=9 * self.hard(t) * (t > 0)); f = self.hard(t); tip = p[-1] if b is None else np.array(b, float); return dict(ropes=[(thick(p, (True, False)), RR, RED)] + (fray(p) if b is None or self.free(t) else []), pulls=[(h[0], h[1], tip[0], tip[1], .9 * f)] if f > .02 else [])


def fray(p):
    """The cut end of a thread: its two plies come apart and a few hairs stand out."""
    d = p[-1] - p[-3]; a = np.arctan2(d[1], d[0]); o = []
    for w, l, r in ((-.55, 15, .55), (.5, 17, .55), (-.15, 13, .22), (.95, 11, .16), (-1.0, 12, .16), (.2, 19, .18)): u = np.linspace(0, 1, 9)[:, None]; b = a + w * u; o.append((np.c_[p[-1] + l * np.c_[np.cumsum(np.cos(b)), np.cumsum(np.sin(b))] / 9, np.zeros(9)], RR * r, RED))
    return o


def dangle(t, hands, a=150, w=2.3, at=(1130, 500)): c = corner("cat"); return c + [at[0] + a * np.sin(w * t), at[1] + .30 * a * np.cos(2 * w * t)]
mouth = lambda t, hands: hands["cat"]
yank = lambda whens, hard=1.: (lambda t: hard * max([np.exp(-(t - w) * 3.2) for w in whens if w <= t], default=0.))
pulled = lambda whens: (lambda t: 1.0 + .045 * min([1 - np.exp(-(t - w) * 2.2) for w in whens if w <= t], default=1.))

shot(36, 0, "loose1", eye("cat", "patch", 620, dx=300, dy=-60, tilt=26, turn=-10, open_=.42), eye("cat", "patch", 700, dx=380, dy=-40, tilt=24, turn=-7, open_=.42), who={"cat": 78}, more=Loose(lambda t, h: dangle(t, h, 120), free=lambda t: True), rate={"cat": .8})
shot(37, 0, "cat1", eye("cat", wide=1960, tilt=11, turn=4), eye("cat", wide=1860, tilt=10, turn=3), who={"cat": 26}, more=Loose(dangle, free=lambda t: True))
shot(38, 0, "cat2", eye("cat", "face", 820, tilt=12, turn=-6, dx=-60, open_=.35), who={"cat": 52}, more=Loose(lambda t, h: dangle(t + 1, h, 110, 3.0, (1210, 560)), free=lambda t: True))
# ---- and pulls
shot(39, 0, "catch", eye("cat", wide=1500, dx=330, dy=-40, tilt=12, turn=5), who={"cat": 72}, more=Loose(lambda t, h: dangle(t, h) if t < 2 * beat else h["cat"], lambda t: 1.12 if t < 2 * beat else pulled([2 * beat, 3 * beat])(t), yank([2 * beat, 3 * beat]), free=lambda t: t < 2 * beat))
und = lambda a, b, T, e=1.: (lambda t: a + (b - a) * np.clip(t / T, 0, 1) ** e)
gone_ = lambda *n: {w: 1. for w in n}
steps = lambda a, b, n: (lambda t: a + (b - a) * min(1., (np.floor(t / beat) + out((t % beat) / (.8 * beat))) / n))  # a bit more with every beat
shot(40, 0, "pop1", eye("violin", "hand", 330, k=40, tilt=44, turn=16, open_=.45), who={"violin": lambda t: 40}, gone={"violin": steps(0., .12, 4)}, tug={"violin": many(beats[:4], 1.)})
caught = lambda w: cast.LEFT[w] - 1  # so that nobody jumps when the first stitch goes
shot(41, 0, "undo_violin", eye("violin", wide=1900, tilt=11, turn=5), eye("violin", wide=1780, tilt=11, turn=3), who={"violin": lambda t: 40}, gone={"violin": steps(.10, .66, 4)}, tug={"violin": many(beats[:4], 1.)})
shot(42, 0, "cat3", eye("cat", "face", 1050, tilt=14, turn=-7, dx=-160, open_=.3), who={"cat": 92}, gone=gone_("violin"), more=Loose(mouth, pulled([0, beat]), yank([0, beat])))
shot(42, 2, "undo_violin2", eye("violin", wide=1500, tilt=16, turn=-6), who={"violin": lambda t: 40}, gone={"violin": steps(.66, 1.02, 2)}, tug={"violin": many(beats[:2], 1.)})
shot(43, 0, "undo_sitter", eye("sitter", wide=1850, tilt=11, turn=-5), eye("sitter", wide=1750, tilt=11, turn=-3), who={"sitter": caught("sitter")}, gone={"sitter": steps(0, 1.02, 4), "violin": 1.}, tug={"sitter": many(beats[:4], 1.)})
shot(44, 0, "undo_phone", eye("phone", wide=1800, tilt=10, turn=5), eye("phone", wide=1680, tilt=10, turn=3), who={"phone": caught("phone")}, gone={"phone": steps(0, .8, 4), "sitter": 1., "violin": 1.}, tug={"phone": many(beats[:4], 1.)})
shot(45, 0, "pop2", eye("phone", (290, 985), 420, tilt=30, turn=-14, open_=.45), who={"phone": lambda t: 52}, gone={"phone": lambda t: .74 + .185 * (t / (2 * beat)) + (.1 if t > 1.9 * beat else 0), "sitter": 1.}, tug={"phone": many(beats[:2], 1.)})
shot(45, 2, "cat4", eye("cat", "face", 700, tilt=12, turn=8, dx=-40, open_=.35), who={"cat": 118}, gone=gone_("violin"), more=Loose(mouth, pulled([0, beat]), yank([0, beat], 1.2)))
g3 = gone_("phone", "sitter", "violin")
shot(46, 0, "undo_kite", eye("kite", wide=1850, tilt=12, turn=-5), eye("kite", wide=1700, tilt=12, turn=-3), who={"kite": caught("kite")}, gone=dict(g3, kite=steps(0, 1.02, 4)), tug={"kite": many(beats[:4], 1.1)})
shot(47, 0, "undo_swing", eye("swing", wide=1850, tilt=12, turn=5), eye("swing", wide=1700, tilt=12, turn=3), who={"swing": caught("swing")}, gone=dict(g3, kite=1., swing=steps(0, 1.02, 4)), tug={"swing": many(beats[:4], 1.1)})
g4 = dict(g3, kite=1., swing=1.)
shot(48, 0, "undo_dog", eye("dog", wide=1900, tilt=12, turn=-5), eye("dog", wide=1750, tilt=12, turn=-3), who={"dog": caught("dog")}, gone=dict(g4, dog=steps(0, 1.02, 4)), tug={"dog": many(beats[:4], 1.1)})
shot(49, 0, "undo_fisher", eye("fisher", wide=1950, tilt=13, turn=5), eye("fisher", wide=1600, tilt=13, turn=2), who={"fisher": caught("fisher")}, gone=dict(g4, dog=1., fisher=steps(0, 1.02, 7)), tug={"fisher": many(beats, 1.1)})
g5 = dict(g4, dog=1., fisher=1.)
shot(51, 0, "nobody", whole(5400, turn=-3), whole(5900, turn=-1), who={"man": 60, "cat": 60}, gone=g5, tug={"all": slack}, more=merge2(billow(.5), Loose(mouth, pulled(beats[::2]), yank(beats[::2]))), fine=1.35)
shot(53, 0, "undo_cat", eye("cat", wide=1900, tilt=11, turn=4), eye("cat", wide=1780, tilt=11, turn=2), who={"cat": caught("cat")}, gone=dict(g5, cat=steps(0, 1.03, 4)), more=Loose(mouth, pulled(beats[:4]), yank(beats[:4], 1.1)))
shot(54, 0, "drop", eye("cat", "patch", 1500, dx=280, tilt=20, turn=-6), who={"cat": 107}, gone=dict(g5, cat=1.03), more=Loose(lambda t, h: h["cat"] if t < beat else None, lambda t: 1.02, yank([0], 1.)))


# ---- only the holes are left, and him
gone = dict(g5, cat=1.); left = {w: (lambda t, q=q: q) for w, q in cast.LEFT.items()}
lying = lambda t, h: None
shot(55, 0, "empty", whole(5600, turn=2), whole(5950, turn=0), who=dict(left, man=66), gone=gone, tug={"all": slack}, more=Loose(lying, start=(120, 420)), lamp=(.8, (-.05, -.05), .34, .10), fine=1.35)
shot(57, 0, "man4", eye("man", "face", 1250, dy=60, tilt=9, turn=-5, open_=.3), eye("man", "face", 1080, dy=50, tilt=9, turn=-3, open_=.3), who={"man": 100}, gone=gone)
shot(58, 2, "ghost", eye("phone", "face", 980, tilt=24, turn=12, open_=.35), eye("phone", "face", 900, tilt=22, turn=8, open_=.35), who=left, gone=gone, tug={"all": slack}, lamp=(1., (-.34, -.12), .16, .07))


def lay(at, wear): return [(thick(q), RR, RED) for q in at]


def strands(side=1.):
    """The whole of it on the back, lying as it was left."""
    o = []
    for i, (a, b, p, q) in enumerate(turn.floats(cast.LEFT)): l = Line(p, q, 1.045, 60, .35, seed=20 + i, bend=2.2); [l.step(p, q) for _ in range(5)]; o.append(l.p.copy())
    return o


@lru_cache(None)
def reverse(man=66):
    """Everybody seen from behind: the marks of those who were unpicked, and his own back, the same threads from the other side."""
    h = {w: figure(w, cast.LEFT[w], 1.)[2] for w in CAST if w != "man" and cast.here(w)}; return turn.under(figure("man", man)[0][0], 40, 2.), np.concatenate([np.c_[turn.flip(q[:, :2]), q[:, 2]] for q in h.values()])


def side(back, small, man=66):
    """All of one side, lit, flat: what is turned over."""
    box = (0, 0, turn.QW, turn.QH); k = 2 * .93 * lens.W / turn.QW * (small if small < 1 else 1.); st = [(turn.on if back else ground.on)(box)]; p, q = lead(); red = rows19(np.c_[p, q], RED, RR * fat(6190), .5, seed=5); st.append(turn.under(red) if back else red); sh = Sheet(box, k, np.concatenate(st), turn.linen if back else cast.linen); figs, ropes, holes = [], [], []
    for w in CAST:
        if back or not cast.here(w): continue
        f, hand, h = figure(w, cast.LEFT.get(w, man), 0. if w == "man" else 1.)
        if w == "man": figs.append(f)
        else: holes.append(h)
        if w in ORDER and w != "cat": l = Line(hole(w), hand, 1.3, 40, .7, seed=zlib.crc32(w.encode()) % 99, bend=1.2); [l.step(hole(w), hand) for _ in range(6)]; ropes.append((thick(l.p), RR * fat(6190), RED))
    if back: b, h = reverse(man); figs, holes, ropes = [(b, None, None)], [h], [(thick(q), RR * fat(6190), RED) for q in strands()]
    im = sh.draw((0, 0, 1.), figs, ropes, np.concatenate(holes) if holes else None); h, w = im.shape[:2]; x, y = np.meshgrid(np.linspace(0, turn.QW, w // 8), np.linspace(0, turn.QH, h // 8)); e = 6.; hx, hy = (lens.relief(x + e, y) - lens.relief(x - e, y)) / 2 / e, (lens.relief(x, y + e) - lens.relief(x, y - e)) / 2 / e; g = np.clip((.52 + hx * .6 + hy * .62) / np.sqrt(1 + hx * hx + hy * hy) / .52, .12, 2.2); return im * cv2.resize(g.astype(np.float32), (w, h))[..., None]


def turning(s, eyes, n, T, part, of, only, where, small):
    front, back = side(False, small).astype(np.float32), side(True, small).astype(np.float32); tb = turn.table(lens.W * 2, lens.H * 2).astype(np.float32) * .35; Y, X = np.mgrid[0:lens.H, 0:lens.W].astype(np.float32); fall = 1.05 * np.exp(-(((X / lens.W - .45) ** 2 + ((Y - lens.H * .42) / lens.W) ** 2) / .34)) + .10
    for k in range(n):
        if k % of == part and (only is None or k in only): keep(turn.turned(front, back, tb, k * 2 / FPS, .2, 2.7, .9) * fall[..., None], where, s["name"], k, only)


shot(59, 2, "turn", whole(6190), draw=turning)
# ---- the back of it. There was only ever one
def trail(names, wide, T0=0., **q):
    """Along the thread on the back, from the first of names to the last."""
    f = {a: (p, z) for a, b, p, z in turn.floats(cast.LEFT)}; pts = np.array([v for a in names if a in f for v in f[a]]) if any(a in f for a in names) else np.array([[2000., 1000.], [3000., 1200.]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    def go(t, T): u = smooth((t / T) * .9 + .05) * d[-1]; return dict(dict(at=(np.interp(u, d, pts[:, 0]), np.interp(u, d, pts[:, 1])), wide=wide, tilt=34, turn=-8, roll=0, sharp=.05, open_=.4), **q)
    return go
def strung(t, k, e, h, th):
    b, q = reverse(); x0, y0, x1, y1 = e.box(); near = lambda p: (p[:, 0] > x0 - 90) & (p[:, 0] < x1 + 90) & (p[:, 1] > y0 - 90) & (p[:, 1] < y1 + 90); b, q = b[near(b)], q[near(q)]
    return dict(ropes=[(thick(p), RR, RED) for p in STR()], figs=[(b, None, None)] if len(b) else [], holes=[q] if len(q) else [])
def STR(m={}): return m.setdefault("s", strands())
shot(62, 0, "back1", trail(["fisher"], 1150), back=True, more=strung)
shot(63, 0, "back2", trail(["kite"], 1250, tilt=30, turn=9), back=True, more=strung)
shot(64, 0, "back3", dict(whole(3300), at=(2880, 1620), tilt=14, turn=-5), dict(whole(5700), at=(2880, 1620), tilt=9), back=True, more=strung, ease=lambda x: smooth(x), fine=1.1)
# ---- it comes to him
rise = lambda t: corner("cat") + np.array([1130 - 40 * smooth(t / 1.6), 420 - 640 * smooth(t / 1.7)])
shot(65, 0, "creep", dict(at=(1920 + 1040, 2160 - 40), wide=1150, tilt=24, turn=8, roll=0, sharp=0, open_=.35), dict(at=(1920 + 1040, 2160 - 150), wide=1100, tilt=24, turn=5, roll=0, sharp=0, open_=.35), who=dict(left, man=100), gone=gone, more=Loose(lambda t, h: rise(t), lambda t: 1.10, start=(110, 300), free=lambda t: True))
inhand = lambda t, h: h["man"]
shot(66, 0, "his", eye("man", "hand", 760, k=150, tilt=16, turn=-8, dy=-30, open_=.35), eye("man", "hand", 700, k=150, tilt=16, turn=-5, dy=-30, open_=.35), who=dict(left, man=143), gone=gone, more=Loose(inhand, lambda t: 1.14 - .14 * smooth((t - .9) / .8), lambda t: .5 * smooth((t - 1.) / .7)))
# ---- and he gives it a pull
back_ = lambda t: 1.02 - 1.05 * out(t / (1.7 * beat)); whole_at = next(t for t in np.arange(0, 2, .01) if back_(t) <= 0)
w2 = lambda w, tn: dict(who={w: lambda t: cast.LEFT[w] + max(0, t - whole_at) * FPS / 2}, tug={w: tug(0, 1.2, .6)}, gone={w: back_}, **tn)
shot(67, 0, "heave", eye("man", wide=1700, dy=60, tilt=11, turn=5), who={"man": 150}, gone=dict(gone), more=Loose(inhand, lambda t: 1.0, yank([0, beat], 1.3)), tug={"all": slack})
for i, w in enumerate(("violin", "sitter", "phone", "kite", "swing", "dog", "fisher", "cat")):
    shot(67 + (i + 1) // 2, 2 * ((i + 1) % 2), "again_" + w, eye(w, wide=1850, tilt=12, turn=(-1) ** i * 6), eye(w, wide=1780, tilt=12, turn=(-1) ** i * 4), **w2(w, dict(more=Loose(inhand if False else (lambda t, h: corner("man") + [900, 700]), lambda t: 1.0, yank([0], 1.))) if w == "cat" else {}))
alive = dict({w: 30 + 7 * i for i, w in enumerate(CAST)}, cat=24); tohim = lambda whens, hard=.8: Loose(inhand, pulled(whens), yank(whens, hard))
shot(71, 2, "all2", whole(5300, turn=-4), whole(6000, turn=-1), who=dict(alive, man=206), tug={w: many(beats[i % 2::2], .9) for i, w in enumerate(ORDER)}, more=merge2(billow(.8), tohim(beats[::2])), fine=1.35)
P = lambda bar, b, name, w, k, what="face", wide=1100, tl=None, **q: shot(bar, b, name, eye(w, what, wide, k=k, **dict(dict(tilt=14, turn=6, open_=.3), **q)), who={w: k}, tug={w: tl or tug(0, 1.1, .4)}, more=tohim([0]) if w == "man" else None)
P(73, 2, "p_phone", "phone", 80, wide=1000, turn=-7)
P(74, 0, "p_violin", "violin", 100, wide=1050, dy=40)
P(74, 2, "p_dog", "dog", 8, "patch", 1700, turn=-6)
P(75, 0, "p_swing", "swing", 76, wide=1350, turn=7)
P(75, 2, "p_kite", "kite", 76, wide=1480, turn=-7)
P(76, 0, "p_man", "man", 148, "patch", 1450, turn=-5)
P(77, 0, "p_fisher", "fisher", 62, "patch", 1700, turn=6)
P(77, 2, "p_sitter", "sitter", 90, wide=1150, turn=-6)
shot(78, 0, "row2", dict(at=(2880, 2700), wide=5000, tilt=17, turn=6, roll=0, sharp=0, open_=.12), dict(at=(2800, 2680), wide=4700, tilt=17, turn=3, roll=0, sharp=0, open_=.12), who=dict(alive, man=150), tug={w: many(beats[:4], 1.) for w in ORDER}, more=merge2(billow(.8), tohim(beats[:4])))
P(79, 0, "p_phone2", "phone", 92, wide=820, turn=6)
P(79, 2, "p_violin2", "violin", 112, "hand", 900, turn=-8, tilt=20)
for i, w in enumerate(("kite", "swing", "dog", "fisher")): shot(80, i, "h_" + w, eye(w, "hole", 360, tilt=46, turn=(-1) ** i * 15, open_=.5), who={w: 90}, tug={w: tug(0, 1.3, .3)})
# ---- and they all pull back
shot(81, 0, "yanked", eye("man", wide=1800, dy=40, tilt=11, turn=-5), who={"man": 181}, more=Loose(inhand, lambda t: 1.0, yank(beats[:4], 1.7)))
shot(82, 0, "shrug", eye("man", "face", 1050, dy=70, tilt=9, turn=4, open_=.3), who={"man": 203}, more=Loose(inhand, lambda t: 1.03, yank([0], .5)))
shot(83, 0, "all3", whole(5500, turn=4), whole(6060, turn=1), who=dict(alive, man=144), tug={w: many(beats[i % 2::2], .9) for i, w in enumerate(ORDER)}, more=merge2(billow(1.3, 1.1), tohim(beats[::2])), fine=1.35)


# ---- one lamp after another goes out
def dusk(order, times, floor=.045):
    def f(t, k, e, h, th):
        base = lamp(e, 1., (-.05, -.05), .40, .10)
        def light(X, Y):
            g = np.zeros_like(X)
            for w, z in zip(order, times): c, r = CAST[w]["cell"]; a, b = 1 / (1 + np.exp(-(X - c * PW) / 9)), 1 / (1 + np.exp((X - (c + 1) * PW) / 9)); u, v = 1 / (1 + np.exp(-(Y - r * PH) / 9)), 1 / (1 + np.exp((Y - (r + 1) * PH) / 9)); g = g + a * b * u * v * (floor + (1 - floor) * (1 - smooth((t - z) / .55)))
            return base(X, Y) * np.maximum(g, .04)
        return dict(light=light)
    return f
bed = ["kite", "phone", "sitter", "violin", "cat", "swing", "dog", "man", "fisher"]
calm = {"all": lambda t: (1.12, 0., 0.)}
shot(85, 0, "dusk1", whole(6050), whole(5700, turn=1), who=dict(alive, man=143), tug=calm, more=merge2(billow(.35, .5), Loose(inhand, lambda t: 1.1), dusk(bed, [i * 2 * beat + .1 for i in range(6)] + [99] * 3)), fine=1.35, rate={w: .6 for w in CAST})
shot(88, 0, "dusk2", eye("man", wide=2000, tilt=9, turn=-2), eye("man", wide=2150, tilt=9, turn=0), who={"man": 146}, rate={"man": .8}, tug=calm, more=merge2(Loose(inhand, lambda t: 1.08), dusk(bed, [-9] * 6 + [-9, 2 * beat * 2 + .4, 99])), fine=1.8)
shot(90, 0, "last", close(2, 560, turn=18, tilt=48), close(1, 430, turn=16, tilt=50), who={}, without=set(CAST) - {"fisher"}, more=merge2(Tail(lambda t: 1.16 if t < 3.6 else 1.16 - .16 * smooth((t - 3.6) / .7) if t < 5. else 1.0, (-330, 330), lambda t: 6 * np.exp(-(t - 4.95) * 5) if t > 4.95 else 0.), lambda t, k, e, h, th: dict(bright=1 - .25 * smooth(t / 4))))


if __name__ == "__main__":
    v = sys.argv[1:]; names = [s["name"] for s in SHOTS]
    if v[0] == "list": [print("%6.2f %5.2f %3d %s" % (s["t"], length(i), drawings(i)[0], s["name"])) for i, s in enumerate(SHOTS)]; print(sum(drawings(i)[0] for i in range(len(SHOTS))), "drawings")
    elif v[0] == "join": join(*v[1:])
    elif v[0] == "still":
        i = names.index(v[1]); n = drawings(i)[0]; play(i, only=[int(q) % n for q in v[2:]] or [n // 2], small=float(os.environ.get("SMALL", .6)))
    else: play(names.index(v[0]), *(int(q) for q in v[1:3]))
