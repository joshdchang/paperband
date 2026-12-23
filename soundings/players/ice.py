"""A frozen lake as a band. Everything here is one piece of physics: a crack makes every pitch at once, and a sheet of ice carries the high ones faster than the low ones, so what
started as a snap arrives as a fall. How long the fall is says how far away it was. A few metres is a drum, a hundred is a tom, a kilometre is something that makes you stand still.

through   any sound sent through so many metres of ice. The rest is made with it
crack     one crack, heard from a distance, that may land on a note and ring there
rift      a crack that goes right past you: splinters, then weight, then the shore
run       a crack running the whole width of the lake, past you, and coming back off the far shore
drums     a drum machine made of cracks: kick snare tom tick split
voice     a held note: hundreds of tiny cracks a second, which is what a groan is, each of them falling. Far away it is dull and slow to speak, close it is glass

Bending waves in a floating plate: speed goes with the square root of the frequency and of the thickness, up to what ice allows at all (Romeyn et al., The Cryosphere 15, 2021)."""
from functools import lru_cache

import numpy as np
from scipy.signal import fftconvolve, lfilter

from .. import SR, ledger
from ..sound import band, trim

SLOPE = 958.0  # sqrt(E / 12 rho (1 - nu^2)) of lake ice, m/s: phase speed = sqrt(SLOPE * thickness * omega)
TOP = 1700.0   # nothing on the surface goes faster than this, m/s


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def late(f, metres, thick):
    """Seconds until each frequency gets here."""
    f = np.maximum(f, 8.0)
    w = 2 * np.pi * f
    a, b = 1 / (SLOPE * thick * w), 1 / TOP ** 2
    return metres * (.5 * a + b) / np.sqrt(a + b)


def _turn(f, metres, thick):
    """The same as a phase."""
    w = 2 * np.pi * np.maximum(f, 1e-3)
    return w * metres * np.sqrt(1 / (SLOPE * thick * w) + 1 / TOP ** 2)


def through(x, metres, thick=.25, lands=None, ring=0., floor=38., loss=1., keep=2.5):
    """x (mono) after so many metres of ice. lands: a midi note under which nothing comes through, so the fall ends there; ring: how long it stays there, seconds."""
    n = int(2 ** np.ceil(np.log2(len(x) + (keep + late(np.array([floor]), metres, thick)[0]) * SR)))
    f = np.fft.rfftfreq(n, 1 / SR)
    first = late(np.array([9000.]), metres, thick)[0]
    H = np.exp(-1j * (_turn(f, metres, thick) - 2 * np.pi * f * first)) * np.exp(-loss * metres * f / 4.5e6)
    low = floor if lands is None else hz(lands) * .86
    H *= 1 / np.sqrt(1 + (low / np.maximum(f, 1)) ** 10)
    if lands is not None and ring:
        for k, g in ((1, 1.), (2, .3), (3, .1)):
            c, wide = hz(lands) * k, 2.2 / (ring / k ** .6)
            H *= 1 + 7 * g / (1 + 1j * (f - c) / wide)
    return np.fft.irfft(np.fft.rfft(x, n) * H, n)


def snap(rng, long=.02, many=9, body=.5):
    """What the ice does where it breaks: not one click but a handful, unevenly, the first the hardest. Falls like 1/f, so there is weight in it."""
    n, lead = round((long + .12) * SR), round(.004 * SR)
    x = np.zeros(n)
    at = np.r_[0, np.sort(rng.uniform(0, long, many - 1))]
    for j, t in enumerate(at):
        x[lead + int(t * SR)] += (1 if j == 0 else rng.uniform(.1, .55) * np.exp(-1.5 * t / long)) * rng.choice([1, -1, 1])
    f = np.fft.rfftfreq(n, 1 / SR)
    y = np.fft.irfft(np.fft.rfft(x) * (60 / np.maximum(f, 60)) ** body, n)
    return y[: round((long + .05) * SR)] * np.minimum(1, np.arange(round((long + .05) * SR)) / lead)  # nothing before the break, and nothing wrapped round from the end


