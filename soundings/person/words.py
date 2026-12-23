"""How every English word is said, and which of its sounds belong to which note.

A page splits words the way they are sung: "KITCH en", "SOME bo dy's", "riv er". Here the pieces of a line are put back into words, each word is looked up in the Carnegie Mellon
dictionary, and its sounds are cut where the page cut its letters. That works because the dictionary is kept here letter by letter (english.txt.gz: "kitchen" is k:K i:IH1 t: ch:CH e:AH0 n:N).
A word the dictionary lacks is said from its parts ("moonlit's", "runnin'"), and failing that, from its spelling, the way the dictionary's 125,000 words are spelt.

soundings sing words        how a song's words will be said, and which of them can be said another way
A song puts one right in song/score.py: SPELT = {"ohn": "on"} for a word it writes its own way, SOUNDS = {"wind": "W-AY1-N-D"} for one said another way.

The sounds are the dictionary's (ARPAbet, 1 where the stress is), which is what the singing model was taught. The dictionary is (c) 1993-2015 Carnegie Mellon University, free for any use with its
notice, which is in english.LICENSE; how common a word is comes from SCOWL (c) Kevin Atkinson, the same."""
import gzip
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from pathlib import Path

from ..voice import mouth

BOOK = Path(__file__).with_name("english.txt.gz")
VOWELS = set("AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW".split())
SHUT = set("P T K F S SH CH TH HH".split())  # the voice stops while these are made
TOGETHER = {"th", "ch", "sh", "ph", "gh", "wh", "ck"}  # two letters, one sound: a page never cuts between them
LITTLE = set("a i o am an as at be by do go he hi if in is it me my no of oh on or so to up us we ah ow".split())  # the only words this short; the lists of common words are full of initials
WEAK = set("a and as at but can for from had has have her his in is it of or some than that the them to was were with your".split())
LAWYERS = {a + b for a in ("here", "there", "where") for b in ("in", "by", "of", "on", "to", "at", "with", "upon", "under", "from")}  # nobody sings "herein", and everybody sings "here in"
# Where the dictionary's first answer is the wrong word for a song. Everything else takes its first, which is also what the model was taught.
RATHER = {"wind": "W IH1 N D", "live": "L IH1 V", "lead": "L IY1 D", "read": "R IY1 D", "tears": "T IH1 R Z", "tear": "T EH1 R", "close": "K L OW1 Z", "use": "Y UW1 Z", "wound": "W UW1 N D", "was": "W AH0 Z", "a": "AH0",
          "our": "AW1 ER0", "does": "D AH1 Z", "bow": "B OW1", "row": "R OW1", "either": "IY1 DH ER0", "been": "B IH1 N", "because": "B IH0 K AO1 Z", "just": "JH AH1 S T", "winds": "W IH1 N D Z"}
CLASS = dict(ae="AE", ah="AA AO", ai="AY", au="AW", aw="AO AA", ee="IY", eh="EH", ei="EY", er="ER", ih="IH", oh="OW", oo="UW", oy="OY", uh="AH", uu="UH")
CLASS = {k: set(v.split()) for k, v in CLASS.items()}


def vowel(p):
    return p.rstrip("012") in VOWELS


def shut(p):
    return p in SHUT


@dataclass(frozen=True)
class Said:
    """What one note is sung on."""
    sounds: tuple  # ("K", "IH1", "CH")
    whole: str  # the word it is part of: "kitchen"
    held: bool = False  # the same syllable carried on to another note
    known: bool = True  # False if it was worked out from the spelling

    @property
    def onset(self):
        """The sounds before the vowel."""
        return self.sounds[: next((i for i, p in enumerate(self.sounds) if vowel(p)), 0)]

    @property
    def coda(self):
        return self.sounds[max((i + 1 for i, p in enumerate(self.sounds) if vowel(p)), default=len(self.sounds)):]


# the dictionary
@lru_cache(1)
def book():
    """word -> (how common: 1 everybody's, 2 most people's, 3 rare or a name, [each way it is said: ((letters, (sounds)), ...)])"""
    out = {}
    with gzip.open(BOOK, "rt") as f:
        for row in f:
            w, rank, *ways = row.rstrip("\n").split("\t")
            out[w] = int(rank), ways
    return out


