"""One garage. Drums and bass in the middle, guitars against the walls, the singer in front, and it all stops when it says stop.
soundings mix [final]   Levels are set section by section against the singer, who hardly moves."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt
from soundings import BUILD, SR
from soundings.measure import level
from soundings.sound import band, bell, comp, db, fx, limit, put, room, shelf, trim
from . import SLUG, TITLE
from .band import STOP
from .score import SCORE as s

FORM, N, S, TOTAL, U, at, edges = s.form, s.N, s.S, s.total, s.U, s.at, s.edges
R = BUILD; STEP = 480; CLOCK = np.arange(N // STEP + 2) * STEP / SR
GONE = -90
ORDER = tuple(FORM)
load = lambda n: sf.read(R / f"parts/{n}.wav", dtype="float32", always_2d=True)[0]
# "over" is the overhead cymbals, and it is in two buses: the second place was meant for a harmony voice whose file had the same name (voice.py). So the
# cymbals are set twice and count as a voice, which is why the band-only version has fewer of them. Kept, because that is the mix he was given.
# Inside each bus, before the rides: how loud each piece is against the others.
BUS = dict(drums=dict(kick=1.8, snare=6.5, toms=3.5, over=-4.5, hats=-10, garage=5), bass=dict(bass=0), guitars=dict(tight=0, bright=0, ring=-2.5, answer=-1, clean=-1), party=dict(claps=0, tambourine=-10), voice=dict(lead=0), crew=dict(twins=0, over=0, gang=0), street=dict(street=0, whistle=0, door=0, sticks=0, bark=0))
PAN = dict(tight=-.93, bright=.93, answer=.12, clean=.25)
TONE = dict(lead=lambda y: fx(y, bell(280, -3, .8), bell(3000, 2.5, .8), shelf(7000, 3), comp(-26, 3, 3, 70)), twins=lambda y: fx(y, bell(320, -4), shelf(4000, 2.5)), gang=lambda y: fx(y, bell(350, -4), bell(1800, 2), shelf(5000, 2)), tight=lambda y: fx(y, bell(2900, -2, .9)), bright=lambda y: fx(y, bell(2900, -2, .9)), answer=lambda y: fx(y, bell(2600, -1.5)), kick=lambda y: fx(y, bell(240, -3)), bass=lambda y: fx(y, bell(180, -1.5), bell(900, 1.5)))
# Each bus against the singer in that section, in dB, both measured while they are playing.
#            street riff   v1          p1        c1    t1    v2    p2     c2    ohs   bridge     c3    c4    home
PLAN = dict(
    drums=  (2.0,   4.6,  (.5, 1.5),   (-1, 3),   5.0,  5.4,  1.8,  3.0,   5.6,  5.8, (-9, 4),    6.0,  6.0,  0),
    bass=   (1.0,   2.6,  (-.6, .4),  (-1, 1.5), 2.0,  2.6,  1.4,  1.6,   2.4,  2.6, (-5, 1.5),  2.6,  2.6,  0),
    guitars=(1.0,   3.4,  (-6.5, -4), (-6, .5),  1.2,  3.4,  (-9, -5), -1, 1.4, 1.4, (-7, 1),    1.5,  0,    0),
    #        street riff   v1          p1        c1    t1    v2    p2     c2    ohs   bridge     c3    c4    home
    party=  (GONE,  -2.5, (GONE, -11), GONE,     -10,  -3,   -7,   GONE,  -9,   -4,  (GONE, -5), -5,   -3,   GONE),
    crew=   (GONE, GONE,  GONE,       -11,      -5,   GONE,  GONE, -8,   -3.2, 1,  (-12, -5), -1.2, 4,   GONE))
SING = dict(street=0, riff=0, v1=0, p1=.6, c1=1.6, t1=1.6, v2=.4, p2=1, c2=2, ohs=1, bridge=-.6, c3=2.4, c4=2.4, home=0)
HALL = dict(lead=.07, twins=.12, over=.3, gang=.25, answer=.12, clean=.25, ring=.08, snare=.05)
NEAR = dict(lead=.12, twins=.2, gang=.35, claps=.4, tambourine=.2, tight=.07, bright=.07, answer=.12, clean=.1, over=.0)


def pw(x):
    m = len(x) // STEP; return np.einsum("ij,ij->i", *(2 * [x[: m * STEP].reshape(m, -1)])) / (2 * STEP)


def held(x, a, z):
    e = pw(x[round(a * SR): round(z * SR)]); return -99. if not len(e) or e.max() < 1e-12 else 10 * np.log10(e[e > e.max() * 10 ** -2.6].mean() + 1e-14)


def draw(g, n=N):
    return np.interp(np.arange(n), CLOCK * SR, g).astype("f")[:, None]


def follow(e, fall):
    k, v, out = np.exp(-STEP / SR / fall), 0., np.empty(len(e))
    for i, q in enumerate(e.tolist()): v = max(q, v * k); out[i] = v
    return np.interp(CLOCK, (np.arange(len(e)) + .5) * STEP / SR, out)


def ride(bus, x, ref):
    """A target for every section, reached just before its first beat."""
    t, v = [], []
    for name, want in zip(ORDER, PLAN[bus]):
        a, z = edges(name); p, q = want if isinstance(want, tuple) else (want, want); have = held(x, a, z); p, q = (max(p, -40), max(q, -40))
        if have < -80: p = q = 0; have = ref
        t += [a - .03, z - .06]; v += [np.clip(ref + p - have, -45, 40), np.clip(ref + q - have, -45, 40)]
    return db(np.interp(CLOCK, t, v))


def build():
    names = [k for b in BUS.values() for k in b]
    with ThreadPoolExecutor(6) as crew: x = dict(zip(names, crew.map(lambda k: TONE.get(k, lambda y: y)(load(k)), names)))
    for k, p in PAN.items(): x[k] = x[k] * np.sqrt([1 - p, 1 + p]).astype("f")
    c1 = edges("c1"); ref = held(x["lead"], *edges("v1"))
    for b, inside in BUS.items():
        if b in ("street",): continue
        for k, g in inside.items(): h = held(x[k], *(c1 if held(x[k], *c1) > -80 else (0, at(TOTAL)))) if b not in ("drums",) else None; x[k] = x[k] * np.float32(db(g + (-24 - h if h is not None else 0)))
    ref = held(x["lead"], *c1); x["lead"] = x["lead"] * draw(db(np.interp(CLOCK, [e for n in ORDER for e in (edges(n)[0] - .02, edges(n)[1] - .1)], [ref + SING[n] - held(x["lead"], *edges(n)) if held(x["lead"], *edges(n)) > -80 else 0 for n in ORDER for _ in (0, 1)])))
    sung = np.clip(20 * np.log10(follow(np.sqrt(pw(x["lead"])), .14) / db(ref) + 1e-6) / 14 + 1.1, 0, 1); sung = np.convolve(sung, np.hanning(9) / np.hanning(9).sum(), "same")
    kick = follow(np.sqrt(pw(x["kick"])), .07); kick = np.clip(kick / np.percentile(kick, 97), 0, 1); stop = np.ones(len(CLOCK))
    for bar, q, n in STOP: a, z = at(bar, q) - .015, at(bar, q + n) - .012; stop = np.minimum(stop, np.interp(CLOCK, [a - .02, a + .03, z, z + .008], [1, 0, 0, 1]))
    for b in ("drums", "bass", "guitars", "party", "crew"):
        g = ride(b, sum(x[k] for k in BUS[b]), ref) * (stop if b in ("guitars", "bass") else 1) * db(-dict(bass=3.5, guitars=1.6).get(b, 0) * kick)
        for k in BUS[b]: x[k] = x[k] * draw(g)
    sos = butter(1, [650, 4500], fs=SR, btype="bandpass", output="sos")
    def yielded(k, amount): m = sosfiltfilt(sos, x[k], axis=0).astype("f"); return x[k] - m * draw(1 - db(-amount * sung))
    make_way = dict(tight=4.5, bright=4.5, ring=5, answer=5, clean=3.5, over=1.5, twins=1, bass=2, tambourine=2)
    with ThreadPoolExecutor(5) as crew: x |= dict(zip(make_way, crew.map(lambda kv: yielded(*kv), make_way.items())))
    ws = db(ref) / .1  # the street was recorded against a level of .1
    for k, g in dict(street=2, whistle=-1.5, door=1, sticks=6, bark=0).items(): x[k] = x[k] * np.float32(db(g) * ws)
    # Behind the door: only what comes through wood, from one place, until it starts to lift.
    j = round((at(S("riff")) - .01) * SR); inside = [k for b in ("drums", "bass", "guitars", "party") for k in BUS[b]]; b0 = sum(x[k][:j] for k in inside).mean(1, keepdims=True); lo = lambda hz, o: sosfilt(butter(o, hz, fs=SR, output="sos"), b0, axis=0)
    a, z = at(S("street", 3), 2.5), at(S("street", 4), 2.6); u = np.clip((np.arange(j) / SR - a) / (z - a), 0, 1)[:, None]; shut = fx(np.repeat(lo(270, 3) + .05 * lo(1500, 2), 2, 1).astype("f"), bell(96, 5, 2), bell(178, 4, 3)); half = np.repeat(lo(1100, 2), 2, 1); wide = np.repeat(lo(5200, 2), 2, 1); w = lambda c: np.clip(1 - np.abs(u * 2 - c), 0, 1)
    door = (1.25 * shut * w(0) + .8 * half * w(1) + .72 * wide * w(2)).astype("f"); door = door * np.interp(np.arange(j) / SR, [0, .5, z, z + .25], [0, 1, 1, .0])[:, None].astype("f"); door = .36 * (door + .3 * room(door, .8, .9, 2500))
    for k in inside: x[k][:j] = 0
    k2 = round(at(S("home")) * SR); out_ = np.zeros((N, 2), "f"); out_[:j] = door; tail = sum(x[k][k2:] for k in inside); u = np.clip(np.arange(N - k2) / SR / 1.9, 0, 1)[:, None]; low = fx(sosfilt(butter(2, 420, fs=SR, output="sos"), tail, axis=0).astype("f"), bell(120, 3)); 
    for k in inside: x[k][k2:] = 0
    out_[k2:] = (tail * (1 - u) ** 2 + low * u).astype("f"); x["door_band"] = out_
    def send(amounts, lo_, hi, *size): return room(band(sum(v * x[k] for k, v in amounts.items() if v), lo_, hi), *size)
    def throw():
        """Ends of lines come back a dotted eighth later, dark, from the other wall."""
        y = band(x["lead"], 450, 3600).mean(1); out = np.zeros((N, 2), "f"); [put(out, y, .75 * U * i, -13 - 5 * i, (.7, -.7)[i % 2]) for i in range(1, 4)]; return out
    with ThreadPoolExecutor(3) as crew: jobs = dict(hall=crew.submit(send, HALL, 300, 7500, 1.7, 1.0, 5200), near=crew.submit(send, NEAR, 180, 9000, .38, .45, 7000), throw=crew.submit(throw)); x |= {k: v.result() for k, v in jobs.items()}
    x["hall"] *= .8; x["near"] *= .8; return x


def master(x, goal=-9.6):
    x = fx(band(x, 30, 18500), bell(52, 3.5, .7), bell(300, -1, .7), bell(800, -1.2, .7), shelf(7500, -1), comp(-14, 1.6, 22, 110)); x = trim(x, .05, .4)
    for _ in range(2): x = x * float(db(goal - level(x))); x = limit(1.25 * np.tanh(x / 1.25), -1.1, .004, .07)
    return x


VOICES = ("lead", "twins", "over", "gang", "throw")
# A hand on the whole thing: the quiet parts are allowed to be quiet, so that the loud ones are.
FADE = dict(street=0, riff=.3, v1=(-3, -2), p1=(-2.2, -.6), c1=.4, t1=0, v2=(-2.8, -1.8), p2=(-1.6, -.6), c2=.6, ohs=.6, bridge=(-4, -1), c3=1, c4=1.2, home=-2.5)
def total(x, leave=()):
    pts = [(e, g) for n in ORDER for f in [FADE[n] if isinstance(FADE[n], tuple) else (FADE[n],) * 2] for e, g in zip((edges(n)[0] - .02, edges(n)[1] - .07), f)]
    return sum(v for k, v in x.items() if k not in leave) * draw(db(np.interp(CLOCK, *zip(*pts))))
def export(name, y, title):
    p = R / "print" / name; p.parent.mkdir(exist_ok=True); sf.write(p.with_suffix(".wav"), y, SR, subtype="PCM_24"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p.with_suffix(".wav")), "-metadata", "title=" + title, "-b:a", "256k", str(p.with_suffix(".mp3"))], check=True, timeout=60)


def report(x, y):
    bp = lambda q: sosfilt(butter(2, [500, 4000], fs=SR, btype="bandpass", output="sos"), q, axis=0); voice = sum(x[k] for k in VOICES if k in x); rest = total(x, VOICES); v, o = bp(voice), bp(rest); lead = pw(bp(x["lead"])); ev, eo = pw(v), pw(o); t = (np.arange(len(ev)) + .5) * STEP / SR; bus = {b: sum(x[k] for k in BUS[b]) for b in ("drums", "bass", "guitars")}
    print("section  loud | voice over band 500-4k, how often on top | drums bass guitars against voice | width")
    for name in ORDER:
        a, z = edges(name); i = (t >= a) & (t < z); s = slice(round(a * SR), round(z * SR)); on = i & (lead > max(1e-12, lead[i].max() * .02)); on = on if on.any() else i; L = held(voice[s], 0, z - a); w = y[s]
        print(f"{name:7s} {20*np.log10(np.sqrt((w**2).mean())+1e-9):6.1f} |", f"{10*np.log10(ev[on].mean()/eo[on].mean()):+5.1f} {100*np.mean(ev[on] > eo[on]):3.0f}%" if L > -60 else "     -     ", "|", " ".join(f"{held(q[s], 0, z-a)-L:+5.1f}" if L > -60 else "   - " for q in bus.values()), f"| {(w[:,0]-w[:,1]).std()/(w.sum(1).std()+1e-9):.2f}")
    q = 20 * np.log10(np.sqrt(pw(y)) + 1e-9); print("just before the door", round(np.median(q[(t > at(S("street", 1))) & (t < at(S("street", 3)))]), 1), "dB, first bar inside", round(np.median(q[(t > at(S("riff"))) & (t < at(S("riff", 1)))]), 1), "dB; crest", round(20 * np.log10(np.abs(y).max() / y[round(at(S("c1")) * SR): round(at(S("t1")) * SR)].std()), 1))
    from scipy.signal import welch
    f, p = welch(y[round(at(S('c1')) * SR): round(at(S('t1')) * SR)].mean(1), SR, nperseg=8192); s = [10 * np.log10(p[(f >= a) & (f < b)].sum() + 1e-14) for a, b in ((30, 60), (60, 120), (120, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000))]; print("chorus colour", [round(q - max(s)) for q in s], " (West 22nd: -1 0 0 -2 -3 -5 -8 -13 -21)")


if __name__ == "__main__":
    x = build()
    y = master(total(x))
    export(SLUG, y, TITLE)
    (BUILD / "form.json").write_text(json.dumps({k: edges(k) for k in ORDER}))
    report(x, y)
    if "final" in sys.argv:
        export(SLUG + "-band-only", master(total(x, VOICES)), TITLE + " (band only)")
