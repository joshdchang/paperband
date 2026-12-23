"""Before any sound: are the words sayable, singable and in the right places? paperband score"""
import numpy as np

from song import score as song
from song.score import SCORE as s, TUNE
from ..voice.mouth import SAID, word

NAMES = "C C# D Eb E F F# G Ab A Bb B".split()
nm = lambda p: NAMES[p % 12] + str(p // 12 - 1)
print(f"{s.bpm} beats a minute, {s.total} bars, {s.at(s.total):.0f} s")
for k, (b, n) in s.form.items():
    print(f"  {k:9s} bar {b:3d}  {int(s.at(b) // 60)}:{s.at(b) % 60:04.1f}  {' '.join(s.bars[b:b + n])}")
if not TUNE:
    print("nobody sings: paperband rub, after a render, finds the notes that fight")
    raise SystemExit
lines = [r for _, r in TUNE]
g = [n for r in lines for n in r]
said = [n for n in g if word(n[3]) != "~"]
if getattr(song, "WORDS", True) and (gone := sorted({word(n[3]) for n in said} - set(SAID))):  # WORDS = False: a voice that never says them
    print("NO VOWEL for", gone, "- add them to SAY in song/score.py")
LITTLE = set("a am an and are as at be but by can for from had has have he her his i i'll i'm if in into is it it's its me my of on or our she so than that that's the their them then there they to too up us was we were when with you you'd your".split())
pos = lambda n: round(s.where(n[0] + 1e-4)[1], 2)
lean, short = [n for n in g if n[4]], [n for n in g if n[2] < .2]
long = [n for n in g if n[2] > .42]
inside = lambda r: r[-1][0] + r[-1][2] - r[0][0]
print(f"range {nm(min(n[1] for n in g))} to {nm(max(n[1] for n in g))}; {len(lines)} breaths, notes in each: {[len(r) for r in lines]}")
print(f"{len(g) / sum(map(inside, lines)):.1f} notes a second inside a breath, {100 * len(short) / len(g):.0f}% under a fifth of a second  (singers on the fast songs he sent: 3.4 to 4, 27 to 36%; a slow song sits lower)")
print(f"long notes that start on a beat: {100 * np.mean([pos(n) % 1 == 0 for n in long]) if long else 0:.0f}%  (his reference: about 40%; 100% sounds like a hymn)")
if odd := [f"{n[3]} at {int(n[0] // 60)}:{n[0] % 60:04.1f}" for n in said if not n[4] and word(n[3]) in LITTLE and pos(n) == 0]:
    print("little words on the first beat of a bar:", odd)
end = -9
for (name, r), nxt in zip(TUNE, [*lines[1:], None]):
    a, z = r[0][0], r[-1][0] + r[-1][2]
    if a < end + .15:
        print(f"no time to breathe before \"{r[0][3]}\" in {name} ({a - end:+.2f} s)")
    end = z
    for t, p, d, w, k in r:
        bar = s.where(t + .03)[0]
        for c in s.tones(bar) if p % 12 not in s.tones(bar) else ():  # a note that is in the chord is its colour, not a rub
            if d > .4 and abs((p - c + 6) % 12 - 6) == 1:
                print(f"held note rubs: \"{w}\" {nm(p)} over {s.bars[bar]} for {d:.1f} s in {name}")
