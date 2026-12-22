"""Export the played strings separately on the same tempo map as the audio."""

from bisect import bisect_right
import struct

from soundings.midi import PPQ, _meta, _track

from .guitar import plan
from .guitar_body import OPEN
from .score import at, bars, tempi, DIR, N, SR

INTRO = round(at(0) * PPQ * tempi[0] / 60)
STARTS = tuple(at(4 * i) for i in range(len(bars)))
COURSES = ("low E", "A", "D", "G", "B", "high E")


def tick(sec):
    """Invert the variable tempo grid, including intentional wrist offsets."""
    i = max(0, bisect_right(STARTS, sec) - 1)
    return max(0, INTRO + round(PPQ * (4 * i + (sec - STARTS[i]) * tempi[i] / 60)))


def midi():
    end = tick(N / SR)
    conductor = [
        (0, 0, _meta(3, "Shortcut - Acoustic guitars")),
        (0, 1, b"\xff\x58\x04\x04\x02\x18\x08"),
    ]
    for i, bar in enumerate(bars):
        t = tick(STARTS[i])
        us = round(60e6 / tempi[i])
        conductor.append((t if i else 0, 2, b"\xff\x51\x03" + us.to_bytes(3, "big")))
        if not i or bar.section != bars[i - 1].section:
            conductor.append((t, 3, _meta(6, bar.section)))
        conductor.append((t, 4, _meta(1, bar.name)))
    tracks = [_track(conductor, end)]
    # Keep General MIDI channel 10 free for drums. Each course is independently
    # editable, even when two strings sound the same concert pitch.
    channels = iter((0, 1, 2, 3, 4, 5, 6, 7, 8, 10))
    for second in (False, True):
        hits, _ = plan(second)
        for s in range(2 if second else 0, 6):
            name = "Capo 5" if second else "Steel"
            channel = next(channels)
            events = [
                (0, 0, _meta(3, f"{name} / {6 - s} / {COURSES[s]}")),
                (0, 1, bytes((0xC0 + channel, 25))),
            ]
            notes = sorted((h for h in hits if h.string == s), key=lambda h: h.start)
            for j, e in enumerate(notes):
                assert OPEN[s] + 5 * int(second) <= e.pitch <= OPEN[s] + 20
                on = tick(e.start)
                # In the audio, retriggers have a few ms of crossfade. The
                # equivalent MIDI event releases the old pitch first.
                stop = min(e.stop, notes[j + 1].start if j + 1 < len(notes) else N / SR)
                off = min(tick(stop), end)
                assert on < off
                velocity = max(1, min(127, round(113 * e.force)))
                events.extend(
                    (
                        (on, 4, bytes((0x90 + channel, e.pitch, velocity))),
                        (off, 3, bytes((0x80 + channel, e.pitch, 0))),
                    )
                )
            tracks.append(_track(events, end))
    return b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQ) + b"".join(tracks)


if __name__ == "__main__":
    dest = DIR / "guitar-session" / "Guitar.mid"
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = midi()
    dest.write_bytes(data)
    assert dest.read_bytes() == data
    print(f"{dest} ({len(data)} bytes)")
