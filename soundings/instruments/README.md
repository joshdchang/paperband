# Instruments

Everything that can be played has one shape. You give it notes and how many seconds; it gives back sound.

```python
from soundings import instruments
y = instruments.play("cello", [(0.0, 48, 2.0, .6), (2.0, 55, 1.5, .4)], seconds=4, seed=1)      # (samples, 2)
kit = instruments.play("live_kit", [(0.0, "kick", .9), (.5, "snare", .7)], seconds=2)           # {stem: (samples, 2)}
```

- **A note** is (when, key, how long, how hard 0 to 1), in seconds and midi numbers. A fifth place says how it is played, if the instrument knows more than one way: `"palm"`, `"up"`, `"slide"`, `"pull"`.
  What is hit has no length: (when, `"snare"`, how hard).
- **The same seed is the same sound**, to the last sample. Another seed is another take.
- **Settings** go by name: `drive=18`, `patch="glitter"`, `people=4`.
- No notes is silence. A note or a way it doesn't have is refused, and the message says what there is.

`soundings instruments` lists them all: what they reach, their ways, their settings. `soundings instruments cello trumpet people=4` leaves a phrase on each in `build/instruments`.
On a song's clock use `ensemble.on(s, "cello", page.notes("cello", 48))`; `ensemble.py` also has the players most songs start from (`pick`, `strum`, `bass`, `drums` ...).

## A new one

A function with a line over it, in a file here or in a song's `band.py`:

```python
from soundings.instruments import instrument
from soundings.sound import add, both, hz, silence

@instrument("comb", 60, 96)
def comb(notes, seconds, seed=0, wear=.3):
    """The steel comb of a music box. wear: how unlike each other its teeth are."""
    out = silence(round(seconds * SR))
    for when, key, long, hard in notes:
        add(out, tooth(key, wear, seed), when, hard)
    return out
```

If it lives here, add its file to `HOMES` in `__init__.py`. `tests/test_instruments.py` then checks that it is in tune, that a seed repeats, and that each way is a different sound.
Aim for -20 dB over the first 0.4 s of a note played as hard as it goes (`playing.FULL`), so that it can take another's place without the mix moving.

What is already here to build one from: `recordings.py` finds, tunes and holds recorded notes; `hold.py` makes a short recording live for as long as you like; `playing.py` is what hands and lungs do
(leaning, drifting, chords); `guitar.fingering` puts notes on strings; `sound.modes` rings a table of overtones.

## Where things are

| | |
| --- | --- |
| Keys and bars | `keys` (pianos, basses, rhodes, vibraphone, marimba, glockenspiel, strings, pad), `felt`, `strips` (a tape keyboard), `reeds` (harmonium, accordion), `musicbox`, `bells`, `shimmer` (celesta, kalimba) |
| Blown and bowed | `blown` (a trumpet, a flute, a clarinet and a saxophone that carry a tune with words; `tube` is what they are made of), `horns` (three players sharing chords), `marching` (single brass, and a whole drumline), `harp` (a harmonica), `bowed` (cello, violin) |
| Strings | `guitar/`: `flattop` is the acoustic, `family` and `folk` its relatives, `electric` the pickups and amplifiers, `clean`, `pedalsteel`, `arm`, `wall`. `acoustic` is the hands. `bassist` holds the bass. `shimmer` has the autoharp and the hammered dulcimer |
| Drums | `small_kit`, `big_kit`, `drummer` (one person, one room), `skins` (a frame drum or a box under two hands, and a foot, in place of a kit), `grooves` (parts that last), `breakbeat`, `feel` |
| Machines | `synth`, `trapdoor`, `floor`, `oscillator` |
| People | `crowd`, `hands`, `square`, `stairwell` |
| Found sounds as instruments | `sampler`, `tape` |

Places and passing things (a road, a lake, a barn, a railway) are in `../world`. Where the recordings came from, their licences, and what was measured and heard: `banks/README.md` and `banks/BAND.md`.
