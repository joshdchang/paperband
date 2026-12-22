"""The line a singer might take through written notes. Hand-written rules.

Every number here was set by hand from what three loved singers do, measured note
by note on their isolated vocals (lab/phrase/study.py and bank.py). Nothing is
fitted or sampled from them. What they do, and the earlier rules did not:

  * They change note in 50 to 110 ms and are on the new note almost as it starts.
    The earlier rules took two to three times as long, so every note smeared.
  * They do not scoop into phrases: the first note starts within about 40 cents.
    They do not fall off the last note either; it holds or lifts a little as it fades.
  * They barely use vibrato: 4 to 7 cents on a held note. What moves is a slow
    drift of a few cents, and each note sits a few cents to one side.
  * A held note is hit and then lets go (its loudest point is a fifth to a third
    of the way in), far more often than it swells. A few do swell late.
  * A phrase is loudest near its start and its last note is much the softest.
    Notes reached by going up are louder than notes reached by going down, and
    very short notes are passed over lightly.
  * Words cut the line up. Between some notes there is no break at all, between
    others a dip, between others up to a fifth of a second of silence. Which one
    depends on the consonant, so the rules read it from the lyric.
"""

import numpy as np
from .carry import Line, smooth, SR

VOICED_TH = {"the", "that", "this", "they", "then", "there", "than", "them", "these", "those", "though", "their", "theyre", "thats", "theres"}
# How a syllable begins: (seconds the sound is held down before the vowel, how far down, seconds to come back up)
ONSETS = {
    "slur": (0.0, 1.0, 0.0),  # same syllable carried to a new note
    "vowel": (0.03, 0.7, 0.03),  # a fresh vowel: a light push
    "soft": (0.04, 0.5, 0.04),  # m n l r w y v z: the sound narrows, never stops
    "stop": (0.04, 0.25, 0.03),  # b d g j
    "hard": (0.06, 0.08, 0.026),  # p t k f h: silence, then a clean start
    "hiss": (0.1, 0.03, 0.032),  # s sh ch st: a longer silence
}


def onset(text):
    """Which kind of beginning a syllable has. True is a syllable of unknown words; '' or False carries on the last one."""
    if text is True:
        return "soft"
    if not text:
        return "slur"
    if text in ONSETS:
        return text
    word = "".join(c for c in text.lower() if c.isalpha())
    if not word:
        return "slur"
    if word in VOICED_TH:
        return "soft"
    if word[0] in "aeiou":
        return "vowel"
    if word[:2] in ("sh", "ch", "st", "sp", "sk", "sc", "sl", "sm", "sn", "sw", "th") or word[0] in "sx":
        return "hiss"
    if word[:2] == "wh" or word[0] in "ptkcqfh":
        return "hard"
    if word[0] in "bdgj":
        return "stop"
    return "soft"


def clipped(text):
    """True when the syllable ends on a consonant that stops the sound early."""
    if not isinstance(text, str):
        return False
    word = "".join(c for c in text.lower() if c.isalpha())
    return bool(word) and (word[-1] in "ptkfsx" or word[-2:] in ("ch", "sh", "th", "ck"))


def ramp(u, seconds):
    """0 before u=0, 1 after `seconds`, eased at both ends."""
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(u / max(seconds, 1e-4), 0, 1))


def body(x, seconds, rng, last, swell):
    """How loud a note is across its length, 0 to 1 of its peak."""
    if seconds < 0.3:
        # A short note: a small rise and a small give.
        return 0.88 + 0.12 * np.sin(np.pi * np.clip(x / 0.7, 0, 1)) - 0.2 * np.clip((x - 0.35) / 0.65, 0, 1) ** 1.5
    draw = rng.random()
    if swell or (not last and seconds > 0.6 and draw < 0.2):
        # Grown into: starts held back and is loudest most of the way through.
        start, top = rng.uniform(0.4, 0.6), rng.uniform(0.65, 0.85)
        up = start + (1 - start) * ramp(x, top)
        return np.where(x < top, up, 1 - 0.3 * np.clip((x - top) / (1 - top), 0, 1) ** 2)
    if not last and draw < 0.4:
        top = rng.uniform(0.35, 0.55)
        return np.where(x < top, 0.72 + 0.28 * ramp(x, top), 1 - 0.42 * np.clip((x - top) / (1 - top), 0, 1) ** 1.6)
    # Hit and let go: the usual way.
    top = rng.uniform(0.05, 0.25)
    end = rng.uniform(0.3, 0.55) if seconds > 0.6 else rng.uniform(0.45, 0.75)
    start = rng.uniform(0.75, 0.95)
    z = np.clip((x - top) / (1 - top), 0, 1)
    fall = 1 - (1 - end) * (1 - np.exp(-2.6 * z)) / (1 - np.exp(-2.6))
    return np.where(x < top, start + (1 - start) * ramp(x, top), fall)


