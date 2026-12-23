"""Who sings: a grown person lying in the dark, an inch from an ear, hardly singing. Every word is whispered, and under the whisper is just enough voice to know the note, down where that person talks.

The first lead slid from note to note, high up, and three listeners heard a ghost, a theremin and "a little creature". So: straight on to the notes, no swells, small words short, and a scoop only on NINE."""
import re
from functools import lru_cache

import numpy as np
from scipy.signal import butter, sosfiltfilt

from soundings import BUILD
from soundings.sound import bell, comp, fx, put, silence, trim
from soundings.voice import hum, people, singer, whisper
from soundings.voice.throat import RATE
from .score import SCORE as s, SHEET as page, TUNE

DOWN = -12
# how each word is said (Kokoro's letters: A is ay, I is eye, O is oh)
SAYS = dict(that="ðˈæt", wasnt="wˈʌznt", me="mˈi", i="ˈI", only="ˈOnli", touched="tˈʌʧt", the="ðə", pillow="pˈɪlO", youre="jʊɹ", breathing="bɹˈiðɪŋ", like="lˈIk", somebody="sˈʌmbˌɑdi", counting="kˈWntɪŋ", can="kæn", hear="hˈɪɹ", your="jʊɹ", eyes="ˈIz", are="ɑɹ", open="ˈOpən",
            you="jˈu", said="sˈɛd", good="ɡˈʊd", night="nˈIt", shutting="ʃˈʌTɪŋ", a="ə", drawer="dɹˈɔɹ", theres="ðɛɹz", drum="dɹˈʌm", on="ɑn", hill="hˈɪl", knock="nˈɑk", twice="twˈIs", **{"if": "ɪf"}, wake="wˈAk", once="wˈʌns", sleep="slˈip", they="ðˈA", came="kˈAm", come="kˈʌm", nine="nˈIn", miles="mˈIlz",
            **{"in": "ɪn"}, dark="dˈɑɹk", an="ɐn", inch="ˈɪnʧ", ah="ˈɑ", ee="ˈi", oh="ˈO", learned="lˈɜɹnd", name="nˈAm", but="bʌt", vowels="vˈWəlz", thats="ðˈæts", ruth="ɹˈuθ", her="hɜɹ", nightgown="nˈItɡˌWn", **{"with": "wɪð"}, big="bˈɪɡ", theyre="ðɛɹ", standing="stˈændɪŋ", beans="bˈinz", who="hˈu", told="tˈOld", them="ðɛm",
            where="wˈɛɹ", we="wi", wipe="wˈIp", feet="fˈit", hats="hˈæts", off="ˈɔf", nobody="nˈObədi", cough="kˈɔf", mind="mˈInd", third="θˈɜɹd", stair="stˈɛɹ", it="ɪt", tells="tˈɛlz", sixty="sˈɪksti", people="pˈipəl", holding="hˈOldɪŋ", their="ðɛɹ", breath="bɹˈɛθ", dont="dˈOnt", turn="tˈɜɹn", over="ˈOvəɹ", theyll="ðAl", take="tˈAk",
            **{"for": "fɔɹ"}, yes="jˈɛs", say="sˈA", something="sˈʌmθɪŋ", theyve="ðAv", such="sˈʌʧ", long="lˈɔŋ", way="wˈA", **{"or": "ɔɹ"}, no="nˈO", shoes="ʃˈuz", put="pˈʊt", out="ˈWt", evry="ˈɛvɹi", light="lˈIt", nothing="nˈʌθɪŋ")


def words(row):
    """[(first note, last note, word)] of a line: PIL- low is one word."""
    bare, out, j = [re.sub(r"[^a-z]", "", q[3].lower()) for q in row], [], 0
    while j < len(row):
        n = next((n for n in (3, 2, 1) if j + n <= len(row) and "".join(bare[j: j + n]) in SAYS), 0)
        assert n, f"no way to say {bare[j]!r} in {bare}"
        out.append((j, j + n - 1, "".join(bare[j: j + n])))
        j += n
    return out


# Lines that are only said, all in one breath, the way people talk when they have stopped performing. No voice under them.
SAID = {"who told them where we sleep": "hˌu tˈOld ðɛm wˌɛɹ wi slˈip?", "dont turn over": "dˌOnt tɜɹn ˈOvəɹ.", "theyll take it for a yes": "ðAl tˌAk ɪt fɔɹ ə jˈɛs.", "say something": "sˌA sˈʌmθɪŋ.", "or say nothing": "ɔɹ sˌA nˈʌθɪŋ.", "you come an inch": "jˈu kˌʌm ɐn ˈɪnʧ."}
line = lambda row: " ".join(w for *_, w in words(row))


