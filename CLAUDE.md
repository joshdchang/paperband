# Working on Paper Band

Josh's songs, written as code. Read `skills/make-song/SKILL.md` and `TASTE.md` before touching a song and `README.md` for the layout.

## What this is for

> "my goal is to get to a world where I don't have to do the hard work of picking, that you intuitively understand my
> taste and are ambitious and self-critical enough to make something great first try"

- **You pick.** Never send several candidates to rate. Write many, judge them against `paperband taste`, finish one.
- **One idea first.** A song starts from one physical image that decides the opening, the hook, the rhythm and the end.
- **You can't hear.** Say measured, not heard. No check here has ever predicted whether he would love something.
- His exact words go in the song's `NOTES.md` and in the taste ledger the day he says them, before anything is changed.

## Rules

- Real instruments carry the tune where he will sing one day, in every song. Josh, 23 Dec 2026: "from now on i want all our songs to use the real instruments to substitute for the voice, in a really refined great way
  such that it does not sound too orchestral and i can sub out later for my own voice recording. you may use the realistic voice model to test out timings and phrasing with the listener and to help teach me how to sing it."
  So `sung_by("told", ...)` or an instrument, on the voice bus and nowhere else. No hum and no made-up singer in what he is given as the song. Never a recording of a real singer.
- Reference recordings are measured, never sampled. They live in `private/`, which git ignores. Never commit audio.
- Recreating the sound of an instrument from songs is the work, not a risk to be careful about: listen to several, measure how it is struck, blown and mixed, and build our own. Josh, 23 Dec 2026: "It's not copyright
  infringement to listen to the sounds of an instrument in a song and try to recreate it on your own. That is what we are doing here. We are taking multiple songs as reference here." When free recordings sound fake, build it this way before leaving it out.
- Only sounds free for commercial use go in a song; each has a line in the song's `found/SOURCES.*` or `banks/README.md`.
- One copy of every tool. If a song needs a better one, improve it in `paperband/` and re-render the songs that use it
  (`songs/stay-till-the-static-recut` at least) to show nothing else moved.
- Copy behaviour from songs he loves, never their notes, and never reuse an opening, hook or scene of his own songs.
- Old versions stay: `paperband keep "what changed"` before every version he will hear.
- The name is Paper Band since 23 Dec 2026 ("give it a better name than soundings"): the repo, the package and the command are `paperband`. It was called Soundings. This folder, the page address and `~/.cache/soundings-voices` keep the
  old name, because links he has and files that know their own path depend on them; so do `archive/` and his remarks in the ledger.
- Pages are served from `site/` at https://kraken.tail922cf9.ts.net/soundings/. Files he gets go to `~/Downloads/<Title>/`.
- Commit small, with explicit paths, straight to `main`.
- **The repo is public since 23 Dec 2026** ("please make this repo open source"), and so are the packs in its release. "yeah def remove recordings of me": no recording of Josh, sung, hummed or spoken, is ever committed,
  packed or attached, and no measurements of his singing; they stay in `private/`. Nor any reference recording, secret, or anything about his work or other people. `LICENSE`: the program is MIT, the songs and films are his.
- `GUIDE.md` explains the program and scoring a video with nobody singing; `TASTE.md` is his taste in full. Keep both true: when he reacts to something, TASTE.md changes too.
