"""Turn downloaded recordings into assets/band/<instrument>/ + index.json.

Recordings are copied unmodified. Everything the player needs to know about them
(true pitch, onset, level, layer, take) is measured here and written to index.json.
    python -m tools.band.build <folder of downloads> [instrument ...]
"""

import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

from .measure import cents_off, onset, unsteady

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "band"
STEP = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
GH = "https://github.com/"

CC0 = "CC0 1.0 (public domain dedication)"
# folder: (repo, path in repo, license, what it is, credit)
SOURCES = {
    "kick_soft": ("sfzinstruments/karoryfer.swirly-drums", "Samples/marching_kick", CC0, '20" marching kick, resonant-side and beater-side microphones, 22 velocity layers x 4 takes', "Swirly Drums, Karoryfer Samples"),
    "kick_tight": ("sfzinstruments/virtuosity_drums", "Samples/{kickmic,mid,oh}/kick (snares off)", CC0, "jazz-club kit kick, three microphone positions, 4 layers x 4 takes", "Virtuosity Drums, Versilian Studios and Karoryfer Samples"),
    "snare": ("sfzinstruments/karoryfer.frankensnare", "Samples/14p_muted", CC0, '14x6.5" maple snare muted with a towel; top, bottom and overhead microphones, 7 layers x 4 takes', "Frankensnare, Karoryfer Samples"),
    "snare_low": ("sfzinstruments/karoryfer.frankensnare", "Samples/14s_basic", CC0, '14x8" birch snare tuned low; top, bottom and overhead microphones, 9 layers x 4 takes', "Frankensnare, Karoryfer Samples"),
    "rim": ("sfzinstruments/virtuosity_drums", "Samples/{snaremic,oh}/snare (crossstick)", CC0, "cross-stick, 16 rising hits, two microphone positions", "Virtuosity Drums, Versilian Studios and Karoryfer Samples"),
    "clap": ("sfzinstruments/karoryfer.frankensnare", "Samples/xtra_claps", CC0, "three people clapping, and stacked claps", "Frankensnare, Karoryfer Samples"),
    "snap": ("sfzinstruments/body_percussion", "Samples/body (snap_*, handclap_*)", CC0, "finger snaps left and right, dry hand claps", "Body Percussion, sfzinstruments"),
    "hat": ("sfzinstruments/virtuosity_drums", "Samples/oh/hh (closed, half, open, pedal)", CC0, "hi-hat, overhead microphones, 3-4 layers x 4 takes", "Virtuosity Drums, Versilian Studios and Karoryfer Samples"),
    "shaker": ("sfzinstruments/virtuosity_drums", "Samples/perc/{close,mid}/shaker", CC0, "shaker, down and up strokes, 7 takes each, one velocity", "Virtuosity Drums, Versilian Studios and Karoryfer Samples"),
    "tambourine": ("sfzinstruments/karoryfer.frankensnare", "Samples/xtra_tamb", CC0, "tambourine, 5 layers x 5 takes", "Frankensnare, Karoryfer Samples"),
    "floor_tom": ("sfzinstruments/virtuosity_drums", "Samples/{kickmic,mid,oh}/ltom (center)", CC0, "low tom, 16 rising hits, three microphone positions", "Virtuosity Drums, Versilian Studios and Karoryfer Samples"),
    "mallet": ("sgossner/VCSL", "Membranophones/Struck Membranophones/Bass Drum 3 - Legacy", CC0, "concert bass drum with soft mallet, open and muted, ppp-fff", "Versilian Community Sample Library, Versilian Studios"),
    "brush": ("sfzinstruments/karoryfer.swirly-drums", "Samples/snare_main", CC0, "snare hit with brushes, top and bottom microphones, 12 layers x 4 takes", "Swirly Drums, Karoryfer Samples"),
    "bass_electric": ("sfzinstruments/karoryfer.pastabass", "samples/fetuccine", CC0, "Squier Bass VI, flatwound strings, fingered, neck pickup, 4 layers x 4 takes, every third semitone", "Pastabass, Karoryfer Samples, recorded by spacecoyote"),
    "bass_upright": ("sfzinstruments/karoryfer.sneakybass", "Samples/pluck", CC0, "1958 Otto Rubner double bass plucked, one layer, every semitone x 4 takes", "Sneakybass, Karoryfer Samples"),
    "piano_soft": ("sfzinstruments/Osiris_Piano", "UC/B", CC0, "piano played una corda (soft pedal), one stereo microphone pair, 2 layers, white keys", "Osiris Piano, Versilian Studios and Karoryfer Samples"),
    "piano_upright": ("freepats/upright-piano-KW", "samples", CC0, "Kawai upright piano, 2 layers, every third semitone", "Upright Piano KW, FreePats project"),
    "rhodes": ("sfzinstruments/jlearman.jRhodes3d", "jRhodes3d-st", "CC BY 4.0", "1977 Rhodes Mark I Stage 73, up to 5 layers", "jRhodes3d by Jeffrey Learman, https://github.com/sfzinstruments/jlearman.jRhodes3d, CC BY 4.0"),
    "vibraphone": ("sgossner/VCSL", "Idiophones/Struck Idiophones/Vibraphone", CC0, "vibraphone, soft and hard mallets, 2 layers each", "Versilian Community Sample Library, Versilian Studios"),
    "marimba": ("sgossner/VCSL", "Idiophones/Struck Idiophones/Marimba", CC0, "marimba, 3 layers", "Versilian Community Sample Library, Versilian Studios"),
    "glockenspiel": ("sgossner/VCSL", "Idiophones/Struck Idiophones/Glockenspiel", CC0, "glockenspiel, 3 layers (the nearest thing to a celesta found under an open license)", "Versilian Community Sample Library, Versilian Studios"),
    "strings": ("sgossner/VSCO-2-CE", "Strings/{Violin,Viola,Cello} Section (susvib)", CC0, "violin, viola and cello sections, sustained with vibrato, 2 layers", "VSCO 2: Community Edition, Versilian Studios / Sam Gossner"),
}


