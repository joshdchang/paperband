"""Type 1 MIDI sketch for a DAW. The clock uses the same piecewise tempo as audio."""

import struct
from .score import clock, note

PPQ = 960


def _var(x):
    if not 0 <= x <= 0x0FFFFFFF:
        raise ValueError("MIDI delta outside 28 bits")
    data = [x & 127]
    while x > 127:
        x >>= 7
        data.append(128 | (x & 127))
    return bytes(data[::-1])


def _meta(kind, text):
    x = text.encode("utf-8")
    return bytes([255, kind]) + _var(len(x)) + x


def _track(events, end):
    raw = bytearray()
    now = 0
    for tick, _, event in sorted(events):
        raw.extend(_var(tick - now) + event)
        now = tick
    raw.extend(_var(max(0, end - now)) + b"\xff\x2f\x00")
    return b"MTrk" + struct.pack(">I", len(raw)) + bytes(raw)


def sketch(song):
    at = clock(song)
    # Preserve elapsed audio time up to the first downbeat, including negative pickups.
    intro = at(0)
    start = round(intro * PPQ * song["bpm"] / 60)

    def ticks(q):
        if q < 0:
            return max(0, round(at(q) * PPQ * song["bpm"] / 60))
        return start + round(q * PPQ)

    def tempo(seconds):
        return b"\xff\x51\x03" + round(seconds * 1e6).to_bytes(3, "big")

    directed = song.get("director") == "tide"
    conductor = [
        (0, 0, _meta(3, song["title"])),
        (0, 1, tempo(60 / song["bpm"])),
        (0, 2, b"\xff\x58\x04\x04\x02\x18\x08"),
    ]
    for a, b in zip(at.positions, at.positions[1:]):
        conductor.append((ticks(a), 1, tempo((at(b) - at(a)) / (b - a))))
    lead = [
        (0, 0, _meta(3, "Lead idea")),
        (
            0,
            1,
            bytes(
                [
                    192,
                    0
                    if song["lead"] == "piano"
                    else 27
                    if song["lead"] == "electric"
                    else 24,
                ]
            ),
        ),
    ]
    guitar = [(0, 0, _meta(3, "Chord guide")), (0, 1, bytes([193, 25]))]
    bass = [(0, 0, _meta(3, "Bass guide")), (0, 1, bytes([194, 33]))]

    def add(events, ch, p, q, stop, v):
        t = ticks(q)
        events.extend(
            [
                (t, 4, bytes([144 + ch, p, max(1, min(round(v * 115), 127))])),
                (max(t + 1, ticks(stop)), 3, bytes([128 + ch, p, 0])),
            ]
        )

    live = song.get("performance") == "live"
    if live:
        from . import pulse

        for q, label in song.get("markers", []):
            conductor.append((ticks(q), 2, _meta(6, label)))
    for i, n in enumerate(song["melody"]):
        q = n["beat"]
        off = q + n["length"]
        if i + 1 < len(song["melody"]):
            off = min(off, song["melody"][i + 1]["beat"])
        add(lead, 0, n["pitch"], q, off, n["velocity"])
    if directed:
        from . import hands, rhythm

        section = list(rhythm._bars(song["bars"]))
        hits = [(0, 0, _meta(3, "Kick and backbeat guide"))]
    for i, b in enumerate(song["bars"]):
        q = i * 4
        conductor.append((ticks(q), 2, _meta(6, b["section"] + "  " + b["chord"])))
        if directed:
            bar = section[i]
            if b["energy"] <= 0 or not bar.beats:
                continue
            for index, accent in enumerate(bar.beats):
                until = bar.beats[index + 1] if index + 1 < len(bar.beats) else bar.cut
                for p in set(hands._grip(b)) - {-1}:
                    add(
                        guitar,
                        1,
                        p,
                        q + accent,
                        q + until - 0.025,
                        b["energy"] * (0.78 if index == 0 else 0.59),
                    )
            if bar.silent:
                continue
            feet = pulse.pattern(bar) if live else rhythm.accents(bar)
            for accent in feet:
                add(hits, 9, 36, q + accent, q + accent + 0.08, bar.energy)
            if live and bar.kit is not None:
                for a, p, d, g in bar.kit["bass"]:
                    add(bass, 2, p, q + a, q + a + d, 0.8 * 10 ** (g / 30))
                feet = ()
            elif live and bar.section == "verse":
                feet = tuple(x for x in feet if x % 2 == 0)
            for index, accent in enumerate(feet):
                until = feet[index + 1] if index + 1 < len(feet) else bar.cut
                add(
                    bass,
                    2,
                    bar.root,
                    q + accent,
                    q + until - 0.022,
                    bar.energy * (0.94 if index == 0 else 0.77),
                )
            if live:
                for accent in pulse.backbeats(bar):
                    add(
                        hits,
                        9,
                        38 if bar.section in ("flood", "crest") else 37,
                        q + accent,
                        q + accent + 0.09,
                        bar.energy,
                    )
                continue
            if bar.cut > 2 and (
                bar.section in ("flood", "crest", "rise")
                or bar.section == "verse"
                and bar.phase >= 2
            ):
                add(
                    hits,
                    9,
                    38 if bar.section in ("flood", "crest") else 37,
                    q + 2.025,
                    q + 2.13,
                    bar.energy,
                )
            continue
        length = 1.42 if b["pattern"] == "stop" else 3.97
        if b["pattern"] != "rest":
            for p in set(b["voicing"]) - {-1}:
                add(guitar, 1, p, q, q + length, b["energy"] * 0.71)
        if b["groove"] != "none":
            add(bass, 2, b["root"], q, q + length, b["energy"] * 0.87)
    guides = [conductor, lead, guitar, bass]
    if directed:
        guides.append(hits)
        for ch, (group, instrument) in enumerate([("cello", 42), ("violins", 48)], 3):
            desk = [
                (0, 0, _meta(3, group.title())),
                (0, 1, bytes([192 + ch, instrument])),
            ]
            for q, p, d, g in song.get("strings", {}).get(group, []):
                add(desk, ch, note(p), q, q + d, max(0.1, min(1.0, (g + 53) / 40)))
            if len(desk) > 2:
                guides.append(desk)
    for channel, (k, program) in enumerate(
        [("piano", 0), ("bowed", 40), ("harmony", 29)], 5
    ):
        if song.get(k):
            lane = [
                (0, 0, _meta(3, k.title())),
                (0, 1, bytes([192 + channel, program])),
            ]
            next_on = {}
            for q, p, d, g in reversed(song[k]):
                p = note(p)
                add(
                    lane,
                    channel,
                    p,
                    q,
                    min(q + d, next_on.get(p, q + d)),
                    max(0.1, (g + 48) / 36),
                )
                next_on[p] = q
            guides.append(lane)
    tracks = [_track(x, ticks(len(song["bars"]) * 4)) for x in guides]
    return b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQ) + b"".join(tracks)
