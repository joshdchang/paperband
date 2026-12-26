"""The mixing desk. A song gives it tables (song/mix.py); it turns them into levels.

The idea: the singer hardly moves, and everything else is set against the singer, section by section, in dB, both measured while they are
playing. On top of that:
  - guitars and keys give up 650-4500 Hz only while there is singing, because overall level hides masking
  - bass and guitars dip a little under each kick
  - real stops, where nothing rings through
  - one last hand (FADE) that lets the quiet parts be quiet, so that the loud ones are
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf

from .. import BUILD, SR
from ..measure import held, level, power, spectrum
from ..sound import band, bell, both, comp, db, put, sides, silence, stand
from .console import Console, export, finish, load, pair, total
from .rooms import ROOMS

STEP = 480  # 10 ms
GONE = -90  # not in this section
WAY = [650, 4500]


class Part:
    """Some sections in a row of a song, with their own zero: the same questions a Score answers, only sooner. paperband mix pre..chorus"""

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



class Desk(Console):
    def __init__(self, score, bus, plan, *, sing=None, fade=None, tone=None, pan=None, yields=None, hall=None, near=None, sends=None, rooms=None, stops=(), asis=("drums", "world"),
                 lead="lead", loud=None, duck=None, throw=-13, goal=-9.6, treat=None, crew=("crew",), sides=1.0, wide=None, wide_from=220, clear=None, lifts=None, rides=None, parts=None, faint=()):
        """bus: {bus: {stem: dB against its neighbours}}. plan: {bus: {section: dB against the singer, or (start, end)}}; a section left out is GONE.
        sing: {section: dB} the singer is brought to in each, or one number for a player whose own louds and softs are to be kept.
        faint: buses that are not gone where they are left out, but 40 dB under the singer: the air of the room they stand in.
        A bus that is not in plan keeps the levels it was recorded at (.1 rms is about as loud as the singer) plus its dB.
        asis: buses whose stems keep their own balance instead of being evened out first. crew: buses that are also voices.
        parts: {stem: sound}, for a mix whose stems are not files. tone: {stem: a function that shapes it}; one for hummed is used instead of the lead's in paperband mix hum. pan: {stem: -1 to 1, or [(bar, where)] for one that walks}.
        yields: {stem: dB it gives up while somebody sings}. sides: how much of that it gives up at the edges, where the singer is not standing; 1 is as much as in the middle,
        .3 leaves guitars wide and loud around the voice. wide: {stem: dB} lifts what a stem has at the edges, which makes a song bigger without burying anybody. stops: [(bar, beat, beats of nothing)]. loud: the section the stems are evened out in.
        wide_from: the lowest Hz that is lifted at the edges. Records are wide from 125 Hz up.
        clear: {bus: dB} how far a bus gets out of the way of every kick, snare, clap and tom, and comes back within a tenth of a second. It is why hits on a record stand
        10 dB over the band and the middle clears after them; without it everything smears together, which he heard as "cluttered", then as "poor production".
        hall, near: {stem: factor} into those two rooms. sends: {room: {stem: factor}} for any others, by a name in rooms.ROOMS. rooms: {name: Room}, to make one or change one.
        lifts: {stem: [(bar, dB)]}, one bar at a time, from the rows ending in ~ on a song's page (sheet.py). rides: {stem or bus: [(bar, dB)]}, straight lines between them, over everything above.
        treat: a function (x, desk) for anything only this song does, called after the levels are set."""
        part = next((q for q in sys.argv[1:] if ".." in q), None)
        self.skip = 0
        if part:
            score = Part(score, *part.split(".."))
            self.skip = score.skip
            plan = {b: {k: v for k, v in row.items() if k in score.form} for b, row in plan.items()}
            stops = [r for r in stops if any(a <= r[0] < a + n for a, n in score.form.values())]
        super().__init__(score, STEP)
        self.hum = "hum" in sys.argv[1:]  # paperband mix hum: the player called hummed, where the lead stands
        self.part, self.memory, self.parts = part, BUILD / "held.json", parts
        self.bus, self.plan, self.lead = bus, plan, lead
        self.sing, self.fade, self.tone, self.pan = {} if sing is None else sing, fade or {}, tone or {}, pan or {}
        self.yields, self.stops, self.asis = yields or {}, stops, asis
        self.rooms, self.sends = ROOMS | (rooms or {}), dict(hall=hall or {}, near=near or {}) | (sends or {})
        self.duck = duck if duck is not None else dict(bass=3.0, guitars=1.5)
        self.loud, self.throw, self.goal, self.treat = loud or max(score.form, key=lambda k: score.form[k][1]), throw, goal, treat
        self.names = [k for b in bus.values() for k in b]
        assert len(set(self.names)) == len(self.names), "a stem can only be in one bus"
        for b, row in plan.items():
            assert b in bus, f"plan has a bus the desk does not: {b}"
            assert not (odd := set(row) - set(score.form)), f"{b}: no such section {odd}"
        assert not (odd := set(self.sends) - set(self.rooms)), f"no room called {' '.join(odd)}: there are {', '.join(self.rooms)}"
        self.sides, self.wide, self.wide_from, self.clear, self.lifts, self.rides = sides, wide or {}, wide_from, clear or {}, lifts or {}, rides or {}
        self.voices = [k for k in (lead, *(s for b in crew for s in bus.get(b, {})), "throw") if k]
        self.faint = faint
        self.beats = {k: max(pair(v)) for k, v in plan.get("drums", {}).items()}  # where the drums are loudest is where a chorus is
        self.x = {}

    # a stem on its way in
    def load(self, name):
        who = "hummed" if self.hum and name == self.lead else name
        y = self.parts[who] if self.parts else load(who, getattr(self.score, "whole", self.score), self.skip, self.N)
        tone = self.tone.get(who, self.tone.get(name))
        y = tone(y) if tone else y.copy() if self.parts else y
        if name in self.lifts:
            y = y * self.curve(db(self.by_bar(self.lifts[name])))
        where = self.pan.get(name, 0)
        if isinstance(where, list):
            left, right = sides(self.ride(*where))
            return y * np.concatenate([self.curve(left), self.curve(right)], 1)
        return stand(y, where) if where else y

    # lines worked out from what is playing
    def hits(self):
        """0 to 1: every kick, snare, clap and tom, seen 6 ms before it lands, gone again in about a tenth of a second."""
        e = np.zeros(len(self.clock))
        for k, fall in (("kick", .045), ("snare", .06), ("clap", .05), ("toms", .06)):
            if k in self.x and (p := np.sqrt(power(self.x[k], STEP))).max() > 1e-6:
                rise = np.maximum(0, p - np.concatenate([[0, 0], p[:-2]]))  # the blow, not what rings after it
                loud = np.percentile(rise[rise > rise.max() * .1], 60)
                e = np.maximum(e, np.clip(self.follow(rise, fall) / loud, 0, 1))
        return np.maximum(e, np.concatenate([e[1:], [0]]))

    def kick(self):
        """0 to 1: how much the kick is sounding."""
        if "kick" not in self.x:
            return np.zeros(len(self.clock))
        k = self.follow(np.sqrt(power(self.x["kick"], STEP)), .07)
        return np.clip(k / (np.percentile(k, 97) + 1e-9), 0, 1)

    def silences(self):
        """1, and 0 in every stop."""
        out = np.ones(len(self.clock))
        for bar, q, n in self.stops:
            a, z = self.score.at(bar, q) - .015, self.score.at(bar, q + n) - .012
            out = np.minimum(out, self.line([a - .02, a + .03, z, z + .008], [1, 0, 0, 1]))
        return out

    def fader(self, t, v):
        """A hand on a fader, for treat(): values at seconds of the whole song, whichever part of it is being mixed, straight lines between. x["choir"] *= d.fader([a, a + .1], [1, 0])"""
        return self.curve(self.line(np.asarray(t, float) - self.skip / SR, v))

    def there(self, row):
        """1, and 0 wherever a bus has no line in the plan: what it last played gets a third of a second to ring out, and it is back before its first hit, which is never quite on the beat."""
        out, since = np.ones(len(self.clock)), None
        for name in (*self.order, None):
            a = self.score.edges(name)[0] if name else self.score.N / SR + 1
            if since is not None and (name is None or name in row):
                out *= 1 - self.line([since, since + .35, a - .12, a - .06], [0, 1, 1, 0])
                since = None
            elif since is None and name and name not in row:
                since = a
        return out

    # the steps of a mix
    def even_out(self, voice):
        """Every stem in a bus as loud as its neighbours, give or take what the bus says."""
        known, found = json.loads(self.memory.read_text()) if self.part and self.memory.exists() else {}, {}
        for b, inside in self.bus.items():
            for k, g in inside.items():
                if b not in self.plan and k != voice:
                    continue  # kept as recorded, set in balance
                if b in self.asis:
                    self.x[k] *= np.float32(db(g))
                    continue
                if k in known:
                    h = known[k]
                else:
                    h = held(self.cut(self.x[k], self.loud)) if self.loud in self.score.form else -99
                    all_ = held(self.x[k])
                    h = h if h > all_ - 14 else all_  # only its tail rings into the loud section: go by where it really plays
                found[k] = float(h)
                self.x[k] *= np.float32(db(g - 24 - h) if h > -90 else 1)
        if not self.part:
            self.memory.write_text(json.dumps(found))

    def set_voice(self, voice):
        """The singer where the singer belongs in every section. Returns when there are words, 0 to 1."""
        loud = {n: held(self.cut(self.x[voice], n)) for n in self.order}
        floor = max(loud.values()) - 40  # a section with only the breath before her first word in it is not one she sings: brought up to the others it was a scratch 50 dB too loud
        if isinstance(self.sing, (int, float)):  # one fader for the whole song: how loud each part of it is, is in how it is played
            sets = {n: self.ref + self.sing - loud.get(self.loud, max(loud.values())) for n in loud}
        else:
            sets = {n: self.ref + self.sing.get(n, 0) - h if h > floor else 0 for n, h in loud.items()}
        self.lay(self.x[voice], db(self.by_section(sets, ready=.02, out=.1)))
        return self.words(self.follow(np.sqrt(power(self.x[voice], STEP)), .14), db(self.ref), 9)

    def balance(self, voice):
        """Every bus against the singer, out of the way of the drums, and silent in the stops."""
        x, kick, stop = self.x, self.kick(), self.silences()
        hit = self.hits() if self.clear else np.zeros(len(self.clock))
        for b, inside in self.bus.items():
            if b not in self.plan:
                for k in inside:
                    if k != voice:
                        x[k] *= np.float32(db(inside[k] + self.ref + 20))
                continue
            both, table = total({k: x[k] for k in inside}), {}
            for name in self.order:
                have = held(self.cut(both, name))
                want = pair(self.plan[b].get(name, GONE))
                table[name] = tuple(float(np.clip(self.ref + max(w, -40) - have, -45, 40)) if have > -80 else 0 for w in want)
            g = db(self.by_section(table)) * (1 if b in self.faint else self.there(self.plan[b])) * db(-self.duck.get(b, 0) * kick) * db(-self.clear.get(b, 0) * hit) * (stop if b != "drums" and not set(inside) & set(self.voices) else 1)
            for k in inside:
                self.lay(x[k], g)

    def build(self):
        x = self.x
        with ThreadPoolExecutor(6) as crew:
            x |= dict(zip(self.names, crew.map(self.load, self.names)))
            voice = self.lead if self.lead in x and np.abs(x[self.lead]).max() > 1e-5 else None
            self.even_out(voice)
            self.ref = -24.0
            sung = self.set_voice(voice) if voice else np.zeros(len(self.clock))
            self.balance(voice)
            who = [k for k in self.yields if k in x]
            x |= dict(zip(who, crew.map(lambda k: self.give_way(x[k], self.yields[k], sung, WAY, self.sides), who)))
            for k, amount in self.wide.items():
                if k in x:
                    x[k] = x[k] + band(x[k] - x[k].mean(1, keepdims=True), self.wide_from, 16000) * np.float32(db(amount) - 1)
            for k, row in self.rides.items():
                for stem in self.bus.get(k, [k]):
                    self.lay(x[stem], db(self.ride(*row)))
            if self.treat:
                self.treat(x, self)
            back = {name: crew.submit(self.rooms[name].fed, dict(x), amounts, self.N) for name, amounts in self.sends.items()}
            x |= {name: y.result() for name, y in back.items()}
        if voice and self.throw is not None:  # the ends of lines come back a dotted eighth later, dark, from the other wall
            y, x["throw"] = band(x[voice], 450, 3600).mean(1), silence(self.N)
            for i in range(1, 4):
                put(x["throw"], y, .75 * self.U * i, self.throw - 5 * i, (.7, -.7)[i % 2])
        return x

    def total(self, leave=(), scale=None):
        return self.lay(total(self.x, leave, scale), db(self.by_section(self.fade, ready=.02, out=.07)))

    def master(self, y):
        """Gentle glue, a soft ceiling, then a real one."""
        return finish(y, self.goal, bell(300, -1, .7), comp(-14, 1.6, 22, 110), low=30, lead_in=.05, tail=.4, soft=1.25, look=.004, release=.07)

    def out(self, slug, title, whole=None, bare=None):
        """The whole of a mix: levels, the finished file, what the checks need, and a report. With final (or bare=True), also the band without the singers.
        whole: a function that adds everybody up but those it is given, and finishes it, for a song with a last step of its own. paperband mix pre..chorus makes those sections only, hum the one to sing over, and quick leaves out the figures."""
        whole = whole or (lambda leave: self.master(self.total(leave)))
        self.build()
        part = "-hummed" * self.hum + ("-part-" + self.part.split("..")[0] if self.part else "")
        figures = "quick" not in sys.argv[1:]

        def write(name, leave, called):
            y = whole(leave)
            export(name, y, called)
            return y
        with ThreadPoolExecutor(2) as crew:
            full = crew.submit(write, slug + part, (), title)
            rest = crew.submit(write, slug + "-band-only" + part, self.voices, title + " (band only)") if (self.final() if bare is None else bare) else None
            y = full.result()
            if figures and not self.part:
                self.note_form()
            if figures:
                self.report(y)
            if rest:
                rest.result()
        return y

    # for the checks, and for whoever is mixing
    def note_form(self):
        """What the listening checks need to know, for tools that can't import the song: when each section is, who fills which octave in it, and the singer alone."""
        from ..check.records import OCT
        jobs = [(name, k) for name in self.order for k in self.x]

        def fill(job):
            name, k = job
            y = self.cut(self.x[k], name)
            if len(y) < 8192 or np.abs(y).max() < 1e-5:
                return None
            f, p = spectrum(y)
            return [float(p[(f >= a) & (f < b)].sum()) for a, b in OCT]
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
        super().note_form()

    def report(self, y):
        x, s = self.x, self.score
        mid = lambda y: band(y, 500, 4000)  # where words are
        voice = sum((x[k] for k in self.voices if k in x), silence(s.N))
        rest = self.total(self.voices)
        ev, eo, lead = power(mid(voice), STEP), power(mid(rest), STEP), power(x.get(self.lead, voice), STEP)
        one = [power(both(mid(q.mean(1))), STEP) for q in (voice, rest)] if self.sides != 1 else None  # the middle, where she stands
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
                g = {k: 10 * np.log10(power(mid(self.cut(v_, name)), STEP).mean() + 1e-15) for k, v_ in x.items() if k not in self.voices}
                me = 10 * np.log10(ev[on].mean() + 1e-15)
                print("           in the way (500-4k, dB against the voice):", ", ".join(f"{k} {q - me:+.0f}" for k, q in sorted(g.items(), key=lambda r: -r[1])[:7]))
        if self.loud not in s.form:
            return
        L = self.cut(y, self.loud)
        f, p = spectrum(L.mean(1))
        c = [10 * np.log10(p[(f >= a) & (f < b)].sum() + 1e-14) for a, b in ((30, 60), (60, 120), (120, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000))]
        print(f"loudest section against the first: {max(out.values()) - out[self.order[0]]:+.1f} dB; loudness {level(y):.1f}, peaks over average in {self.loud} {20 * np.log10(np.abs(L).max() / (L.std() + 1e-9)):.1f} dB")
        print(f"{self.loud} colour, 30 Hz to 16 kHz by octave:", [round(q - max(c)) for q in c], "\n  (a bright rock record: -1 0 0 -2 -3 -5 -8 -13 -21; Stay Till the Static, his favourite and mostly acoustic: -4 0 -3 -2 -6 -9 -14 -19 -24)")


def simply(score, slug, title, bus, plan, sing, fade, loud="hook", goal=-9.5, pan=None, tone=None, yields=None, throw=-17, stops=(), **more):
    """A mix for a sketch played by the ensemble: give the levels, everything else is as it usually is. The whole of a short song's mix.py."""
    from ..ensemble import DESK, KIT
    d = Desk(score, dict(drums=KIT) | bus | dict(voice=dict(lead=0)), plan, sing=sing, fade=fade, tone=DESK["tone"] | (tone or {}), pan=dict(fingers=-.25, second=.45) | (pan or {}), yields=DESK["yields"] | (yields or {}), hall=DESK["hall"], near=DESK["near"],
             stops=list(stops), loud=loud, asis=("drums",), duck=dict(bass=2.5, wide=1.5, steel=1), throw=throw, goal=goal, crew=("crowd", "after"), **more)
    d.out(slug, title, bare=True)
