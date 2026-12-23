# Everybody Waves at Trains

**The idea:** You only hear the song in tune while you're on the train. From the field it comes at you sharp, goes by, and falls flat, the way a train does. A diesel at a crossing always blows long, long, short, long; that is the hook, sung as "So long, so long". In the bridge the whole song goes past without her.

**He asked for** (22 Dec 2026, his words exactly):

> Something super interesting, upbeat, and fast that builds sort of quickly, has a really amazing hook, and a really, really, really, really, really incredible bridge that is surprising. I want the whole thing to feel incredibly atmospheric and nostalgic but again, fast and with a beat. I think this is hard to do well both at the same time. Watch "Billie Eilish" is probably the best example. Just make it truly inspired and awesome. Use samples and compose them super nicely, just to write the moments that they mobe with and perfectly compleementwith the rest of the song. Actually make it entirely of samples. Build an engine that can use all these interesting creative samples that fit with the concept of the song in a super musical way, such that it is incredibly cool. That's not too moody and groovy. That's upbeat and interesting, also giving, on occasion, stuff time for it to live on its own. I mean you know the drill. Not something that sounds jazzy or anything, just something really creative and interesting. Remember, with the intro, that it needs to build really nicely into some really coherent thing, that it's not too scattered with random shit. It also has really nice random layering in it and builds into one coherent idea, sticks with it, and just kind of gives you chills.

**References and what was measured in them:** none measured. He named Billie Eilish as the feeling; no recording of hers was fetched or used.

**What is withheld, and when it arrives:** bass and the back beat at full weight, first chorus (0:23); chains, a third of the way into it; the high whistles and the second voice, chorus 2; the minor chord under "already", chorus 2; the train itself, from outside, at 1:27; nothing but her and the grass, 1:36; the platform singing the hook, chorus 3 (2:00); her over everybody else's "oh", just before the train goes (2:24).

**Made entirely of recordings.** No synthesiser and no drum kit. The engine is now part of the program: a tape keyboard, a sieve that tunes struck metal and noise let through only on a chord (`paperband/instruments/tape.py`), the railway as a band (`paperband/world/railway.py`), a mouth put on a whistle (`paperband/voice/whistle.py`), how each line is meant (`paperband/voice/manner.py`), and the drive-past (`paperband/world/passing.py`). The band plays the song a second time at constant speed (`song/reel.py`) and that recording is what goes past the field.

## Versions

- **v1**, 3:06. First whole song.
- **v2**, 3:00. Clatter down, chorus 2 rewritten and shorter, every line given its own way in and out.
- **v3**, 2:54. First chorus shorter, verse tune plainer the first time and higher the second, breaths nearly hidden, a click at the start of the bridge removed.

- **v4**, 2:48, the first one he gets. The last chorus says each thing once and climbs on "I waved with my whole arm"; breaths almost gone; the slides between quick notes tightened; less rattle as the train arrives. After its full listen: in the field she and the bell are further off and she comes nearer as the rails begin to hum; the last chorus opens with a leap of an octave.

## Heard by a listening model, never by a person

- **Voice** (four clips, one twice): the whistle first, a rounder one second, the kit's synthetic voice last. The twice-played clip came out the same both times.
- **v1 against two songs he has judged:** second of three. Called it a railway from the bell alone, and the bridge "the moment I most wanted to hear again". Against: hard clatter, a kazoo-like voice in the field, chorus 2 the same as chorus 1, the last stretch too long.
- **The field, five voices:** the clear one, with the least mouth in it, won.
- **v2 against v1 and Honey in the Wires:** v2 over v1, behind Honey. Called the rebuild after the bridge "the strongest piece of arrangement in the three recordings". Against: loud, identical breaths; a burst of clatter at 0:05; the low verse wandering.
- **v3 against v2 and Stay Till the Static:** first, but it could not reliably tell v3 from v2. Strongest hook of the three to sing back. Against: the quick low words "cartoonish", "a funny talking instrument"; breaths still poking out; the last run of choruses too long.
- **The second verse, five ways** (one twice, ranked level): the open voice won. Every hushed, breathy or darker one came last, so "cartoonish" was not cured by making it quieter. Only the slides were changed.
- **v4 against Honey in the Wires and Stay Till the Static:** first, with high confidence (its taste has not predicted his). Best moment: the return after the bridge. Against: her voice alone in the field, "talking-trombone", with the bell too close; rattles; the last chorus the same as the others. All three were changed afterwards.
- **The field, near or far:** both copies of the far one came top, both near ones last.
- **The bridge as delivered**, against the version with more echo and the one from before: both copies of the delivered one came top, level. Still heard: long notes that swell too evenly, like a synthesiser copying a voice.

