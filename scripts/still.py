"""quick stills: blender -b -P scripts/still.py -- out_dir pct spp name1 name2 ..."""
import sys, os, json, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H] + [p for p in os.environ.get('PYLIBS', '').split(':') if p]
from pose import *
a = sys.argv[sys.argv.index('--') + 1:]; out, pct, spp = a[0], int(a[1]), int(a[2]); t0 = time.time()
R = new_scene(); setup(pct=pct, spp=spp); print('BUILD', round(time.time() - t0, 1), 's', 'tris', sum(len(m.polygons) for m in bpy.data.meshes), flush=True)
OPEN = dict(key=1, latch=1, gear=30, fold=(1,) * 4, gate=1, rise=1, r2=30, iris=1, petA=(1,) * 8, petB=(1,) * 8, prong=1, curl=1, part=1, glow=1.7, rays=1.5, ember=3)
S = dict(
    sealed=(dict(turn=28), (0.4, -7.6, 3.3), (0, 0, .95), 62, 8), facesun=(dict(turn=0), (-.9, -3.1, 1.5), (0, -1, 1.03), 50, 5), top=(dict(turn=20), (0, -3.4, 5.0), (0, 0, 1.8), 60, 8),
    open=(OPEN, (3.4, -8.2, 4.4), (0, 0, 1.3), 46, 8), mid=(dict(key=1, latch=1, gear=12, fold=(1, 1, 1, 1), r2=35, r1=40, rc=25), (2.2, -4.6, 2.1), (0, 0, .95), 50, 5),
    core=(dict(OPEN, r2=20), (1.5, -3.0, 2.9), (0, 0, 2.15), 60, 4), hive=(dict(turn=0), (.7, -3.1, 1.3), (0, -1, 1.03), 50, 5), palace=(dict(), (.7, -3.1, 1.3), (0, -1, 1.03), 50, 5), wheel=(dict(), (.7, -3.1, 1.3), (0, -1, 1.03), 50, 5))
S['hive'][0]['turn'] = -90; S['palace'][0]['turn'] = 180; S['wheel'][0]['turn'] = 90
for n in a[3:]:
    p, loc, tg, lens, f = S[n]; t = time.time(); apply(R, p); aim(R['cam'], loc, tg, lens, f)
    bpy.context.scene.render.filepath = f'{out}/{n}.png'; bpy.ops.render.render(write_still=True); print('STILL', n, round(time.time() - t, 1), flush=True)
