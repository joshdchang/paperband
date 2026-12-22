"""Score checks and shared transitions. Bars count in four quarter notes."""

from time import perf_counter
import numpy as np
from . import SR
from .dsp import trim, put, strongest, room, band, auto, db, spread

LIVE = {"lean", "bend"}
GESTURES = {"quick", "slow", "fall", "cry", "mute", "hang"}
PLAYERS = ("guitar", "lead", "rhythm", "distance", "edge", "strings")
SOURCES = {"guitar", "lead", "edge", "strings", "distance", "drums", "bass"}
CHANNELS = SOURCES | {"reverse", "room"}
SECTIONS = {"shore", "verse", "rise", "breath", "flood", "crest", "ebb", "rest"}


def check_cues(song, span):
    """Check each cue once before dispatching the live players."""
    from .score import note, bounded

    def cues(key, size, first=0):
        rows = song.get(key, [])
        if not isinstance(rows, list) or len(rows) > 128:
            raise ValueError(f"{key} needs a list of up to 128 cues")
        for row in rows:
            if (
                not isinstance(row, (list, tuple))
                or len(row) != size
                or not first <= row[0] < span
            ):
                raise ValueError(f"Invalid {key} cue")
            yield row

    def shape(key, d, g, limit=12):
        bounded(key + " duration", d, 0.1, limit)
        bounded(key + " level", g, -80, -14)

    for q, src, d, g, pan in cues("field", 5, -16):
        if src not in ("wind", "mast", "dock"):
            raise ValueError("Unknown field recording")
        shape("field", d, g, 16)
        bounded("field pan", pan, -1, 1)
    for key in ("answers", "resonances"):
        for q, g in cues(key, 2):
            bounded(key + " level", g, -80, -14)
    for q, d, g in cues("trails", 3):
        shape("trails", d, g)
    for key, lo, hi in (("pedals", 42, 67), ("glass", 48, 79)):
        for q, p, d, g in cues(key, 4):
            bounded(key + " pitch", note(p), lo, hi)
            shape(key, d, g)
    for q, p, b, d, g in cues("echoes", 5):
        for v in (p, b):
            bounded("echo pitch", note(v), 58, 79)
        shape("echoes", d, g)
    for q, d, g, shift in cues("memories", 4):
        bounded("memory shift", shift, -12, 12)
        shape("memory", d, g)
    for key, lo, hi in (("piano", 40, 86), ("bowed", 47, 81), ("harmony", 50, 79)):
        events = song.get(key, [])
        if not isinstance(events, list) or len(events) > 512:
            raise ValueError("Too many notes in " + key)
        last = -1
        for q, p, d, g in events:
            if q < last:
                raise ValueError("Order the notes of " + key + " by onset")
            last = q
            if (
                not 0 <= q < span
                or not lo <= note(p) <= hi
                or not 0.09 <= d <= 8
                or not -65 <= g <= -10
            ):
                raise ValueError("Invalid " + key + " note")
    last = -1
    for q, label in cues("markers", 2):
        if (
            q <= last
            or not isinstance(label, str)
            or not label.strip()
            or len(label) > 96
        ):
            raise ValueError("Markers need names and distinct, ordered positions")
        last = q