def crack(metres, note=None, seed=0, thick=.25, ring=.25, long=.02, body=.5, wide=.5, loss=1., keep=2.5, real=None, many=9, press=0.):
    """Stereo: the two ears stand a little apart on the ice, so each hears its own fall. many: how many breaks there are in it; press: how hard it is leaned on afterwards, which brings up what comes behind the snap. real: a recorded crack (mono) to break it with, instead of made ones."""
    rng = np.random.default_rng(seed)
    x = snap(rng, long, many, body) if real is None else real
    ears = [through(x, metres * (1 + wide * e * .06), thick * (1 + .02 * e), note, ring, loss=loss, keep=keep) for e in (-1, 1)]
    n = min(map(len, ears))
    y = np.stack([e[:n] for e in ears], 1)
    if press:
        y = np.tanh(y / np.abs(y).max() * (1 + press))
    last = np.flatnonzero(np.abs(y).max(1) > 1e-4 * np.abs(y).max())[-1]
    y = y[: last + 1]
    return trim((y / np.abs(y).max()).astype("f"), .0005, .02)


def run(seed=0, seconds=1.5, width=900., near=22., thick=.35, shore=1500., echo=-9, bits=90, note=None, ring=.6, real=None, keep=5.):
    """It starts a long way to the left, runs past your feet and away to the right, and the far shore gives it back. Every few metres is its own snap."""
    rng = np.random.default_rng(seed)
    n = int((seconds + keep) * SR)
    n = int(2 ** np.ceil(np.log2(n)))
    whole = n // 2 + 1
    f = np.fft.rfftfreq(n, 1 / SR)
    f = f[f < 11000]  # ice eats the rest long before it gets here
    out = np.zeros((2, len(f)), complex)
    place = np.sort(rng.uniform(-1, 1, bits))
    when = (place + 1) / 2 * seconds
    size = rng.lognormal(0, .7, bits)
    tilt = (60 / np.maximum(f, 60)) ** .55
    low = 34. if note is None else hz(note) * .86
    tilt = tilt / np.sqrt(1 + (low / np.maximum(f, 1)) ** 10)
    if note is not None:
        tilt = tilt * (1 + 5 / (1 + 1j * (f - hz(note)) / (2.2 / ring)))
    for p, t, a in zip(place, when, size):
        far = np.hypot(p * width / 2, near)
        src = tilt
        if real is not None:
            k = rng.integers(0, max(1, len(real) - 2000))
            src = tilt * (.45 + .55 * np.fft.rfft(real[k:k + 2000] * np.hanning(2000), n)[: len(f)] / 6)
        for back in (0, 1):
            d = far if not back else shore + p * 120
            gain = a / np.sqrt(d / near) if not back else a * 10 ** (echo / 20) / 4
            pan = np.clip(p * 1.15, -1, 1) * (1 if not back else -.6)
            H = src * np.exp(-1j * (_turn(f, d, thick) + 2 * np.pi * f * t)) * np.exp(-d * f / (4.5e6 if not back else 2.2e6))
            for e, s in enumerate((-1, 1)):
                out[e] += gain * np.sqrt(max(0, 1 + s * pan) / 2) * H * np.exp(-1j * 2 * np.pi * f * .0005 * max(0, -s * pan))
    y = np.fft.irfft(np.pad(out, ((0, 0), (0, whole - len(f)))), n).T
    return trim((y / np.abs(y).max()).astype("f"), .001, .5)


# the drum machine: metres away, the note it lands on, how long it rings there, how spread the snap is, how much weight, how thick
KIT = dict(kick=dict(metres=11, note=31, ring=.34, long=.002, body=.75, thick=.3, wide=.0),
           snare=dict(metres=20, note=55, ring=.14, long=.09, body=.75, thick=.14, wide=.9, many=80, press=2.2),
           tom=dict(metres=95, note=50, ring=.2, long=.008, body=.62, thick=.3, wide=.6),
           split=dict(metres=7, note=67, ring=.05, long=.07, body=.15, thick=.1, wide=1.5, many=30, press=3.),
           tick=dict(metres=2.5, note=96, ring=.01, long=.003, body=-.3, thick=.05, wide=1.))


