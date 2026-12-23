"""How he is made to mean it, when he sang as if somebody were asleep next door.

Josh on his own take: "I kind of sing the first note rushed and don't have the right emphasis on things", "make it sound super duper pretty", "reducing some of the breathing and hissing noises", "I also sound very restrained".
What was tried, each judged by listeners who weren't told (dB and scores in songs/stay-till-the-static/NOTES.md):

    all of his timing moved to the page's          lost: every word moved is a word blurred ("watery", 7 for beauty where his own had 8.5)
    all of him sung again by the model             lost: "thinner, pinched, shiny", 6.5 for a real person where he has 9
    the choruses sung again, his mouth open        half: he lets it out more (8 for 7.5) and is less beautiful (7 for 8.5)
    him in the middle as he sang it, two of him    won: 8.5 for beauty where the version before had 7.5, and he lets it out more
      let out at the sides, his words weighed

So nothing he sang well is touched. Only words he rushed are moved (nudged), only what hisses is taken down (softened), what he means is weighed against what he doesn't (weights, Fader), the sound of his big words goes from the hum to the open
mouth (opened), and the letting go is done by the two beside him (let_out)."""
from dataclasses import replace

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, firwin2, oaconvolve, sosfiltfilt

from .. import SR
from ..sound import db
from . import engine, vocal
from .takes import Take, dB, loud, pitch

GRID, READER = 200, .03
# a man on the records when he leans on a word (War, Paper Teeth, Feels Like): how much of him is where, dB. A quiet man at a laptop has -3 at the bottom, -11 where the mouth is open, -17 above
LEANS = {150: -7., 480: -3.6, 1050: -6.2, 2150: -14., 4300: -17., 8500: -24.}
BANDS = ((80, 300), (300, 700), (700, 1500), (1500, 3000), (3000, 6000), (6000, 12000))


def colour(y):
    """How much of a sound is in each of BANDS, dB under all of it."""
    p, f = np.abs(np.fft.rfft(y)) ** 2, np.fft.rfftfreq(len(y), 1 / SR)
    all_ = p[(f > BANDS[0][0]) & (f < BANDS[-1][1])].sum() + 1e-20
    return np.array([10 * np.log10(p[(f >= a) & (f < z)].sum() / all_ + 1e-9) for a, z in BANDS])


def weights(h, hum, words=(), under=5.):
    """How hard each of his words is: what the page's hum does there, and over that what the words say. hum: (loudness every 5 ms, its middle) of the hum he sang to. words: {word: dB}, from the song."""
    e, middle = hum
    said = []
    for s in h.said:
        k = e[max(0, int(s.note.start * GRID)): max(1, int(s.note.end * GRID))]
        rel = float(np.percentile(k, 80) - middle) if len(k) else 0.
        rel = np.clip(rel + (1.5 if s.note.lean else -2.5), -9, 6) + dict(words).get(s.note.word.lower(), 0)
        said.append(replace(s, note=replace(s.note, hard=float(10 ** (rel / 24)))))
    return replace(h, said=said)


