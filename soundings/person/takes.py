"""Many takes of a line in, one out. A record's vocal is the best pieces of several, joined where nobody can hear it.

    have = [Take.read(path, start) ...]             start: where the file's first sample is on the song's clock
    h = hear(take, lines), or hear_all(paths, start, lines)   what was sung: each syllable's place, how clearly it was said, how far off its note, and what is wrong
    one = comp([h, ...], order, want, used)          one take out of them, and which syllable came from which. The order is a listener's, best first
    ask([wav, ...], CHOOSE)                          the clips and the question for that listener, one of them hidden twice

It throws out what is wrong and never says which of the good ones is better: what listeners choose is not in these numbers (person.md, "Takes and finish")."""
import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import firwin2, oaconvolve

from ..sound import passband
from .. import SR

FS = 16000
READER = "facebook/wav2vec2-large-960h-lv60-self"  # Apache 2.0. It writes down the letters it hears and does not finish anybody's sentence, so a swallowed "the" is missing
GUESSER = "openai/whisper-small.en"  # Apache 2.0. It does finish people's sentences, so what even it can't hear is really gone
SPELT = dict(ohn="on", mm="m", ooh="oo")  # words a page spells for the mouth and not for the eye
MARKS = "*^!<_\\/=>.,?\"-"
dB = lambda v: 20 * np.log10(np.maximum(v, 1e-7))


@dataclass
class Take:
    name: str
    y: np.ndarray  # mono, 48 kHz
    start: float

    @staticmethod
    def read(path, start, name=None):
        import soxr
        y, r = sf.read(path, dtype="float32", always_2d=True)
        return Take(name or Path(path).stem, soxr.resample(y.mean(1), r, SR).astype("f") if r != SR else y.mean(1), float(start))

    @property
    def end(self):
        return self.start + len(self.y) / SR


@dataclass
class Said:
    """One syllable as this take has it, on the song's clock."""
    note: object
    line: int
    start: float
    end: float
    clear: float  # 0 to 1: how sure a reader is of its worst letter
    off: float  # semitones from the written note, nan where there was no pitch to find


@dataclass
class Heard:
    take: Take
    said: list
    text: str  # what a reader with no idea of the words writes down
    guess: str = ""  # and one that guesses, asked only when the first leaves something out
    wrong: list = field(default_factory=list)  # (syllable number or None, seconds, what)

    def bad(self, i):
        return [w for k, _, w in self.wrong if k == i]


def plain(word):
    w = "".join(c for c in word.lower().replace("’", "'") if c.isalpha() or c == "'")
    return SPELT.get(w, w)


def sung(lines):
    """(line number, note) for every syllable; a "~" belongs to the one before it."""
    return [(j, n) for j, l in enumerate(lines) for n in l.notes if n.word.strip(MARKS) not in ("~", "")]


@lru_cache(1)
def reader():
    os.environ.setdefault("HF_HOME", str(Path.home() / ".cache/soundings-voices/hf"))
    if any(Path(os.environ["HF_HOME"]).glob("hub/models--" + READER.replace("/", "--") + "/snapshots/*/config.json")):
        os.environ.setdefault("HF_HUB_OFFLINE", "1")  # here already: nobody has to be asked for it again
    import torch
    from transformers import AutoModelForCTC, AutoProcessor
    torch.set_num_threads(3)
    p = AutoProcessor.from_pretrained(READER)
    return p, AutoModelForCTC.from_pretrained(READER).eval()


@lru_cache(1)
def guesser():
    reader()
    from transformers import WhisperForConditionalGeneration, WhisperProcessor
    return WhisperProcessor.from_pretrained(GUESSER), WhisperForConditionalGeneration.from_pretrained(GUESSER).eval()


def guess(y):
    import soxr
    import torch
    p, m = guesser()
    with torch.inference_mode():
        return p.batch_decode(m.generate(p(soxr.resample(y, SR, FS), sampling_rate=FS, return_tensors="pt").input_features, max_new_tokens=120), skip_special_tokens=True)[0].strip()


def letters(y):
    """The chance of every letter, fifty times a second."""
    import soxr
    import torch
    p, m = reader()
    with torch.inference_mode():
        x = p(soxr.resample(y, SR, FS), sampling_rate=FS, return_tensors="pt").input_values
        return torch.log_softmax(m(x).logits[0], -1)


