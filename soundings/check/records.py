"""How this song is produced, beside four records he sent (Feels Like, Wildest Dreams, Watch, War), octave by octave, and which of our players each gap comes from.

soundings records [SECTION ...]     every section with singing, or the ones named; run a whole mix first
soundings records learn FOLDER      measure the records again (their split stems, private); only numbers are kept, in records.json

What the rows mean:
  balance   dB under the loudest octave. Records are heaviest at 31-125 Hz
  width     sides against middle, dB. Records are wide from 125 Hz up, not only at the top
  punch     how far the hits stand over what is under them
  gone      dB a hit has lost 150 ms later: a full middle that never clears is what "muddy" is
  moves     how much the level changes from one second to the next
  voice     the singer's own balance; starts: clear beginnings of notes a second; range: how far she moves inside a line
Evidence, not a target to hit: a song may be outside on purpose. Say why it is."""
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

OCT = [(31, 62), (62, 125), (125, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000)]
KEPT = Path(__file__).with_name("records.json")
SR = 44100
ROWS = dict(balance="balance", width="width", punch="punch", gone="gone after a hit", moves="moves", voice="the voice alone")
PASSAGES = dict(feels=((61.3, 81), (28.2, 54.7)), wild=((69, 82.7), (41.6, 69)), watch=((5.4, 31), (31.5, 51.9)), war=((69.9, 87), (104.8, 122)))
dB = lambda v: 20 * np.log10(v + 1e-9)


def load(path, a, z):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(z - a), "-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True, timeout=60).stdout
    return np.frombuffer(r, "f4").reshape(-1, 2)


def split(x):
    x = x / (x.std() + 1e-9)
    mid, side = x.mean(1), (x[:, 0] - x[:, 1]) / 2
    for lo, hi in OCT:
        q = butter(3, [lo, hi], fs=SR, btype="bandpass", output="sos")
        yield sosfilt(q, mid), sosfilt(q, side)


def mix(x):
    H, out = SR // 100, {k: [] for k in ("balance", "width", "punch", "gone", "moves")}
    for m, s in split(x):
        out["balance"].append(dB(np.sqrt((m ** 2).mean() + (s ** 2).mean())))
        out["width"].append(dB(s.std()) - dB(m.std()))
        n = len(m) // H * H
        e = 10 * np.log10((m[:n].reshape(-1, H) ** 2).mean(1) + (s[:n].reshape(-1, H) ** 2).mean(1) + 1e-9)
        out["punch"].append(np.percentile(e, 95) - np.percentile(e, 30))
        on = np.flatnonzero(e[3:] - e[:-3] > 6) + 3
        on = on[np.r_[True, np.diff(on) > 8]] if len(on) else on
        f = [e[i:i + 4].max() - e[i + 15] for i in on if i + 15 < len(e)]
        out["gone"].append(np.median(f) if len(f) > 4 else 0.)
        out["moves"].append(np.std([e[i:i + 100].mean() for i in range(0, len(e) - 100, 100)]))
    top = max(out["balance"])
    out["balance"] = [v - top for v in out["balance"]]
    return {k: [round(float(v), 1) for v in r] for k, r in out.items()}


def voice(x):
    """Only while somebody sings."""
    H = SR // 100
    n = len(x) // H * H
    m = x[:n].mean(1)
    e = 10 * np.log10((m.reshape(-1, H) ** 2).mean(1) + 1e-9)
    live = e > np.percentile(e, 95) - 25
    g = np.repeat(live, H)
    bal = np.array([dB(np.sqrt(a[:n][g].var() + b[:n][g].var())) for a, b in split(x)])
    q = butter(3, [1500, 9000], fs=SR, btype="bandpass", output="sos")
    f = 10 * np.log10((sosfilt(q, m).reshape(-1, H) ** 2).mean(1) + 1e-10)
    rise = f[4:] - f[:-4]
    on = [i for i in range(1, len(rise) - 1) if rise[i] > 8 and rise[i] == rise[max(0, i - 8): i + 9].max() and f[i + 4] > np.percentile(f, 95) - 18]
    return dict(voice=[round(float(v), 1) for v in bal - bal.max()], starts=round(len(on) / (len(m) / SR), 1), range=round(float(np.percentile(e[live], 90) - np.percentile(e[live], 20)), 1),
                wide=round(float(dB((x[:, 0] - x[:, 1]).std() / 2) - dB(x.mean(1).std())), 1))


def _both(job):
    whole, sung, a, z = job
    return mix(load(whole, a, z)) | (voice(load(sung, a, z)) if sung else {})


def learn(folder):
    jobs = [(name, kind, (f"{folder}/{name}-mix.wav", f"{folder}/{name}-vocals.wav", *at)) for name, two in PASSAGES.items() for kind, at in zip(("verse", "chorus"), two)]
    with ProcessPoolExecutor(4) as crew:
        got = list(crew.map(_both, [j for *_, j in jobs]))
    KEPT.write_text(json.dumps({f"{n} {k}": g for (n, k, _), g in zip(jobs, got)}, indent=0) + "\n")
    print(f"{len(got)} passages measured into {KEPT}")


def main(names):
    from .. import BUILD
    from song import SLUG
    known = json.loads(KEPT.read_text())
    form, who = json.loads((BUILD / "form.json").read_text()), json.loads((BUILD / "who.json").read_text())
    names = names or [k for k in form if who.get(k, {}).get("lead", [-99])[-1] > -98 and form[k][1] - form[k][0] > 6]
    lead = BUILD / "print" / "voice.wav"
    with ProcessPoolExecutor(4) as crew:
        got = list(crew.map(_both, [(BUILD / f"print/{SLUG}.wav", lead if lead.exists() else None, *form[k]) for k in names]))
    head = " ".join(f"{a:>6}" for a, _ in OCT)
    for name, g in zip(names, got):
        kind = "chorus" if who[name].get("_loud") else "verse"
        refs = [v for k, v in known.items() if k.endswith(kind)]
        print(f"\n{name}, beside four {kind}{'s' if kind == 'verse' else 'es'}\n{'':18s}{head}")
        for key, label in ROWS.items():
            if key not in g:
                continue
            lo, hi = np.min([r[key] for r in refs], 0), np.max([r[key] for r in refs], 0)
            off = [v - h if v > h else v - l if v < l else 0 for v, l, h in zip(g[key], lo, hi)]
            print(f"{label:18s}" + " ".join(f"{v:6.0f}" for v in g[key]))
            print(f"{'   records':18s}" + " ".join(f"{f'{l:.0f}..{h:.0f}':>6}" for l, h in zip(lo, hi)))
            far = [(o, d) for o, d in zip(range(len(OCT)), off) if abs(d) >= 2]
            if far:
                say = []
                for o, d in far:
                    here = sorted(((r[o], k) for k, r in who[name].items() if not k.startswith("_") and r[o] > -14), reverse=True)[:3]
                    say.append(f"{OCT[o][0]}: {d:+.0f}" + (f" ({' '.join(k for _, k in here)})" if key in ("balance", "width", "gone") else ""))
                print(f"{'   outside':18s}{'  '.join(say)}")
        if "starts" in g:
            r = lambda k: f"{min(v[k] for v in refs)}..{max(v[k] for v in refs)}"
            print(f"she starts {g['starts']} notes a second clearly (records {r('starts')}), moves {g['range']} dB in a line ({r('range')}), stands {g['wide']} dB wide ({r('wide')})")


if __name__ == "__main__":
    learn(sys.argv[2]) if sys.argv[1:2] == ["learn"] else main(sys.argv[1:])