@lru_cache(None)
def said(word, long):
    """One whispered word about that long, and where in it the voice would have begun. Kept in build/said."""
    kept = BUILD / f"said/{word}-{long}.npz"
    if kept.exists():
        z = np.load(kept)
        return z["y"], float(z["vowel"])
    x = whisper.spoken(SAYS[word] + ".", 1.0)
    w = 240
    e = np.sqrt((x[: len(x) // w * w].reshape(-1, w) ** 2).mean(1))
    on = np.flatnonzero(e > e.max() * .06)
    real = (on[-1] - on[0]) * w / 48000
    speed = float(np.clip(round(real / max(long, .1), 1), .6, 1.7))
    if abs(speed - 1) > .05:
        x = whisper.spoken(SAYS[word] + ".", speed)
        e = np.sqrt((x[: len(x) // w * w].reshape(-1, w) ** 2).mean(1))
        on = np.flatnonzero(e > e.max() * .06)
    low = sosfiltfilt(butter(2, [150, 900], fs=48000, btype="bandpass", output="sos"), x)
    v = np.sqrt((low[: len(low) // w * w].reshape(-1, w) ** 2).mean(1))
    vowel = int(np.argmax(v > v.max() * .5)) * w / 48000
    y = whisper.breathed(x, seed=len(word))
    a, z = max(0, on[0] * w - 720), min(len(y), on[-1] * w + 2400)
    y = trim(y[a:z].copy(), .006, .04)
    y, vowel = y / (np.sqrt((y ** 2).mean()) + 1e-9) * .06, vowel - a / 48000
    kept.parent.mkdir(exist_ok=True)
    np.savez(kept, y=y, vowel=vowel)
    return y, vowel


def breathed(tune=TUNE):
    """Every word of the song, whispered on its note."""
    out = silence(s.N)
    for section, row in tune:
        if letters := SAID.get(line(row)):
            y = whisper.say(letters, .9)
            put(out, y / (np.sqrt((y ** 2).mean()) + 1e-9) * .06, row[0][0] - .06, 0)
            continue
        for a, z, word in words(row):
            t, long, lean = row[a][0], row[z][0] + row[z][2] - row[a][0], max(q[4] for q in row[a:z + 1])
            y, vowel = said(word, round(min(long * .92, .62 if lean else .4), 1))
            put(out, y, t - vowel, (0 if lean else -5) + (2 if section == "stairs" else 0), 0)
    return fx(out, bell(230, 3, .8), bell(6500, -2.5, .7), comp(-24, 2.5, 4, 90))


def plain(tune=TUNE, down=DOWN):
    """The voice under it."""
    out = silence(s.N)
    for section in dict.fromkeys(k for k, _ in tune):
        rows, big = [], section in ("c1", "c2")
        for k, row in tune:
            if k == section and line(row) not in SAID:
                rows.append([(t, p + down, min(d * .86, (.62 if lean else .34) if not big else (.85 if lean else .45)), w + ("=" if w.strip(".,").upper() == "NINE" and d > .5 else ""), lean) for t, p, d, w, lean in row])
        if section == "c3" or not rows:
            continue
        a, z = max(0, rows[0][0][0] - .4), rows[-1][-1][0] + rows[-1][-1][2] + .7
        b = singer.performance(rows, a, z - a, 77, .004, gentle=.25, mouth=.95, clean=1.0, vary=.12, reach=.03)
        y = hum.sing(b, 341, size=1.04, wide=.75 if not big else .85, clear=.5 if not big else .75, edge=.05, air=0)  # no breath of its own: that was heard as a second whisper, late
        y = np.stack([y, y], 1)
        put(out, fx(y / (y.std() + 1e-9) * .07, comp(-24, 2.5, 6, 90)), a)
    return fx(out, bell(170, 2, .8), bell(420, -2, .8))


OPEN = dict(knock="ah", twice="la", inch="la", nine="la", miles="ah", dark="ah", wake="la", sleep="la", came="la", ah="ah", ee="la", oh="oh", learned="oh", name="la", vowels="ah", a="oh", once="ah")


def outloud(rows, hard=1.0):
    """The same lines for people who sing syllables: [(second, note, seconds, syllable, how hard)]."""
    out = []
    for r in rows:
        for a, z, word in words(r):
            for j in range(a, z + 1):
                t, p, d, _, lean = r[j]
                out.append((t, p, d * .92, OPEN.get(word, "la") if j == a else "la", hard * (1 if lean else .8)))
    return out


def sung():
    """The one time she sings: the whole town is in the room and nobody could be woken by it. A made-up young woman, and under her a made-up man."""
    rows = outloud([r for k, r in TUNE if k == "c3"])
    who = (people.Who("treble", 1.0, -.08, 0, .004, 0, .8, 1.5, "she"), people.Who("tenor", 1.0, .2, .1, .014, -4, .8, -2, "he"))
    y = people.sing(s.N, dict(she=rows, he=[(t, p - 12, *q) for t, p, *q in rows]), who, wet=-20, seed=6)
    return fx(y, bell(2900, 2, .8), comp(-22, 2.5, 6, 90)) * .9


def lead():
    return plain() + sung()


def high():
    """The harmony, as loud as the tune: one person on each side of your head."""
    rows = [[(t, p + DOWN, d * .85, w, k) for t, p, d, w, k in r] for r in page.sings("high")]
    out = silence(s.N)
    a, z = rows[0][0][0] - .4, rows[-1][-1][0] + 1.5
    for seed, pan, late, size in ((211, .8, .010, .98), (212, -.8, .018, 1.08)):
        y = hum.sing(singer.performance(rows, a, z - a, seed, late, gentle=.3, vary=.12, reach=.03), seed, size=size, wide=.85, clear=.7, edge=.05, air=0)
        put(out, np.stack([y, y], 1) / y.std() * .05, a, 0, pan)
    return out


PLAYERS = dict(lead=lead, words=breathed, high=high)
