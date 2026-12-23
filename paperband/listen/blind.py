"""Clips for a listener that can hear, prepared so it can't know what it is hearing. See references/listening.md in the skill.

paperband blind [other.mp3 ...]                    all of this song in 29-second pieces, three pieces of each other song, neutral names
paperband ends a.mp3 b.mp3 ...                     only how each song begins and how it ends: which stops you, which would you skip, and which two are the same trick?
paperband audition FROM LONG a.wav b.wav ...       the same passage of several versions, evened in loudness, each one hidden twice
paperband audition playing FROM LONG a.wav ...     the same, with nobody singing: is it a person playing, is it robotic, scratchy, resonant?
paperband audition singing FROM LONG a.wav ...     the same, with a man singing alone: is it crinkly, digital, chopped, and is it a person?
paperband audition telling FROM LONG a.wav ...    the same, for an instrument that has the tune in place of a singer: is somebody telling you something, is it a person, is it a film score?
paperband audition bigger FROM LONG a.wav ...     the same, for where a chorus arrives: which is bigger, and which would you rather stay in?
paperband audition moves FROM LONG a.wav ...      the same, for what keeps the time: which makes you move, and which sounds like people playing in a room?
paperband audition finished FROM LONG a.wav ...    the same, for how a man's own voice is finished: which is full, warm and beautiful, and still him?
paperband players a.wav b.wav ...                  different pieces, one each: what is every instrument, is a person playing it, and what gives it away?
paperband machine [picked] LONG a.wav@FROM real.wav@FROM ...  one instrument bare, beside a real player of it: which is the machine, and at what second did you know? The one question that has found what Josh hears
paperband flaws FROM TO a.wav                      one voice alone, in pieces: every place it drops out, crackles or sounds processed, with times
paperband point "WORD" FROM LONG FOLDER            he said a word about the sound: which player is it? the passage whole, and every stem in FOLDER alone

The clips and a brief go to a folder whose name gives nothing away; the key stays in this song's build/blind/."""
import os
import random
import subprocess
import sys
import wave
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from .. import BUILD, ROOT

