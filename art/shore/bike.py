# The bicycle as its rider sees it, and the two gloved arms that hold on to it (hands: Microsoft Rocketbox, MIT, reshaped).
#   blender -b --factory-startup -P bike.py            writes ride.npz ; with SHOT=1 also a picture
# x to the right, y forward, z up; the zero point lies on the ground under the top of the steering axis.
import bpy, bmesh, math, os, sys, random, numpy as np
from mathutils import Vector as V, Matrix, Quaternion
HOME = os.path.expanduser('~').replace('\\', '/'); WORK = os.environ.get('DH_WORK', HOME + '/.runo/lab/dh/'); RBX = os.environ.get('RBX', HOME + '/.runo/ref/bt/rbx/'); pi, sin, cos, tau = math.pi, math.sin, math.cos, 2 * math.pi
bpy.ops.wm.read_factory_settings(use_empty=True); C = bpy.context.scene.collection; rng = random.Random(4); OBS = []
S = V((0, 0, 1.02)); D = V((0, .522, -.853)); F = V((0, .853, .522)); R = .362; AX = S + D * .802 + F * .051; BAR = S + D * -.035 + F * .036
sr = lambda r, g, b: tuple((v / 255) ** 2.2 for v in (r, g, b))
BLACK, CARB, RED, WHITE, GOLD, GUM, PURPLE, BLUE, STEEL, RUB = sr(24, 24, 26), sr(20, 20, 22), sr(206, 22, 24), sr(232, 234, 240), sr(150, 112, 62), sr(140, 88, 58), sr(120, 34, 168), sr(28, 116, 196), sr(170, 172, 176), sr(34, 33, 32)
FRAME, STEER, SLIDE, WHEEL, LEVL, LEVR = range(6)
def keep(me, col, rough, metal, part, name='o', mods=(), smooth=40, mat=None):
    o = bpy.data.objects.new(name, me); C.objects.link(o); [m(o) for m in mods]
    if mat is not None: me.transform(mat)
    me.shade_smooth(); q = o.modifiers.new('e', 'EDGE_SPLIT'); q.split_angle = math.radians(smooth); q.use_edge_sharp = False; o['col'], o['rm'], o['part'] = col, (rough, metal), part; OBS.append(o); return o
bevel = lambda w=.002, n=2: (lambda o: [setattr(o.modifiers.new('b', 'BEVEL'), k, v) for k, v in dict(width=w, segments=n, limit_method='ANGLE').items()])
def mesh(v, f): me = bpy.data.meshes.new('m'); me.from_pydata([tuple(p) for p in v], [], f); me.update(); return me
def tube(pts, r, col, rough, metal, part, seg=14, close=True, squash=1., up=V((0, 0, 1)), n=None, twist=None):
    """A pipe along points; r may change along it."""
    pts = [V(p) for p in pts]
    if n: # a smooth curve through the points
        P = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]; q = []
        for i in range(n + 1): t = i / n * (len(pts) - 1); k = min(int(t), len(pts) - 2); u = t - k; a, b, c, d = P[k:k + 4]; q.append(.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3))
        pts = q
    m = len(pts); rr = r if callable(r) else (lambda t: r); v, f, side = [], [], None
    for i, p in enumerate(pts):
        t = (pts[min(m - 1, i + 1)] - pts[max(0, i - 1)]).normalized(); side = (t.cross(up) if side is None else side - t * side.dot(t)); side = side.normalized() if side.length > 1e-4 else t.orthogonal().normalized(); w = side.cross(t)
        for k in range(seg): a = k / seg * tau; e = rr(i / (m - 1)); v.append(p + side * cos(a) * e + w * sin(a) * e * squash)
    for i in range(m - 1):
        for k in range(seg): a, b = i * seg + k, i * seg + (k + 1) % seg; f.append((a, b, b + seg, a + seg))
    if close: f += [tuple(range(seg)), tuple(range((m - 1) * seg, m * seg))[::-1]]
    f = [q[::-1] for q in f]; return keep(mesh(v, f), col, rough, metal, part)