@lru_cache(None)
def _hit(what, take, note, metres):
    how = dict(KIT[what])
    if note is not None:
        how["note"] = note
    if metres is not None:
        how["metres"] = metres
    return crack(seed=1000 * take + len(what), keep=1.2, **how)


_MADE = {}


def _real(what, k, metres, own):
    d = KIT[what]["metres"] if metres is None else metres
    if (key := (what, k, d, id(own))) not in _MADE:
        _MADE[key] = crack(d, press=KIT[what].get("press", 0) * .5, thick=KIT[what]["thick"], wide=KIT[what]["wide"], real=own[k], keep=1.0)
    return _MADE[key]


def drums(score, events, seed=1, takes=5, real=None):
    """events: [(seconds, what, how hard 0-1, note or None, metres or None, pan)]. No two in a row are the same crack. Comes back one stem to a drum.
    real: {what: ([recorded cracks, mono], how much of them)}, broken in the same place and sent through the same ice, so there is a real thing in the hit."""
    rng, last = np.random.default_rng(seed), {}
    out = {}
    for t, what, v, note, metres, pan in sorted(events, key=lambda e: e[0]):
        k = int(rng.choice([q for q in range(takes) if q != last.get(what)]))
        last[what] = k
        y = _hit(what, k, note, metres)
        if real and what in real:
            own, much = real[what]
            z = _real(what, k % len(own), metres, own)
            m = max(len(y), len(z))
            y = np.pad(y, ((0, m - len(y)), (0, 0))) + much * np.pad(z, ((0, m - len(z)), (0, 0)))
        y = y * v ** 1.3
        y = y * np.sqrt([1 - pan, 1 + pan]).astype("f")
        dst = out.setdefault(what, np.zeros((score.N, 2), "f"))
        a = round(max(0, t) * SR)
        dst[a:a + len(y)] += y[: max(0, score.N - a)]
    return out


def voice(score, notes, metres=25., thick=.2, top=7000, tilt=1.0, dull=1800., seed=0, attack=.004, fade=.09, sink=.6, drift=.0012, wide=.35, drive=0., quiver=(0., 5.2), who="ice", odd=1.):
    """Held notes. notes: [(seconds, midi, long, how hard 0-1[, metres])]. A groan is cracks coming so fast they make a pitch, so each note is a row of overtones, and each overtone gets here when the ice lets it: the high ones first.
    metres is what the brightness knob is on a synthesizer. tilt, dull: how fast the overtones fall away. sink: how much of the top dies while it is held. quiver: (semitones, times a second), late in the note. odd: how loud the even overtones are."""
    rng = np.random.default_rng(seed)
    out = np.zeros((score.N, 2), "f")
    for t, midi, long, v, *far in notes:
        ledger.note(who, t, midi, long)
        d = far[0] if far else metres
        f0 = hz(midi)
        m = round((long + fade * 3) * SR)
        u = np.arange(m) / SR
        k = np.arange(1, max(2, int(min(top, 16000) / f0)) + 1)
        amp = k ** -tilt / np.sqrt(1 + (k * f0 / (dull * (.45 + .8 * v))) ** 2) * np.where(k % 2, 1, odd)
        come = late(k * f0, d, thick) - late(np.array([top]), d, thick)[0]
        gate = np.clip((long + fade - u) / fade, 0, 1) ** 1.6
        shake = quiver[0] * np.clip((u - .35) / .5, 0, 1) * np.sin(2 * np.pi * quiver[1] * u + rng.uniform(0, 6))
        slow = np.interp(u, np.arange(0, long + fade * 3 + .4, .3), np.cumsum(rng.normal(0, drift / 3, len(np.arange(0, long + fade * 3 + .4, .3)))))
        for e in (0, 1):
            y = np.zeros(m)
            turn = 2 * np.pi * np.cumsum(f0 * (1 + slow + (e - .5) * 2 * drift * wide * 2) * 2 ** (shake / 12)) / SR
            for q, a, c in zip(k, amp, come):
                on = 1 / (1 + np.exp(-np.clip((u - c - attack * 2) / (attack * (.5 + .5 / q ** .5)), -40, 40)))
                y += a * on * np.exp(-u * sink * (q - 1) ** .7 * .5) * np.sin(q * turn + (e * rng.uniform(0, 1.2) if q > 1 else 0) - q * 2 * np.pi * f0 * 0)
            y *= gate * v ** 1.2 / np.sqrt((amp ** 2).sum())
            if drive:
                y = np.tanh(y * (1 + drive)) / np.tanh(1 + drive)
            a = round(max(0, t) * SR)
            out[a:a + m, e] += y[: max(0, score.N - a)].astype("f")
    return band(out, 24, 15000)