SR, LONG, STEP = 24000, 29, 28
OUT = Path(os.environ.get("PAPERBAND_BLIND", ROOT / ".blind"))
KEEP = BUILD / "blind"
WORDS = "amber birch cedar delta ember fjord grove heath inlet juniper kelp larch maple nettle osier pine quartz reed slate thistle umber vale willow yarrow".split()
clock = lambda s: f"{int(s // 60)}m{int(s % 60):02d}s"
LISTEN = """You are a listener. I can't hear, so your ears are the whole point. Submit the audio files below as audio input and answer from what you hear.

How to load one. A whole file is too long for one command's output, and then the audio is silently dropped. So read it in pieces of 360000 bytes, one command each, keeping the full output (raise the output limit on the call):
    dd if=FILE bs=360000 count=1 skip=0 status=none | base64 -w0        then skip=1, skip=2 and so on
Join the pieces in order inside the same code call, check the joined length against the one given below, and submit it as one audio item, data:audio/wav;base64,... The files are ready as they are: ffmpeg does not work in your shell and you don't need it.

{files}

Load the first one and write one line naming the first three sounds you hear in it, as proof. If it is dropped or refused, stop and give me the exact message and the joined length; never guess. Then do the rest.

Reading the files is all the scripting there is. No spectrograms, measurements or transcription in place of listening, and don't open anything else on this machine: no other files, folders or threads.

"""
VOICE = """A lead voice here may sing words, or it may be a stand-in that only hums vowels. If you catch words, write down what you caught, where you lost them, and which line stays with you if one does. If there are none, don't mark it down for that. Either way say whether it comes across as a person, and what gives it away if not.

Say it when you are unsure. If two things sound the same to you, say so; there may be no difference. Describe what you hear before what you would do about it. Answer in plain words, with times.
"""
FULL = LISTEN + """The word in a file's name is a song; the rest is where in that song the piece begins (1m24s is one minute twenty-four in). Give all times as places in the whole song.

""" + VOICE + """
For EACH song:
1. What is each sound in its first ten seconds? Name the object or place, not a mood. What is unclear or could be mistaken for something else?
2. Sing its hook back in syllables. If nothing stayed with you, say so.
3. Where did your attention sharpen, and where did it drift? What did you feel, if anything, and where? Does it ever come across as comic, cute or childish? If it left you cold, say that.
4. The best moment and the two worst, with times and reasons.
5. The voice: person or not, tone, how notes start and end, whether the phrasing sounds like someone meaning it.
6. Anything harsh, buzzy, too loud, too close, buried, comic, or that seems not to belong.

Then for each song: the changes that would help it most, largest first, and what must be left alone. Last, rank the songs by which you would play again, with a reason each and how sure you are.
"""
PICK = LISTEN + """They are versions of the same passage. Some may be identical.

""" + VOICE + """
For each: one or two sentences on what stands out, good and bad. Then rank them from the one you would most want to hear in a song to the least, saying how sure you are of each step, and name any that sound the same to you. Last: what the best one still gets wrong.
"""
MACHINE = LISTEN + """Each is one instrument by itself, playing a slow tune: Several different performances, each there twice, in no order, and not all the same tune. At least one is a real person playing a real instrument, recorded with a microphone. At least one was made by a computer. They were recorded in different rooms on different equipment, so how clean, how noisy or how near a recording is tells you nothing: judge the playing.

Listen once through each before you compare. Then for each:
1. Person or machine? From 0 (certainly a machine) to 10 (certainly a person), and AT WHAT SECOND you knew, and what it was.
2. The joins between notes. Does one breath, or one bow, go through the line, or is every note a new push? Is there anything pulsing, robotic or stepped in the small details? Point at the seconds. Or is it the other way, too smooth, like a slider?
3. Inside the held notes: alive, dead, or wobbling regularly?
4. Is it a sound you would want close to your ear for a whole song, 0 to 10?

Last: put them in order from most to least like a person, say which two are the same performance where you can tell, and for the likeliest machine the three things that would fool you if they were put right, largest first.
"""
PICKED = LISTEN + """Each is one guitar by itself, picked with the fingers. Several different performances, each there twice, in no order. At least one is a real person playing a real guitar, recorded with a microphone. At least one was made by a computer.
They were recorded in different rooms on different equipment, so how clean, how noisy, how bright or how near a recording is tells you nothing: judge the hand.

Listen once through each before you compare. Then for each:
1. Person or machine? From 0 (certainly a machine) to 10 (certainly a person), and AT WHAT SECOND you knew, and what it was.
2. The time. Does it breathe, does it stumble like a person or like a machine told to stumble, or is it a grid? Point at the seconds.
3. The fingers. Are they different from each other, and is each note a little different for a reason? Does one of them carry a tune? Does the same note come back in the same way?
4. The strings. Do they ring into each other and get stopped the way a hand stops them? Is there anything of the hand itself, a finger landing, a nail, a shift? Is that right, too much or missing?
5. Is it a guitar you would want close to your ear for a whole song, 0 to 10?

Last: put them in order from most to least like a person, say which two are the same performance where you can tell, and for the likeliest machine the three things that would fool you if they were put right, largest first.
"""
PLAYING = LISTEN + """They are takes of the same short piece for guitar. Nobody sings. Some may be identical. Listen on your own terms, once through each before you compare.

For each one, in plain words and with times:
1. What instruments are there, and how is each being played (fingers, a pick, strummed, something sliding)?
2. Is a real person playing real instruments, or is it a machine or samples? Say how sure you are, from 0 (certainly a machine) to 10 (certainly a person), and what gives it away.
3. Is it robotic anywhere? Scratchy or harsh? Too clean? Does the instrument ring, with a warm body, or is it thin, boxy or dull? Point at places.
4. Did it make you feel anything, and where? Would you play it again?

Then rank them from the one you would most want to hear again to the least, saying how sure you are of each step, and name any that sound the same to you. Last: what keeps the best one from sounding like
a great record of a great player? Name the one thing that matters most.

Say it when you are unsure. If two things sound the same to you, say so; there may be no difference.
"""
SINGING = LISTEN + """They are versions of the same line, sung by a man alone. Some may be identical. The words are real. Don't judge whether he sings well; judge the SOUND of the voice.

Listen once through each before you compare. Then for each one, in plain words and with times:
1. Is there anything crinkly, crackly, papery, watery, warbling, metallic or digital in the voice? From 0 (none at all, as from a good microphone) to 10 (ruined by it). Say what it is like, whether
   it is there all the time or on certain words, and whether it sits in the low, middle or high part of the voice. Keep it apart from ordinary breath or rasp in a throat, which is fine: say if that is there too.
2. Does the voice ever drop out, get chopped, duck suddenly or start or stop too abruptly? Give each place to a tenth of a second and the word it is on.
3. Is it a real person in a room? From 0 (certainly a machine) to 10 (certainly a person), and what gives it away.
4. Is the voice full or thin, bright or dull, close or far?

Then rank them twice: by how clean and natural the voice sounds, and by which you would most want in a finished record. Say how sure you are of each step, and name any that sound the same to you.

Say it when you are unsure. If two things sound the same to you, say so; there may be no difference.
"""
FINISHED = LISTEN + """They are versions of the same lines, sung by a man who sings at home and recorded on a laptop, each finished a little differently for an acoustic pop song (a guitar and a small band will be round him; they are not here). Some may be
identical. Don't judge his singing; judge what the finish does to his voice. What is wanted: a full, warm, beautiful man's voice, close, that still sounds like a real person with some rasp, the way the best folk pop records do it.

Listen once through each before you compare. Then for each one, in plain words and with times:
1. Is he full or thin, warm or cold, dull, clear, harsh or nasal, near or far? What is there too much of, and what is missing?
2. Is there anything crinkly, watery, metallic or digital, 0 (none) to 10? Anything that hisses, booms or bites?
3. Is it a real person, 0 to 10? Is his rasp still there, and is it nice?
4. How beautiful is the sound of the voice itself, 0 to 10?

Then rank them by which you would put on the record, saying how sure you are of each step, and name any that sound the same to you. Last: what would you still change about the best one, largest first? Be exact: which part of the voice, more or
less, and where.

Say it when you are unsure. If two things sound the same to you, say so; there may be no difference.
"""
LET_OUT = LISTEN + """They are versions of the same lines, sung by a man at home and finished in different ways for an acoustic pop song with a small band. Some may be identical. What is wanted is a vocal that is very beautiful first of all; a little
processed is fine, as on many records, as long as he is still a person.

Listen once through each before you compare. Then for each one, in plain words and with times:
1. Does he let it out, or hold back? 0 (hardly there) to 10 (sings it as if it matters).
2. Is any word rushed, late, cut short or dragged? Which?
3. Do the words that matter get the weight, or do small ones ("at", "the", "they're", "of") stick out? Name the ones that are wrong.
4. How pretty is it, 0 to 10? What makes it so, or stops it?
5. Breath and hiss: too much, right, or too little?
6. Anything metallic, watery, crinkly, robotic or blurred, 0 (none) to 10? Is he a real person, 0 to 10?

Then rank them by which you would put on the record, saying how sure you are of each step, and name any that sound the same to you. Last: what would you still change about the best one, largest first, and exactly where?

Say it when you are unsure. If two things sound the same to you, say so; there may be no difference.
"""
TELLING = "{card}\n\n" + LISTEN + """They are versions of the same tune, carried by an instrument where a singer would be. The tune was written with words and nobody sings them; one day a man will. Some versions may be identical.

Listen once through each before you compare. Then for each one, in plain words and with times:
1. What carries the tune? Name the instrument.
2. Is somebody telling you something with it, 0 (notes in a row) to 10 (I nearly caught the words)? Where most, and where does it go dead?
3. Is a person playing a real instrument, 0 (certainly a machine, a keyboard or samples) to 10? What gives it away? Point at moments.
4. Is it a song somebody plays near you, or a film score, a lounge, a demo, a toy? Say which.
5. How beautiful is it, 0 to 10? Anything harsh, dull, thin, synthetic, too loud or odd, with times.

Then rank them from the one you would most want to hear for a whole song to the least, saying how sure you are of each step, and name any that sound the same to you. Last: what would you change about the best one, largest first,
and exactly where?

Say it when you are unsure. If two things sound the same to you, say so; there may be no difference.
"""
BIGGER = "{card}\n\n" + LISTEN + """They are the same passage of one song, where its chorus arrives, played by slightly different bands. An instrument has the tune; one day a man will sing it. Some versions may be identical.

Listen once through each before you compare. Then for each one, in plain words and with times:
1. Name every instrument you hear.
2. Where does the chorus arrive, and how big is the arrival, 0 (nothing happens) to 10 (the walls move back)? What makes it big or keeps it small? Does it grow again after that?
3. How much would you rather stay in it than leave, 0 to 10?
4. Is it a band in a room, or a film score, a church, a lounge, a demo? Can you still follow the tune easily? Anything harsh, glassy, muddy, wobbling or odd, with times.

Then rank them twice, once by which chorus is bigger and once by which you would rather stay in, saying how sure you are of each step, and name any that sound the same to you. Last: what would you change about the one you would stay in, largest first, and exactly where?

Say it when you are unsure. If two things sound the same to you, say so; there may be no difference.
"""
MOVES = "{card}\n\n" + LISTEN + """They are the same passage of one song. Only what keeps the time may differ. An instrument has the tune; one day a man will sing it. Some versions may be identical.

Listen once through each before you compare. Then for each one, in plain words and with times:
1. What keeps the time? Name everything that is struck, shaken or stamped, and what it is struck with. If you can't tell what something is, say what it is most like.
2. Does it make you move, 0 (not at all) to 10 (you can't sit still)? What part of you, and what does it? Where does it carry the song and where does it get in the way?
3. Does it sound like people playing in a room, 0 (a machine, or samples) to 10 (certainly people)? What gives it away?
4. Is there enough weight underneath, and is it warm? Anything boomy, papery, ticking, scattered, too busy or odd, with times.
5. How much would you rather stay in it than leave, 0 to 10?

Then rank them three times: which makes you move most, which sounds most like people in a room, and which you would rather stay in for a whole song. Say how sure you are of each step, and name any that sound the same to you.
Last: what would you change about the drums of the one you would stay in, largest first, and exactly where?

Say it when you are unsure. If two things sound the same to you, say so; there may be no difference.
"""
FLAWS = LISTEN + """It is one man singing, alone, taken out of a song and cut into pieces in order. A file's name is the place in the song where it begins (0m26s is twenty-six seconds in). Give all times as places in the
whole song, to a tenth of a second if you can. Silence between lines is meant. Don't judge the song or his singing; find what is WRONG WITH THE SOUND.

Somebody heard it and said: "there are weird cutouts of the voice at weird moments and it still has this weird crinkly quality to it".

1. Go through piece by piece, slowly; load a piece again if you need to. List EVERY place where the voice drops out, ducks, is chopped, is clipped at the start or end of a word, or jumps: time, the word, what
   happens, how bad from 1 to 10.
2. List every place that is crinkly, crackly, papery, watery, metallic, doubled or digital: time, the word, what it is like, how bad from 1 to 10. If it is there all the time, say so and say where it is worst and least.
3. Which of the two would you repair first? Which three places are the worst of all?
4. Where does it sound most like a real person close to a good microphone? What is different there?

Say it when you are unsure, and say it if you don't hear what they heard.
"""
PLAYERS = LISTEN + """Each is a different short piece by a small band. Nobody sings. For each one, in plain words and with times:

1. Name every instrument you hear, the one that leads first. If you can't tell what something is, say what it is most like.
2. For EACH of those instruments: is this a real person playing a real instrument? Answer from 0 (certainly a machine, a keyboard or a sample) to 10 (certainly a person), and say what gives it away. Point at moments.
3. Which instrument is the least believable, and what exactly would you change about its sound or its playing to be fooled?
4. Is anything out of tune, harsh, too loud, too quiet to matter, cut off, or odd?
5. Would you play the piece again? What did it make you feel, if anything?

Say it when you are unsure.
"""


