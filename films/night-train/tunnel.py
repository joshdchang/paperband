"""The inside of a tunnel: nothing, going past fast."""
import math, numpy as np
from press import f32, W, H, _x, _y, _cloud, EARTH
def wall(l):
    q = _y + 10 * np.sin(_y / 80.); r = _x + l * 5200; n = .5 + .5 * np.sin(r / 900. + np.sin(_y / 33.) * 3) * np.sin(_y / 61. + r / 4000.); lamp = ((l * 1.15) % 1.) * 3.4 - .6; flare = np.exp(-(((_x / W) - 1.4 + lamp) / .16) ** 2) * np.exp(-((_y - 250) / 120.) ** 2)
    tone = .012 + .05 * n ** 3 + .55 * flare; z = np.full((H, W), 1.7, f32); return dict(lum=(tone / 1.5).astype(f32), cut=(q / 34.).astype(f32), run=(r / 240.).astype(f32), z=z, what=np.full((H, W), EARTH, np.int32))