def box(c, d, col, rough, metal, part, w=.003, m=None, n=2):
    x, y, z = (q / 2 for q in d); v = [V((sx * x, sy * y, sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; M = Matrix.Translation(V(c)) @ (m.to_4x4() if m else Matrix()); return keep(mesh([M @ p for p in v], f), col, rough, metal, part, mods=[bevel(w, n)], smooth=60)
def disc(a, b, r, col, rough, metal, part, seg=24, r2=None): a, b = V(a), V(b); r2 = r2 or r; e = min(.0012, (b - a).length * .2) / (b - a).length; return tube([a, a.lerp(b, e), a.lerp(b, 1 - e), b], lambda t: (r - .0012 if t == 0 else r2 - .0012 if t == 1 else r if t < .5 else r2), col, rough, metal, part, seg, up=V((.3, .2, 1)))
TILT = Matrix((V((1, 0, 0)), F, -D)).transposed()  # local z runs up the steering axis, y looks ahead
def bolt(p, n, r=.0042, part=STEER): p, n = V(p), V(n).normalized(); disc(p, p + n * .0035, r, STEEL, .3, 1, part, 10); disc(p + n * .0036, p + n * .0040, r * .55, BLACK, .6, 0, part, 6)

# ---- wheel
def wheel():
    ax = AX; rt = .0360; mr = R - rt; n = 96; v, f = [], []; prof = [(a, (1.0 if abs(a) < 2.2 else .9)) for a in np.linspace(-2.45, 2.45, 13)]
    for i in range(n):
        q = i / n * tau
        for a, k in prof: rr = mr + cos(a) * rt * .93 * k; v.append(ax + V((sin(a) * rt * .98, cos(q) * rr, sin(q) * rr)))
    m = len(prof); f = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1) for i in range(n) for j in range(m - 1)]; keep(mesh(v, f), sr(30, 29, 28), .92, 0, WHEEL, smooth=80)
    # knobs: pairs in the middle, slanting ones beside them, blocks on the shoulders
    v, f = [], []; N = 62
    def knob(q, a, l, w, h, sk=0.):
        b = len(v)
        for top in (0, 1):
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k = .80 if top else 1.; aa = a + sx * w / rt / 2 * k + sk * sy * .1; qq = q + (sy * l / 2 * k + sk * sx * l * .3) / R; rr = mr + cos(aa) * (rt * .93 + h * top - .002 * (1 - top)); v.append(ax + V((sin(aa) * (rt * .98 + h * top * .9), cos(qq) * rr, sin(qq) * rr)))
        f.extend([(b + 4, b + 5, b + 6, b + 7), (b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)])
    for i in range(N):
        q = i / N * tau
        if i % 2 == 0: [knob(q, s * .20, .014, .0095, .0046) for s in (1, -1)]
        else: [knob(q, s * .16, .011, .0085, .0046, s * .5) for s in (1, -1)]; [knob(q + .02, s * .62, .013, .0085, .0042, s * .9) for s in (1, -1)]
        for s in (1, -1): knob(q + .025 * (i % 2), s * (1.02 + .06 * (i % 2)), .017 if i % 2 else .013, .0095, .0052, s * .3)
    for i in range(1, len(f)): pass
    keep(mesh(v, [q[::-1] for q in f]), RUB, .95, 0, WHEEL, smooth=20)
    # rim, hub, spokes, brake disc
    v, f = [], []; pr = [(-.0165, .312), (-.0165, .297), (-.010, .283), (.010, .283), (.0165, .297), (.0165, .312)]
    for i in range(n):
        q = i / n * tau
        for x, r in pr: v.append(ax + V((x, cos(q) * r, sin(q) * r)))
    m = len(pr); f = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]; keep(mesh(v, f), sr(22, 22, 24), .38, .4, WHEEL, smooth=30)
    disc(ax - V((.052, 0, 0)), ax + V((.052, 0, 0)), .015, BLACK, .35, .8, WHEEL); [disc(ax + V((s * .030, 0, 0)), ax + V((s * .036, 0, 0)), .027, BLACK, .35, .8, WHEEL) for s in (1, -1)]
    for i in range(28): s = 1 if i % 2 else -1; q = i / 28 * tau; q2 = q + (.62 if i % 4 < 2 else -.62); tube([ax + V((s * .032, cos(q2) * .025, sin(q2) * .025)), ax + V((s * .004, cos(q) * .286, sin(q) * .286))], .0011, STEEL, .3, 1, WHEEL, 4, close=False)
    v, f = [], []; k = 72
    for i in range(k):
        q = i / k * tau; w = .006 * (1 if i % 6 < 3 else 0)
        for r in (.074, .100 - w): v += [ax + V((-.0415, cos(q) * r, sin(q) * r)), ax + V((-.0397, cos(q) * r, sin(q) * r))]
    for i in range(k): a, b = i * 4, (i + 1) % k * 4; f += [(a, b, b + 2, a + 2), (a + 1, a + 3, b + 3, b + 1), (a + 2, b + 2, b + 3, a + 3)]
    keep(mesh(v, f), STEEL, .28, 1, WHEEL, smooth=30); [tube([ax + V((-.0406, cos(i / 6 * tau) * .02, sin(i / 6 * tau) * .02)), ax + V((-.0406, cos(i / 6 * tau + .35) * .076, sin(i / 6 * tau + .35) * .076))], .0035, BLACK, .4, .8, WHEEL, 6) for i in range(6)]
