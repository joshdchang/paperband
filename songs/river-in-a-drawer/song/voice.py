"""Who sings. She is grown, close, low and not impressed. The other one is her sister: a longer, darker throat, a third under her. She says nothing for half the song, and then she is right beside you.
At the last round everybody who was ever taught the game is there, low, behind both of them.

Each section is rendered by itself, three at a time, and kept (build/cache): changing one line only sings that section again."""
import hashlib
import inspect
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np
from scipy.signal import istft, stft

from soundings import BUILD, SR, ledger
from soundings.person import vocal as desk
from soundings.sound import band, bell, comp, fx, put, room, shelf, silence
from soundings.voice import close, hum, people, singer, whisper as breath
from soundings.voice.line import Line
from soundings.voice.gesture import Gestures
from soundings.voice.manner import mean
from soundings.voice.throat import RATE, blur, ramp
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v1=(.5, .94, 1.4, .04, .006), c1=(.6, .95, 1.3, .04, .003), v2=(.48, .93, 1.6, .04, .005), c2=(.42, .92, 1.7, .04, .016), who=(.42, .9, 1.9, .04, .01), v3=(.6, .95, 1.4, .04, 0), c3=(.65, .97, 1.2, .04, 0), c4=(.85, 1.0, .9, .04, -.004), miss=(.36, .88, 2.1, .04, .015))
# how each line comes in and is let go (soundings/voice/manner.py). She hardly ever tries: with a breath or a push before every line, two listeners heard a machine imitating the effort of singing
WAYS = dict(v1=["clean cut", "clean fade", "clean cut", "clean fall"], c1=["clean cut", "clean fade", "clean cut", "clean fade", "clean cut", "clean fade", "clean cut", "push fall"],
            v2=["clean cut", "clean fade", "clean fade", "clean cut", "clean fade", "clean cut"], c2=["clean cut", "clean cut", "clean fade", "clean cut", "clean swell", "clean fade", "clean cut"],
            who=["clean fade", "clean cut", "clean fade", "clean fade", "clean cut", "clean fade", "clean cut"], v3=["clean cut", "clean fade", "clean cut", "lean fade"],
            c3=["clean cut", "clean fade", "clean cut", "clean fade", "clean cut", "push fall"], c4=["push cut", "clean fade", "clean cut", "lean fade", "clean cut", "clean cut", "push fall", "clean swell"], miss=["clean fade", "clean fade"])
# whose throat: size of it, seeds, how dark, where she stands
THROAT = dict(lead=dict(size=1.0, seed=341, play=841, dark=.75, pan=0), other=dict(size=1.13, seed=512, play=207, dark=1.0, pan=.26))
SISTER = (.4, .9, 1.5, .34, -.006)  # she is always a hair early
LOW = [(171, .92, .012, 1.12, -12), (172, -.92, -.004, 1.18, -12), (173, .6, .022, 1.02, 0), (174, -.6, .008, 1.05, 0), (175, .3, .03, 1.2, -12), (176, -.3, .016, 1.15, -12), (177, .78, .006, .98, -12), (178, -.78, .026, 1.08, -12)]


class Alone:
    """A score that begins at zero wherever this section begins, so that a voice only sings the seconds it is in."""

    def __init__(self, seconds):
        self.N, self.U = round(seconds * SR), s.U


TIE = lambda w: w.strip("*^!<_\\/=") == "~"
AIR = dict(v1=.13, c1=.12, v2=.1, c2=.11, who=.09, v3=.13, c3=.14, c4=.18, miss=.18)  # how much of the whisper is under the note. With nothing else playing, more than this comes apart from the tune and scratches


def clean(b, rows, begin, seed):
    """Nothing comes up from below into a word, and her lips don't close between two of them: that is the "mw" a listener heard on every note."""
    t = np.arange(len(b.pitch)) / RATE + begin
    pitch, force = b.pitch.copy(), b.force.copy()
    for r in rows:
        for j, (a, p, d, w, k) in enumerate(r):
            u = t - a
            if not TIE(w):
                pitch = np.where((u > (-.02 if j else -.12)) & (u < .12) & (pitch < p - .25), p - .25, pitch)
            if not j:
                force = force * np.where((u > -.2) & (u < 0), ramp((u + .045) / .035), 1)
    # nobody holds a note still: the cords are uneven from one opening to the next, and the breath under them comes and goes
    rng, n = np.random.default_rng(seed), len(t)
    ease = lambda w: (lambda z: z / z.std())(blur(rng.normal(size=n), w))
    pitch = blur(pitch, .005) + .09 * ease(.008) + .06 * ease(.03) + .05 * ease(.2)
    return replace(b, pitch=pitch, force=np.clip(force * (1 + .11 * ease(.008) + .1 * ease(.05) + .14 * ease(.22)), 0, 1.25), lips=b.lips * .3)


