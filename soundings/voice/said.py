"""The words said on the tune by one made mouth, near a whisper: what it says is bent on to the page a whole line at a time (line.py), breath and a little voice together.

    y = said.lead(s, TUNE, HOW, "bf_emma")                   everything close.lead takes, and who says it: a name in whisper.VOICES (af, bf are women, am, bm men)
    y, over = said.lines(s, rows, "af_nicole")               lines for anybody; over: where a word is asked to hold on longer than talk can
    mouth, when, notes, over = said.told(row, "am_onyx")     one line, for something of your own: mouth.on() is its breath, mouth.sung() its voice

How a word is said comes from the dictionary (person/words.py). A song puts one right with says = {"every": "ˈɛvɹi"}, in the speaking model's letters (A is ay, I is eye, O is oh, W is ow, Y is oy), and
then that is one word however the page cuts it.

Two listeners put this before the hum on River in a Drawer: "sound like a person", "someone telling a story". Louder than speech it is not a singer: for that there is worded.py."""
import re
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .. import SR, ledger
from ..measure import level
from ..person import vocal, words as book
from ..sound import bell, comp, db, fx, put, shelf, silence
from . import close, mouth
from .line import Line

VOL = -23.4  # as loud as close.lead hands a song its lead
LETTERS = dict(AA="ɑ", AE="æ", AH="ʌ", AO="ɔ", AW="W", AY="I", EH="ɛ", ER="ɜɹ", EY="A", IH="ɪ", IY="i", OW="O", OY="Y", UH="ʊ", UW="u", B="b", CH="ʧ", D="d", DH="ð", F="f", G="ɡ", HH="h", JH="ʤ", K="k", L="l", M="m", N="n",
               NG="ŋ", P="p", R="ɹ", S="s", SH="ʃ", T="t", TH="θ", V="v", W="w", Y="j", Z="z", ZH="ʒ")
SPEEDS = (.62, .72, .8, .66, .76)  # no two lines running at the same pace


def loud(y):
    return np.sqrt((y ** 2).mean()) + 1e-9


def letters(word, sounds=None):
    """How the speaking model spells it. sounds: "AH1 N P AE1 K", if it isn't to be what the dictionary says."""
    out = ""
    for p in (sounds or " ".join(book.sounds_of(book.ways(word)[0][0]))).replace("-", " ").split():
        k = p.rstrip("012")
        if p in ("AH0", "ER0"):
            out += {"AH0": "ə", "ER0": "əɹ"}[p]
        else:
            out += ("ˈ" if p[-1] == "1" and word not in book.WEAK else "ˌ" if p[-1] == "2" else "") + LETTERS[k]
    return out


def words(row, says=None, sounds=None):
    """[(first note, the note after its last, the word, its letters)] of a line: PIL- low is one word, and so is a word carried over several notes."""
    says, sounds, at = says or {}, sounds or {}, [i for i, q in enumerate(row) if mouth.word(q[3]) != "~"]
    bare, out, j = [re.sub(r"[^a-z]", "", row[i][3].lower()) for i in at], [], 0
    ends = [*at[1:], len(row)]
    add = lambda a, z, w, how: out.append((at[a], ends[z - 1], w, how))
    known = lambda j: next((n for n in (3, 2, 1) if j + n <= len(at) and "".join(bare[j: j + n]) in says), 0)
    while j < len(at):
        if n := known(j):
            w = "".join(bare[j: j + n])
            add(j, j + n, w, says[w])
            j += n
            continue
        z = next((k for k in range(j + 1, len(at)) if known(k)), len(at))
        pieces = [row[i][3] for i in at[j:z]]
        for a, b in book.group(pieces):
            w = "".join(mouth.word(p).replace("’", "'").rstrip("-") for p in pieces[a:b])
            add(j + a, j + b, w, letters(w, sounds.get(w)))
        j = z
    return out


def told(row, who="af_nicole", speed=.7, says=None, sounds=None, down=0, most=None, mouthed=None):
    """A line, said whole by somebody -> the mouth, when each word is, the notes, and [(from, to)] where a word is carried on to two more notes or further, which is more than a mouth can hold. Only the words that are leaned on are held to
    the beat: nailed down one by one they were "individually packaged". most: seconds no word on one note is stretched past; the room has the rest. mouthed: a function that changes the letters of the line."""
    when, firm, over, W = [], [], [], words(row, says, sounds)
    for a, z, *_ in W:
        t, long = row[a][0], row[z - 1][0] + row[z - 1][2] * .92 - row[a][0]
        carried_on = sum(mouth.word(q[3]) == "~" for q in row[a:z])
        if carried_on > 1 and long > .9:
            over.append((t, t + long))
        elif most and z == a + 1:
            long = min(long, most)
        when.append((t, long))
        firm.append(max(q[4] for q in row[a:z]))
    said = [how for *_, how in W]
    one = Line(mouthed(said) if mouthed else said, who, speed)
    return one, *one.easy(when, [(q[0], q[1] + down) for q in row], firm), over


