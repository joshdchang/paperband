"""Clips for a listener that can hear, prepared so it can't know what it is hearing. See references/listening.md in the skill.

soundings blind [other.mp3 ...]                 all of this song in 29-second pieces, three pieces of each other song, neutral names
soundings audition FROM LONG a.wav b.wav ...    the same passage of several versions, evened in loudness, one of them hidden twice

The clips and a brief go to a folder whose name gives nothing away; the key stays in this song's build/blind/."""
import os
import random
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

from .. import BUILD, ROOT

SR, LONG, STEP = 24000, 29, 28
OUT = Path(os.environ.get("SOUNDINGS_BLIND", ROOT / ".blind"))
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
VOICE = """The lead voice is a stand-in that sings vowels without clear words. Don't mark it down for missing words. Do say whether it comes across as a person, and what gives it away if not.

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


def hear(path):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map_metadata", "-1", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True, timeout=60).stdout, "f4")
    assert len(x) > SR, f"{path} has no sound in it"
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


def audition(a, long, paths):
    assert len(paths) > 1, "give at least two versions"
    a, long, d = float(a), min(float(long), LONG), place()
    takes = [*paths, random.choice(paths)]
    order = random.sample(range(len(takes)), len(takes))
    key = []
    for letter, i in zip("abcdefghijklmnop", order):
        write(d / f"{letter}.wav", even(hear(takes[i])[int(a * SR): int((a + long) * SR)]))
        key.append(f"{letter} = {takes[i]}")
    key.append("one version is there twice: if the listener ranks those two far apart, its ranking is noise")
    finish(d, key, PICK.format(files=listed(d)))


if __name__ == "__main__":
    what, *rest = sys.argv[1:]
    blind(rest) if what == "blind" else audition(*rest[:2], rest[2:])
