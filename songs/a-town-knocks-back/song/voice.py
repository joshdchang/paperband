"""Who sings: a grown person lying in the dark, an inch from an ear, hardly singing. Every line is said whole, once, by one mouth; its timing is bent on to the tune, and breath and a little voice go through it together (soundings/voice/line.py).

The first lead slid from note to note, high up, and three listeners heard a ghost, a theremin and "a little creature". So: straight on to the notes, no swells, small words short."""
import re

import numpy as np

from soundings.sound import band, bell, comp, fx, put, room, shelf, silence, trim
from soundings.voice import whisper
from soundings.voice.line import Line
from . import walkers as they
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


def bare(said):
    """The same words with nothing left but their vowels, run together the way a mouth does that never shuts."""
    out = []
    for w in said:
        v = re.sub(r"[^AIOWYiuæɑɔəɛɜɪʊʌɹˈ]", "", re.sub(r"(^|(?<=ˈ))ɹ|ɹ(?=[ˈAIOWiuæɑɔəɛɜɪʊʌ])", "", w))
        glide = {"A": "j", "I": "j", "i": "j", "O": "w", "W": "w", "u": "w"}.get(out[-1][-1], "") if out else ""
        out.append(glide + v)
    return out


def told(row, down, who="af_nicole", speed=.8, vowels=False):
    """A line, said whole by somebody: who says it, when each word is and what the notes are. Only the words that are leaned on are held to the beat."""
    W = words(row)
    said = [SAYS[w] for *_, w in W]
    mouth = Line(bare(said) if vowels else said, who, speed)
    return mouth, *mouth.easy([(row[a][0], row[z][0] + row[z][2] * .92 - row[a][0]) for a, z, _ in W], [(t, p + down) for t, p, *_ in row], [max(q[4] for q in row[a:z + 1]) for a, z, _ in W])


power = lambda y: np.sqrt((y ** 2).mean()) + 1e-9
def hers():
    """(section, when the line is, (begin, breath), (begin, voice)) for each line she sings."""
    for j, (section, row) in enumerate(TUNE):
        if line(row) not in SAID:
            mouth, when, notes = told(row, DOWN, speed=.62)  # slowly, so that there is less to stretch
            when[-1] = when[-1][0], min(when[-1][1], 1.15 * (mouth.shape.shape[1] / 400 - mouth.vowels[-1]))  # and the last word never much longer than anybody would say it
            v = mouth.vowels + [9]
            when = [(t, min(d, 1.25 * (z - a)) if w in ("nine", "inch") else d) for (t, d), a, z, (*_, w) in zip(when, v, v[1:], words(row))]  # a long note is held shorter than it is written, as people who talk do
            yield section, row[0][0], mouth.on(when, notes, seed=j)[:2], mouth.sung(when, notes, seed=j, loose=.7)


def breathed():
    """The whisper."""
    out = silence(s.N)
    for section, row in TUNE:
        if line(row) in SAID:
            y = whisper.say(talk(row), .82)
            if section == "hush" and line(row) == "say something":  # the only time all night that she forgets to whisper
                loud = whisper.spoken(talk(row), .82)
                y = whisper.breathed(loud)[:len(loud)] * .6
                y = y + (band(loud[:len(y)], 90, 7000) / power(loud) * power(y) * .9)[:, None].astype("f")
            put(out, y / power(y) * .06, row[0][0] - .06, 0)
    for section, t, (begin, y), _ in hers():
        put(out, y / power(y) * .06, begin, 2 if section == "stairs" else 0)
    return fx(out, bell(230, 3, .8), bell(6500, -2.5, .7), comp(-24, 2.5, 4, 90))


def lead():
    """The little voice there is in it, out of the same mouth at the same moment."""
    out, call = silence(s.N), {row[0][0] for _, row in TUNE if line(row) == "ah ee oh"}
    for section, t, _, (begin, y) in hers():
        y = np.stack([y, y], 1)
        put(out, y / power(y) * (.07 if section not in ("c1", "c2", "c3") else .12 if t in call else .085), begin)  # what the two lines with no words in them have is a voice
    return fx(out, bell(190, 2, .8), bell(2800, -2, .8), shelf(4500, -4), bell(1150, -2.5, .9), comp(-24, 2.5, 6, 90))


