# Dog Star

**The idea:** somebody whistles for a star the way you would whistle for a dog. Its light left eight years ago, so it's late. A band is practising behind a garage door at dusk, and the door goes up.

**He asked for** (22 Dec 2026): "Please make another song like we've been doing here but go in another stylistic direction. Make it more like punk pop, pop fast, but still sort of like indie."

**References and what was measured in them:** three commercial songs, for pulse, where the drums land in the bar, who is loud and how bright. The recordings stayed behind in
`~/Music/Dog-Star/private`. One number is kept, in the mix report: the colour of a chorus of West 22nd by octave, -1 0 0 -2 -3 -5 -8 -13 -21.

**How the idea runs the music:** 176 beats a minute, straight eighths. The whistle is two notes, the ones people use to call somebody in for dinner. It is the guitar's riff, and it is
what "Dog Star" is sung on. The whistle is a real one, bent to the right notes. Everything stops for it before each chorus. "Sit. Stay. Burn." stops the band too.

**What is withheld, and when it arrives:** the band is behind the door until 0:08. The clean guitar, halfway through verse one. Half the speed, and the street again, in the
bridge. A kick on every beat, claps and the whistle all at once, last chorus. An answer to the whistle: the last thing you hear.

This was the first song with this rock kit and electric guitar. They became `paperband/instruments/big_kit.py` and `paperband/instruments/guitar/electric.py`, and what made their banks is `banks/tools/rock.py`.
The mix is its own (`song/mix.py`): each part is set against the singer section by section, and the whole band goes behind a door and comes out again.

**Found while moving it here, 22 Dec 2026:** the high harmony (`over` in `song/voice.py`) was never in the finished song. Its file had the same name as the overhead cymbals and was overwritten.
For the same reason the band-only version is missing those cymbals. Both are left as delivered; putting them right would be a new version.

## Verdicts

| Version | When | His words | What I think caused it | What I changed |
| --- | --- | --- | --- | --- |
| Delivered | 22 Dec 2026 | "I made a bunch of more upbeat stuff and they all kinda sucked. look at the threads I settled. in your opinion, why did these just sound noisy and annoying?" (about a group of songs; he named none, so this one may not be meant) | | |

## Sounds used

| Sound | Source | Licence |
| --- | --- | --- |
| 1162 a man whistling (the call and the tune), 3572 barn swallows and 1020 a field cricket (the street), 1125 1126 0303 2355 gates and a metal barrier (the garage door), 1970 drumsticks, 2955 a dog | bigsoundbank.com, Joseph Sardin; in `banks/field` | CC0 by its licence page |
| Electric guitars | FreePats FSBS electric guitar; `banks/guitar` | CC0 |
| Electric bass | Karoryfer Growlybass; `banks/bass` | CC0 |
| Rock kit | Karoryfer Big Rusty Drums; `banks/drums` | CC0 |
| Claps, tambourine | shared banks, per skills/make-song/references/studio.md | CC0 |
| Voices | the program's hummed stand-in | ours |
