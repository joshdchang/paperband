# Players

How six real guitarists play, turned into a hand the sketch engine can use.
The data is [GuitarSet](../../assets/guitarset/README.md), CC BY 4.0. Only
statistics are kept. No GuitarSet audio plays in any render.

| file | what it does |
| --- | --- |
| `guitarset.py` | turns a take into strokes: place in the bar, strings, direction |
| `listen.py` | string loudness from the microphone, by partials no other string shares |
| `sweep.py` | checks sweep timing against the recording, apart from the annotation |
| `fit.py` | learns `hand.json` |
| `hand.py` | `Hand.load().perform(strokes, rng)`: string times, levels, missed strings |
| `evaluate.py` | leaves out one whole player at a time |
| `report.py` | prints the tables below |

Rebuild with `python -m tools.players.listen`, then `fit`, then `evaluate`.

## What players do

126 comping takes on straight-beat songs, 13,790 strokes. The 54 takes on swung
songs are left out. 4.8% of strokes were over 45 ms from every sixteenth and are
left out of the timing only.

| | strokes | lag ms | drift ms | back s | new ms | with the bar ms | down ms/string | up ms/string | level sd dB | chords swept | note length s | rings on |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| player 00 | 2750 | 17.0 | 14.2 | 1.2 | 10.0 | 5.2 | 5.1 | 6.5 | 6.4 | 91% | 0.20 | 26% |
| player 01 | 2280 | 13.0 | 10.2 | 1.1 | 8.9 | 8.0 | 8.1 | 7.4 | 6.4 | 91% | 0.19 | 21% |
| player 02 | 2348 | 25.0 | 10.6 | 1.2 | 13.0 | 5.2 | 7.4 | 11.4 | 7.6 | 85% | 0.26 | 23% |
| player 03 | 2100 | 22.0 | 10.3 | 1.1 | 11.5 | 6.5 | 11.8 | 14.3 | 7.6 | 87% | 0.23 | 25% |
| player 04 | 2370 | 19.0 | 9.5 | 1.2 | 11.9 | 8.3 | 7.7 | 10.2 | 6.9 | 78% | 0.21 | 25% |
| player 05 | 1942 | 1.0 | 10.7 | 0.8 | 10.1 | 10.0 | 6.7 | 12.9 | 5.5 | 85% | 0.24 | 27% |
| songwriter | 2825 | 24.5 | 9.0 | 1.1 | 13.1 | 8.6 | 10.0 | 9.8 | 7.1 | 88% | 0.29 | 50% |
| rock | 4298 | 14.5 | 12.7 | 1.3 | 9.3 | 6.8 | 7.4 | 7.1 | 6.4 | 93% | 0.21 | 22% |
| funk | 3804 | 16.5 | 11.3 | 1.0 | 10.1 | 6.9 | 6.9 | 7.3 | 7.0 | 91% | 0.18 | 13% |
| bossa | 2863 | 15.5 | 9.7 | 0.9 | 12.5 | 6.5 | 8.4 | 11.5 | 6.6 | 68% | 0.24 | 26% |
| 85-105 bpm | 4593 | 13.0 | 11.9 | 1.4 | 11.6 | 8.4 | 7.5 | 7.3 | 6.9 | 92% | 0.27 | 29% |
| 105-125 bpm | 4774 | 17.5 | 10.8 | 1.0 | 10.5 | 6.0 | 7.1 | 7.7 | 7.1 | 88% | 0.21 | 20% |
| 125-167 bpm | 4423 | 18.5 | 10.4 | 0.9 | 11.0 | 6.8 | 8.1 | 8.8 | 6.3 | 81% | 0.21 | 24% |

| place in the bar | down dB | up dB | down ms | up ms |
| --- | ---: | ---: | ---: | ---: |
| 1 | +1.3 |  | +1.2 |  |
| 1.5 | +1.7 | -1.9 | -3.0 | +3.6 |
| 2 | +2.8 | -0.7 | +1.5 | -1.8 |
| 2.5 | +1.9 | -0.9 | -1.5 | +5.9 |
| 3 | +3.0 | -1.1 | -1.0 | -2.9 |
| 3.5 | +1.1 | -0.3 | -1.7 | -0.5 |
| 4 | +3.6 | +1.2 | +0.1 | -4.5 |
| 4.5 | +1.1 | -0.0 | -3.7 | +0.1 |


