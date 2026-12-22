"""Causal experiments: each changes one property of our render toward real.

Edits are exact source replacements on a private copy of tools/ice/maple_voice
(see render.patched_voice); random draws are kept (multiplied by 0, not removed)
so every other note keeps the same random sequence as the base render.
"""

import numpy as np
from .render import variant, ROOT


@variant
def dry(ctx):
    """No early reflections or room from the sketch chain."""
    ctx["wet"] = 0.0
    return ctx


@variant
def soft_attack(ctx):
    """Bright attack families cut to 30%: the longitudinal 'strike' modes and pick contact noise."""
    ctx["edits"] = [
        ("strike[:, 1] *= 0.94 * (0.47 + v**2 * (1.85 if e.down else 1.12))",
         "strike[:, 1] *= 0.3 * 0.94 * (0.47 + v**2 * (1.85 if e.down else 1.12))"),
        ("0.48 if e.legato else 1.29 + 1.17 * min(1.0, e.force) ** 2,",
         "0.3 * (0.48 if e.legato else 1.29 + 1.17 * min(1.0, e.force) ** 2),"),
    ]
    return ctx


@variant
def no_strike(ctx):
    """Only the longitudinal 'strike' mode family removed (contact noise kept)."""
    ctx["edits"] = [("strike[:, 1] *= 0.94 * (0.47", "strike[:, 1] *= 0 * 0.94 * (0.47")]
    return ctx


@variant
def no_contact(ctx):
    """Only the pick contact noise removed (strike modes kept)."""
    ctx["edits"] = [("0.48 if e.legato else 1.29 + 1.17 * min(1.0, e.force) ** 2,",
                     "0 * (0.48 if e.legato else 1.29 + 1.17 * min(1.0, e.force) ** 2),")]
    return ctx


@variant
def no_glide(ctx):
    """No pitch glide at the attack (tension-modulation bend set to zero)."""
    ctx["edits"] = [
        ("+ v * rng.uniform(11, 29) * np.exp(-t / 0.035)", "+ 0 * v * rng.uniform(11, 29) * np.exp(-t / 0.035)"),
        ("+ v * 3.3 * np.exp(-t / 0.14)", "+ 0 * v * 3.3 * np.exp(-t / 0.14)"),
    ]
    return ctx


@variant
def no_wobble(ctx):
    """No slow pitch wobble (the 3.6 Hz sine of 1-4 cents on every note)."""
    ctx["edits"] = [("* rng.uniform(1.1, 3.7)\n        * np.sin(t * 22.43", "* 0 * rng.uniform(1.1, 3.7)\n        * np.sin(t * 22.43")]
    return ctx


@variant
def steady_pitch(ctx):
    """Neither glide nor wobble: pitch fixed after the attack's static offset."""
    ctx["edits"] = no_glide(dict(ctx))["edits"] + no_wobble(dict(ctx))["edits"]
    return ctx


@variant
def no_split(ctx):
    """No second polarisation (the detuned, slower-decaying copy that makes beating)."""
    ctx["edits"] = [("split[:, 1] *= rng.uniform(0.19, 0.45, len(split))", "split[:, 1] *= 0 * rng.uniform(0.19, 0.45, len(split))")]
    return ctx


@variant
def bright_var(ctx):
    """Each note gets its own spectral tilt (sd 3 dB per octave around 1 kHz), as a hand varies."""
    ctx["edits"] = [("    lv += rng.normal(0, 0.91, r)\n",
                     "    lv += rng.normal(0, 0.91, r)\n"
                     "    lv += np.random.default_rng(int(e.start * 1e5) + 7 * s).normal(0, 3.0) * np.log2(np.maximum(f, 250) / 1000)\n")]
    return ctx


@variant
def fast_release(ctx):
    """Notes stop in 15 ms at their annotated end instead of a 70 ms fade."""
    from dataclasses import replace
    ctx["plucks"] = lambda ps: [replace(p, release=min(p.release, 0.015)) for p in ps]
    return ctx


@variant
def exact_pitch(ctx):
    """The real take's measured mean pitch per note instead of equal temperament."""
    ctx["exact_pitch"] = True
    return ctx


