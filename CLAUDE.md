# Working on Soundings

Josh's songs, written as code. Read `skills/make-song/SKILL.md` before touching a song and `README.md` for the layout.

## What this is for

> "my goal is to get to a world where I don't have to do the hard work of picking, that you intuitively understand my
> taste and are ambitious and self-critical enough to make something great first try"

- **You pick.** Never send several candidates to rate. Write many, judge them against `soundings taste`, finish one.
- **One idea first.** A song starts from one physical image that decides the opening, the hook, the rhythm and the end.
- **You can't hear.** Say measured, not heard. No check here has ever predicted whether he would love something.
- His exact words go in the song's `NOTES.md` and in the taste ledger the day he says them, before anything is changed.

## Rules

- The voice is a stand-in that hums the vowels. Never a recording of a real singer.
- Reference recordings are measured, never sampled. They live in `private/`, which git ignores. Never commit audio.
- Only sounds free for commercial use go in a song; each has a line in the song's `found/SOURCES.*` or `banks/README.md`.
- One copy of every tool. If a song needs a better one, improve it in `soundings/` and re-render the songs that use it
  (`songs/stay-till-the-static-recut` at least) to show nothing else moved.
- Copy behaviour from songs he loves, never their notes, and never reuse an opening, hook or scene of his own songs.
- Old versions stay: `soundings keep "what changed"` before every version he will hear.
- Pages are served from `site/` at https://kraken.tail922cf9.ts.net/soundings/. Files he gets go to `~/Downloads/<Title>/`.
- Commit small, with explicit paths, straight to `main`. The repo is private; keep it so.
