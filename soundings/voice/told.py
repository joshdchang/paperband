"""The tune told by instruments: one singer who isn't a person. (Josh, 23 Dec 2026: "use the real instruments to substitute for the voice, in a really refined great way such that it does not sound too orchestral and i can sub out later for my own voice recording.")

    from soundings.voice.told import told
    def lead(): return told(s, TUNE)                                     a warm singer for the whole song
    def lead(): return told(s, TUNE, how={"v1": "low", "c1": "open"})    another way for a section: a name from WAYS, or a dict of its own

TUNE is what the page gives a voice (sheet.py): her lines, her words. Two or three instruments are one person: something struck begins the word, as a consonant does; something that slides and swells holds it,
as a vowel does; something wide stands behind both when the band is big. One hand plays them all: the same moments, the same slides, the same swell, and they let go together.

It plays the words, not only the notes. A syllable written in CAPITALS is leaned on; the others are lighter, shorter and a hair early, and lightest of all when a line begins on one. Once in a line a step into the
longest word is slid to; everything else is said again, a repeated note always. The last word of a line falls away before its written end: that is the breath. Put it on the voice bus and nowhere else, and he can stand where it stands."""
import numpy as np

from .. import SR, instruments, ledger
from ..instruments.guitar import pedalsteel
from ..sound import comp, fx, silence

# How loud each of them is in the one voice. octave: semitones from the page. slides: how many times in a line the holder slides into a word instead of saying it; more than once is a trick people hear.
# Asked of two listeners who had to say who they would follow for three minutes, five ways of the same verse and chorus, each twice: this blend first both times (7 of 10), steel alone, a felt piano for the start and
# a cello alone behind it ("film score"), an electric played with a slide last ("a saxophone", "an animal").
BASE = dict(start="clean_guitar", hold="steel", begin=.75, vowel=.8, body=.5, size=.4, octave=0, body_octave=0, hold_octave=0, slides=1, breath=.12, wide=.2, seed=6)
WAYS = dict(low=dict(start="piano_felt", begin=1.0, vowel=.6, body=.4, size=.1, octave=-12),  # near and quiet: a verse. With more cello than that, or the string louder than the piano, a third listener heard "a slightly comic brassiness"
            open=dict(body_octave=-12),  # over a whole band: a chorus. The cello stays an octave under
            # somebody blowing holds the words. A fifth listener, four holders, each twice, put the saxophone first (8 / 6.5 / 8.5 for telling, a person, beauty), a flute or a trumpet next (7.5 / 6 / 8; hold_octave=12),
            # and the steel last (7 / 5 / 7.5: "metallic", "one note at a time")
            blown=dict(hold="saxophone", body=.7, size=.12), blown_open=dict(hold="saxophone", body_octave=-12),
            keys=dict(start="piano_felt", begin=1.0, vowel=0, body=0, size=0, octave=-12))  # a piano with a cloth over its strings, by itself, for the stillest place


def told(s, tune, how="open", level=.05):
    """how: one way for everybody, or {section: way}, or a list of ways for a section, one for each of its lines, the last one for the rest. Returns (samples, 2), every section about level loud while it plays, and nothing at all between the lines."""
    pick = lambda w: BASE | (WAYS[w] if isinstance(w, str) else w)
    groups = {}
    count = {}
    for section, line in tune:
        count[section] = i = count.get(section, -1) + 1
        here = how.get(section, "open") if isinstance(how, dict) else how
        way = pick(here[min(i, len(here) - 1)] if isinstance(here, list) else here)
        groups.setdefault((section, tuple(sorted(way.items()))), []).append(said(line, way))
    out, every = silence(s.N), {}
    for (section, way), lines in groups.items():  # one take of each way, so that the same person comes back
        every.setdefault(way, []).append((section, lines))
    for way, rows in every.items():
        y = person(s, [x for _, lines in rows for x in lines], dict(way))
        for _, lines in rows:
            mask = there(s, lines)
            sounding = there(s, lines, 0)[:, 0] > .5
            out += y * mask * np.float32(level / (np.sqrt((y[sounding] ** 2).mean()) + 1e-9))
    return fx(out, comp(-24, 2, 15, 140)).astype("f")


def said(line, way):
    """A line of the page as somebody would say it: [(seconds, midi, seconds long, how hard, leaned on)]."""
    got = []
    for i, (t, m, d, w, lean, *_) in enumerate(line):
        last, on = i == len(line) - 1, bool(lean)
        if last and d > .5:
            d = max(.4, d * (1 - way["breath"]))
        elif not on and d < .5:
            d *= .86
        got.append((t + (.008 if on else -.006), m + way["octave"], d, ((.84 if d > .7 else .76) if on else .44 if i == 0 else .52) * (.9 + .2 * ((i * 7 + round(t * 10)) % 5) / 4), on))  # no two alike
    return got