def _unpack(w, way):
    out, i = [], 0
    for c in way.split(" "):
        n = 2 if c[:1] == "2" else 1
        sounds = c.lstrip("2").split("-") if c.lstrip("2") else []
        out.append((w[i: i + n], tuple(sounds)))
        i += n
    return tuple(out)


def _pack(chunks):
    return " ".join(("2" if len(a) == 2 else "") + "-".join(p) for a, p in chunks)


def common(w):
    if len(w) <= 2 and w not in LITTLE or w in LAWYERS:
        return 3
    return book().get(w, (4,))[0]


def sounds_of(way):
    return tuple(p for _, q in way for p in q)


HUM = re.compile(r"h?m+|n+")


@lru_cache(None)
def ways(w):
    """Every way a word can be said, the likeliest first, and how it was found: "book", "parts" or "spelling"."""
    if w in book() and HUM.fullmatch(w) is None:
        got = [_unpack(w, q) for q in book()[w][1]]
        first = RATHER.get(w)
        return sorted(got, key=lambda q: " ".join(sounds_of(q)) != first) if first else got, "book"
    if HUM.fullmatch(w):
        return [((w, ("HH", "M") if w[0] == "h" else (w[0].upper(),)),)], "book"
    short = re.sub(r"(.)\1{2,}", r"\1", w)  # nooooo
    if short != w:
        two = re.sub(r"(.)\1{2,}", r"\1\1", w)
        best = min((two, short), key=common)
        got, how = ways(best)
        return [_stretched(q, w) for q in got], how
    if got := _parts(w):
        return got, "parts"
    return _spelt(w), "spelling"


def _stretched(way, w):
    """The same sounds under a longer spelling of the word: "nooo"."""
    out, i = [], 0
    for a, p in way:
        j = i
        for ch in a:
            while j < len(w) and w[j] == ch:
                j += 1
        out.append((w[i:j], p))
        i = j
    return tuple(out)


def _with(way, end, sounds):
    return (*way, (end, tuple(sounds)))


def _parts(w):
    """A word made from words: a stem and an ending, or two words together."""
    if got := _ended(w):
        return got
    for i in range(3, len(w) - 2):  # moonlit
        a, b = w[:i], w[i:]
        if common(a) <= 2 and common(b) <= 2:
            return [(*ways(a)[0][0], *((x, tuple(p.replace("1", "2") for p in q)) for x, q in ways(b)[0][0]))]
    return None


def _ended(w):
    stem = lambda s: ways(s)[0] if s in book() else None
    hiss = lambda q: ["AH0", "Z"] if q[-1] in ("S", "Z", "SH", "ZH", "CH", "JH") else ["S"] if q[-1] in SHUT else ["Z"]
    for end, near in (("'s", ""), ("s'", ""), ("'", ""), ("s", ""), ("es", ""), ("'d", ""), ("'ll", ""), ("'ve", ""), ("'re", ""), ("n't", ""), ("in'", "ing"), ("ed", ""), ("d", ""), ("ing", ""), ("er", ""), ("ers", ""), ("est", ""), ("ly", ""), ("y", ""), ("ness", ""), ("less", ""), ("ful", ""), ("ward", ""), ("wards", "")):
        if not w.endswith(end) or len(w) - len(end) < 2:
            continue
        s = w[: -len(end)]
        if near:  # runnin'
            if got := stem(s + near) or _ended(s + near):
                return [tuple([(a, tuple("N" if p == "NG" else p for p in q)) if k >= len(way) - 2 else (a, q) for k, (a, q) in enumerate(way)])[:len(way)] for way in map(lambda x: _trim(x, len(w)), got)]
            continue
        tries = [s] + ([s + "e"] if end[0] in "ei'" and end not in ("'s", "'") else []) + ([s[:-1]] if len(s) > 3 and s[-1] == s[-2] and end[0] in "ei" else []) + ([s[:-1] + "y"] if s[-1] == "i" else [])
        for t in tries:
            got = stem(t)
            if not got or (end not in ("'s", "s'", "'") and common(t) > 2 and len(t) < 6):
                continue
            out = []
            for way in got[:3]:
                q = sounds_of(way)
                add = {"'s": hiss(q), "s": hiss(q), "es": hiss(q), "s'": hiss(q) if q[-1] not in ("S", "Z") else [], "'": [], "'d": ["AH0", "D"] if q[-1] in ("D", "T") else ["D"], "'ll": ["AH0", "L"] if not vowel(q[-1]) else ["L"], "'ve": ["AH0", "V"] if not vowel(q[-1]) else ["V"],
                       "'re": ["ER0"] if not vowel(q[-1]) else ["R"], "n't": ["AH0", "N", "T"], "ing": ["IH0", "NG"], "er": ["ER0"], "ers": ["ER0", "Z"], "est": ["AH0", "S", "T"], "ly": ["IY0"] if q[-1] == "L" else ["L", "IY0"], "y": ["IY0"], "ness": ["N", "AH0", "S"], "less": ["L", "AH0", "S"], "ful": ["F", "AH0", "L"], "ward": ["W", "ER0", "D"], "wards": ["W", "ER0", "D", "Z"]}.get(end)
                if end in ("ed", "d"):
                    add = ["AH0", "D"] if q[-1] in ("D", "T") else ["T"] if q[-1] in SHUT else ["D"]
                out.append(_with(_trim(way, len(w) - len(end)), end, add))
            return out
    return None