def colour(b, rows, begin, seed):
    """Every word has its own mouth: how bright it is, how open, how much air goes with it. One tone for every note is what gives a made voice away, more than how it moves."""
    rng, t = np.random.default_rng(seed), np.arange(len(b.pitch)) / RATE + begin
    bright, wide, air = np.zeros(len(t)), np.zeros(len(t)), np.full(len(t), .5)
    for r in rows:
        spent = rng.uniform(.5, 1)
        for j, (a, p, d, w, k) in enumerate(r):
            if TIE(w):
                continue
            here, u = (t > a - .05) & (t < (r[j + 1][0] if j + 1 < len(r) else a + d + .2)), np.clip((t - a) / max(d, .1), 0, 1)
            bright[here] = -.035 * max(0, p - 61) + .34 * rng.normal() + (.25 if k else -.22) - .55 * u[here] * (d > .4)
            wide[here] = .1 * rng.normal() + (.05 if k else -.08)
            air[here] = .35 + .5 * rng.random() + (-.2 if k else .25) + .6 * u[here] ** 2 * (j + 1 == len(r)) * spent
    return blur(bright, .03), blur(wide, .03), np.clip(blur(air, .03), .1, 1.6)


def whisper(b, air, n, seed):
    """She whispers the same vowels in the same moment, and it is laid under the tone: breath shaped by her own mouth, in puffs, a little louder each time the cords open."""
    z = np.random.default_rng(seed).standard_normal(n)
    f, t, Z = stft(z, SR, nperseg=960, noverlap=720)
    at, hill = lambda x: np.interp(t, np.arange(len(x)) / RATE, x), lambda c, w: 1 / (1 + ((f[:, None] - c[None]) / w) ** 2)
    one, two, three = (at(b.shape[:, i]) for i in range(3))
    top = np.clip((f[:, None] - 4500) / 2500, 0, 1) * np.clip((13000 - f[:, None]) / 4000, 0, 1)
    g = .55 * hill(one * 1.12, 160) + 1.5 * hill(two * 1.05, 170) + 1.25 * hill(three, 260) + .35 * hill(np.full(len(t), 3700.), 500) + .16 * top
    g = g * (1 - .65 * at(np.clip(b.lips, 0, 1))) * np.clip((f[:, None] - 250) / 300, 0, 1)
    y = istft(Z * g, SR, nperseg=960, noverlap=720)[1][:n]
    y = np.pad(y, (0, n - len(y)))
    up = lambda x: np.interp(np.arange(n) / SR, np.arange(len(x)) / RATE, x)
    turn = 2 * np.pi * np.cumsum(440 * 2 ** ((up(b.pitch) - 69) / 12)) / SR
    return (y / y.std() * (.775 + .225 * np.cos(turn)) * up(np.clip(b.force, 0, 1) ** 1.4 * air)).astype("f")[:, None]


def unbuzzed(y, b, rows, begin, seed):
    """The edge of the tone comes after the note and leaves before it, sooner or later from line to line, and low notes have less of it: a low bright edge that starts at once is a kazoo's "vzz"."""
    rng, t = np.random.default_rng(seed + 9), np.arange(len(b.pitch)) / RATE + begin
    down = -.9 * np.clip(61 - b.pitch, 0, 8)
    for r in rows:
        first, end, slow, soft = r[0][0], r[-1][0] + r[-1][2], rng.uniform(.04, .14), rng.uniform(1, 7)
        here = (t > first - .3) & (t < end + .3)
        down = np.where(here, down - soft * np.exp(-np.maximum(t - first + .02, 0) / slow) - 14 * np.clip((t - end + rng.uniform(.12, .3)) / .25, 0, 1), down)
        for a, p, d, w, k in r[1:]:
            if not TIE(w):
                down = down - rng.uniform(0, 4) * np.exp(-np.maximum(t - a, 0) / rng.uniform(.02, .07)) * (t > a - .03) * (t < a + .4)
    g = np.interp(np.arange(len(y)) / SR, np.arange(len(b.pitch)) / RATE, 10 ** (blur(down, .012) / 20)).astype("f")[:, None]
    soft = fx(y.astype("f"), shelf(850, -24))
    return soft + (y - soft) * g