- **Drift** is the part of the timing a stroke shares with its neighbours. It
  fades with the time constant **back**, so the hand returns to the pulse in
  about a second. **New** is each stroke's own error. **With the bar** is the
  part that comes back at the same place in the bar: the feel of the riff.
- Annotation error is already taken out of drift, new and string scatter. The
  microphone, read independently, gives the same timing covariance.
- **Lag** is the steady distance behind the click. A guitar alone defines its
  own pulse, so the hand does not copy it.
- A sweep is centred on the beat. The first string is early by about 40% of it.
- Sweep speed varies by player and by take, hardly at all with tempo.
- Players do not lean on beat one. The mean accents are 1 to 2 dB. Most accents
  belong to the riff and return with the bar.
- Hard strokes hit their strings evenly (scatter variance 17 dB^2). Soft ones do
  not (57 dB^2).
- "Chords swept" counts strokes of three strings or more with a clear order.

## Whole players held out

Distance from the unheard player's own distribution; lower is better. "Other
players" is how far the five other real guitarists are from this one.

| | learned | hand-set | other players | learned closer |
| --- | ---: | ---: | ---: | ---: |
| timing against the beat, ms | 0.80 | 4.54 | 0.69 | 6 of 6 |
| error of each step, ms | 1.65 | 3.37 | 1.34 | 5 of 6 |
| stroke level, dB | 0.89 | 2.86 | 0.86 | 6 of 6 |
| level change to next stroke, dB | 1.18 | 3.62 | 1.06 | 6 of 6 |
| two plucked strings apart, ms | 2.97 | 9.53 | 2.43 | 6 of 6 |
| strings caught | 0.17 | 0.35 | 0.32 | 5 of 6 |
| lowest string caught | 0.15 | 0.70 | 0.36 | 6 of 6 |
| highest string caught | 0.11 | 0.26 | 0.42 | 6 of 6 |
| unevenness within a sweep, ms | 0.98 | 1.11 | 0.77 | 4 of 6 |
| downstroke, ms per string | 2.17 | 9.75 | 2.08 | 6 of 6 |
| upstroke, ms per string | 3.07 | 4.39 | 3.21 | 4 of 6 |
| share of an offset left half a beat on | 0.08 | 0.21 | 0.08 | 5 of 6 |
| timing that returns with the bar | 0.07 | 0.29 | 0.07 | 6 of 6 |
| accents that return with the bar | 0.09 | 0.28 | 0.06 | 6 of 6 |
| string balance, dB | 1.29 | 2.06 | 1.18 | 5 of 6 |

Surprise of the real timing, nats per stroke: learned 4.13 to 4.30, hand-set
5.65 to 6.07, learned lower for all six players.

Where the learned hand lost:

- player 00, error of each step, ms: 3.34 against 1.15
- player 03, strings caught: 0.25 against 0.11
- player 00, unevenness within a sweep, ms: 0.61 against 0.59
- player 04, unevenness within a sweep, ms: 0.87 against 0.86
- player 03, upstroke, ms per string: 4.90 against 3.10
- player 05, upstroke, ms per string: 3.34 against 2.35
- player 04, share of an offset left half a beat on: 0.09 against 0.08
- player 01, string balance, dB: 1.36 against 1.00

## Limits

- GuitarSet is improvised comping against a click, in four. The sketches in six
  borrow its beat and off-beat numbers.
- The chord on offer is inferred from the strings sounded within two beats, and
  a strum that caught two strings counts as a pluck. Both blur missed strings.
- Unevenness inside a sweep was checked on 182 sweeps only. Half of its variance
  there was annotation error, so the hand uses 2.1 ms.
- Ringing and damping are measured above but not used. The engine still decides
  when a string stops.
- No GuitarSet force is absolute. `ORDINARY` in `hand.py` places players on the
  string voice's scale. A real attack peaks 9.3 to 9.7 dB over its first 93 ms
  at any level; `maple_voice` does so up to a force of 0.7 and is about 8 dB too sharp
  at 2.2. Fixing that in the voice would free the anchor.