def label(s):
    """'bb3', 'F#6', 'A-1', 'gb0' -> midi with C4 = 60."""
    m = re.fullmatch(r"([A-Ga-g])([#b]?)(-?\d)", s)
    return 12 * (int(m[3]) + 1) + STEP[m[1].lower()] + {"": 0, "#": 1, "b": -1}[m[2]]


def tonal(folder, name):
    """(midi, layer, take, part) from a file name, or None to leave the file out.

    The octave offsets are what pitch detection says; several makers count octaves
    differently from C4 = 60.
    """
    r = {
        "bass_electric": (r"([a-g]b?\d)_vl(\d)_rr(\d)", lambda m: (label(m[1]) - 12, int(m[2]) - 1, int(m[3]), "")),
        "bass_upright": (r"sneakybass_([a-g]b?\d)_pluck_rr(\d)", lambda m: (label(m[1]) - 12, 0, int(m[2]), "")),
        "piano_soft": (r"MicB_([A-G]-?\d)_vl(\d)", lambda m: (label(m[1]) + 12, int(m[2]) - 1, 1, "")),
        "piano_upright": (r"([A-G]#?\d)v([LH])", lambda m: (label(m[1]), int(m[2] == "H"), 1, "")),
        "rhodes": (r"([A-G]\d)_(\d)-ST", lambda m: (label(m[1]), 5 - int(m[2]), 1, "")),
        "vibraphone": (r"Vibes_(soft|hard)_([A-G]\d)_v(\d)", lambda m: (label(m[2]) + 12, (0 if m[1] == "soft" else 1) + int(m[3]) - 1, 1, "")),
        "marimba": (r"Outrigger_([A-G]\d)_(soft|med|loud)_0(\d)", lambda m: (label(m[1]) + 12, ["soft", "med", "loud"].index(m[2]), int(m[3]), "")),
        "glockenspiel": (r"glock_(soft|medium|loud)_([A-G]#?\d)_0(\d)", lambda m: (label(m[2]) + 12, ["soft", "medium", "loud"].index(m[1]), int(m[3]), "")),
        "strings": (r"(?:(Vln|Viola)Ens_)?sus[vV]ib_([A-G]#?\d)_v(\d)(?:_(\d))?", lambda m: (label(m[2]) + 12, int(m[3] != "1"), int(m[4] or 1), {"Vln": "violin", "Viola": "viola", None: "cello"}[m[1]])),
    }
    rx, fn = r[folder]
    m = re.search(rx, name)
    return fn(m) if m else None


