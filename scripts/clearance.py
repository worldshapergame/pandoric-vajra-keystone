"""Collision test: do independent moving assemblies ever pass through each other?
blender -b film.blend -P scripts/clearance.py -- [step]"""
import bpy, sys, os
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film
A = [int(x) for x in sys.argv[sys.argv.index('--') + 1:]] if '--' in sys.argv else []; step = A[0] if A else 24
def group(n):
    for g, pre in dict(frame=('frame', 'court_floor'), panel=('panel', 'court', 'gate', 'ringgear', 'medallion', 'pinion0', 'pinion1', 'pinion2', 'pinion3'), key=('keystone', 'latch'), lid=('lidplate', 'lid_ring', 'pinion4'), petal=('petA', 'petB'),
                       tiers=('beehive',), ring2=('ring2',), ring1=('ring1',), inner=('octant',), crown=('crown', 'iris'), prong=('prongmesh',), floor=('floor',)).items():
        if n.startswith(pre): return g
tested = [('panel', 'frame'), ('panel', 'lid'), ('panel', 'tiers'), ('panel', 'ring2'), ('panel', 'prong'), ('panel', 'floor'), ('panel', 'key'), ('petal', 'lid'), ('petal', 'ring2'), ('petal', 'ring1'), ('petal', 'crown'), ('petal', 'prong'), ('petal', 'inner'),
          ('ring2', 'lid'), ('ring2', 'frame'), ('ring1', 'lid'), ('ring1', 'frame'), ('inner', 'ring2'), ('inner', 'ring1'), ('inner', 'petal'), ('tiers', 'frame'), ('crown', 'lid'), ('crown', 'prong'), ('prong', 'frame'), ('prong', 'lid'), ('key', 'prong')]
G = {}
for o in bpy.data.objects:
    if o.type == 'MESH' and group(o.name): G.setdefault(group(o.name), []).append(o)
geo = {}
for o in sum(G.values(), []):
    if o.data.name not in geo:
        me = o.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', t)
        geo[me.name] = (v.reshape(-1, 3), t.reshape(-1, 3))
cache, hits = {}, {}; C = bpy.data.objects['CUBE']
def tree(o):
    M = np.array(o.matrix_world); k = (o.name, M.round(5).tobytes())
    if cache.get(o.name, (None,))[0] != k:
        v, t = geo[o.data.name]; w = v @ M[:3, :3].T + M[:3, 3]; cache[o.name] = (k, BVHTree.FromPolygons(w.tolist(), t.tolist()), w.min(0), w.max(0))
    return cache[o.name][1:]
a, b = A[1:3] if len(A) == 3 else (film.frame(film.S['key']), film.NF)
for f in range(a, b, step):
    bpy.context.scene.frame_set(f)
    for x, y in tested:
        for p in G[x]:
            P = tree(p)
            for q in G[y]:
                Q = tree(q)
                if (P[1] > Q[2]).any() or (Q[1] > P[2]).any(): continue
                ov = P[0].overlap(Q[0]); n = len(ov)
                if n:
                    v, t = geo[p.data.name]; M = np.array(C.matrix_world.inverted() @ p.matrix_world) if y != 'floor' else np.array(p.matrix_world)
                    c = v[t[sorted({i for i, _ in ov})]].mean(1) @ M[:3, :3].T + M[:3, 3]
                    if y != 'floor': c = np.c_[np.sort(np.abs(c[:, :2]), 1), c[:, 2]]           # fold the 4-fold symmetry: (near, far, z)
                    h = hits.setdefault((x, y), [f, f, 0, c.min(0), c.max(0), set()]); h[1] = f; h[2] = max(h[2], n); h[3] = np.minimum(h[3], c.min(0)); h[4] = np.maximum(h[4], c.max(0)); h[5].add(p.name)
print('CLEARANCE frames', a, b, 'step', step, 'pairs', len(tested), 'hits', len(hits))
for k, v in sorted(hits.items()): print('HIT %s x %s: frames %d-%d, max tris %d, parts %d, where (near,far,z) %s .. %s' % (*k, v[0], v[1], v[2], len(v[5]), v[3].round(3).tolist(), v[4].round(3).tolist()))