def she(who, name, rows, long):
    """One of them, one section at a time. Three other ways were tried and lost blind: a darker hum ("a muted horn"), one that steps from note to note ("saxophone-like"), one whose notes begin each in its own way (no difference heard)."""
    q = THROAT[who]
    bright, wide, low, chest, late = HOW[name] if who == "lead" else SISTER
    a, z = close.span(rows)
    a = max(0, a)
    b, _ = mean(Gestures().perform(rows, a, z - a, q["play"], late, mouth=1.1, clean=1.0, vary=.55, reach=.032), rows, a, WAYS[name] if who == "lead" else ["clean cut", "push fade"])
    b = clean(b, rows, a, q["play"] + sum(map(ord, name)))
    more, open_, air = colour(b, rows, a, q["play"] + sum(map(ord, name)))
    y = singer.sing(b, q["seed"], size=q["size"], bright=np.clip(bright + more, .05, 1.1), open_=np.clip(wide + open_, .6, 1.05), dark=q["dark"], fat=.3, air=.05)
    if who == "lead":
        h = hum.close(b, low=chest, wide=.55, clear=.3, edge=.03, air=.05)
    else:
        one, under = hum.sing(b, 611, size=1.1, wide=.45, clear=.12, edge=.03), hum.sing(replace(b, force=b.force ** .8), 613, octave=-1, size=1.05, wide=.4, clear=.1, edge=.03)
        h = (one + chest * under)[:, None].repeat(2, 1)
    n = min(len(y), len(h))
    lips = np.interp(np.arange(n) / SR, np.arange(len(b.lips)) / RATE, blur(b.lips, .03)).astype("f")[:, None]
    y, h = y[:n], h[:n]
    y = np.stack([y, y], 1) / y.std() * (1 - .7 * lips) + low * (1 - .25 * lips) * h / h.std()
    y = fx(y.astype("f"), shelf(2300, -6))  # up there a throat is mostly air; what is tone sounds like a kazoo
    y = unbuzzed(y, b, rows, a, q["seed"])
    y = (y / y.std() + AIR[name] * whisper(b, air, n, q["seed"])).astype("f")
    out = silence(round(long * SR))
    put(out, close.even(y, -22), a, 0, q["pan"])
    return out


def sing(job):
    who, name, rows = job
    a = max(0, rows[0][0][0] - 1.0)
    long = rows[-1][-1][0] + rows[-1][-1][2] + 1.5 - a
    here = [[(t - a, p, d, w, k) for t, p, d, w, k in r] for r in rows]
    how = (*map(inspect.getsource, (she, clean, colour, whisper, unbuzzed)), AIR[name], THROAT[who], HOW[name], WAYS[name], SISTER) if who in THROAT else (LOW if who == "choir" else close.CROWD)
    key = hashlib.sha1(repr((who, name, here, how)).encode()).hexdigest()[:16]
    kept = BUILD / "cache" / f"{who}-{name}-{key}.npy"
    if not kept.exists():
        if who in THROAT:
            y = she(who, name, here, long)
        elif who == "choir":
            y = close.many(Alone(long), here, LOW, .2, 1.9)
        else:
            y = close.many(Alone(long), here, close.CROWD, .25, 1.5)
        kept.parent.mkdir(parents=True, exist_ok=True)
        np.save(kept, y.astype("f"))
    return a, np.load(kept)


def everybody(who, rows):
    jobs = {}
    for name, r in rows:
        jobs.setdefault(name, []).append(r)
        for t, p, d, *_ in r:
            ledger.note(who, t, p, d)
    out = silence(s.N)
    with ProcessPoolExecutor(3) as crew:
        for a, y in crew.map(sing, [(who, k, r) for k, r in jobs.items()]):
            put(out, y, a)
    return out


def others(row):
    return [(s.section(s.where(r[0][0] + .05)[0])[0], r) for r in page.sings(row)]


