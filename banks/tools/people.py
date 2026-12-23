"""banks/people: made-up people singing one syllable at a time, for paperband/voice/people.py.

Each is somebody who read a few sentences aloud for the VCTK corpus, played slower or faster so that the whole throat is another size, then sung by SoulX-Singer from a page of single notes. Nobody in the bank ever sang a note of it.
    python -m banks.tools.people sing NAME/PART ..   on the machine with the singer (paperband sing setup): goes of half a minute, about eight seconds of waiting for one of singing. Kept, so stopping costs nothing
    python -m banks.tools.people cut [NAME ..]       cut what has been sung into banks/people/NAME/ and measure it into index.json
    python -m banks.tools.people far [NAME ..]       how like each of them is to the talker behind them, and to each other (paperband/person/who.py)"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf

from paperband import BANKS, SR, VOICES
from paperband.person import Example, Line, Note, Singer, engine, vocal
from paperband.voice import people

HOME, RAW, STEPS = BANKS / "people", VOICES / "people/raw", 8
SOUNDS = dict(fa="F-AA1", sol="S-OW1-L", la="L-AA1", mi="M-IY1", ah="AA1", oh="OW1", ooh="UW1", ba="B-AA1", dum="D-AH1-M", doh="D-OW1", bom="B-AA1-M", sha="SH-AA1", wah="W-AA1", hm="HH-AH1-M")
SHORT = dict(dum=.42, doh=.5, bom=.42, sha=.45, wah=.5, ba=.4)
HELD = dict(ah=1.8, ooh=1.8, oh=1.5, hm=1.6)  # everything else is a beat long
GAP = .38  # dum doh bom ba wah hm are not asked for: he sings them as half a breath with no m. paperband/voice/people.py makes them from his long vowels
HISS = dict(fa=-25, sol=-23, sha=-21)  # dB under the vowel: the singer leaves an f so faint that it is lost, and an s that everybody hears first


def units(low, high, says, goes=1, step=5):
    """[(says, note, seconds, go)]: up the notes the first time and down them the second, so that no two goes come from the same place."""
    notes = list(range(low, high + 1, step))
    return [(w, p, SHORT.get(w, HELD.get(w, .95)), g) for g in range(goes) for w in says.split() for p in (notes[::-1] if g % 2 else notes)]


# name: (the talker, how fast he is played, who he is taken to be, {part: units})
CAST = dict(
    deep=("p326", .88, "a very deep man", dict(a=units(32, 52, "dum doh bom") + units(34, 49, "ah ooh") + units(38, 53, "fa sol la"), b=units(36, 51, "ah oh mi"), c=units(38, 50, "ah oh ooh", step=4))),
    tenor=("p304", 1.06, "a tenor", dict(a=units(52, 67, "fa sol la ah ooh"), b=units(52, 67, "sha oh mi") + units(54, 69, "fa sol la"))),
    treble=("p310", .95, "a bright young woman", dict(a=units(63, 78, "fa sol la ah ooh"), b=units(61, 76, "fa sol la") + units(63, 78, "oh mi sha"))),
    uncle=("p227", .92, "a man of sixty", dict(a=units(43, 58, "fa sol la mi ah ooh"), b=units(43, 58, "oh sha"))),
    alto=("p294", .93, "a woman of fifty", dict(a=units(55, 70, "fa sol la mi ah ooh"))),
    high=("p298", 1.08, "a high, light man", dict(a=units(58, 73, "ooh ah oh sha"), b=units(56, 71, "fa sol la mi"))),
    girl=("p308", 1.07, "a girl of sixteen", dict(a=units(62, 77, "ooh ah la"))),
    rough=("p374", .95, "a rough man of forty", dict(a=units(46, 61, "fa sol la mi ah oh"))),
    gran=("p362", .88, "a woman of seventy", dict(a=units(56, 71, "fa sol la ah"))),
)


def goes(some, most=36.):
    """Cut into what is sung in one go, about as long as each other, each unit with the second it is asked for."""
    whole = sum(u[2] + GAP for u in some)
    each, out, now, t = whole / np.ceil(whole / most), [], [], .5
    for u in some:
        if now and t + (u[2] + GAP) / 2 > each + .5:
            out.append(now)
            now, t = [], .5
        now.append((*u, round(t, 3)))
        t += u[2] + GAP
    return [*out, now]


def sing(what):
    RAW.mkdir(parents=True, exist_ok=True)

    def one(job):
        name, part, k, go = job
        who = Singer(name, dict(a=Example(HOME / "examples" / f"{name}.wav", HOME / "examples" / f"{name}.json")))
        lines = [Line(f"{name}{part}{k}", i, (Note(t, t + d, p, w.upper(), 2),)) for i, (w, p, d, _, t) in enumerate(go)]
        s = engine.takes(lines, who, (1 + k,), STEPS, sounds=SOUNDS)[0][0]
        sf.write(RAW / f"{name}-{part}-{k}.wav", s.y, SR)
        (RAW / f"{name}-{part}-{k}.json").write_text(json.dumps(dict(start=s.start, units=go)))
        print("sung", name, part, k, time.strftime("%H:%M:%S"), flush=True)
    jobs = [(name, part, k, go) for name, part in (w.split("/") for w in what) for k, go in enumerate(goes(CAST[name][3][part])) if not (RAW / f"{name}-{part}-{k}.json").exists()]
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(one, jobs))


def measured(y, p, e, h, t, long, note, says):
    """Where one unit is in a go, or why it is no good. e, h: how loud it is, and how loud its top is, 200 times a second. t: when it was asked for."""
    a, z = max(0, int((t - .24) * 200)), min(len(e), int((t + long + .3) * 200))
    body = np.median(e[int((t + .1) * 200): int((t + long * .8) * 200)])
    on = np.flatnonzero(e[a:z] > body - 26)
    if not len(on) or body < -60:
        return "silent"
    core = int((t + min(.2, long * .4)) * 200)
    first = core
    while first > a and e[first - 1] > body - 35:  # back from the vowel to where the mouth began
        first -= 1
    last = core
    while last < z - 1 and e[last + 1] > body - 30:
        last += 1
    v = vocal.dB(np.maximum(vocal.power(y, 350, 3000, .004), 1e-6))[first:last + 1]
    vowel = first + int(np.argmax(v > np.median(v[len(v) // 4: max(len(v) * 3 // 4, len(v) // 4 + 1)]) - 7))
    if says in HISS:  # back through the f, which is fainter than anything else he does
        top, floor = h[max(0, vowel - 60): vowel], np.percentile(h[max(0, vowel - 90): vowel], 8)
        loud = np.flatnonzero(top > max(floor + 7, top.max() - 14))
        k = loud[-1] if len(loud) else 0
        while k > 0 and (top[max(0, k - 5): k] > max(floor + 7, top.max() - 14)).any():
            k -= 1
        first = min(first, max(0, vowel - 60) + k)
    q = p[vowel + 6: max(last - 14, vowel + 14)]
    q = q[np.isfinite(q)]
    if len(q) < 10:
        return "no note"
    off = float(np.median(q)) - note
    if abs(off) > .8:
        return f"{off:+.1f} semitones off"
    if (last - vowel) / 200 < .5 * long:
        return "stops early"
    return dict(first=first, vowel=vowel, last=last, hz=float(np.median(q)), shake=round(100 * float(np.std(q))), body=float(body))


def db_ramp(gain, c, n):
    """The consonant louder or softer by so much, and back to nothing by the time the vowel opens."""
    return vocal.db(np.interp(np.arange(n), [c - 240, c + 480], [np.clip(gain, -12, 14), 0])).astype("f")


def cut(names):
    path = HOME / "index.json"
    index = json.loads(path.read_text()) if path.exists() else {}
    for name in names or CAST:
        rows, bad, home = [], [], HOME / name
        home.mkdir(parents=True, exist_ok=True)
        for f in sorted(RAW.glob(f"{name}-[a-u]-*.json")):
            j = json.loads(f.read_text())
            y = sf.read(f.with_suffix(".wav"), dtype="float32")[0]
            heard, e = vocal.pitch(y), vocal.dB(np.maximum(vocal.power(y, 80, 9000, .005), 1e-6))
            h = vocal.dB(np.maximum(vocal.power(y, 3500, 11000, .008), 1e-6))
            for w, note, long, go, t in j["units"]:
                m = measured(y, people.nearest(heard, note), e, h, t - j["start"], long, note, w)
                if isinstance(m, str):
                    bad.append(f"{w} {note} {m}")
                    continue
                a, z = max(0, m["first"] * 240 - 1200), min(len(y), m["last"] * 240 + 1440)
                x = y[a:z] * vocal.db(-20 - m["body"])
                if w in HISS and (c := m["vowel"] * 240 - a - 480) > 960:
                    hiss = np.sqrt(np.sort(np.convolve(x[:c] ** 2, np.ones(480) / 480, "same"))[-c // 4:].mean())
                    x = x * db_ramp(HISS[w] - 20 - 20 * np.log10(hiss + 1e-9), c, len(x))
                n = min(960, len(x) // 6)
                x[:240] *= np.linspace(0, 1, 240)
                x[-n:] *= np.linspace(1, 0, n)
                file = f"{w}_{note}_{go}{f.stem.split('-')[1]}.flac"
                sf.write(home / file, x, SR, subtype="PCM_16")
                rows.append(dict(file=file, says=w, note=note, true=round(m["hz"], 3), shake=m["shake"], vowel=round((m["vowel"] * 240 - a) / SR, 4), ends=round((m["last"] * 240 - a) / SR, 4)))
        who, speed, about, _ = CAST[name]
        if rows:
            index[name] = dict(about=about, made_from=who, speed=speed, units=rows)
        print(name, len(rows), "good,", len(bad), "left out:", "; ".join(bad))
    path.write_text(json.dumps(index, indent=1) + "\n")


def far(names):
    from paperband.person import who
    names, prints = names or [n for n in CAST if (HOME / n).is_dir()], {}
    for n in names:
        prints[n] = who.voiceprint(*sorted(p for p in (HOME / n).glob("*.flac") if p.name.split("_")[0] not in SHORT))
        talking = who.voiceprint(*who.fetch([f"{CAST[n][0]}_{k}" for k in ("003", "010")]))
        print(f"{n:9s} like the talker {prints[n] @ talking:.2f}, like the others " + " ".join(f"{m} {prints[n] @ v:.2f}" for m, v in prints.items() if m != n))


if __name__ == "__main__":
    {"sing": sing, "cut": cut, "far": far}[sys.argv[1]](sys.argv[2:])
