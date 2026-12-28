# The course as numbers: a line of half-metre points with heading, height, width and floor, the jump over the
# street, and the hill round it. Everything else (houses, walls, light, the rider's physics) is laid along this line.
#   python way.py       draws the plan
import math, json, os
import numpy as np
HOME = os.path.expanduser('~').replace('\\', '/')
WORK = os.environ.get('DH_WORK', HOME + '/.runo/lab/dh/')
DS = .5
# name, metres, degrees to the left, fall per 100 m, half width, floor, ground behind the left wall, behind the right wall
# floors: h start house, w planks, c concrete, p red pavers, s pavers with stone bands and cobbles, a asphalt
PLAN = [
    ('house', 6, 0, 0, 1.9, 'h', -1.5, 2.2), ('plank1', 15, 0, 15, 1.8, 'w', -2.6, 2.6), ('plank2', 14, 33, 14, 1.8, 'w', -2.6, 2.6), ('orange1', 13, -48, 10, 1.75, 'c', 2.4, -2.4), ('orange2', 7, -12, 8, 1.75, 'c', 2.4, -2.0),
    ('ivy1', 11, -40, 9, 1.75, 'p', 2.9, 2.2), ('ivy2', 18, 30, 12, 1.75, 'p', 2.9, 2.2), ('ivy3', 14, -22, 12, 1.8, 'p', 2.8, 2.4),
    ('lane1', 17, 27, 9, 2.0, 'c', 2.4, 3.0), ('lane2', 18, -15, 9, 2.1, 'c', 2.4, 2.4), ('open1', 14, -8, 7, 2.6, 'c', .1, -1.8), ('open2', 20, 0, 6, 2.8, 'c', .1, -2.0),
    ('fair1', 22, 6, 6, 3.0, 'a', 2.6, .1), ('fair2', 27, 0, 6, 3.2, 'a', 2.6, .1), ('bend1', 15, -20, 6, 3.2, 'a', 2.8, .1), ('bend2', 17, 38, 6, 3.2, 'a', 3.0, .1), ('bend3', 10, -18, 6, 2.6, 'a', .1, -.4),
    ('brick1', 12, -15, 9, 1.9, 'p', .1, 2.2), ('brick2', 14, 30, 11, 1.85, 'p', 2.0, 2.2), ('brick3', 14, -24, 12, 1.85, 'p', .1, 2.6),
    ('deep1', 24, -12, 13, 1.85, 'p', 3.0, 3.6), ('deep2', 19, 16, 12, 1.85, 'p', 3.0, 3.6), ('deep3', 13, 0, 9, 2.0, 'p', 2.6, .1),
    ('ramp', 9, 0, 0, 1.9, 'a', -.6, -.6), ('gap', 10.5, 0, 0, 1.9, 'a', -4, -4), ('land', 15, 0, 0, 2.0, 'a', -1.6, -1.6),
    ('steps1', 14, -8, 13, 2.0, 's', 1.0, .1), ('steps2', 20, 36, 14, 2.0, 's', -2.6, .1), ('steps3', 18, -20, 13, 2.0, 's', -2.4, .1), ('steps4', 8, 0, 10, 2.1, 's', -2.0, .1),
    ('pads1', 12, 4, 7, 2.7, 'a', .1, 1.0), ('pads2', 17, 46, 7, 2.8, 'a', .1, 2.0), ('pads3', 15, -38, 7, 2.7, 'a', 1.0, 2.6),
    ('stone1', 21, -48, 6, 3.0, 'a', .1, -2.4), ('stone2', 13, 10, 5, 3.2, 'a', .1, -2.2), ('last', 66, 0, 3.6, 3.9, 'a', .1, .1), ('out', 58, 0, 1.0, 4.1, 'a', .1, .1)]
# small ramps on the way: metre, length of the way up, height, half width
KICK = [(186.0, 5.5, .8, 1.5)]
kick = lambda t: t * t * (1.5 - .5 * t)  # how the small ramp bends upwards
START_H, TOP = math.radians(-35), 62.0
SUN_H, SUN_E = math.radians(66), math.radians(50)
SUN = np.array([math.sin(SUN_H) * math.cos(SUN_E), -math.cos(SUN_H) * math.cos(SUN_E), math.sin(SUN_E)])  # towards the sun, z up
clamp = lambda x, a=0., b=1.: min(b, max(a, x))
soft = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(clamp((x - a) / (b - a)))