# how the sister says her words (Kokoro's letters: A is ay, O is oh)
SAYS = dict(your="jʊɹ", hand="hˈænd", you="jˈu", me="mˈi", one="wˈʌn", of="ʌv", them="ðɛm", was="wʌz", faster="fˈæstəɹ", the="ðə", other="ˈʌðəɹ", goes="ɡˈOz", through="θɹˈu", dont="dˈOnt", miss="mˈɪs", say="sˈA", it="ɪt", hands="hˈændz", shut="ʃˈʌt", mouth="mˈWθ", full="fˈʊl",
            my="mˈI", nothing="nˈʌθɪŋ", between="bɪtwˈin", whos="hˈuz", now="nˈW", who="hˈu", then="ðˈɛn", 
            mother="mˈʌðəɹ", had="hæd", a="ɐ", river="ɹˈɪvəɹ", she="ʃi", kept="kˈɛpt", drawer="dɹˈɔɹ", fed="fˈɛd", teaspoon="tˈispˌun", wanted="wˈɔntɪd", more="mˈɔɹ", salt="sˈɔlt", door="dˈɔɹ", never="nˈɛvəɹ", put="pˈʊt", see="sˈi", what="wʌt", its="ɪts", sister="sˈɪstəɹ", button="bˈʌtən", off="ˈɔf", drowned="dɹˈWnd", mans="mˈænz", coat="kˈOt", cheek="ʧˈik", went="wˈɛnt", down="dˌWn", her="hɜɹ", throat="θɹˈOt", two="tˈu", ferry="fˈɛɹi", none="nˈʌn", boat="bˈOt", every="ˈɛvɹi", time="tˈIm", laughs="lˈæfs", can="kæn", hear="hˈɪɹ", something="sˈʌmθɪŋ", float="flˈOt", have="hˈæv", to="tə", swim="swˈɪm", too="tˈu", shoe="ʃˈu", up="ˈʌp", i="ˈI",
            **{"and": "ænd", "with": "wɪð", "in": "ɪn", "for": "fɔɹ", "if": "ɪf"})


def told(row, who="af_nicole", speed=.7, most=.6):
    """A line said whole by one made mouth, its timing bent on to the tune -> the mouth, when each word is, the notes, and [(from, to)] where a word is asked for more than its mouth can hold.
    No word is stretched past `most` seconds on one note: this voice is good at short ones, and a clapping rhyme has little else. She lets go, and the room has the rest."""
    bare, said, when, firm, moves, j = ["".join(c for c in q[3].lower() if c.isalpha()) for q in row], [], [], [], [], 0
    while j < len(row):
        n = next((n for n in (2, 1) if j + n <= len(row) and "".join(bare[j:j + n]) in SAYS), 0)
        assert n, f"no way to say {bare[j]!r}"
        z = j + n
        while z < len(row) and TIE(row[z][3]):
            z += 1
        said.append(SAYS["".join(bare[j:j + n])])
        t, long = row[j][0], row[z - 1][0] + row[z - 1][2] * .92 - row[j][0]
        if z > j + n and long > .9:
            moves.append((t, t + long))
        elif z == j + 1:
            long = min(long, most)
        when.append((t, long))
        firm.append(max(q[4] for q in row[j:z]))
        j = z
    mouth = Line(said, who, speed)
    return mouth, *mouth.easy(when, [(q[0], q[1]) for q in row], firm), moves  # only the words she leans on are held to the beat; nailed down one by one they were "individually packaged"


POWER = lambda y: np.sqrt((y ** 2).mean()) + 1e-9
HERS, SISTERS = "bf_emma", "af_nicole"


def flat(y, begin, notes):
    """How far a line sits from its notes, in cents: the middle of the middles of its notes."""
    p, off = desk.pitch(y), []
    for (t, m), (end, _) in zip(notes, [*notes[1:], (notes[-1][0] + .4, 0)]):
        q = p[max(0, int((t + .06 - begin) * desk.GRID)):max(0, int((min(end, t + .5) - .04 - begin) * desk.GRID))]
        q = q[np.isfinite(q)]
        if len(q) > 3:
            e = np.median(q) - m
            off.append(100 * (e - 12 * round(e / 12)))
    return float(np.clip(np.median(off), -70, 70)) if off else 0.0


def say(job):
    """One line: a whisper and a little of the same throat, out of one mouth at one moment."""
    j, r, who, voice, loose = job
    mouth, when, notes, moves = told(r, who, (.62, .72, .8, .66, .76)[j % 5])
    a, z = r[0][0] - 1, r[-1][0] + r[-1][2] + 1
    out = silence(round((z - a) * SR))
    begin, y = mouth.on(when, notes, seed=j)[:2]
    put(out, y / POWER(y) * .052, begin - a)
    begin, y = mouth.sung(when, notes, seed=j, loose=loose)
    begin, y = mouth.sung(when, notes, seed=j, loose=loose, off=-flat(y, begin, notes))  # heard once, corrected once, a whole line at a time: the talk stays in it
    sway = np.interp(np.arange(len(y)) / SR, np.arange(0, len(y) / SR + 1, .14), np.random.default_rng(j).normal(0, 1.1, len(np.arange(0, len(y) / SR + 1, .14))))
    put(out, (np.stack([y, y], 1) / POWER(y) * .075 * voice * 10 ** (sway[:, None] / 20)).astype("f"), begin - a)
    hand = np.ones(len(out), "f")  # where one word is carried over several notes she starts it, and the hum takes it from her
    for t, e in moves:
        hand *= np.interp(np.arange(len(out)) / SR + a, [t + .3 * (e - t), t + .55 * (e - t), e, e + .1], [1, .3, .3, 1]).astype("f")
    return a, out * hand[:, None], moves


