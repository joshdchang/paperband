"""Frames and sound to a film.   ./blend.sh join.py SHOT OUT.mp4      (ffmpeg works from in here)"""
import sys, glob, subprocess as sp, cv2
from concurrent.futures import ThreadPoolExecutor
from finish import grade
S = sorted(glob.glob(f"out/draw/{sys.argv[1]}/[0-9]*.png")); n = [int(f[-8:-4]) for f in S]; assert n == list(range(n[0], n[0] + len(n))), "frames missing"; h, w = cv2.imread(S[0]).shape[:2]; cv2.setNumThreads(1)
p = sp.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "24", "-i", "-", "-i", "out/sound.wav", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", sys.argv[2]], stdin=sp.PIPE)
with ThreadPoolExecutor(6) as q:
    for im in q.map(lambda a: grade(cv2.imread(a[1]), a[0] // 2), enumerate(S)): p.stdin.write(im.tobytes())
p.stdin.close(); print("joined", len(S), p.wait())