def _trim(way, n):
    """The stem's sounds over as many letters as are left of it."""
    out, i = [], 0
    for a, p in way:
        out.append((a[: max(0, n - i)], p))
        i += len(a)
    if i < n:
        out.append(("x" * (n - i), ()))
    return tuple(out)


# from the spelling alone
@lru_cache(1)
def _model():
    """How often each letter and its sound follow the three before them, over the whole dictionary."""
    seen, after = Counter(), defaultdict(Counter)
    can = defaultdict(set)
    for w, (rank, said) in book().items():
        if not w.isalpha():
            continue
        q = ["^", "^", "^", *said[0].split(" "), "$"]
        chunks, i, row = q[3:-1], 0, ["^"] * 3
        for c in chunks:
            n = 2 if c[:1] == "2" else 1
            can[w[i: i + n]].add(c)
            row.append(w[i: i + n] + ":" + c)
            i += n
        row.append("$")
        weight = 3 if rank == 1 else 2 if rank == 2 else 1
        for j in range(3, len(row)):
            for k in range(4):
                after[tuple(row[j - k: j])][row[j]] += weight
    del seen
    total = {k: sum(v.values()) for k, v in after.items()}
    return after, total, can


def _spelt(w, beam=60):
    after, total, can = _model()
    letters = re.sub(r"[^a-z]", "", w) or "a"

    def chance(past, new):
        for k in range(3, -1, -1):
            ctx = tuple(past[len(past) - k:])
            if k == 0 or ctx in after and new in after[ctx]:
                n = after[ctx].get(new, .1) / total[ctx]
                return math.log(n) - .9 * (3 - k)
    live = {0: [(0., ("^",) * 3)]}
    for i in range(len(letters)):
        for score, past in sorted(live.get(i, ()), reverse=True)[:beam]:
            for n in (1, 2):
                if i + n <= len(letters):
                    for c in can.get(letters[i: i + n], ()):
                        new = letters[i: i + n] + ":" + c
                        live.setdefault(i + n, []).append((score + chance(past, new), past + (new,)))
    done = []
    for score, past in live.get(len(letters), ()):
        q = " ".join(x.split(":")[1] for x in past[3:])
        done.append((score + chance(past, "$") - 4 * abs(q.count("1") - 1), q))
    done = [q for _, q in sorted(set(done), reverse=True)[:12]]
    return [_unpack(letters, q) for q in done] or [tuple((ch, ()) for ch in letters)]