wheel()

# ---- fork with two crowns: legs of worn gold, black below
at = lambda x, t, y=0.: S + D * t + F * y + V((x, 0, 0))
for s in (1, -1):
    x = s * .0700; tube([at(x, .012), at(x, .50)], .0202, GOLD, .22, 1, STEER, 28); tube([at(x, .40), at(x, .43), at(x, .47), at(x, .60), at(x, .802, .006)], lambda t: .0265 if t < .3 else .0238 if t < .6 else .021, BLACK, .32, 0, SLIDE, 24); tube([at(x, .388), at(x, .402)], .0245, RUB, .8, 0, SLIDE, 24)
    box(at(x, .802, .030), (.030, .064, .05), BLACK, .35, 0, SLIDE, .008, TILT); disc(at(x - .02 * s, .802, .051), at(x + .022 * s, .802, .051), .0135, BLACK, .3, .6, SLIDE)
    # crowns grip the legs
    for t, h in ((.052, .026), (.205, .032)): disc(at(x, t - h / 2), at(x, t + h / 2), .0272, BLACK, .34, .3, STEER, 28); box(at(x * 1.0, t, -.030), (.017, .016, h * .92), BLACK, .34, .3, STEER, .003, TILT); [bolt(at(x + .0095 * s, t + q, -.030), (s, 0, 0)) for q in (-.007, .007)]
    rubring = [disc(at(x, q), at(x, q + .005), .0218, RUB, .85, 0, STEER, 20) for q in (.075, .082)]
    # caps: a blue dial on the right leg, black on the left
    disc(at(x, .012), at(x, .004), .0205, BLACK, .3, .5, STEER, 28)
    if s > 0: disc(at(x, .004), at(x, -.006), .0182, BLUE, .26, .75, STEER, 28); disc(at(x, -.006), at(x, -.012), .0085, BLUE, .22, .8, STEER, 18); [box(at(x + cos(a) * .0178, -.001, sin(a) * .0178), (.0035, .0035, .009), BLUE, .3, .7, STEER, .0008, TILT @ Matrix.Rotation(a, 3, 'Z')) for a in np.arange(0, tau, tau / 10)]
    else: disc(at(x, .004), at(x, -.004), .0150, BLACK, .25, .6, STEER, 24); disc(at(x, -.004), at(x, -.0075), .006, STEEL, .3, 1, STEER, 12)
for t, h, y0 in ((.052, .024, -.004), (.205, .030, .0)): # the bridge between the legs, arched forward
    for q in (-1, 1): tube([at(q * .046, t, .004), at(q * .025, t, .016), at(0, t, .018)], .0125, BLACK, .34, .3, STEER, 16, squash=h / .025, up=F)
    disc(at(0, t - h / 2, 0), at(0, t + h / 2, 0), .0250, BLACK, .34, .3, STEER, 28)
box(at(0, .15, .045), (.052, .004, .040), sr(236, 236, 238), .4, 0, STEER, .001, TILT) if 0 else None
tube([at(-.0655, .56, .02), at(-.050, .49, .028), at(-.05, .40, .03)], .0035, BLACK, .5, 0, SLIDE, 8, n=10); box(at(-.072, .665, -.045), (.026, .05, .036), BLACK, .35, .4, SLIDE, .005, TILT)  # brake calliper
# ---- stem straight on the upper crown, four bolts in the plate
box(at(0, .022, .018), (.046, .066, .030), BLACK, .30, .4, STEER, .006, TILT, 3); box(at(0, -.014, .046), (.050, .030, .046), BLACK, .30, .4, STEER, .008, TILT, 3); box(at(0, -.036, .050), (.050, .038, .010), BLACK, .28, .4, STEER, .003, TILT)
for x in (-.017, .017):
    for y in (.037, .063): bolt(at(x, -.0412, y), -D)
    bolt(at(x, .0068, -.004), -D)
