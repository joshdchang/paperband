"""Build here, render on the Mac's graphics chip, bring the picture home, leave nothing there.  MAC=1 ./blend.sh slice.py ..."""
import os, subprocess, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = "good-dog-render"; HOST = os.environ.get("MAC_HOST") or open(os.path.join(HERE, "out", "mac-host")).read().strip()  # a name ssh knows; kept out of the repo
ENV = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
ON = """
import bpy, sys
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
for d in p.devices: d.use = d.type == "METAL"
S = bpy.context.scene; S.cycles.device = "GPU"; S.cycles.denoising_use_gpu = True; S.render.filepath = sys.argv[-1]; S.render.use_persistent_data = False; bpy.ops.render.render(write_still=True)
"""
def run(*a, t=900): r = subprocess.run(a, env=ENV, capture_output=True, text=True, timeout=t); assert r.returncode == 0, (a[:3], r.stdout[-1500:], r.stderr[-1500:]); return r.stdout
def render(out):
    import bpy
    name = f"job-{os.getpid()}"; t = time.time(); here = os.path.join(os.path.dirname(os.path.abspath(out)), name + ".blend"); bpy.ops.wm.save_as_mainfile(filepath=here, compress=True, copy=True); mb = os.path.getsize(here) / 1e6; ssh = lambda c, **k: run("ssh", "-o", "BatchMode=yes", HOST, c, **k)
    try:
        ssh(f"mkdir -p {DIR} && cat > {DIR}/{name}.py <<'E'\n{ON}\nE"); run("scp", "-q", here, f"{HOST}:{DIR}/{name}.blend"); t1 = time.time(); log = ssh(f"cd {DIR} && caffeinate -i blender -b {name}.blend -P {name}.py -- $PWD/{name}.png 2>&1 | tail -25", t=3000); t2 = time.time()
        try: run("scp", "-q", f"{HOST}:{DIR}/{name}.png", os.path.abspath(out))
        except AssertionError: raise SystemExit(log)
        print(f"mac: {mb:.0f} MB, sent {t1 - t:.0f} s, drawn {t2 - t1:.0f} s", flush=True)
    finally: os.path.exists(here) and os.remove(here); ssh(f"rm -f {DIR}/{name}.blend {DIR}/{name}.py {DIR}/{name}.png; rmdir {DIR} 2>/dev/null; true")