def check(song):
    if song.get("performance") != "live" and (
        any(k in song for k in ("piano", "bowed", "harmony"))
        or any("kit" in b for b in song["bars"])
    ):
        raise ValueError("The scored ensemble requires the live performance")
    if "harbor_join" in song and (
        song.get("performance") != "live"
        or song["intro"] != "harbor"
        or song["harbor_join"] not in ("ring", "cut")
    ):
        raise ValueError("Use ring or cut for the live harbor entrance")
    if "performance" in song and (
        song.get("director") != "tide" or song["performance"] != "live"
    ):
        raise ValueError("Unknown performance or missing Tide director")
    if "director" not in song:
        return
    if song["director"] != "tide":
        raise ValueError("Unknown arrangement director")
    if song["lead"] != "electric":
        raise ValueError("Tide requires the electric lead")
    if song.get("swells"):
        raise ValueError("Use turns to name the source and duration of each Tide swell")
    span = 4 * len(song["bars"])
    if song.get("performance") == "live":
        check_cues(song, span)
    for b in song["bars"]:
        if b["section"] not in SECTIONS:
            raise ValueError("Unknown arrangement section")
        stop = b.get("cut", 4.0)
        if not 0 <= stop <= 4:
            raise ValueError("Cut must be within the bar")
        if "kit" in b:
            from .pulse import check_kit

            if (
                b["pattern"] == "rest"
                or b["energy"] == 0
                or b["section"] in {"shore", "ebb", "rest"}
            ):
                raise ValueError("Silent bars cannot have a drum part")
            check_kit(b["kit"], stop)
        if b["pattern"] == "rest" or b["energy"] == 0:
            if b.get("accents"):
                raise ValueError("Rest bars cannot have accents")
            b["pattern"] = "rest"
            b["energy"] = 0.0
            b["cut"] = stop = 0.0
        v = b.setdefault("accents", [p for p in (0.0, 1.5, 3.0) if p < stop])
        if (
            len(v) > 12
            or any(not 0 <= p < stop for p in v)
            or any(z - a < 0.16 for a, z in zip(v, v[1:]))
        ):
            raise ValueError("Keep the accents in order and before the cut")
        if b["energy"] > 0 and b["pattern"] != "rest" and (not v or v[0] != 0):
            raise ValueError("Begin the accent pattern on the downbeat")
    names = (
        CHANNELS | {"shore", "horizon"} | ({"piano", "bowed", "harmony"} & set(song))
        if song.get("performance") == "live"
        else CHANNELS
    )
    if set(song["mix"]) - names or any(
        not -120 <= v <= 24 for v in song["mix"].values()
    ):
        raise ValueError("Invalid Tide mix channel or level")
    for k, points in song.get("rides", {}).items():
        if k not in names or not 1 <= len(points) <= 256:
            raise ValueError("Use a named track for each ride")
        prev = -32
        for q, g in points:
            if not prev < q <= span + 4 or not -90 <= g <= 18:
                raise ValueError(
                    "Ride points must follow the clock within level limits"
                )
            prev = q
    if len(song.get("turns", [])) > 64:
        raise ValueError("Too many transitions")
    for q, k, length, g in song.get("turns", []):
        if (
            k not in SOURCES
            or not 0 <= q < span
            or not 0.25 <= length <= 5
            or not -75 <= g <= -15
        ):
            raise ValueError("Invalid transition")


def perform(voice, song, at, n):
    from . import solo, space, edge, hands, rhythm, bows

    if song.get("performance") == "live":
        from . import phrase, pulse

        if voice == "lead":
            from . import voices

            parts = {"lead": phrase.render(song, at, n)}
            for k, player in (
                ("piano", voices.piano),
                ("bowed", voices.bowed),
                ("harmony", voices.harmonies),
            ):
                if k in song:
                    parts[k] = player(song, at, n)
            return parts
        if voice == "rhythm":
            return pulse.render(song, at, n)
        if voice == "strings":
            from . import horizon

            return {
                "strings": bows.render(song, at, n),
                "horizon": horizon.render(song, at, n),
            }
    if voice == "rhythm":
        return rhythm.render(song, at, n)
    renderer = {
        "guitar": hands.render,
        "lead": solo.render,
        "edge": edge.render,
        "distance": space.render,
        "strings": bows.render,
    }
    return {voice: renderer[voice](song, at, n)}


def anticipate(song, at, tracks):
    """Print a little of the *next* sound through a room, then turn it around."""
    out = np.zeros_like(tracks["lead"])
    for q, k, length, g in song.get("turns", []):
        end = at(q) - 0.029
        seconds = at(q) - at(q - length)
        a = round(at(q) * SR)
        count = round(seconds * SR)
        x = tracks[k][a : a + min(count, round(0.73 * SR))]
        if not x.size or not np.any(x):
            continue
        dry = np.zeros((count, 2), "f")
        dry[: len(x)] = trim(x, 0.011, 0.071)
        dry = band(dry, 292 if k == "edge" else 229, 4530)
        z = room(dry, seconds * 1.79 + 0.48, 1.17, 4550)
        z = trim((0.47 * dry + z)[::-1, ::-1], seconds * 0.47, 0.021)
        put(out, z / max(strongest(z, 0.116), 0.0003), end - seconds, g)
    return out


def make_space(y, at, bars, amount):
    """Pull a little low mid out of the guitars just as the kick arrives."""
    from scipy.signal import butter, sosfiltfilt

    env = np.zeros(len(y), "f")
    for i, b in enumerate(bars):
        if b["section"] not in ("flood", "crest"):
            continue
        depth = amount if b["section"] == "crest" else 0.57 * amount
        for a in b["accents"]:
            j = round(SR * at(4 * i + a))
            n = min(len(y) - j, round(0.154 * SR))
            if n < 1:
                continue
            env[j : j + n] = np.interp(
                np.arange(n) / SR,
                [0, 0.008, 0.045, 0.097, 0.154],
                [0, depth, 0.93 * depth, 0.38 * depth, 0],
            )
    if np.any(env):
        # Zero phase ensures that a reduction at the crossover never adds bass.
        sos = butter(2, [95, 465], btype="bandpass", fs=SR, output="sos")
        y += sosfiltfilt(sos.astype("f"), y, axis=0) * (db(-env) - 1)[:, None]
    return y