# cutting a word where the page cuts it
def cut(way, pieces):
    """[sounds of each piece], and how badly the page's cuts fit the word (0 is well). None if they can't."""
    marks, at = [], 0
    for q in pieces[:-1]:
        at += len(q)
        marks.append(at)
    sounds, i, bad = [], 0, 0
    want = [None] * len(marks)
    for a, p in way:
        for k, m in enumerate(marks):
            if m == i and want[k] is None:
                want[k] = len(sounds)
            elif i < m < i + len(a) and len(a) == 2:
                if a in TOGETHER and p:
                    return None
                bad += 1 if vowel(p[0] if p else "T") else 0
                want[k] = len(sounds) + (len(p) if p[:1] == ("NG",) else 0)
        sounds += p
        i += len(a)
    want = [len(sounds) if q is None else q - (0 < q < len(sounds) and sounds[q - 1] in ("W", "Y", "HH") and vowel(sounds[q])) for q in want]  # no syllable ends on a W
    n, m, spots = len(pieces), len(sounds), [i for i, p in enumerate(sounds) if vowel(p)]
    if len(spots) >= n:  # every piece gets a vowel, and the cuts move as little as they can
        best = None
        for c in combinations(range(1, m), n - 1):
            e = (0, *c, m)
            if all(any(x <= v < y for v in spots) for x, y in zip(e, e[1:])):
                cost = sum(abs(x - y) for x, y in zip(c, want))
                if best is None or cost < best[0]:
                    best = cost, c
        e = (0, *best[1], m)
        return [tuple(sounds[x:y]) for x, y in zip(e, e[1:])], bad + .4 * (len(spots) - n) + .1 * best[0]
    e, out, last = (0, *sorted(want), m), [], None
    for x, y in zip(e, e[1:]):  # more notes than vowels: "wo rld". The vowel is carried on
        q = tuple(sounds[x:y])
        v = [p for p in q if vowel(p)]
        if not v and last:
            q = (last, *q)
        last = v[-1] if v else last
        out.append(q)
    return out, bad + 2. * (n - len(spots))


def _agrees(way, pieces):
    """Whether real words that also make a longer one ("now here") keep their own vowels in it."""
    got = cut(way, pieces)
    if got is None:
        return False
    for part, q in zip(pieces, got[0]):
        strong = {p[:2] for p in q if p[-1] in "12"}
        own = {p[:2] for v in ways(part)[0] for p in sounds_of(v) if vowel(p)}
        if strong and not strong & own:
            return False
    return True


STOP = re.compile(r"[.,?;:…]")


def group(pieces):
    """The pieces of one line, put back into words: [(first, last + 1)]. pieces: as the page has them."""
    bare = [mouth.word(p) for p in pieces]
    n, best = len(pieces), [(0., [])]
    for z in range(1, n + 1):
        found = []
        for a in range(max(0, z - 7), z):
            if any(STOP.search(p.rstrip("*^<_\\/=!")[-1:]) for p in pieces[a: z - 1]):
                continue
            bits = [b.rstrip("-") for b in bare[a:z]]
            cost = _price(tuple(bits), any(b.endswith("-") for b in bare[a: z - 1]))
            if cost is not None:
                found.append((best[a][0] + cost, best[a][1] + [(a, z)]))
        best.append(min(found, key=lambda r: r[0]))
    return best[n][1]


@lru_cache(None)
def _price(bits, told=False):
    whole, n = "".join(bits), len(bits)
    if n == 1:
        easy = HUM.fullmatch(whole) or re.search(r"([a-z])\1\1", whole) or len(whole) > 2 and _ended(whole)
        return min({1: 1., 2: 1.4, 3: 3.5}.get(common(whole), 6.), 2. if easy else 9.)
    if told:
        return .5
    lone = [common(b) for b in bits]
    known = whole in book()
    if not known and not (made := _ended(whole)):
        if n > 5 or not whole.replace("'", "").isalpha():
            return None
        return 5 + n + 1.5 * sum(_price((b,)) <= 2 for b in bits)
    said = ways(whole)[0] if known else made
    fits = [c for c in (cut(q, bits) for q in said) if c]
    if not fits:
        return None
    cost = (1. if common(whole) <= 2 else 3.) if known else 2.4
    cost += .1 * (n - 1) + min(f for _, f in fits)
    if max(lone) <= 2 and not any(_agrees(q, bits) for q in said):
        cost += 1.5
    return cost


