"""Breath in a tube: the sound of one player of a horn, a flute or a reed, for as long as the breath lasts and wherever the notes go.

Joining a recording to a recording never sounded like breath, and a horn built from smooth overtones was an organ. Here there is one tone, and it is never restarted unless a tongue restarts it. How strong each
overtone is comes from real notes on every semitone played softly, plainly and loudly (banks/tubes, made by banks/tools/blown.py), so more air is another colour and not only more level. How each overtone
trembles, and how it wakes at the start of a note, is lifted from those same notes, phase and all: that is the grain a synthesiser has not got. The breath beside the tone is two things: a halo that belongs to
the note, and air that was in the room before it.

    y = blow(TUBE, breath)      TUBE says which recordings and what stands in front of the bell; breath is what the player does, 250 times a second (blown.py draws it from words)"""
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np

from .. import BANKS, SR
from ..sound import db

HOP, RATE = 192, SR // 192
BANDS = np.geomspace(90, 16000, 25)
MIDDLE = np.sqrt(BANDS[1:] * BANDS[:-1])


@dataclass(frozen=True)
class Tube:
    made: tuple  # ((recordings, how much), ..): the colour is theirs together, in dB
    grain: str  # whose trembling it has
    colours: tuple = ((.08, -.7), (.3, 0), (.62, 1), (1., 2))  # how hard it is blown -> 0 soft, 1 plain, 2 loud
    front: tuple = ()  # ((Hz, dB), ..): what a felt, a hand or a microphone does to it
    halo: float = -34.  # dB: breath that sticks to every overtone
    air: float = -40.  # dB: breath beside it
    whisper: tuple = ((90, -30), (300, -9), (900, 0), (2200, -3), (4500, -14), (9000, -34), (16000, -60))  # what that breath sounds like
    much: float = 1.3  # how much of the real trembling
    rises: float = 30.  # dB for ten times as hard
    heard: float = 0.  # 0-1: how far notes are matched by how loud an ear finds them and not by their power. A low note of the same power is hardly there, a high one pierces
    still: float = 0.  # 0-1: how much of the recorded player's own vibrato is taken out of the trembling, where they had one, so that the only one is this player's
    stirs: float = 0.  # dB an octave its colour leans about, a few times a second: lips are never still, and brass recorded for a sample library is
    lap: int = 7  # moments, of 4 ms, either side of a change of note while the one gives way to the other. A finger takes 10 ms
    turns: float = 0.  # dB an octave the colour drifts by inside a held note, slowly, by itself and not with how loud it is
    wide: int = 0  # semitones either side whose colours are mixed into a note's: a good player hides the seams a reed has between its registers


@dataclass
class Breath:
    """A value every 4 ms."""
    pitch: np.ndarray  # midi, unbroken
    wind: np.ndarray  # 0-1.1
    shut: np.ndarray  # dB the tongue or the lips take away
    air: np.ndarray  # how much breath is heard beside the note, 1 the usual, whether or not there is a note
    starts: list = field(default_factory=list)  # [(moment, how sudden 0-1)]: where a tongue lets go and the tube has to wake
    turns: list = field(default_factory=list)  # [moment]: where the fingers move and the air doesn't stop


def shaking(x):
    """The part of it that goes up and down 3.5 to 7.5 times a second: somebody's vibrato. x [moments, ..]."""
    n = len(x)
    f = np.fft.rfftfreq(3 * n - 2, 1 / RATE)
    keep = np.clip((f - 2.8) / .8, 0, 1) * np.clip((8.5 - f) / 1.2, 0, 1)
    return np.fft.irfft(np.fft.rfft(np.pad(x, ((n - 1, n - 1), (0, 0)), "reflect"), axis=0) * keep[:, None], 3 * n - 2, axis=0)[n - 1: 2 * n - 1].astype("f4")


