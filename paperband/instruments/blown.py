"""Somebody with a trumpet, a flute, a clarinet or a saxophone, playing a line that has words. tube.py is the sound; this is the breath.

One breath goes through a line. A note says how hard it wants to be and the breath is on its way there from the last one; it never starts again, or every note is a puff and it sounds like a machine. The fingers move and the air goes on: it gives by a
few dB, no two alike. Only a t or a k on a word that matters is tongued, softly, and so is the same note again. A line's last word is let go of short if it ends on a t, and fades if it ends on an open vowel or an m. The words the page leans on
come a hair late, bloom after they have begun, and are the brightest; the little ones are quick, early and dull. The air comes a tenth of a second before a line's first note, thins as the tone settles and is the last to go, and no two lines running are left the same way."""
from dataclasses import dataclass, replace
from functools import partial

import numpy as np

from .. import SR
from ..sound import add, both, db, room
from . import instrument
from .sings import Word, sings
from .tube import HOP, RATE, Breath, Tube, blow


@dataclass(frozen=True)
class Player:
    tube: Tube
    low: int
    high: int
    slur: tuple = (.014, .028)  # seconds from one note to the next with no tongue
    glide: tuple = (.07, .11)  # and into a word he reaches for
    under: tuple = (.5, .95)  # semitones a line's first note is entered from under
    scoop: tuple = (.18, .45)  # and a leaned word
    speaks: float = .03  # seconds between the tongue and the tone
    shake: tuple = (4.7, 5.4, .11, .05)  # times a second, from and to; semitones; how much of it is loudness
    late: tuple = (.45, .62)  # how far into a held note it begins
    ahead: float = .09  # seconds of air before a line's first note
    drift: float = .035  # semitones
    tongue: float = 1.  # how hard its consonants are
    cuts: float = 0.  # how often a word is begun with a flick of a finger, as a wooden flute's are: a note above for a thirtieth of a second
    slides: bool = True  # he slides into one word of every line, whether or not the page says so
    gives: tuple = (.04, .14)  # semitones a held note sinks in its middle
    spends: float = 0.  # how much of the breath is gone by the end of a long line: it sinks and darkens, and the air in it comes up, until he breathes
    ripple: tuple = (.62, 1.)  # how long a note has to be before it shakes at all, and how often one that long does
    easy: float = 74.  # above this note he eases off: high is not loud
    deep: float = 64.  # and under this one he leans in, or it disappears
    space: float = -15.  # dB of the room it is in
    moves: float = 1.  # how much a held note swells, sinks and is unlike the last. A reed can take it all; on a flute it is a wobble somebody put there


def slow(rng, n, seconds):
    k = np.hanning(int(seconds * RATE) + 3)[1:-1]
    return np.convolve(rng.normal(size=n + len(k) - 1), k / np.sqrt((k ** 2).sum()), "valid")


