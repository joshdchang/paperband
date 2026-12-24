"""Pictures and sound together, and a sheet to look at.   python finish.py -> out/All-the-Way-Back.mp4, out/web.mp4, out/sheet.jpg"""
import subprocess, cv2, os, numpy as np, film
P = [f"out/frames-1920/{f:05d}.jpg" for f in range(film.END)]; gone = [p for p in P if not os.path.exists(p)]; assert not gone, (len(gone), gone[:5])
col = "-pix_fmt yuv420p -vf scale=in_range=pc:out_range=tv:out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 224k -shortest -movflags +faststart"
runs = [subprocess.Popen(f"nice ffmpeg -y -v error -framerate {film.FPS} -i out/frames-1920/%05d.jpg -i out/sound.wav -c:v libx264 -threads 6 -preset {q} {col} {o}".split()) for q, o in (("slow -crf 16 -maxrate 32M -bufsize 56M", "out/All-the-Way-Back.mp4"), ("medium -crf 21 -maxrate 10M -bufsize 20M", "out/web.mp4"))]
assert not any(r.wait() for r in runs)
A = [cv2.resize(cv2.imread(P[f]), (480, 270), interpolation=cv2.INTER_AREA) for f in np.linspace(12, film.END - 12, 40).astype(int)]; cv2.imwrite("out/sheet.jpg", np.vstack([np.hstack(A[i:i + 5]) for i in range(0, 40, 5)]), [1, 92])
