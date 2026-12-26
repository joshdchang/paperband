"""A piano with the lid off and felt over the strings, close enough to hear the hands and the pedal."""
import numpy as np

from .. import SR
from ..recordings import index, read
from ..sound import add, db, fade, highpass, lowpass, passband
from . import instrument
from .playing import FULL, RANGE, chords, nearest
from .sings import sings


def pianist(notes, rng):
    """The same notes under two hands: each hand comes down as one, a little off the other; the finger on the tune goes first and deepest, the inner ones behind it and lighter; time and weight wander from chord to chord instead of jumping."""
    out, late, heavy = [], 0.0, 0.0
    for _, _, _, chord in chords(notes):
        late, heavy = 0.75 * late + rng.normal(0, 0.005), 0.7 * heavy + rng.normal(0, 0.05)
        top = max(m for _, m, *_ in chord)
        for left in (True, False):
            hand = sorted((r for r in chord if (r[1] < 57) == left), key=lambda r: -r[1])
            off = late + (rng.normal(-0.004, 0.007) if left and len(chord) > len(hand) else 0)
            for i, (when, midi, long, v) in enumerate(hand):
                behind = i and rng.uniform(0.004, 0.013) * i ** 0.6
                light = 1.05 if midi == top and len(chord) > 1 else rng.uniform(0.76, 0.94) if i else 1.0
                out.append((max(0.0, when + off + behind), midi, long, float(np.clip(v * light * np.exp(heavy), 0.03, 1))))
    return sorted(out)


def let_up(rows, midi, rng):
    """(A key coming up, how fast to play it). The damper lands on a string that is still sounding, and it is in the recording: so it has to be this key's own string, or every note ends with a chirp from somewhere else."""
    near = sorted(rows, key=lambda r: abs(r["midi"] - midi))[int(rng.integers(len(rows))) % 3]
    return near, 2 ** ((midi - near["midi"]) / 12)


@instrument("piano_felt")
def felt(notes, seconds, seed=0, pedal=None, close=1.0, air=1.0):
    """Two sets of recordings from inside one piano: dampers down, and dampers up with every other string answering. The strip of felt takes the top off, more of it the softer the key goes
    down, so what the hands and feet do is nearly as loud as the note. pedal: [(down, up), ..] in seconds; [] never uses it. close: how much of the keys and pedal is heard.
    air: how much of the still room between the notes; 0 when the piano is one part of another sound, or a part that rests gets its silence turned up into hiss."""
    rng = np.random.default_rng(seed)
    notes = pianist(notes, np.random.default_rng([seed, 88]))
    if pedal is None:  # up as the harmony moves, which is when the left hand does, and down again just behind it
        moves = [t for i, (t, m, *_) in enumerate(notes) if m < 57 and (i == 0 or t - max([a for a, b, *_ in notes[:i] if b < 57], default=-9) > 0.55)] or [t for t, *_ in chords(notes)][::2]
        end = max((t + d for t, _, d, _ in notes), default=0) + 0.6
        pedal = [(a + rng.uniform(0.05, 0.12), b + rng.uniform(-0.01, 0.03)) for a, b in zip(moves, [*moves[1:], end])]
    return struck(notes, seconds, rng, pedal, close, still=air)


