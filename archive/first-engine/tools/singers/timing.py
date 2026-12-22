"""How syllables sit against a steady beat, from the Children's Song Dataset.

GTSinger cannot answer this. Its scores are the singing itself rounded to a
sixteenth: every note's length is within half a step of the sung one, spread
evenly, so its lateness is rounding. The Children's Song Dataset was sung to
backing tracks at a fixed tempo and marked by ear. In some songs the marks
were left on the grid; those are recognised by their exactness and left out.
"""

from pathlib import Path
import csv
import numpy as np

CSD = Path(__file__).resolve().parents[2] / "assets/csd/x/CSD"
VOWEL = "aeiou"
LEVELS = np.r_[0.001, 0.005, np.linspace(0.01, 0.99, 99), 0.995, 0.999]


def grid(t):
    """The steady step the onsets fall on, between a fast sixteenth and a slow eighth."""
    f = np.arange(1 / 0.42, 1 / 0.17, 0.15 / (t[-1] - t[0]))
    m = np.abs(np.exp(2j * np.pi * np.outer(f, t)).mean(1))
    i = int(np.argmax(m))
    f = np.linspace(f[max(i - 1, 0)], f[min(i + 1, len(f) - 1)], 200)
    m = np.exp(2j * np.pi * np.outer(f, t)).mean(1)
    i = int(np.argmax(np.abs(m)))
    return 1 / f[i], np.angle(m[i]) / (2 * np.pi * f[i]), float(np.abs(m[i]))


def songs():
    out = []
    for path in sorted(CSD.glob("*/csv/*.csv")):
        rows = list(csv.DictReader(open(path)))
        t = np.array([float(r["start"]) for r in rows])
        end = np.array([float(r["end"]) for r in rows])
        step, phase, tight = grid(t)
        e = (t - phase + step / 2) % step - step / 2
        exact = np.mean(np.abs(e - np.median(e)) < 0.003)
        # A grid half as fine would be needed where onsets fall between its steps.
        between = np.mean(np.abs(e) > 0.35 * step)
        if exact > 0.35 or tight < 0.6 or between > 0.08:
            continue
        first = [r["syllable"].split("_")[0] for r in rows]
        size = [0 if f[0] in VOWEL else 1 for f in first]
        out.append(dict(name=path.stem, e=e * 1e3, ok=np.abs(e) < 0.35 * step, gap=np.r_[9, t[1:] - end[:-1]], consonant=np.array(size), t=t, step=step))
    return out


def learn(use=None):
    use = songs() if use is None else use
    lead = []
    for s in use:
        c = s["consonant"] == 1
        if (c & s["ok"]).sum() > 5 and (~c & s["ok"]).sum() > 5:
            lead.append(np.median(s["e"][c & s["ok"]]) - np.median(s["e"][~c & s["ok"]]))
    runs, near, near2, far, power = [], [], [], [], []
    for s in use:
        e = s["e"] - np.median(s["e"][s["ok"]])
        ph = np.cumsum(s["gap"] > 0.25)
        for i in range(len(e)):
            for k, box in ((1, near), (2, near2), (4, far)):
                if i + k < len(e) and s["ok"][i] and s["ok"][i + k] and ph[i] == ph[i + k]:
                    box.append(e[i] * e[i + k])
        runs.append(e[s["ok"]])
        power.append(np.mean(e[s["ok"]] ** 2))
    every = np.concatenate(runs)
    p = np.mean(every**2)
    lasts = max(np.mean(far) / p, 0)
    passes = np.clip((np.mean(near) / p - lasts) / max(1 - lasts, 1e-6), 0, 0.95)
    return dict(late=np.quantile(every, LEVELS), late_tie=np.array([lasts, passes]), late_song=np.array([np.std([np.log(np.std(r)) for r in runs])]), late_lead=np.array([np.median(lead) if lead else 0.0, len(use), len(every)]))


if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True, linewidth=160)
    use = songs()
    m = learn(use)
    print(len(use), "songs with free marks,", int(m["late_lead"][2]), "syllables")
    print("ms quantiles 5 25 50 75 95", np.interp([0.05, 0.25, 0.5, 0.75, 0.95], LEVELS, m["late"]), "sd", np.std(np.concatenate([s["e"][s["ok"]] for s in use])))
    print("share that lasts a phrase, share passed on", m["late_tie"], "consonant against vowel starts ms", m["late_lead"][0], "song to song log sd", m["late_song"])
    by = {s["name"]: s for s in use}
    r = []
    for n, s in by.items():
        o = by.get(n[:-1] + "b")
        if n.endswith("a") and o and len(o["e"]) == len(s["e"]):
            k = s["ok"] & o["ok"]
            r.append(np.corrcoef(s["e"][k], o["e"][k])[0, 1])
    print("same song sung again, correlation", np.array(r))