disc(at(0, .010, 0), at(0, .001, 0), .0155, BLACK, .3, .6, STEER); bolt(at(0, .001, 0), -D, .005)
# ---- the bar: left half bare carbon, right half white
def barpt(x): a = abs(x); k = max(0., min(1., (a - .06) / .13)); k = k * k * (3 - 2 * k); return BAR + V((x, -.055 * max(0., a - .10) / .29 * 1.0 * (a > .10), .022 * k + .016 * max(0., a - .10) / .29))
barr = lambda x: .0172 if abs(x) < .045 else .0172 - (.0172 - .0111) * min(1., (abs(x) - .045) / .15)
for s, c, ro in ((-1, CARB, .3), (1, WHITE, .32)): xs = np.linspace(.0, .388, 40); tube([barpt(s * x) for x in xs], lambda t, s=s: barr(t * .388), c, ro, 0, STEER, 20)
def ring(x, l, r, col, rough, metal, part=STEER, seg=22): return disc(barpt(x - l / 2), barpt(x + l / 2), r, col, rough, metal, part, seg)
for s in (1, -1):
    g0, g1 = .262, .386; n = 30 # grip with ribs
    tube([barpt(s * (g0 + (g1 - g0) * i / 60)) for i in range(61)], lambda t: .0150 + .0009 * (1 if int(t * 60) % 3 else 0) + .0006 * sin(t * 9), GUM, .86, 0, STEER, 24)
    ring(s * (g0 - .004), .012, .0178, BLACK, .34, .5); ring(s * (g0 - .011), .003, .0168, STEEL, .3, 1); [ring(s * (g0 - .017 - .0055 * i), .0036, .0160 - .0004 * i, BLACK if i % 2 else sr(150, 152, 158), .4, .5) for i in range(3)]; ring(s * (g1 + .002), .008, .0172, BLACK, .4, .4)
    # brake: clamp, slim body with its cap, purple blade
    x = s * .218; p = barpt(x); ring(x, .013, .0185, BLACK, .32, .5); box(p + V((0, .024, .004)), (.013, .022, .018), BLACK, .32, .5, STEER, .003); a, b = p + V((-s * .046, .040, .007)), p + V((s * .030, .046, .006)); tube([a, a.lerp(b, .15), a.lerp(b, .85), b], lambda t: .0072 if t in (0., 1.) else .0092, BLACK, .3, .45, STEER, 18); box(a.lerp(b, .42) + V((0, 0, .0085)), (.040, .0135, .004), sr(40, 40, 44), .3, .6, STEER, .0015); [bolt(a.lerp(b, q) + V((0, 0, .0105)), (0, 0, 1), .0024) for q in (.18, .66)]; disc(a - (b - a).normalized() * .010, a, .0052, STEEL, .3, 1, STEER, 10)
    q = p + V((s * .026, .052, .004)); disc(q - V((0, 0, .008)), q + V((0, 0, .010)), .0066, BLACK, .3, .7, STEER, 14)
    L = [q, q + V((s * .022, .012, -.001)), q + V((s * .052, .012, -.003)), q + V((s * .078, .004, -.004)), q + V((s * .092, -.001, -.004)), q + V((s * .101, .006, -.004))]; tube(L, lambda t: .0050 - .0012 * sin(t * pi) + (.0010 if t > .9 else 0), PURPLE, .24, .85, LEVL if s < 0 else LEVR, 12, squash=1.35, n=30)
    [disc(q + V((s * (.050 + .008 * i), .0125 - .0008 * i, -.010)), q + V((s * (.050 + .008 * i), .0125 - .0008 * i, .0042)), .0014, BLACK, .4, .5, LEVL if s < 0 else LEVR, 8) for i in range(3)]
x = .186; p = barpt(x); ring(x, .012, .0170, BLACK, .4, .4); box(p + V((.004, .006, -.026)), (.034, .040, .020), BLACK, .45, .1, STEER, .006); tube([p + V((.012, .02, -.032)), p + V((.030, .010, -.034)), p + V((.044, -.012, -.034))], .0052, sr(44, 44, 48), .5, .1, STEER, 10, squash=.6); tube([p + V((.012, -.008, -.030)), p + V((.028, -.022, -.028)), p + V((.040, -.030, -.026))], .0045, sr(44, 44, 48), .5, .1, STEER, 10, squash=.6)  # gear lever under the bar
box(barpt(-.168) + V((0, .002, .014)), (.018, .02, .012), BLACK, .45, .1, STEER, .004); ring(-.168, .010, .0166, BLACK, .4, .3)
# ---- cables: a loose bow from each lever round to the frame
for pts, r in (([(-.268, .040, .007), (-.31, .046, .010), (-.20, .115, .030), (-.09, .135, .010), (.015, .105, -.05), (.040, -.01, -.12), (.034, -.10, -.17)], .0026), ([(.172, .040, .007), (.13, .058, .018), (.075, .120, .035), (.00, .140, .02), (-.050, .118, -.04), (-.062, .06, -.16), (-.060, .03, -.42)], .0026), ([(.172, .02, -.026), (.12, .062, -.012), (.06, .108, .012), (.01, .118, .0), (-.03, .09, -.06), (-.042, -.01, -.13), (-.036, -.10, -.18)], .0024)):
    P = [barpt(0) * V((0, 1, 1)).x if 0 else V((x, BAR.y + y, BAR.z + z)) for x, y, z in pts]; P[1] = P[0].lerp(P[2], .35) + V((0, .006, .010)); P[0] = P[0]; tube(P, r, sr(14, 14, 15), .42, 0, STEER, 8, n=56)
