# Packs the baked hill for the web:  python pack.py fill | world | tex | ride | sky
import sys, os, json, gzip, math, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from way import W, WORK, KICK, DS, ground
from tex import PBR, NORM
TO = os.path.join(HERE, '../../public/dh/'); os.makedirs(TO + 't', exist_ok=True); SIZE = 2048; SUN_E = 20 / math.pi; TOP = 6.0
MAT = PBR + ['win', 'signs', 'leaf', 'metal', 'dark', 'wire', 'cable']
enc = lambda a, top=TOP: np.clip(np.sqrt(np.maximum(a, 0) / top) * 255 + .5, 0, 255).astype(np.uint8)


def fill():
    """Spread the light of every chart into the gaps, so that cleaning sees no black."""
    import cv2
    g = np.load(WORK + 'geo.npz'); T = g['L1'][g['F1']]; out = {}
    def mask(n, ox=0, oy=0, big=None):
        m = np.zeros((n, n), np.uint8); t = T * (big or n) - [ox, oy] - .5; ok = (t.max(1) > 0).all(1) & (t.min(1) < n).all(1); [cv2.fillConvexPoly(m, np.round(q * 16).astype(np.int32), 1, shift=4) for q in t[ok]]; return m
    def pull(b, w):
        ex = (...,) + (None,) * (b.ndim - 2)
        if b.shape[0] <= 4: return b / np.maximum(w, 1e-6)[ex]
        h = b.shape[0] // 2; d = b.reshape(h, 2, h, 2, *b.shape[2:]).sum((1, 3)); e = w.reshape(h, 2, h, 2).sum((1, 3)); s = np.minimum(1, 1 / np.maximum(e, 1e-6)); low = pull(d * s[ex], e * s); return b + cv2.resize(low, (h * 2, h * 2), interpolation=cv2.INTER_LINEAR) * (1 - np.minimum(w[ex], 1))
    m = mask(SIZE); np.save(WORK + 'mask.npy', m); w = (m > 0).astype(np.float32); A = np.maximum(np.load(WORK + 'l_sky.npz')['map'].astype(np.float32) + np.load(WORK + 'l_bounce.npz')['map'].astype(np.float32), 0).clip(0, TOP); out['A'] = pull(A * w[..., None], w); print('A', A.mean(), out['A'].mean(), out['A'].max())
    S = np.load(WORK + 'l_sun.npz')['map']
    for q in range(4): i, j = q % 2, q // 2; m = mask(SIZE, i * SIZE, j * SIZE, SIZE * 2); np.save(WORK + f'mask{q}.npy', m); w = (m > 0).astype(np.float32); a = np.maximum(S[j * SIZE:(j + 1) * SIZE, i * SIZE:(i + 1) * SIZE].astype(np.float32), 0); out[f'S{q}'] = pull(a * w, w); print('S', q, a.mean(), out[f'S{q}'].mean())
    np.savez(WORK + 'fill.npz', **{k: v.astype(np.float16) for k, v in out.items()})


def reach(P):
    """How near the rider's eye ever comes to these points."""
    s, d, dist = W.near(P[:, 0], P[:, 1]); k = np.minimum((s / DS).astype(int), W.n); half = W.W[np.minimum(k, W.n - 1)]; z = W.Z[k] + 1.5; fly = (s > W.lip - 2) & (s < W.touch + 4); z = np.where(fly, np.clip(P[:, 2], W.Z[k] + 1.2, W.z(W.lip) + 2.5), z); return np.hypot(np.maximum(0, dist - half * .55), P[:, 2] - z)


def high(P):
    """How high above the road or the ground a point is (0..6 m): walls are dirty at the foot."""
    s, d, dist = W.near(P[:, 0], P[:, 1]); k = np.minimum((s / DS).astype(int), W.n); half = W.W[np.minimum(k, W.n - 1)]; near = dist < half + 1.6; h = np.full(len(P), 6.)
    h[near] = P[near, 2] - W.Z[k[near]]; m = ~near & (dist < 15); h[m] = [P[i, 2] - ground(P[i, 0], P[i, 1]) for i in np.where(m)[0]]; return np.clip(h, 0, 6)


