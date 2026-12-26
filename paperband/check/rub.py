"""Notes a semitone apart that sound together for most of a beat: voice against players, players against each other. paperband rub

Eleven semitones apart (a major seventh) is left out: that is a chord colour. paperband score only compares held sung notes with the written chord;
this one compares every note that was actually played. Some rubs are the good part. This finds the ones nobody meant."""
from song.score import SCORE as s, TUNE
from .. import ledger, parts

NAMES = "C C# D Eb E F F# G Ab A Bb B".split()
nm = lambda p: NAMES[p % 12] + str(p // 12 - 1)
rows = [("VOICE", t, p, d) for _, r in TUNE for t, p, d, *_ in r] + ledger.read(parts.players())
rows.sort(key=lambda r: r[1])
seen = {}
for i, (a, t, p, d) in enumerate(rows):
    for b, t2, p2, d2 in rows[i + 1:]:
        if t2 > t + d:
            break
        gap = abs(p - p2)
        over = (min(t + d, t2 + d2) - t2) / s.U
        if over >= .75 and (gap == 1 or gap == 13 and min(p, p2) < 60):
            bar = s.where(t2 + .05)[0]
            key = (bar, *sorted(((a, nm(p)), (b, nm(p2))), key=lambda q: q[0] != "VOICE"))
            seen[key] = max(over, seen.get(key, 0))
for (bar, x, y), over in sorted(seen.items(), key=lambda r: r[0][0]):
    name, k = s.section(bar)
    print(f"{name} bar {k + 1} ({s.bars[bar]}): {x[0]} {x[1]} against {y[0]} {y[1]} for {over:.1f} beats")
print(f"{len(rows)} notes read, {len(seen)} rubs")
