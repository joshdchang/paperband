"""The band he liked is cut from the first version (cut.py). These are the players it did not have: a walk, a steel guitar, a bass that pushes, and
somebody with a violin who answers her in the second verse."""
import numpy as np
import soundfile as sf
import soxr

from soundings import BANKS
from soundings import ledger
from soundings.instruments import big_kit as rock
from soundings.instruments.guitar import acoustic
from soundings import SR, instruments
from soundings.sound import band, bell, comp, db, fx, put, room, shelf, silence, trim
from soundings.instruments import small_kit
from .cut import TRACKS, stem
from .score import SCORE as s, STEPS_AT

SECONDS = s.N / SR
OLD = [p.stem for p in sorted(TRACKS.glob("*.flac"))]


# The first version's players, in the balance they had, grouped by how far they step back while somebody sings.
GROUPS = dict(guitars_=("Acoustic", "High"), strings_=("Strings", "Electric"), wood_=("Cello", "Mallet", "Air", "Body"), floor_=("Drums", "Pulse", "Bass", "Reverse"), ends_=("Radio", "Guide", "Voices"))
SUNG = ("v1", "c1", "name", "answer", "v2", "lamps", "c2", "they hum", "bridge", "steps", "c3", "everyone")
# Where they stand aside: his backing hums were the colour of the lead, and the last part has a drummer of its own.
ASIDE = {"Voices": {k: -80 for k in SUNG}, "Guide": {k: -80 for k in SUNG}, "Drums": {"c1": -1, "everyone": -80}, "Body": {"everyone": -80}, "Pulse": {"c1": -3.5, "c2": -2, "they hum": -1.5, "c3": -1.5, "everyone": -80}, "Bass": {"c1": -.5, "everyone": -80}, "Strings": {"everyone": -1}}