class Way:
    def __init__(s):
        turn, fall, W, F, GL, GR, N, s.mark = [], [], [], [], [], [], [], {}
        at = 0
        for name, m, t, f, w, fl, gl, gr in PLAN:
            n = round(m / DS); s.mark[name] = (at * DS, (at + n) * DS); at += n
            turn += [math.radians(t) / n] * n; fall += [f / 100 * DS] * n; W += [w] * n; F += [fl] * n; GL += [gl] * n; GR += [gr] * n
        n = s.n = at; s.L = n * DS
        def blur(a, r, k=3):
            a = np.array(a, float)
            for _ in range(k):
                c = np.concatenate([[0], np.cumsum(a)]); i = np.arange(n); p, q = np.maximum(0, i - r), np.minimum(n, i + r + 1); a = (c[q] - c[p]) / (q - p)
            return a
        turn, fall, s.W = blur(turn, 5), blur(fall, 8), blur(W, 4); s.F = F; s.GL, s.GR = blur(GL, 3, 2), blur(GR, 3, 2)
        r0, r1 = s.mark['ramp']; g0, g1 = s.mark['gap']; l0, l1 = s.mark['land']; s.lip, s.touch, s.foot, s.r0 = g0, g1, l1, r0
        X, Y, Z, H = (np.zeros(n + 1) for _ in range(4)); x, y, z, h = 0., 0., TOP, START_H; H[0] = h
        i0, i1, i2, i3 = (round(q / DS) for q in (r0, g0, g1, l1))
        # the ramp climbs 1.6 m; the landing begins 4 m under the lip and falls three in ten
        up = lambda t: 1.6 * t * t * (1.55 - .55 * t)
        for i in range(n):
            X[i], Y[i], Z[i], H[i] = x, y, z, h; h += turn[i]; x += math.sin(h) * DS; y -= math.cos(h) * DS
            if i < i0 or i >= i3: z -= fall[i]
            elif i < i1: z = Z[i0] + up((i + 1 - i0) / (i1 - i0)) - .01 * (i + 1 - i0) * DS
            elif i < i2: z = Z[i1] - 4.0 * (i + 1 - i1) / (i2 - i1)
            else: t = (i + 1 - i2) * DS / (l1 - l0); z = Z[i2] - 4.05 * (t - .16 * t * t) / .84
        X[n], Y[n], Z[n], H[n] = x, y, z, h; s.X, s.Y, s.Z, s.H, s.K = X, Y, Z, H, np.append(turn, 0) / DS
        s.g0 = Z[i0]; s.street = s.g0 - 9.6; s.terrace = Z[i3] + .25  # levels round the jump
        s.finish = s.mark['last'][1] - 6; s.start = 1.9

    def i(s, m): f = clamp(m / DS, 0, s.n - .0001); k = int(f); return k, f - k
    def lerp(s, a, m): k, t = s.i(m); return a[k] + (a[min(k + 1, len(a) - 1)] - a[k]) * t
    def z(s, m): return s.lerp(s.Z, m)
    def h(s, m): return s.lerp(s.H, m)
    def half(s, m): return s.lerp(s.W, m)
    def at(s, m, d=0., up=0.):
        """A point m along, d to the left, up above the road; flat (level) directions."""
        h = s.h(m); o = m if m < 0 else m - s.L if m > s.L else 0
        return np.array([s.lerp(s.X, m) + math.cos(h) * d + math.sin(h) * o, s.lerp(s.Y, m) + math.sin(h) * d - math.cos(h) * o, s.z(m) + up])
    def near(s, x, y):
        """Distance along and across for points anywhere (arrays)."""
        P = np.stack([s.X, s.Y], 1); q = np.stack([np.ravel(np.asarray(x, float)), np.ravel(np.asarray(y, float))], 1); k = np.empty(len(q), int); dist = np.empty(len(q))
        P32, q32 = P.astype(np.float32), q.astype(np.float32)
        for a in range(0, len(q), 3000): e = (q32[a:a + 3000, None, 0] - P32[None, :, 0]) ** 2 + (q32[a:a + 3000, None, 1] - P32[None, :, 1]) ** 2; k[a:a + 3000] = i = e.argmin(1); dist[a:a + 3000] = np.sqrt(e[np.arange(len(i)), i])
        a = s.H[k]; d = (q[:, 0] - P[k, 0]) * np.cos(a) + (q[:, 1] - P[k, 1]) * np.sin(a); return k * DS, d, dist


