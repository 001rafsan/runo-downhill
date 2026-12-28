# Turns the drawn town into Blender objects: preview pictures, baked light, export.
import bpy, os, json, math, time
import numpy as np
from mathutils import Vector, Matrix
from numpy.lib.stride_tricks import sliding_window_view
import kit, way
from way import W, SUN, WORK, HOME
from tex import PBR
SIZE = 2048; T0 = time.time()
say = lambda *a: print('--', f'{time.time() - T0:.0f}s', *a, flush=True)
FLAT = dict(metal=((.5, .5, .5), .45), dark=((.018, .018, .02), .7), wire=((.5, .5, .5), .5), cable=((.03, .03, .03), .6))
MATS = {}


def material(name, d=None, n=None, a=None, col=(.05, .05, .05), rough=.6, tint=True, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    def im(p, data): i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(p, check_existing=True); i.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return i
    if d: c = im(d, 0); src = c.outputs[0]
    else: c = t.nodes.new('ShaderNodeRGB'); c.outputs[0].default_value = (*col, 1); src = c.outputs[0]
    if tint: at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'tint'; q = t.nodes.new('ShaderNodeVectorMath'); q.operation = 'MULTIPLY'; t.links.new(src, q.inputs[0]); t.links.new(at.outputs['Vector'], q.inputs[1]); src = q.outputs[0]
    t.links.new(src, b.inputs['Base Color'])
    if n: g = im(n, 1); s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(g.outputs[0], s.inputs[0]); t.links.new(s.outputs[2], b.inputs['Roughness']); k = t.nodes.new('ShaderNodeCombineColor'); t.links.new(s.outputs[0], k.inputs[0]); t.links.new(s.outputs[1], k.inputs[1]); k.inputs[2].default_value = 1; q = t.nodes.new('ShaderNodeNormalMap'); q.uv_map = 'UVMap'; t.links.new(k.outputs[0], q.inputs['Color']); t.links.new(q.outputs[0], b.inputs['Normal'])
    if alpha: # leaves: cut out, and light shines through them
        tr = t.nodes.new('ShaderNodeBsdfTransparent'); tl = t.nodes.new('ShaderNodeBsdfTranslucent'); t.links.new(src, tl.inputs[0]); mx = t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .35; t.links.new(b.outputs[0], mx.inputs[1]); t.links.new(tl.outputs[0], mx.inputs[2]); th = t.nodes.new('ShaderNodeMath'); th.operation = 'GREATER_THAN'; th.inputs[1].default_value = .4; t.links.new(c.outputs[1], th.inputs[0]); m2 = t.nodes.new('ShaderNodeMixShader'); t.links.new(th.outputs[0], m2.inputs[0]); t.links.new(tr.outputs[0], m2.inputs[1]); t.links.new(mx.outputs[0], m2.inputs[2]); t.links.new(m2.outputs[0], t.nodes['Material Output'].inputs[0])
    return m


def leafpic():
    """The sixteen leaf cards as one picture with its outline."""
    from PIL import Image
    p = WORK + 'art/leafs.png'
def mats():
    for l in PBR: MATS[l] = material(l, WORK + f'tex/{l}_d.png', WORK + f'tex/{l}_n.png')
    for k, (c, r) in FLAT.items(): MATS[k] = material(k, col=c, rough=r)
    MATS['win'] = material('win', WORK + 'art/win.png', rough=.12); MATS['signs'] = material('signs', WORK + 'art/signs.png', rough=.7); MATS['leaf'] = material('leaf', WORK + 'art/leafs.png', rough=.6, alpha=True)


def mesh(name, v, n, uv, f, mi, names, lm=None, tint=None):
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(len(f) * 3); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, len(f) * 3, 3, dtype=np.int32))
    for k in names: me.materials.append(MATS[k])
    me.polygons.foreach_set('material_index', mi.astype(np.int32)); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', uv[f.ravel()].astype(np.float32).ravel())
    if lm is not None: w = me.uv_layers.new(name='LM'); w.data.foreach_set('uv', lm[f.ravel()].astype(np.float32).ravel())
    if tint is not None: a = me.attributes.new('tint', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', tint.astype(np.float32).ravel())
    me.update(); me.shade_smooth(); me.normals_split_custom_set_from_vertices(n.astype(np.float32)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def gather(P):
    out = []
    for (sec, lay), b in sorted(P.part.items()):
        if not b['f']: continue
        v, n, uv, f, w, c, t = (np.array(b[k], float) for k in ('v', 'n', 'uv', 'f', 'w', 'c', 't')); b.clear(); b['f'] = []; f = f.astype(int); q = v[f]; ok = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) > 1e-9; out.append(dict(sec=sec, lay=lay, v=v, n=n, uv=uv, f=f[ok], w=w, c=c, t=t))
    return out


def charts(parts, density):
    """Give every light-mapped triangle its place in one square picture."""
    polys = {}
    for k, p in enumerate(parts):
        ch = p['c'][:, 0].astype(int); p['mapped'] = ch[p['f'][:, 0]] >= 0; p['lm'] = np.zeros((len(p['v']), 2))
        for t in np.where(p['mapped'])[0]: polys.setdefault(ch[p['f'][t, 0]], []).append((k, t))
    rects = []
    for c, tl in polys.items():
        bb = np.array([(*q.min(0), *q.max(0)) for q in (parts[k]['c'][parts[k]['f'][t], 1:] for k, t in tl)]); order = np.argsort(bb[:, 0]); root = list(range(len(bb)))
        def find(i):
            while root[i] != i: root[i] = root[root[i]]; i = root[i]
            return i
        act = []
        for i in order:
            act = [j for j in act if bb[j, 2] >= bb[i, 0] - .03]
            for j in act:
                if bb[j, 1] <= bb[i, 3] + .03 and bb[j, 3] >= bb[i, 1] - .03: root[find(i)] = find(j)
            act.append(i)
        g = {}
        for i in range(len(bb)): g.setdefault(find(i), []).append(i)
        for ids in g.values(): lo, hi = bb[ids, :2].min(0), bb[ids, 2:].max(0); k, t = tl[ids[len(ids) // 2]]; p = parts[k]; mid = p['v'][p['f'][t]].mean(0); rects.append(dict(lo=lo, wh=hi - lo, mid=mid, nz=p['n'][p['f'][t, 0]], lay=p['lay'], sec=p['sec'], tris=[tl[i] for i in ids]))
    d = density(rects)
    for r, q in zip(rects, d): r['d'] = q
    scale = 1.5
    while True:
        for r in rects: r['px'] = np.maximum(np.ceil(r['wh'] * r['d'] * scale), 1).astype(int) + 3; r['turn'] = r['px'][1] > r['px'][0]; r['p2'] = r['px'][::-1] if r['turn'] else r['px']
        rects.sort(key=lambda r: (-r['p2'][1], -r['p2'][0])); line = np.zeros(SIZE, int); ok = True
        for r in rects:
            w, q = r['p2']
            if w > SIZE: ok = False; break
            top = line.copy() if w == 1 else sliding_window_view(line, w).max(1); x = int(top.argmin()); y = int(top[x])
            if y + q > SIZE: ok = False; break
            r['at'] = (x, y); line[x:x + w] = y + q
        if ok: break
        scale *= .97
    say('charts', len(rects), 'scale', round(scale, 3), 'filled', round(sum(r['px'][0] * r['px'][1] for r in rects) / SIZE ** 2, 3))
    for r in rects:
        k0 = np.array(r['at']) + 1.5
        for k, t in r['tris']: p = parts[k]; i = p['f'][t]; q = (p['c'][i, 1:] - r['lo']) / np.maximum(r['wh'], 1e-6) * (r['px'] - 3); p['lm'][i] = (k0 + (q[:, ::-1] if r['turn'] else q)) / SIZE


def density(rects):
    m = np.array([r['mid'] for r in rects]); s, d, dist = W.near(m[:, 0], m[:, 1]); half = W.W[np.minimum((s / way.DS).astype(int), W.n - 1)]; z = m[:, 2] - W.Z[(s / way.DS).astype(int)]; out = []
    for r, di, ha, zz in zip(rects, dist, half, z):
        gap = di - ha; nz = r['nz'][2]; q = 20 if gap < .4 and nz > .7 else 15 if gap < 1.2 and zz < 4 else 12 if gap < 3 and zz < 4 else 8 if gap < 9 else 5 if gap < 20 else 3
        if zz > 5: q = min(q, 7)
        if nz < -.7: q = min(q, 4)
        if r['lay'] in ('cloth',): q = 9
        out.append(q)
    return out


def objects(parts):
    res = []
    for want in (True, False):
        V, N, U, F, L, MI, T, names = [], [], [], [], [], [], [], []; at = 0; ref = []
        for k, p in enumerate(parts):
            f = p['f'][p['mapped'] == want]
            if not len(f): continue
            ids = np.unique(f); new = np.full(len(p['v']), -1); new[ids] = np.arange(len(ids)); u = p['uv'][ids]
            if p['lay'] == 'leaf': u = np.stack([u[:, 0], 1 - (p['w'][ids] + 1 - np.clip(u[:, 1], .004, .996)) / 16], 1)
            V.append(p['v'][ids]); N.append(p['n'][ids]); U.append(u); L.append(p['lm'][ids]); T.append(p['t'][ids]); F.append(new[f] + at); at += len(ids); ref.append((k, ids))
            if p['lay'] not in names: names.append(p['lay'])
            MI.append(np.full(len(f), names.index(p['lay'])))
        V, N, U, F, L, MI, T = map(np.concatenate, (V, N, U, F, L, MI, T)); o = mesh('mapped' if want else 'corner', V, N, U, F, MI, names, L if want else None, T); res.append((o, V, N, F, ref)); say(o.name, 'verts', len(V), 'tris', len(F))
    return res


def sky(strength=1.0):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(WORK + 'art/sky.hdr'); t.links.new(e.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = strength; return w


def sun(k=1.0): l = bpy.data.lights.new('sun', 'SUN'); l.energy = 20.0 * k; l.color = (1, .93, .82); l.angle = math.radians(.55); o = bpy.data.objects.new('sun', l); o.rotation_euler = Vector(SUN).to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o


def sea(): bpy.ops.mesh.primitive_plane_add(size=9000, location=(-1500, 0, 0)); o = bpy.context.object; o.name = 'sea'; m = bpy.data.materials.new('sea'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .09, .13, 1); b.inputs['Roughness'].default_value = .25; o.data.materials.append(m)


def render(path, cam, look, size=(960, 540), spp=32, lens=14, expo=-1.9):
    sc = bpy.context.scene; c = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if c.name not in sc.collection.objects: sc.collection.objects.link(c)
    c.data.lens = lens; c.data.clip_end = 5000; c.location = cam; c.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c; sc.render.resolution_x, sc.render.resolution_y = size; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = expo; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.filepath = path; bpy.ops.render.render(write_still=True)


def setup():
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 1; sc.cycles.transparent_max_bounces = 12; sc.cycles.use_adaptive_sampling = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 10; sc.render.use_persistent_data = True


def people(OUT):
    """Simple figures that stand in for the crowd while the shadows are worked out."""
    p = WORK + 'ppl/still.npz'
    if not os.path.exists(p): return
    z = np.load(p); ms = {}
    for i, q in enumerate(OUT['crowd']):
        kind = 'sit' if q[4] == 'sit' else 'stand'; k = f"{kind}{i % int(z['n_' + kind])}"
        if k not in ms: me = bpy.data.meshes.new(k); me.from_pydata(z[k + '_v'].tolist(), [], z[k + '_f'].tolist()); m = bpy.data.materials.new(k); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.12, .12, .13, 1); me.materials.append(m); ms[k] = me
        o = bpy.data.objects.new('p', ms[k]); o.location = q[:3]; o.rotation_euler = (0, 0, -q[3]) if 0 else (0, 0, q[3]); bpy.context.scene.collection.objects.link(o)


def run(mode, P, OUT):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    mats(); parts = gather(P); P.part.clear(); import gc; gc.collect(); say('gathered'); setup()
    if mode == 'count':
        c = {}
        for p in parts:
            for k in (p['lay'], 'S:' + p['sec']): q = c.setdefault(k, [0, 0]); q[0] += len(p['v']); q[1] += len(p['f'])
        for k, q in sorted(c.items(), key=lambda t: -t[1][0]): print('--', k, q)
        charts(parts, density)
    if mode == 'preview':
        for p in parts: p['mapped'] = np.zeros(len(p['f']), bool); p['lm'] = np.zeros((len(p['v']), 2))
        objects_(parts); sky(); sun(); sea(); people(OUT)
        for k in os.environ.get('SHOTS', '1').split(','):
            if k[0] == 't': s = float(k[1:]); c = W.at(s, 0, 45); render(WORK + f'p_{k}.jpg', c, W.at(min(W.L, s + 25), 0, 0), size=(960, 540), lens=22, spp=16)
            else: s = float(k); a, b = W.at(s, 0, 1.55), W.at(s + 6, 0, .45); render(WORK + f'p_{k}.jpg', a, b, size=tuple(map(int, os.environ.get('RES', '800x450').split('x'))), spp=int(os.environ.get('SPP', '20')))
            say('shot', k)
    if mode == 'bake':
        charts(parts, density); res = objects(parts); import bake; bake.run(parts, res, OUT, dict(sky=sky, sun=sun, sea=sea, people=people, say=say, MATS=MATS, mesh=mesh, SIZE=SIZE))


def objects_(parts): return [r for r in objects_one(parts)]
def objects_one(parts):
    V, N, U, F, MI, T, names = [], [], [], [], [], [], []; at = 0
    for p in parts:
        u = p['uv']
        if p['lay'] == 'leaf': u = np.stack([u[:, 0], 1 - (p['w'] + 1 - np.clip(u[:, 1], .004, .996)) / 16], 1)
        V.append(p['v']); N.append(p['n']); U.append(u); T.append(p['t']); F.append(p['f'] + at); at += len(p['v'])
        if p['lay'] not in names: names.append(p['lay'])
        MI.append(np.full(len(p['f']), names.index(p['lay'])))
    V, N, U, F, MI, T = map(np.concatenate, (V, N, U, F, MI, T)); o = mesh('all', V, N, U, F, MI, names, None, T); say('verts', len(V), 'tris', len(F)); return [o]