def rift(grains, seed=0, seconds=1.2, width=500., near=14., deep=1., after=2.4, shore=.95, way=1):
    """A crack that goes past you, close: no fall in it to speak of, because the fall needs distance and a clean one is a ray gun in a film (a listener's word, about run()). Splinters of real ice, hundreds, thick where it is
    nearest; under them the whole sheet dropping, felt more than heard; then the shore gives the low half back. grains: recorded cracks, mono. way: 1 left to right, -1 back."""
    rng = np.random.default_rng(seed)
    n = round((seconds + after + shore) * SR)
    out = np.zeros((n, 2), "f")
    middle = .46 * seconds
    whens = np.sort(np.concatenate([rng.uniform(0, seconds, 60), rng.normal(middle, seconds * .13, 110).clip(0, seconds)]))
    for i, t in enumerate(whens):
        g = grains[int(rng.integers(len(grains)))]
        k = 2 ** rng.uniform(-1.3, .25)  # big pieces are low
        a = int(rng.integers(0, max(1, len(g) // 3)))
        m = min(int(rng.uniform(.02, .16) * SR), int((len(g) - a - 2) / k))
        if m < 200:
            continue
        y = np.interp(a + np.arange(m) * k, np.arange(len(g)), g) * np.minimum(1, np.arange(m) / 24) * (1 - np.arange(m) / m) ** 1.5
        x = way * (t / seconds - .46) * width
        far = np.hypot(x, near)
        dull = min(1., 60. / far) ** .5
        y = lfilter([dull], [1, dull - 1], y)
        v = (near / far) ** .55 * rng.lognormal(0, .55)
        pan = np.clip(x / 90, -.95, .95)
        j = round(t * SR)
        out[j:j + m] += (v * y[:, None] * np.sqrt([1 - pan, 1 + pan])).astype("f")[: n - j]
    u = np.arange(n) / SR - middle
    rumble = band(np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1).astype("f"), 28, 120)
    rumble *= (np.clip(u / .05 + 1, 0, 1) * np.exp(-np.maximum(u, 0) / .55))[:, None].astype("f") * (u > -.05)[:, None]
    drop = np.sin(2 * np.pi * np.cumsum(34 + 30 * np.exp(-np.maximum(u, 0) / .09)) / SR) * np.clip(u / .012, 0, 1) * np.exp(-np.maximum(u, 0) / .5)
    out = np.tanh(out / np.abs(out).max() * 3.2) * .62
    low = rumble / np.abs(rumble).max() * .5 + .55 * drop[:, None]
    out = out + deep * low.astype("f")
    back = band(out[:, ::-1], 40, 700)
    j = round(shore * SR)
    ring_ = rng.standard_normal((round(1.3 * SR), 2)) * np.exp(-np.arange(round(1.3 * SR)) / SR / .34)[:, None]
    ring_[0] = 0
    wet = np.stack([fftconvolve(back[:, c], ring_[:, c])[: n - j] for c in (0, 1)], 1)
    out[j:] += (.3 * wet / np.abs(wet).max()).astype("f")
    return trim((out / np.abs(out).max()).astype("f"), .001, .6)