def nudged(h, far=.1, much=.65, most=.1, moved=(), held=()):
    """Only the words he rushed. One that comes further than `far` seconds from where the song has it goes most of the way there; nearer than that nobody hears it, and everybody hears the seam (moved from .06 on, three listeners in a row liked the
    unmoved one a little better). Everything else is the recording, sample for sample. moved: {word, or "word next": seconds later}, held: {word: seconds longer}, both as the song says."""
    y, T, S = h.take.y, h.take.start, h.said
    n, src, out = int(len(y) / SR * GRID), [h.take.start - .01], [h.take.start - .01]

    def pin(was, now):
        src.append(max(was, src[-1] + .01))
        out.append(max(now, out[-1] + .01))
    for i, s in enumerate(S):
        off, before = s.start + READER - s.note.start, S[i - 1] if i else None
        by = float(np.clip(-much * off, -most, most * 1.2)) if abs(off) >= far else 0.
        w, nxt = s.note.word.lower(), S[i + 1].note.word.lower() if i + 1 < len(S) else ""
        by = dict(moved).get(f"{w} {nxt}", dict(moved).get(w, by))
        if before is None or s.start - before.end > .12:
            pin(s.start - .1, s.start - .1 + by * (.7 if before else 1))
        pin(s.start, s.start + by)
        longer = dict(held).get(w, 0)
        if longer or i == len(S) - 1 or S[i + 1].start - s.end > .12:
            pin(s.end, s.end + longer + (0 if longer else .3 * by))
    end = T + len(y) / SR - .02
    pin(end, end)
    t = T + np.arange(n) / GRID
    when = np.interp(t, out, src)
    p = pitch(y)
    m = min(n, len(p))
    z = vocal.move(y, p, np.zeros(m), np.clip(when[:m] - T, 0, None))
    still = np.convolve((np.abs(when - t) < .0015).astype(float), np.ones(9) / 9, "same") > .99
    still = gaussian_filter1d(still.astype(float), 2)
    N = min(len(y), len(z))
    own = vocal.grow(np.where(still > .98, 1, still), N)
    at = lambda x: float(np.interp(x, src, out))
    said = [replace(s, start=at(s.start), end=min(at(s.end), at(nxt.start) if nxt else 1e9)) for s, nxt in zip(S, [*S[1:], None])]
    return replace(h, take=Take(h.take.name, (y[:N] * own + z[:N] * (1 - own)).astype("f"), T), said=said)


def softened(h, much=1., over=-15., most=9.):
    """Every s and t taken down by what it is over his own vowels, before anything brightens him."""
    y = h.take.y
    hiss, vowel = vocal.power(y, 4500, 11500, .004), vocal.power(y, 150, 3000, .05)
    n = min(len(hiss), len(vowel))
    loudest = np.percentile(vowel, 90)
    cut = np.clip(-.6 * much * np.maximum(0, dB(hiss[:n]) - dB(np.maximum(vowel[:n], loudest * .6)) - over), -most, 0)
    top = sosfiltfilt(butter(2, 3800, fs=SR, btype="highpass", output="sos"), y).astype("f")
    return replace(h, take=Take(h.take.name, y + top * (vocal.grow(db(gaussian_filter1d(cut, .8)), len(y)) - 1), h.take.start))


def opened(h, much=1.):
    """When a man lets a word out the sound leaves the hum at the bottom for the open mouth, 700 to 3000 Hz. His stays at the bottom, and that is what holding back sounds like; so on the words that weigh most it is moved there, on his vowels only."""
    y, at = h.take.y, h.take.start
    f, g = np.array([0, 150, 260, 420, 650, 900, 1400, 2000, 3200, 4500, 7000, SR / 2]), np.array([-5, -5, -3.5, 0, 4, 6, 5.5, 4.5, 3.5, 1.5, 0, 0])
    out = oaconvolve(y, firwin2(1025, f / (SR / 2), db(g * much)), "same").astype("f")
    t, w = [], []
    for s in h.said:
        k = float(np.clip((24 * np.log10(s.note.hard) + 4) / 6, 0, 1))
        a = s.start + READER + .03
        t += [a, max(s.end - .06, a + .01)]
        w += [k, k * .8]
    i, c = np.argsort(t, kind="stable"), np.arange(len(y) // (SR // GRID)) / GRID + at
    here = np.clip(gaussian_filter1d(np.interp(c, np.array(t)[i], np.array(w)[i]), 7), 0, 1)
    hiss, vowel = vocal.power(y, 4500, 11500, .004), vocal.power(y, 120, 3000, .012)
    n = min(len(here), len(hiss), len(vowel))
    here = vocal.grow(gaussian_filter1d(here[:n] * np.clip((dB(vowel[:n]) - dB(hiss[:n]) - 4) / 8, 0, 1), 2), len(y))
    return replace(h, take=Take(h.take.name, y * (1 - here) + out * here, at))


def example(lead, path, most=4.8, rounds=4):
    """A few seconds of him at his most open, brought to where the men on the records are when they lean and no further: brighter than that and a listener called what came of it nasal and metallic. The model takes the colour of a voice from this and
    nothing else, so two lines sung from it are him, let out. Short, because the model reads it again for every piece. Made once and kept."""
    if path.exists():
        return path
    words = [(s, h) for h in lead for s in h.said if s.end - s.start > .3]
    open_ = lambda q: float(np.subtract(*colour(_piece(*q))[[2, 0]]))
    ys, at = [], 0.
    for s, h in sorted(words, key=open_, reverse=True):
        y = _piece(s, h)
        if at + len(y) / SR < most:
            ys += [y * .09 / np.sqrt((y ** 2).mean() + 1e-12), np.zeros(int(.06 * SR), "f")]
            at += len(y) / SR + .06
    y = np.concatenate(ys)
    for _ in range(rounds):
        g = np.clip(np.array(list(LEANS.values())) - colour(y), -12, 12) * .8
        y = oaconvolve(y, firwin2(2049, np.array([0, *LEANS, SR / 2]) / (SR / 2), db(np.array([g[0], *g, g[-1]]))), "same")
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, y / np.abs(y).max() * .7, SR)
    return path


