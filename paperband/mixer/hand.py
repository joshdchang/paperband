"""Levels drawn by hand, a line each, once a millisecond, the way a hand rides a fader.

For a mix that needs curves and not a table: a window that opens over four bars, a stop with its own way of letting go, a chord drawn in backwards before a drop.

    r = Hand(score)
    r.lay(x, db(r.ride((0, -6), (8, 0))))      a level in dB against bars, laid over a sound
    r.plan(x, PLAN, SING, "c1")                a whole table of levels against the singer
    r.band(x, g, ...)  r.together(x, g, ...)   everything after the levels: who gives way, where they stand, the rooms, the echo"""
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from .. import SR
from ..measure import held, level, power, strongest
from ..sound import band, comp, db, fx, put, room, silence, stand, trim, warp
from .console import Console, export, pair, total
from .rooms import Room

STEP = 48


class Hand(Console):
    def __init__(self, score):
        super().__init__(score, STEP)

    # its lines are as fine as the sound they go over: 32 bits, all the way through
    def ride(self, *points):
        return super().ride(*points).astype("f")

    def bend(self, *points):
        return super().bend(*points).astype("f")

    def follow(self, e, fall, step=None):
        return super().follow(e, fall, step).astype("f")

    def tones(self, table, worn=()):
        """{part: a function that loads it and shapes it} -> {part: sound}. worn: the ones that go through one old tape together."""
        def one(kv):
            y = kv[1]()
            return kv[0], np.asarray(warp(y, .13, 5) if kv[0] in worn else y, "f")
        with ThreadPoolExecutor(4) as crew:
            return dict(crew.map(one, table.items()))

    # levels
    def plan(self, x, table, sing, ref, lead="lead", ring=()):
        """A table of levels against the singer, who hardly moves (sing), turned into lines: ({part: line}, how loud the singer is).

        table: {part: {section: dB or (start, end)}}. A section left out is silence. Changes happen in the last eighth before a section, so its first beat
        is already there. A part that is not in the table keeps the level it was played at. ref: the section the singer's own level is read from.
        ring: parts allowed to ring on into a section they are not in."""
        loud = lambda y: held(y, SR // 20, 32)
        her, g = loud(self.cut(x[lead], ref)), {}
        for k in x:
            row = sing if k == lead else table.get(k)
            if row is None:
                g[k] = self.flat()
                continue
            t, v = [], []
            for name in self.order:
                if name not in row or (have := loud(self.cut(x[k], name))) < -90:
                    continue
                a, z = self.score.edges(name)
                p, q = pair(row[name])
                t += [a - .05, z - .13]
                v += [her + p - have, her + q - have]
            g[k] = np.clip(db(self.line(t, v)), 0, 60).astype("f") if t else self.flat(0)
            for name in self.order:
                if name not in row and k != lead and k not in ring:
                    a, z = self.score.edges(name)
                    first = name == self.order[0]
                    g[k] *= self.line(*(([0, z - .1, z - .05], [0, 0, 1]) if first else ([a - .02, a + .25, z - .1, z - .05], [1, 0, 0, 1]))).astype("f")
        return g, db(her)

    def let_go(self, g, stops, free=()):
        """Everything stops together and is back on the beat. stops: [(starts, silent by, still silent at, back by)] in seconds."""
        hold = self.flat()
        for stop in stops:
            hold = np.minimum(hold, self.line(stop, [1, 0, 0, 1]))
        for k in g:
            if k not in free:
                g[k] = g[k] * hold.astype("f")

    def kick(self, x, g):
        """How hard the kick is hitting, every 5 ms."""
        return self.heard(x["kick"], g["kick"])

    def heard(self, y, line, step=240):
        """How loud something is under its line, every `step` samples."""
        return np.sqrt(power(y, step)) * line[:: step // STEP][: self.N // step]

    # chords drawn in backwards
    def mixture(self, x, weights, bar, loud, beats=3.4, late=.03):
        """What these parts are playing at a bar, evened out, as the source for a breath in."""
        a, n = round((self.score.at(bar) + late) * SR) // STEP * STEP, round(beats * self.U * SR)
        return sum(w * self.lay(x[k][a: a + n].copy(), self.flat(loud * db(-6) / max(1e-6, strongest(x[k][a: a + n], .4)))) for k, w in weights.items())

    def backwards(self, out, chord, arrive, beats, gain, pan=0.0, seconds=4.0, beat=0.0, half=False, dark=6500):
        """Breath in: the chord that is about to arrive, heard through the room in reverse. Only its reflections, never its attack. half: up an octave."""
        chord = trim(chord, .06, .5)
        if half:
            chord = chord[::2].copy()
        y = np.pad(chord, ((0, round(5 * SR)), (0, 0))).astype("f")
        y = room(band(y, 230, dark), seconds, 1.15, 5600)
        y = y + .8 * room(y, seconds * .8, .9, 5000)
        n = round(beats * self.U * SR)
        y = trim(y[round(.12 * SR): round(.12 * SR) + n][::-1].copy(), beats * self.U * .6, .03)
        put(out, y * (gain / max(strongest(y, .12), 1e-6)), self.score.at(arrive, beat) - n / SR - .02, 0, pan)

    def throw(self, y, line, keep=.6, loud=1.4):
        """The end of every line, handed back from the far side, a dotted eighth late, five times. y: the voice, already without its top and bottom."""
        y, z = self.lay(y, line.astype("f")).mean(1), silence(self.N)
        for j in range(1, 6):
            d = round(.75 * self.U * SR * j)
            z[d:, j % 2] += y[:-d] * keep ** (j - 1)
            z[d:, 1 - j % 2] += y[:-d] * keep ** (j - 1) * .2
        return z * loud

    # everything after the levels
    def band(self, x, g, *, loud, duck, yields, pans, hall, near, echo, rings=(), lead="lead"):
        """For a band with a singer in front.

        duck: dB each part leans out of the way of the kick. yields: dB each gives up between 750 and 4300 Hz while there are words. pans, hall, near:
        where they stand and how much of each room. echo: {section: dB} for the ends of the singer's lines. rings: [(from, to, what is left)], how fast the
        hall dies in a stop. loud: how loud the singer is, from plan(). Returns {part: sound}, rooms and echo included."""
        beat = self.kick(x, g)
        lean = self.follow(np.clip(beat / (np.percentile(beat, 97) + 1e-9), 0, 1) ** 1.5, .085, 240)
        for k, amount in duck.items():
            g[k] = g[k] * db(-amount * lean)
        sung = self.words(self.follow(self.heard(x[lead], g[lead]), .16, 240), loud, 61)

        def place(k):
            y = self.lay(x[k], g[k])
            if k in yields:
                y = self.give_way(y, yields[k], sung, [750, 4300])
            return stand(y, pans[k]) if k in pans else y
        with ThreadPoolExecutor(4) as crew:
            out = dict(zip(x, crew.map(place, x)))
            jobs = dict(hall=crew.submit(Room(2.1, 1.1, 4600, 250, 7000).fed, out, hall, self.N), near=crew.submit(Room(.5, .5, 6200, 170, 8000).fed, out, near, self.N),
                        throw=crew.submit(lambda: self.throw(band(out[lead], 420, 3600), db(self.by_section(echo, ready=-.01, out=0)))))
            rooms = {k: j.result() for k, j in jobs.items()}
        out |= rooms
        self.lay(out["hall"], self.dying(rings).astype("f"))
        self.lay(out["near"], self.flat(db(-5)))
        return out

    def together(self, x, g, *, stops, duck, pans, hall, near, lean_on, squeeze, lean, smack, smacked, room_of, echo, also, wide, narrow, shut, off, left, floor, lead="lead"):
        """For a small band in one place.

        stops: [(bar, beats before it)] where the band lets go. floor: what is left of the squeezed copy in a stop; left: of the hall.
        lean_on, squeeze, lean: a hard-squeezed copy of these parts tucked under them, and how loud, as (bar, dB) steps.
        smack, smacked, room_of: how much of each drum goes to one short room, how loud it is, and its (top, seconds, size, dark).
        echo, also: the ends of the singer's lines, as steps, and other parts that are in it. wide, narrow: how wide it all is, and the parts that stay in the middle.
        shut: the parts heard through a wall for the first four bars. off: (seconds, fade), when everything but the light stops."""
        at, S = self.score.at, self.score.S
        steps = lambda rows: self.ride(*self.held(*rows))
        beat = self.follow(np.clip(self.kick(x, g) / .2, 0, 1), .13, 240)
        for k, amount in duck.items():
            g[k] = g[k] * db(-amount * beat)

        def place(k):
            y = self.lay(x[k], g[k])
            return stand(y, pans[k]) if k in pans else y
        a, z = (round(at(S(q)) * SR) for q in ("c2", "bridge"))

        def pressed():
            y = total({k: out[k] for k in lean_on})
            y *= float(db(-18 - level(y[a:z])))
            y = fx(y, *squeeze)
            return self.lay(y, db(steps(lean) + level(total({k: out[k] for k in lean_on})[a:z]) - level(y[a:z])).astype("f"))

        def struck():
            top, *size = room_of
            y = Room(*size, 110, top)(sum(v * out[k] if v != 1 else out[k] for k, v in smack.items()))
            y *= float(db(-18 - level(y[a:z])))
            y = fx(y, comp(-28, 6, 3, 90))
            return self.lay(y, db(steps(smacked) + level(out["snare"][a:z]) - level(y[a:z]) - 1).astype("f"))
        with ThreadPoolExecutor(4) as crew:
            out = dict(zip(x, crew.map(place, x)))
            jobs = dict(hall=crew.submit(Room(2.4, 1.1, 4200, 250, 6000).fed, out, hall, self.N), near=crew.submit(Room(.45, .4, 6200, 170, 8000).fed, out, near, self.N),
                        throw=crew.submit(lambda: self.throw(band(sum((v * out[k] for k, v in also.items()), out[lead]), 420, 3200), db(steps(echo)), .62, 1.5)), lean=crew.submit(pressed), smack=crew.submit(struck))
            out |= {k: j.result() for k, j in jobs.items()}
        still = self.dying([(at(bar, beat), at(bar), left) for bar, beat in stops])
        self.lay(out["hall"], still.astype("f"))
        self.lay(out["lean"], np.where(still < 1, floor, 1).astype("f"))
        self.lay(out["smack"], (still ** 2).astype("f"))
        self.lay(out["near"], self.flat(db(-5)))
        self.lay(out["throw"], (.35 + .65 * still).astype("f"))
        opening = self.bend((0, 0), (1, .1), (2, .35), (3, .8), (3.7, 1), (self.score.total, 1))
        e = round(at(S("v1")) * SR) // STEP * STEP
        w = self.curve(opening)[:e]
        for k in shut:
            y = out[k][:e]
            out[k][:e] = band(y, 40, 1100, 1) * (1 - w) + y * w
        for k, y in out.items():
            if k != "light":
                self.lay(y, self.line([off[0], off[0] + off[1]], [1, 0]).astype("f"))
        broad = steps(wide)
        for k, y in out.items():
            if k not in narrow:
                m = y.mean(1, keepdims=True)
                y -= m
                self.lay(y, broad)
                y += m
        return out

    # out of the room
    def print(self, slug, title, mix, voices, master, quiet=-13):
        """The song, and with final the band without the singers. master(sound, goal) is the song's own last step."""
        jobs = [(slug, (), {}, title)] + ([(slug + "-band-only", voices, dict(goal=quiet), title + " (band only)")] if self.final() else [])

        def one(job):
            y = master(total(mix, job[1]), **job[2])
            export(job[0], y, job[3])
            return y
        with ThreadPoolExecutor(2) as crew:
            y = list(crew.map(one, jobs))[0]
        self.note_form()
        return y

    def report(self, mix, y, voices, groups=None):
        """How loud each section is, and whether the singer is on top of the band where words live."""
        groups = groups or {}
        her = band(sum(mix[k] for k in voices if k in mix), 500, 4000)
        rest = band(total(mix, voices), 500, 4000)
        a, b, lead = power(her, 480), power(rest, 480), power(mix[voices[0]], 480)
        print("section   loud | voice over band 500-4k Hz, how often on top" + (" | " + " ".join(f"{k:>7s}" for k in groups) if groups else ""))
        for name in self.order:
            i, j = (round(t * 100) for t in self.score.edges(name))
            part = y[i * 480: j * 480]
            on = lead[i:j] > max(1e-10, lead[i:j].max() * .02)
            says = f"{10 * np.log10(a[i:j][on].mean() / (b[i:j][on].mean() + 1e-15)):+5.1f} dB {100 * np.mean(a[i:j][on] > b[i:j][on]):3.0f}%" if on.sum() > 50 else "      -      "
            print(f"{name:8s} {20 * np.log10(part.std() + 1e-9):6.1f} | {says}" + (" | " + " ".join(f"{held(sum(mix[k][i * 480: j * 480] for k in v if k in mix), SR // 20, 32):7.0f}" for v in groups.values()) if groups else ""))
        print(f"loudness {level(y):.1f}")