tube([V((-.268 + .008, BAR.y + .036, BAR.z + .02)), V((-.245, BAR.y + .038, BAR.z + .02))], .0036, STEEL, .3, 1, STEER, 8) if 0 else None

# ---- red frame going back between the knees
hd = [at(0, .066), at(0, .19)]; tube([hd[0], hd[1]], .0262, RED, .16, 0, FRAME, 28); tube([at(0, .066), at(0, .078)], .0285, BLACK, .4, .3, FRAME, 28); tube([at(0, .178), at(0, .19)], .0295, BLACK, .4, .3, FRAME, 28)
a = at(0, .105, -.012); P = [a, a + V((0, -.08, -.030)), a + V((0, -.24, -.115)), a + V((0, -.46, -.235)), a + V((0, -.70, -.34))]; tube(P, lambda t: .0335 - .004 * t, RED, .14, 0, FRAME, 36, squash=.86, n=40)
a = at(0, .165, -.012); P = [a, a + V((0, -.05, -.06)), a + V((0, -.20, -.24)), a + V((0, -.40, -.50)), a + V((0, -.50, -.60))]; tube(P, lambda t: .037, RED, .16, 0, FRAME, 32, squash=.95, n=30)
[tube([a + V((s * .036, -.02, .10)), a + V((s * .040, -.12, .035)), a + V((s * .036, -.40, -.16)), a + V((s * .03, -.62, -.28))], .0025, sr(14, 14, 15), .45, 0, FRAME, 8, n=24) for s in (1,)]

# ---- the arms: hands shaped round the grips, knitted cuffs, a loose white sleeve
bpy_people = None
def hands():
    """The Rocketbox hand, opened up into plain points with its bones; fingers bent round a bar."""
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=RBX + 'Male_Adult_07/Male_Adult_07.fbx'); new = [o for o in bpy.data.objects if o not in before]; arm = next(o for o in new if o.type == 'ARMATURE'); ob = next(o for o in new if o.type == 'MESH'); Wm = arm.matrix_world; res = []
    gi = [g.name[6:] for g in ob.vertex_groups]; bones = {b.name[6:]: b for b in arm.data.bones}
    for sd, T in ((-1, 'L'), (1, 'R')):
        H = f'{T} Hand'; names = [H] + [f'{T} Finger{i}{j}' for i in range(5) for j in ('', '1', '2')]; head = {k: Wm @ bones[k].head_local for k in names}; tail = {k: Wm @ bones[k].tail_local for k in names}; fore = Wm @ bones[f'{T} Forearm'].head_local
        # frame of the open hand: toward the fingers, across the knuckles (first to last), back of the hand
        k1, k4 = head[f'{T} Finger1'], head[f'{T} Finger4']; w0 = head[H]; f0 = ((k1 + k4) / 2 - w0).normalized(); a0 = (k4 - k1); a0 = (a0 - f0 * a0.dot(f0)).normalized(); b0 = a0.cross(f0) * (1 if T == 'R' else -1); b0.normalize()
        bm = bmesh.new(); bm.from_mesh(ob.data); dl = bm.verts.layers.deform.verify(); ok = {v.index: sum(q for k, q in v[dl].items() if gi[k] in names) for v in bm.verts}; bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(ok[v.index] > .35 and ((ob.matrix_world @ v.co) - w0).dot(f0) > .004 for v in f.verts)], context='FACES'); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0004); bm.verts.ensure_lookup_table(); A = np.array(ob.matrix_world)
        co = [ob.matrix_world @ v.co for v in bm.verts]; wt = []
        for v in bm.verts:
            w = {gi[k]: q for k, q in v[dl].items() if gi[k] in names}; s = sum(w.values()) or 1; wt.append({k: q / s for k, q in w.items()} or {H: 1.})
        fc = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); res.append((sd, T, names, head, tail, (w0, f0, a0, b0), co, wt, fc))
    for o in new: bpy.data.objects.remove(o)
    return res