def said(rows, who, voice=lambda r: 1.0, pan=0.0, loose=lambda r: 1.1):
    out, moves = silence(s.N), []
    with ProcessPoolExecutor(3) as crew:
        for a, y, m in crew.map(say, [(j, r, who, voice(r), loose(r)) for j, r in enumerate(rows)]):
            put(out, y, a, 0, pan)
            moves += m
    return fx(out, bell(230, 3, .8), bell(6500, -2.5, .7), comp(-24, 2.5, 4, 90)), moves


def asked():
    """The last question. Nobody sings it. It is her sister who asks, the one who is gone, as near as a pillow. Of nine last lines this was called "easily the most convincingly human"."""
    y = np.asarray(breath.say("dˈOnt ju mˈɪs mˌi?", .62, who=SISTERS), "f")
    on = np.flatnonzero(np.abs(y).max(1) > .05 * np.abs(y).max())
    y = fx(y[max(0, on[0] - 500):on[-1] + 3000], bell(230, 3, .8), bell(6500, -3.5, .7))
    y = y / POWER(y) * .06
    return (.25 * np.tanh(y / .25)).astype("f")  # the d of "don't" pops


def answer():
    """And somebody hums it back from another room: the one voice in the song that never had words."""
    y = np.zeros((s.N, 2), "f")
    a, x = sing(("lead", "miss", [r for _, r in others("answer")]))
    put(y, x, a)
    y = band(y, 180, 1900)
    return .5 * y + room(y, 1.3, .6, 2600)[:s.N]


def lead():
    """She says it, near a whisper, on the tune, with every word (soundings/voice/line.py). Two listeners put this before the hum: "sound like a person", "someone telling a story"."""
    hush = dict(v1=.9, c1=.8, v2=.65, who=.6, v3=.85)  # she teases, then insists
    shaken = dict(v1=.7, c1=.8, v2=1.0, v3=1.6, c3=1.4, c4=1.4)  # she begins as if it were nothing. By the time she gets to her sister she can't hold a note still
    where = lambda r: s.section(s.where(r[0][0] + .05)[0])[0]
    out, moves = said([r for k, r in TUNE if k != "miss"], HERS, lambda r: hush.get(where(r), 1.0), loose=lambda r: shaken.get(where(r), 1.1))
    for t, p, d, *_ in (n for _, r in TUNE for n in r):
        ledger.note("lead", t, p, d)
    under, clock = everybody("lead", [q for q in TUNE if q[0] != "miss"]), np.arange(s.N) / SR
    open_ = np.zeros(s.N, "f")
    for t, e in moves:
        open_ = np.maximum(open_, np.interp(clock, [t + .3 * (e - t), t + .55 * (e - t), e + .1, e + .25], [0, 1, 1, 0]).astype("f"))
    put(out, asked(), next(r[0][0] for k, r in TUNE if k == "miss"))
    return out + fx(under * open_[:, None], shelf(1800, -4)) * .055 / (10 ** (-22 / 20))


def hummed():
    """The same tune on vowels only, for the version he sings over."""
    return everybody("lead", [q for q in TUNE if q[0] != "miss"])


def other():
    """Her sister, who only ever answers."""
    rows = [r for _, r in others("other")]
    for t, p, d, *_ in (n for r in rows for n in r):
        ledger.note("other", t, p, d)
    return said(rows, SISTERS, pan=.26)[0]


def crowd():
    """The refrain, from the edges."""
    return everybody("crowd", others("crowd"))


def choir():
    """Nine deep men, wide, in the octave under the tune. They hold one note where she says three: when they said the words too they burbled."""
    rows = others("choir")
    rng, notes = np.random.default_rng(6), []
    for _, r in rows:
        for j, (t, p, d, w, k) in enumerate(r):
            notes.append((t, p - 12, d + (.05 if j + 1 < len(r) else 0), "ooh", .95 if k else .75))
    men = [replace(w, part="all") for w in people.crew([("all", "deep", float(rng.uniform(.9, 1.1)), pan, far, 0) for pan, far in zip((-.95, .95, -.7, .7, -.45, .45, -.2, .2, 0), (.3, .35, .1, .15, .5, .45, .7, .75, .9))])]
    out = people.sing(s.N, dict(all=notes), men, "square", wet=-11, seed=4)[: s.N]
    old = everybody("choir", rows)
    return out / out.std() * old.std() + .12 * old


PLAYERS = dict(lead=lead, hummed=hummed, answer=answer, other=other, crowd=crowd, choir=choir)
