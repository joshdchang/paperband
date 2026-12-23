"""The mixing desk. A song gives it tables (song/mix.py); it turns them into levels.

The idea: the singer hardly moves, and everything else is set against the singer, section by section, in dB, both measured while they are
playing. On top of that:
  - guitars and keys give up 650-4500 Hz only while there is singing, because overall level hides masking
  - bass and guitars dip a little under each kick
  - real stops, where nothing rings through
  - one last hand (FADE) that lets the quiet parts be quiet, so that the loud ones are
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, welch

from . import BUILD, SR
from .measure import level
from .sound import band, bell, comp, db, fx, limit, put, room, trim

STEP = 480  # 10 ms
GONE = -90  # not in this section
WAY = [650, 4500]


def power(x):
    m = len(x) // STEP
    y = x[: m * STEP].reshape(m, -1)
    return np.einsum("ij,ij->i", y, y) / (2 * STEP)


def held(x):
    """Level while it is actually playing, dB."""
    e = power(x)
    return -99. if not len(e) or e.max() < 1e-12 else 10 * np.log10(e[e > e.max() * 10 ** -2.6].mean() + 1e-14)


def pair(v):
    return v if isinstance(v, tuple) else (v, v)


class Part:
    """Some sections in a row of a song, with their own zero: the same questions a Score answers, only sooner. soundings mix pre..chorus"""

    def __init__(self, score, first, last):
        names = list(score.form)
        keep = names[names.index(first): names.index(last) + 1]
        self.whole, self.form = score, {k: score.form[k] for k in keep}
        self.skip = round(max(0, score.edges(first)[0] - (score.lead if first == names[0] else 0)) * SR)
        self.N = min(score.N, round((score.edges(last)[1] + (9 if last == names[-1] else 0)) * SR)) - self.skip
        self.U, self.S, self.section, self.total = score.U, score.S, score.section, score.total

    def at(self, bar, beat=0.0):
        return self.whole.at(bar, beat) - self.skip / SR

    def edges(self, name):
        a, z = self.whole.edges(name)
        return a - self.skip / SR, z - self.skip / SR


class Desk:
    def __init__(self, score, bus, plan, *, sing=None, fade=None, tone=None, pan=None, yields=None, hall=None, near=None, stops=(), asis=("drums", "world"),
                 lead="lead", loud=None, duck=None, throw=-13, goal=-9.6, treat=None, crew=("crew",), sides=1.0, wide=None, wide_from=220, clear=None, lifts=None):
        """bus: {bus: {stem: dB against its neighbours}}. plan: {bus: {section: dB against the singer, or (start, end)}}; a section left out is GONE.
        A bus that is not in plan keeps the levels it was recorded at (.1 rms is about as loud as the singer) plus its dB.
        asis: buses whose stems keep their own balance instead of being evened out first. crew: buses that are also voices.
        yields: {stem: dB it gives up while somebody sings}. sides: how much of that it gives up at the edges, where she is not standing; 1 is as much as in the middle,
        .3 leaves guitars wide and loud around her. wide: {stem: dB} lifts what a stem has at the edges, which makes a song bigger without burying anybody. stops: [(bar, beat, beats of nothing)]. loud: the section the stems are evened out in.
        wide_from: the lowest Hz that is lifted at the edges. Records are wide from 125 Hz up.
        clear: {bus: dB} how far a bus gets out of the way of every kick, snare, clap and tom, and comes back within a tenth of a second. It is why hits on a record stand
        10 dB over the band and the middle clears after them; without it everything smears together, which he heard as "cluttered", then as "poor production".
        lifts: {stem: [(bar, dB)]}, one bar at a time, from the rows ending in ~ on a song's page (sheet.py).
        treat: a function (x, desk) for anything only this song does, called after the levels are set."""
        part = next((q for q in sys.argv[1:] if ".." in q), None)
        self.skip = 0
        if part:
            score = Part(score, *part.split(".."))
            self.skip = score.skip
            plan = {b: {k: v for k, v in row.items() if k in score.form} for b, row in plan.items()}
            stops = [r for r in stops if any(a <= r[0] < a + n for a, n in score.form.values())]
        self.part, self.memory = part, BUILD / "held.json"
        self.score, self.bus, self.plan, self.lead = score, bus, plan, lead
        self.sing, self.fade, self.tone, self.pan = sing or {}, fade or {}, tone or {}, pan or {}
        self.yields, self.hall, self.near, self.stops, self.asis = yields or {}, hall or {}, near or {}, stops, asis
        self.duck = duck if duck is not None else dict(bass=3.0, guitars=1.5)
        self.loud, self.throw, self.goal, self.treat = loud or max(score.form, key=lambda k: score.form[k][1]), throw, goal, treat
        self.names = [k for b in bus.values() for k in b]
        assert len(set(self.names)) == len(self.names), "a stem can only be in one bus"
        for b, row in plan.items():
            assert b in bus, f"plan has a bus the desk does not: {b}"
            assert not (odd := set(row) - set(score.form)), f"{b}: no such section {odd}"
        self.sides, self.wide, self.wide_from, self.clear, self.lifts = sides, wide or {}, wide_from, clear or {}, lifts or {}
        self.voices = [k for k in (lead, *(s for b in crew for s in bus.get(b, {})), "throw") if k]
        self.beats = {k: max(pair(v)) for k, v in plan.get("drums", {}).items()}  # where the drums are loudest is where a chorus is
        self.clock = np.arange(score.N // STEP + 2) * STEP / SR
        self.order = tuple(score.form)
        self.x = {}

    # helpers
    def cut(self, y, name):
        a, z = self.score.edges(name)
        return y[round(a * SR): round(z * SR)]

    def curve(self, g):
        # straight lines between breakpoints 10 ms apart, a block at a time: the same numbers as np.interp, many times faster
        g = np.asarray(g, "f")
        m = self.score.N // STEP + 1
        up = np.arange(STEP, dtype="f") / STEP
        return (g[:m, None] + (g[1:m + 1] - g[:m])[:, None] * up).reshape(-1)[: self.score.N, None]

    def follow(self, e, fall):
        k, v, out = np.exp(-STEP / SR / fall), 0., np.empty(len(e))
        for i, q in enumerate(e.tolist()):
            v = max(q, v * k)
            out[i] = v
        return np.interp(self.clock, (np.arange(len(e)) + .5) * STEP / SR, out)

    def load(self, name):
        if late := sorted(p.stem for p in (BUILD / "parts").glob("*.unfinished")):
            raise SystemExit(f"the last render of {', '.join(late)} did not finish, so its stem is an old one: soundings render {' '.join(late)}")
        p = BUILD / f"parts/{name}.wav"
        if not p.exists():
            raise SystemExit(f"no stem called {name}: run soundings render first")
        whole = getattr(self.score, "whole", self.score)
        assert sf.info(p).frames == whole.N, f"{name} was rendered for another version of the form: render it again"
        y = sf.read(p, dtype="float32", always_2d=True, start=self.skip, frames=self.score.N)[0]
        y = self.tone[name](y) if name in self.tone else y
        if name in self.lifts:
            y = y * self.curve(db(self.by_bar(self.lifts[name])))
        p = self.pan.get(name, 0)
        return y * np.sqrt([1 - p, 1 + p]).astype("f") if p else y

    def by_section(self, table, ref=None, ready=.03, out=.06):
        """Breakpoints for a table of (start, end) values, arriving just before each section's first beat."""
        t, v = [], []
        for name in self.order:
            a, z = self.score.edges(name)
            p, q = pair(table.get(name, 0))
            t += [a - ready, z - out]
            v += [p, q]
        return np.interp(self.clock, t, v)

    def by_bar(self, row):
        """Breakpoints for [(bar, dB)]; bars not named stay as they are."""
        t, v, said = [], [], dict(row)
        for b in range(self.score.total if not self.part else self.score.whole.total):
            t += [self.score.at(b) - .02, self.score.at(b + 1) - .06]
            v += [said.get(b, 0)] * 2
        return np.interp(self.clock, t, v)

    def hits(self):
        """0 to 1: every kick, snare, clap and tom, seen 6 ms before it lands, gone again in about a tenth of a second."""
        e = np.zeros(len(self.clock))
        for k, fall in (("kick", .045), ("snare", .06), ("clap", .05), ("toms", .06)):
            if k in self.x and (p := np.sqrt(power(self.x[k]))).max() > 1e-6:
                rise = np.maximum(0, p - np.concatenate([[0, 0], p[:-2]]))  # the blow, not what rings after it
                loud = np.percentile(rise[rise > rise.max() * .1], 60)
                e = np.maximum(e, np.clip(self.follow(rise, fall) / loud, 0, 1))
        return np.maximum(e, np.concatenate([e[1:], [0]]))

    def build(self):
        s, x = self.score, self.x
        with ThreadPoolExecutor(6) as crew:
            x |= dict(zip(self.names, crew.map(self.load, self.names)))
        voice = self.lead if self.lead in x and np.abs(x[self.lead]).max() > 1e-5 else None
        known = json.loads(self.memory.read_text()) if self.part and self.memory.exists() else {}
        found = {}
        # even the stems out inside each bus, then put the singer where she belongs in every section
        for b, inside in self.bus.items():
            for k, g in inside.items():
                if b not in self.plan and k != voice:
                    continue  # kept as recorded, set below
                if b in self.asis:
                    x[k] *= np.float32(db(g))
                    continue
                if k in known:
                    h = known[k]
                else:
                    h = held(self.cut(x[k], self.loud)) if self.loud in s.form else -99
                    all_ = held(x[k])
                    h = h if h > all_ - 14 else all_  # only its tail rings into the loud section: go by where it really plays
                found[k] = float(h)
                x[k] *= np.float32(db(g - 24 - h) if h > -90 else 1)
        if not self.part:
            self.memory.write_text(json.dumps(found))
        ref = self.ref = -24.0
        if voice:
            sets = {n: ref + self.sing.get(n, 0) - h if (h := held(self.cut(x[voice], n))) > -80 else 0 for n in self.order}
            x[voice] *= self.curve(db(self.by_section(sets, ready=.02, out=.1)))
            sung = np.clip(20 * np.log10(self.follow(np.sqrt(power(x[voice])), .14) / db(ref) + 1e-6) / 14 + 1.1, 0, 1)
            sung = np.convolve(sung, np.hanning(9) / np.hanning(9).sum(), "same")
        else:
            sung = np.zeros(len(self.clock))
        kick = np.zeros(len(self.clock))
        if "kick" in x:
            kick = self.follow(np.sqrt(power(x["kick"])), .07)
            kick = np.clip(kick / (np.percentile(kick, 97) + 1e-9), 0, 1)
        hit = self.hits() if self.clear else np.zeros(len(self.clock))
        stop = np.ones(len(self.clock))
        for bar, q, n in self.stops:
            a, z = s.at(bar, q) - .015, s.at(bar, q + n) - .012
            stop = np.minimum(stop, np.interp(self.clock, [a - .02, a + .03, z, z + .008], [1, 0, 0, 1]))
        for b, inside in self.bus.items():
            if b not in self.plan:
                for k in inside:
                    if k != voice:
                        x[k] *= np.float32(db(inside[k] + ref + 20))
                continue
            both, table = sum(x[k] for k in inside), {}
            for name in self.order:
                have = held(self.cut(both, name))
                want = pair(self.plan[b].get(name, GONE))
                table[name] = tuple(float(np.clip(ref + max(w, -40) - have, -45, 40)) if have > -80 else 0 for w in want)
            g = db(self.by_section(table)) * db(-self.duck.get(b, 0) * kick) * db(-self.clear.get(b, 0) * hit) * (stop if b != "drums" and not set(inside) & set(self.voices) else 1)
            for k in inside:
                x[k] *= self.curve(g)
        sos = butter(1, WAY, fs=SR, btype="bandpass", output="sos")

        def give_way(kv):
            k, amount = kv
            y = sosfiltfilt(sos, x[k], axis=0).astype("f")
            if self.sides == 1:
                y *= self.curve(1 - db(-amount * sung))
            else:
                middle = y.mean(1, keepdims=True)
                y = middle * self.curve(1 - db(-amount * sung)) + (y - middle) * self.curve(1 - db(-amount * self.sides * sung))
            return k, x[k] - y
        with ThreadPoolExecutor(5) as crew:
            x |= dict(crew.map(give_way, [kv for kv in self.yields.items() if kv[0] in x]))
        for k, amount in self.wide.items():
            if k in x:
                edge = band((x[k] - x[k].mean(1, keepdims=True)), self.wide_from, 16000)
                x[k] = x[k] + edge * np.float32(db(amount) - 1)
        if self.treat:
            self.treat(x, self)
        # two rooms: a long one far away, a short one everybody is standing in
        send = lambda amounts, lo, hi, *size: room(band(sum((v * x[k] for k, v in amounts.items() if v and k in x), np.zeros((s.N, 2), "f")), lo, hi), *size)
        with ThreadPoolExecutor(2) as crew:
            hall, near = crew.submit(send, self.hall, 300, 7500, 1.7, 1.0, 5200), crew.submit(send, self.near, 180, 9000, .38, .45, 7000)
            x["hall"], x["near"] = .8 * hall.result(), .8 * near.result()
        if voice and self.throw is not None:  # the ends of lines come back a dotted eighth later, dark, from the other wall
            y, x["throw"] = band(x[voice], 450, 3600).mean(1), np.zeros((s.N, 2), "f")
            for i in range(1, 4):
                put(x["throw"], y, .75 * s.U * i, self.throw - 5 * i, (.7, -.7)[i % 2])
        return x

    def total(self, leave=(), scale=None):
        g = self.curve(db(self.by_section(self.fade, ready=.02, out=.07)))
        return sum(v * (scale or {}).get(k, 1) for k, v in self.x.items() if k not in leave) * g

    def master(self, y):
        """Gentle glue, a soft ceiling, then a real one. About -9.6 is a loud modern record; -14 is a quiet one."""
        y = fx(band(y, 30, 18500), bell(300, -1, .7), comp(-14, 1.6, 22, 110))
        y = trim(y, .05, .4)
        for _ in range(2):
            y = limit(1.25 * np.tanh(y * float(db(self.goal - level(y))) / 1.25), -1.1, .004, .07)
        return y

    # out of the room
    def export(self, slug, y, title):
        p = BUILD / "print" / slug
        p.parent.mkdir(parents=True, exist_ok=True)
        sf.write(p.with_suffix(".wav"), y, SR, subtype="PCM_24")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p) + ".wav", "-metadata", "title=" + title, "-b:a", "256k", str(p) + ".mp3"], check=True, timeout=90)

    def note_form(self):
        """What the listening checks need to know, for tools that can't import the song: when each section is, who fills which octave in it, and the singer alone."""
        from .check.records import OCT
        half, jobs = 4096, [(name, k) for name in self.order for k in self.x]

        def fill(job):
            name, k = job
            y = self.cut(self.x[k], name)
            if len(y) < half * 2 or np.abs(y).max() < 1e-5:
                return None
            f, p = welch(y.T, SR, nperseg=half * 2)
            return [float(p[:, (f >= a) & (f < b)].sum()) for a, b in OCT]
        with ThreadPoolExecutor(6) as crew:
            got = {j: r for j, r in zip(jobs, crew.map(fill, jobs)) if r}
        who = {}
        for name in self.order:
            rows = {k: got[name, k] for k in self.x if (name, k) in got}
            whole = [sum(r[o] for r in rows.values()) + 1e-15 for o in range(len(OCT))]
            who[name] = {k: [round(10 * np.log10(v / w + 1e-10), 1) for v, w in zip(r, whole)] for k, r in rows.items()} | {"_loud": int(self.score.form[name][1] > 3 and self.beats.get(name, -99) > max(self.beats.values(), default=0) - 2.6)}
        (BUILD / "who.json").write_text(json.dumps(who))
        if self.lead in self.x:
            sf.write(BUILD / "print/voice.wav", self.x[self.lead], SR, subtype="PCM_16")
        (BUILD / "form.json").write_text(json.dumps({k: self.score.edges(k) for k in self.order}))

    def report(self, y):
        x, s = self.x, self.score
        mid = butter(2, [500, 4000], fs=SR, btype="bandpass", output="sos")
        voice = sum((x[k] for k in self.voices if k in x), np.zeros((s.N, 2), "f"))
        rest = self.total(self.voices)
        ev, eo, lead = power(sosfilt(mid, voice, axis=0)), power(sosfilt(mid, rest, axis=0)), power(x.get(self.lead, voice))
        one = [power(np.repeat(sosfilt(mid, q.mean(1))[:, None], 2, 1)) for q in (voice, rest)] if self.sides != 1 else None  # the middle, where she stands
        t = (np.arange(len(ev)) + .5) * STEP / SR
        rides = [b for b in self.plan if not set(self.bus[b]) & set(self.voices)]
        print("section   loud | voice over band 500-4k Hz, how often on top | " + " ".join(rides) + " against the voice | width")
        out = {}
        for name in self.order:
            a, z = s.edges(name)
            i = (t >= a) & (t < z)
            on = i & (lead > max(1e-10, lead[i].max() * .02))
            sings = on.sum() * STEP / SR > .5  # a pickup into the next section is not singing here
            v, w = held(self.cut(voice, name)) if sings else -99, self.cut(y, name)
            out[name] = loud = 20 * np.log10(np.sqrt((w ** 2).mean()) + 1e-9)
            top = 100 * np.mean(ev[on] > eo[on]) if sings else None
            print(f"{name:8s} {loud:6.1f} |", f"{10 * np.log10(ev[on].mean() / (eo[on].mean() + 1e-15)):+5.1f} dB {top:3.0f}%" + (f" (middle {100 * np.mean(one[0][on] > one[1][on]):3.0f}%)" if one else "") + ("  <- buried" if (100 * np.mean(one[0][on] > one[1][on]) if one else top) < 50 else "") if sings else "      -      ",
                  "|", " ".join(f"{h - v:+5.1f}" if v > -60 and (h := held(self.cut(sum(x[k] for k in self.bus[b]), name))) > -60 else "   - " for b in rides),
                  f"| {(w[:, 0] - w[:, 1]).std() / (w.sum(1).std() + 1e-9):.2f}")
            if sings and top < 62:  # who is standing in front of the singer
                g = {k: 10 * np.log10(power(sosfilt(mid, self.cut(v_, name)[::1], axis=0)).mean() + 1e-15) for k, v_ in x.items() if k not in self.voices}
                me = 10 * np.log10(ev[on].mean() + 1e-15)
                print("           in the way (500-4k, dB against the voice):", ", ".join(f"{k} {q - me:+.0f}" for k, q in sorted(g.items(), key=lambda r: -r[1])[:7]))
        if self.loud not in s.form:
            return
        L = self.cut(y, self.loud)
        f, p = welch(L.mean(1), SR, nperseg=8192)
        c = [10 * np.log10(p[(f >= a) & (f < b)].sum() + 1e-14) for a, b in ((30, 60), (60, 120), (120, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000))]
        print(f"loudest section against the first: {max(out.values()) - out[self.order[0]]:+.1f} dB; loudness {level(y):.1f}, peaks over average in {self.loud} {20 * np.log10(np.abs(L).max() / (L.std() + 1e-9)):.1f} dB")
        print(f"{self.loud} colour, 30 Hz to 16 kHz by octave:", [round(q - max(c)) for q in c], "\n  (a bright rock record: -1 0 0 -2 -3 -5 -8 -13 -21; Stay Till the Static, his favourite and mostly acoustic: -4 0 -3 -2 -6 -9 -14 -19 -24)")


def simply(score, slug, title, bus, plan, sing, fade, loud="hook", goal=-9.5, pan=None, tone=None, yields=None, throw=-17, stops=(), **more):
    """A mix for a sketch played by the ensemble: give the levels, everything else is as it usually is. The whole of a short song's mix.py."""
    from .ensemble import DESK, KIT
    d = Desk(score, dict(drums=KIT) | bus | dict(voice=dict(lead=0)), plan, sing=sing, fade=fade, tone=DESK["tone"] | (tone or {}), pan=dict(fingers=-.25, second=.45) | (pan or {}), yields=DESK["yields"] | (yields or {}), hall=DESK["hall"], near=DESK["near"],
             stops=list(stops), loud=loud, asis=("drums",), duck=dict(bass=2.5, wide=1.5, steel=1), throw=throw, goal=goal, crew=("crowd", "after"), **more)
    d.build()
    with ThreadPoolExecutor(2) as c:
        full, bare = c.submit(lambda: d.master(d.total())), c.submit(lambda: d.master(d.total(d.voices)))
        y = full.result()
        d.export(slug, y, title)
        d.export(slug + "-band-only", bare.result(), title + " (band only)")
    d.note_form()
    d.report(y)