def _pick(said, pieces, leans, vowels, whole):
    """The way to say it that has a vowel for every note, its stress where the page leans, and the vowel the song has already given that syllable."""
    best = None
    for k, way in enumerate(said):
        got = cut(way, pieces)
        if got is None:
            continue
        q, cost = got
        cost += .3 * k
        for part, piece, lean in zip(q, pieces, leans):
            heart = [p for p in part if vowel(p)]
            if lean and len(pieces) > 1 and heart and all(p[-1] == "0" for p in heart):
                cost += .5
            want = CLASS.get(vowels.get(piece))
            if want and heart and whole not in WEAK and whole not in RATHER and not any(p.rstrip("012") in want for p in heart):
                cost += .35
        if best is None or cost < best[0]:
            best = cost, q
    return best[1] if best else None


def say(pieces, leans=None, spelt=None, sounds=None, vowels=None):
    """One line of a page, piece by piece ("~" carries the last one on): [Said], one for each note.

    leans: 2 or 0 for each piece, as Score.tune gives them. spelt, sounds: a song's SPELT and SOUNDS. vowels: {piece: vowel}, mouth.SAID if left out: a song that has said how a piece sounds is believed
    wherever the dictionary allows it."""
    spelt, sounds, vowels = spelt or {}, sounds or {}, mouth.SAID if vowels is None else vowels
    leans = leans or [0] * len(pieces)
    real = [i for i, p in enumerate(pieces) if mouth.word(p) != "~"]
    assert not real or real[0] == 0 or not pieces, "a line can't start with ~"
    marks = {i: "".join(ch for ch in pieces[i] if not ch.isalpha() and ch not in "'’") for i in real}
    names = {i: mouth.word(pieces[i]).replace("’", "'") for i in real}
    names = {i: spelt.get(b, b) for i, b in names.items()}
    out, spans = {}, group([names[i] + marks[i] for i in real])
    for a, z in spans:
        at, bits = real[a:z], [names[real[j]].rstrip("-") for j in range(a, z)]
        whole = "".join(bits)
        told = sounds.get(whole)
        if told:
            told = [tuple(told.replace("-", " ").split())]
            got = cut(_laid(whole, told[0]), bits)[0]
            known = True
        else:
            said, how = ways(whole)
            got = _pick(said, bits, [leans[i] for i in at], vowels, whole) or cut(_laid(whole, sounds_of(said[0])), bits)[0]
            known = how != "spelling"
        for i, q in zip(at, got):
            out[i] = Said(tuple(q) or ("AH0",), whole, known=known)
    for i, p in enumerate(pieces):
        if i not in out:
            out[i] = Said(out[i - 1].sounds, out[i - 1].whole, True, out[i - 1].known)
    row = [out[i] for i in range(len(pieces))]
    for i, (q, nxt) in enumerate(zip(row, row[1:])):
        if q.whole == "the" and vowel(nxt.sounds[0]) and not nxt.held:
            row[i] = Said(("DH", "IY0"), "the")  # the ice cream
    return row


def _laid(w, sounds):
    """Letters and sounds side by side for a way of saying it that somebody typed."""
    table = _costs()
    return _align(w, sounds, table) or tuple([(w[:-1], ()), (w[-1], sounds)])


# making the dictionary: python -m soundings.person.words build cmudict.dict scowl/final
PLAIN = dict(a="AE EY AA AH AO EH", b="B", c="K S CH SH", d="D T JH", e="EH IY IH AH ER", f="F V", g="G JH ZH", h="HH", i="IH AY IY AH Y", j="JH Y", k="K", l="L", m="M", n="N NG", o="AA OW AO AH UW UH W", p="P", q="K", r="R ER", s="S Z SH ZH", t="T CH SH D", u="AH UW UH Y W",
             v="V F", w="W V", x="K S", y="IY AY IH Y", z="Z S T", th="TH DH T", ch="CH K SH", sh="SH", ph="F", ck="K", ng="NG", gh="G F", wh="W HH", ee="IY", ea="IY EH EY", oo="UW UH", ou="AW AH UW", ow="OW AW", oy="OY", oi="OY", au="AO", aw="AO", ai="EY", ay="EY", ey="IY EY", ie="IY AY", ei="EY IY",
             er="ER", ir="ER", ur="ER", oa="OW", ew="UW", kn="N", wr="R", qu="K", ue="UW", tt="T", ll="L", ss="S", pp="P", rr="R", nn="N", mm="M", dd="D", gg="G", bb="B", ff="F", cc="K", zz="Z", **{"'": ""})