def split(V, F, X):
    """Cut long edges near the road, so that the wide lens can bend them. X: other values at the corners."""
    for turn in range(5):
        e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); L = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1); long = L > .5
        if not long.any(): break
        far = np.full(len(e), 1e9); ids = np.where(long)[0]; mid = (V[e[ids, 0]] + V[e[ids, 1]]) / 2; far[ids] = np.minimum.reduce([reach(mid), reach(V[e[ids, 0]]), reach(V[e[ids, 1]])]) if len(ids) else 0; cut = L > np.maximum(.55, .42 * far); cut &= long
        if not cut.any(): break
        n = len(F); se = np.sort(e, axis=1); key = se[:, 0].astype(np.int64) * len(V) + se[:, 1]; u, inv = np.unique(key[cut], return_inverse=True); a, b = u // len(V), u % len(V); base = len(V); V = np.concatenate([V, (V[a] + V[b]) / 2]); X = [np.concatenate([x, (x[a] + x[b]) / 2]) for x in X]; new = np.full(3 * n, -1); new[cut] = base + inv; M = new.reshape(3, n).T; c = (M >= 0); k = c.sum(1); out = [F[k == 0]]
        f, m = F[k == 3], M[k == 3]; out += [np.stack(t, 1) for t in ((f[:, 0], m[:, 0], m[:, 2]), (m[:, 0], f[:, 1], m[:, 1]), (m[:, 2], m[:, 1], f[:, 2]), (m[:, 0], m[:, 1], m[:, 2]))]
        for r in range(3): # one cut edge, or two: turn the triangle so that the odd edge comes first
            i = [r, (r + 1) % 3, (r + 2) % 3]; q = (k == 1) & c[:, r]; f, m = F[q][:, i], M[q][:, i]; out += [np.stack((f[:, 0], m[:, 0], f[:, 2]), 1), np.stack((m[:, 0], f[:, 1], f[:, 2]), 1)]; q = (k == 2) & ~c[:, r]; f, m = F[q][:, i], M[q][:, i]; out += [np.stack((f[:, 0], f[:, 1], m[:, 1]), 1), np.stack((f[:, 0], m[:, 1], m[:, 2]), 1), np.stack((m[:, 2], m[:, 1], f[:, 2]), 1)]
        F = np.concatenate(out)
    return V, F, X


