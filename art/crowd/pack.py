# Packs the crowd for the web (public/dh/people.bin, ppl_<n>.webp) and leaves some still poses for the baked shadows.   python pack.py
import os, json, gzip, numpy as np
from PIL import Image
HOME = os.path.expanduser('~').replace('\\', '/'); WORK = os.environ.get('DH_WORK', HOME + '/.runo/lab/dh/'); P = WORK + 'ppl/'; R = os.environ.get('RBX', HOME + '/.runo/ref/bt/rbx/'); TO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/dh/'); os.makedirs(TO, exist_ok=True)
C = np.load(P + 'clips.npz'); NB = len(C['names']); KEEP = ['cheer1', 'cheer3', 'cheer4', 'clap1', 'clap2', 'film', 'wave1', 'wave2', 'idle', 'look', 'talk', 'sit1', 'sit2', 'sit3']; LIVE = {'cheer1', 'cheer3', 'cheer4', 'clap1', 'clap2', 'wave1', 'wave2'}
def norm(q): return q / np.linalg.norm(q, axis=-1, keepdims=True)
def loop(k, sex):
    q, p, dt = C[f'{sex}_{k}_q'].copy(), C[f'{sex}_{k}_p'], float(C[f'{sex}_{k}_dt']); st = 1 if k in LIVE else 2; q, p = q[::st], p[::st]; dt *= st
    for i in range(1, len(q)): s = np.sign((q[i] * q[i - 1]).sum(-1, keepdims=True)); q[i] *= np.where(s == 0, 1, s)
    n = len(q); best = None
    if n <= 30: a, L = 0, n - 5
    else:
        mv = np.abs(np.diff(q[:, [9 - 0, 8, 7, 14, 15, 16]], axis=0)).sum((1, 2)) if True else 0
        for L in range(16, 27):
            for a in range(0, n - L - 4):
                d = np.abs(q[a:a + 4] - q[a + L:a + L + 4]).sum() / 4 + 3 * np.abs(p[a] - p[a + L]).sum(); e = mv[a:a + L].mean(); s = d - (4.0 if k in LIVE else .3) * e
                if best is None or s < best[0]: best = (s, a, L)
        _, a, L = best
    Q, X = q[a:a + L].copy(), p[a:a + L].copy(); m = min(4, len(q) - a - L)
    for i in range(m): t = (i + 1) / (m + 1); Q[i] = norm(q[a + L + i] * (1 - t) + q[a + i] * t); X[i] = p[a + L + i] * (1 - t) + p[a + i] * t
    return norm(Q), X, dt
clips = []; blob = []
for sex in 'mf':
    for k in KEEP: Q, X, dt = loop(k, sex); clips.append(dict(k=k, sex=sex, n=len(Q), dt=round(dt, 3))); clips[-1]['Q'], clips[-1]['X'] = Q, X; print(sex, k, len(Q), round(dt * len(Q), 1), 's')
def mat(q): w, x, y, z = np.moveaxis(q, -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1), np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1), np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], -2)
def fk(d, Q, x):
    M = mat(Q); pos = np.zeros((NB, 3)); bn, par = d['bones'], d['parent']
    for b in range(NB): pos[b] = x if par[b] < 0 else pos[par[b]] + M[par[b]] @ (bn[b] - bn[par[b]])
    return M, pos
