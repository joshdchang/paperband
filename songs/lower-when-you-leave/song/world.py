"""The van, and the snow it is in. All of it goes through one drawing of a street (road.py), so the tune, the engine and the tyres pass you together.

The van's tune is written on the page in D. What it really plays is a quarter of a tone higher: coming towards you that is E flat, going away it is D."""
import numpy as np

from paperband.instruments import musicbox
from paperband import ledger
from paperband.world import van
from paperband.world.field import found, whole
from paperband import SR
from paperband.sound import band, bell, fx, put, room, silence, trim
from . import road
from .score import SCORE as s, SHEET as page

S, V = s.S, van.SEMITONE
ONE = 74  # an octave over her


def tune(a, z):
    """[(bar, beat, steps up from D5, hard)] between two sections, without the van's own shift."""
    out = []
    for b, q, m, _, v in page.notes("chime", ONE, .8):
        k = s.section(b)[0]
        if S(a) <= b < S(z) + s.form[z][1]:
            out.append((b, q, m - page.up(b), v * (1.12 if q % 2 == 0 else .95)))
    return out


def low(notes):
    """The comb has a few long tines too: one of them under the start of every bar."""
    seen, out = set(), []
    for t, m, v, b in notes:
        if b not in seen:
            seen.add(b)
            root = s.chord(b)[0] % 12
            up = {2: 62, 11: 59, 7: 67, 9: 57, 4: 64}.get((root - round(page.up(b) - .01) if page.up(b) == 1 else root) % 12, 62)
            out.append((t, up, .42 * v))
    return out


def street(x, t, p, hidden=None, **how):
    """van.drive, worked out only for as long as the van is there."""
    got = van.heard(t, p)[0]
    a, z = max(0, int(got[0] * SR)), min(s.N, int((got[-1] + 3) * SR))
    out = silence(s.N)
    out[a:z] = van.drive(x, t - a / SR, p, z - a, hidden=None if hidden is None else hidden - a / SR, **how)
    return out


def play(rows, start, long, motor=.2):
    """What leaves the horn: rows are (seconds on the van's clock, midi, hard, bar)."""
    x = musicbox.comb([(t - start, m + .5, v) for t, m, v, _ in rows] + [(t - start, m + .5, v) for t, m, v in low(rows)], long)
    return van.horn(x + musicbox.motor(long) * motor, 2.4)


def chime():
    out = silence(s.N)
    # the first time
    (t, p), corner = road.going_by()
    te = lambda when: float(van.emitted(t, p, when))
    beat, zero = s.U * (1 + van.SEMITONE / van.COLD), te(road.T)
    rows = []
    for b, q, m, v in tune("come", "pass"):
        n = (b - S("pass")) * 4 + q
        rows.append((zero + n * beat if n < 0 else te(s.at(b, q)), m, v, b))
    # and it goes on playing round the corner after the band has stopped listening
    x = play(rows, t[0], t[-1] - t[0])
    out += street(x, t, p, near=3.2, power=.72, hidden=corner, wet=.4)
    now = np.arange(s.N) / SR
    out *= (10 ** (np.interp(now, [road.T, road.T + .5, s.at(S('pass', 4)), s.at(S('v1', 2))], [0, 7, 5, 0]) / 20)).astype('f')[:, None]  # it stays with the band until she sings
    # the other side of the block
    t, p = road.away()
    rows = [(float(van.emitted(t, p, s.at(b, q))), m, v, b) for b, q, m, v in tune("after", "after")]
    out += 1.1 * street(play(rows, t[0], t[-1] - t[0]), t, p, near=3.2, power=.72, hidden=1e6, wet=1.2)
    # and it answers her: what do you want for it?
    a = s.at(S("v2"))
    t, p = van.track([(a - 4, 30, 34), (a + 26, 30 - 26 * V, 34)])
    rows = [(float(van.emitted(t, p, s.at(b, q))), m, v, b) for b, q, m, v in tune("v2", "v2")]
    if rows:
        x = van.horn(musicbox.comb([(q - t[0], m, v) for q, m, v, _ in rows], t[-1] - t[0]), 2.4)
        out += .8 * street(x, t, p, near=3.2, power=.72, hidden=1e6, wet=1.2)
    # coming back, and stopping
    t, p = road.coming_back()
    rows = [(float(van.emitted(t, p, s.at(b, q))), m, v, b) for b, q, m, v in tune("back", "stop") if b < S("stop", 5)]
    tunes = c3_tune()
    rows += [(float(van.emitted(t, p, s.at(b, q))), m, v, b) for b, q, m, v in tunes]
    x = play(sorted(rows), t[0], t[-1] - t[0], .5)  # when it stands there with the horn open you hear what drives it
    y = street(x, t, p, near=3.2, power=.72, wet=.55)
    when = np.arange(s.N) / SR
    ride = np.interp(when, [s.at(S("back")), s.at(S("c3")), s.at(S("bet"))], [13, 9, 0])
    off = s.at(*OFF)
    y *= (10 ** (ride / 20) * np.clip((off + .05 - when) / .06, 0, 1)).astype("f")[:, None]
    return out + y


