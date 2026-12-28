# Laying things along the course: strips, walls, leaves, trees, house fronts, banners, barriers.
import math, random
from kit import *
import kit
from way import W, ground, clamp, soft, KICK
rng = random.Random(7)
px = lambda x, y, w, h, s=2048: (x / s, 1 - (y + h) / s, (x + w) / s, 1 - y / s)
BAN = [px(i % 4 * 512 + 2, i // 4 * 256 + 2, 508, 252) for i in range(12)]; WHITEB = [0, 1, 2, 3, 4, 5, 6, 7, 9]
PIC = dict(chev=px(2, 770, 508, 252), bars=px(514, 770, 508, 252), side=px(1026, 770, 508, 252), start=px(1538, 770, 508, 252), floor=px(0, 1024, 1024, 512), tow0=px(1026, 1026, 252, 1020), tow1=px(1282, 1026, 252, 1020), arch=px(0, 1536, 1024, 128), menu=px(2, 1666, 188, 380), hole=px(194, 1666, 252, 252), grate=px(450, 1666, 252, 124), bunt=px(706, 1666, 312, 124), check=px(448, 1792, 256, 128), awn=px(706, 1794, 312, 124), ten=px(196, 1922, 824, 124))
SHOP = [px(1540, 1028 + i * 128, 504, 120) for i in range(8)]
def col(r, g, b, k=1.0): return tuple(min(2., 2 * k * (v / 255) ** 2.2) for v in (r, g, b))
ORANGE, OCHRE, SALMON, CREAM, YELLOW, PINK, GREY, BRICKY, AMBER = col(208, 134, 58), col(200, 166, 112), col(190, 138, 110), col(210, 198, 172), col(212, 186, 128), col(200, 160, 142), col(168, 162, 150), col(176, 108, 80), col(204, 142, 84)
STONE, PALE, DIRT = col(176, 168, 152), col(206, 200, 186), col(140, 130, 114)
GREEN, BROWN, BLUEG, OLIVE = col(56, 88, 66), col(96, 66, 46), col(70, 92, 104), col(98, 104, 72)
SLATE, SLATEL = (.80, .82, .86), (1.05, 1.06, 1.08)
SEC = lambda s: f'c{int(clamp(s, 0, W.L - .01) // 25):02d}'
lerp = lambda a, b, t: a + (b - a) * t
val = lambda f, s: f(s) if callable(f) else f


def strip(layer, a, b, prof, step=1.0, tint=None, tile=None, flip=False, wear=None, uv=None, sec=None, piece=24., mir=1, base=None):
    """A ribbon along the course; prof(s) gives (left, up) points. mir=-1 lays it out on the right."""
    p0 = a; t = tile or TILE.get(layer, 1)
    while p0 < b - 1e-6:
        p1 = min(b, p0 + piece); p1 = b if b - p1 < 4 else p1; n = max(1, round((p1 - p0) / step)); tab, cum = [], []
        for i in range(n + 1):
            s = p0 + (p1 - p0) * i / n; q = prof(s); z0 = W.z(s) if base is None else base; h = W.h(s); x, y = W.lerp(W.X, s), W.lerp(W.Y, s); tab.append([(x + math.cos(h) * d * mir, y + math.sin(h) * d * mir, z0 + z) for d, z in q]); L = [0.]
            for (d0, z0_), (d1, z1) in zip(q, q[1:]): L.append(L[-1] + math.hypot(d1 - d0, z1 - z0_))
            cum.append(L)
        m = len(tab[0]) - 1; pa, pb = p0, p1
        def fn(u, v, tab=tab, n=n, m=m): return tab[round(u * n)][round(v * m)]
        if uv is None: f = lambda u, v, c=cum, n=n, m=m, pa=pa, pb=pb: ((pa + (pb - pa) * u) / t, c[round(u * n)][round(v * m)] / t)
        else: f = lambda u, v, pa=pa, pb=pb: uv(pa + (pb - pa) * u, v)
        w = (lambda u, v, pa=pa, pb=pb: wear(pa + (pb - pa) * u, v)) if callable(wear) else wear; tt = (lambda u, v, pa=pa, pb=pb: tint(pa + (pb - pa) * u, v)) if callable(tint) else tint
        Pen(sec or SEC((p0 + p1) / 2)).sheet(layer, n, m, fn, uv=f, tint=tt, flip=(mir < 0) != flip, wear=w); p0 = p1


def wall(side, a, b, h, layer, tint=WHITE, thick=.36, cap='trim', ctint=STONE, d=None, base=-.35, step=1.0, out=None, rough=.05, tile=None, wear=.5, lip=.05, ch=.1):
    """A wall beside the road; h above the road, out = where its back meets the ground."""
    e = lambda s: (W.half(s) if d is None else val(d, s)); k = rng.random() * 90
    n = lambda s, z: rough * 2 * (fbm(s * .55 + k, z * .8, 3) - .5)
    def inner(s):
        H = val(h, s); m = max(1, round((H - base) / .9)); return [(e(s) + n(s, base + (H - base) * i / m) + .0 * i, base + (H - base) * i / m) for i in range(m + 1)]
    m0 = max(1, round((max(val(h, a), val(h, b)) - base) / .9))
    def inner(s): H = val(h, s); return [(e(s) + (n(s, i) if 0 < i < m0 or rough > .06 else 0), base + (H - base) * i / m0) for i in range(m0 + 1)]
    strip(layer, a, b, inner, step, tint, tile, mir=side, wear=wear)
    if cap: strip(cap, a, b, lambda s: (lambda H, x: [(x - lip, H - .01), (x - lip, H + ch), (x + thick + lip, H + ch), (x + thick + lip, H - .01)])(val(h, s) + (rough * 1.6 * (noise(s * 1.9, k) - .5) if rough > .06 else 0), e(s)), step, ctint, mir=side, wear=.6)
    if out is not None: strip(layer, a, b, lambda s: [(e(s) + thick, val(h, s)), (e(s) + thick, val(out, s))], step * 2, tint, tile, mir=side, wear=wear)


def at(s, d, z=0): return Vector(W.at(s, d, z))
def frame(s, d, z=0, turn=0.0):
    """Pen whose y looks along the course, x to the right, z up."""
    h = W.h(s) + turn; m = Matrix(((-math.cos(h), math.sin(h), 0), (-math.sin(h), -math.cos(h), 0), (0, 0, 1))).to_4x4(); m.translation = at(s, d, z); return m
def pen(s, d=0, z=0, turn=0.0, tint=WHITE, wear=.35): return Pen(SEC(s), frame(s, d, z, turn), wear, tint)


# ---- leaves
ASP = [1, 1, 1, 1, .66, .667, .844, 2.489, 2.279, 2.337, 2.066, 2.078, 1.221, 3.331, .901, .813]
def card(sec, c, r, up, w, h, lay, nrm, tint=WHITE, shade=(1, 1), flip=False, turned=False):
    b = kit.P.buf(sec, 'leaf'); i0 = len(b['v']); c, r, up = Vector(c), Vector(r), Vector(up)
    for j in (0, 1):
        for i in (-1, 1):
            p = c + r * (i * w / 2) + up * ((j - .5) * h); u = (i * (-1 if flip else 1) + 1) / 2; v = 1 - j if turned else j; n = nrm(p) if callable(nrm) else nrm
            b['v'].append(tuple(p)); b['n'].append(tuple(n)); b['uv'].append((u, v)); b['w'].append(lay); b['c'].append((-1, 0, 0)); b['t'].append(tuple(q * shade[j] for q in tint))
    b['f'] += [(i0, i0 + 1, i0 + 3), (i0, i0 + 3, i0 + 2)]


def rnd3(k=1.0): return Vector((rng.uniform(-k, k), rng.uniform(-k, k), rng.uniform(-k, k)))
def greens(a=.8, b=1.2): k = rng.uniform(a, b); return (k * rng.uniform(.9, 1.1), k, k * rng.uniform(.8, 1.05))


def ivy(side, a, b, z0, z1, dens=3.2, d=None, lays=(9, 9, 7), size=(.55, 1.0), tint=1.0, gap=.42):
    """Leaves hanging over a wall face, thicker where the noise says so."""
    s = a; k = rng.random() * 50
    n = int((b - a) * dens * max(.5, val(z1, a) - val(z0, a)))
    for _ in range(n):
        s = rng.uniform(a, b); lo, hi = val(z0, s), val(z1, s); t = rng.random() ** .75; z = lo + (hi - lo) * t
        if fbm(s * .28 + k, z * .5, 9) < gap + (1 - t) * .16: continue
        e = (W.half(s) if d is None else val(d, s)); w = rng.uniform(*size); out = Vector(W.at(s, 0)) - Vector(W.at(s, side)); out.normalize(); c = at(s, side * (e - .05 - rng.random() * .13), z); r = (Vector((-out.y, out.x, 0)) + rnd3(.35)).normalized(); up = (Vector((0, 0, 1)) + out * rng.uniform(-.5, -.12) + rnd3(.12)).normalized(); lay = rng.choice(lays)
        card(SEC(s), c, r, up, w, w / min(1.3, ASP[lay]) * 1.05, lay, lambda p, o=out: (o + Vector((0, 0, .45)) + rnd3(.25)).normalized(), tuple(q * tint for q in greens(.75, 1.2)), (.75, 1.1), rng.random() < .5, turned=rng.random() < .75)


def hedge(side, a, b, d0, d1, z0, z1, dens=5.5, lays=(9, 9, 8, 7), tint=1.0, pink=0.0, size=(.7, 1.25)):
    """A living mass on top of or behind a wall: dark heart, leaves all over it."""
    f = lambda s: val(z1, s) + .5 * (fbm(s * .4, 3, 5) - .5)
    strip('grass', a, b, lambda s: [(val(d0, s) + .28, val(z0, s)), (val(d0, s) + .22, f(s) - .3), (val(d1, s) - .2, f(s) - .3), (val(d1, s) - .15, val(z0, s))], 1.5, (.16, .2, .12), mir=side)
    per = max(.4, val(z1, a) - val(z0, a)) + max(.5, val(d1, a) - val(d0, a))
    for _ in range(int((b - a) * per * dens)):
        s = rng.uniform(a, b); D0, D1, Z0, Z1 = val(d0, s), val(d1, s), val(z0, s), f(s); hh, ww = Z1 - Z0, D1 - D0; q = rng.random() * (hh + ww); out = Vector(W.at(s, 0)) - Vector(W.at(s, side)); out.normalize()
        if q < hh: d, z, n = D0, Z0 + q, out + Vector((0, 0, .35))
        else: d, z, n = D0 + (q - hh), Z1 - .05, Vector((0, 0, 1)) + out * .3
        c = at(s, side * (d + rng.uniform(-.12, .16)), z + rng.uniform(-.1, .12)); w = rng.uniform(*size); r = (Vector((-out.y, out.x, 0)) + rnd3(.6)).normalized(); up = (Vector((0, 0, 1)) + rnd3(.45)).normalized(); lay = rng.choice(lays); t = tuple(q2 * tint for q2 in greens(.7, 1.25))
        if pink and rng.random() < pink: t, lay = (2.0, .30, 1.05), 9
        card(SEC(s), c, r, up, w, w / min(1.35, ASP[lay]), lay, n.normalized(), t, (.62, 1.12), rng.random() < .5)


def tree(x, y, z, h=8., w=3.4, n=54, kind='broad', sec=None, tint=1.0, lean=.5, seed=None):
    R = random.Random(seed if seed is not None else rng.random()); sec = sec or 'far'; big = n > 45; fine = .60 if big else 1.; n = int(n * 2.3) if big else n; P = Pen(sec); L = Vector((R.uniform(-lean, lean), R.uniform(-lean, lean), 0)); o = Vector((x, y, z)); pine = kind == 'pine'; top = .74 if not pine else .84
    P0 = lambda t: o + Vector((L.x * t * t * 2, L.y * t * t * 2, h * t)); tr = .026 * h; pts = [P0(k / 5 * top) + Vector((R.uniform(-.05, .05), R.uniform(-.05, .05), 0)) * k for k in range(6)]; pts[0].z -= .5
    b = kit.P.buf(sec, 'bark')
    def limb(q, r0, r1, seg=6):
        for i in range(len(q) - 1): P.beam('bark', q[i], q[i + 1], 2 * lerp(r0, r1, i / (len(q) - 1)), 2 * lerp(r0, r1, i / (len(q) - 1)), skip='fb') if seg < 5 else None
        if seg >= 5: tube2(P, q, [lerp(r0, r1, i / (len(q) - 1)) for i in range(len(q))], seg)
    limb(pts, tr * 1.15, tr * .5, 7 if n > 30 else 4); C = P0(.70 if not pine else .92); ry = h * (.34 if not pine else .13); ends = []
    for k in range(7 if n > 30 else 2):
        t = (.32 if not pine else .66) + (top - .34 if not pine else .14) * k / 7; a = k * 2.4 + R.random(); s0 = P0(t); e = s0 + Vector((math.cos(a), math.sin(a), .75 if not pine else .5)) * (w * R.uniform(.5, .8)); e.z = min(e.z, z + h * .93); m = s0.lerp(e, .5) + Vector((0, 0, R.uniform(-.25, .1))); limb([s0, m, e], tr * .38, tr * .1, 5 if n > 30 else 3); ends += [e, m.lerp(e, .5)]
    for k in range(n):
        Y = 1 - 2 * (k + .5) / n; q = math.sqrt(1 - Y * Y); a = k * 2.39996 + R.random() * .5; rr = R.uniform(.52 if big else .68, 1.04); p = C + Vector((math.cos(a) * q * w * rr, math.sin(a) * q * w * rr, Y * ry * rr * (.7 if Y < 0 else 1)))
        if k % 3 == 0: p = p.lerp(ends[k % len(ends)], .5)
        d = Vector(((p.x - C.x) / w, (p.y - C.y) / w, (p.z - C.z) / ry)).length; sz = R.uniform(.52, .78) * w * fine * (1.0 if n > 30 else 1.35) * (.72 if pine else 1); nn = lambda v: (Vector(((v.x - C.x) / w, (v.y - C.y) / w, (v.z - C.z) / (ry * 1.2))).normalized() + Vector((0, 0, .35))).normalized(); f = R.random() * math.pi; sh = clamp(.42 + .45 * d + .2 * Y, .3, 1.1); g = R.uniform(.8, 1.2) * tint
        tn = (g * (1.0 if not pine else .62), g * (1.02 if not pine else .74), g * (.85 if not pine else .62))
        kindof = (0, 1, 5) if (seed or x * 7.31 + y) % 1 < .5 or pine else (2, 3, 6)
        for j in range(2 if n > 30 else 1): a2 = f + j * math.pi / 2; r = Vector((math.cos(a2), math.sin(a2), R.uniform(-.25, .25))).normalized(); u = Vector((-r.y * .5 * R.uniform(-1, 1), r.x * .5 * R.uniform(-1, 1), 1)).normalized(); card(sec, p, r, u, sz * 1.25, sz * 1.15, R.choice(kindof), nn, tuple(q2 * sh for q2 in tn), (.8, 1.1), R.random() < .5)


def bush(x, y, z, w, sec, R):
    C = Vector((x, y, z)); n = 5 if sec == 'far' else 9; g = R.uniform(.7, 1.15); tn = (g * R.uniform(.85, 1.1), g, g * R.uniform(.7, .95))
    for k in range(n):
        a = k * 2.4 + R.random(); q = Vector((math.cos(a), math.sin(a), 0)) * w * R.uniform(.12, .42); p = C + q + Vector((0, 0, w * R.uniform(.16, .4))); f = R.random() * math.pi; nn = lambda v: ((v - C) + Vector((0, 0, w * .45))).normalized()
        card(sec, p, Vector((math.cos(f), math.sin(f), R.uniform(-.2, .2))).normalized(), Vector((R.uniform(-.2, .2), R.uniform(-.2, .2), 1)).normalized(), w * .95, w * .8, R.randrange(4), nn, tn, (.55, 1.1), R.random() < .5)


def tube2(P, pts, rad, seg):
    b = kit.P.buf(P.s, 'bark'); i0 = len(b['v']); run = 0
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]).normalized(); s = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized(); u = s.cross(d); run += (p - pts[i - 1]).length if i else 0
        for j in range(seg + 1): a = TAU * j / seg; n = s * math.cos(a) + u * math.sin(a); b['v'].append(tuple(p + n * rad[i])); b['n'].append(tuple(n)); b['uv'].append((j / seg * max(1, round(rad[0] * 5)), run / 1.4)); b['w'].append(.3); b['c'].append((-1, 0, 0)); b['t'].append((1, 1, 1))
    for i in range(len(pts) - 1):
        for j in range(seg): p, q = i0 + i * (seg + 1) + j, i0 + (i + 1) * (seg + 1) + j; b['f'] += [(p, q + 1, p + 1), (p, q, q + 1)]


