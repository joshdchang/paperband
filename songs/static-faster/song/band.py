"""Slow on top, quick underneath. The picked guitar runs in eighths from the first second and never stops; it is the hi-hat. The drums are few, clean
and short: feet on the beat, one snare a bar. Everything else is long: a low note a bar, a cello, a vibraphone."""
import numpy as np
import soundfile as sf
import soxr

from paperband import BANKS
from paperband import ledger
from paperband.instruments import big_kit as rock
from paperband.instruments.guitar import acoustic
from paperband import SR, instruments
from paperband.sound import band, bell, comp, db, fx, put, room, shelf, silence, trim
from paperband.instruments import small_kit
from .score import SCORE as s

SECONDS = s.N / SR
# shapes a half step below where they sound: capo on the first fret
CAPO = {"Gb": "1x3211", "Gbadd9": "1x3213", "Gb6": "1x3231", "Db/F": "032010", "Dbadd9": "x32030", "Db": "x32010", "Ebm7": "xx0211", "F7": "020100", "Bbm": "x02210", "Bbm7": "x02010", "Ab": "320033", "Ab6": "320000", "Fm/Ab": "322000", "Absus": "3x0013"}
LOW = {"Gb": "6", "Gbadd9": "6", "Gb6": "6", "Db/F": "5", "Dbadd9": "5", "Db": "5", "Ebm7": "4", "F7": "6", "Bbm": "5", "Bbm7": "5", "Ab": "6", "Ab6": "6", "Fm/Ab": "6", "Absus": "6"}
HANDS = {k: [(0, v)] for k, v in CAPO.items()}


def fingers():
    """The runner. Thumb on one, the "and" of two and four; the top string changes its mind every other bar."""
    def play(bar):
        name, k = s.section(bar)
        if name == "home" and k == 1:
            return [(0, 26, "5432", 0)]
        f = {"open": .84 + .04 * k, "v1": .92, "c1": 1.1, "they hum": .96 + .02 * k, "c3": 1.16, "home": .9}[name]
        low = LOW[s.bars[bar]]
        way = [(0, 34, low), (2, 21, "3"), (4, 25, "2"), (6, 30, low if low == "4" else "4"), (8, 23, "2"), (10, 20, "3"), (12, 28, "1" if k % 2 else "2"), (14, 21, "3")]
        if k % 4 == 3:
            way[6], way[7] = (12, 27, "2"), (14, 24, "1")
        return [(six, v * f, path, 0) for six, v, path in way]
    return acoustic.picked(s, HANDS, play, seed=4, capo=1)


OPEN_TOP = HANDS | {"Gb": [(0, "1x321x")], "Gb6": [(0, "1x323x")], "Ebm7": [(0, "xx021x")]}  # without the string that rubs against her F


def second():
    """Another pair of hands on the other side, higher, only between the runner's beats. It comes in half way through each big part."""
    up = {"Gb": "xx3211", "Gbadd9": "xx3213", "Gb6": "xx3231", "Db/F": "xx5553", "Dbadd9": "xx5553", "Db": "xx5553", "Ebm7": "xx7565", "F7": "xx7685", "Bbm": "xx7555", "Bbm7": "xx7585", "Ab": "xx5433", "Ab6": "xx5430", "Fm/Ab": "xx5453", "Absus": "xx5533"}

    def play(bar):
        name, k = s.section(bar)
        if (name == "c1" and k >= 4) or (name == "they hum" and 2 <= k < 7) or name == "c3":
            f = 1.0 if name == "c3" else .84
            return [(2, 20 * f, "2", 0), (6, 24 * f, "3", 0), (10, 21 * f, "2", 0), (14, 23 * f, "4" if k % 2 else "3", 0)]
    return acoustic.picked(s, {k: [(0, v)] for k, v in up.items()}, play, seed=9, capo=1)


def wrist(seed):
    def play(bar):
        name, k = s.section(bar)
        if name == "c3" or (name == "c1" and k >= 4):
            f = 1.0 if name == "c3" else .8
            return [(0, .8 * f, "D", 1), (6, .4 * f, "u", 1), (8, .66 * f, "D", 1), (12, .5 * f, "d", 1), (14, .34 * f, "u", 1)]
        if name == "home" and k == 0:
            return [(0, .66, "D", 1)]
    return acoustic.strum(s, OPEN_TOP, play, seed=seed, capo=1)


def strum():
    a, b = wrist(21), wrist(58)
    return a * np.sqrt([1.8, .2]).astype("f") + b * np.sqrt([.2, 1.8]).astype("f")