HOOK = LISTEN + """Each is a chorus for a pop song, eight bars long, sung by the same voice over the same small band. Only the tune and the words' rhythm differ. The voice is a stand-in that sings
vowels, and the band is plain on purpose: judge neither. The words are given below so that you know what she would be singing. {scene}

{words}

Do it in this order and write each step down before the next:
1. Listen to each ONCE, in order. After each, one line: what is it like, and where in it did something happen to you, if anywhere?
2. When you have heard all of them, and WITHOUT loading any again: which can you still sing? Write those in syllables with their rhythm, as well as you can. This matters most. Leave out the ones that are gone.
3. Now load the three or four you remembered best once more. For each: is it somebody saying something to somebody, or a pattern? Which bar is the one you wait for? Where does it go slack?
4. Rank all of them by which would be in your head tomorrow morning, saying how sure you are of each step. Name any two that sounded the same to you.
5. The best one: what is the single change that would make it unforgettable? Be musical and exact: which word, which note goes where, what gets left out.

Say it when you are unsure, and say it if none of them is good enough.
"""

POINT = LISTEN + """Somebody who knows this song well said this about it: "{word}". You have to find out what they meant.

whole.wav is the passage as they heard it. The others are each one player of it alone, brought up to the same loudness, so a quiet one is easier to hear than it is in the passage.

1. Listen to whole.wav first. Do you hear what they mean? Where, and what is it like? Say so if you don't.
2. Then each of the others, once. One line each: what instrument is it, and does that remark fit it, not at all, a little or very much? What exactly in it: the start of notes, the middle, the end, all the time?
3. Listen to whole.wav again. Which of them is what they heard? Rank the ones that fit, and say how sure you are.
4. For the worst one: what would you change about that sound so the remark stops being true and nothing good is lost?
"""


