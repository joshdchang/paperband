"""Outside the garage. A street at dusk, a whistle, a door, four clicks; and at the very end, somebody answers.
Every sound here is a recording from bigsoundbank.com (Joseph Sardin, CC0). The whistle is a real one, bent to the right notes."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.signal import butter, hilbert, sosfiltfilt
from paperband.world.field import found
from paperband import SR
from paperband.sound import band, put, room, trim
from .score import RIFF, SCORE as s

N, S, U, at = s.N, s.S, s.U, s.at


def one_note():
    """Half a second somebody held, made as long as it needs to be."""
    x = found("1162", 2.10, .52).mean(1); f = np.abs(np.fft.rfft(x * np.hanning(len(x)), 1 << 18)); hz = np.argmax(f) * SR / (1 << 18); x = band(x, 500, 9000); z = hilbert(sosfiltfilt(butter(3, [hz * .8, hz * 1.25], fs=SR, btype="bandpass", output="sos"), x)); turn = np.unwrap(np.angle(z)); i, j = round(.05 * SR), round(.47 * SR); hz = (turn[j] - turn[i]) / (j - i) * SR / (2 * np.pi); even = np.interp(np.arange(turn[i], turn[j], 2 * np.pi * hz / SR), np.maximum.accumulate(turn), np.arange(len(x))); x = np.interp(np.concatenate([np.arange(even[0] - i, even[0]), even]).clip(0), np.arange(len(x)), x).astype("f")  # hold the lips still; the bending is done later
    body = x[round(.09 * SR): round(.44 * SR)]; k = round(.06 * SR); out = x[: round(.44 * SR)].copy(); w = np.linspace(0, np.pi / 2, k, dtype="f")
    for _ in range(9):  # join where the waves agree
        tail = out[-k:]; lag = max(range(0, 400), key=lambda j: float(tail @ body[j: j + k])); piece = body[lag:]; out = np.concatenate([out[:-k], tail * np.cos(w) + piece[:k] * np.sin(w), piece[k:]])
    e = np.sqrt(np.convolve(out ** 2, np.ones(960) / 960, "same")) + 1e-4; return (out / e * .1).astype("f"), 69 + 12 * np.log2(hz / 440)


NOTE, HOME = one_note()
def whistled(line, seconds, seed=0):
    """line: (seconds in, midi, how hard). The lips slide; the breath does not start or stop square."""
    rng = np.random.default_rng(seed); n = round(seconds * SR); t = np.arange(n) / SR; q, p, v = map(np.array, zip(*line)); pts, val = [0], [p[0] - 2.5]
    for i in range(len(q)):
        pts += [q[i] + (.03 if i == 0 else .012), (q[i + 1] if i + 1 < len(q) else seconds) - .035]; val += [p[i], p[i]]
    keep = [0] + [i for i in range(1, len(pts)) if pts[i] > pts[i - 1] + .004]; pitch = PchipInterpolator(np.array(pts)[keep], np.array(val)[keep])(np.minimum(t, max(pts))) + .06 * np.sin(2 * np.pi * 5.4 * t + seed); place = np.cumsum(2 ** ((pitch - HOME) / 12)) % (len(NOTE) - 2); y = np.interp(place, np.arange(len(NOTE)), NOTE)
    e = np.interp(t, np.concatenate([[q[0] - .001, q[0] + .035], q[1:] - .012, q[1:] + .02, [seconds - .07, seconds]]).clip(0), np.concatenate([[0, v[0]], v[:-1] * .55, v[1:], [v[-1] * .8, 0]])) if len(q) == 1 else np.interp(t, np.sort(np.concatenate([[q[0], q[0] + .035], q[1:] - .012, q[1:] + .02, [seconds - .07, seconds]])), np.concatenate([[0, v[0]], np.ravel(np.column_stack([v[:-1] * .5, v[1:]])), [v[-1] * .8, 0]]))
    return (y * e).astype("f")


def call(v=1.0):
    """Come here, in two notes: the ones the chorus is made of, an octave up."""
    return whistled([(0, 86, v), (.62, 83, v * .92)], 1.42, 3)


def world():
    street, whistle, door, sticks = (np.zeros((N, 2), "f") for _ in range(4)); w = lambda y, t, g, p=0.0: put(whistle, y, t, g, p)
    birds, bugs = found("3572", 4, 14), found("1020", 0, 13)
    for a, g in ((0.0, 0),): put(street, trim(band(birds, 250, 12000) / birds.std() * .02, 1.0, 3.0)[: round(at(S("riff")) * SR)], a, g); put(street, trim(band(bugs, 1500, 12000) / bugs.std() * .006, 1.5, 2.0)[: round(at(S("riff")) * SR)], a, 0, .5)
    end = at(S("home")); put(street, trim(band(bugs, 1200, 12000) / bugs.std() * .016, 1.2, 2.2)[: round(9.6 * SR)], end + .3, 0, .35); late = found("3572", 60, 11); put(street, trim(band(late, 250, 9000) / late.std() * .008, 1.0, 2.5), end + .2)
    air = found("1020", 4, 14); put(street, trim(band(air, 1500, 12000) / air.std() * .011, 1.5, 2.5)[: round(12.5 * SR)], at(S("bridge")), 0, -.35)
    # out in the road, then with two fingers in the chorus, then out in the road again
    w(call(), at(S("street", 1), 2), -2, -.35); w(call(1.0), at(S("street", 4), 1.6), 2, -.2)
    for name, bar in (("p1", 6), ("p2", 2)): w(call(), at(S(name, bar), .1), 7, 0)
    tune = lambda rows, up=12: whistled([(q * U, p + up, 1.0 if q % 1 == 0 else .85) for q, p, _ in rows], (rows[-1][0] + rows[-1][2]) * U, 5)
    for name, g in (("riff", 1.0), ("t1", .5)): w(tune(RIFF), at(S(name)), g, .2)
    for o in (0, 4): w(tune([r for r in RIFF if not (o == 4 and r[0] >= 8)]), at(S("c4", o)), 2.5, .25)
    w(call(.9), at(S("home", 1), 2.2), 0, -.35)
    # the door: a motor, a chain, the bang when it stops
    motor = found("1125", 6.0, 3.6); clank = found("2355", .25, 1.1); rattle = found("0303", 0, 1.2); a = at(S("street", 3), 2.5); L = at(S("street", 5)) - a; m = motor[: round(L * SR)] / motor.std() * .03; t = np.arange(len(m)) / SR; m = m * (.45 + .55 * np.abs(np.sin(2 * np.pi * 5.5 * t)))[:, None].astype("f")
    put(door, trim(band(m, 70, 5000), .15, .12), a, -1); put(door, clank / np.abs(clank).max() * .35, a - .1, -5, .1); put(door, rattle / np.abs(rattle).max() * .4, at(S("street", 4), 3.4), -5, -.1)
    b = at(S("home"), 1.2); m2 = found("1126", 4.0, 2.2); m2 = m2 / m2.std() * .025; put(door, trim(band(m2[: round(1.9 * SR)], 70, 3000), .1, .1), b); put(door, clank / np.abs(clank).max() * .5, b + 1.75, -2)
    x = found("1970", 0, .3); x = x / np.abs(x).max() * .3; [put(sticks, x, at(S("street", 5), q), (0, -.5, 0, .8)[q], .1) for q in range(4)]
    dog = found("2955", 0, .45); dog = trim(dog / np.abs(dog).max() * .4, .003, .12); far = np.zeros((round(4.5 * SR), 2), "f"); put(far, band(dog, 220, 4200), 0); put(far, band(dog, 260, 2600), .34, -10, .5); put(far, band(dog, 260, 1900), .71, -16, -.5); far = .55 * far + .9 * room(band(far, 250, 3500), 4.2, 1.2, 3600)
    bark = np.zeros((N, 2), "f"); put(bark, trim(far, .001, 1.5), at(S("home", 4), 1.0))
    houses = np.zeros((N, 2), "f"); [put(houses, band(whistle, 500, 3800), d, g, p) for d, g, p in ((.19, -11, .7), (.33, -14, -.7), (.52, -18, .5))]; whistle = whistle + houses + .22 * room(band(whistle, 500, 5000), 1.9, 1.1, 4200)
    return dict(street=street, whistle=whistle, door=door + .25 * room(door, 1.0, .9, 4000), sticks=sticks + .3 * room(sticks, .5, .6, 6000), bark=bark)


PLAYERS = dict(world=world)