@variant
def quantised(ctx):
    """Damage to ours: onsets snapped to a 1/16 grid at 100 BPM (150 ms)."""
    ctx["quantise_time"] = 0.15
    return ctx


def _eq(gains_file):
    """Linear-phase FIR that applies per-band gains (dB) measured by tools.ears.diag."""
    from scipy import signal
    BANDS = np.geomspace(63, 16000, 25)  # as tools.ears.diag.BANDS
    g = np.load(ROOT / "lab" / "ears" / gains_file)
    cen = np.sqrt(BANDS[:-1] * BANDS[1:])
    f = np.r_[0, cen, 24000]
    gd = np.r_[g[0], g, g[-1]]
    taps = signal.firwin2(4095, f / 24000, 10 ** (gd / 20))

    def post(y):
        return signal.fftconvolve(y, taps[:, None], axes=0)[2047 : 2047 + len(y)]

    return post


@variant
def eq_real(ctx):
    """Static EQ that moves our long-term spectrum onto the real takes' (median over takes)."""
    ctx["post"] = _eq("ltas-real-minus-ours.npy")
    return ctx


@variant
def sharp_attack(ctx):
    """No nail-brush hiss leading into each stroke, and a 0.5 ms fade-in instead of up to 7 ms."""
    ctx["edits"] = [
        ("add1(air, e.start - len(hiss) / SR * 0.51, hiss, 0.0042)", "add1(air, e.start - len(hiss) / SR * 0.51, hiss, 0.0)"),
        ("edge_env(y, tip * (0.0071 if s < 2 else 0.0027 if s < 4 else 0.00131), e.release)", "edge_env(y, 0.0005, e.release)"),
    ]
    return ctx


@variant
def no_brush(ctx):
    """Only the nail-brush hiss before each stroke removed."""
    ctx["edits"] = sharp_attack(dict(ctx))["edits"][:1]
    return ctx


@variant
def hf_decay(ctx):
    """Partials above 1 kHz decay faster (x1.5 at 4.7 kHz), as measured on isolated real notes."""
    ctx["edits"] = [("decay *= np.interp(f, [300, 1000, 4700, 10200], [1.0, 1.02, 0.97, 1.12])",
                     "decay *= np.interp(f, [300, 1000, 4700, 10200], [1.0, 1.15, 1.5, 1.7])")]
    return ctx


@variant
def half_split(ctx):
    """Second polarisation at half its level (beating measured 2x real)."""
    ctx["edits"] = [("split[:, 1] *= rng.uniform(0.19, 0.45, len(split))", "split[:, 1] *= 0.5 * rng.uniform(0.19, 0.45, len(split))")]
    return ctx


def _room_tone(y, below=31.0, seed=3):
    """Add a steady noise floor `below` dB under the take's loud level, pink above 100 Hz."""
    from scipy import signal
    rng = np.random.default_rng(seed)
    n = len(y)
    w = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / 48000)
    w[1:] /= np.sqrt(np.maximum(f[1:], 100))
    z = np.fft.irfft(w, n)
    z /= z.std()
    m = y.mean(1)
    e = np.sqrt(signal.fftconvolve(m**2, np.ones(2400) / 2400, "same").clip(1e-14))
    lev = np.percentile(e, 95) * 10 ** (-below / 20)
    return y + (lev * z)[:, None].astype("f")


@variant
def room_tone(ctx):
    """A real room's steady noise floor (31 dB under the loud level, as in GuitarSet's gaps)."""
    ctx["post"] = _room_tone
    return ctx


@variant
def no_plate(ctx):
    """No body (plate) impulse response: strings and pick noise go straight to the mix chain."""
    ctx["edits"] = [("return signal.oaconvolve(top + 0.41 * air, plate(hand))[:n] + 0.61 * air",
                     "return (top + 0.41 * air) + 0.61 * air")]
    return ctx