# ---- house fronts
def cell(p, layer, X0, X1, Z0, Z1, o, depth=.2, **k):
    x0, x1, z0, z1 = o
    p.wall(layer, X0, Z0, x0, Z1, join=True, **k); p.wall(layer, x1, Z0, X1, Z1, join=True, **k); p.wall(layer, x0, Z0, x1, z0, join=True, **k); p.wall(layer, x0, z1, x1, Z1, join=True, **k)
    for q in (((x1, 0, z1), (x0, 0, z1), (x0, depth, z1), (x1, depth, z1)), ((x0, 0, z0), (x0, depth, z0), (x0, depth, z1), (x0, 0, z1)), ((x1, 0, z0), (x1, 0, z1), (x1, depth, z1), (x1, depth, z0)), ((x0, 0, z0), (x1, 0, z0), (x1, depth, z0), (x0, depth, z0))): p.poly(layer, q, **k)
def pane(i): m = .004; x, y = i % 4 / 4, 1 - (i // 4 + 1) / 4; return (x + m, y + m, x + .25 - m, y + .25 - m)
def pic(p, layer, q, r, **k): u0, v0, u1, v1 = r; p.poly(layer, q, uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)], **k)
def shutter(p, x, z0, z1, w, side, ang, tint):
    m = Pen(p.s, p.m @ Matrix.Translation((x, -.01, z0)) @ (Matrix.Identity(4) if side < 0 else Matrix.Scale(-1, 4, (1, 0, 0))) @ Matrix.Rotation(-ang, 4, 'Z'), .4, tint); m.box('louvre', 0, -.02, 0, w, .02, z1 - z0, skip='')