def align(logp, words):
    """Where each word's letters are. [(first frame, last frame, the least likely letter's best chance)]"""
    import torch
    from torchaudio.functional import forced_align
    p, _ = reader()
    v = p.tokenizer.get_vocab()
    ids, owner = [], []
    for i, w in enumerate(words):
        for c in w.upper():
            if c in v:
                ids.append(v[c])
                owner.append(i)
    path, score = forced_align(logp[None], torch.tensor([ids]), blank=p.tokenizer.pad_token_id)
    path, score = path[0].numpy(), score[0].exp().numpy()
    spans, k, last = [[] for _ in words], -1, p.tokenizer.pad_token_id
    best = np.zeros(len(ids))
    for f, (t, s) in enumerate(zip(path, score)):
        if t != p.tokenizer.pad_token_id:
            k += t != last
            best[k] = max(best[k], s)
            spans[owner[k]].append(f)
        last = t
    worst = np.ones(len(words))
    for o, b in zip(owner, best):
        worst[o] = min(worst[o], b)
    return [(s[0], s[-1], w) if s else (0, 0, 0.) for s, w in zip(spans, worst)]


def loud(y, ms=10):
    h = int(SR * ms / 1000)
    n = len(y) // h
    return dB(np.sqrt((y[: n * h].reshape(n, h) ** 2).mean(1)))


def high(y, at=4000):
    return passband(y, at, order=3)


def pitch(y):
    from ..voice import take
    import soxr
    z = soxr.resample(y, SR, take.FS).astype("f")
    h = take.hear(z / (np.abs(z).max() + 1e-9) * .7)
    return h.pitch  # every 5 ms


def meant(n, t):
    """The pitch asked for at song time t."""
    return n.pitch + (np.interp(t - n.start, *zip(*n.bend)) if n.bend else 0)


def hear(take, lines):
    """Everything that can be found out about a take without liking it."""
    notes = sung(lines)
    logp = letters(take.y)
    pr, _ = reader()
    step = len(take.y) / SR / len(logp)
    spots = align(logp, [plain(n.word) for _, n in notes])
    p, e = pitch(take.y), loud(take.y)
    top = np.percentile(e, 95)
    said, wrong = [], []
    for i, ((j, n), (a, z, c)) in enumerate(zip(notes, spots)):
        a, z = take.start + a * step, take.start + (z + 1) * step
        k = np.arange(int((max(a, n.start) + .04 - take.start) * 200), int((max(z, min(n.end, n.start + .5)) - .03 - take.start) * 200))
        k = k[(k >= 0) & (k < len(p))]
        q = p[k] - np.array([meant(n, take.start + v / 200) for v in k])
        q = q[np.isfinite(q)]
        q = q - 12 * np.round(q / 12)  # a pitch follower's octave mistake isn't his
        off = float(np.median(q)) if len(q) > 4 else np.nan
        said.append(Said(n, j, a, z, float(c), off))
        if n.end - n.start > .2 and abs(off) > (.5 if n.bend else .8):  # a word thrown away has no note to miss
            wrong.append((i, a, f"off its note by {off:+.1f}"))
    h = Heard(take, said, pr.decode(logp.argmax(-1)), wrong=wrong)
    words = [plain(s.note.word) for s in said]
    if doubt := [i for i in missing(h.text, words) if said[i].clear < .2]:  # one reader leaves it out: ask the other
        h.guess = guess(take.y)
        wrong += [(i, said[i].start, f"'{words[i]}' is not there or is another word") for i in set(doubt) & set(missing(h.guess, words))]
    for t in clicks(take):
        i = owner(said, t)
        if not set("".join(words[max(0, i - 1): i + 2])) & set("tkpdbgcx"):  # those click by nature
            wrong.append((i, t, "a click"))
    for t, gap, _ in loose(h):
        wrong.append((owner(said, t), t, f"its last consonant comes {1000 * gap:.0f} ms after the rest of it"))
    # singing where nothing is written
    v = np.isfinite(p[::2])[: len(e)]
    for s, nxt in zip(said, said[1:] + [None]):
        a, z = max(s.end, s.note.end) + .25, (nxt.start - .15 if nxt else take.end)
        k = np.arange(int((a - take.start) * 100), min(int((z - take.start) * 100), len(v)))
        if len(k) > 12 and (on := v[k] & (e[k] > top - 24)).sum() > 12:
            wrong.append((None, take.start + k[np.argmax(on)] / 100, "a sound with a pitch where nobody should be singing"))
    wrong.sort(key=lambda r: r[1])
    return h


