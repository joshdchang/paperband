"""How a dobro's cone answers, fitted: our strings play the notes a man played, and what is left between his overtones and ours, frequency by frequency, is the cone.
python banks/tools/cone.py RECORDING NOTES.json      notes: [[seconds, midi, seconds long, how far it moved, dB]]. The recording is measured, and nothing of it is kept but one curve."""
import json, sys
import numpy as np, soundfile as sf
from paperband import SR
from paperband.instruments.guitar import dobro as d


def tones(y, sr, at, midi, a=.03, b=.22):
    """[(Hz, dB)] of a note's overtones."""
    x = y[int((at + a) * sr): int((at + b) * sr)]
    if len(x) < .12 * sr:
        return []
    S, f0 = 20 * np.log10(np.abs(np.fft.rfft(x * np.hanning(len(x)), 65536)) / len(x) + 1e-9), 440 * 2 ** ((midi - 69) / 12)
    out = []
    for k in range(1, 40):
        c = f0 * k * (1 + 2e-5 * k * k)
        i = slice(int(c * .985 * 65536 / sr), int(c * 1.015 * 65536 / sr) + 1)
        if c < 9000:
            out.append((c, S[i].max()))
    return out


def main(path, notes):
    y, sr = sf.read(path)
    y = y if y.ndim == 1 else y.mean(1)
    rows = [r for r in json.load(open(notes)) if r[2] > .24 and r[3] < .4 and r[1] < 69]
    his = [tones(y, sr, r[0], r[1]) for r in rows]
    # ours: each alone, three takes, so that no one place of the finger is taken for the cone
    hz = np.geomspace(60, 12000, 60)
    db = np.zeros(60)
    for turn in range(5):
        np.savez(d.FILE, hz=hz, db=db)
        d.cone.cache_clear()
        line = [(.1 + .6 * i, r[1], min(.5, r[2]), .6) for i, r in enumerate(rows)]
        ours = [d.play(round((.8 + .6 * len(rows)) * SR), line, seed, shake=0, space=.5).mean(1) for seed in (1, 2)]
        f, gap = [], []
        for i, h in enumerate(his):
            for x in ours:
                for (c, a), (_, b) in zip(h, tones(x, SR, line[i][0], rows[i][1])):
                    f.append(c), gap.append(a - b)
        f, gap = np.log(np.array(f)), np.array(gap)
        at = [np.exp(-.5 * ((f - np.log(q)) / .15) ** 2) for q in hz]
        lift = np.array([(w * gap).sum() / (w.sum() + .3) if w.sum() > .3 else np.nan for w in at])
        lift = np.where(np.isnan(lift), np.interp(np.log(hz), np.log(hz)[~np.isnan(lift)], lift[~np.isnan(lift)]), lift)
        lift -= np.average(lift, weights=(hz > 300) & (hz < 2500))
        print(turn, 'left between them: %.1f dB' % np.sqrt(np.average(lift ** 2, weights=(hz > 150) & (hz < 7000))))
        db += lift
        db -= db[hz < 5000].max()
        top = hz > 5200  # over this his overtones are under the hiss of the room he sat in
        db[top] = db[~top][-3:].mean() - 14 * np.log2(hz[top] / 5200)
        db = np.maximum(db, -60)
    print([(int(a), round(b, 1)) for a, b in zip(hz, db)][::3])


main(*sys.argv[1:])