OFF = (S("stop", 4), 2.0)  # somebody, or nobody, turns the key


def above():
    """For the length of the half there is no street: the comb is as big as the band and in tune with it."""
    rows = [(s.at(b, q), m, v) for b, q, m, v in tune("half", "half")]
    x = van.horn(musicbox.comb(rows, s.N / SR, seed=5, wear=3), 1.6)
    y = np.stack([x, x], 1).astype("f") * .5 + .5 * room(band(np.stack([x, x], 1).astype("f"), 300, 8000), 2.4, 1.2, 6000)
    z = np.zeros_like(y)
    a, b = round((rows[0][0] - .05) * SR), round((rows[-1][0] + 1.5) * SR)
    z[a:b] = y[a:b]
    return z


def c3_tune():
    """It never stopped playing: through the last chorus it has the same tune as everybody."""
    rows = [(b, q, m - 1, .8) for b, q, m, _, v in page.notes("sing", ONE, .8) if S("c3") <= b < S("bet")]
    return rows


def comb():
    """The box by itself when the horn has died: no amplifier, a foot away, and as small as it always was."""
    rows = [(s.at(b, q), m + .5, v) for b, q, m, v in tune("stop", "stop") if b >= S("stop", 5)]
    x = musicbox.comb(rows + [(t, m - 12, v * .4) for i, (t, m, v) in enumerate(rows) if i in (1, 8, 14)], s.N / SR, ring=1.5)
    for t, m, v in rows:
        ledger.note("comb", t, m, .4)
    # what makes it an object: the teeth being lifted, the wheel that holds the speed, the tin it is screwed to
    rng, z = np.random.default_rng(8), np.zeros(len(x) + SR, "f")

    def scrape(t, hard, fall):
        i, n = round(t * SR), round(.012 * SR)
        z[i:i + n] += hard * rng.standard_normal(n).astype("f") * np.exp(-np.arange(n) / fall)
    for t, _, v in rows:
        scrape(t - rng.uniform(.03, .055), .05 * v, 70)
    t = s.at(S("stop", 5), 2.6)
    while t < rows[-1][0] + 2.4:  # it goes on turning, past where the last note should be, and there is no tine there
        scrape(t, .022 * rng.uniform(.5, 1), 40)
        t += .0415 * (1 + .12 * np.sin(2 * np.pi * 1.27 * t)) + rng.normal(0, .0015)
    y = x + z[:len(x)]
    y = np.stack([y, y], 1).astype("f")
    tin = fx(band(y, 380, 5200), bell(620, 7, 3), bell(1430, 6, 4), bell(2350, 5, 4))  # the lid buzzes with it
    y = band(.7 * y + .35 * tin + .05 * np.tanh(9 * tin), 300, 11000)
    return .12 * y + .035 * room(y, .35, .4, 4500)


