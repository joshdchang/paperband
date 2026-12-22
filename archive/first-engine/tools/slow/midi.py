"""Portable base melody, chords, lyric events and performed clock."""

import struct
from soundings.midi import _meta, _track, PPQ
from .score import bars, tempi, at
from .revise import revise


def midi():
    def tempo(u):
        return b"\xff\x51\x03" + int(round(1000000 * u)).to_bytes(3, "big")

    # One beat of free lead-in, with its own tempo, then 62 metered bars.
    def tick(q):
        return round((q + 1) * PPQ)

    conductor = [
        (0, 0, _meta(3, "Slow Down")),
        (0, 1, tempo(at(0))),
        (0, 1, b"\xff\x58\x04\x01\x02\x18\x08"),
        (PPQ, 1, b"\xff\x58\x04\x04\x02\x18\x08"),
    ]
    lead = [(0, 0, _meta(3, "Lead and lyric")), (0, 1, bytes([192, 53]))]
    chord = [(0, 0, _meta(3, "Open tuning chord guide")), (0, 1, bytes([193, 25]))]
    for i, (b, t) in enumerate(zip(bars, tempi)):
        now = tick(i * 4)
        conductor.append((now, 1, tempo(60 / t)))
        if not i or b.section != bars[i - 1].section:
            conductor.append((now, 2, _meta(6, b.section)))
        chord.append((now, 2, _meta(1, b.name)))
        for m in sorted(set(p for p in b.pitches if p)):
            chord.append((now, 3, bytes([145, m, 40])))
            chord.append((tick(i * 4 + 3.865), 0, bytes([129, m, 0])))
    for row in revise()[0]:
        for j, n in enumerate(row):
            start = tick(n.q)
            lead.append((start, 2, _meta(5, ("\r" if not j else "") + n.word + " ")))
            lead.append((start, 3, bytes([144, int(n.pitch), int(106 * n.v)])))
            lead.append((tick(n.end) - 1, 1, bytes([128, int(n.pitch), 0])))
    return (
        b"MThd"
        + struct.pack(">IHHH", 6, 1, 3, PPQ)
        + b"".join(_track(tr, tick(len(bars) * 4)) for tr in (conductor, lead, chord))
    )