KEPT = Path.home() / ".cache/soundings-voices/heard"


def _one(job):
    import hashlib
    import pickle
    path, start, lines, name = job
    size = Path(path).stat()
    k = KEPT / (hashlib.sha1(repr((str(path), size.st_mtime_ns, size.st_size, start, lines, Path(__file__).stat().st_mtime_ns)).encode()).hexdigest()[:20] + ".pickle")
    if k.exists():
        return pickle.loads(k.read_bytes())
    h = hear(Take.read(path, start, name), lines)
    KEPT.mkdir(parents=True, exist_ok=True)
    k.write_bytes(pickle.dumps(h))
    return h


def hear_all(paths, start, lines, crew=3):
    """Takes of the same lines from their files, three at a time, each measured once and remembered."""
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context
    jobs = [(p, start, tuple(lines), Path(p).stem) for p in paths]
    if len(jobs) == 1:
        return [_one(jobs[0])]
    with ProcessPoolExecutor(min(crew, len(jobs)), mp_context=get_context("spawn")) as c:
        return list(c.map(_one, jobs))


def owner(said, t):
    return min(range(len(said)), key=lambda i: max(said[i].start - t, t - said[i].end, 0))


def missing(text, words):
    """Which syllables have letters that a reader left out of its own writing."""
    from difflib import SequenceMatcher
    a, b = "".join(words), "".join(c for c in text.lower() if c.isalpha() or c == "'")
    kept = np.zeros(len(a), bool)
    for m in SequenceMatcher(None, a, b, False).get_matching_blocks():
        kept[m.a: m.a + m.size] = True
    at, out = 0, []
    for i, w in enumerate(words):
        if w and kept[at: at + len(w)].mean() < .6:  # "its socks" is one long s, and that is how people say it
            out.append(i)
        at += len(w)
    return out