def mix(session):
    from .engine import _early, fx, comp, peak, shelf, _pull

    live = session.song.get("performance") == "live"

    then = perf_counter()
    s, at = session.song, session.at

    def fader(k, y):
        z = y * db(s["mix"].get(k, 0.0))
        if k in s.get("rides", {}):
            auto(z, [(at(q), g) for q, g in s["rides"][k]])
        return z

    x = {k: fader(k, y) for k, y in session.tracks.items()}
    if live:
        from . import wharf

        wharf.prepare(s, at, x)
        solo = fx(
            x["lead"],
            peak(812, 1.37),
            peak(1740, -1.56),
            peak(2420, -2.5),
            shelf(4120, -1.51),
            comp(-19.4, 2.26, 24, 164),
        )
    else:
        solo = fx(
            x["lead"], peak(685, -1.5), peak(2160, -1.25), comp(-17.4, 1.85, 16, 129)
        )
    x["lead"] = solo
    g = fx(
        x["guitar"],
        peak(275, -1.36),
        peak(930, -1.28),
        shelf(4980, 4.21),
        comp(-16, 1.47, 27, 144),
    )
    x["guitar"] = make_space(_pull(spread(g, 1.175), solo, 0.14), at, s["bars"], 1.85)
    x["bass"] = fx(x["bass"], peak(275, -1.07), comp(-17.3, 1.88, 17, 151))
    kit = fx(
        x["drums"],
        peak(533, -0.85),
        peak(3160, -0.6),
        shelf(9440, 4.97) if live else shelf(7200, 4.92),
        comp(-14.9, 1.56, 27, 99),
    )
    x["drums"] = spread(np.tanh(kit * 1.12) / 1.055, 1.21)
    x["edge"] = make_space(
        _pull(
            spread(fx(x["edge"], peak(1070, -1.1), peak(2540, -0.7)), 1.25), solo, 0.17
        ),
        at,
        s["bars"],
        2.11,
    )
    if live:
        wharf.afterimage(s, at, solo, x["horizon"])
        wharf.bind(s, at, x)
        if "piano" in x:
            x["piano"] = fx(
                x["piano"],
                peak(355, -1.36),
                peak(2770, -1.12),
                shelf(6170, 2.04),
                comp(-15.1, 1.97, 18.0, 132),
            )
        if "bowed" in x:
            x["bowed"] = fx(x["bowed"], peak(2720, -1.52), comp(-15.0, 1.88, 27, 191))
        if "harmony" in x:
            x["harmony"] = fx(
                x["harmony"],
                peak(1772, -1.24),
                peak(3000, -1.4),
                comp(-16.7, 2.12, 19, 132),
            )
    # Keep the pick in the middle. Only the reflections carry it into the sides.
    source = band(solo, 322, 4350)
    echo = np.zeros_like(source)
    for fraction, gain, pan in [
        (0.745, -16.25 if live else -14.3, 0.72),
        (1.486, -20.1 if live else -17.8, -0.73),
        (2.245, -22.47, 0.54),
        (3.011, -27.8, -0.41),
    ]:
        put(echo, source, fraction * 60 / s["bpm"], gain, pan)
    haze = room(source + 0.71 * echo, 2.85, 1.23, 5230)
    put(echo, haze, 0.042, -8.4)
    nearby = band(
        0.95 * solo + 0.73 * g + 0.41 * x["drums"] + 0.28 * x["edge"], 176, 7750
    )
    first = _early(nearby)
    wash = room(nearby, 1.24, 0.94, 5530)
    x["room"] = fader("room", spread(echo + 0.82 * first + 0.279 * wash, 1.48))
    if s.get("levels"):
        env = auto(np.ones(len(solo), "f"), [(at(q), v) for q, v in s["levels"]])
        for y in x.values():
            y *= env[:, None]
    for k, y in x.items():
        if not np.isfinite(y).all():
            raise ArithmeticError(f"{k} contains a non-finite value")
    session.timings["mix"] = perf_counter() - then
    return x