def flowers(p, x0, x1, y, z, n=9, pink=.5):
    p.box('metal', x0, y - .1, z, x1, y + .1, z + .16, tint=col(120, 70, 50))
    for _ in range(n): c = p.m @ Vector((rng.uniform(x0, x1), y + rng.uniform(-.12, .05), z + rng.uniform(.12, .32))); a = rng.random() * 3; pk = rng.random() < pink; card(p.s, c, (math.cos(a), math.sin(a), 0), (rng.uniform(-.3, .3), rng.uniform(-.3, .3), 1), .42, .34, 9, (p.m.to_3x3() @ Vector((0, -.6, .8))).normalized(), rng.choice([(2., .22, .5), (2., .35, 1.1), (2., .9, .7)]) if pk else greens(), (.8, 1.1))


def window(p, layer, X0, X1, Z0, Z1, w, z0, h, st, lod, kind='w'):
    c = (X0 + X1) / 2; x0, x1, a, b = c - w / 2, c + w / 2, Z0 + z0, Z0 + z0 + h; i = rng.choice(st['pane']); tr = st['trim']
    if lod:
        pic(p, 'win', ((x0, -.02, a), (x1, -.02, a), (x1, -.02, b), (x0, -.02, b)), pane(i))
        for sd in (-1, 1):
            if rng.random() < .88: X = x0 - w / 2 if sd < 0 else x1; p.wall('louvre', X, a, X + w / 2, b, y=-.04, tint=st['shut'])
        return
    cell(p, layer, X0, X1, Z0, Z1, (x0, x1, a, b), tint=st['wall'])
    pic(p, 'win', ((x0, .15, a), (x1, .15, a), (x1, .15, b), (x0, .15, b)), pane(i)); f = .13
    if st.get('surround', 1): [p.box('trim', *q, skip='b', tint=tr) for q in ((x0 - f, -.035, a, x0, .0, b + f), (x1, -.035, a, x1 + f, .0, b + f), (x0, -.035, b, x1, .0, b + f))]
    p.box('trim', x0 - .2, -.12, a - .09, x1 + .2, .03, a, skip='b', tint=tr); shut = rng.random() < st.get('closed', .22); r = rng.random()
    if kind == 'g': [p.tube('metal', [(x0 + w * k / 6, .03, a), (x0 + w * k / 6, .03, b)], .009, 4) for k in range(1, 6)]; return
    if r < .93:
        for sd in (-1, 1): ang = rng.uniform(.0, .06) if shut else rng.uniform(2.5, 3.08) if rng.random() < .9 else rng.uniform(1.2, 2.2); shutter(p, x0 if sd < 0 else x1, a + .01, b - .01, w / 2 - .005, sd, ang, st['shut'])
    if rng.random() < st.get('flower', .22): flowers(p, x0 - .05, x1 + .05, -.2, a - .06)