def first():
    clock = np.arange(s.N // 480 + 2) / 100

    def one(n):
        y, t, v = stem(n), [], []
        for k in s.form:
            a, z = s.edges(k)
            t, v = t + [a - .06, z - .04], v + [ASIDE.get(n, {}).get(k, 0)] * 2
        y = y * np.interp(np.arange(s.N) / SR, clock, db(np.interp(clock, t, v))).astype("f")[:, None]
        return fx(y, bell(62, -2.6, .6)) if n in ("Drums", "Bass") else y
    return {g: sum(one(n) for n in names) for g, names in GROUPS.items()}


def walk():
    """The feet, felt more than heard: a soft drum on each of the ten steps, and on every step back."""
    out, rng = silence(s.N), np.random.default_rng(4)
    row = [(b, q, .5 + .012 * j) for j, (b, q) in enumerate(STEPS_AT)]
    row += [(s.S("steps", b), 1.5 * j, .42 + .035 * (4 * b + j)) for b in range(4) for j in range(4) if b < 3 or j < 2]
    for b, q, v in row:
        put(out, small_kit.hit("kick_soft", v, rng), s.at(b, q) + rng.normal(0, .002))
        put(out, small_kit.hit("mallet", v * .5, rng), s.at(b, q) + .006, -8)
    return fx(band(out, 45, 2600), bell(110, 2, .8))


def drive():
    """The walk again. Her ten steps come back as everybody's heartbeat: four soft kicks to a bar, never a fifth thing in between, and one big
    snare in the middle where the song has always leaned."""
    rng, hits, claps = np.random.default_rng(12), [], []
    a, c = s.S("everyone"), s.S("c3")
    for k in range(8):
        for q, v in ((0, .82), (1.5, .52), (3, .7), (4.5, .55)):
            hits.append((s.at(a + k, q), "kick", v + .01 * k))
        hits.append((s.at(a + k, 3) + .006, "snare", .66 + .02 * k))
        claps += [(s.at(a + k, 3) + .01, "clap_dry", .6), (s.at(a + k, 3) + .018, "snare_low", .7)]
        if k in (3, 7):
            hits += [(s.at(a + k, q), n, v) for q, n, v in ((4.5, "tom2", .42), (5, "floor", .5), (5.5, "floor", .58))]
    hits += [(s.at(a), "crash", .34), (s.at(a + 4), "crash2", .3)]  # none on the last chorus: its own swell and drum bring it in, and a crash there was a fright
    x = rock.play(hits, SECONDS, seed=3)
    clap = silence(s.N)
    for t, n, v in claps:
        y = small_kit.hit(n, v, rng)[: round(.2 * SR)]
        put(clap, trim(y, .001, .12), t, -5, .25 if n == "clap_dry" else -.1)
    clap += .6 * room(band(clap, 480, 5600), 1.5, 1.0, 5400)
    snare = fx(x["snare"] + .4 * x["wires"], bell(210, 1.5), shelf(6000, -3))
    return dict(kick=x["kick"], kit=db(-1) * snare + db(-1) * x["toms"] + db(-11) * x["cymbals"] + db(-5) * x["over"] + db(-3) * clap)


def fill():
    """What brings the band back in from the radio: the tom figure from the first version, once before each return."""
    out, rng = silence(s.N), np.random.default_rng(8)
    for bar, hits in ((s.S("everyone") - 1, ((3, .4), (4, .52), (4.5, .5), (5, .66), (5.5, .74))), (s.S("c3") - 1, ())):
        for q, v in hits:
            put(out, small_kit.hit("tom", v, rng), s.at(bar, q), 0, .3 - .12 * q)
            put(out, small_kit.hit("kick_soft", v * .8, rng), s.at(bar, q) + .004, -4)
    return out


CAPO = {"Gb": "1x321x", "Gbadd9": "1x3213", "Db/F": "032010", "Dbadd9": "x32030", "Ebm7": "xx021x", "F7": "020100", "Bbm": "x02210", "Bbm7": "x02010", "Ab": "320033", "Fm/Ab": "322000", "Absus": "3x0013"}
SWAY = [(0, .8, "D", 1), (8, .3, "u", 1), (12, .72, "D", 1), (16, .34, "u", 1), (20, .5, "d", 1), (22, .3, "u", 1)]


def wrist(seed):
    hands = {k: [(0, v)] for k, v in CAPO.items()} | {"Absus": [(0, CAPO["Absus"]), (8, CAPO["Ab"])]}

    def play(bar):
        name, k = s.section(bar)
        if name == "c3" and k < 6:
            return [(q, f * (.8 + .03 * k), w, r) for q, f, w, r in SWAY]
        if name == "everyone":
            return [(q, f * (1.04 + .015 * k), w, r) for q, f, w, r in SWAY]
        if name == "home" and k == 0:
            return [(0, .7, "D", 1)]
    return acoustic.strum(s, {**{c: [(0, "xxxxxx")] for c in s.chords}, **hands}, play, seed=seed, capo=1)


def strum():
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as c:
        a, b = c.map(wrist, (21, 58))
    return a * np.sqrt([1.75, .25]).astype("f") + b * np.sqrt([.25, 1.75]).astype("f")


def push():
    row = []
    a = s.S("everyone")
    for k in range(8):
        r = s.chord(a + k)[0]
        r = r + 12 if r < 29 else r
        after = s.chord(min(a + k + 1, s.total - 1))[0]
        for q, d, v in ((0, 1.4, .8), (1.5, 1.35, .6), (3, 1.4, .72), (4.5, 1.35, .62)):
            row.append((s.at(a + k, q), after if q == 4.5 and k in (3, 7) and after >= 28 else r, d * s.U, v))
    y = instruments.play("bass_electric", row, SECONDS, seed=5, who="push")
    return fx(band(y, 38, 3800), bell(120, 1, .8), bell(700, 1.5, .9), comp(-22, 3, 12, 120))


def violin():
    """She says a thing and it is answered, which nobody did for her in the first verse."""
    v, out = s.S("v2"), silence(s.N)
    row = [(v + 1, 4.0, 68, 2.2, -39), (v + 3, 1.6, 68, 1.7, -39), (v + 3, 3.1, 73, 2.5, -36), (v + 5, 3.2, 73, 1.6, -36), (v + 5, 4.6, 70, 1.5, -37), (v + 6, 0, 68, 2.4, -38), (v + 7, 3.4, 72, 2.4, -36)]
    for j, (bar, q, p, d, g) in enumerate(row):
        near = min((62, 66, 69, 72, 76, 79), key=lambda m: abs(p - m))
        raw, sr = sf.read(BANKS / "bows" / f"vn{near}.flac", dtype="float32")
        long = d * s.U + .25
        i = round((.2 + .05 * (j % 4)) * sr)
        y = soxr.resample(raw[i: i + int(sr * (long * 1.2 + .1))], sr * 2 ** ((p - near) / 12), SR)[: round(long * SR)]
        y = trim(band(y, 166, 4900), min(.35, .3 * long), min(.6, .42 * long))
        put(out, y, s.at(bar, q) - .1, g + 8 - 20 * np.log10(y.std()), .34 + .08 * np.sin(j))
        ledger.note("violin", s.at(bar, q), p, d * s.U)
    return out + .9 * room(out, 2.1, .92, 4550)


def lamp():
    """The headlights are still on. A vibraphone sees them first, and rings her long notes at the end."""
    v, e = s.S("v2"), s.S("everyone")
    row = [(v + 6, 3.05, 68, .42), (v + 6, 3.2, 75, .46), (v + 6, 4.6, 75, .3), (v + 7, 1.5, 68, .28)]
    row += [(e + k, 0, p, .42) for k, p in ((0, 80), (2, 82), (4, 85), (6, 85))]
    y = instruments.play("vibraphone", [(s.at(b, q), p, 2.2, f) for b, q, p, f in row], SECONDS, seed=2, who="lamp")
    y = band(y, 230, 4200)
    return y + .8 * room(y, 2.6, 1.1, 5400)


PLAYERS = dict(first=first, walk=walk, drive=drive, fill=fill, strum=strum, push=push, violin=violin, lamp=lamp)