@variant
def more_noise(ctx):
    """Hand noise up: pick contact x2.5, nail brush x2.5, fret-hand shift squeak x3."""
    ctx["edits"] = [
        ("0.48 if e.legato else 1.29 + 1.17 * min(1.0, e.force) ** 2,",
         "2.5 * (0.48 if e.legato else 1.29 + 1.17 * min(1.0, e.force) ** 2),"),
        ("add1(air, e.start - len(hiss) / SR * 0.51, hiss, 0.0042)", "add1(air, e.start - len(hiss) / SR * 0.51, hiss, 2.5 * 0.0042)"),
        ("add1(dst, t, z, 0.00204 * v", "add1(dst, t, z, 3 * 0.00204 * v"),
    ]
    return ctx


@variant
def soft_more_noise(ctx):
    """Strike modes cut to 30% (darker attack peak) but hand noise up as in more_noise."""
    ctx["edits"] = [("strike[:, 1] *= 0.94 * (0.47", "strike[:, 1] *= 0.3 * 0.94 * (0.47")] + more_noise(dict(ctx))["edits"]
    return ctx


@variant
def combo(ctx):
    """Every measured fix at once: darker strike, more hand noise, per-note brightness,
    faster high-partial decay, half the beating, no attack glide or wobble, 15 ms release."""
    ctx["edits"] = (soft_more_noise(dict(ctx))["edits"] + bright_var(dict(ctx))["edits"] + hf_decay(dict(ctx))["edits"]
                    + half_split(dict(ctx))["edits"] + steady_pitch(dict(ctx))["edits"])
    ctx["plucks"] = fast_release(dict(ctx))["plucks"]
    return ctx


def _low_floor(y, seed=5):
    """Add the noise-floor power real takes have and ours lacks, band by band, at the
    level measured in GuitarSet's quietest 5% of frames (relative to -23 LUFS)."""
    import pyloudnorm
    lab = ROOT / "lab" / "ears"
    R, O = np.load(lab / "floor-real.npy"), np.load(lab / "floor-ours.npy")
    BANDS = np.geomspace(63, 16000, 25)
    excess = 10 * np.log10(np.maximum(10 ** (R / 10) - 10 ** (O / 10), 1e-20))
    n = len(y)
    rng = np.random.default_rng(seed)
    W = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / 48000)
    # STFT bin power of a unit white noise with nperseg 4096 (Hann, scipy scaling) at 44.1 kHz
    ref = 10 * np.log10(np.mean(np.abs(np.fft.rfft(np.hanning(4096) * rng.standard_normal(4096)) / np.hanning(4096).sum()) ** 2))
    gain = np.zeros_like(f)
    cen = np.sqrt(BANDS[:-1] * BANDS[1:])
    gain = 10 ** ((np.interp(np.log(np.maximum(f, 20)), np.log(cen), excess) - ref) / 20)
    gain[f < 30] = 0
    z = np.fft.irfft(W * gain, n)
    L = pyloudnorm.Meter(48000).integrated_loudness(y.astype(float))
    return y + (z * 10 ** ((L + 23) / 20))[:, None].astype("f")


@variant
def low_floor(ctx):
    """The low room rumble real takes have between notes (excess floor, measured)."""
    ctx["post"] = _low_floor
    return ctx


@variant
def short_room(ctx):
    """A smaller room: 0.5 s instead of 1.3 s, smaller size (early reflections kept)."""
    ctx["rt"], ctx["size"] = 0.5, 0.45
    return ctx


@variant
def floor_eq(ctx):
    """low_floor and eq_real together."""
    eq = _eq("ltas-real-minus-ours.npy")
    ctx["post"] = lambda y: _low_floor(eq(y))
    return ctx


@variant
def floor_eq_room(ctx):
    """low_floor, eq_real and short_room together."""
    ctx = floor_eq(short_room(ctx))
    return ctx


@variant
def chain_plus_notes(ctx):
    """floor_eq_room plus the per-note fixes of combo (interaction test)."""
    ctx = combo(floor_eq_room(ctx))
    return ctx


@variant
def chain_plus_attack(ctx):
    """floor_eq_room plus soft_attack only."""
    ctx = soft_attack(floor_eq_room(ctx))
    return ctx


@variant
def chain_plus_bright(ctx):
    """floor_eq_room plus bright_var only."""
    ctx = bright_var(floor_eq_room(ctx))
    return ctx