def awning(p, x0, x1, z, d, r=None, drop=.55, tint=WHITE):
    r = r or PIC['awn']; n = max(2, round((x1 - x0) / 1.3)); u0, v0, u1, v1 = r; w = (x1 - x0) / n
    for i in range(n):
        X = x0 + i * w; pic(p, 'signs', ((X, -d, z - drop), (X + w, -d, z - drop), (X + w, 0, z), (X, 0, z)), r, tint=tint, back=True); pic(p, 'signs', ((X, -d, z - drop - .22), (X + w, -d, z - drop - .22), (X + w, -d, z - drop), (X, -d, z - drop)), (u0, v0, u1, lerp(v0, v1, .3)), tint=tint, back=True)
    for x in (x0 + .06, x1 - .06): p.tube('metal', [(x, -d + .04, z - drop), (x, 0, z - drop - .15)], .014, 4)


def bay(p, layer, k, X0, X1, Z0, Z1, st, lod, zg=0.):
    """One ground-floor bay; zg lifts door sills to the road."""
    w = X1 - X0; c = (X0 + X1) / 2; wt = dict(tint=st['wall'])
    if k == 'w': return window(p, layer, X0, X1, Z0, Z1, 1.0, zg + 1.05, 1.35, st, lod, 'g' if rng.random() < .5 else 'w')
    if k == '.': return p.wall(layer, X0, Z0, X1, Z1, join=True, **wt)
    q = dict(D=1.15, G=2.5, S=min(w - .5, 2.6), R=min(w - .5, 2.4))[k]; h = dict(D=2.35, G=2.45, S=2.5, R=2.6)[k]; x0, x1, a, b = c - q / 2, c + q / 2, Z0, Z0 + zg + h
    cell(p, layer, X0, X1, Z0, Z1, (x0, x1, a, b), depth=.24, **wt); g = Z0 + zg
    if k == 'D': p.wall('door', x0, a, x1, b, y=.2, tint=st['door']); p.box('trim', x0 - .1, -.3, a, x1 + .1, .2, g + .02, skip='b', tint=STONE); [p.box('trim', *s, skip='b', tint=st['trim']) for s in ((x0 - .17, -.05, a, x0, 0, b + .17), (x1, -.05, a, x1 + .17, 0, b + .17), (x0, -.05, b, x1, 0, b + .17))]
    if k == 'G': p.wall('garage' if rng.random() < .6 else 'roller', x0, a, x1, b, y=.18, tint=rng.choice([(1, 1, 1), (1.5, 1.4, 1.2), (.8, 1.05, .9)]))
    if k == 'R': p.wall('roller', x0, a, x1, b, y=.16, tint=rng.choice([col(150, 150, 146), col(96, 104, 98), col(150, 120, 92)])); p.box('metal', x0, .08, b - .25, x1, .2, b, skip='b', tint=col(120, 120, 116))
    if k == 'S':
        pic(p, 'win', ((x0, .2, g + .5), (c, .2, g + .5), (c, .2, b), (x0, .2, b)), pane(rng.choice([9, 5, 11]))); pic(p, 'win', ((c, .2, g), (x1, .2, g), (x1, .2, b), (c, .2, b)), pane(rng.choice([9, 11, 13]))); p.box('door', x0, .12, a, c, .22, g + .5, skip='b', tint=st['door'])
        i = rng.randrange(8); pic(p, 'signs', ((x0 - .1, -.09, b + .1), (x1 + .1, -.09, b + .1), (x1 + .1, -.09, b + .68), (x0 - .1, -.09, b + .68)), SHOP[st.pop('sign', i)]); p.box('metal', x0 - .1, -.085, b + .1, x1 + .1, 0, b + .68, skip='fb', tint=(.3, .3, .3))
        if rng.random() < .72: awning(p, x0 - .15, x1 + .15, b + .06, 1.25, tint=rng.choice([WHITE, (1.4, .5, .4), (.5, .9, .8), (1.3, 1.2, .9)]))


