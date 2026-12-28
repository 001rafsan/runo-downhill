# Takes twelve Microsoft Rocketbox people (MIT) apart into plain arrays, in three weights, with the movements of a crowd:
#   blender -b --factory-startup -P take.py
import bpy, os, json, math, numpy as np
HOME = os.path.expanduser('~').replace('\\', '/'); R = os.environ.get('RBX', HOME + '/.runo/ref/bt/rbx/'); OUT = os.environ.get('DH_WORK', HOME + '/.runo/lab/dh/') + 'ppl/'
B = ['Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + [f'{s} {n}' for s in 'LR' for n in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot')]
WHO = [f'Male_Adult_{n}' for n in ('01', '04', '06', '09', '11', '12', '14', '16')] + [f'Female_Adult_{n}' for n in ('01', '05', '08', '17')]; LODS = [2100, 720, 230]
def load(f): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f)
REST = {}
for w_, src in enumerate(WHO):
    load(R + f'{src}/{src}.fbx'); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); ob = next(o for o in bpy.data.objects if o.type == 'MESH'); W = arm.matrix_world
    par = {b.name[6:]: (b.parent.name[6:] if b.parent else '') for b in arm.data.bones}; rest = {b.name[6:]: W @ b.matrix_local for b in arm.data.bones}; REST.setdefault(src[0], {k: rest[k].to_quaternion() for k in B}); mats = [m.name for m in ob.data.materials]
    d = dict(bones=np.array([rest[k].translation for k in B]), parent=np.array([B.index(par[k]) if par[k] in B else -1 for k in B]))
    for m in ob.modifiers: m.show_viewport = False
    ob.data.calc_loop_triangles(); tm = np.array([t.material_index for t in ob.data.loop_triangles]); print('--', src, len(tm), mats, np.bincount(tm))
    gi = [g.name[6:] for g in ob.vertex_groups]
    # the thin see-through hair and lashes go; heads keep more of their shape than clothes
    import bmesh
    drop = [i for i, m in enumerate(mats) if 'opacity' in m]; bm = bmesh.new(); bm.from_mesh(ob.data); small = len([1 for f in bm.faces if f.material_index in drop])
    if small < 400: bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in drop], context='FACES')
    bm.to_mesh(ob.data); bm.free(); vg = ob.vertex_groups.new(name='Bip01 keep'); gi.append('keep')
    hi = gi.index('Head'); vg.add([v.index for v in ob.data.vertices if any(g.group == hi and g.weight > .5 for g in v.groups)], 1., 'REPLACE')
    for li, want in enumerate(LODS):
        ob.data.calc_loop_triangles(); full = len(ob.data.loop_triangles); mod = ob.modifiers.new('d', 'DECIMATE'); mod.ratio = min(1, want / full); mod.use_symmetry = False
        me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); M = np.array(ob.matrix_world); n = len(me.loops); vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); no = np.empty(n * 3); me.corner_normals.foreach_get('vector', no); uv = np.empty(n * 2); me.uv_layers.active.data.foreach_get('uv', uv); tl = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('loops', tl); tm = np.empty(len(me.loop_triangles), int); me.loop_triangles.foreach_get('material_index', tm)
        co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; no = no.reshape(-1, 3) @ np.linalg.inv(M[:3, :3]); no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-9; w = np.zeros((len(me.vertices), len(B)))
        for v in me.vertices:
            for g in v.groups:
                k = gi[g.group]
                if k == 'keep': continue
                while k not in B: k = par.get(k) or 'Pelvis'
                w[v.index, B.index(k)] += g.weight
        w /= np.maximum(w.sum(1, keepdims=True), 1e-6); mi = np.zeros(n, int); mi[tl.reshape(-1, 3)] = tm[:, None]; key = np.round(np.concatenate([vi[:, None] * 1., np.round(no * 6), np.round(uv.reshape(-1, 2) * 2048), mi[:, None]], 1)).astype(int); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); f = inv[tl].reshape(-1, 3)
        d.update({f'v{li}': co[vi[first]], f'n{li}': no[first], f'u{li}': uv.reshape(-1, 2)[first], f'm{li}': mi[first], f'w{li}': w[vi[first]], f'f{li}': f}); print('--  ', li, len(first), len(f)); ob.modifiers.remove(mod)
    np.savez(OUT + f'p{w_}.npz', **d); json.dump(dict(src=src, mats=mats), open(OUT + f'p{w_}.json', 'w'))
# movements: how every bone is turned against the standing model, and where the hips are; a loop ends where the pose comes back
CL = [('cheer1', 'cheer_01'), ('cheer3', 'cheer_03'), ('cheer4', 'cheer_04'), ('clap1', 'claphands_01'), ('clap2', 'claphands_02'), ('film', 'cell_phone_textmessage'), ('wave1', 'wave_01'), ('wave2', 'wave_02'), ('idle', 'idle_neutral_01'), ('look', 'idle_look_around_02'), ('talk', 'gestic_talk_neutral_01'), ('sit1', 'sit_table_idle_neutral_01'), ('sit2', 'sit_table_idle_look_around'), ('sit3', 'sit_table_breathe_01')]; clip = {}
for sex in 'mf':
    for k, f in CL:
        load(R + f'anim/{sex}_{f}.fbx'); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); sc = bpy.context.scene; act = arm.animation_data.action; a, b = (int(round(x)) for x in act.frame_range); fps = sc.render.fps; q, pos = [], []
        for fr in range(a + 1, b, 3):
            sc.frame_set(fr); W = arm.matrix_world; q.append([tuple((W @ arm.pose.bones['Bip01 ' + n].matrix).to_quaternion() @ REST[sex.upper()][n].inverted()) for n in B]); pos.append(tuple((W @ arm.pose.bones['Bip01 Pelvis'].matrix).translation))
        clip[f'{sex}_{k}_q'] = np.array(q); clip[f'{sex}_{k}_p'] = np.array(pos); clip[f'{sex}_{k}_dt'] = 3 / fps; print('--', sex, k, a, b, 'fps', fps, len(q), np.round(pos[0], 2))
np.savez(OUT + 'clips.npz', names=np.array(B), **clip)