def flat(y, begin, notes):
    """How far a line sits from its notes, in cents: the middle of the middles of its notes."""
    p, off = vocal.pitch(y), []
    for (t, m), (end, _) in zip(notes, [*notes[1:], (notes[-1][0] + .4, 0)]):
        q = p[max(0, int((t + .06 - begin) * vocal.GRID)):max(0, int((min(end, t + .5) - .04 - begin) * vocal.GRID))]
        q = q[np.isfinite(q)]
        if len(q) > 3:
            e = np.median(q) - m
            off.append(100 * (e - 12 * round(e / 12)))
    return float(np.clip(np.median(off), -70, 70)) if off else 0.0


def _say(job):
    """One line: a whisper and a little of the same throat, out of one mouth at one moment."""
    j, r, who, voice, loose, how = job
    one, when, notes, over = told(r, who, SPEEDS[j % 5], most=.6, **how)  # this voice is good at short words, and is let go of on long ones
    a, z = r[0][0] - 1, r[-1][0] + r[-1][2] + 1
    out = silence(round((z - a) * SR))
    begin, y = one.on(when, notes, seed=j)[:2]
    put(out, y / loud(y) * .052, begin - a)
    begin, y = one.sung(when, notes, seed=j, loose=loose)
    begin, y = one.sung(when, notes, seed=j, loose=loose, off=-flat(y, begin, notes))  # heard once, corrected once, a whole line at a time: the talk stays in it
    grid = np.arange(0, len(y) / SR + 1, .14)
    sway = np.interp(np.arange(len(y)) / SR, grid, np.random.default_rng(j).normal(0, 1.1, len(grid)))
    put(out, (np.stack([y, y], 1) / loud(y) * .075 * voice * 10 ** (sway[:, None] / 20)).astype("f"), begin - a)
    hand = np.ones(len(out), "f")  # where one word is carried over several notes the mouth starts it, and a hum can take it from there
    for t, e in over:
        hand *= np.interp(np.arange(len(out)) / SR + a, [t + .3 * (e - t), t + .55 * (e - t), e, e + .1], [1, .3, .3, 1]).astype("f")
    return a, out * hand[:, None], over


def lines(s, rows, who, voice=lambda r: 1.0, loose=lambda r: 1.1, pan=0.0, says=None, sounds=None, down=0):
    """Each line said by who -> the sound, and every (from, to) a hum should take over (carried). voice: how much throat there is beside the breath, line by line. loose: how unsure of the note, line by line."""
    out, over = silence(s.N), []
    with ProcessPoolExecutor(3) as crew:
        for a, y, m in crew.map(_say, [(j, r, who, voice(r), loose(r), dict(says=says, sounds=sounds, down=down)) for j, r in enumerate(rows)]):
            put(out, y, a, 0, pan)
            over += m
    return fx(out, bell(230, 3, .8), bell(6500, -2.5, .7), comp(-24, 2.5, 4, 90)), over


def carried(s, hum, over):
    """The part of a hum that takes over from the mouth where a word is carried on, to lay under it."""
    clock, up = np.arange(s.N) / SR, np.zeros(s.N, "f")
    for t, e in over:
        up = np.maximum(up, np.interp(clock, [t + .3 * (e - t), t + .55 * (e - t), e + .1, e + .25], [0, 1, 1, 0]).astype("f"))
    return fx(hum * up[:, None], shelf(1800, -4)) * .055 / (10 ** (-22 / 20))


def lead(s, tune, how, who="bf_emma", down=None, touch=None, loose=1.1, says=None, sounds=None, **moves):
    """close.lead's own arguments, and who is talking. touch: how much voice a line has beside its breath. down: semitones under the page; left out, the octave nearest to where that person talks. loose: how unsure of the note, 1.6 is shaken."""
    kept, touch, count = [], touch or {}, {}
    for k, r in tune:
        j = count[k] = count.get(k, -1) + 1
        if k in how:
            kept.append((k, r, touch.get((k, j), 1.0)))
    if down is None:
        down = -12 * round((float(np.median([n[1] for _, r, _ in kept for n in r])) - (56 if who[1] == "f" else 45)) / 12)
    else:
        down = -down
    hard = {r[0][0]: v for _, r, v in kept}
    for _, r, _ in kept:
        for t, p, d, *_ in r:
            ledger.note("lead", t, p + down, d)
    y, over = lines(s, [r for _, r, _ in kept], who, lambda r: hard[r[0][0]], lambda r: loose, says=says, sounds=sounds, down=down)
    if over:
        y = y + carried(s, close.lead(s, [(k, [(t, p + down, *q) for t, p, *q in r]) for k, r, _ in kept], how, touch=touch, **moves), over)
    return (y * db(VOL - level(y))).astype("f")