def style(wall=None, layer=None, **k): st = dict(wall=wall or rng.choice([OCHRE, YELLOW, SALMON, CREAM, PINK, ORANGE, OCHRE]), layer=layer or ('peel' if wall is CREAM and rng.random() < .6 else rng.choice(['plaster', 'stain', 'stain'])), trim=rng.choice([PALE, STONE, CREAM]), shut=rng.choice([GREEN, GREEN, BROWN, OLIVE, BLUEG]), door=rng.choice([(1, 1, 1), (.6, .75, .65), (.7, .5, .4)]), pane=rng.choice([[0, 5, 8, 13], [1, 9, 4], [2, 7, 10, 15], [3, 5, 11, 0], [6, 14, 12]])); st.update(k); return st


def house(p, L, D, floors, st, ground_=None, lod=0, zg=lambda x: 0, roof='gable', left=True, right=True, sink=.0, balcony=.25, H0=3.3, H=3.0, back=False):
    """A house: ground_ is a string with one letter per bay. The front runs from x=0 to x=L at y=0."""
    lay = st['layer']; n = max(1, round(L / 2.75)); wt = dict(tint=st['wall']); tr = st['trim']; g = ground_ or ''.join(rng.choice('DwwR') for _ in range(n)); top = H0 + H * (floors - 1); b0 = L / len(g)
    if lod: p.wall(lay, 0, -sink, L, top, **wt); [window(p, lay, L * i / n, L * (i + 1) / n, (H0 + H * (f - 1)) if f else 0, 0, .95, .95, 1.4, st, 1) for f in range(floors) for i in range(n)]
    else:
        for i, k in enumerate(g): z = zg(b0 * (i + .5)); bay(p, lay, k, b0 * i, b0 * (i + 1), -sink, H0, st, 0, z + sink)
        p.box('trim', -.03, -.07, H0 - .1, L + .03, .02, H0 + .06, skip='b', tint=tr)
        for f in range(1, floors):
            z = H0 + H * (f - 1); bal = rng.randrange(n) if rng.random() < balcony else -1
            for i in range(n):
                X0, X1 = L * i / n, L * (i + 1) / n
                if i == bal:
                    c = (X0 + X1) / 2; cell(p, lay, X0, X1, z, z + H, (c - .55, c + .55, z + .08, z + 2.3), **wt); pic(p, 'win', ((c - .55, .15, z + .08), (c + .55, .15, z + .08), (c + .55, .15, z + 2.3), (c - .55, .15, z + 2.3)), pane(rng.choice(st['pane'])))
                    for sd in (-1, 1): shutter(p, c + sd * .55, z + .1, z + 2.28, .54, sd, rng.uniform(2.6, 3.05), st['shut'])
                    p.box('trim', c - .95, -.82, z - .1, c + .95, 0, z + .04, tint=tr); [p.box('trim', c + s * .7 - .07, -.6, z - .35, c + s * .7 + .07, 0, z - .1, skip='b', tint=tr) for s in (-1, 1)]; rail(p, c - .92, c + .92, -.78, z + .04); [p.box('metal', c + s * .92 - .012, -.78, z + .98, c + s * .92 + .012, 0, z + 1.02) for s in (-1, 1)]
                    if rng.random() < .75: flowers(p, c - .85, c + .85, -.88, z + .72, 16)
                else: window(p, lay, X0, X1, z, z + H, .98, .92, 1.45, st, 0)
            if f < floors - 1 and rng.random() < .4: p.box('trim', -.02, -.045, z + H - .07, L + .02, .02, z + H + .05, skip='b', tint=tr)
        x = rng.choice([.12, L - .12]); p.tube('metal', [(x, -.07, -sink), (x, -.07, top + .1)], .045, 6, tint=col(130, 100, 74)); p.extrude('trim', [(0, top - .35), (-.06, top - .3), (-.1, top - .12), (-.24, top - .05), (-.28, top + .06), (0, top + .06)], -.05, L + .05, tint=tr)
        if rng.random() < .3 and floors > 1: X = rng.uniform(.3, L - 1.2); Z = H0 + H * rng.randrange(floors - 1) + .15; p.box('metal', X, -.42, Z, X + .8, -.06, Z + .55, tint=col(196, 194, 186)); p.lathe
    for on, x, sgn in ((left, 0, -1), (right, L, 1)):
        if on:
            q = Pen(p.s, p.m @ Matrix.Translation((x, D if sgn < 0 else 0, 0)) @ Matrix.Rotation(-math.pi / 2 if sgn < 0 else math.pi / 2, 4, 'Z'), p.wear); q.wall(lay, 0, -sink - 1, D, top, **wt)
            for f in range(1 if lod == 0 else 0, floors):
                for i in range(max(1, int(D / 4))): X = D * (i + .5) / max(1, int(D / 4)); window(q, lay, X - 1, X + 1, H0 + H * (f - 1) if f else 0, 0, .9, .95, 1.35, st, 1)
    if back or lod: q = Pen(p.s, p.m @ Matrix.Translation((L, D, 0)) @ Matrix.Rotation(math.pi, 4, 'Z'), p.wear); q.wall(lay, 0, -sink - 1, L, top, **wt)
    o = .45; rs = math.tan(math.radians(st.get('pitch', 19))); hr = (D / 2 + o) * rs; R = Pen(p.s, p.m @ Matrix.Translation((0, 0, top)), .4, st.get('tile', rng.choice([(1, 1, 1), (1.15, .95, .85), (.8, .78, .76), (.95, .85, .8)])))
    zb = .06
    if roof == 'gable':
        R.poly('roof', ((-o, -o, zb), (L + o, -o, zb), (L + o, D / 2, zb + hr), (-o, D / 2, zb + hr))); R.poly('roof', ((L + o, D + o, zb), (-o, D + o, zb), (-o, D / 2, zb + hr), (L + o, D / 2, zb + hr))); p.poly(lay, ((0, D, top), (0, 0, top), (0, D / 2, top + D / 2 * rs)), **wt); p.poly(lay, ((L, 0, top), (L, D, top), (L, D / 2, top + D / 2 * rs)), **wt)
    else:
        i = min(L, D) / 2; hr = (i + o) * rs; a, b, c, d = (-o, -o, zb), (L + o, -o, zb), (L + o, D + o, zb), (-o, D + o, zb); e, f = ((i, D / 2, zb + hr), (L - i, D / 2, zb + hr)) if L >= D else ((L / 2, i, zb + hr), (L / 2, D - i, zb + hr))
        if L >= D: R.poly('roof', (a, b, f, e)); R.poly('roof', (c, d, e, f)); R.poly('roof', (b, c, f)); R.poly('roof', (d, a, e))
        else: R.poly('roof', (a, b, e)); R.poly('roof', (c, d, f)); R.poly('roof', (b, c, f, e)); R.poly('roof', (d, a, e, f))
    if lod < 2: p.poly('door', ((-o, 0, top + zb - .02), (L + o, 0, top + zb - .02), (L + o, -o, top + zb - .02), (-o, -o, top + zb - .02)), tint=(.7, .7, .7)); p.box('door', -o, -o - .03, top + zb - .12, L + o, -o, top + zb + .03, skip='b', tint=(.5, .5, .5)); p.tube('metal', [(-o, -o - .07, top + zb - .03), (L + o, -o - .07, top + zb - .03)], .06, 5, tint=col(130, 100, 74))
    for _ in range(rng.choice([0, 1, 1, 2])): X, Y = rng.uniform(.15, .85) * L, D * rng.choice([.3, .65]); p.box('plaster', X, Y, top, X + .6, Y + .5, top + hr + .7, tint=st['wall'], skip='u'); p.box('roof', X - .08, Y - .08, top + hr + .7, X + .68, Y + .58, top + hr + .8, tint=(.8, .8, .8))


