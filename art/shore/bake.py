import sys
# Light for the hill: Cycles works out three kinds of light, into a picture for the large faces, at the corners of everything small,
# and along a ribbon over the road for the bike, the gloves and the people watching.
import bpy, json, math, os
import numpy as np
from way import W, WORK, SUN, ground, KICK
Q = float(os.environ.get('Q', '1')); TILE = 1024
SIDES = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); RIB = (.1, 16)  # sun over the road: every 10 cm along, 16 across


def tris(c, n, r=.05):
    """Small triangles round the points c, looking along n."""
    a = np.cross(n, np.where(np.abs(n[:, 2:]) < .5, [[0, 0, 1.]], [[1., 0, 0]])); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(n, a); V = np.stack([c + a * r, c + b * r, c - (a + b) * r * .8], 1).reshape(-1, 3); return V, np.repeat(n, 3, 0), np.arange(len(V)).reshape(-1, 3)


def run(parts, res, OUT, h):
    say, MATS, SIZE = h['say'], h['MATS'], h['SIZE']; sc = bpy.context.scene; world = h['sky'](); lamp = h['sun'](); h['sea'](); h['people'](OUT); crowd = [o for o in bpy.data.objects if o.name.startswith('p') and o.type == 'MESH' and o.name[1:2] in '.' + ''] + [o for o in bpy.data.objects if o.name == 'p']; say('crowd', len(crowd))
    (mo, *_), (co, V, N, F, ref) = res
    for m in bpy.data.materials:
        if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
            i = m.node_tree.nodes['Principled BSDF'].inputs['Normal']; [m.node_tree.links.remove(l) for l in list(i.links) + list(m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].links)]; m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9
    # small pictures are enough for the colour that light picks up; memory is short
    for im in list(bpy.data.images):
        if '_n.' in im.name or 'win_r' in im.name: bpy.data.images.remove(im)
        elif im.name.endswith('.hdr') or im.name.startswith('sky'): im.scale(1024, 512)
        elif 'leafs' in im.name: im.scale(256, 4096)
        elif im.size[0] > 256: im.scale(512, 512) if 'signs' in im.name else im.scale(128, 128)
    cen = V[F].mean(1); acc = np.zeros_like(V); cnt = np.zeros(len(V))
    for i in range(3): np.add.at(acc, F[:, i], cen); np.add.at(cnt, F[:, i], 1)
    d = acc / np.maximum(cnt, 1)[:, None] - V; far = np.linalg.norm(d, axis=1, keepdims=True); skin = V + d * np.minimum(.2, .06 / np.maximum(far, 1e-6)) + N * .012
    # over the road: the way light falls on a rider, and how the sun flickers through the leaves
    up = lambda s: W.lip <= s <= W.touch; fly = lambda s: W.z(W.lip) + (W.z(W.touch) - W.z(W.lip)) * ((s - W.lip) / (W.touch - W.lip)) ** 2 if up(s) else W.z(s)
    S1 = np.arange(0, W.L, 1.); A = []
    for s in S1:
        for k in (-.55, 0, .55): p = W.at(s, k * W.half(s)); A.append((p[0], p[1], fly(s) + 1.05))
    A = np.repeat(np.array(A), 6, 0); An = np.tile(SIDES, (len(A) // 6, 1)); S2 = np.arange(0, W.L, RIB[0]); R = []
    for s in S2:
        z = fly(s) + .95; e = W.half(s) + .1; a, b = W.at(s, -e), W.at(s, e); t = np.linspace(0, 1, RIB[1])[:, None]; q = a + (b - a) * t; q[:, 2] = z; R.append(q)
    R = np.concatenate(R); Rn = np.tile([[0, 0, 1.]], (len(R), 1)); C = np.array([q[:3] for q in OUT['crowd']]); C = C + np.array([[0, 0, .1 if q[4] == 'sit' else .0] for q in OUT['crowd']])
    Ca = np.repeat(C + [0, 0, 1.2], 6, 0); Can = np.tile(SIDES, (len(C), 1)); Cs = (C[:, None] + np.array([[0, 0, .35], [0, 0, 1.0], [0, 0, 1.6]])[None]).reshape(-1, 3); Csn = np.tile([[0, 0, 1.]], (len(Cs), 1))
    def cover(name, blocks):
        VV, NN, FF, at = [], [], [], 0
        for v, n, f in blocks: VV.append(v); NN.append(n); FF.append(f + at); at += len(v)
        VV, NN, FF = map(np.concatenate, (VV, NN, FF)); MATS[name] = m = bpy.data.materials.new(name); m.use_nodes = True; o = h['mesh'](name, VV, NN, np.zeros((len(VV), 2)), FF, np.zeros(len(FF)), [name]); [setattr(o, 'visible_' + k, False) for k in ('camera', 'diffuse', 'glossy', 'transmission', 'shadow')]; at = o.data.color_attributes.new('light', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = at; return o, len(VV)
    sk, nsk = cover('skin', [(skin, N, F), tris(A, An)]); fine, nf = cover('fine', [tris(R, Rn)]); pe, npe = cover('peep', [tris(Ca, Can), tris(Cs, Csn)])
    imgs = {}
    for n, s in (('lm', TILE),): i = bpy.data.images.new(n, s, s, alpha=False, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; imgs[n] = i
    # the sharp picture of the sun is taken in four quarters, each as large as the soft one
    uvm = np.empty(len(mo.data.loops) * 2, np.float32); mo.data.uv_layers['LM'].data.foreach_get('uv', uvm); quart = mo.data.uv_layers.new(name='LMQ')
    nodes = []
    for m in mo.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); m.node_tree.nodes.active = n; nodes.append(n)
    bg = world.node_tree.nodes['Background'].inputs[1]; B = sc.render.bake; B.use_pass_color = False; B.margin = 3; B.margin_type = 'EXTEND'; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.cycles.transparent_max_bounces = 16; mo.data.uv_layers.active = mo.data.uv_layers['LM']; sc.render.use_persistent_data = False
    # every piece is kept in a file of its own as soon as it is ready; an empty piece means the memory ran out: stop, and start again there
    import hashlib; bits = WORK + 'bits_' + hashlib.md5(uvm.tobytes() + skin.astype(np.float32).tobytes() + str(Q).encode()).hexdigest()[:10] + '/'; os.makedirs(bits, exist_ok=True)
    def bake(tag, sun, sky, direct, indirect, jobs):
        lamp.hide_render = not sun; bg.default_value = sky; B.use_pass_direct, B.use_pass_indirect = direct, indirect; r = {}
        for key, o, im, spp in jobs:
            keep = bits + tag + '_' + key.replace('/', '-') + '.npy'
            if os.path.exists(keep): r[key] = np.load(keep); say('kept', tag, key); continue
            for c in crowd: c.hide_render = key == 'peep'
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; B.target = 'IMAGE_TEXTURES' if im else 'VERTEX_COLORS'; sc.cycles.samples = max(2, int(spp * Q))
            if im: # 'map3/2' is piece 3 of 2 x 2: every piece is a picture of its own size, so that little memory is needed
                k, n_ = key[3:].split('/'); k, n_ = int(k), int(n_); quart.data.foreach_set('uv', (uvm.reshape(-1, 2) * n_ - [k % n_, k // n_]).astype(np.float32).ravel()); mo.data.update(); mo.data.uv_layers.active = mo.data.uv_layers['LMQ']; B.margin = 2
                for n in nodes: n.image = imgs[im]
            say('go', tag, key); bpy.ops.object.bake(type='DIFFUSE', use_clear=True)
            if im: s = imgs[im].size[0]; a = np.empty(s * s * 4, np.float32); imgs[im].pixels.foreach_get(a); r[key] = a.reshape(s, s, 4)[..., 0 if tag == 'sun' else slice(0, 3)].copy()
            else: a = np.empty(len(o.data.vertices) * 4, np.float32); o.data.color_attributes['light'].data.foreach_get('color', a); r[key] = a.reshape(-1, 4)[:, 0 if tag == 'sun' else slice(0, 3)].copy()
            if not np.isfinite(r[key]).all() or float(r[key].max()) <= 0: say('empty', tag, key); sys.stdout.flush(); os._exit(3)
            np.save(keep + '.tmp.npy', r[key]); os.replace(keep + '.tmp.npy', keep)
            say('baked', tag, key, round(float(r[key].mean()), 4), round(float(np.percentile(r[key], 99.5)), 3))
        return r
    # each kind of light in a run of its own: PASS=sun, sky or bounce (they do not fit into the memory together)
    join = lambda r, n: np.concatenate([np.concatenate([r[f'map{j * n + i}/{n}'] for i in range(n)], 1) for j in range(n)])
    what = os.environ.get('PASS', 'sun'); f16 = lambda d: {k: v.astype(np.float16) for k, v in d.items()}
    if what == 'sun':
        s = bake('sun', True, 0, True, False, [*[(f'map{q}/4', mo, 'lm', 12) for q in range(16)], ('skin', sk, None, 48), ('fine', fine, None, 24), ('peep', pe, None, 48)]); np.savez(WORK + 'l_sun.npz', map=join(s, 4), skin=s['skin'], fine=s['fine'], peep=s['peep'])
    else: r = bake(what, what == 'bounce', 0 if what == 'bounce' else 1., what == 'sky', True, [*[(f'map{q}/2', mo, 'lm', 72) for q in range(4)], ('skin', sk, None, 128), ('peep', pe, None, 160)]); r = {'map': join(r, 2), 'skin': r['skin'], 'peep': r['peep']}; np.savez(WORK + f'l_{what}.npz', **f16(r)); say('saved'); return
    out, arr = [], {}
    for want, (o, V2, N2, F2, rf) in zip((1, 0), res):
        at = 0
        for k, ids in rf: p = parts[k]; out.append(dict(m=want, sec=p['sec'], lay=p['lay'], at=at, n=len(ids))); at += len(ids)
        arr[f'V{want}'], arr[f'N{want}'], arr[f'F{want}'] = V2, N2, F2
        for q, k2 in (('U', 'uv'), ('W', 'w'), ('L', 'lm'), ('T', 't')): arr[f'{q}{want}'] = np.concatenate([parts[k][k2][ids] for k, ids in rf])
    np.savez(WORK + 'geo.npz', **arr); json.dump(dict(parts=out, crowd=OUT['crowd'], bales=OUT['bales'], nskin=len(V), nroad=len(A), nrib=[len(S2), RIB[1]], sun=[float(x) for x in SUN]), open(WORK + 'hill.json', 'w')); say('saved')