def arms():
    out = []
    for sd, T, names, head, tail, (w0, f0, a0, b0), co, wt, fc in hands():
        # where the hand belongs: the knuckles lie along the bar, the palm on its top and back
        gx = .330; g = barpt(sd * gx); axis = (barpt(sd * .375) - barpt(sd * .285)).normalized() # outwards
        up = V((0, .10, .995)).normalized(); fw = axis.cross(up).normalized() * (1 if sd < 0 else -1); fw = fw if fw.y > 0 else -fw; up = fw.cross(axis).normalized() * (1 if (fw.cross(axis)).z > 0 else -1)
        # back of the hand looks up and a little ahead; fingers run forward and over
        pitch = math.radians(-24); f1 = (fw * cos(pitch) + up * sin(pitch)).normalized(); b1 = (up * cos(pitch) - fw * sin(pitch)).normalized(); a1 = axis
        M = Matrix((a1, f1, b1)).transposed() @ Matrix((a0, f0, b0)); hw = {k: V(head[k]) for k in names}; mid = (hw[f'{T} Finger1'] + hw[f'{T} Finger4']) / 2
        # knuckles just in front of and above the bar
        kn = g + fw * .012 + up * .0385; place = lambda p: M @ (p - mid) + kn
        X = {k: place(hw[k]) for k in names}; Y = {k: place(V(tail[k])) for k in names}; Rm = {}
        def bend(chain, angs, ax, spread=0.):
            Q = Matrix.Identity(3); org = X[chain[0]]; Rm[chain[0]] = None; pos = X[chain[0]].copy(); prev = X[chain[0]].copy()
            for k, an in zip(chain, angs): pos = pos + Q @ (X[k] - prev); prev = X[k].copy(); Q = Matrix.Rotation(an, 3, ax) @ Q if 0 else Q @ Matrix.Rotation(an, 3, ax); Rm[k] = (Q.copy(), pos.copy(), X[k].copy())
        ax = a1 if (Matrix.Rotation(.1, 3, a1) @ f1).dot(b1) < 0 else -a1 # positive curls down
        for i, an in ((1, (.10, .16, .20)), (2, (1.02, 1.32, .75)), (3, (1.10, 1.34, .78)), (4, (1.12, 1.30, .80))): bend([f'{T} Finger{i}', f'{T} Finger{i}1', f'{T} Finger{i}2'], an, ax)
        th = [f'{T} Finger0', f'{T} Finger01', f'{T} Finger02']; tx = (b1 * -.15 + f1 * -.45 + a1 * 0).normalized(); tx = f1 * 1.0
        s2 = 1 if (Matrix.Rotation(.1, 3, f1) @ a1).dot(b1) > 0 else -1 # thumb goes under the bar
        bend(th, (.62, .30, .35), (f1 * s2 * .9 + ax * .55).normalized())
        P = []
        for p, w in zip(co, wt):
            q = place(p); r = V((0, 0, 0))
            for k, e in w.items(): r += e * (q if k == f'{T} Hand' or k not in Rm else Rm[k][0] @ (q - Rm[k][2]) + Rm[k][1])
            P.append(r)
        out.append(dict(sd=sd, P=P, F=fc, wrist=place(w0), a1=a1, f1=f1, b1=b1, W=wt, T=T))
    return out
