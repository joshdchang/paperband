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
SAID = ("that wasnt me", "i only touched the pillow", "youre breathing like somebody counting", "i can hear your eyes are open", "you said good night like shutting a drawer", "thats ruth in her nightgown", "with no shoes on", "theyve put out evry light", "who told them where we sleep", "nobody knock",
        "mind the third stair", "it tells on you", "sixty people", "holding their breath", "dont turn over", "theyll take it for a yes", "say something", "or say nothing", "you come an inch")
QUIET = set("the a an are your youre in her with them we on for it their like theyll theyve can theres".split())  # words nobody leans on when they talk
talk = lambda row: " ".join(SAYS[w].replace("ˈ", "ˌ" if w in QUIET else "ˈ") for *_, w in words(row)) + "."


line = lambda row: " ".join(w for *_, w in words(row))


def told(row, down, who="af_nicole", speed=.8, last=""):
    """A line, said whole by somebody: who says it, when each word is and what the notes are. Only the words that are leaned on are held to the beat."""
    W = words(row)
    mouth = Line([SAYS[w] for *_, w in W[:-1]] + [last or SAYS[W[-1][2]]], who, speed)
    return mouth, *mouth.easy([(row[a][0], row[z][0] + row[z][2] * .92 - row[a][0]) for a, z, _ in W], [(t, p + down) for t, p, *_ in row], [max(q[4] for q in row[a:z + 1]) for a, z, _ in W])


power = lambda y: np.sqrt((y ** 2).mean()) + 1e-9
FULL = s.at(s.S("c3", 1), 3.9)  # from here on in the last chorus she sings with the town


def hers():
    """(section, when the line is, (begin, breath), (begin, voice)) for each line she sings."""
    for j, (section, row) in enumerate(TUNE):
        if line(row) not in SAID:
            mouth, when, notes = told(row, DOWN, speed=.62)  # slowly, so that there is less to stretch
            yield section, row[0][0], mouth.on(when, notes, seed=j)[:2], mouth.sung(when, notes, seed=j, loose=.7)


def breathed():
    """The whisper."""
    out = silence(s.N)
    for section, row in TUNE:
        if line(row) in SAID:
            y = whisper.say(talk(row), .82)
            put(out, y / power(y) * .06, row[0][0] - .06, 0)
    for section, t, (begin, y), _ in hers():
        if t < FULL or section != "c3":
            put(out, y / power(y) * .06, begin, 2 if section == "stairs" else 0)
    return fx(out, bell(230, 3, .8), bell(6500, -2.5, .7), comp(-24, 2.5, 4, 90))


def lead():
    """The little voice there is in it, out of the same mouth at the same moment."""
    out = silence(s.N)
    for section, t, _, (begin, y) in hers():
        y = np.stack([y, y], 1)
        put(out, y / power(y) * .07, begin)
    return fx(out, bell(190, 2, .8), bell(2800, -2, .8), shelf(4500, -4), comp(-24, 2.5, 6, 90))


TOWN = "am_michael bf_emma am_onyx af_bella bm_george am_fenrir af_sarah bm_lewis am_adam af_kore bm_fable am_puck bf_isabella af_heart".split()


def town(rows, people=28, seed=3):
    """The same words from people who don't sing for a living: every one another mouth, another size, late or early, off by his own amount, and not all of them in the same place."""
    close, out, away, rng = silence(s.N), silence(s.N), silence(s.N), np.random.default_rng(seed)
    pans = rng.permutation(np.linspace(-1, 1, people))
    for j in range(people):
        name = TOWN[j % len(TOWN)]
        down, size = -24 if name[1] == "m" and j % 5 else -12, rng.normal(1, .035)
        late, off, far, loud = rng.normal(.02, .045), rng.normal(-5, 20), rng.random() < .45, rng.normal(0, 2.2)
        for k, row in enumerate(rows):
            mouth, when, notes = told(row, down, name, last="vˈWəl" if j % 4 and line(row).endswith("vowels") else "")  # twenty-eight s's are a steam engine
            slip = late + rng.normal(0, .025)
            begin, y = mouth.sung([(t + rng.normal(0, .02), d * rng.uniform(.7, 1.1)) for t, d in when], notes, seed=100 * j + k, size=size, off=off, loose=1.8)
            y = y / power(y) * .07
            y = np.stack([y, y], 1)
            if j < 5:  # at the bed's end, bending down to you
                near = pans[j] * .5 + (.5 if pans[j] > 0 else -.5)
                put(close, y, begin + slip * .5, loud + 3, near)
            elif far:  # still in the garden: later, darker, and off the wall across the road
                wait = rng.uniform(.03, .14)
                put(away, fx(y, shelf(3200, -8)), begin + slip + wait, loud - 3, pans[j])
                put(away, band(y, 300, 2400), begin + slip + wait + .19, loud - 12, -pans[j])
            else:
                put(out, y, begin + slip, loud, pans[j])
    out = close + out + away + .35 * room(band(out * .5 + away, 200, 6000), .9, .8, 4500)
    return fx(out, bell(300, -2, .7), bell(2600, 3, .8), comp(-20, 2.5, 8, 120)) / np.sqrt(people) * 2


PLAYERS = dict(lead=lead, words=breathed)