W = Way()
# --- the hill: a slope to the sea, held in place along the course
CELL = 2.0
def hill():
    x0, x1, y0, y1 = W.X.min() - 230, W.X.max() + 190, W.Y.min() - 210, W.Y.max() + 190; xs, ys = np.arange(x0, x1, CELL), np.arange(y0, y1, CELL); X, Y = np.meshgrid(xs, ys); nx, ny = len(xs), len(ys)
    s, d, dist = W.near(X, Y); s, d, dist = (q.reshape(X.shape) for q in (s, d, dist)); k = np.minimum((s / DS).astype(int), W.n - 1); half = W.W[k]; Zp = W.Z[k]
    u = np.array([math.sin(math.radians(-112)), -math.cos(math.radians(-112))]); t = X * u[0] + Y * u[1]
    te = W.X[-1] * u[0] + W.Y[-1] * u[1]; P = 63 * (1 - t / (te + 95)) ; e = np.array([W.X[-1], W.Y[-1]]); e /= np.hypot(*e); rt = X * e[1] - Y * e[0]; P -= .0016 * np.maximum(0, rt - 18) ** 2 + .0042 * np.maximum(0, -rt - 62) ** 2; P += 2.2 * np.sin(X * .021 + 1) * np.sin(Y * .017) + 1.2 * np.sin(X * .05) * np.cos(Y * .043 + 2)
    # the hill drops away on the left of the first half and on the right of the fair street, so roofs and the sea lie below the rider
    st_ = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); drop = Zp - .30 * np.maximum(0, dist - 9) - .0011 * np.maximum(0, dist - 45) ** 2
    wl = np.where(d > 0, 1 - st_(175, 275, s), np.maximum(st_(24, 34, s) * (1 - st_(56, 72, s)), st_(128, 142, s) * (1 - st_(275, 315, s)))); P = P * (1 - wl) + np.minimum(P, drop) * wl
    side = np.where(d > 0, W.GL[k], W.GR[k]); a = np.abs(d); Z = Zp + side; fix = np.zeros(X.shape, bool); fix |= dist < half + 5; Z = np.where(a < half + .6, Zp - .5, Z)
    # the street under the jump, and the square beyond it
    e0 = W.at(W.lip + 1.0); h = W.h(W.lip); f = np.array([math.sin(h), -math.cos(h)]); l = np.array([math.cos(h), math.sin(h)]); al = (X - e0[0]) * f[0] + (Y - e0[1]) * f[1]; ac = (X - e0[0]) * l[0] + (Y - e0[1]) * l[1]
    st = (al > -1) & (al < 9.5) & (np.abs(ac) < 46); sq = (al >= 9.5) & (al < 27) & (np.abs(ac) < 17); up = (al <= -1) & (al > -13) & (np.abs(ac) < 15); Z[up] = np.where(np.abs(ac[up]) < 2.4, W.g0 - .5, W.g0 - .15); Z[st] = W.street - .3; Z[sq] = W.terrace - .6; fix |= st | sq | up
    # the square by the sea at the very end lies level
    h2 = W.H[-1]; ax = (X - W.X[-1]) * math.sin(h2) - (Y - W.Y[-1]) * math.cos(h2); cx = (X - W.X[-1]) * math.cos(h2) + (Y - W.Y[-1]) * math.sin(h2); en = (ax > -2) & (ax < 52) & (np.abs(cx) < 40); Z[en] = W.Z[-1] - .7; fix |= en
    F = np.where(fix, Z, P); free = ~fix; w = np.clip((dist - 10) / 60, 0, 1) ** 2 * .06 + .0004
    for sc in (8, 4, 2, 1):  # coarse to fine smoothing, pulled softly to the general slope
        for _ in range(260 if sc > 1 else 160):
            A = (np.roll(F, sc, 0) + np.roll(F, -sc, 0) + np.roll(F, sc, 1) + np.roll(F, -sc, 1)) / 4; F = np.where(free, A * (1 - w) + P * w, F)
    F[[0, -1]] = P[[0, -1]]; F[:, [0, -1]] = P[:, [0, -1]]; return xs, ys, F, (s, d, dist)


_h = None
def ground(x, y):
    """Height of the hill at one place."""
    global _h
    if _h is None:
        c = WORK + 'hill.npz'
        if os.path.exists(c) and os.path.getmtime(c) > os.path.getmtime(__file__): z = np.load(c); _h = (z['xs'], z['ys'], z['F'])
        else: xs, ys, F, _ = hill(); np.savez(c, xs=xs, ys=ys, F=F); _h = (xs, ys, F)
    xs, ys, F = _h; u, v = clamp((x - xs[0]) / CELL, 0, len(xs) - 1.001), clamp((y - ys[0]) / CELL, 0, len(ys) - 1.001); i, j = int(u), int(v); a, b = u - i, v - j; return (F[j, i] * (1 - a) + F[j, i + 1] * a) * (1 - b) + (F[j + 1, i] * (1 - a) + F[j + 1, i + 1] * a) * b


if __name__ == '__main__':
    from PIL import Image, ImageDraw
    ground(0, 0); xs, ys, F = _h; g = np.gradient(F); sh = np.clip(150 - (g[1] * SUN[0] + g[0] * SUN[1]) * 60, 20, 255); im = np.stack([sh, sh, np.where(F < 0, 255, sh * .8)], -1).astype(np.uint8)[::-1]; im = Image.fromarray(im).resize((len(xs) * 3, len(ys) * 3)); dr = ImageDraw.Draw(im); pt = lambda p: ((p[0] - xs[0]) / CELL * 3, (ys[-1] - p[1]) / CELL * 3 + 3)
    C = dict(h='black', w='orange', c='gray', p='red', s='brown', a='blue')
    for m in np.arange(0, W.L, 1.): dr.line([pt(W.at(m, W.half(m))), pt(W.at(m, -W.half(m)))], fill=C[W.F[W.i(m)[0]]], width=2)
    for n, (a, b) in W.mark.items(): p = pt(W.at(a, 14)); dr.text(p, f'{n} {a:.0f} z{W.z(a):.0f}', fill='black')
    im.save(WORK + 'plan.png'); print('length', W.L, 'finish', W.finish, 'lip', W.lip, 'z', W.Z[0], W.Z[-1], 'street', W.street, 'g0', W.g0, 'terrace', W.terrace, 'hill', F.min(), F.max(), im.size)
