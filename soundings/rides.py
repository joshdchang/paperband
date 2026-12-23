"""The other desk: every level drawn as a line, once a millisecond, the way a hand rides a fader.

Hold Still, Leave It On, Honey in the Wires and Gold in the Throat were mixed on it. desk.py is newer and is what a new song starts from. This one
stays for those songs and for anything that needs a curve and not a table: a window that opens over four bars, a stop with its own way of letting go,
a chord drawn in backwards before a drop.

    r = Rides(score)
    r.ride((0, -6), (8, 0))          a level in dB against bars, as gains on the desk's clock
    apply(x, gains)                  that line laid over a sound, in place
    r.plan(x, PLAN, SING)            a whole table of levels against the singer
    r.band(x, g, ...)                everything after the levels: who gives way, where they sit, the rooms, the echo"""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf
from scipy.interpolate import PchipInterpolator
from scipy.signal import butter, sosfiltfilt

from . import BUILD, SR
from .measure import strongest
from .measure import level
from .sound import band, comp, db, fx, limit, put, room, trim

STEP = 48  # gains are drawn once a millisecond and joined with straight lines
RAMP = (np.arange(STEP) / STEP).astype("f")
PIECE = 1 << 17  # work in pieces that stay in the cache


def draw(gain, a, n):
    """Gains on the clock turned into samples a .. a+n (a on the grid)."""
    j, m = a // STEP, -(-n // STEP)
    g = gain[j:j + m + 1]
    return (g[:-1, None] + (g[1:] - g[:-1])[:, None] * RAMP).reshape(-1)[:n, None]


def apply(x, gain, a=0):
    """In place."""
    for i in range(0, len(x), STEP * 2048):
        part = x[i:i + STEP * 2048]
        part *= draw(gain, a + i, len(part))
    return x


def power(x, step):
    """Mean square of each step."""
    m = len(x) // step
    e = np.empty(m, "f")
    for i in range(0, m, 4096):
        q = x[i * step:min(m, i + 4096) * step].reshape(-1, step * 2)
        e[i:i + len(q)] = np.einsum("ij,ij->i", q, q) / (step * 2)
    return e


def held(x):
    """Level of a part while it is actually playing, dB, so that rests do not count."""
    e = power(x, SR // 20)
    e = e[e > e.max() * 10 ** -3.2]
    return 10 * np.log10(e.mean() + 1e-14) if len(e) else -99.


def warp(x, depth, seed, slow=.43, quick=5.1, block=1 << 15):
    """Uneven tape speed, one curve for both channels."""
    r = np.random.default_rng(seed)
    knots = np.arange(0, len(x) / SR + 1, .55)
    drift = r.normal(size=len(knots))
    out = np.empty_like(x)
    for a in range(0, len(x), block):
        n = min(block, len(x) - a)
        t = (a + np.arange(n)) / SR
        d = .0016 * np.sin(2 * np.pi * slow * t + seed) + .0011 * np.interp(t, knots, drift) + .00008 * np.sin(2 * np.pi * quick * t)
        place = np.clip(a + np.arange(n) + depth * d * SR, 0, len(x) - 1.001)
        i = place.astype(np.int64)
        f = (place - i).astype("f")[:, None]
        lo = i[0]
        near = x[lo:i[-1] + 2]
        i -= lo
        out[a:a + n] = near[i] * (1 - f) + near[i + 1] * f
    return out


def tame(x, top):
    """Round off the very tip of a hit so it can be turned up without pricking."""
    return top * np.tanh(x / top)


def open_out(x, width):
    m = x.mean(1, keepdims=True)
    return m + width * (x - m)


def total(mix, leave=()):
    y = np.zeros_like(next(iter(mix.values())))
    for i in range(0, len(y), PIECE):
        for k, v in mix.items():
            if k not in leave:
                y[i:i + PIECE] += v[i:i + PIECE]
    return y


def finish(x, goal, *chain, lead_in=.7, tail=.3):
    """The last step of all these songs: a gentle chain, a soft ceiling twice, then a real one."""
    x = trim(fx(band(x, 27, 18500), *chain), lead_in, tail)
    for _ in range(2):
        x = x * float(db(goal - level(x)))
        for i in range(0, len(x), PIECE):
            x[i:i + PIECE] = 1.35 * np.tanh(x[i:i + PIECE] / 1.35)
        x = limit(x, -1.1, .005, .09)
    return x


def load(name):
    p = BUILD / f"parts/{name}.wav"
    if not p.exists():
        raise SystemExit(f"no stem called {name}: run soundings render first")
    return sf.read(p, dtype="float32", always_2d=True)[0]


def export(slug, x, title):
    p = BUILD / "print" / slug
    p.parent.mkdir(parents=True, exist_ok=True)
    sf.write(p.with_suffix(".wav"), x, SR, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p) + ".wav", "-metadata", "title=" + title, "-b:a", "256k", str(p) + ".mp3"], check=True, timeout=90)