def struck(notes, seconds, rng, pedal=(), close=1.0, cloth=1.0, still=1.0):
    """What fingers and a foot have decided, as sound. cloth: how thick the felt is; at .5 it lets an octave more through. A note may say in a fifth place how many seconds it takes to die once it is let go."""
    n = int(seconds * SR)
    out, turn = np.zeros((n, 2), "f"), {}
    noise = {k: [r for r in index("piano_noise") if r["part"] == k] for k in ("on", "off", "key")}

    def hear(row, when, level, speed=1.0, long=0.9):
        y, lead = read("piano_noise", row, speed, long, 0.02)
        y = passband(y - y.mean(0), 45, 2600)
        add(out, fade(y * np.float32(db(level) / (np.abs(y).max() + 1e-9)), 0, 0.2), when - lead)

    for i, (a, b) in enumerate(pedal):
        if close:
            hear(noise["on"][int(rng.integers(4))], a, -38 + 20 * np.log10(close) + rng.normal(0, 1.5), 2 ** rng.normal(0, 0.06))
            hear(noise["off"][int(rng.integers(4))], b, -36 + 20 * np.log10(close) + rng.normal(0, 1.5), 2 ** rng.normal(0, 0.06))
    for when, midi, long, v, *let in notes:
        if not 24 <= midi <= 100:
            raise ValueError(f"piano_felt covers midi 24-100, not {midi}")
        v = float(np.clip(v * rng.uniform(0.92, 1.07), 0.03, 1))
        down = next((b for a, b in pedal if a <= when < b), None)
        under = next((b for a, b in pedal if a <= when + long < b), None)
        stop = max(when + long, down or 0, under or 0)
        part = "up" if down else "down"
        turn[midi] = turn.get(midi, int(rng.integers(2))) + 1
        row = nearest([r for r in index("piano_felt") if r["part"] == part and r["layer"] == int(v + rng.normal(0, 0.05) > 0.5)], midi, turn[midi])
        f0 = 440 * 2 ** ((midi - 69) / 12)
        fall = let[0] if let else 0.45 - 0.2 * (midi - 24) / 76
        y, lead = read("piano_felt", row, 2 ** ((midi - row["midi"] - row["cents"] / 100) / 12), min(stop - when + fall + 0.1, 16.0), 0.004)
        y = highpass(y, max(28, 0.55 * f0))
        # the hammer and the key before the string speaks stay as they are; only the string is behind the felt
        cut = min(20000, max(3.0 * f0, 750 + 2100 * v) / cloth)
        soft = lowpass(lowpass(y, cut, 1), 1.9 * cut + 900, 2)
        y = soft + close * 0.75 * (y - soft) * np.exp(-np.arange(len(y), dtype="f") / SR / 0.02)[:, None]
        lead += 0.045  # recordings start with the hammer on its way
        at = int((lead + 0.01) * SR)
        ref = 10 * np.log10(np.mean(y[at : at + int(0.35 * SR)] ** 2) + 1e-12)
        ease = -2.5 * max(0.0, (midi - 72) / 12)
        y *= np.float32(db(FULL + RANGE * np.log10(v) + ease - ref + rng.normal(0, 0.7)))
        off = int((lead + stop - when) * SR)
        if midi < 90 and off < len(y):
            env = db(-60 * np.arange(len(y) - off) / SR / fall).astype("f")
            m = min(len(env), int(0.03 * SR))
            env[:m] = 1 + (env[:m] - 1) * np.sin(np.linspace(0, np.pi / 2, m, dtype="f")) ** 2
            y[off:] *= env[:, None]
        add(out, fade(y, 0, 0.05), when - lead + rng.normal(0, 0.003))
        if close:
            row, speed = let_up(noise["key"], midi, rng)
            hear(row, when + long + 0.01, -40 + 20 * np.log10(close) + 5 * (v - 0.5) + rng.normal(0, 2), speed * 2 ** rng.normal(0, .004), 0.35)
    air = passband(rng.normal(size=(n, 2)).astype("f"), 120, 3000, 1)
    return fade(out + air / air.std() * np.float32(db(-66 if cloth == 1 else -74)) * close * np.float32(still), 0, .02)


@sings("piano_felt")
def near(lines, seconds, seed=0, graces=2, close=1.0, weight=1.2, cloth=.35, apart=.35, bright=2.0):
    """The tune with one finger, close to the microphone. The hand is the one in piano.py; nothing is doubled.
    The cloth is thinner than for chords: low down and alone, a thick one was taken for a jazz guitar with the treble off."""
    from .piano import answered, pressed, sung, tilt
    rng = np.random.default_rng([seed, 3])
    rows, feet = sung(lines, rng, False, False, graces, weight)
    y = struck([(a, m, b - a, v, fall) for a, m, b, v, fall in rows], seconds, rng, [], close, cloth)
    y = tilt((1 - apart) * y.mean(1, keepdims=True) + apart * y, bright, 1500)  # the tune stands where one man will
    return fade(answered(y, pressed(feet, seconds), .05), 0, .02)
