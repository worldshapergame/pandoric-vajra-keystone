"""Bakes the choreography to ordinary keyframes and saves a .blend that plays back in any Blender 4.5.
blender -b -P scripts/bake.py -- out.blend"""
import sys, os, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H] + [p for p in os.environ.get('PYLIBS', '').split(':') if p]
from pose import *
from mathutils import Vector
import film

def curves(idb, path, arr, act_name):
    """keyframe one RNA path from an (N,) or (N,k) array, dropping channels that never move"""
    arr = np.asarray(arr, float); arr = arr.reshape(len(arr), -1); k = arr.shape[1]
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None: ad.action = bpy.data.actions.new(act_name)
    for c in range(k):
        y = arr[:, c]
        if np.ptp(y) < 1e-7 and k > 1: continue
        keep = np.ones(len(y), bool); keep[1:-1] = (np.abs(np.diff(y)[1:]) > 1e-7) | (np.abs(np.diff(y)[:-1]) > 1e-7)
        x = np.arange(len(y))[keep]; fc = ad.action.fcurves.new(path, index=c) if k > 1 else ad.action.fcurves.new(path)
        fc.keyframe_points.add(len(x)); fc.keyframe_points.foreach_set('co', np.c_[x, y[keep]].ravel())
        fc.keyframe_points.foreach_set('interpolation', np.full(len(x), 1, np.int32)); fc.update()
    if ad.action_slot is None and len(ad.action.slots): ad.action_slot = ad.action.slots[0]      # 4.4+: an unslotted action drives nothing

def bake(R):
    N = film.NF; st = [film.state(i / film.FPS) for i in range(N)]
    P = [pose(s) for s in st]
    for k in P[0]:
        o = R[k]
        for j, path in enumerate(('location', 'rotation_euler', 'scale')):
            if P[0][k][j] is None: continue
            A_ = np.array([p[k][j] for p in P]); setattr(o, path, A_[0])
            if np.ptp(A_, axis=0).max() > 1e-7: curves(o, path, A_, k)
    for m, n in (('stone', 'glow'), ('rays', 'rays'), ('ember', 'ember')):
        curves(bpy.data.materials[m].node_tree, f'nodes["{n.upper()}"].outputs[0].default_value', [s[n] for s in st], m)
    base = {n: bpy.data.objects[n].data.energy for n in ('key_gold', 'fill_red', 'rim_silver', 'strip_front', 'top_soft')}
    for i, n in enumerate(base): curves(bpy.data.objects[n].data, 'energy', [s['L'][i] * base[n] for s in st], n)
    curves(R['core'].data, 'energy', [s['glow'] * 117.0 for s in st], 'core')
    curves(R['core'], 'location', [(0, 0, FEET + RISE * s['rise']) for s in st], 'core_loc')
    curves(bpy.context.scene.world.node_tree, 'nodes["Background"].inputs[1].default_value', [s['studio'] for s in st], 'studio')
    curves(R['rays'], 'hide_render', [float(s['rays'] <= .002) for s in st], 'rays_vis')
    loc, rq, lens, fst, foc = [], [], [], [], []; prev = None
    for i in range(N):
        l, tg, le, fs, fp, roll = film.cam(i / film.FPS); aim(R['cam'], l, tg, le, fs, (Vector(fp) - Vector(l)).dot((Vector(tg) - Vector(l)).normalized()), roll)
        q = R['cam'].rotation_quaternion.copy()
        if prev and prev.dot(q) < 0: q.negate()
        prev = q; loc.append(tuple(R['cam'].location)); rq.append(tuple(q)); lens.append(le); fst.append(fs); foc.append(R['cam'].data.dof.focus_distance)
    curves(R['cam'], 'location', loc, 'cam'); curves(R['cam'], 'rotation_quaternion', rq, 'cam')
    d = R['cam'].data; curves(d, 'lens', lens, 'camlens'); curves(d, 'dof.aperture_fstop', fst, 'camlens'); curves(d, 'dof.focus_distance', foc, 'camlens')
    s = bpy.context.scene
    for f in (0, N // 2, N - 1):                                                                 # prove the keys really drive the rig
        s.frame_set(f); got = R['cam'].matrix_world.translation
        assert (got - Vector(loc[f])).length < 1e-3, f'camera not animated at {f}'
        assert abs(R['gyro'].location.z - P[f]['gyro'][0][2]) < 1e-4 and abs(R['hinge2'].rotation_euler.x - P[f]['hinge2'][1][0]) < 1e-4, f'rig not animated at {f}'
    s.frame_start, s.frame_end = 0, N - 1
    for n, (a, b) in film.SHOTS.items(): s.timeline_markers.new(n, frame=film.frame(a))

if __name__ == '__main__':
    from mathutils import Vector
    t = time.time(); R = new_scene(); bake(R); out = sys.argv[sys.argv.index('--') + 1]
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True); print('BAKED', round(time.time() - t, 1), 's', os.path.getsize(out) // 1024, 'KB')
