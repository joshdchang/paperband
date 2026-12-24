"""What the film stock does: light spilling warm round the bright parts, a little more colour, darker blues, a fine still grain.   finish.py IN.png ... (writes IN_f.jpg beside it)"""
import sys, cv2, numpy as np
def grade(im, n=0):
    a = im.astype(np.float32) / 255; h = a.shape[0] / 1080; lum = a @ np.array([.07, .72, .21], np.float32); hot = np.clip((lum - .72) / .28, 0, 1)[..., None] * a; g = cv2.GaussianBlur(hot, (0, 0), 14 * h) * .20 + cv2.GaussianBlur(hot, (0, 0), 60 * h) * .12; a = 1 - (1 - a) * (1 - np.clip(g * np.array([.62, .82, 1.], np.float32), 0, 1))  # BGR: the halo is orange
    a = a + .16 * (a * a * (3 - 2 * a) - a); m = a.mean(2, keepdims=True); a = m + (a - m) * 1.14; lo = 1 - np.clip(m * 2.4, 0, 1); a = a + lo * np.array([.035, .008, -.006], np.float32); q = np.random.default_rng(n); s = cv2.GaussianBlur(q.standard_normal(a.shape[:2]).astype(np.float32), (0, 0), .6); a = a + (s / s.std() * .0055)[..., None]; return (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
if __name__ == "__main__":
    for f in sys.argv[1:]: cv2.imwrite(f.rsplit(".", 1)[0] + "_f.jpg", grade(cv2.imread(f)), [1, 95])