TOWN = "af_heart bm_george am_michael bf_emma am_onyx af_bella am_fenrir bf_isabella bm_lewis af_sarah am_adam af_kore bm_fable af_nova am_puck bf_alice am_echo af_alloy bm_daniel af_jessica am_liam bf_lily am_eric af_river af_aoede af_sky".split()


def town(rows, seed=3):
    """People out in the street. Everybody is somebody else: the same made voice twice, however it is shifted, rings like metal. They have only the vowels until, at the very end and down the road again, they have the words."""
    out, rng = silence(s.N), np.random.default_rng(seed)
    pans = rng.permutation(np.linspace(-1, 1, len(TOWN)))
    for j, name in enumerate(TOWN):
        down, late, off, loud = -24 if name[1] == "m" and j % 4 else -12, rng.normal(.02, .05), rng.normal(-6, 20), rng.normal(0, 2)
        away = rng.uniform(.05, .16) if j > 4 else .012 * j  # a few under the window, the rest five to fifty metres down the road
        for k, row in enumerate(rows):
            if j > 4 and rng.random() < .15:  # nobody out there sings every line
                continue
            mouth, when, notes = told(row, down, name, vowels=row[0][0] < s.at(s.S("lean")))
            when = [(t + rng.normal(0, .025), d) for t, d in when]
            when[-1] = when[-1][0], when[-1][1] * rng.uniform(.6, 1.05) * (.75 if line(row).endswith("vowels") else 1)  # they run out of air one by one
            slip = late + rng.normal(0, .03) + away
            begin, y = mouth.sung(when, notes, seed=100 * j + k, off=off, loose=1.7)
            y = y / power(y) * .07
            y = np.stack([y, y], 1)
            put(out, fx(y, shelf(3500, -2 - 40 * away)), begin + slip, loud - 25 * away + 4 * (j < 3) - 3 * (down < -12), pans[j] * (.6 if j < 3 else 1))
            put(out, band(y, 250, 2200), begin + slip + rng.uniform(.16, .3), loud - 11 - 12 * away, -pans[j] * .8)
    return fx(band(out, 130, 12000), bell(300, -3, .7), comp(-20, 2, 12, 150)) / np.sqrt(len(TOWN)) * 2


def walking(rows, seed=5):
    """The ones you can tell apart, in front of all the others: six people singing the words the way people sing walking home. Each has sung the last chorus once, and is heard doing it again wherever the page has the town: nearer every time, never quite in step."""
    c3, last = s.at(s.S("c3")), [r for r in rows if s.at(s.S("c3")) - 1 < r[0][0] < s.at(s.S("wall"))]
    out, rng = silence(s.N), np.random.default_rng(seed)
    pans = rng.permutation(np.linspace(-.95, .95, len(they.PEOPLE)))
    for j, y in enumerate(they.walkers(last).values()):
        late, away, loud = rng.normal(.01, .035), .018 * j, rng.normal(0, 1.2) - 3 * (they.PEOPLE[j] == "deep")  # his long low notes were "a comic male chorus"
        for section in ("c1", "c2", "c3"):
            if section == "c1" and j % 2:
                continue
            for a, z in ((2, 4), (4, 5), (5, 6), (6, 7), (7, 8)):  # by lines; the ones the page gives them in this chorus
                t = s.at(s.S(section, a))
                if not any(t - .5 < r[0][0] < t + 1.8 for r in rows):  # each line begins near the top of its bars
                    continue
                i, k = round((c3 + t - s.at(s.S(section)) - .45) * 48000), round((s.at(s.S(section, z)) - t) * 48000)
                bit = y[i: i + k].copy()
                put(out, trim(fx(bit, shelf(3500, -1 - 14 * away)), .03, .06), t - .45 + late + rng.normal(0, .02) + away, loud - 14 * away, pans[j])
    return out / np.sqrt(len(they.PEOPLE)) * 2


PLAYERS = dict(lead=lead, words=breathed)