ARMS = arms(); LIMB = []
def limb(h):
    sd = h['sd']; col = sr(214, 24, 62) if sd < 0 else sr(222, 214, 18); part = 10 if sd < 0 else 20 # hand, +1 forearm, +2 upper arm
    me = mesh(h['P'], h['F']); o = keep(me, col, .82, 0, part, smooth=180); s = o.modifiers.new('s', 'SUBSURF'); s.levels = 2; w = o.modifiers.new('d', 'DISPLACE'); w.strength = .0026; w.mid_level = 0; o.modifiers.move(0, 2)
    o['bones'] = 1; wr = h['wrist']; back = -(h['f1']); elbow = wr + V((sd * .115, -.205, -.045)).normalized() * .268; sh = V((sd * .20, -.36, 1.36)); LIMB.append((wr.copy(), elbow.copy(), sh.copy()))
    ax = (elbow - wr).normalized(); start = wr + h['f1'] * .016
    # the cuff: four knitted bands
    side = ax.cross(V((0, 0, 1))).normalized(); upv = side.cross(ax).normalized(); B = [(.0, .016, sr(30, 74, 178)), (.016, .032, sr(226, 180, 22)), (.032, .047, sr(196, 20, 40)), (.047, .054, sr(18, 18, 20))] if sd < 0 else [(.0, .016, sr(30, 74, 178)), (.016, .034, sr(196, 20, 40)), (.034, .042, sr(18, 18, 20)), (.042, .054, sr(226, 200, 22))]
    def loft(rows, col, rough, part, seg=40):
        v, f = [], []; m = len(rows)
        for c, s_, u_, r in rows:
            for k in range(seg): a = k / seg * tau; e = r(a) if callable(r) else r; v.append(c + s_ * cos(a) * e + u_ * sin(a) * e * .88)
        for i in range(m - 1):
            for k in range(seg): a, b = i * seg + k, i * seg + (k + 1) % seg; f.append((a, a + seg, b + seg, b))
        o = keep(mesh(v, f), col, rough, 0, part, smooth=180); return o
    f1, base = h['f1'], start
    dirat = lambda t: (-f1).lerp(ax, min(1, max(0, t / .06))).normalized()
    def line(t): # centre of the wrist line, curving from the hand into the forearm
        p, n = base.copy(), 12
        for i in range(n): p += dirat(t * (i + .5) / n) * (t / n)
        return p
    def fr(t): d = dirat(t); s_ = d.cross(V((0, 0, 1))).normalized(); return s_, s_.cross(d).normalized()
    for a, b, c in B: loft([(line(a + (b - a) * i / 6 + .001), *fr(a + (b - a) * i / 6), .0375 - .0065 * min(1, (a + (b - a) * i / 6) / .026) + .0014 * sin(i / 6 * pi)) for i in range(7)], c, .9, part)
    # the sleeve in folds; red and blue rings below the elbow
    L1 = (elbow - line(.054)).length; j0 = line(.050); N1, N2 = 64, 46; seg = 56; rf = random.Random(7 + sd); ph = [rf.uniform(0, 6) for _ in range(6)]
    def fold(t, a): # t from the wrist (0) over the elbow (1) to the shoulder (2)
        e = 1 / (1 + ((t - .97) / .16) ** 2); g = 1 / (1 + ((t - .06) / .09) ** 2)
        w = .0026 * sin(t * 34 + 2.1 * sin(a + ph[0]) + ph[1]) * (.35 + .8 * e + 1.0 * g) + .0018 * sin(t * 19 - 1.6 * cos(a * 2 + ph[2]) + ph[3]) + .0018 * sin(t * 61 + 3 * sin(a * 2 + ph[4])) * (.4 + e + g); return w
    def rad(t): return .0350 + .0070 * min(1, t / .25) + (.0085 * min(1, max(0, (t - .15) / .7))) + .012 * max(0, t - 1) - .006 * math.exp(-(t / .04) ** 2)
    rows = []
    for i in range(N1 + N2 + 1):
        t = i / N1 if i <= N1 else 1 + (i - N1) / N2
        # a soft elbow: the two bones melt into each other
        a_, b_ = j0.lerp(elbow, min(1, t)), elbow.lerp(sh, max(0, t - 1)); k = max(0, min(1, (t - .80) / .40)); k = k * k * (3 - 2 * k); p = j0.lerp(elbow, t) * (1 - k) + (elbow + (sh - elbow) * (t - 1)) * k; d = (elbow - j0).normalized().lerp((sh - elbow).normalized(), k).normalized(); s_ = d.cross(V((0, 0, 1))).normalized() if abs(d.z) < .98 else V((1, 0, 0)); rows.append((p, s_, s_.cross(d).normalized(), (lambda a, t=t: rad(t) + fold(t, a)), t))
    v, f, cc, tt = [], [], [], []; WH, RE, BL = sr(224, 224, 228), sr(204, 30, 40), sr(34, 82, 178)
    for p, s_, u_, r, t in rows:
        for q in range(seg): a = q / seg * tau; v.append(p + s_ * cos(a) * r(a) + u_ * sin(a) * r(a) * .93); cc.append(RE if .400 < t < .432 else BL if .462 < t < .535 else WH); tt.append(t)
    for i in range(len(rows) - 1):
        for q in range(seg): a, b = i * seg + q, i * seg + (q + 1) % seg; f.append((a, a + seg, b + seg, b))
    o = keep(mesh(v, f), WH, .88, 0, part + 1, smooth=180); o['sleeve'] = 1; at_ = o.data.attributes.new('col', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', np.array(cc, 'f4').ravel()); a2 = o.data.attributes.new('tt', 'FLOAT', 'POINT'); a2.data.foreach_set('value', np.array(tt, 'f4'))
for h in ARMS: limb(h)

# ---- everything into arrays, with the shade the parts throw on each other
def gather():
    dg = bpy.context.evaluated_depsgraph_get(); Vs, Ns, Cs, Ms, Ps, Ts, Fs = [], [], [], [], [], [], []; at_ = 0
    for o in OBS:
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); n = len(me.vertices); co = np.empty(n * 3, 'f4'); me.vertices.foreach_get('co', co); no = np.empty(n * 3, 'f4'); me.vertices.foreach_get('normal', no); t = np.empty(len(me.loop_triangles) * 3, 'i4'); me.loop_triangles.foreach_get('vertices', t)
        c = np.tile(np.array(o['col'], 'f4'), (n, 1)); tt = np.zeros(n, 'f4')
        if 'col' in me.attributes: q = np.empty(n * 3, 'f4'); me.attributes['col'].data.foreach_get('vector', q); c = q.reshape(-1, 3); me.attributes['tt'].data.foreach_get('value', tt)
        Vs.append(co.reshape(-1, 3)); Ns.append(no.reshape(-1, 3)); Cs.append(c); Ms.append(np.tile(np.array(o['rm'], 'f4'), (n, 1))); Ps.append(np.full(n, o['part'])); Ts.append(tt); Fs.append(t.reshape(-1, 3) + at_); at_ += n; e.to_mesh_clear()
    return [np.concatenate(q) for q in (Vs, Ns, Cs, Ms, Ps, Ts, Fs)]