ENDS = LISTEN + """Each letter is a different song from one record. a-start is how song a begins (its first 24 seconds) and a-end is how it ends (its last 24). Hear all the starts first, in order, then all the ends.

""" + VOICE + """
THE STARTS. For each: write down what you heard and the second at which it had you, if it did. Then: would you have let it play on, turned it up, or skipped it? Did it feel like something was about to happen, or like a song beginning?
1. Rank them by how badly you need to hear what comes next, with a reason and how sure you are.
2. Which two are the most alike, and in what (the same kind of event, the same shape, the same sound, the same speed)? Is any of them a trick you have heard before?
3. Which one will you still be able to describe to a friend tomorrow, and how would you describe it?
4. Anything comic, cute, theatrical, cheap or noisy, with times.

THE ENDS. For each: what happens, and what were you left with?
5. Rank them by how long you'd sit still afterwards.
6. Which two are the most alike? Which one just stops, or fades because nobody knew what else to do?

Last: the two weakest starts and the two weakest ends, and for each the one change that would help it most.
"""


def hear(path, silent=False):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map_metadata", "-1", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True, timeout=60).stdout, "f4")
    assert silent or (len(x) > SR and np.isfinite(x).all() and np.abs(np.diff(x)).std() > 1e-5), f"{path} has no sound in it"
    return x


