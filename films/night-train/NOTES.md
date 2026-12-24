# The Night Train

A train window at night shows two worlds at once: what goes by outside, and the carriage given back by the glass. The glass does the layering. A reflection is only there where it is dark outside, so whatever is
bright out there rubs her out, a tunnel makes her whole, and the morning takes her away.

**Who she is:** a bored girl with a hoop earring, chewing gum. She blows a bubble. At the end the bubble is where the sun comes up: she fades, and the sun stays.

## What Josh has said
- 23 Dec 2026, asked for "some ideas for things we could animate using blender and some creative layering", then chose this one of five by pasting it back: "At night, a train window shows two worlds at once: the fields going by, and
  the carriage reflected in the glass. A woman's reflection drifts through woods, then a river, then sits down for a second at a stranger's kitchen table as a lit house passes. A tunnel wipes out everything but the passengers.
  Another train pulls alongside, and for a few seconds its people line up with ours. Then the sun comes up, and the reflections fade because it's light. Outside would be carved like a woodcut in cold blues, and inside would be warm
  crayon." and: "try this. you can render on mac since it has gpu"
- 23 Dec 2026, on the finished film: "I don't really like this at all it's pretty scattered and hard to watch. I think we need to be more ambitious with what we animate and try a cmpletely different style" Closed there.

## Why it failed (the maker's reading)
- **Scattered:** twelve places in eighty seconds, and nobody to follow. She sits still; things happen to the window. The five-line idea read as a story and the film was a list.
- **Hard to watch:** fine cut lines over every inch, sliding past, cut again eight times a second, and through her face as well. Two busy pictures were laid on top of each other and neither won. In a still that looks rich. It was judged
  from stills, and "no flashing" was taken for "easy to look at".
- **Not ambitious in what moves:** a head turning, and scenery. The effort went into the finish.

## Rules it keeps
- Outside is cut in wood and printed in blues. Inside is wax, in the colours of a lamp. Pink is the gum and nothing else.
- Wax only holds where the print is dark. The one place I leaned on it by hand is the sunrise: her face is held until the bubble is full, or the light takes her mouth while she is still blowing.
- No lettering. Cuts, not one long move.

## The film, 79.5 seconds
Wheels cross a rail joint every 1.5 seconds, and every cut lands on one.

| From | What is outside | What the glass gives back |
|---|---|---|
| 0:00 | nothing, then fields and a moon | the lights flicker on; she is there because it is dark |
| 0:07 | fields, a farm | the lit windows of the farm pass over her eyes |
| 0:13 | wires, a moon | one huge eye, with the moon in it |
| 0:16 | woods | trunks go through her |
| 0:25 | a river from a girder bridge, a boat with a lamp | the lamp runs down her cheek |
| 0:33 | a lit kitchen, a man at his supper; the train is held | she is in the chair opposite him |
| 0:42 | a tunnel | everybody whole, nothing outside. She blows a bubble and it pops |
| 0:49 | another train alongside | a woman over there lines up with her, face to face, then slides away |
| 0:58 | paling sky | she is thinner |
| 1:03 | a red sun | it is her bubble. The daylight scrubs her out and the sun stays |
| 1:13 | the sun, alone | it pops, and it is dark |

## How it is made
1. `world.py` builds the places in Blender, one long strip beside a railway each, and writes for every pixel how lit it is, how far off, and which way its grain runs. `outside.sh` does all of them.
2. `inside.py` builds the carriage already mirrored on the far side of the glass, so one camera sees both.
3. `press.py` is the two hands. `woodcut` cuts tapering gouges that follow the grain and swell with the light, prints a second blue slightly out of register, and leaves a black line where one thing stands in front of another.
   `wax` rubs four lamp colours on top through real crayon strokes and paper, and only where the print is dark. Redrawn eight times a second.
4. `glass.py` puts people in; people outside are cut in wood like everything else. `film.py` is the shots, `sound.py` the sound, `film.py join` the film.

Made on one busy machine without a graphics card: about 35 minutes for the places and 30 for the printing.

`check.py` looks for missing frames, jumps and flashing. The renders were deleted once he had seen it; `outside.sh` and `film.py` make them again.

## What was learned
- Drop the denoiser and the file compression. The cutting hides noise, and they were two thirds of the time.
- Spacing of cut lines has to stay the same on screen whatever the distance, or far things go grey and near things go bald.
- Evenly spaced rays look like a flag. Break them with cloud and let them spread outward from the sun.
- A plain white disc for an eye looks blind. A small moon in a dark iris looks like looking.
- When a clip cuts off the top of a head, the crown can be put back, but keep it dark or it looks like a bandage.

## Not checked
Judged from stills and measurements. Nobody has watched it run or listened to it before it went to Josh.

## Where things come from
- People, traced and never shown: Mixkit 42584 (her), 51402 (the woman in the other train), 4728 (the man in the kitchen). Each page read as free for commercial use (`videoFree`).
- Trains, bridge, wind, brakes: the CC0 recordings listed in `songs/everybody-waves-at-trains/found/SOURCES.json`. Light switch: `songs/before-the-lights-come-on/found/SOURCES.json`, CC0. Swallows and his clock: `banks/field`,
  1015 and 1567, CC0, listed in `banks/README.md`. The pops are made in `sound.py`.
- No music. Josh paused it on 23 Dec 2026. One of his songs could go under this.

## Versions
- 23 Dec 2026, first full cut, 79.5 seconds: `~/Downloads/The-Night-Train/`, and https://kraken.tail922cf9.ts.net/soundings/the-night-train.html. All 1,908 frames there, no flashing, sound at -18 LUFS.