def rail(p, x0, x1, y, z, h=.95, layer='metal', step=.12, tint=col(40, 42, 44)):
    p.box(layer, x0, y - .02, z + h - .035, x1, y + .02, z + h, tint=tint); p.box(layer, x0, y - .012, z + .07, x1, y + .012, z + .095, tint=tint); n = max(2, round((x1 - x0) / step))
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; p.box(layer, x - .007, y - .007, z, x + .007, y + .007, z + h - .03, skip='tu', tint=tint)


def fronts(side, a, b, setback=0., lens=(5, 8), floors=(2, 3), D=9, st=None, gnd=None, H0=3.3, H=3.0, roof=None, gap=0., plinth=GREY, zoff=0.0, **k):
    """A row of houses with their doors on the road."""
    s = a; first = True
    while s < b - 2.2:
        L = min(rng.uniform(*lens), b - s); L = b - s if b - s - L < 3 else L; e = s + L; P0, P1 = at(s, side * (W.half(s) + setback)), at(e, side * (W.half(e) + setback))
        if side < 0: P0, P1 = P1, P0
        x = Vector((P1.x - P0.x, P1.y - P0.y, 0)); LL = x.length; x /= LL; y = Vector((-x.y, x.x, 0)); zz = min(W.z(s), W.z(e)) + zoff; m = Matrix((x, y, Vector((0, 0, 1)))).transposed().to_4x4(); m.translation = (P0.x, P0.y, zz); sl = (P1.z + zoff - zz, P0.z + zoff - zz); p = Pen(SEC((s + e) / 2), m); S = dict(st() if callable(st) else st or style())
        zg = lambda X, z1=P1.z + zoff - zz, z0=P0.z + zoff - zz, LL=LL: z0 + (z1 - z0) * X / LL; fl = rng.randint(*floors); g = (gnd(LL) if callable(gnd) else gnd) if gnd else None; house(p, LL, D, fl, S, g, zg=zg, sink=.4, roof=roof or rng.choice(['gable', 'gable', 'hip']), H0=H0 + max(sl), H=H, **k)
        if plinth: strip('plaster' if rng.random() < .6 else 'curb', s + .03, e - .03, lambda q, P0=P0, m=m, sb=setback: (lambda c: [(c - .035, -.3), (c - .035, .82), (c, .86)])(chord(s, e, q, side, sb)), 1., tuple(v * rng.uniform(.85, 1.1) for v in plinth), mir=side, wear=.8) if 'S' not in (g or '') and 'G' not in (g or '') and 'R' not in (g or '') else None
        s = e + gap; first = False