def drums():
    """No cymbal is ever left ringing and nothing plays between the hits: the top has to clear."""
    rng, hits, soft, claps = np.random.default_rng(12), [], [], []
    for bar in range(s.total):
        name, k = s.section(bar)
        H = lambda q, n, v: hits.append((s.at(bar, q) + rng.normal(0, .002), n, float(np.clip(v * rng.uniform(.95, 1.05), .05, 1))))
        X = lambda q, n, v: soft.append((s.at(bar, q) + rng.normal(0, .002), n, float(np.clip(v * rng.uniform(.95, 1.05), .05, 1))))
        if name == "open" and k == 3:
            X(3.5, "kick_soft", .4)
        elif name == "v1":
            for q in range(4):
                X(q, "kick_soft", (.66, .5, .6, .5)[q] + .012 * k)
            if k % 2:
                X(3.5, "kick_soft", .36)
        elif name in ("c1", "c3"):
            big = name == "c3"
            if k == 7 and big:
                H(0, "kick", .85)
                continue
            for q, v in ((0, .9), (1, .6), (1.5, .5), (3, .66), *(((3.5, .5),) if k % 2 else ())):
                H(q, "kick", v)
            H(2, "snare", .78 + .06 * big), H(2, "kick", .5)
            claps.append((s.at(bar, 2) + .008, "clap_dry", .62 + .1 * big))
            claps.append((s.at(bar, 2) + .012, "snare_low", .7))
            if big and k % 4 == 3:
                H(3, "tom2", .46), H(3.5, "floor", .56)
        elif name == "they hum":
            if k < 7:
                for q in range(4):
                    X(q, "kick_soft", (.6, .44, .54, .46)[q] + .03 * k)
            if k >= 4:  # it gathers on low drums, not on a snare roll
                for e in range(8 if k < 7 else 6):
                    H(e / 2, "floor" if e % 4 else "tom2", .2 + .055 * (k - 4) + .06 * (e % 2 == 0))
    x = rock.play(hits, SECONDS, seed=3)
    small = small_kit.play(soft, SECONDS, seed=5)
    clap = silence(s.N)
    for t, n, v in claps:
        put(clap, trim(small_kit.hit(n, v, rng)[: round(.16 * SR)], .001, .1), t, -5, .2 if n == "clap_dry" else -.1)
    snare = fx(x["snare"], bell(200, 2), shelf(6500, -3))
    return dict(kick=x["kick"], foot=fx(small["kick"], bell(62, 2), shelf(2500, -4)), snare=snare + db(-2) * band(clap, 180, 7000), toms=x["toms"])


def bass():
    row, end = [], s.S("home")
    for bar in range(s.total):
        name, k = s.section(bar)
        r = s.chord(bar)[0]
        r = r + 12 if r < 28 else r
        if name == "c1" or (name == "they hum" and k >= 4 and k < 7):
            row.append((s.at(bar), r, s.long(bar, 0, 3.7), .7))
        elif name == "c3":
            for q, d, v in ((0, 1.4, .82), (1.5, .95, .6), (2.5, 1.4, .72)):
                row.append((s.at(bar, q), r, s.long(bar, q, d), v))
        elif name == "home" and k == 0:
            row.append((s.at(bar), r, s.long(bar, 0, 3.8), .6))
    y = instruments.play("bass_electric", row, SECONDS, seed=5, who="bass")
    return fx(band(y, 36, 3000), bell(75, 2, .8), bell(700, 1, .9), comp(-22, 3, 12, 120))


def bowed(row, files, prefix, low, high):
    """(bar, beat, midi, beats long, dB), each from the nearest recorded note."""
    out = silence(s.N)
    for j, (bar, q, p, d, g) in enumerate(row):
        near = min(files, key=lambda m: abs(p - m))
        raw, sr = sf.read(BANKS / "bows" / f"{prefix}{near}.flac", dtype="float32")
        long = s.long(bar, q, d) + .22
        i = round((.18 + .05 * (j % 4)) * sr)
        y = soxr.resample(raw[i: i + int(sr * (long * 1.2 + .1))], sr * 2 ** ((p - near) / 12), SR)[: round(long * SR)]
        y = trim(band(y, low, high), min(.3, .3 * long), min(.5, .4 * long))
        put(out, y, s.at(bar, q) - .09, g - 20 * np.log10(y.std()), .12 + .06 * np.sin(j))
        ledger.note(prefix, s.at(bar, q), p, s.long(bar, q, d))
    return out


def cello():
    a, h, c, o = s.S("c1"), s.S("they hum"), s.S("c3"), s.S("home")
    row = [(s.S("v1") + k, 0, p, 4, -33) for k, p in ((4, 54), (5, 53), (6, 56), (7, 56))]
    row += [(a + k, 0, p, 4, -30) for k, p in enumerate((54, 54, 53, 56, 58, 58, 57, 58))]
    row += [(h + k, 0, p, 4, -28) for k, p in enumerate((58, 60, 61, 60, 58, 56, 54, 56))]
    row += [(c + k, 0, p, 4, -28) for k, p in enumerate((54, 54, 53, 56, 58, 58, 57, 58))]
    row += [(o, 0, 54, 4, -30), (o + 1, 0, 53, 4, -32)]
    y = bowed(row, (43, 47, 50, 53, 57, 60, 64, 67), "vc", 75, 4200)
    return y + .5 * room(y, 1.9, .9, 4200)


def lamp():
    """A soft vibraphone: it answers her in the verse, and rings the top of each second chord after that."""
    v, h, c, o = s.S("v1"), s.S("they hum"), s.S("c3"), s.S("home")
    row = [(s.S("open") + 1, 2, 68, .34), (s.S("open") + 3, 2, 72, .34), (v + 1, 3, 72, .34), (v + 3, 2.5, 68, .34), (v + 3, 3, 73, .4), (v + 5, 3, 73, .34), (v + 7, 2.5, 72, .36), (v + 7, 3, 75, .4)]
    row += [(h + k, 0, p, .42) for k, p in ((0, 80), (2, 77), (4, 82), (6, 78))] + [(c + k, 0, p, .42) for k, p in ((0, 82), (2, 80), (4, 78), (6, 81))] + [(o + 1, 0, 80, .36), (o + 1, .5, 85, .3)]
    y = band(instruments.play("vibraphone", [(s.at(b, q), p, 1.8, f) for b, q, p, f in row], SECONDS, seed=2, who="lamp"), 230, 4200)
    return y + .7 * room(y, 2.4, 1.1, 5000)


PLAYERS = dict(fingers=fingers, second=second, strum=strum, drums=drums, bass=bass, cello=cello, lamp=lamp)