def even(x):
    """One gain for the whole thing, so louder can't win and quiet parts stay quiet."""
    e = (x[: len(x) // 2400 * 2400].reshape(-1, 2400) ** 2).mean(1)
    return x * min(.1 / np.sqrt(np.sort(e)[-max(1, len(e) // 3):].mean() + 1e-12), .97 / (np.abs(x).max() + 1e-9))


def write(path, x):
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, SR, 0, "NONE", ""))
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def place():
    while (d := OUT / f"{random.choice(WORDS)}-{random.randrange(100, 999)}").exists():
        pass
    d.mkdir(parents=True)
    KEEP.mkdir(parents=True, exist_ok=True)
    return d


def listed(d):
    """Each file with how many pieces it takes and how long they are when joined."""
    rows = [(p, p.stat().st_size) for p in sorted(d.iterdir())]
    return "\n".join(f"{p}   {-(-n // 360000)} pieces, {-(-n // 3) * 4} characters joined" for p, n in rows)


def finish(d, key, brief):
    (KEEP / f"{d.name}-key.txt").write_text("\n".join(key) + "\n")
    files = list(d.iterdir())
    (d / "brief.txt").write_text(brief)
    print(f"{len(files)} clips, {sum(p.stat().st_size for p in files) / 1e6:.0f} MB")
    print(f"key, for you only:  {KEEP / f'{d.name}-key.txt'}")
    print(f"title:  Listen to {d.name}\ntask:   Read {d / 'brief.txt'} and do exactly what it says. Your final message is the report.")


def blind(others):
    from song import SLUG
    songs = [BUILD / f"print/{SLUG}.wav", *map(Path, others)]
    names = random.sample("one two three four five six".split()[: max(3, len(songs))], len(songs))
    d, key = place(), []
    for p, name in zip(songs, names):
        x = even(hear(p))
        end = len(x) / SR
        starts = np.arange(0, max(1, end - 6), STEP) if p == songs[0] else sorted({0, int(end * .3), int(max(0, end * .72))})
        for a in starts:
            write(d / f"{name}-{clock(a)}.wav", x[int(a * SR): int((a + LONG) * SR)])
        key.append(f"{name} = {p}")
    finish(d, key, FULL.format(files=listed(d)))


def there_and_back(n):
    """The order n versions are played in: each one twice, the second time round backwards. Whatever plays first has an advantage, and so everybody's two places come to the same."""
    out = random.sample(range(n), n)
    return out + out[::-1]


TWICE = "each version is there twice, as late the second time as it was early the first. Its place is the middle of its two. If a version's two are as far apart as two versions are, the listener heard the order and not the music: call it a tie"


def audition(a, long, paths, brief=None):
    assert len(paths) > 1, "give at least two versions"
    if float(long) > LONG:
        print(f"a clip is {LONG} seconds at most, so they hear {float(a):g} to {float(a) + LONG:g}; ask about the rest separately")
    a, long, d = float(a), min(float(long), LONG), place()
    key = []
    for letter, i in zip("abcdefghijklmnopqrstuvwxyz", there_and_back(len(paths))):
        write(d / f"{letter}.wav", even(hear(paths[i])[int(a * SR): int((a + long) * SR)]))
        key.append(f"{letter} = {paths[i]}")
    key.append(TWICE)
    finish(d, key, (brief or PICK).format(files=listed(d)))


def flaws(a, b, path):
    """One voice by itself from A to B seconds, in pieces short enough to point at. Its quiet places stay quiet: one gain for all of it."""
    d, y = place(), even(hear(path)[int(float(a) * SR): int(float(b) * SR)])
    for k in np.arange(0, len(y) / SR, 12):
        write(d / f"{clock(float(a) + k)}.wav", y[int(k * SR): int((k + 12.5) * SR)])
    finish(d, [f"{path} from {a} to {b}"], FLAWS.format(files=listed(d)))


def machine(long, files, brief=None):
    """Each from its own second on. One of them has to be a real person, or there is nothing to be a machine beside."""
    cut = []
    with TemporaryDirectory() as d:
        for i, (path, a) in enumerate(f.rsplit("@", 1) for f in files):
            cut.append(Path(d) / f"{i} {Path(path).parent.name} {Path(path).name}")
            write(cut[-1], hear(path)[int(float(a) * SR): int((float(a) + float(long)) * SR)])
        audition(0, long, cut, brief or MACHINE)


def players(paths):
    """Different pieces, each heard once: nothing to rank, only whether each instrument is believed."""
    d, key = place(), []
    for letter, i in zip("abcdefghijklmnop", random.sample(range(len(paths)), len(paths))):
        write(d / f"{letter}.wav", even(hear(paths[i])[: LONG * SR]))
        key.append(f"{letter} = {paths[i]}")
    finish(d, key, PLAYERS.format(files=listed(d)))


def ends(paths, long=24):
    """A record's songs side by side, only where each begins and where it ends."""
    d, key = place(), []
    for letter, i in zip("abcdefghijklmnop", random.sample(range(len(paths)), len(paths))):
        x = hear(paths[i])
        write(d / f"{letter}-start.wav", even(x[: long * SR]))
        write(d / f"{letter}-end.wav", even(x[-long * SR:]))
        key.append(f"{letter} = {paths[i]}")
    finish(d, key, ENDS.format(files=listed(d)))


def hooks(paths):
    """Which one is still in your head. Each of them is there twice. The hooks file says who is singing to whom, in one line: scene She is on a pier, shouting to ..."""
    from song.score import CHORDS

    from ..hooks import page
    d = place()
    said, key = {}, []
    text = next((a for a in sys.argv[1:] if a.endswith(".txt")), "song/hooks.txt")
    scene = next((r[6:].strip() for r in Path(text).read_text().splitlines() if r.startswith("scene ")), "")
    if not scene:
        raise SystemExit(f"{text} needs a line that begins with 'scene': who is singing, to whom, and what is happening. A listener told the wrong thing listens for the wrong thing")
    for k, r in page(text, CHORDS).tune:
        said.setdefault(k, []).append(" ".join(w.strip("*^!<_\\/=") for *_, w, _ in r if w != "~").lower())
    lines = []
    for letter, i in zip("abcdefghijklmnopqrstuvwxyz", there_and_back(len(paths))):
        write(d / f"{letter}.wav", even(hear(paths[i])))
        key.append(f"{letter} = {Path(paths[i]).stem}")
        lines.append(f"{letter}: {' / '.join(said[Path(paths[i]).stem])}")
    key.append(TWICE)
    finish(d, key, HOOK.format(files=listed(d), scene=scene, words="\n".join(lines)))


def point(word, a, long, folder):
    """He said a word about how something sounds. Which player is it? The passage whole, then every player in it alone, as loud as they are in it."""
    a, long, d, key = float(a), min(float(long), LONG), place(), []
    from song import SLUG
    whole = Path(folder).parent / f"print/{SLUG}.wav"
    whole = whole if whole.exists() else BUILD / f"print/{SLUG}.wav"
    cut = lambda p: hear(p, True)[int(a * SR): int((a + long) * SR)]
    solos = {p.stem: cut(p) for p in sorted(Path(folder).glob("*.wav"))}
    top = max(np.sqrt((x ** 2).mean()) for x in solos.values())
    solos = {k: x for k, x in solos.items() if np.sqrt((x ** 2).mean()) > top * .012}
    write(d / "whole.wav", even(cut(whole)))
    names = random.sample(list(solos), len(solos))
    for i, k in enumerate(names, 1):
        write(d / f"alone-{i}.wav", even(solos[k]))
        key.append(f"alone-{i} = {k}")
    finish(d, key, POINT.format(word=word, files=listed(d)))


if __name__ == "__main__":
    what, *rest = sys.argv[1:]
    asks = dict(playing=PLAYING, singing=SINGING, telling=TELLING.replace("{card}", (ROOT / "taste/card.md").read_text()), bigger=BIGGER.replace("{card}", (ROOT / "taste/card.md").read_text()), moves=MOVES.replace("{card}", (ROOT / "taste/card.md").read_text()), finished=FINISHED, let_out=LET_OUT)
    dict(blind=lambda: blind(rest), players=lambda: players(rest), ends=lambda: ends(rest), audition=lambda: audition(*rest[1:3], rest[3:], asks[rest[0]]) if rest[0] in asks else audition(*rest[:2], rest[2:]),
         flaws=lambda: flaws(*rest), machine=lambda: machine(rest[1], rest[2:], PICKED) if rest[0] == "picked" else machine(rest[0], rest[1:]), point=lambda: point(*rest))[what]()