def written(phrases, n, seed=1, steady=False, push=None):
    """phrases: lists of (time, midi, seconds, syllable).

    syllable is the lyric on that note (its consonants shape how the note begins
    and ends), True for a syllable whose words are unknown, or '' to carry the
    last syllable on. push, one number per phrase, scales how hard each is sung.
    """
    rng = np.random.default_rng(seed)
    t = np.arange(n) / SR
    every = [e for ph in phrases for e in ph]
    low, high = min(e[1] for e in every), max(e[1] for e in every)
    pitch = np.full(n, np.nan)
    effort = np.zeros(n)
    for index, ph in enumerate(phrases):
        a = max(0, round((ph[0][0] - 0.25) * SR))
        b = min(n, round((ph[-1][0] + ph[-1][2] + 0.3) * SR))
        seg = t[a:b]
        m = b - a
        count = len(ph)
        # When each vowel starts. A singer sits a few ms behind the written time and drifts.
        lay = rng.normal(0.004, 0.006)
        ons = []
        for when, *_ in ph:
            lay = 0.5 * lay + rng.normal(0.003, 0.007)
            ons.append(when if steady else when + lay)
        kinds = ["first"] + [onset(e[3]) for e in ph[1:]]
        # A repeated pitch cannot be slurred: it has to be said again.
        kinds = [("soft" if k == "slur" and j and ph[j][1] == ph[j - 1][1] else k) for j, k in enumerate(kinds)]
        gaps = [0.0] * count
        for j in range(1, count):
            hold, _, _ = ONSETS[kinds[j]]
            hold *= rng.uniform(0.85, 1.2)
            if clipped(ph[j - 1][3]):
                hold += 0.035
            gaps[j] = min(hold, 0.45 * (ons[j] - ons[j - 1]))
        # Where each note stops sounding: at the next one's consonant, or where the score ends it.
        offs = []
        for j, (when, p, d, text) in enumerate(ph):
            stop = ons[j] + d - (0.03 if clipped(text) else 0.0)
            if j + 1 < count:
                stop = min(stop, ons[j + 1] - gaps[j + 1])
            offs.append(max(stop, ons[j] + 0.05))

        # --- loudness: one level per note, a shape across it, and the words cutting in
        level = np.zeros(m)
        cut = np.ones(m)
        span = max(0.4, ons[-1] - ons[0])
        for j, (when, p, d, text) in enumerate(ph):
            step = 0 if j == 0 else p - ph[j - 1][1]
            sounding = offs[j] - ons[j]
            last = j + 1 == count
            peak = 1 + 0.16 * ((p - low) / max(1, high - low) - 0.5)
            peak += 0.06 if j == 0 else 0.12 if step >= 3 else 0.07 if step > 0 else -0.07 if step < 0 else 0.0
            peak += -0.18 if sounding < 0.15 else -0.05 if sounding < 0.3 else 0.05 if sounding > 0.6 else 0.0
            peak *= 1.02 * (1 - 0.1 * (ons[j] - ons[0]) / span)
            if last and count >= 3:
                peak *= 0.8
            # A short first note leaning into a long one is a pickup, half said.
            pickup = j == 0 and count > 1 and ph[1][1] >= p and (ons[1] - ons[0]) < 0.5 * (offs[1] - ons[1])
            if pickup:
                peak *= 0.55
            # The long note a pickup leans into is grown into.
            swell = j == 1 and count > 1 and ph[1][1] >= ph[0][1] and (ons[1] - ons[0]) < 0.5 * sounding and sounding > 0.6
            peak = float(np.clip(peak + rng.normal(0, 0.035), 0.2, 1.25))
            u = seg - ons[j]
            x = np.clip(u / sounding, 0, 1)
            shape = peak * body(x, sounding, rng, last, swell)
            # Notes hand over to each other across 30 ms so a slur has no seam.
            start = -1.0 if j == 0 else 0.0
            mine = ramp(u - start + 0.015, 0.03) if j else np.ones(m)
            level = level * (1 - mine) + shape * mine
            if j:
                hold, floor, back = ONSETS[kinds[j]]
                if hold:
                    down = ramp(seg - (ons[j] - gaps[j] - 0.03), 0.03)
                    up = ramp(seg - (ons[j] - 0.006), back)
                    cut *= 1 - (1 - floor) * down * (1 - up)
        first = seg - ons[0]
        cut *= ramp(first + 0.02, rng.uniform(0.06, 0.11))
        tail = min(0.45 * (offs[-1] - ons[-1]), rng.uniform(0.14, 0.28))
        cut *= np.clip((offs[-1] + 0.06 - seg) / (tail + 0.06), 0, 1) ** 1.1
        eff = level * cut * (1.0 if push is None else push[index])

        # --- pitch: quick moves between notes, almost nothing else
        sit = np.clip(rng.normal(-2, 6, count), -15, 13) / 100
        line = np.full(m, ph[0][1] + sit[0])
        for j in range(1, count):
            step = ph[j][1] - ph[j - 1][1]
            u = seg - ons[j]
            move = step + sit[j] - sit[j - 1]
            size = abs(step)
            took = rng.uniform(0.05, 0.07) if size <= 2 else rng.uniform(0.07, 0.09) if size <= 4 else rng.uniform(0.085, 0.115)
            if gaps[j] > 0.055:
                # Through a consonant the move is made unheard; the note starts a little short of itself.
                centre = -max(0.5 * gaps[j], 0.6 * took)
                short = -rng.uniform(0.2, 0.6) if step > 0 else rng.uniform(0.1, 0.4) if step < 0 else -rng.uniform(0.0, 0.35)
                line += short * np.exp(-np.maximum(u, 0) / 0.022) * (u > -0.01)
            else:
                # She is on the new note as it starts: most of the move is made just ahead of it.
                centre = -0.018 if step >= 3 else -0.008
            line += move / (1 + np.exp(-(u - centre) / (took / 4.4)))
        # The first note: usually just under and up in a blink; now and then a real reach.
        if ph[0][2] >= 0.35 and rng.random() < 0.3:
            line -= rng.uniform(0.6, 1.1) * np.exp(-np.maximum(first, 0) / 0.05)
        else:
            line -= rng.uniform(0.0, 0.45) * np.exp(-np.maximum(first, 0) / 0.03)
        # The last note holds, and lifts or settles a few cents as it goes.
        line += rng.uniform(-0.15, 0.35) * ramp(seg - (offs[-1] - 0.1), 0.12)
        # Held notes: the faintest vibrato, late.
        for j, (when, p, d, text) in enumerate(ph):
            sounding = offs[j] - ons[j]
            if sounding < 0.45:
                continue
            u = seg - ons[j]
            depth = (rng.uniform(0.05, 0.12) if sounding > 0.8 else rng.uniform(0.03, 0.08))
            grow = ramp(u - rng.uniform(0.22, 0.35), 0.3) * (1 - ramp(u - sounding, 0.05))
            line += depth * grow * np.sin(2 * np.pi * rng.uniform(5.0, 5.7) * u + rng.uniform(0, 6.28))
        # A slow drift of a few cents under everything.
        coarse = rng.normal(size=m // 480 + 2)
        from scipy.ndimage import gaussian_filter1d

        drift = gaussian_filter1d(coarse, 9)
        line += 0.05 * np.interp(np.arange(m) / 480, np.arange(len(coarse)), drift / (drift.std() + 1e-9))

        sound = (seg > ons[0] - 0.05) & (seg < offs[-1] + 0.08)
        pitch[a:b] = np.where(sound, line, pitch[a:b])
        effort[a:b] = np.maximum(effort[a:b], eff)
    idx = np.flatnonzero(~np.isnan(pitch))
    pitch = np.interp(np.arange(n), idx, pitch[idx])
    effort = smooth(effort, 0.004)
    wide = np.clip(smooth(effort, 0.05) * 1.25 - 0.3, 0, 1)
    return Line(pitch, effort, np.zeros(n), wide, [ph[0][0] for ph in phrases])
