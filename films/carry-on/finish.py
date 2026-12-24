"""Frames and room sound into the film, and a sheet to look at.   python finish.py -> out/Carry-On.mp4, out/sheet.png"""
import os, subprocess, cv2, numpy as np, story
os.makedirs("out/all", exist_ok=True); last = None
for f in range(story.END):
    p = f"out/frames/{f:04d}.png"; last = p if os.path.exists(p) else last; assert last == p or not story.drawn(f), f"frame {f} is not drawn"
    q = f"out/all/{f:04d}.png"; os.path.lexists(q) and os.remove(q); os.symlink(os.path.abspath(last), q)
subprocess.run("nice ffmpeg -y -v error -framerate 24 -i out/all/%04d.png -i out/sound.wav -c:v libx264 -threads 6 -preset slow -crf 16 -tune grain -maxrate 36M -bufsize 60M -pix_fmt yuv420p -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart out/Carry-On.mp4".split(), check=True)
A = [cv2.resize(cv2.imread(f"out/all/{f:04d}.png"), (480, 270), interpolation=cv2.INTER_AREA) for f in np.linspace(24, story.END - 40, 40).astype(int)]; cv2.imwrite("out/sheet.png", np.vstack([np.hstack(A[i:i + 5]) for i in range(0, 40, 5)]))