Vx, Nx, Cx, Mx, Px, Tx, Fx = gather(); print('-- ride verts', len(Vx), 'tris', len(Fx), 'parts', np.bincount(Px))
vol = [(p, (np.einsum('ij,ij->i', Nx[Fx[k][:, 0]], np.cross(Vx[Fx[k][:, 1]] - Vx[Fx[k][:, 0]], Vx[Fx[k][:, 2]] - Vx[Fx[k][:, 0]])) > 0).mean().round(2)) for p in range(23) if (k := np.where(Px[Fx[:, 0]] == p)[0]).size]; print('-- facing', vol)
def shade(V, N, F, rays=20, far=.22):
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons(V.tolist(), F.tolist()); r = np.random.default_rng(3); n = len(V); hit = np.zeros(n); a = np.where(np.abs(N[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]); s = np.cross(N, a); s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-6); u = np.cross(N, s); O = V + N * .0025
    for k in range(rays):
        q = np.sqrt((k + r.random(n)) / rays); f = (k * .618 + r.random(n) * .3) * tau; D_ = s * (q * np.cos(f))[:, None] + u * (q * np.sin(f))[:, None] + N * np.sqrt(1 - q * q)[:, None]
        for i in range(n):
            d = tree.ray_cast(O[i], D_[i], far)[3]
            if d is not None: hit[i] += (1 - d / far) ** .5
    return 1 - hit / rays
Ax = shade(Vx.astype(float), Nx.astype(float), Fx) if not os.environ.get('NOAO') else np.ones(len(Vx)); print('-- shade', Ax.mean().round(3))
np.savez(WORK + 'ride.npz', A=Ax, V=Vx, N=Nx, C=Cx, M=Mx, P=Px, T=Tx, F=Fx, limb=np.array([[tuple(p) for p in l] for l in LIMB]), axle=np.array(AX), top=np.array(S), dirn=np.array(D), bar=np.array(BAR), R=R)
if os.environ.get('SHOT'):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('TH', '6'))
    me = bpy.data.meshes.new('all'); me.from_pydata(Vx.tolist(), [], Fx.tolist()); me.normals_split_custom_set_from_vertices(Nx); a = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([Cx, np.ones((len(Cx), 1), 'f4')], 1).ravel()); b = me.attributes.new('rm', 'FLOAT_VECTOR', 'POINT'); b.data.foreach_set('vector', np.concatenate([Mx, Mx[:, :1]], 1).ravel()); m = bpy.data.materials.new('m'); m.use_nodes = True; N = m.node_tree.nodes; K = m.node_tree.links; p = N['Principled BSDF']; q = N.new('ShaderNodeVertexColor'); q.layer_name = 'c'; K.new(q.outputs[0], p.inputs['Base Color']); q = N.new('ShaderNodeAttribute'); q.attribute_name = 'rm'; s = N.new('ShaderNodeSeparateXYZ'); K.new(q.outputs['Vector'], s.inputs[0]); K.new(s.outputs[0], p.inputs['Roughness']); K.new(s.outputs[1], p.inputs['Metallic']); me.materials.append(m)
    for o in OBS: o.hide_render = True
    o = bpy.data.objects.new('all', me); C.objects.link(o); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .72, 1); L = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); L.data.energy = 4; L.data.angle = .02; L.rotation_euler = (.6, .35, 0); C.objects.link(L); g = bpy.data.meshes.new('g'); g.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); C.objects.link(bpy.data.objects.new('g', g)); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); C.objects.link(cam); sc.camera = cam; sc.view_settings.view_transform = 'AgX'; sc.render.image_settings.file_format = 'JPEG'
    for i, (pos, look, lens, res) in enumerate((((0, -.20, 1.56), (0, .42, .80), 15, (1200, 760)), ((-.75, -.25, 1.42), (-.30, .02, 1.02), 40, (900, 700)), ((.75, -.25, 1.42), (.30, .02, 1.02), 40, (900, 700)), ((.9, 1.5, 1.2), (0, .1, .72), 38, (900, 700)))): cam.location = pos; cam.rotation_euler = (V(look) - V(pos)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = WORK + f'bk{i}.jpg'; bpy.ops.render.render(write_still=True)
