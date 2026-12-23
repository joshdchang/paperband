"""Who sings: a grown person lying in the dark, an inch from an ear, hardly singing. Every line is said whole, once, by one mouth; its timing is bent on to the tune, and breath and a little voice go through it together (soundings/voice/line.py).

The first lead slid from note to note, high up, and three listeners heard a ghost, a theremin and "a little creature". So: straight on to the notes, no swells, small words short."""
import re

import numpy as np

from soundings.sound import band, bell, comp, fx, put, room, shelf, silence
from soundings.voice import whisper
from soundings.voice.line import Line
from .score import SCORE as s, SHEET as page, TUNE

DOWN = -12
# how each word is said (Kokoro's letters: A is ay, I is eye, O is oh)
SAYS = dict(that="ðˈæt", wasnt="wˈʌznt", me="mˈi", i="ˈI", only="ˈOnli", touched="tˈʌʧt", the="ðə", pillow="pˈɪlO", youre="jʊɹ", breathing="bɹˈiðɪŋ", like="lˈIk", somebody="sˈʌmbˌɑdi", counting="kˈWntɪŋ", can="kən", hear="hˈɪɹ", your="jʊɹ", eyes="ˈIz", are="ɑɹ", open="ˈOpən",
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
SAID = {"that wasnt me": "ðæt wˈʌznt mˌi.", "who told them where we sleep": "hˌu tˈOld ðɛm wˌɛɹ wi slˈip?", "dont turn over": "dˌOnt tɜɹn ˈOvəɹ.", "theyll take it for a yes": "ðAl tˌAk ɪt fɔɹ ə jˈɛs.", "say something": "sˌA sˈʌmθɪŋ.", "or say nothing": "ɔɹ sˌA nˈʌθɪŋ.", "you come an inch": "jˈu kˌʌm ɐn ˈɪnʧ."}
line = lambda row: " ".join(w for *_, w in words(row))


def told(row, who="af_nicole"):
    """A line, said whole by somebody, ready to be laid on its notes."""
    W = words(row)
    return Line([SAYS[w] for *_, w in W], who), [(row[a][0], row[z][0] + row[z][2] * .92 - row[a][0]) for a, z, _ in W]


power = lambda y: np.sqrt((y ** 2).mean()) + 1e-9
FULL = s.at(s.S("c3", 1), 3.9)  # from here on in the last chorus she sings with the town


def hers():
    """(section, when it begins, breath, voice) for each line she sings."""
    for j, (section, row) in enumerate(TUNE):
        if line(row) not in SAID:
            who, when = told(row)
            yield (section, row[0][0], *who.on(when, [(t, p + DOWN) for t, p, *_ in row], seed=j))


def breathed():
    """The whisper."""
    out = silence(s.N)
    for section, row in TUNE:
        if letters := SAID.get(line(row)):
            y = whisper.say(letters, .9)
            put(out, y / power(y) * .06, row[0][0] - .06, 0)
    for section, t, begin, y, _ in hers():
        if t < FULL or section != "c3":
            put(out, y / power(y) * .06, begin, 2 if section == "stairs" else 0)
    return fx(out, bell(230, 3, .8), bell(6500, -2.5, .7), comp(-24, 2.5, 4, 90))


def lead():
    """The little voice there is in it, out of the same mouth at the same moment."""
    out = silence(s.N)
    for section, t, begin, _, y in hers():
        y = np.stack([y, y], 1)
        put(out, y / power(y) * .07, begin)
    return fx(out, bell(190, 2, .8), bell(2800, -2, .8), shelf(4500, -4), comp(-24, 2.5, 6, 90))


TOWN = "am_michael bf_emma am_onyx af_bella bm_george am_fenrir af_sarah bm_lewis am_adam af_kore bm_fable am_puck bf_isabella af_heart".split()


def town(rows, people=28, seed=3):
    """The same words from people who don't sing for a living: every one another mouth, another size, late or early, off by his own amount, and not all of them in the same place."""
    out, away, rng = silence(s.N), silence(s.N), np.random.default_rng(seed)
    pans = rng.permutation(np.linspace(-1, 1, people))
    for j in range(people):
        name = TOWN[j % len(TOWN)]
        man, size = name[1] == "m", rng.normal(1, .045)
        down = -12 if man and j % 4 else -24 if man else (-12 if j % 2 else 0)
        late, off, far, loud = rng.normal(.01, .03), rng.normal(-5, 16), rng.random() < .4, rng.normal(0, 2.2) - (5 if down == 0 else 0)
        for k, row in enumerate(rows):
            who, when = told(row, name)
            slip = late + rng.normal(0, .015)
            begin, air, y = who.on([(t + rng.normal(0, .012), d) for t, d in when], [(t, p + down) for t, p, *_ in row], seed=100 * j + k, size=size, off=off, loose=2.2)
            y = y / power(y) * .07 + air.mean(1) / power(air) * .02
            y = np.stack([y, y], 1)
            if far:
                put(away, fx(y, shelf(3500, -7)), begin + slip + .02, loud - 5, pans[j])
            else:
                put(out, y, begin + slip, loud, pans[j])
    out = out + away + .35 * room(band(out * .5 + away, 200, 6000), .9, .8, 4500)
    return fx(out, bell(300, -2, .7), bell(2600, 3, .8), comp(-20, 2.5, 8, 120)) / np.sqrt(people) * 2


PLAYERS = dict(lead=lead, words=breathed)