@lru_cache(None)
def notes(name, still=0.):
    """The rows of one set: what each note is like in the middle, and everything it did."""
    z = np.load(BANKS / "tubes" / f"{name}.npz")
    at, c = z["at"], z["c"].astype("f4")
    c = c[..., 0] + 1j * c[..., 1]
    rows = []
    for i, (a, b) in enumerate(zip(at, at[1:])):
        full, ends = int(z["full"][i]), int(z["ends"][i])
        s0 = full + min(60, (ends - full) // 5)
        s1 = max(s0 + 30, ends - min(60, (ends - full) // 5))
        mean = np.sqrt((np.abs(c[a + s0: a + s1]) ** 2).mean(0)) + 1e-7
        whole = np.sqrt((mean ** 2).sum())
        loud = np.sqrt((np.abs(c[a:b]) ** 2).sum(1)) / whole
        k = np.hanning(63) / np.hanning(63).sum()
        slow = np.convolve(np.pad(np.where(np.arange(b - a) < full, np.maximum(loud, loud[full]), loud), 31, "edge"), k, "valid")
        c[a:b] /= np.maximum(slow, .1)[:, None]  # how loud it is is the player's business; how it flickers is the note's
        cents = z["cents"][a:b].astype("f4")
        if still:
            size = np.abs(c[a:b]) + 1e-4
            c[a:b] *= np.exp(-still * shaking(np.log(size)))
            cents = cents - still * shaking(np.clip(cents, -90, 60)[:, None])[:, 0]
        rows.append(dict(woken=int(np.argmax(loud > .6)), midi=int(z["midi"][i]), loud=int(z["loud"][i]), level=float(z["level"][i]), begins=int(z["begins"][i]), steady=(s0, s1), c=c[a:b], mean=mean, colour=20 * np.log10(mean / whole),
                         cents=cents, air=z["air"][a:b].astype("f4")))
    return rows


@lru_cache(None)
def table(name, wide=0):
    """(lowest note, dB [soft plain loud, note, overtone]), each row's power adding up to one, evened a little between neighbours."""
    rows = notes(name)
    lo, hi, K = min(r["midi"] for r in rows), max(r["midi"] for r in rows), max(len(r["mean"]) for r in rows)
    out = np.full((3, hi - lo + 1, K), np.nan)
    for r in rows:
        c = np.maximum(r["colour"], -90)
        c[440 * 2 ** ((r["midi"] - 69) / 12) * np.arange(1, len(c) + 1) > 15000] = -90
        out[r["loud"], r["midi"] - lo, : len(c)] = c
    for d in range(3):
        have = np.flatnonzero(~np.isnan(out[d, :, 0]))
        if len(have):
            for k in range(K):
                out[d, :, k] = np.interp(np.arange(hi - lo + 1), have, out[d, have, k])
    for d in (1, 0, 2):
        if np.isnan(out[d]).all():
            out[d] = out[1] if not np.isnan(out[1]).all() else out[2] - 3 * np.log2(np.arange(1, K + 1))
    pad = np.pad(out, ((0, 0), (2, 2), (0, 0)), "edge")
    out = np.einsum("j,djmk->dmk", np.array([.12, .22, .32, .22, .12]), np.stack([pad[:, i: i + hi - lo + 1] for i in range(5)], 1))
    if wide:
        k = np.hanning(2 * wide + 3)[1:-1]
        pad = np.pad(out, ((0, 0), (wide, wide), (0, 0)), "edge")
        out = sum(w * pad[:, i: i + hi - lo + 1] for i, w in enumerate(k / k.sum()))
    return lo, out - 10 * np.log10((10 ** (out / 10)).sum(-1, keepdims=True))


def ear(hz):
    """dB: what an ear makes of each Hz at the loudness of a voice in a room (A weighting)."""
    q = np.asarray(hz, float) ** 2
    return 20 * np.log10(12194 ** 2 * q ** 2 / ((q + 20.6 ** 2) * np.sqrt((q + 107.7 ** 2) * (q + 737.9 ** 2)) * (q + 12194 ** 2)) + 1e-9) + 2


def colour(tube, pitch, wind, parts):
    """dB of each overtone at each moment."""
    c = np.interp(wind, *np.array(tube.colours).T)
    f = 440 * 2 ** ((pitch - 69) / 12)
    out, whole = np.zeros((len(pitch), parts)), sum(w for _, w in tube.made)
    for name, w in tube.made:
        lo, t = table(name, tube.wide)
        K = min(parts, t.shape[2])
        m = np.clip(pitch - lo, 0, t.shape[1] - 1.001)
        i, d = m.astype(int), np.clip(c, 0, 1.999).astype(int)
        u, v = (m - i)[:, None], np.clip(c, 0, 2)[:, None] - d[:, None]
        at = lambda dd: t[dd, i, :K] * (1 - u) + t[dd, i + 1, :K] * u
        got = at(d) * (1 - v) + at(d + 1) * v
        softer = np.minimum(c, 0)[:, None] * np.clip(at(np.ones(len(d), int)) - at(np.zeros(len(d), int)), 0, 16)  # quieter than anybody played: further the same way
        got = np.concatenate([got + softer, np.full((len(pitch), parts - K), -110.)], 1)
        out += w / whole * got
    out -= 10 * np.log10((10 ** (out / 10)).sum(1, keepdims=True))
    hz = f[:, None] * np.arange(1, parts + 1)
    if tube.front:
        x, y = np.array(tube.front, float).T
        out += np.interp(np.log2(hz), np.log2(x), y)
    out -= .22 * np.clip(pitch - 72, 0, 14)[:, None] * np.log2(np.arange(1, parts + 1))  # and rounder
    out = np.where(hz > 15000, -120, out)
    if tube.heard:
        loud = 10 * np.log10((10 ** ((out + ear(hz)) / 10)).sum(1, keepdims=True)) + 5
        out -= tube.heard * np.clip(loud, -14, 6)
    return out


def wander(rng, shape, moments):
    k = np.hanning(int(moments) + 3)[1:-1]
    x = rng.normal(size=(shape[0] + len(k) - 1, *shape[1:]))
    k = k / np.sqrt((k ** 2).sum())
    return np.apply_along_axis(lambda c: np.convolve(c, k, "valid"), 0, x)


class Grain:
    """The trembling of real notes near this one, moved about in so that it never comes round, and the start of one where a tongue asks for it."""

    def __init__(self, name, parts, rng, still=0.):
        self.rows, self.parts, self.rng, self.last = notes(name, still), parts, rng, None

    def pick(self, midi, loud, begin=False):
        far = [abs(r["midi"] - midi) + 2.5 * abs(r["loud"] - loud) + self.rng.uniform(0, 2.5) + 6 * (r is self.last) for r in self.rows]
        self.last = self.rows[int(np.argmin(far))]
        return self.last

    def cut(self, row, a, n):
        c = row["c"][a: a + n] / row["mean"]
        K = c.shape[1]
        c = c[:, : self.parts] if K >= self.parts else np.concatenate([c, c[:, [int(j) for j in self.rng.integers(K // 2, K, self.parts - K)]]], 1)
        return c, row["cents"][a: a + n], row["air"][a: a + n]

    def go(self, midi, loud, n, wake=None):
        """n moments of (each overtone against its own middle, cents, air in dB). wake: how sudden, if it is a beginning."""
        C, P, A = np.zeros((n, self.parts), "complex64"), np.zeros(n), np.zeros((n, 24))
        have, lap = 0, 22
        while have < n:
            row = self.pick(midi, loud)
            s0, s1 = row["steady"]
            if have == 0 and wake is not None:
                a = max(0, row["begins"] - 6, row["woken"] - int(26 - 14 * wake))  # softly blown notes take a third of a second to wake, and nobody waits for them in a sentence
                long = min(n, s1 - a)
            else:
                long = min(n - have + (lap if have else 0), s1 - s0, int(self.rng.uniform(150, 420)))
                a = s0 + int(self.rng.integers(0, max(1, s1 - s0 - long)))
            c, p, air = self.cut(row, a, long)
            if have == 0:
                C[:long], P[:long], A[:long] = c, p, air
                have = long
                continue
            q = min(lap, have, long)
            w = np.linspace(0, 1, q)[:, None]
            C[have - q: have] = C[have - q: have] * (1 - w) + c[:q] * w
            P[have - q: have] = P[have - q: have] * (1 - w[:, 0]) + p[:q] * w[:, 0]
            A[have - q: have] = A[have - q: have] * (1 - w) + air[:q] * w
            m = min(n - have, long - q)
            C[have: have + m], P[have: have + m], A[have: have + m] = c[q: q + m], p[q: q + m], air[q: q + m]
            have += max(1, m)
        return C, P, A


def noise(rng, gains):
    """Hiss with this many dB in each band at each moment. gains [moments, 24]."""
    n, size = len(gains), 4 * HOP
    f = np.fft.rfftfreq(size, 1 / SR)
    pos = np.interp(np.log2(np.maximum(f, 60)), np.log2(MIDDLE), np.arange(24))
    i = np.minimum(pos.astype(int), 22)
    u = pos - i
    wide = np.diff(BANDS)
    flat = gains - 10 * np.log10(wide)  # a band's power shared out over its width
    g = db(np.clip(flat[:, i] * (1 - u) + flat[:, i + 1] * u, -160, 40)).astype("f4")
    z = (rng.normal(size=g.shape) + 1j * rng.normal(size=g.shape)).astype("complex64") * g
    x = np.fft.irfft(z, size, axis=1).astype("f4") * np.sqrt(np.hanning(size + 1)[:-1]).astype("f4")
    out = np.zeros(n * HOP + size, "f4")
    for j in range(4):
        rows = x[j::4].reshape(-1)
        out[j * HOP: j * HOP + len(rows)] += rows
    return out[size // 2: size // 2 + n * HOP] * np.float32(np.sqrt(size * SR / 8))


def blow(tube, b, seed=0, parts=44):
    """One player, one channel, len(b.pitch) * HOP samples; about -20 dB when it is blown as hard as it goes."""
    rng, n = np.random.default_rng(seed), len(b.pitch)
    low = 440 * 2 ** ((b.pitch.min() - 69) / 12)
    parts = min(parts, int(15000 / low) + 1)
    grain, loud = Grain(tube.grain, parts, rng, tube.still), np.interp(b.wind, *np.array(tube.colours).T)
    C, cents, hiss = np.ones((n, parts), "complex64"), np.zeros(n), np.full((n, 24), -60.)
    marks = sorted([(max(0, int(a)), how) for a, how in b.starts] + [(int(a), None) for a in b.turns] + [(0, 0)] * (not b.starts), key=lambda r: r[0])
    for j, (a, how) in enumerate(marks):
        z = marks[j + 1][0] if j + 1 < len(marks) else n
        lap = 0 if how is not None or not j else tube.lap
        a = max(0, a - lap)
        if z - a < 3:
            continue
        mid = slice(a, min(n, z))
        c, p, h = grain.go(float(np.median(b.pitch[mid])), float(np.clip(np.max(loud[mid]), 0, 2)), z - a, how)
        if lap:
            w = np.linspace(0, 1, 2 * lap)[: z - a, None]
            m = len(w)
            was, turned = C[a - 1], C[a - 1] * (1 - w) + c[:m] * w
            c[:m] = turned / (np.abs(turned) + 1e-6) * (np.abs(was) * (1 - w) + np.abs(c[:m]) * w)  # how strong and which way, each by itself: mixed as they are, two notes cancel half way over and every slur has a hole in it
            p[:m] = cents[a - 1] * (1 - w[:, 0]) + p[:m] * w[:, 0]
            h[:m] = hiss[a - 1] * (1 - w) + h[:m] * w
        C[a:z], cents[a:z], hiss[a:z] = c, p, h
    size, high = np.abs(C) + 1e-9, np.clip(b.pitch - 71, 0, 14)[:, None]  # high up a tube is so steady that it sounds like a machine
    C = C / size * np.minimum(np.where(size > 1, size ** (tube.much + .06 * high), size), 1.9)
    pitch = b.pitch + np.clip(cents, -90, 60) / 100
    level = tube.rises * np.log10(np.maximum(b.wind, 1e-3)) - b.shut
    C = C + db(tube.halo + .35 * high) * b.air[:, None] * (wander(rng, (n, parts), 3) + 1j * wander(rng, (n, parts), 3)) / np.sqrt(2)
    amp = (C * db(colour(tube, b.pitch, b.wind * db(-.45 * b.shut), parts) + level[:, None] - 20)).astype("complex64")
    if tube.stirs:
        amp *= db(tube.stirs * wander(rng, (n, 1), .22 * RATE) * np.minimum(np.log2(np.arange(1, parts + 1)), 3.5) + .5 * tube.stirs * wander(rng, (n, parts), .15 * RATE) * (np.arange(parts) > 0)).astype("f4")
    if tube.turns:
        amp *= db(tube.turns * wander(rng, (n, 1), .7 * RATE) * (np.minimum(np.log2(np.arange(1, parts + 1)), 3.5) - .6)).astype("f4")
    f = 440 * 2 ** ((pitch - 69) / 12)
    m = n * HOP
    t, grid = np.arange(m), np.arange(n) * HOP
    turn = np.exp(1j * (2 * np.pi * np.cumsum(np.interp(t, grid, f)) / SR)).astype("complex64")
    out, q = np.zeros(m, "f4"), np.ones(m, "complex64")
    w = ((t % HOP) / HOP).astype("f4")
    i = t // HOP
    i1 = np.minimum(i + 1, n - 1)
    for k in range(parts):
        q *= turn
        a = amp[:, k]
        out += ((a[i] * (1 - w) + a[i1] * w) * q).real * np.float32(np.sqrt(2))
    x, y = np.array(tube.whisper, float).T
    own = np.interp(np.log2(MIDDLE), np.log2(x), y)
    beside = own[None] - 10 * np.log10((10 ** (own / 10)).sum()) + tube.air - 20 + 20 * np.log10(np.maximum(b.air, 1e-4))[:, None]
    front = np.interp(np.log2(MIDDLE), *(lambda r: (np.log2(r[0]), r[1]))(np.array(tube.front or ((100, 0), (200, 0)), float).T))
    real = np.minimum(hiss, -24) + level[:, None] - 20 + front  # what was left when the overtones were taken out of the real note
    return out + noise(rng, 10 * np.log10(10 ** (beside / 10) + 10 ** (real / 10)))
