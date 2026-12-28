# The sky: a photographed one (Poly Haven, CC0) with its sun taken out, turned so that the clouds suit the course.   python sky.py
import cv2, os, numpy as np
HOME = os.path.expanduser('~').replace('\\', '/'); WORK = os.environ.get('DH_WORK', HOME + '/.runo/lab/dh/')
a = cv2.imread(HOME + '/.runo/ref/bt/t/day_2k.hdr', -1)[..., ::-1].astype(np.float32); l = a.max(-1); y, x = np.unravel_index(l.argmax(), l.shape); print(a.shape, 'sun at', x, y, l.max(), 'mean', a[:a.shape[0] // 2].mean((0, 1)))
H, Wd = l.shape; yy, xx = np.mgrid[0:H, 0:Wd]; dx = (xx - x + Wd // 2) % Wd - Wd // 2; r = np.hypot(dx * np.cos((.5 - y / H) * np.pi), yy - y) / H; top = np.percentile(l[: H // 2], 97); s = np.minimum(1, top / np.maximum(l, 1e-6)); a *= s[..., None]
# the horizon side below is left as a soft blue-grey
low = a[H // 2 - 12:H // 2 - 4].mean((0, 1)); a[H // 2:] = low * np.linspace(1, .5, H - H // 2)[:, None, None]
g = a.mean(-1, keepdims=True); a = g + (a - g) * .72; el = np.clip(1 - np.arange(H)[:, None, None] / (H / 2), 0, 1); a = a * (1 + .5 * np.exp(-el * 7)); a = a / a[: H // 2].mean() * 2.3; roll = int(os.environ.get('ROLL', '0')); a = np.roll(a, roll, 1); print('up', a[: H // 4].mean((0, 1)), 'low', a[H // 4:H // 2].mean((0, 1)))
cv2.imwrite(WORK + 'art/sky.hdr', a[..., ::-1].astype(np.float32))