class Rides:
    def __init__(self, score):
        self.score, self.N, self.U = score, score.N, score.U
        self.K = score.N // STEP + 2
        self.clock = np.arange(self.K) * STEP / SR
        self.order = tuple(score.form)

    # lines
    def ones(self):
        return np.ones(self.K, "f")

    def line(self, t, v):
        """Values against seconds, on the clock."""
        return np.interp(self.clock, t, v)

    def ride(self, *points):
        """(bar, dB) joined with straight lines."""
        at = self.score.at
        return np.interp(self.clock, [max(0, at(b)) for b, _ in points], [g for _, g in points]).astype("f")

    def curve(self, *points):
        """The same, but it bends."""
        b, v = zip(*points)
        t = np.array([self.score.at(q) if q else 0 for q in b])
        return PchipInterpolator(t, v)(np.clip(self.clock, t[0], t[-1])).astype("f")

    def step(self, *points):
        """(bar, dB) held until the next one, with a tenth of a bar to get there."""
        out = [(0, points[0][1])]
        for (_, was), (bar, now) in zip(points, points[1:]):
            out += [(bar - .1, was), (bar, now)]
        return out + [(self.score.total, points[-1][1])]

    def follow(self, e, step, fall):
        """The loudness of something (from power, or its root), quick to rise and slow to let go."""
        keep, v, out = np.exp(-step / SR / fall), 0.0, np.empty(len(e))
        for i, q in enumerate(e.tolist()):
            v = max(q, v * keep)
            out[i] = v
        return np.interp(self.clock, (np.arange(len(e)) + .5) * step / SR, out).astype("f")

    def by_section(self, table):
        """{section: dB, or (start, end)} -> gains in dB that change at the section's first beat."""
        t, v = [], []
        for name in self.order:
            a, z = self.score.edges(name)
            t += [a + .01, z]
            v += table[name] if isinstance(table[name], tuple) else (table[name], table[name])
        return np.interp(self.clock, t, v)

    def tones(self, table, worn=()):
        """{part: a function that loads it and shapes it} -> {part: sound}. worn: the ones that go through one old tape together."""
        def one(kv):
            y = kv[1]()
            return kv[0], np.asarray(warp(y, .13, 5) if kv[0] in worn else y, "f")
        with ThreadPoolExecutor(4) as crew:
            return dict(crew.map(one, table.items()))

    # levels
    def plan(self, x, table, sing, ref, lead="lead", ring=()):
        """A table of levels against the singer, who hardly moves herself (sing), turned into gains: ({part: gains}, how loud she is).

        table: {part: {section: dB or (start, end)}}. A section left out is silence. Changes happen in the last eighth before a section, so its first beat
        is already there. A part that is not in the table keeps the level it was played at. ref: the section her own level is read from.
        ring: parts allowed to ring on into a section they are not in."""
        cut = lambda y, name: y[round(self.score.edges(name)[0] * SR):round(self.score.edges(name)[1] * SR)]
        her, g = held(cut(x[lead], ref)), {}
        for k in x:
            row = sing if k == lead else table.get(k)
            if row is None:
                g[k] = self.ones()
                continue
            t, v = [], []
            for name in self.order:
                if name not in row or (have := held(cut(x[k], name))) < -90:
                    continue
                a, z = self.score.edges(name)
                p, q = row[name] if isinstance(row[name], tuple) else (row[name], row[name])
                t += [a - .05, z - .13]
                v += [her + p - have, her + q - have]
            g[k] = np.clip(db(np.interp(self.clock, t, v)), 0, 60).astype("f") if t else np.zeros(self.K, "f")
            for name in self.order:
                if name not in row and k != lead and k not in ring:
                    a, z = self.score.edges(name)
                    first = name == self.order[0]
                    g[k] *= np.interp(self.clock, *(([0, z - .1, z - .05], [0, 0, 1]) if first else ([a - .02, a + .25, z - .1, z - .05], [1, 0, 0, 1]))).astype("f")
        return g, db(her)

    def let_go(self, g, stops, free=()):
        """Everything stops together and is back on the beat. stops: [(starts, silent by, still silent at, back by)] in seconds."""
        hold = self.ones()
        for stop in stops:
            hold = np.minimum(hold, np.interp(self.clock, stop, [1, 0, 0, 1]))
        for k in g:
            if k not in free:
                g[k] = g[k] * hold.astype("f")

    # chords drawn in backwards
    def mixture(self, x, weights, bar, loud, beats=3.4, late=.03):
        """What these parts are playing at a bar, evened out, as the source for a breath in."""
        a, n = round((self.score.at(bar) + late) * SR) // STEP * STEP, round(beats * self.U * SR)
        return sum(w * apply(x[k][a:a + n].copy(), np.full(self.K, loud * db(-6) / max(1e-6, strongest(x[k][a:a + n], .4)), "f")) for k, w in weights.items())

    def backwards(self, out, chord, arrive, beats, gain, pan=0.0, seconds=4.0, beat=0.0, half=False, dark=6500):
        """Breath in: the chord that is about to arrive, heard through the room in reverse. Only its reflections, never its attack. half: up an octave."""
        chord = trim(chord, .06, .5)
        if half:
            chord = chord[::2].copy()
        y = np.pad(chord, ((0, round(5 * SR)), (0, 0))).astype("f")
        y = room(band(y, 230, dark), seconds, 1.15, 5600)
        y = y + .8 * room(y, seconds * .8, .9, 5000)
        n = round(beats * self.U * SR)
        y = trim(y[round(.12 * SR):round(.12 * SR) + n][::-1].copy(), beats * self.U * .6, .03)
        put(out, y * (gain / max(strongest(y, .12), 1e-6)), self.score.at(arrive, beat) - n / SR - .02, 0, pan)

    # rooms
    def send(self, out, amounts, lo, hi, *size):
        y = np.zeros((self.N, 2), "f")
        for k, v in amounts.items():
            for i in range(0, self.N, PIECE):
                y[i:i + PIECE] += v * out[k][i:i + PIECE]
        return room(band(y, lo, hi), *size)

    def throw(self, y, gain, keep=.6, loud=1.4):
        """The end of every line, handed back from the far side, a dotted eighth late, five times. y: the voice, already without its top and bottom."""
        y = apply(y, gain.astype("f")).mean(1)
        z = np.zeros((self.N, 2), "f")
        for j in range(1, 6):
            d = round(.75 * self.U * SR * j)
            z[d:, j % 2] += y[:-d] * keep ** (j - 1)
            z[d:, 1 - j % 2] += y[:-d] * keep ** (j - 1) * .2
        return z * loud

    def band(self, x, g, *, loud, duck, yields, pans, hall, near, echo, rings=(), lead="lead"):
        """Everything after the levels, for a band with a singer in front.

        duck: dB each part leans out of the way of the kick. yields: dB each gives up between 750 and 4300 Hz while there are words. pans, hall, near:
        where they stand and how much of each room. echo: {section: dB} for the ends of her lines. rings: [(from, to, what is left)], how fast the hall
        dies in a stop. loud: how loud she is, from plan(). Returns {part: sound}, rooms and echo included."""
        n = self.N // 240
        beat = np.sqrt(power(x["kick"], 240)) * g["kick"][::5][:n]
        lean = self.follow(np.clip(beat / (np.percentile(beat, 97) + 1e-9), 0, 1) ** 1.5, 240, .085)
        for k, amount in duck.items():
            g[k] = g[k] * db(-amount * lean)
        sung = np.sqrt(power(x[lead], 240)) * g[lead][::5][:n]
        sung = np.clip(20 * np.log10(self.follow(sung, 240, .16) / loud + 1e-6) / 14 + 1.1, 0, 1)
        sung = np.convolve(sung, np.hanning(61) / np.hanning(61).sum(), "same")
        sos = butter(1, [750, 4300], fs=SR, btype="bandpass", output="sos")

        def place(k):
            y = apply(x[k], g[k])
            if k in yields:
                y = y - apply(sosfiltfilt(sos, y, axis=0).astype("f"), (1 - db(-yields[k] * sung)).astype("f"))
            return y * np.sqrt([1 - pans[k], 1 + pans[k]]).astype("f") if k in pans else y
        with ThreadPoolExecutor(4) as crew:
            out = dict(zip(x, crew.map(place, x)))
            far = crew.submit(self.send, out, hall, 250, 7000, 2.1, 1.1, 4600)
            close = crew.submit(self.send, out, near, 170, 8000, .5, .5, 6200)
            back = crew.submit(lambda: self.throw(band(out[lead], 420, 3600), db(self.by_section(echo))))
            rooms = dict(hall=far.result(), near=close.result(), throw=back.result())
        out |= rooms
        still = np.ones(self.K)
        for a, z, left in rings:
            on = (self.clock >= a) & (self.clock < z)
            still[on] = left ** ((self.clock[on] - a) / (z - a))
        apply(out["hall"], still.astype("f"))
        apply(out["near"], np.full(self.K, db(-5), "f"))
        return out

    def together(self, x, g, *, stops, duck, pans, hall, near, lean_on, squeeze, lean, smack, smacked, room_of, echo, also, wide, narrow, shut, off, left, floor, lead="lead"):
        """Everything after the levels, for a small band in one place: the early versions of Leave It On.

        stops: [(bar, beats before it)] where the band lets go. floor: what is left of the squeezed copy in a stop; left: of the hall.
        lean_on, squeeze, lean: a hard-squeezed copy of these parts tucked under them, and how loud, as (bar, dB) steps.
        smack, smacked, room_of: how much of each drum goes to one short room, how loud it is, and its (top, seconds, size, dark).
        echo, also: the ends of her lines, as steps, and other parts that are in it. wide, narrow: how wide it all is, and the parts that stay in the middle.
        shut: the parts heard through a wall for the first four bars. off: (seconds, fade), when everything but the light stops."""
        at, S, n = self.score.at, self.score.S, self.N // 240
        kick = np.sqrt(power(x["kick"], 240)) * g["kick"][::5][:n]
        lean_ = self.follow(np.clip(kick / .2, 0, 1), 240, .13)
        for k, amount in duck.items():
            g[k] = g[k] * db(-amount * lean_)

        def finish_(k):
            y = apply(x[k], g[k])
            return y * np.sqrt([1 - pans[k], 1 + pans[k]]).astype("f") if k in pans else y
        a, z = (round(at(S(q)) * SR) for q in ("c2", "bridge"))

        def pressed():
            y = total({k: out[k] for k in lean_on})
            y *= float(db(-18 - level(y[a:z])))
            y = fx(y, *squeeze)
            return apply(y, db(self.ride(*self.step(*lean)) + level(total({k: out[k] for k in lean_on})[a:z]) - level(y[a:z])).astype("f"))

        def struck():
            top, *size = room_of
            y = room(band(sum(v * out[k] if v != 1 else out[k] for k, v in smack.items()), 110, top), *size)
            y *= float(db(-18 - level(y[a:z])))
            y = fx(y, comp(-28, 6, 3, 90))
            return apply(y, db(self.ride(*self.step(*smacked)) + level(out["snare"][a:z]) - level(y[a:z]) - 1).astype("f"))
        with ThreadPoolExecutor(4) as crew:
            out = dict(zip(x, crew.map(finish_, x)))
            jobs = dict(hall=crew.submit(self.send, out, hall, 250, 6000, 2.4, 1.1, 4200), near=crew.submit(self.send, out, near, 170, 8000, .45, .4, 6200),
                        throw=crew.submit(lambda: self.throw(band(sum((v * out[k] for k, v in also.items()), out[lead]), 420, 3200), db(self.ride(*self.step(*echo))), .62, 1.5)), lean=crew.submit(pressed), smack=crew.submit(struck))
            out |= {k: j.result() for k, j in jobs.items()}
        still = np.ones(self.K)
        for bar, beat in stops:
            p, q = at(bar, beat), at(bar)
            on = (self.clock >= p) & (self.clock < q)
            still[on] = left ** ((self.clock[on] - p) / (q - p))
        apply(out["hall"], still.astype("f"))
        apply(out["lean"], np.where(still < 1, floor, 1).astype("f"))
        apply(out["smack"], (still ** 2).astype("f"))
        apply(out["near"], np.full(self.K, db(-5), "f"))
        out["throw"][:] = apply(out["throw"], (.35 + .65 * still).astype("f"))
        opening = self.curve((0, 0), (1, .1), (2, .35), (3, .8), (3.7, 1), (self.score.total, 1))
        e = round(at(S("v1")) * SR) // STEP * STEP
        for k in shut:
            y = out[k][:e]
            w = draw(opening, 0, e)
            out[k][:e] = band(y, 40, 1100, 1) * (1 - w) + y * w
        for k, y in out.items():
            if k != "light":
                apply(y, self.line([off[0], off[0] + off[1]], [1, 0]).astype("f"))
        broad = self.line(*zip(*[(max(0, at(b)), v) for b, v in self.step(*wide)])).astype("f")
        for k, y in out.items():
            if k not in narrow:
                m = y.mean(1, keepdims=True)
                y -= m
                apply(y, broad)
                y += m
        return out

    # out of the room
    def print(self, slug, title, mix, voices, master, final=False, quiet=-13):
        """The song, and with final the band without the singers. master(sound, goal) is the song's own last step."""
        jobs = [(slug, (), {}, title)] + ([(slug + "-band-only", voices, dict(goal=quiet), title + " (band only)")] if final else [])

        def one(job):
            y = master(total(mix, job[1]), **job[2])
            export(job[0], y, job[3])
            return y
        with ThreadPoolExecutor(2) as crew:
            y = list(crew.map(one, jobs))[0]
        (BUILD / "form.json").write_text(json.dumps({k: self.score.edges(k) for k in self.order}))
        return y

    def report(self, mix, y, voices, groups=None):
        """How loud each section is, and whether she is on top of the band where words live."""
        groups = groups or {}
        her = band(sum(mix[k] for k in voices if k in mix), 500, 4000)
        rest = band(total(mix, voices), 500, 4000)
        a, b, lead = power(her, 480), power(rest, 480), power(mix[voices[0]], 480)
        print("section   loud | voice over band 500-4k Hz, how often on top" + (" | " + " ".join(f"{k:>7s}" for k in groups) if groups else ""))
        for name in self.order:
            i, j = (round(t * 100) for t in self.score.edges(name))
            part = y[i * 480:j * 480]
            on = lead[i:j] > max(1e-10, lead[i:j].max() * .02)
            says = f"{10 * np.log10(a[i:j][on].mean() / (b[i:j][on].mean() + 1e-15)):+5.1f} dB {100 * np.mean(a[i:j][on] > b[i:j][on]):3.0f}%" if on.sum() > 50 else "      -      "
            print(f"{name:8s} {20 * np.log10(part.std() + 1e-9):6.1f} | {says}" + (" | " + " ".join(f"{held(sum(mix[k][i * 480:j * 480] for k in v if k in mix)):7.0f}" for v in groups.values()) if groups else ""))
        print(f"loudness {level(y):.1f}")
