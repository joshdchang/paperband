"""The recorded instruments and places, kept as release files because git can't hold them.

soundings banks                 what is here, what is missing, and the licence of each
soundings banks get [NAME ..]   fetch and check them (all that are missing if none is named; "instruments" is everything but the songs' own recordings)
soundings banks pack [NAME ..]  pack what is here and note its checksum in banks/manifest.json
soundings banks send [NAME ..]  upload the packs to the release

A pack is one bank (field, drums, band ..) or one song's own recordings (song-look-no-hands: its found/ and stems/). Anybody can fetch them; only sending needs a login. They are public, so a pack holds
what the song uses and nothing it was only tried with: folders called unused and original stay here, and so does everybody's own singing (private/, git-ignored, never packed)."""
import hashlib
import json
import shutil
import subprocess
import sys
import urllib.request

from . import BANKS, ROOT

MANIFEST, PACKS, RELEASE = ROOT / "banks/manifest.json", ROOT / "build/packs", "banks-1"
THERE = f"https://github.com/joshdchang/soundings/releases/download/{RELEASE}"
HERE_ONLY = ("__pycache__", "unused", "original")  # folders that are never packed
OWN = ("found", "stems")  # what a song keeps for itself and git doesn't


def homes():
    """name -> (folder it is unpacked in, what goes in the pack)"""
    out = {p.name: (BANKS, [p.name]) for p in sorted(BANKS.iterdir()) if p.is_dir() and p.name != "tools"}
    for song in sorted(ROOT.glob("songs/*")):
        if have := [k for k in OWN if (song / k).is_dir() and any((song / k).iterdir())]:
            out["song-" + song.name] = (song, have)
    return out


def book():
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pack(names):
    PACKS.mkdir(parents=True, exist_ok=True)
    have, rows = homes(), book()
    for name in names or have:
        base, parts = have[name]
        out = PACKS / f"{name}.tar.zst"
        subprocess.run(["tar", "--sort=name", "--mtime=2026-12-22", "--owner=0", "--group=0", *(f"--exclude={k}" for k in HERE_ONLY), "-I", "zstd -10 -T4", "-cf", str(out), "-C", str(base), *parts], check=True)
        rows[name] = dict(size=out.stat().st_size, sha256=digest(out), files=sum(1 for k in parts for p in (base / k).rglob("*") if p.is_file() and not set(p.relative_to(base).parts) & set(HERE_ONLY)))
        MANIFEST.write_text(json.dumps(rows, indent=1, sort_keys=True) + "\n")
        print(f"{name:32s} {rows[name]['size'] / 1e6:7.1f} MB  {rows[name]['files']} files", flush=True)


def send(names):
    if subprocess.run(["gh", "release", "view", RELEASE], cwd=ROOT, capture_output=True).returncode:
        subprocess.run(["gh", "release", "create", RELEASE, "--title", "Recorded instruments", "--notes", "Fetched by `soundings banks get`. Sources and licences: banks/README.md."], cwd=ROOT, check=True)
    for name in names or book():
        subprocess.run(["gh", "release", "upload", RELEASE, "--clobber", str(PACKS / f"{name}.tar.zst")], cwd=ROOT, check=True)
        print("sent", name, flush=True)


def where(name):
    return ROOT / "songs" / name.removeprefix("song-") if name.startswith("song-") else BANKS


def get(names):
    rows = book()
    here = homes() if BANKS.is_dir() else {}
    for name in [k for k in rows if k not in here and not (names and k.startswith("song-"))] if names in ([], ["instruments"]) else names:
        PACKS.mkdir(parents=True, exist_ok=True)
        out = PACKS / f"{name}.tar.zst"
        if not out.exists() or digest(out) != rows[name]["sha256"]:
            with urllib.request.urlopen(f"{THERE}/{out.name}", timeout=60) as far, open(out, "wb") as near:
                shutil.copyfileobj(far, near, 1 << 20)
        assert digest(out) == rows[name]["sha256"], f"{name} did not arrive whole: try again"
        where(name).mkdir(parents=True, exist_ok=True)
        subprocess.run(["tar", "-I", "zstd", "-xf", str(out), "-C", str(where(name))], check=True)
        print("have", name, flush=True)


def show(_):
    here = homes()
    for name, row in sorted(book().items()):
        print(f"{name:32s} {row['size'] / 1e6:7.1f} MB  {'here' if name in here else 'missing: soundings banks get ' + name}")
    if new := set(here) - set(book()):
        print("here but not packed:", " ".join(sorted(new)))


if __name__ == "__main__":
    what, *names = sys.argv[1:] or ["show"]
    dict(show=show, get=get, pack=pack, send=send).get(what, show)(names)