def ramp(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


ENDS = (  # how much sooner than it is written, how long it takes, how much air is left over, how far it drops
    ((.0, .05), (.1, .15), (.02, .07), (.0, .06)), ((.0, .1), (.2, .34), (.03, .12), (.05, .2)), ((.08, .16), (.14, .24), (.17, .28), (.0, .1)), ((.02, .1), (.14, .2), (.03, .1), (.3, .8)))


def breathed(line, who, rng, soft=1., leaves=0):
    """One line of words, one breath: (when its first moment is, Breath)."""
    line = [w._replace(shut=1 - w.shut) for w in line]  # from here on: how far it closes
    begin, end = line[0].at - .75, line[-1].at + line[-1].long + .7
    n = int((end - begin) * RATE)
    t = begin + np.arange(n) / RATE
    pitch, wind, shut, air = np.full(n, float(line[0].key)), np.zeros(n), np.zeros(n), np.zeros(n)
    starts, turns, knots, live = [], [], [], np.ones(n)
    top = max(range(len(line)), key=lambda i: (line[i].lean, line[i].key + 4 * line[i].long))  # what the line is going to
    reach = [i for i in range(1, len(line)) if line[i].lean and 0 < abs(line[i].key - line[i - 1].key) <= 5 and line[i].long > .4 and line[i].shut < .7]
    reach = max(reach, key=lambda i: line[i].long + .3 * (i == top)) if reach else -1  # one word in a line is slid to
    slid = {i for i, w in enumerate(line) if i and w.climbs} or ({reach} if who.slides else set())  # unless the page says which
    mood, wait, eager = rng.uniform(.92, 1.08), rng.normal(.006, .012), rng.uniform(.55, 1.6)  # the same words a second time are not said the same way
    line = [w._replace(at=w.at + wait) for w in line]
    for i, w in enumerate(line[1:], 1):  # a word carried on to a long note lives there: it isn't one of the little ones
        if w.more and w.long > .6:
            line[i] = w._replace(hard=max(w.hard, .95 * line[i - 1].hard))
    for i, w in enumerate(line):
        first, last = i == 0, i == len(line) - 1
        nxt = None if last else line[i + 1]
        lean, quick = w.lean, w.long < .36
        parted = not first and w.at - line[i - 1].at - line[i - 1].long > .1  # the page has a rest there
        tongued = not first and not w.more and w.shut > .85 and (lean or rng.uniform() < .35)  # a t or a k, where the line leans; the rest are said by the fingers
        same = not first and abs(w.key - line[i - 1].key) < .5
        on = w.at + (rng.normal(.013, .01) if lean and not first else rng.normal(-.009, .01) if not first else 0)
        off = w.at + w.long
        # how hard
        arc = np.interp(i, [0, max(top, .5), max(len(line) - 1, top + .6)], [.88, 1.06, .84])
        much = w.hard * arc * (1 - (.045 + .01 * who.moves) * max(0., w.key - who.easy)) * (1 + .025 * max(0., who.deep - w.key)) * mood * rng.uniform(.94, 1.06) * (.88 if last and i and w.key < line[i - 1].key else 1) * (.9 if quick and not lean else 1)
        z = (nxt.at if nxt else off) if not (nxt and nxt.at - off > .06) else off
        u = (t - on) / max(.05, z - on)
        here = (t >= on - .012) & (t < z)
        # one breath over the whole line: a note says how hard it wants to be, and the breath is on its way there from the last one and away to the next. It never starts again
        knots.append((on + min(.35 * w.long, .22), much))
        if w.long > .6:
            on_way = nxt and nxt.key > w.key and w.long > .9  # it settles, and gathers itself for what comes next
            knots.append((z - min(.3 * w.long, .3), much * (rng.uniform(.62, .8) if last else rng.uniform(.95, 1.05) if on_way else rng.uniform(.8, .95))))
            live[here] = (1 + rng.uniform(-.14, .05) * np.sin(np.pi * np.clip(u, 0, 1)) if on_way else 1 + rng.uniform(.0, .12 + .06 * who.moves) * np.sin(np.pi * np.clip(u, 0, 1) ** rng.uniform(.5, 1.3)))[here]
        # the pitch: where it comes from, how it gets there
        if first:  # real ones: from 70 cents under, and there in about a tenth of a second
            pitch[:] = w.key - rng.uniform(*(who.under if lean else np.multiply(who.under, .4))) * (1 + 1.5 * w.climbs) * np.exp(-np.maximum(t - on + .02, 0) / rng.uniform(.035, .055))
        else:
            step = w.key - line[i - 1].key
            run = rng.uniform(*who.glide) if i in slid else rng.uniform(*who.slur) * (1 + .05 * abs(step))
            mid = on - (.35 * run if i in slid else .2 * run)
            pitch += step * ramp((t - mid) / run + .5 * (i not in slid))
            if lean and i not in slid and w.long > .3 and not w.more:  # real ones: from 25 to 42 cents under, in 45 to 70 ms
                pitch -= rng.uniform(*who.scoop) * np.exp(-np.maximum(t - on, 0) / rng.uniform(.022, .038)) * ramp((t - on + .03) / .03)
            if not w.more and (same or lean and w.key < line[i - 1].key) and rng.uniform() < who.cuts:
                pitch += rng.choice([2, 3]) * ramp((t - on + .012) / .008) * ramp((on + .026 - t) / .01)
        # the tongue
        k = max(0, round((on - begin) * RATE))
        if first:
            shut += 70 * (1 - ramp((t - (on - who.speaks)) / ((.024 + .045 * (1 - w.shut)) * (.6 + .5 * eager))))
            starts.append((k - who.speaks * RATE, w.shut))
        elif parted:
            shut += (12 + 12 * (1 - w.shut)) * np.exp(-(np.maximum(on - t, 0) / .03) ** 2) * np.exp(-np.maximum(t - on, 0) / .014) * (t > on - .1)
            starts.append((k - 3, w.shut))
        else:  # real ones, in a slow tune: 2 to 7 dB with no tongue, over in a twentieth of a second; a soft tongue 8 to 14
            dip = rng.uniform(8, 15) * (.4 + .6 * who.tongue) if same or tongued else rng.gamma(2., .9) + .2 * abs(w.key - line[i - 1].key) + 2.5 * (w.shut if not w.more else 0)
            shut += dip * np.exp(-((t - on + .01) / (.022 if tongued or same else .017)) ** 2)
            turns.append(k)
        if w.long > .5:  # nobody holds a note still
            live[here] *= 1 + ((.07 + .03 * who.moves) * slow(rng, n, .3) * ramp((t - on) / .15))[here]
            pitch += who.drift * 1.3 * slow(rng, n, rng.uniform(.2, .45)) * ramp((t - on) / .2) * ramp((z - t) / .1)
            # and it gives a little in the middle, and comes back, or doesn't
            pitch -= rng.uniform(*who.gives) * np.interp(u, [0, .25, .65, 1], [0, 0, 1, rng.choice([.2, .6, 1.3])]) * (t >= on) * (t < z + .3)
        # held: it starts to live late, and only a little
        if w.long > who.ripple[0] and (who.ripple[1] == 1 or rng.uniform() < who.ripple[1]):
            rate, a = rng.uniform(*who.shake[:2]), w.at + w.long * rng.uniform(*who.late)
            turning = np.cumsum(rate * (1 + .13 * slow(rng, n, .35))) / RATE  # never the same speed, or the same width, twice
            s = ramp((t - a) / .35) * ramp((z - t) / .12) * np.sin(2 * np.pi * (turning - np.interp(a, t, turning))) * (1 + .4 * slow(rng, n, .3)) * rng.choice([.35, .7, 1.], p=[.35, .4, .25])
            pitch += who.shake[2] * s
            live *= 1 + who.shake[3] * s
        # how it is let go
        if last:
            # four ways to leave a line, and no two lines running left the same way: he closes it, lets it go, lets the air outlast it, or drops off the end
            early, fall, breath, drop = (rng.uniform(*r) for r in ENDS[leaves])
            off -= early * min(1., w.long)
            fall = min(fall, .1) if w.stops else fall * (1.25 if w.hums else 1)
            shut += 60 * ramp((t - (off - fall * .7)) / fall) ** 1.6
            drop = drop if w.stops else max(drop, rng.uniform(.15, .5))
            pitch -= drop * ramp((t - (off - fall)) / (1.3 * fall))
            air += breath * np.exp(-((t - off - .02) / (.035 + .05 * breath)) ** 2) * w.hard * (t < off + .3)
        elif nxt.at - off > .1:  # a rest on the page: he lets go, and it isn't cut
            shut += 26 * ramp((t - off + (.06 if w.stops else .1)) / (.07 if w.stops else .13)) * (1 - ramp((t - nxt.at + .03) / .03))
        # the breath round it: it comes before the tone, is most as the tone wakes, thins as it settles and is the last to go
        fresh, over = first or parted, last or nxt.at - off > .1
        lead = who.ahead if fresh else .03
        a = ramp((t - on + lead) / lead) ** (1.5 if fresh else 1) * (.8 + .5 * np.exp(-np.maximum(t - on - .03, 0) / .09))
        air = np.maximum(air, much * (.8 if quick else 1.) * a * np.exp(-np.maximum(t - (off if last else z), 0) / (rng.uniform(.07, .13) if over else .012)))
        if tongued or parted or first:
            air += (.3 if tongued else 1) * (.5 + 1.3 * w.shut) * much * np.exp(-(np.maximum(t - (on - .012), 0) / .02)) * (t >= on - .016)
    k = np.hanning(int(.14 * RATE)); k /= k.sum()
    wind = np.convolve(np.pad(np.interp(t, *np.array(knots).T), len(k), "edge"), k, "same")[len(k):-len(k)] * live * soft * (1 + .035 * slow(rng, n, .4) + .012 * slow(rng, n, .05))
    pitch = np.convolve(np.pad(pitch, 1, "edge"), [.25, .5, .25], "valid") + who.drift * slow(rng, n, .5) + .15 * who.drift * slow(rng, n, .06)
    if who.spends:
        gone = who.spends * np.clip((t - line[0].at) / max(2.5, line[-1].at + line[-1].long - line[0].at), 0, 1) ** 1.5
        wind, air = wind * (1.08 - .3 * gone), air * (1 + .5 * gone)
    return begin, Breath(pitch, np.clip(wind, .01, 1.15), np.clip(shut, 0, 90), air, starts, turns)


def told(who, lines, seconds, seed=0, soft=1.):
    """Everybody here plays through this: a line a breath, close, in a small room."""
    rng, out = np.random.default_rng(seed), np.zeros(round(seconds * SR) + SR, "f")
    leaves = int(rng.integers(4))
    for line in lines:
        leaves = (leaves + int(rng.integers(1, 4))) % 4
        begin, b = breathed(line, who, rng, soft, leaves)
        add(out, blow(who.tube, b, int(rng.integers(1 << 30))), begin)
    y = both(out[: round(seconds * SR)])
    return y + db(who.space) * room(y, .7, .45, 4200)[: len(y)]


# a felt over the bell, and never blown to where it rings. Darker still, it and the flute were taken for a machine three times out of three: what tells of a player is up there.
# Brighter was "a hotel lounge" and "announcing", all horn and no trumpet "a keyboard", and an octave lower "a slightly comic trombone"
TRUMPET = Player(Tube((("trumpet", .6), ("horn", .4)), "trumpet", colours=((.08, -.7), (.5, 0), (1.05, .75)), rises=22, front=((200, 1), (650, 0), (1150, -4), (1700, -5), (3000, -9), (6000, -18), (12000, -30)), halo=-28, air=-32, much=1.7, heard=.6, stirs=1.6),
                 52, 86, easy=70, shake=(4.7, 5.6, .03, .03), late=(.55, .75), ahead=.13, drift=.075, tongue=.8)


@sings("trumpet", up=12)
def trumpet(lines, seconds, seed=0, soft=1.):
    """soft: how much of its breath he uses."""
    return told(TRUMPET, lines, seconds, seed, soft)


FLUTE = Player(Tube((("altoflute", .6), ("flute", .25), ("bassflute", .15)), "altoflute", colours=((.08, -.3), (.26, .1), (.7, 1), (1.05, 1.7)), front=((200, 0), (1500, 0), (3000, -3), (6000, -9), (12000, -18)), halo=-26, air=-31,
                    whisper=((90, -40), (250, -12), (600, -3), (1100, 0), (2000, -5), (3500, -15), (6000, -28), (16000, -60)), rises=24, still=.8), 55, 91,
               slur=(.008, .018), glide=(.08, .13), speaks=.04, shake=(4.6, 5.4, .03, .04), late=(.6, .8), ahead=.14, drift=.04, tongue=.75, cuts=.4, easy=72, deep=67, moves=0)
# mostly the bass one, its boom taken down and its reed let through: the ordinary one down there was "a honk", the two evenly mixed "a ghost", an octave up "a whistle"
CLARINET = Player(Tube((("bassclarinet", .7), ("clarinet", .3)), "bassclarinet", colours=((.08, -.45), (.5, .1), (1.05, .6)), rises=12, much=.85, heard=.8, wide=5, lap=2, turns=1.3, halo=-29, air=-31, front=((120, -8), (250, -2), (500, 3), (900, 7), (1500, 5), (3000, -3), (6000, -15), (12000, -26))),
                  38, 82, slur=(.006, .014), glide=(.06, .1), under=(.05, .3), scoop=(.04, .2), speaks=.035, shake=(4.5, 5.1, .05, .05), ahead=.09, drift=.03, tongue=.55, easy=66, deep=50, moves=2.2, spends=1, ripple=(1.1, .6), slides=False, gives=(.02, .07))
SAX = Player(Tube((("tenorsax", .55), ("altosax", .45)), "altosax", colours=((.08, -.7), (.5, 0), (1.05, .8)), front=((200, 1), (700, 0), (1600, -2), (3000, -6), (6000, -14), (12000, -26)), halo=-25, air=-28,
                  whisper=((90, -34), (250, -10), (600, -2), (1000, 0), (2000, -4), (4000, -12), (8000, -28), (16000, -54)), rises=20), 44, 80,
             slur=(.008, .02), glide=(.08, .13), speaks=.04, shake=(4.5, 5.1, .035, .05), ahead=.12, drift=.02, tongue=.6, easy=64, deep=54, gives=(.02, .07))


@sings("flute", up=12)
def flute(lines, seconds, seed=0, soft=1.):
    """soft: how much of its breath is used. A low wooden one, an octave over the page."""
    return told(FLUTE, lines, seconds, seed, soft)


@sings("clarinet")
def clarinet(lines, seconds, seed=0, soft=1.):
    """soft: how much of its breath is used. At the pitch on the page, where a man sings."""
    return told(CLARINET, lines, seconds, seed, soft)


@sings("saxophone")
def saxophone(lines, seconds, seed=0, soft=1., slides=True):
    """soft: how much of its breath is used. At the pitch on the page. slides: False and he slides only into the words the page marks with a ^, not into one of every line."""
    return told(replace(SAX, slides=slides), lines, seconds, seed, soft)


def plainly(player, notes, seconds, seed=0, soft=1., hide=0., plain=0.):
    """Notes with no words: a gap of a tenth of a second is a new breath, notes that touch are slurred, a repeated one is tongued. A note played "slide" is slid to. hide: 1 and no note has a beginning of its own, for when something else says it (voice/told.py).
    plain: 0 bends up into the first note of a breath and into the ones it leans on, by up to a semitone, as a singer does; 1 arrives on the note."""
    if plain:
        player = replace(player, slides=False, under=tuple(x * (1 - plain) for x in player.under), scoop=tuple(x * (1 - plain) for x in player.scoop))
    people = []  # a chord is that many players
    for n in sorted(notes, key=lambda n: (n[0], -n[1])):
        one = next((p for p in people if p[-1][0] + p[-1][2] <= n[0] + .06 and p[-1][0] < n[0] - .03), None)
        people.append([n]) if one is None else one.append(n)
    out = 0
    for j, mine in enumerate(people):
        lines = []
        for t, m, d, v, *how in mine:
            p = lines[-1][-1] if lines else None
            if p and t - p.at - p.long < .1:
                lines[-1][-1] = p._replace(long=t - p.at)
                lines[-1].append(Word(t, m, d, v, "", v > .7, False, 0, 1 - (1 - hide) * (.7 if abs(p.key - m) < .5 else .2), 0, False, False, 0, "slide" in how))
            else:
                lines.append([Word(t, m, d, v, "", v > .7, False, 0, 1 - .6 * (1 - hide), 0, False, False, .2)])
        out = out + told(player, lines, seconds, seed + 100 * j, soft)
    return out


for name, who in dict(trumpet=TRUMPET, flute=FLUTE, clarinet=CLARINET, saxophone=SAX).items():
    instrument(name, who.low, who.high, ways=("slide",))(partial(plainly, who))