## Verdicts

| Version | When | His words | What I think caused it | What I changed |
| --- | --- | --- | --- | --- |

## Sounds used

Every one is a recording, free for commercial use. The rest of `found/` was fetched and not used; `found/SOURCES.json` has all of them.

| Sound | Source | Licence |
| --- | --- | --- |
| The diesel's horn: the hook in the choruses, and the far one | R20-24-Diesel Train with Air Horn, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/Red_Library_Trains | CC0 1.0 (licenseurl of the item) |
| Freight on a boxcar floor: the kick | R21-65-Unload Boxcar, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/Red_Library_Trains | CC0 1.0 (licenseurl of the item) |
| Empty flatcars at speed: the wheels right in front of you as it goes by | TRNClak_Empty train cars pass by; no engine noise_CS_USC, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/SSE_Library_TRAINS | CC0 1.0 (licenseurl of the item) |
| Wheels at 20 mph: single rail joints, the hat | TRNClak_Train passes; wheels click at 20 mph_CS_USC, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/SSE_Library_TRAINS | CC0 1.0 (licenseurl of the item) |
| Wheels at 50 mph: the pad, let through only on the notes of the chord; the rails humming | TRNClak_Train wheel clicks at 50 mph_CS_USC, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/SSE_Library_TRAINS | CC0 1.0 (licenseurl of the item) |
| Inside a carriage: under the verses | TRNInt_Diesel Pullman car; interior_CS_USC, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/SSE_Library_TRAINS | CC0 1.0 (licenseurl of the item) |
| Steam let out: her breath, the off beats, part of the back beat | TRNSteam_Steam train whistles then pulls out_CS_USC, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/SSE_Library_TRAINS | CC0 1.0 (licenseurl of the item) |
| The crossing bell | R04-63-Train Crossing, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/Red_Library_Bells_Horns_Whistles | CC0 1.0 (licenseurl of the item) |
| Steam whistle, long: a tape keyboard | R21-50-Long Train Whistles, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/Red_Library_Bells_Horns_Whistles | CC0 1.0 (licenseurl of the item) |
| The station chime | R04-40-Department Store Chimes, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/Red_Library_Bells_Horns_Whistles | CC0 1.0 (licenseurl of the item) |
| Boat's whistle, low: the bass | R20-36-Boat Steam Whistle, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/Red_Library_Bells_Horns_Whistles | CC0 1.0 (licenseurl of the item) |
| Boat's whistle, A3: the singer, and the low chords | R24-21-Haunting Boat Whistles, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/Red_Library_Bells_Horns_Whistles | CC0 1.0 (licenseurl of the item) |
| English locomotive's whistle: the high line | WHSTMech_English train long whistle_CS_USC, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/SSE_Library_WHISTLES | CC0 1.0 (licenseurl of the item) |
| Couplings, taking up the slack | R08-55-Metal Clanks, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/Red_Library_Metal | CC0 1.0 (licenseurl of the item) |
| Struck iron: the rail that keeps the eighths | R15-07-Metal Clangs and Hollow Hits, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/Red_Library_Metal | CC0 1.0 (licenseurl of the item) |
| Struck iron that rings: part of the back beat | R16-31-Metal Clank and Ring, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/Red_Library_Metal | CC0 1.0 (licenseurl of the item) |
| Timber on iron: the front of the kick | R19-46-Wood Hitting Metal Clang, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/Red_Library_Metal | CC0 1.0 (licenseurl of the item) |
| Chains | R16-33-Chains Dragging, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/Red_Library_Metal | CC0 1.0 (licenseurl of the item) |
| Boxcar door: the back beat, and the edge of the kick | DOORSlid_Sliding boxcar door; could be any sliding_CHS_USC, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/SSE_Library_DOORS | CC0 1.0 (licenseurl of the item) |
| Open country at night: the field | WIND_Jim Cook?s wind; bluster; prairie wind_CS_USC, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith. https://archive.org/details/SSE_Library_WIND | CC0 1.0 (licenseurl of the item) |
| Split-flap departure board: short runs before a new part | Split Flap Display, ngruber. https://freesound.org/people/ngruber/sounds/261244/ | CC0 1.0, read on its page 22 Dec 2026 |
