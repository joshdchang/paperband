"""One hand for the figure, whoever is playing it. Josh heard players in the first version who "sound kinda amateur": the guitar's notes wandered from 57 ms early to 61 late and through 18 dB,
and the twelve-string wandered by itself, so that half of what they played together was more than 20 ms apart. Here every instrument with the figure has the same accents at the same moment. What is left
of a person is the shape: the high note is waited for and sung, the notes that lead to it lean forward, the last one before it lets go."""
import numpy as np
from scipy.ndimage import gaussian_filter1d

from soundings import ledger
from soundings.instruments.guitar import STANDARD, acoustic, flattop
from soundings.sound import bell, put, shelf, silence, trim
from .score import SCORE as s, SHEET as page

SHAPE = (.3, -5.4, -2.2, -5.2, -3.2, 2., -2.8, -5.)  # dB, the eight notes of a bar: three hills, the biggest on the sixth
WAIT = (0., -1.5, 0., 1., 0., 6., 2., 1.)  # ms
BREATH = (0., 1., -.6, 1.4)  # dB, over four bars


def _living(seed=12):
    """What makes it somebody and not a sequencer: they lean on and hold back by up to a hundredth of a second over a bar or so, and no two bars are leaned on alike. One person's, and everybody has it."""
    rng, n = np.random.default_rng(seed), s.total * 8 + 8
    lean = gaussian_filter1d(rng.normal(size=n), 3)
    return lean / lean.std() * 5.5, rng.normal(0, 1.1, n)


LEAN, LOUD = _living()


def moment(bar, beat):
    """(seconds, dB) for a note of the figure, the same for everybody."""
    i = round(beat * 2)
    k = bar * 8 + i
    return s.at(bar, beat) + (WAIT[i % 8] + LEAN[k]) / 1000, SHAPE[i % 8] + BREATH[bar % 4] + LOUD[k]


def together(rows):
    """The figure for anybody in instruments/, on the same clock."""
    return [(b, q + (moment(b, q)[0] - s.at(b, q)) / s.U, m, d, v * 10 ** (moment(b, q)[1] / 30)) for b, q, m, d, v in rows]


def guitar(who, row, thumb, shapes, lows, capo, one, seed, twelve=False, loud=30, bass=24, tone=()):
    tuning, rng = tuple(p + capo for p in STANDARD), np.random.default_rng(seed)
    grips = [(max(0, s.at(b) - .02), tuple(None if k == "x" else p + int(k) for p, k in zip(tuning, shapes[s.bars[b]]))) for b in range(s.total)]
    notes = page.notes(row, one, .62)
    grips, where = acoustic.fretted(grips, [(moment(b, q)[0] + .02, m, s.long(b, q, d) + .12) for b, q, m, d, _ in notes], tuning)
    strokes = []
    for (_, k), (b, q, m, d, v) in zip(where, notes):
        t, up = moment(b, q)
        ledger.note(who, t, m, s.long(b, q, d))
        strokes.append((t + .02 + rng.normal(0, .0012), k, m, q % 1 == 0, loud / 100 * v / .62 * 10 ** ((up + rng.normal(0, .4)) / 20), 1. + .12 * (round(q * 2) == 5)))
    if thumb:
        play = page.pick(thumb, lows, .55)
        for b in range(s.total):
            for six, v, path, late in play(b) or ():
                hold = next(g for a, g in reversed(grips) if a <= s.at(b, six / 4) + .03)
                k = 6 - int(path[0])
                if hold[k] is not None:
                    t = moment(b, six / 4)[0] - .003
                    ledger.note(who, t, hold[k], s.long(b, six / 4, 2))
                    strokes.append((t + .02 + rng.normal(0, .0012), k, hold[k], True, bass / 100 * (1 if six % 16 == 0 else .8) * v / 25, .35))
    strokes.sort(key=lambda r: r[0])
    grips = acoustic.followed(strokes, grips)
    touches = acoustic.fingered(strokes, rng, .18)
    kind = dict(kind=acoustic.TWELVE) if twelve else {}
    y = acoustic.near(flattop.play(touches, grips, tuning, s.N, seed, hand=.4, **kind), None, 1.5, (bell(740, 5, 1), shelf(1500, 2.5), *((shelf(230, -3), shelf(1900, 5)) if twelve else ()), *tone))
    out = silence(s.N)
    put(out, trim(y, .002, 1.2), -.02)
    return out