def _piece(s, h):
    a, z = (int((t - h.take.start) * SR) for t in (s.start - .02, s.end + .02))
    y = h.take.y[max(0, a): z].copy()
    n = min(len(y) // 4, SR // 50)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return y


def let_out(some, like, seed=1, steps=12, gap=.4, longest=18.):
    """The same lines sung again, his mouth open. {when: Heard} in and out. Laid end to end in long pieces: that costs a third of what line by line does."""
    groups, seconds = [[]], 0.
    for a, h in sorted(some.items()):
        if groups[-1] and seconds + len(h.take.y) / SR > longest:
            groups.append([])
            seconds = 0.
        groups[-1].append(a)
        seconds += len(h.take.y) / SR + gap
    rest = np.zeros(int(gap * SR), "f")
    ys = [np.concatenate([q for a in g for q in (some[a].take.y * .06 / np.sqrt((some[a].take.y ** 2).mean() + 1e-12), rest)]).astype("f") for g in groups if g]
    out = {}
    for g, z in zip(groups, engine.again_as([(y, seed) for y in ys], like, steps)):
        i = 0
        for a in g:
            n = len(some[a].take.y)
            out[a] = replace(some[a], take=Take(some[a].take.name, z[i: i + n].copy(), some[a].take.start))
            i += n + len(rest)
    return out


def loudness(hum):
    """(the hum's loudness every 5 ms, its middle), for weights()."""
    e, p = dB(gaussian_filter1d(10 ** (loud(hum, 5) / 20), 4)), pitch(hum)
    n = min(len(e), len(p))
    return e[:n], float(np.median(e[:n][np.isfinite(p[:n])]))


class Fader(vocal.Vocal):
    """The desk, with one more hand on him after everything automatic: what the words say, straight onto the fader. Every machine before it brings his words closer together, so a word that has to step back is told so last.
    words: {word: dB}, or {"to$": dB} for a word only where it ends a line."""

    def __init__(self, *a, words=(), **k):
        super().__init__(*a, **k)
        self.words, self.said = dict(words), []

    def section(self, lines, lead, *a, **k):
        self.said = [s for h in lead for s in h.said]
        return super().section(lines, lead, *a, **k)

    def put(self, name, y, at, end=None):
        if self.words and self.said and name in ("dry", "near", "plate", "slap"):
            t, g = [], []
            for s, nxt in zip(self.said, [*self.said[1:], None]):
                w = s.note.word.lower()
                d = self.words.get(w + "$", self.words.get(w, 0)) if nxt is None else self.words.get(w, 0)
                t += [s.start + .01, max(s.end - .03, s.start + .04)]
                g += [d, d]
            i, c = np.argsort(t, kind="stable"), np.arange(len(y) // (SR // GRID)) / GRID + at
            hand = vocal.grow(db(gaussian_filter1d(np.interp(c, np.array(t)[i], np.array(g, float)[i]), 5)), len(y))
            y = y * (hand if y.ndim == 1 else hand[:, None])
        return super().put(name, y, at) if end is None else super().put(name, y, at, end)