def world():
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    g, J = np.load(WORK + 'geo.npz'), json.load(open(WORK + 'hill.json')); sun = np.array(J['sun']); sky, bo, su = (np.load(WORK + f'l_{k}.npz') for k in ('sky', 'bounce', 'sun')); vA, vS = sky['skin'].astype(np.float32) + bo['skin'].astype(np.float32), su['skin'].astype(np.float32); secs = {}; n0 = n1 = 0
    for m in (1, 0):
        F = g[f'F{m}']; lo = F.min(1); order = np.argsort(lo, kind='stable'); F = F[order]; lo = lo[order]
        for p in J['parts']:
            if p['m'] != m: continue
            a, b = p['at'], p['at'] + p['n']; f = F[np.searchsorted(lo, a):np.searchsorted(lo, b)] - a; V, N, U, Wr, L, T = (g[f'{k}{m}'][a:b].astype(float) for k in 'VNUWLT'); lay = p['lay']; mid = MAT.index(lay); n0 += len(f); lit = np.zeros((len(V), 4))
            if m and lay == 'signs' and p['sec'] != 'far': # covers that ended up under the crown of the road got no light at all: leave them out
                pic = np.load(WORK + 'clean.npz')['A']; h_, w_ = pic.shape[:2]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]]); _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(V), len(V))), directed=False); q = L[f].mean(1); far_ = W.near(V[f[:, 0], 0], V[f[:, 0], 1])[0] > 10
                got = pic[np.clip((q[:, 1] * h_).astype(int), 0, h_ - 1), np.clip((q[:, 0] * w_).astype(int), 0, w_ - 1)].reshape(len(f), -1).max(1); best = np.zeros(lab.max() + 1); np.maximum.at(best, lab[f[:, 0]], got); gone = (best[lab[f[:, 0]]] < .04) & (N[f][:, :, 2] > .9).all(1) & far_
                if gone.any(): print('unlit covers left out in', p['sec'], int(gone.sum()), 'faces', float(best.min())); f = f[~gone]
                if not len(f): continue
            if lay != 'leaf':
                e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]]); k, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(V), len(V))), directed=False); mn = np.full((k, 2), 1e9); np.minimum.at(mn, lab, U); U = U - np.floor(mn)[lab] if lay not in ('win', 'signs') else U
            if not m: cos = np.clip(N @ sun, 0, 1); lit = np.concatenate([vA[a:b], np.where(cos > .02, vS[a:b] / SUN_E / np.maximum(cos, .06), 0)[:, None]], 1)
            if lay not in ('leaf', 'wire', 'cable', 'wild'): V, f, (N, U, Wr, L, T, lit) = split(V, f, [N, U, Wr[:, None], L, T, lit]); Wr = Wr[:, 0]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
            n1 += len(f); T = np.concatenate([np.round(np.clip(T, 0, 1.99) * 128), np.round(high(V) / 6 * 255)[:, None]], 1).astype(np.uint8); W4 = np.round(np.clip(Wr, 0, 1) * 127) if lay != 'leaf' else np.round(Wr)
            if m: l0 = np.round(np.clip(L, 0, 1) * 65535).astype(np.uint16); L0 = np.stack([l0[:, 0] & 255, l0[:, 0] >> 8, l0[:, 1] & 255, l0[:, 1] >> 8], 1).astype(np.uint8)
            else: L0 = np.concatenate([enc(lit[:, :3]), np.clip(lit[:, 3:] * 255, 0, 255).astype(np.uint8)], 1)
            # things painted or laid on the ground win against it by a hair
            lift = 1 if lay in ('signs',) or (lay == 'dark' and N[:, 2].mean() > .8) or (lay == 'asphalt' and T.mean() > 215) else 0
            kind = 1 if lay == 'leaf' else 2 if lay in ('wire', 'cable') else 0; item = (kind, V, N, U, W4, T, np.full(len(V), mid + 64 * lift + 128 * m), L0, f)
            if p['sec'] != 'far': secs.setdefault(p['sec'], []).append(item); continue
            c = V[f].mean(1); tile = np.floor(c[:, 0] / 90).astype(int) * 1000 + np.floor(c[:, 1] / 90).astype(int)
            for t in np.unique(tile): q = f[tile == t]; ids = np.unique(q); new = np.full(len(V), -1); new[ids] = np.arange(len(ids)); secs.setdefault(f'f{t}', []).append((kind, *(x[ids] for x in item[1:8]), new[q]))
    st = {k: [] for k in ('pos', 'nor', 'uv', 'tin', 'l0', 'idx')}; info = []; at = i0 = 0
    for s in sorted(secs):
        L = sorted(secs[s], key=lambda t: t[0]); P = np.concatenate([x[1] for x in L]); P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1); lo, hi = P.min(0), P.max(0); org = np.round((lo + hi) / 2, 2); k = 2 ** math.floor(math.log2(32000 / np.abs(P - org).max())); k = min(k, 1024); part = [i0]
        for kind in range(3):
            for kd, V, N, U, W4, T, mid, L0, f in L:
                if kd != kind: continue
                Q = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1); M = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1); top = U.max() if len(U) else 0
                if top > 63.9: print('wide', s, MAT[mid[0] & 63], top)
                st['pos'].append(np.concatenate([np.round((Q - org) * k), mid[:, None]], 1).astype(np.int16)); st['nor'].append(np.concatenate([np.round(M * 127), W4[:, None]], 1).astype(np.int8)); st['uv'].append(np.round(np.clip(U, 0, 63.9) * (1024 if (mid[0] & 63) not in (23, 24, 25) else 32768)).astype(np.int64).clip(0, 65535).astype(np.uint16)); st['tin'].append(T); st['l0'].append(L0); st['idx'].append((f + at).astype(np.int32).ravel()); at += len(V); i0 += f.size
            part.append(i0)
        info.append(dict(n=s, i=part, o=org.tolist(), k=k, lo=lo.round(2).tolist(), hi=hi.round(2).tolist()))
    print('triangles', n0, '->', n1); st = {k: np.concatenate(v) for k, v in st.items()}; blob = []
    # planes of byte-wise differences pack far better than the plain numbers
    for k in ('pos', 'nor', 'uv', 'tin', 'l0', 'idx'):
        a = st[k].reshape(len(st[k]), -1)
        for i in range(a.shape[1]):
            d = np.diff(a[:, i].astype(np.int64), prepend=0)
            if a.dtype.itemsize == 1: blob.append((d & 255).astype(np.uint8).tobytes())
            else: d = (d << 1) ^ (d >> 63); blob += [((d >> (8 * b)) & 255).astype(np.uint8).tobytes() for b in range(4 if k == 'idx' else 3)]
    # light over the road and round the people
    P6 = lambda q, i, j: enc((sky[q][i:j].astype(np.float32) + bo[q][i:j].astype(np.float32)).reshape(-1, 3, 3).mean(1)); ns, nr = J['nskin'], J['nroad']; nc = len(J['crowd']); v3 = lambda a: np.clip(a.astype(np.float32).reshape(-1, 3).mean(1) / SUN_E / sun[2] * 255, 0, 255).astype(np.uint8)
    road = P6('skin', ns, ns + nr * 3); rib = v3(su['fine']); pe = P6('peep', 0, nc * 18); ps = v3(su['peep'][nc * 18:]); [blob.append(x.tobytes()) for x in (road, rib, pe, ps)]; r3 = lambda a, n=3: [round(float(x), n) for x in a]
    way = dict(ds=DS, x=r3(W.X), y=r3(W.Z), z=r3(-W.Y), h=r3(W.H, 4), k=r3(W.K, 5), w=r3(W.W), f=''.join(W.F), kick=KICK, lip=W.lip, touch=W.touch, foot=W.foot, ramp=W.r0, start=W.start, finish=W.finish, len=W.L, mark={k: list(v) for k, v in W.mark.items()}, bales=J['bales'])
    crowd = [[round(c[0], 2), round(c[2], 2), round(-c[1], 2), round(c[3], 2), dict(stand=0, sit=1, marshal=2)[c[4]], c[5]] for c in J['crowd']]
    head = json.dumps(dict(v=at, i=i0, sec=info, mat=MAT, norm=[MAT.index(k) for k in NORM], top=TOP, sun=[sun[0], sun[2], -sun[1]], road=[len(road) // 18, 3], rib=J['nrib'], way=way, crowd=crowd), separators=(',', ':')).encode(); raw = len(head).to_bytes(4, 'little') + head + b''.join(blob); open(TO + 'world.bin', 'wb').write(gzip.compress(raw, 9)); print('verts', at, 'tris', i0 // 3, 'raw', len(raw) >> 10, 'KB packed', os.path.getsize(TO + 'world.bin') >> 10, 'KB', 'chunks', len(info))
    # light pictures: colour of the shade, and where the sun gets through
    import cv2
    c = np.load(WORK + 'clean.npz'); nz = np.clip(g['N1'] @ sun, 0, 1); T = g['L1'][g['F1']]; big = np.zeros((SIZE * 2, SIZE * 2), np.uint8)
    for q in range(4):
        i, j = q % 2, q // 2; cosmap = np.zeros((SIZE, SIZE), np.float32); t = T * SIZE * 2 - [i * SIZE, j * SIZE] - .5; ok = (t.max(1) > 0).all(1) & (t.min(1) < SIZE).all(1)
        for p, k in zip(t[ok], g['F1'][ok][:, 0]): cv2.fillConvexPoly(cosmap, np.round(p * 16).astype(np.int32), float(nz[k]), shift=4, lineType=8)
        cosmap = np.where(np.load(WORK + f'mask{q}.npy') > 0, cosmap, cv2.dilate(cosmap, np.ones((5, 5)))); big[j * SIZE:(j + 1) * SIZE, i * SIZE:(i + 1) * SIZE] = np.clip(np.where(cosmap > .02, c[f'S{q}'].astype(np.float32) / SUN_E / np.maximum(cosmap, .06), 0) * 255, 0, 255)
    im = Image.fromarray(enc(c['A'].astype(np.float32))[::-1]); im.save(TO + 'la.avif', quality=84, subsampling='4:4:4', speed=4); im.resize((1024, 1024), Image.BOX).save(TO + 'la_s.avif', quality=82, subsampling='4:4:4', speed=4); im = Image.fromarray(big[::-1]); im.save(TO + 'lb.avif', quality=72, speed=5); im.resize((2048, 2048), Image.BOX).save(TO + 'lb_s.avif', quality=74, speed=5); print({n: os.path.getsize(TO + n + '.avif') >> 10 for n in ('la', 'la_s', 'lb', 'lb_s')})


def tex():
    tot = {'': 0, '_s': 0}; op = lambda p, m='RGB': Image.open(p).convert(m)
    def put(im, name, sizes, q, **k):
        for tag, s in sizes: p = TO + f't/{name}{tag}.avif'; im.resize((s, s), Image.LANCZOS).save(p, quality=q, speed=4, **k); tot[tag] += os.path.getsize(p)
    for i, k in enumerate(PBR): put(op(WORK + f'tex/{k}_d.png'), f'{i}d', (('', 1024), ('_s', 512)), 62); put(op(WORK + f'tex/{k}_n.png'), f'{i}n', (('', 512), ('_s', 256)), 66, subsampling='4:4:4')
    n = len(PBR); w = op(WORK + 'art/win.png'); put(w, f'{n}d', (('', 1024), ('_s', 512)), 66); r = np.asarray(op(WORK + 'art/win_r.png', 'L').resize((1024, 1024))); put(Image.fromarray(np.stack([np.full_like(r, 128), np.full_like(r, 128), r], -1)), f'{n}n', (('', 512), ('_s', 256)), 60, subsampling='4:4:4'); put(op(WORK + 'art/signs.png'), 'signs', (('', 2048), ('_s', 1024)), 66)
    c, m = np.asarray(op(WORK + 'art/leaf_c.png')).reshape(16, 512, 512, 3), np.asarray(op(WORK + 'art/leaf_n.png')).reshape(16, 512, 512, 3); put(Image.fromarray(np.concatenate([np.concatenate(c[r * 4:r * 4 + 4], 1) for r in range(4)])), 'leafc', (('', 2048), ('_s', 1024)), 60); put(Image.fromarray(np.concatenate([np.concatenate(m[r * 4:r * 4 + 4], 1) for r in range(4)])), 'leafn', (('', 2048), ('_s', 1024)), 66, subsampling='4:4:4')
    print('pictures', {k: v >> 10 for k, v in tot.items()}, 'KB')


def ride():
    """The bicycle and the arms: planes of small numbers, like the hill."""
    g = np.load(WORK + 'ride.npz'); part = g['P'].astype(int); o = np.argsort(part, kind='stable'); inv = np.empty(len(o), int); inv[o] = np.arange(len(o)); V, N, C, M, T, A = (g[k][o].astype(float) for k in 'VNCMTA'); part = part[o]; F = inv[g['F']]; F = F[np.argsort(part[F[:, 0]], kind='stable')]
    b = np.concatenate([np.round(np.clip(C, 0, 1) ** (1 / 2.2) * 255), part[:, None], np.round(np.concatenate([M, np.clip(T[:, None] / 2, 0, 1), np.clip(A[:, None], 0, 1)], 1) * 255)], 1).astype(np.uint8)
    pos = np.round(np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1) * 16384).astype(np.int16); nor = np.round(np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1) * 127).astype(np.int8); key = np.concatenate([pos.astype(np.int64), nor, b], 1); u, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True); rank = np.argsort(first); new = np.empty(len(rank), int); new[rank] = np.arange(len(rank)); back = new[back.ravel()]; keep = first[rank]; print('ride verts', len(V), '->', len(keep)); pos, nor, b, F = pos[keep], nor[keep], b[keep], back[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    out = []
    for a, w in ((pos, 2), (F.reshape(-1, 1), 3)):
        for i in range(a.shape[1]): d = np.diff(a[:, i].astype(np.int64), prepend=0); d = (d << 1) ^ (d >> 63); out += [((d >> (8 * k)) & 255).astype(np.uint8).tobytes() for k in range(3)]
    for a in (nor, b): out += [(np.diff(a[:, i].astype(np.int64), prepend=0) & 255).astype(np.uint8).tobytes() for i in range(a.shape[1])]
    j = lambda q: [[round(float(x), 5) for x in (p[0], p[2], -p[1])] for p in np.asarray(q).reshape(-1, 3)]; head = json.dumps(dict(v=len(pos), i=int(F.size), limb=[j(l) for l in g['limb']], axle=j(g['axle'])[0], top=j(g['top'])[0], dir=j(g['dirn'])[0], bar=j(g['bar'])[0], R=float(g['R'])), separators=(',', ':')).encode(); raw = len(head).to_bytes(4, 'little') + head + b''.join(out); open(TO + 'ride.bin', 'wb').write(gzip.compress(raw, 9)); print('ride', len(pos), F.size // 3, os.path.getsize(TO + 'ride.bin') >> 10, 'KB')


def sky():
    import cv2
    for tag, w in (('', 2048), ('_s', 1024)):
        a = cv2.imread(WORK + 'art/sky.hdr' if os.path.exists(WORK + 'art/sky.hdr') else WORK + 'sky.hdr', cv2.IMREAD_UNCHANGED)[..., ::-1]; a = a[:a.shape[0] // 2]; a = cv2.resize(a, (w, w // 4), interpolation=cv2.INTER_AREA); Image.fromarray(np.clip(np.sqrt(np.clip(a, 0, 12) / 12) * 255 + .5, 0, 255).astype(np.uint8)).save(TO + f'sky{tag}.avif', quality=80, subsampling='4:4:4', speed=4); print('sky', tag, os.path.getsize(TO + f'sky{tag}.avif') >> 10, 'KB', a.mean((0, 1)))


for a in sys.argv[1:]: dict(fill=fill, world=world, tex=tex, ride=ride, sky=sky)[a]()