def chord(s, e, q, side, sb):
    """How far from the middle the straight front between s and e stands at q."""
    A, B, O = at(s, side * (W.half(s) + sb)), at(e, side * (W.half(e) + sb)), at(q, 0); h = W.h(q); n = Vector((math.cos(h) * side, math.sin(h) * side)); d = Vector((B.x - A.x, B.y - A.y)); w = Vector((A.x - O.x, A.y - O.y)); den = n.x * d.y - n.y * d.x
    return (w.x * d.y - w.y * d.x) / den if abs(den) > 1e-6 else W.half(q) + sb


# ---- race things
def banner(side, a, b, d=None, arts=None, z=0., h=1.02, wave=.07, w=2.3, feet=True, face=1):
    n = max(1, round((b - a) / w)); L = (b - a) / n; e = lambda s: (W.half(s) - .22 if d is None else val(d, s))
    for i in range(n):
        s0, s1 = a + i * L + .02, a + (i + 1) * L - .02; r = BAN[rng.choice(arts or WHITEB)]; k = rng.random() * 9; u0, v0, u1, v1 = r; sag = rng.uniform(.0, .06); sec = SEC((s0 + s1) / 2)
        def P(u, v, s0=s0, s1=s1, k=k, sag=sag): s = lerp(s0, s1, u); q = math.sin(u * 7 + k) * .6 + math.sin(u * 15 + k * 3 + v * 2) * .4; return at(s, side * (e(s) + wave * q * (.35 + .65 * math.sin(math.pi * clamp(v * .9 + .05))) + .02 * math.sin(v * 9 + k + u * 4)), z + .06 + (h - sag * math.sin(math.pi * u)) * v)
        U = lambda u, v, sd=side: (lerp(u0, u1, u if sd > 0 else 1 - u), lerp(v0, v1, v)); Pen(sec).sheet('signs', 8, 4, P, uv=U, flip=side < 0, chart=True); Pen(sec).sheet('signs', 8, 4, lambda u, v: Vector(P(u, v)) + (at(lerp(s0, s1, u), side * (e(s0) + .035)) - at(lerp(s0, s1, u), side * e(s0))), uv=lambda u, v: (.27, .93), flip=side > 0, chart=False)
        if feet:
            for s in (s0 + .15, s1 - .15): q = pen(s, side * e(s), z); q.box('dark', -.42, -.09, .0, .28, .09, .07) if side < 0 else q.box('dark', -.28, -.09, .0, .42, .09, .07); q.tube('metal', [(0, 0, 0), (0, 0, h + .08)], .017, 5, tint=(.5, .5, .5))