def clicks(take):
    """A jump that is over in two thousandths of a second and stands far over what is on both sides of it. A t is longer."""
    h = 48
    x = high(take.y, 5000)
    e = dB(np.sqrt((x[: len(x) // h * h].reshape(-1, h) ** 2).mean(1)))
    floor = dB(np.abs(take.y).max()) - 45
    n = 6
    before = np.array([e[max(0, i - n): max(1, i - 1)].max() for i in range(len(e))])
    after = np.array([e[min(len(e) - 1, i + 2): i + n + 1].max() if i + 2 < len(e) else 0 for i in range(len(e))])
    return [take.start + i * h / SR for i in np.flatnonzero((e > floor) & (e - before > 18) & (e - after > 18))]


def loose(h, least=.085):
    """[(when, seconds of nothing before it, how long it is)]: a closing s, t or ts that has come away from its word."""
    y, start = h.take.y, h.take.start
    e, s = loud(y, 5), loud(high(y), 5)
    top, out = np.percentile(e, 95), []
    for i, q in enumerate(h.said):
        w = plain(q.note.word)
        if not w or w[-1] not in "sz":  # "stopped" has its silence by right
            continue
        nxt = h.said[i + 1].start if i + 1 < len(h.said) else h.take.end
        a, z = int((q.start - start) * 200), min(len(e), int((min(nxt - .02, q.end + .25) - start) * 200))
        if z - a < 12:
            continue
        burst = a + 6 + int(np.argmax(s[a + 6: z])) if z > a + 7 else a
        low = e[a:burst] < min(top - 18, e[burst] - 7)
        run = 0
        k = burst - 1
        while k > a and not low[k - a] and burst - k < 14:  # back over the front of the burst itself
            k -= 1
        while k > a and low[k - a]:
            run, k = run + 1, k - 1
        if least < run * .005 < .4:
            f = burst
            while f < z and s[f] > s[burst] - 15:
                f += 1
            out.append((start + burst / 200, run * .005, (f - burst) / 200))
    return out



def mend(h):
    """The take with what can be put right by hand put right: a last s that hangs behind its word is pulled up to it and turned down, a stray sound between lines is faded away."""
    y, at = h.take.y.copy(), h.take.start
    for t, gap, long in loose(h):
        a, z, back = int((t - at - .01) * SR), int((t + long + .012 - at) * SR), int((gap - .045) * SR)
        i, f = max(0, a - back), int(.006 * SR)
        z = min(z, len(y))
        s = y[a:z].copy() * 10 ** (-4 / 20)
        ramp = np.ones(len(s))
        ramp[:f], ramp[-f:] = np.linspace(0, 1, f), np.linspace(1, 0, f)
        quiet = y[a - back: a].copy() if a >= back else np.zeros(back)  # what was in the gap goes behind it
        hole = np.concatenate([np.zeros(len(s)), quiet])
        edge = np.ones(len(hole))
        edge[:f] = np.linspace(1, 0, f)
        y[i: i + len(hole)] = y[i: i + len(hole)] * np.where(np.arange(len(hole)) < f, edge, 0) + hole
        y[i: i + len(s)] += s * ramp
    for k, t, _ in h.wrong:
        if k is None:
            before = max([s.end for s in h.said if s.end < t], default=at)
            after = min([s.start for s in h.said if s.start > t], default=h.take.end)
            c = np.arange(len(y)) / SR + at
            y *= np.interp(c, [before + .2, before + .3, after - .16, after - .1], [1, .03, .03, 1]).astype("f")
    return y


OCTAVES = np.array([90, 180, 350, 700, 1400, 2800, 5600, 10000.])


def colour(y):
    f = np.fft.rfftfreq(8192, 1 / SR)
    n = len(y) // 4096 - 1
    x = np.stack([y[i * 4096: i * 4096 + 8192] for i in range(n)]) * np.hanning(8192)
    p = (np.abs(np.fft.rfft(x)) ** 2)
    e = p.sum(1)
    p = p[e > e.max() * .01].mean(0)
    return 10 * np.log10(np.array([p[(f > o / 1.42) & (f < o * 1.42)].mean() for o in OCTAVES]) + 1e-12)


def alike(y, like):
    """The same take at the other one's level, and leaning up to 3 dB towards its tone, so a word from here can stand in a line from there."""
    d = colour(like) - colour(y)
    g = np.average(d, weights=[0, 1, 2, 2, 2, 1, 0, 0])
    lean = np.clip(d - g, -3, 3)
    fir = firwin2(1025, [0, *OCTAVES, SR / 2], 10 ** (np.array([lean[0], *lean, lean[-1]]) / 20), fs=SR)
    return (oaconvolve(y, fir, "same") * 10 ** (g / 20)).astype("f")


def joins(said, e, a0):
    """For every syllable and every pair of takes: what it costs to go from one to the other just before it, and at which second. e: how loud each take is, 200 times a second, dB under the singing."""
    n, m = len(said[0]), len(said)
    cost, where = np.zeros((n, m, m)), np.zeros((n, m, m))
    for i in range(1, n):
        for p in range(m):
            for q in range(m):
                if p == q:
                    continue
                a = min(said[p][i - 1].end, said[q][i - 1].end) - .02
                z = max(said[p][i].start, said[q][i].start) + .02
                a, z = sorted((a, z))
                k = np.arange(int((a - a0) * 200), max(int((z - a0) * 200), int((a - a0) * 200) + 2))
                both = np.maximum(e[p, k], e[q, k])
                b = int(np.argmin(both))
                where[i, p, q] = k[b] / 200
                cost[i, p, q] = .6 + np.clip((both[b] + 30) / 4, 0, 9)  # nothing at -30 dB under the singing, unbearable in the middle of a vowel
    return cost, where


def cheapest(cost, join):
    """Which take each syllable is sung by, so that all of it together costs least."""
    best, back = cost[0].copy(), np.zeros(cost.shape, int)
    for i in range(1, len(cost)):
        t = best[:, None] + join[i]
        back[i] = t.argmin(0)
        best = t.min(0) + cost[i]
    path = [int(best.argmin())]
    for i in range(len(cost) - 1, 0, -1):
        path.append(int(back[i][path[-1]]))
    return path[::-1]


def comp(heard, order=(), want=None, used=None):
    """One take made of the best of several. Returns (Take, [(syllable, take's name, seconds)] where it changes hands).

    order: names, best first, from a listener; what is not named comes after, in the order given.
    want: {(first syllable, last syllable): name}, a piece somebody asked for.
    used: {what is said: names} a dictionary this fills in. Give the same one for a whole song and words that come back are sung by another take.
    A path through all syllables: what is wrong costs most, then a join that would be heard, then not being the listener's favourite. So a clean favourite stays whole."""
    names = [h.take.name for h in heard]
    assert len(set(names)) == len(names), "two takes with one name"
    rank = {n: i for i, n in enumerate([*[n for n in order if n in names], *[n for n in names if n not in order]])}
    said = [h.said for h in heard]
    n, m = len(said[0]), len(heard)
    assert all(len(s) == n for s in said), "takes of different lines"
    a0, z0 = min(h.take.start for h in heard), max(h.take.end for h in heard)
    first = names.index(order[0]) if order and order[0] in names else min(range(m), key=lambda i: (sum(k is not None for k, *_ in heard[i].wrong), rank[names[i]]))
    y = np.zeros((m, int((z0 - a0) * SR) + 1), "f")
    ref = mend(heard[first])
    for i, h in enumerate(heard):
        x = ref if i == first else alike(mend(h), ref)
        k = int((h.take.start - a0) * SR)
        y[i, k: k + len(x)] = x[: y.shape[1] - k]
    e = np.stack([loud(x, 5) for x in y])
    top = np.percentile(e, 95)
    for i in range(m):  # no pitch curve needed: how loud it is where it is cut says it
        e[i] = np.convolve(np.pad(e[i], 2, "edge"), np.ones(5) / 5, "valid") - top
    cost = np.zeros((n, m))
    lines = [s.line for s in said[0]]
    words = {}
    for i in range(n):
        words.setdefault(lines[i], []).append(plain(said[0][i].note.word))
    for j, h in enumerate(heard):
        for i in range(n):
            was = (used or {}).get(" ".join(words[lines[i]]), ())
            heard_it = order and names[j] == order[0]  # somebody listened and chose it: that is believed over a reader of letters, which was wrong about a favourite once in twelve
            cost[i, j] = 12 * bool(not heard_it and [w for w in h.bad(i) if "last consonant" not in w]) + .25 * min(rank[names[j]], 4) + 2 * (names[j] in was)
        for (a, z), who in (want or {}).items():
            if who != names[j]:
                cost[a: z + 1, j] += 9
    join, where = joins(said, e, a0)
    path = cheapest(cost, join)
    gain = np.zeros_like(y)
    f, at, cuts = int(.014 * SR), 0, [(0, names[path[0]], a0)]
    for i in [*[i for i in range(1, n) if path[i] != path[i - 1]], None]:
        p = path[(i or n) - 1]
        c = int(where[i, p, path[i]] * SR) if i else y.shape[1]
        gain[p, at: c] = 1
        if i:
            cuts.append((i, names[path[i]], a0 + c / SR))
        at = c
    if len(cuts) > 1:
        w = np.hanning(f + 2)[1:-1]
        gain = np.stack([oaconvolve(g, w / w.sum(), "same") if g.any() else g for g in gain]).astype("f")
        gain /= np.maximum(gain.sum(0), 1e-6)
    if used is not None:
        for l, w in words.items():
            used.setdefault(" ".join(w), []).extend({names[path[i]] for i in range(n) if lines[i] == l})
    return Take("+".join(dict.fromkeys(names[p] for p in path)), (y * gain).sum(0), a0), cuts


CHOOSE = """Each is another take of the same line by the same singer, over the same band. A producer has to keep one.
1. Listen to each once, in order. One line each: does he mean it, and where does something happen to you, if anywhere?
2. Which would you keep, and which would you throw away first? Rank them all, saying how sure you are of each step.
3. For the best three: is there a word in it that another take does better? Name the word and the take.
4. Anything wrong in any of them: a word you can't make out, a sour note, a click, an s or a t that has come loose, a stray noise."""


def ask(paths, question=CHOOSE, words="", twice=None):
    """Clips and a brief for one blind listener, any question about any clips. twice: which one is hidden a second time (any, if left out). See references/listening.md."""
    import random
    from ..listen import blind as b
    paths = [str(p) for p in paths]
    d, clips = b.place(), [*paths, str(twice) if twice else random.choice(paths)]
    key = []
    for letter, i in zip("abcdefghijklmnopqrstuvwxyz", random.sample(range(len(clips)), len(clips))):
        b.write(d / f"{letter}.wav", b.even(b.hear(clips[i])[: b.LONG * b.SR]))
        key.append(f"{letter} = {clips[i]}")
    said = f'The words are "{words}".\n\n' if words else ""
    b.finish(d, key, b.LISTEN.format(files=b.listed(d)) + said + question.strip() + "\n\nSome may be identical. Say it when you are unsure; if two sound the same to you, say so. Describe what you hear before what you would do about it. Answer in plain words, with times.\n")
    return d