def pose(d, li, Q, x): M, pos = fk(d, Q, x); v = d[f'v{li}']; w = d[f'w{li}']; return np.einsum('vb,vbi->vi', w, np.einsum('bij,vbj->vbi', M, v[:, None] - d['bones'][None]) + pos[None])
who = []; st = {k: [] for k in ('pos', 'nor', 'uv', 'sk')}; idx = []; vat = iat = 0; D = [np.load(P + f'p{i}.npz') for i in range(12)]
for i, d in enumerate(D):
    J = json.load(open(P + f'p{i}.json')); lod = []
    for li in range(3):
        v, n, u, m, w, f = (d[f'{k}{li}'] for k in 'vnumwf'); u = u.copy(); kind = np.array([0 if 'body' in x else 1 if 'head' in x else 2 for x in J['mats']])[m]; u = np.where(np.abs(u - .5).max(1, keepdims=True) > .5, u % 1, u)
        # body on the left half; head above, hair cards below on the right (v up)
        U = np.where((kind == 0)[:, None], u * [.5, 1.], np.where((kind == 1)[:, None], u * [.5, .6875] + [.5, .3125], u * [.5, .3125] + [.5, 0])); o = np.argsort(-w, axis=1)[:, :2]; ww = np.take_along_axis(w, o, 1); ww = ww[:, 0] / ww.sum(1)
        st['pos'].append(np.round(np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) * 8192).astype(np.int16)); st['nor'].append(np.concatenate([np.round(np.stack([n[:, 0], n[:, 2], -n[:, 1]], 1) * 127), kind[:, None]], 1).astype(np.int8)); st['uv'].append(np.round(np.clip(U, 0, 1) * 65535).astype(np.uint16)); st['sk'].append(np.stack([o[:, 0], o[:, 1], np.round(ww * 255), np.zeros(len(v))], 1).astype(np.uint8)); idx.append(f.ravel().astype(np.uint16)); lod.append([vat, len(v), iat, f.size]); vat += len(v); iat += f.size
    fold = R + J['src'] + '/'; pre = J['mats'][0].split('_')[0]; body = Image.open(fold + pre + '_body_color.tga').convert('RGB').resize((512, 512), Image.LANCZOS); head = Image.open(fold + pre + '_head_color.tga').convert('RGB').resize((512, 352), Image.LANCZOS); S = Image.new('RGBA', (1024, 512), (60, 45, 35, 0)); S.paste(body, (0, 0)); S.paste(head, (512, 0)); a = np.asarray(S).copy(); a[:, :512, 3] = 255; a[:352, 512:, 3] = 255
    if os.path.exists(fold + pre + '_opacity_color.tga'):
        h = np.asarray(Image.open(fold + pre + '_opacity_color.tga').convert('RGBA').resize((512, 160), Image.LANCZOS)); a[352:, 512:] = h
    Image.fromarray(a).save(TO + f'ppl_{i}.webp', quality=72, exact=True, method=6); who.append(dict(sex='m' if i < 8 else 'f', lod=lod, bones=[[round(float(x), 4) for x in (b[0], b[2], -b[1])] for b in d['bones']], h=round(float(d['v0'][:, 2].max()), 3)))
par = D[0]['parent'].tolist(); assert all(d['parent'].tolist() == par for d in D)
head = dict(names=C['names'].tolist(), par=par, who=who, clips=[{k: c[k] for k in ('k', 'sex', 'n', 'dt')} for c in clips], v=vat, i=iat)
# turn the movements to y-up: (w, x, y, z) -> (x, z, -y, w)
cq = np.concatenate([np.round(np.stack([c['Q'][..., 1], c['Q'][..., 3], -c['Q'][..., 2], c['Q'][..., 0]], -1) * 32767).astype(np.int16).reshape(-1, 4) for c in clips]); cp = np.concatenate([np.round(np.stack([c['X'][:, 0], c['X'][:, 2], -c['X'][:, 1]], -1) * 8192).astype(np.int16) for c in clips])
pad = lambda b: b + b'\0' * (-len(b) % 4); hd = pad((lambda s: s + b' ' * (-len(s) % 4))(json.dumps(head, separators=(',', ':')).encode())); raw = len(hd).to_bytes(4, 'little') + hd + b''.join(pad(np.concatenate(st[k]).tobytes()) for k in ('pos', 'nor', 'uv', 'sk')) + pad(np.concatenate(idx).tobytes()) + pad(cq.tobytes()) + pad(cp.tobytes()); open(TO + 'people.bin', 'wb').write(gzip.compress(raw, 9)); print('verts', vat, 'tris', iat // 3, 'KB', os.path.getsize(TO + 'people.bin') >> 10, 'pictures', sum(os.path.getsize(TO + f'ppl_{i}.webp') for i in range(12)) >> 10)
# still poses for the shadows
S = {}; stand = [c for c in range(len(clips)) if not clips[c]['k'].startswith('sit')]; sit = [c for c in range(len(clips)) if clips[c]['k'].startswith('sit')]; rng = np.random.default_rng(3)
for kind, L, n in (('stand', stand, 26), ('sit', sit, 6)):
    for j in range(n): c = clips[L[j % len(L)]]; a = [x for x in range(12) if who[x]['sex'] == c['sex']]; d = D[a[int(rng.integers(len(a)))]]; f = int(rng.integers(c['n'])); v = pose(d, 1, c['Q'][f], c['X'][f] - (np.array([0, 0, c['X'][f][2] - .10]) if kind == 'sit' else 0)); S[f'{kind}{j}_v'] = v.astype(np.float32); S[f'{kind}{j}_f'] = d['f1']
    S['n_' + kind] = n
np.savez(P + 'still.npz', **S); v = S['stand0_v']; print('pose', v.min(0).round(2), v.max(0).round(2), S['sit0_v'].min(0).round(2), S['sit0_v'].max(0).round(2))