def barrier(side, a, b, d, z=0.):
    n = max(1, round((b - a) / 2.3)); L = (b - a) / n; T = col(150, 152, 156)
    for i in range(n):
        s0, s1 = a + i * L + .04, a + (i + 1) * L - .04; p0, p1 = at(s0, side * val(d, s0), z), at(s1, side * val(d, s1), z); q = Pen(SEC((s0 + s1) / 2)); up = Vector((0, 0, 1)); q.tube('metal', [p0 + up * .02, p0 + up * 1.02, p0.lerp(p1, .02) + up * 1.08, p0.lerp(p1, .98) + up * 1.08, p1 + up * 1.02, p1 + up * .02], .019, 5, tint=T); q.beam('metal', p0 + up * .2, p1 + up * .2, .02, .025, tint=T)
        for k in range(1, 16): c = p0.lerp(p1, k / 16); q.box('metal', c.x - .006, c.y - .006, c.z + .2, c.x + .006, c.y + .006, c.z + 1.07, skip='tu', tint=T)
        for c in (p0, p1): o = (at(s0, side * (val(d, s0) + 1)) - at(s0, side * val(d, s0))); o.z = 0; q.beam('metal', c - o * .3 + up * .02, c + o * .3 + up * .02, .035, .03, tint=T)


def bale(s, side, tint, d=None, h=1.75, r=.5, turn=0.):
    """A strapped cushion standing on a corner."""
    d = W.half(s) - r * .35 if d is None else d; o = at(s, side * d, -.05); P = Pen(SEC(s)); k = rng.random() * 50; hh = W.h(s) + turn; ax, ay = Vector((math.cos(hh), math.sin(hh), 0)), Vector((math.sin(hh), -math.cos(hh), 0))
    def f(u, v):
        a = u * TAU; c, si = math.cos(a), math.sin(a); e = .55; x = math.copysign(abs(c) ** e, c); y = math.copysign(abs(si) ** e, si); seg = v * 4; dent = 1 - .16 * math.exp(-((seg - round(seg)) * 9) ** 2) * (0 < round(seg) < 4); end = 1 - .4 * clamp((v - .94) / .06) ** 2 - .25 * clamp((.05 - v) / .05); R = r * dent * end * (1 + .10 * (fbm(u * 9 + k, v * 7, 4) - .5) + .05 * math.sin(u * 40 + v * 23 + k)); return o + ax * (x * R) + ay * (y * R * 1.05) + Vector((0, 0, h * v))
    P.sheet('cloth', 26, 26, f, tint=tint, uv=lambda u, v: (u * 5, v * 3.2), flip=True); P.sheet('cloth', 12, 2, lambda u, v: o + ax * (math.cos(u * TAU) * r * .62 * v) + ay * (math.sin(u * TAU) * r * .62 * v) + Vector((0, 0, h - .01 + .04 * (1 - v))), tint=tint, uv=lambda u, v: (u, v), flip=False)
    for i in (1, 2, 3):
        z = h * i / 4; pts = [];
        for j in range(17): q = Vector(f((j % 16) / 16, i / 4)); c = o + Vector((0, 0, z)); w = q - c; pts.append(c + Vector((w.x, w.y, 0)) * 1.03)
        P.sheet('dark', 16, 1, lambda u, v, pts=pts: pts[round(u * 16)] + Vector((0, 0, .06 * v - .03)), tint=(1, 1, 1), chart=False, flip=True)


def pads(side, a, b, seq=('chev', 'chev', 'bars'), d=None, w=2.0, h=1.0, foot=.38):
    e = lambda s: W.half(s) if d is None else val(d, s); n = max(1, round((b - a) / w)); L = (b - a) / n
    for i in range(n):
        s0, s1 = a + i * L + .015, a + (i + 1) * L - .015; r = PIC[seq[i % len(seq)]]; u0, v0, u1, v1 = r; sec = SEC((s0 + s1) / 2); j = rng.uniform(-.015, .02)
        Pen(sec).sheet('signs', 2, 3, lambda u, v, s0=s0, s1=s1, j=j: at(lerp(s0, s1, u), side * (e(lerp(s0, s1, u)) - lerp(foot, .13, v) - j), .02 + h * v), uv=lambda u, v: (lerp(u0, u1, u), lerp(v0, v1, v)), flip=side < 0); Pen(sec).sheet('signs', 2, 1, lambda u, v, s0=s0, s1=s1, j=j: at(lerp(s0, s1, u), side * (e(lerp(s0, s1, u)) - .13 * (1 - v) - j), .02 + h), uv=lambda u, v: (.75 + .2 * u, .57), flip=side < 0)
        for s, f in ((s0, 1), (s1, 0)): q = [at(s, side * (e(s) - foot - j), .02), at(s, side * (e(s)), .02), at(s, side * e(s), .02 + h), at(s, side * (e(s) - .13 - j), .02 + h)]; Pen(sec).poly('signs', q if (f == 1) == (side > 0) else q[::-1], uv=[(.78, .57)] * 4)


def decal(s, d, w, l, r, z=.012, turn=0., layer='signs', tint=WHITE, sub=1):
    p = pen(s, d, 0, turn); u0, v0, u1, v1 = r; f = lambda u, v: p.m @ Vector((lerp(-w / 2, w / 2, u), lerp(-l / 2, l / 2, v), 0))
    def P(u, v): q = f(u, v); ss, dd = s + (v - .5) * l, 0; q.z = W.z(ss) + z; return q
    Pen(SEC(s)).sheet(layer, 1, max(1, round(l / .5)), P, uv=lambda u, v: (lerp(u0, u1, u), lerp(v0, v1, v)), tint=tint, chart=True)


def paint(a, b, d0, d1, tint=(2.0, 2.0, 1.95), z=.030, layer='asphalt'): strip(layer, a, b, lambda s: [(d0 if not callable(d0) else d0(s), z), (d1 if not callable(d1) else d1(s), z)], 1.0, tint, wear=.9, piece=12)