def there(s, lines, after=.35):
    g = np.zeros(s.N + SR, "f")
    for line in lines:
        g[max(0, round((line[0][0] - .02) * SR)): round((line[-1][0] + line[-1][2] + after) * SR)] = 1
    k = np.hanning(1441)
    return np.convolve(g, k / k.sum(), "same")[: s.N, None].astype("f")


def hand(s, lines):
    """How one person leans on every note: up to it, over the middle of a long one, and away."""
    g = np.zeros(s.N + SR, "f")
    for line in lines:
        top = max(n[1] for n in line)
        for i, (t, m, d, v, on) in enumerate(line):
            last, a, n = i == len(line) - 1, round(t * SR), max(2, round(d * SR))
            u = np.linspace(0, 1, n)
            e = np.interp(u, [0, .12, .45, 1], [.78, .9, 1, .5 if last and d > .6 else .8]) * (.62 + .45 * v) * (1 + .06 * (m == top))
            g[a: a + n] = np.maximum(g[a: a + n], e[: len(g[a: a + n])])
            z, k = a + n, round((.22 if last else .07) * SR)
            g[z: z + k] = np.maximum(g[z: z + k], (e[-1] * np.linspace(1, 0, k) ** 1.5)[: len(g[z: z + k])])
    k = np.hanning(1441)
    return np.convolve(g, k / k.sum(), "same")[: s.N, None].astype("f")


def vowel(s, lines, way):
    """One string under a bar with the pick hidden: a step into a leaned word is slid to, anything else is touched again."""
    row = []
    for line in lines:
        can = [i for i in range(1, len(line)) if line[i][4] and 0 < abs(line[i][1] - line[i - 1][1]) <= 2]
        slid = set(sorted(can, key=lambda i: -line[i][2])[: way["slides"]])  # into the longest: the word the line was going to
        for i, (t, m, d, v, on) in enumerate(line):
            if i in slid:
                row[-1][1].append((t - row[-1][0] - .06, m))
                row[-1][2] = t + d - row[-1][0]
            else:
                row.append([t, [(0, m)], d, v])
    if way["hold"] == "steel":
        return pedalsteel.play(s.N, [row], way["seed"], rock=.14, slow=.2, hide=.95, bright=.9, drive=.3, scoop=1.0, treble=.5, cone=3200, wet=.2, far=.12, loose=.5, hold=9)
    one = instruments.find(way["hold"])
    hidden = dict(hide=.8) if "hide" in one.settings else {}  # something struck has already said the word
    notes = [(t + u, m + way["hold_octave"], (path[j + 1][0] if j + 1 < len(path) else d) - u, v, "slide" if j and "slide" in one.ways else "") for t, path, d, v in row for j, (u, m) in enumerate(path)]
    return instruments.play(way["hold"], notes, s.N / SR, seed=way["seed"], who="lead", **hidden)


def person(s, lines, way):
    notes = sorted(n for line in lines for n in line)
    long, h = s.N / SR, hand(s, lines)
    on = np.zeros(s.N, bool)
    for t, m, d, *_ in notes:
        on[round(t * SR): round((t + d) * SR)] = True
    same = lambda y: y[: s.N] / (np.sqrt((y[: s.N][on] ** 2).mean()) + 1e-9)
    down = way["body_octave"]
    y = way["vowel"] * same(vowel(s, lines, way) * h) if way["vowel"] else silence(s.N)
    with ledger.quietly():
        if way["begin"]:
            more = dict(close=.2) if way["start"] == "piano_felt" else dict(drive=5, space=.2) if way["start"] == "clean_guitar" else {}
            y = y + way["begin"] * same(instruments.play(way["start"], [(t, m, min(d, 1.4) if way["vowel"] else d, v, *["flesh"] * (way["start"] == "clean_guitar")) for t, m, d, v, _ in notes], long, seed=way["seed"], **more))
        if way["body"]:
            y = y + way["body"] * same(instruments.play("cello", [(t, m + down, d + .08, .5) for t, m, d, v, _ in notes], long, seed=3, lift=.6) * h)
        if way["size"]:
            y = y + way["size"] * same(instruments.play("synth", [(t, m, d, .7) for t, m, d, v, _ in notes], long, seed=2, patch="warm", voices=1, wide=.5, glide=.05, shake=(6, 5.1, .6), cutoff=1300) * h)
    return ((1 - way["wide"]) * y.mean(1, keepdims=True) + way["wide"] * y).astype("f")