def drum(folder, path):
    """(sound, take id, microphone) for a drum recording, or None to leave it out."""
    n = path.stem
    if folder == "kick_soft":
        m = re.search(r"_(vl\d+_rr\d)_(beater|reso)", n)
        return "kick_soft", m[1], m[2]
    if folder in ("kick_tight", "floor_tom", "rim"):
        m = re.search(r"__(kickmic|snaremic|mid|oh)_.*?_(vl\d+(?:_rr\d)?)$", n)
        if folder == "rim" and m[1] == "mid":
            return None
        return {"kick_tight": "kick", "floor_tom": "tom", "rim": "rim"}[folder], m[2], m[1]
    if folder in ("snare", "snare_low"):
        m = re.search(r"__(top|btm|oh)__s\w_(vl\d_rr\d)", n)
        return folder, m[2], m[1]
    if folder == "brush":
        m = re.search(r"_(vl\d+_rr\d)_(top|btm)", n)
        return "brush", m[1], m[2]
    if folder == "clap":
        m = re.search(r"clap_(person\d|stack)_(rr\d)", n)
        return ("clap_group" if m[1] == "stack" else "clap"), f"{m[1]}_{m[2]}", "main"
    if folder == "snap":
        m = re.search(r"(snap|handclap)_(.*)", n)
        return ("snap" if m[1] == "snap" else "clap_dry"), m[2], "main"
    if folder == "hat":
        m = re.search(r"__(oh)_hh_(closed|half|open|pedal)_(.*)", n)
        if not m:
            return None
        return "hat" if m[2] == "closed" else "hat_" + m[2], m[3], m[1]
    if folder == "shaker":
        m = re.search(r"Shake1([DU])_(rr\d)_(Close|Mid)", n)
        return {"D": "shaker", "U": "shaker_up"}[m[1]], m[2], m[3].lower()
    if folder == "tambourine":
        return "tambourine", re.search(r"vl\d_rr\d", n)[0], "main"
    if folder == "mallet":
        m = re.search(r"__(bdrum\d?)_(muted_)?([pmf]+)_(rr\d)", n)
        return ("mallet_muted" if m[2] else "mallet", f"{m[1]}_{m[3]}_{m[4]}", "main") if m else None


def level(x, sr, start, seconds=0.4):
    seg = x[start : start + int(seconds * sr)]
    return float(10 * np.log10(np.mean(np.square(seg)) + 1e-12))


def build(raw, folder):
    repo, inside, lic, what, credit = SOURCES[folder]
    out = OUT / folder
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    pitched = folder in TONAL
    for f in sorted((raw / folder).iterdir()):
        if f.suffix not in (".wav", ".flac"):
            continue
        key = tonal(folder, f.name) if pitched else drum(folder, f)
        if key is None:
            continue
        x, sr = sf.read(f, always_2d=True)
        name = f.name.replace("Samples__", "")
        row = {"file": name, "sr": sr}
        if pitched:
            midi, layer, take, part = key
            low = 440 * 2 ** ((midi - 69) / 12) * 0.6
            y = signal.sosfiltfilt(signal.butter(2, low, "high", fs=sr, output="sos"), x, axis=0)
            on = onset(y, sr)
            if folder == "bass_upright" and unsteady(y[on:], sr, midi, start=0.06, length=1.0) > 10:
                print("  partials disagree about the pitch, left out:", f.name)
                continue
            slow = folder == "strings"
            c = cents_off(y[on:], sr, midi, bar=folder in BARS, start=0.8 if slow else 0.06, length=4.0 if slow else 1.0)
            if c is None or abs(c) > 60:
                print("  pitch not confirmed, left out:", f.name, c)
                continue
            row |= {"midi": midi, "layer": layer, "take": take, "part": part, "cents": round(c, 2), "onset": on, "level": round(level(y, sr, on + (int(1.0 * sr) if slow else 0), 2.0 if slow else 0.4), 2)}
        else:
            sound, take, mic = key
            row |= {"sound": sound, "take": take, "mic": mic, "onset": onset(x, sr)}
        shutil.copyfile(f, out / name)
        rows.append(row)
    (out / "index.json").write_text(json.dumps(rows, indent=0) + "\n")
    text = f"# {folder}\n\n{what[0].upper() + what[1:]}.\n\n- Source: {GH}{repo} ({inside})\n- License: {lic}\n- Credit: {credit}\n"
    text += "- Credit required: " + ("yes, the line above\n" if lic.startswith("CC BY") else "no; given as a courtesy\n")
    if folder == "strings":
        text += "- The library's Readme also asks (does not require) that the raw samples not be sold.\n"
    text += "- Fetched 21 Dec 2026. Files are unmodified copies, some renamed with their folder.\n- `index.json` holds this project's own measurements of each file (pitch, onset, level).\n"
    (out / "README.md").write_text(text)
    print(folder, len(rows), "files")


TONAL = ["bass_electric", "bass_upright", "piano_soft", "piano_upright", "rhodes", "vibraphone", "marimba", "glockenspiel", "strings"]
BARS = {"vibraphone", "marimba", "glockenspiel"}

if __name__ == "__main__":
    raw = Path(sys.argv[1])
    for folder in sys.argv[2:] or SOURCES:
        build(raw, folder)