@lru_cache(1)
def _costs():
    out = {}
    for a, q in PLAIN.items():
        for i, p in enumerate(q.split()):
            out[a, (p,)] = .3 + .15 * i
    out |= {("x", ("K", "S")): .3, ("x", ("G", "Z")): .5, ("u", ("Y", "UW")): .5, ("e", ()): .8, ("'", ()): .1, ("h", ()): 1.2, ("w", ()): 1.5, ("gh", ()): .5, ("qu", ("K", "W")): .3, ("ue", ()): 1., ("ew", ("Y", "UW")): .6, ("le", ("AH", "L")): .3, ("m", ("AH", "M")): 1.2, ("n", ("AH", "N")): 1.4, ("l", ("AH", "L")): 1.4,
            ("o", ("W", "AH")): .8, ("e", ("Y",)): 1.2, ("er", ("R",)): 1., ("ed", ("T",)): .6, ("ed", ("D",)): .6, ("i", ("AY", "AH")): 2.}
    return out


def _align(w, sounds, table, other=3.):
    """The likeliest way the letters make the sounds."""
    plain = tuple(p.rstrip("012") for p in sounds)
    n, m = len(w), len(sounds)
    best = {(0, 0): (0., None)}
    for i in range(n):
        for j in range(m + 1):
            if (i, j) not in best:
                continue
            c0 = best[i, j][0]
            for a in (1, 2):
                if i + a > n:
                    break
                for b in (0, 1, 2):
                    if j + b > m:
                        break
                    c = table.get((w[i: i + a], plain[j: j + b]))
                    if c is None:
                        if a == 2 or b == 2 and i + 1 < n and j + 2 < m:
                            continue
                        c = other if b < 2 else 2 * other
                        if b and vowel(plain[j]) != (w[i] in "aeiouy"):
                            c += 2
                    e = best.get((i + a, j + b))
                    if e is None or c0 + c < e[0]:
                        best[i + a, j + b] = c0 + c, (i, j)
    if (n, m) not in best:
        return None
    out, at = [], (n, m)
    while at != (0, 0):
        back = best[at][1]
        out.append((w[back[0]: at[0]], tuple(sounds[back[1]: at[1]])))
        at = back
    return tuple(out[::-1])


def build(dictionary, lists):
    rows = defaultdict(list)
    for row in Path(dictionary).read_text(encoding="utf-8").splitlines():
        w, *q = row.split("#")[0].split()
        w = re.sub(r"\(\d\)$", "", w)
        if re.fullmatch(r"[a-z']+", w):
            rows[w].append(tuple(q))
    rank, lost = {}, []
    for r, sizes in ((2, (40, 50)), (1, (10, 20, 35))):
        for size in sizes:
            for kind in ("english-words", "american-words", "english-contractions"):
                p = Path(lists) / f"{kind}.{size}"
                rank |= {w: r for w in p.read_text(encoding="latin-1").split()} if p.exists() else {}
    table, words = dict(_costs()), sorted(rows)
    for _ in range(4):  # count what goes with what, and go again
        seen, per = Counter(), Counter()
        for w in words[::4]:
            for a, p in _align(w, rows[w][0], table) or ():
                k = a, tuple(x.rstrip("012") for x in p)
                seen[k] += 1
                per[a] += 1
        table = {k: -math.log(v / per[k[0]]) + (.35 if len(k[0]) == 2 else 0) for k, v in seen.items() if v > 2}
    with gzip.GzipFile(BOOK, "wb", 9, mtime=0) as f:
        for w in words:
            if q := [_pack(x) for s in dict.fromkeys(rows[w]) if (x := _align(w, s, table))]:
                f.write(("\t".join([w, str(rank.get(w, 3)), *q]) + "\n").encode())
            else:
                lost.append(w)
    print("left out, their letters and sounds don't line up:", len(lost), *lost[:20])
    print(f"{len(words) - len(lost)} words, {BOOK.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "build":
        build(*sys.argv[2:])
    else:
        for q in say(sys.argv[1:]):
            print("-".join(q.sounds), q.whole)