def loop(name, a, z, long, seed=1, piece=.9):
    """A steady sound for as long as you like, out of a short piece of itself: overlapping bits from different places."""
    x, rng = whole(name)[round(a * SR): round(z * SR)].mean(1), np.random.default_rng(seed)
    n, h = round(piece * SR), round(piece * SR / 2)
    out, w = np.zeros(round(long * SR) + 2 * n, "f"), np.sqrt(np.hanning(n)).astype("f")
    for i in range(0, round(long * SR) + n, h):
        j = int(rng.integers(0, len(x) - n))
        out[i:i + n] += w * x[j:j + n]
    return out[: round(long * SR)] / (out.std() + 1e-9)


def engine():
    out = silence(s.N)
    (t, p), corner = road.going_by()
    long = t[-1] - t[0]
    motor = band(np.stack([loop("433866", .1, 1.9, long)] * 2, 1), 45, 900)[:, 0]
    out += street(motor * .10, t, p, near=2.6, power=1.0, hidden=corner, wet=.3)
    t, p = road.coming_back()
    long = t[-1] - t[0]
    y = street(band(np.stack([loop("433866", .1, 1.9, long, 2)] * 2, 1), 45, 900)[:, 0] * .10, t, p, near=2.6, power=1.0, wet=.3)
    when, off = np.arange(s.N) / SR, s.at(*OFF)
    y *= (10 ** (np.interp(when, [s.at(S("stop", 2), 2), s.at(S("stop", 3))], [0, -1]) / 20) * np.clip((off + .22 - when) / .25, 0, 1) ** 1.5).astype("f")[:, None]  # it idles lower while she asks
    return out + y


def tyres():
    """A real car going by in a suburb at night, dulled with snow. Its loudest moment is where the van is."""
    x = band(whole("275164").copy(), 120, 1700)
    e = np.convolve(x.mean(1) ** 2, np.ones(4800) / 4800, "same")
    peak = int(np.argmax(e)) / SR
    x = trim(x[: round((peak + 3.5) * SR)].copy(), 1.0, 2.0) / np.sqrt(e.max())
    out = silence(s.N)
    put(out, x[max(0, round((peak - road.BY) * SR)):], max(0, road.BY - peak), -28)
    y = trim(x[: round((peak + .3) * SR)].copy(), 1.0, .5)
    put(out, y, road.STOP - .5 - peak, -27)
    return out


def brake():
    out = silence(s.N)
    y = found("200974", .25, .9, peak=.24)
    put(out, y, s.at(S("stop", 2), 2) - .04, 0, -.1)
    return out + .3 * room(out, .7, .6, 3000)


def night():
    """Hardly anything: air over snow. After the engine goes off, the engine cooling."""
    x = loop("180328", 1, 11, s.N / SR, 4, 3.0)
    y = loop("180328", 1, 11, s.N / SR, 9, 3.0)
    out = band(np.stack([x, y], 1), 180, 2200) * 10 ** (-56 / 20)
    rng, t = np.random.default_rng(3), s.at(*OFF) + .55
    n = np.arange(round(.05 * SR)) / SR
    while t < s.at(s.total) + 1:
        f = rng.choice([2900, 3350, 4700])
        tick = np.exp(-n / .004) * np.sin(2 * np.pi * f * n) + .5 * np.exp(-n / .009) * np.sin(2 * np.pi * f * .47 * n)
        put(out, np.stack([tick, tick], 1).astype("f"), t, -41 + rng.normal(0, 3), .35)
        t += rng.uniform(.5, .8) * (1 + (t - s.at(*OFF)) * .16)
    return out


PLAYERS = dict(night=night, above=above, chime=chime, engine=engine, tyres=tyres, brake=brake, comb=comb)
