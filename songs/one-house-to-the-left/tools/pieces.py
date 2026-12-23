"""One song in order, for somebody new who isn't told where anything is: python -m tools.pieces [song.wav]. The parent's rounds: 0:50 to 1:30, the heart, the weakest twenty seconds, both ends."""
import sys
from paperband.listen import blind as b

ASK = b.LISTEN + """They are one song, in order, in pieces that overlap by a second. The number is the piece's place; the time is where in the song it begins, so give times as the song's own. The voice is a stand-in that hums the vowels of the words until
a singer sings it: judge its tune, its phrasing and what it makes you feel, not that it has no words.

Listen to all of it once in order before you write, and write down each thing at the moment it happens to you. Then:
1. The first fifteen seconds: what is happening, what do you feel, is it happy or sad, and when did you know?
2. Section by section, with times: what comes in that had not happened before? Write "nothing new" where nothing is. Where did you wait for the song to move on, from when to when?
3. Is there ONE moment in the whole song that it has all been going towards? Give its time to the second and say what happens in the music there and what it does to you, from 0 (nothing) to 10 (tears). If you can't point to one, say so. Don't invent one.
4. The drummer: a person? In what mood, and does the mood change anywhere? Who sings besides the main voice, where, and what are they to that person?
5. The weakest twenty seconds, exactly, and why.
6. Any sound that is comic, cheap, harsh, scratchy or out of place: time and what it is like.
7. The last fifteen seconds: what is left with you? Too long, too short or right?
8. Would you play it again now, straight away? Yes or no, how sure, and what single change would do most.

Be plain and hard on it. Say it when you are unsure.
"""

if __name__ == "__main__":
    from song import SLUG
    p = sys.argv[1] if len(sys.argv) > 1 else str(b.BUILD / f"print/{SLUG}.wav")
    x, d, a, i = b.even(b.hear(p)), b.place(), 0., 1
    while a < len(x) / b.SR - 3:
        b.write(d / f"{i}-{b.clock(a)}.wav", x[int(a * b.SR): int((a + b.LONG) * b.SR)])
        a, i = a + b.STEP, i + 1
    b.finish(d, [p], ASK.format(files=b.listed(d)))
