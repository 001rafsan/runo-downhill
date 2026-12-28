# The sixteen cut-out leaf pictures: branches photographed off two scanned trees (Poly Haven, CC0) and the smaller plants of the
# first hills. Colour bleeds past the outline so that far leaves do not get dark edges.      python leaves.py
import os, numpy as np, cv2
from PIL import Image
HOME = os.path.expanduser('~').replace('\\', '/'); WORK = os.environ.get('DH_WORK', HOME + '/.runo/lab/dh/'); OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/photo/')
C = np.asarray(Image.open(OLD + 'leaf_c.webp').convert('RGB')).reshape(16, 512, 512, 3).copy(); N = np.asarray(Image.open(OLD + 'leaf_n.webp').convert('RGB')).reshape(16, 512, 512, 3).copy()
NEW = {0: ('a7', (104, 116, 56)), 1: ('a3', (104, 118, 58)), 2: ('b1', (92, 118, 58)), 3: ('b3', (92, 120, 60)), 5: ('a1', (108, 118, 58)), 6: ('b7', (94, 118, 58))}
def bleed(c, a):
    q = c.astype(np.float32) * a[..., None]; w = a.astype(np.float32); out, W = q.copy(), w.copy()
    for r in (3, 7, 15, 31, 63, 127): b, k = cv2.blur(q, (r, r)), cv2.blur(w, (r, r)); m = (W < .02) & (k > .003); out[m] = (b / np.maximum(k, 1e-4)[..., None])[m] * .02; W[m] = .02
    m = W > 0; r = np.zeros_like(out); r[m] = out[m] / W[m][:, None]; r[~m] = (c * a[..., None]).sum((0, 1)) / a.sum(); return r
for i, (f, want) in NEW.items():
    c = np.asarray(Image.open(WORK + f'leaf/{f}_c.png').convert('RGBA')).astype(np.float32); n = np.asarray(Image.open(WORK + f'leaf/{f}_n.png').convert('RGB')); a = c[..., 3] / 255; l = (c[..., :3] / 255) ** 2.2; m = a > .6
    green = (c[..., 1] > c[..., 0] * .98) & m; k = (np.array(want) / 255) ** 2.2 / l[green].mean(0); g = np.where(green[..., None], l * k, l * k.mean() * .8); g = np.clip(bleed(g, a), 0, 1) ** (1 / 2.2) * 255; C[i] = np.clip(g + .5, 0, 255); N[i, ..., :2] = n[..., :2]; N[i, ..., 2] = np.clip(a * 255 * 1.08, 0, 255); print(i, f, round(float(m.mean()), 2))
Image.fromarray(np.concatenate([C.reshape(-1, 512, 3), N.reshape(-1, 512, 3)[..., 2:]], -1)).save(WORK + 'art/leafs.png'); Image.fromarray(C.reshape(-1, 512, 3)).save(WORK + 'art/leaf_c.png'); Image.fromarray(N.reshape(-1, 512, 3)).save(WORK + 'art/leaf_n.png')
